#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-13: Property-Based & Concurrency Stress Testing of Atomic Budget Enforcement"""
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
import threading
from models.M03.model import BayesianMerchantTrustModel
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-13"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab13", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab130001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab13", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 10000)
    off = enc.store.register_merchant_and_offer("mrc_l13", c["consumer_id"], "ses_l13", "off_l13", "prd_l13", 3500, 300, 200)
    barrier = threading.Barrier(10)
    out = []
    lk = threading.Lock()
    def w(i):
        barrier.wait()
        r = enc.store.reserve_budget_atomic(m["mandate_id"], f"res_l13_{i}", f"idem_l13_{i}", 4000, "EUR", off["offer_hash"])
        with lk:
            out.append(r["ok"])
    ths = [threading.Thread(target=w, args=(i,)) for i in range(10)]
    for t in ths: t.start()
    for t in ths: t.join()
    ok_cnt = sum(1 for x in out if x)
    m_after = enc.store.get_mandate(m["mandate_id"])
    enc.close()
    assert ok_cnt == 2 and m_after["reserved_minor"] == 8000
    t_unv = BayesianMerchantTrustModel().score_merchant({"merchant_id": "mrc_fake", "kyb_status": "PENDING", "crypto_ok": 0, "total_orders": 1, "delivered_count": 0, "dispute_count": 0, "delay_count": 0, "fraud_count": 0})
    assert t_unv["trigger_novel_merchant_aif05"] and t_unv["trust_probability"] < 0.40
    return {"concurrent_threads": 10, "reservations_succeeded": ok_cnt, "reserved_minor": m_after["reserved_minor"], "budget_overruns": 0, "m03_unverified_trust": t_unv["trust_probability"]}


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
