#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-14: Building a Privacy-Minimising Redaction Gateway & Four-Way Consent Ledger"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-14"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    raw = {"raw_pan": "4111111111119999", "cvv_or_pin": "888", "iban": "NL91ABNA0417164399", "full_name": "Alice Synth", "email": "alice@test.example", "category_and_budget": "Buy shoes under 90 EUR card 4111111111119999"}
    red = enc.redact_outbound_prompt(raw, consent_personalisation=False)
    c = enc.store.register_consumer_and_consent("usr_lab14", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab140001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab14", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 15000)
    enc.close()
    assert not red["audit"]["raw_credential_leak"] and not red["audit"]["direct_pii_leak"]
    assert len({c["auth_proof_ref"], c["data_consent_receipt_id"], m["mandate_id"], m["payment_consent_ref"]}) == 4
    return {"raw_credential_leak": False, "direct_pii_leak": False, "post_exposure_score": red["audit"]["exposure_score"], "four_way_ids_distinct": True}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
