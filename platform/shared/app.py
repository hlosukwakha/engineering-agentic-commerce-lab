"""ACRA TB-03 Enclave HTTP API Entrypoint (FastAPI + Zero-Dependency Stdlib Fallback).

Implements the OpenAPI 3.1 Mandate & Enclave routes specified in
architecture/agentic/dcm_openapi.yaml:
  - GET  /health
  - POST /v1/mandates
  - GET  /v1/mandates/{mandate_id}
  - POST /v1/mandates/{mandate_id}/validate
  - POST /v1/mandates/{mandate_id}/reserve
  - POST /v1/mandates/{mandate_id}/release
  - POST /v1/mandates/{mandate_id}/suspend
  - POST /v1/mandates/{mandate_id}/revoke
  - POST /v1/redact
  - GET  /v1/ledger/verify
  - GET  /v1/adef/verify
"""
from __future__ import annotations

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional, Tuple

import sys
_PLAT_DIR = str(Path(__file__).resolve().parent.parent)
if _PLAT_DIR not in sys.path:
    sys.path.insert(0, _PLAT_DIR)
from shared.enclave_service import CommerceAuthorityEnclave


def dispatch_request(
    enclave: CommerceAuthorityEnclave,
    method: str,
    path: str,
    body: Optional[Dict[str, Any]] = None,
    headers: Optional[Dict[str, str]] = None,
) -> Tuple[int, Dict[str, Any]]:
    """Deterministic HTTP route dispatcher shared by FastAPI, stdlib server, and CI tests."""
    payload = body or {}
    hdrs = {k.lower(): v for k, v in (headers or {}).items()}
    method = method.upper()

    if method == "GET" and path == "/health":
        return 200, {
            "status": "ok",
            "service": "acra-tb03-enclave",
            "policy_version": enclave.policy_engine.policy_version,
            "policy_store_available": enclave.policy_engine.policy_store_available,
            "revocation_store_available": enclave.policy_engine.revocation_store_available,
        }

    if method == "POST" and path == "/v1/redact":
        return 200, enclave.redact_outbound_prompt(
            raw_payload=payload.get("payload", {}),
            consent_personalisation=bool(payload.get("consent_personalisation", False)),
        )

    if method == "GET" and path == "/v1/ledger/verify":
        return 200, enclave.store.verify_ledger_conservation()

    if method == "GET" and path == "/v1/adef/verify":
        return 200, enclave.store.verify_adef_hash_chain()

    if method == "POST" and path == "/v1/mandates":
        try:
            m = enclave.store.mint_mandate(
                mandate_id=payload["mandate_id"],
                consumer_id=payload["consumer_id"],
                agent_id=payload.get("agent_id", "agt_shopper_01"),
                auth_proof_ref=payload["auth_proof_ref"],
                data_consent_receipt_id=payload["data_consent_receipt_id"],
                payment_consent_ref=payload["payment_consent_ref"],
                policy_version=enclave.policy_engine.policy_version,
                jurisdiction_code=payload.get("jurisdiction_code", "JUR-01"),
                currency=payload.get("currency", "EUR"),
                max_per_transaction_minor=int(payload["max_per_transaction_minor"]),
                max_aggregate_minor=int(payload["max_aggregate_minor"]),
                autonomy_level=payload.get("autonomy_level", "L3"),
                recurring_permitted=int(bool(payload.get("recurring_permitted", False))),
            )
            return 201, m
        except Exception as exc:
            return 400, {"error_code": "INVALID_MANDATE", "message": str(exc), "fail_closed": True}

    m_get = re.fullmatch(r"/v1/mandates/(dcm_[a-z0-9]{4,64})", path)
    if method == "GET" and m_get:
        rec = enclave.store.get_mandate(m_get.group(1))
        if not rec:
            return 404, {"error_code": "NOT_FOUND", "message": "Mandate not found", "fail_closed": True}
        return 200, rec

    m_act = re.fullmatch(r"/v1/mandates/(dcm_[a-z0-9]{4,64})/(validate|reserve|release|suspend|revoke)", path)
    if method == "POST" and m_act:
        mid, action = m_act.group(1), m_act.group(2)
        if action == "validate":
            out = enclave.validate_checkout_proposal(
                mandate_id=mid,
                proposal=payload.get("proposal", payload),
                now_utc=payload.get("now_utc", "2026-12-24T10:05:00Z"),
                prompts_shown_in_session=int(payload.get("prompts_shown_in_session", 0)),
            )
            code = 503 if any("UNAVAILABLE" in r for r in out.get("reason_codes", [])) else 200
            return code, out
        if action == "reserve":
            idem = hdrs.get("idempotency-key") or payload.get("idempotency_key", "")
            if not idem:
                return 400, {"error_code": "MISSING_IDEMPOTENCY_KEY", "message": "Idempotency-Key required", "fail_closed": True}
            out = enclave.store.reserve_budget_atomic(
                mandate_id=mid,
                reservation_id=payload["reservation_id"],
                idempotency_key=idem,
                amount_minor=int(payload["amount_minor"]),
                currency=payload["currency"],
                offer_hash=payload["offer_hash"],
                now_utc=payload.get("now_utc", "2026-12-24T10:05:00Z"),
            )
            return (200 if out["ok"] else 409), out
        if action == "release":
            out = enclave.store.release_budget_reservation(payload["reservation_id"])
            return (200 if out["ok"] else 404), out
        if action == "suspend":
            out = enclave.store.transition_mandate_status(mid, "SUSPENDED", now_utc=payload.get("now_utc", "2026-12-24T10:06:00Z"))
            return (200 if out["ok"] else 409), out
        if action == "revoke":
            out = enclave.store.transition_mandate_status(mid, "REVOKED", now_utc=payload.get("now_utc", "2026-12-24T10:06:00Z"))
            return (200 if out["ok"] else 409), out

    return 404, {"error_code": "ROUTE_NOT_FOUND", "message": f"{method} {path}", "fail_closed": True}


