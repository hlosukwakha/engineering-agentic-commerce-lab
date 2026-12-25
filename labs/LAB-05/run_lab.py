#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-05: Authoring, Signing, Validating, and Revoking a Delegated Commerce Mandate (DCM)"""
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
from jsonschema import Draft202012Validator
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-05"

def execute_lab() -> dict:
    schema = json.loads((REPO_ROOT / "architecture/agentic/dcm.schema.json").read_text(encoding="utf-8"))
    vecs = json.loads((REPO_ROOT / "architecture/agentic/dcm_test_vectors.json").read_text(encoding="utf-8"))
    val = Draft202012Validator(schema)
    for pv in vecs["positive_vectors"]:
        assert list(val.iter_errors(pv["mandate"])) == []
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab05", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab050001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab05", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 10000)
    off = enc.store.register_merchant_and_offer("mrc_lab05", c["consumer_id"], "ses_l05", "off_l05", "prd_l05", 3500, 300, 200)
    over = enc.store.reserve_budget_atomic(m["mandate_id"], "res_over", "idem_over", 6000, "EUR", off["offer_hash"])
    assert not over["ok"]
    ok_res = enc.store.reserve_budget_atomic(m["mandate_id"], "res_ok", "idem_ok", 4000, "EUR", off["offer_hash"])
    assert ok_res["ok"]
    rev = enc.store.transition_mandate_status(m["mandate_id"], "REVOKED")
    assert rev["status"] == "REVOKED" and rev["uncommitted_reservations_released"] == 1
    enc.close()
    return {"schema_positive_vectors_valid": len(vecs["positive_vectors"]), "over_cap_rejected": True, "mid_flight_revocation_released": rev["uncommitted_reservations_released"]}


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
