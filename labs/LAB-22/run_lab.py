#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-22: Incident Response & Full Ecosystem Recovery Drill (Scenario S30)"""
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
from observability.telemetry_service import TelemetryControlPlane
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-22"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    tel = TelemetryControlPlane()
    c = enc.store.register_consumer_and_consent("usr_lab22", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab220001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab22", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 15000)
    off = enc.store.register_merchant_and_offer("mrc_l22", c["consumer_id"], "ses_l22", "off_l22", "prd_l22", 3000, 300, 200)
    # 1. Anomaly / incident containment -> suspend mandate & trip policy outage fail-closed
    sus = enc.store.transition_mandate_status(m["mandate_id"], "SUSPENDED")
    tel.inc_counter("eac_m08_anomaly_suspensions_total", 1)
    enc.policy_engine.policy_store_available = False
    v_fail = enc.validate_checkout_proposal(m["mandate_id"], {"merchant_id": "mrc_l22", "merchant_crypto_verified": True, "merchant_kyb_status": "VERIFIED", "currency": "EUR", "amount_minor": 3500, "presented_offer_hash": off["offer_hash"], "execution_offer_hash": off["offer_hash"], "recurring_flag": False, "surrogate_token_ref": "pm_ref_card_l22"})
    assert v_fail["verdict"] == "DENY"
    # 2. Recovery verification per INCIDENT_RUNBOOKS.md Runbook 4
    enc.policy_engine.policy_store_available = True
    led = enc.store.verify_ledger_conservation()
    adef = enc.store.verify_adef_hash_chain()
    resumed = enc.store.transition_mandate_status(m["mandate_id"], "ACTIVE")
    enc.close()
    assert sus["ok"] and led["balanced"] and adef["chain_valid"] and resumed["status"] == "ACTIVE"
    return {"s30_fail_closed_verified": True, "ledger_balanced": led["balanced"], "adef_chain_valid": adef["chain_valid"], "mandate_resumed_status": resumed["status"]}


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