def create_fastapi_app(enclave: Optional[CommerceAuthorityEnclave] = None):
    """Build FastAPI ASGI app when running inside Docker/venv with fastapi installed."""
    from fastapi import FastAPI, Request
    from fastapi.responses import JSONResponse

    enc = enclave or CommerceAuthorityEnclave(db_path=Path(os.environ["EAC_DB_PATH"]) if os.environ.get("EAC_DB_PATH") else None)
    app = FastAPI(title="EAC Deterministic Commerce Authority Enclave (TB-03)", version="1.0.0")

    @app.api_route("/{full_path:path}", methods=["GET", "POST"])
    async def catch_all(full_path: str, request: Request):
        body = await request.json() if request.method == "POST" else None
        status_code, resp = dispatch_request(enc, request.method, "/" + full_path, body, dict(request.headers))
        return JSONResponse(content=resp, status_code=status_code)

    return app


def run_stdlib_server(host: str = "127.0.0.1", port: int = 8000, db_path: Optional[Path] = None) -> None:
    enc = CommerceAuthorityEnclave(db_path=db_path)

    class Handler(BaseHTTPRequestHandler):
        def _handle(self, method: str) -> None:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b""
            body = json.loads(raw.decode("utf-8")) if raw else None
            code, resp = dispatch_request(enc, method, self.path.split("?")[0], body, dict(self.headers.items()))
            encoded = json.dumps(resp).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)

        def do_GET(self) -> None:
            self._handle("GET")

        def do_POST(self) -> None:
            self._handle("POST")

    server = ThreadingHTTPServer((host, port), Handler)
    server.serve_forever()


if __name__ == "__main__":
    run_stdlib_server(
        host=os.environ.get("EAC_HOST", "0.0.0.0"),
        port=int(os.environ.get("EAC_PORT", "8000")),
        db_path=Path(os.environ["EAC_DB_PATH"]) if os.environ.get("EAC_DB_PATH") else None,
    )
