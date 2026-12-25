# CH46 production cicd reproducible benchmarks: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 46.7.2 Annotated Reference Stack (`infrastructure/docker-compose.yml` & `requirements.txt`)

```yaml
# infrastructure/docker-compose.yml
# =============================================================================
# Engineering Agentic Commerce (EAC-2026) — Local Reference Stack (ADR-002)
# Simplest viable reproducible stack: PostgreSQL 16 + Redis 7 + OPA + OTel +
# Prometheus + EAC Core Enclave API.
# Explicitly excludes Kafka/Redpanda and Kubernetes per Section 14.5 & DEC-008.
# =============================================================================
services:
  postgres:
    image: postgres:16-alpine
    container_name: eac-postgres
    environment:
      POSTGRES_DB: eac_commerce
      POSTGRES_USER: eac_enclave
      POSTGRES_PASSWORD: eac_local_dev_only
    ports:
      - "5432:5432"
    volumes:
      - ../data/schemas/canonical_ddl.sql:/docker-entrypoint-initdb.d/01_canonical_ddl.sql:ro
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U eac_enclave -d eac_commerce"]
      interval: 5s
      timeout: 5s
      retries: 10

  redis:
    image: redis:7-alpine
    container_name: eac-redis
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 5s
      timeout: 3s
      retries: 10

  opa:
    image: openpolicyagent/opa:0.70.0-static
    container_name: eac-opa
    command: ["run", "--server", "--addr=0.0.0.0:8181", "/policies/commerce_policy.rego"]
    ports:
      - "8181:8181"
    volumes:
      - ../policies:/policies:ro

  otel-collector:
    image: otel/opentelemetry-collector-contrib:0.116.0
    container_name: eac-otel-collector
    command: ["--config=/etc/otelcol/config.yaml"]
    ports:
      - "4317:4317"
      - "4318:4318"
      - "8889:8889"
    volumes:
      - ./otel-collector-config.yaml:/etc/otelcol/config.yaml:ro

  prometheus:
    image: prom/prometheus:v3.0.1
    container_name: eac-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro
    depends_on:
      - otel-collector

  enclave-api:
    build:
      context: ..
      dockerfile: infrastructure/Dockerfile.python
    container_name: eac-enclave-api
    environment:
      EAC_DB_PATH: /tmp/eac_enclave.sqlite
      OPA_URL: http://opa:8181/v1/data/eac/commerce/policy/decision
      OTEL_EXPORTER_OTLP_ENDPOINT: http://otel-collector:4318
    ports:
      - "8000:8000"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
      opa:
        condition: service_started
```

## Example 2

**Book section:** 46.7.2 Annotated Reference Stack (`infrastructure/docker-compose.yml` & `requirements.txt`)

```text
# infrastructure/requirements.txt
fastapi==0.115.6
uvicorn==0.34.0
pydantic==2.10.4
psycopg[binary]==3.2.4
redis==5.2.1
jsonschema==4.23.0
numpy==1.26.4
scipy==1.14.1
scikit-learn==1.5.2
opentelemetry-api==1.29.0
opentelemetry-sdk==1.29.0
opentelemetry-exporter-otlp==1.29.0
```

## Example 3

**Book section:** 46.7.3 Annotated Reference Listing: Fail-Closed Enclave HTTP API (`platform/shared/app.py`)

```python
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
```

## Example 4

**Book section:** 46.7.4 Annotated Reference Listing: Hardened Minimal Enclave Container (`infrastructure/Dockerfile.python`)

```dockerfile
# Engineering Agentic Commerce (EAC-2026) — Reference Python Service Image (ADR-002)
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app:/app/platform

WORKDIR /app

COPY infrastructure/requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r /app/requirements.txt

COPY data/schemas /app/data/schemas
COPY policies /app/policies
COPY models /app/models
COPY platform /app/platform

EXPOSE 8000
CMD ["uvicorn", "shared.app:create_fastapi_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
```

## Example 5

**Book section:** 46.7.5 Annotated Reference Listing: Production Ledger & Audit Indexes (`0002_audit_and_ledger_indexes.sql`)

```sql
-- =============================================================================
-- Migration: 0002_audit_and_ledger_indexes.sql
-- Purpose: Operational, concurrency, reconciliation, and ADEF audit indexes
-- =============================================================================

CREATE INDEX idx_mandates_consumer_status ON commercial_mandates(consumer_id, status);
CREATE INDEX idx_mandates_agent_status ON commercial_mandates(agent_id, status);
CREATE INDEX idx_budget_res_mandate_status ON budget_reservations(mandate_id, status);
CREATE INDEX idx_offers_merchant_hash ON offers(merchant_id, offer_hash);
CREATE INDEX idx_orders_consumer_status ON orders(consumer_id, status);
CREATE INDEX idx_orders_merchant_status ON orders(merchant_id, status);
CREATE INDEX idx_payments_order_status ON payments(order_id, status);
CREATE INDEX idx_ledger_journal ON ledger_entries(journal_id);
CREATE INDEX idx_ledger_payment ON ledger_entries(payment_id);
CREATE INDEX idx_recon_status ON reconciliation_records(reconciliation_status);
CREATE INDEX idx_adef_order ON adef_transaction_evidence(order_id);
CREATE INDEX idx_disputes_type_outcome ON dispute_cases(dispute_type_id, decision_outcome);
CREATE INDEX idx_fraud_order ON fraud_events(order_id, decision);
CREATE INDEX idx_sec_inc_threat ON security_incidents(threat_id, severity);
CREATE INDEX idx_otel_trace ON operational_telemetry(trace_id, component_id);
```
