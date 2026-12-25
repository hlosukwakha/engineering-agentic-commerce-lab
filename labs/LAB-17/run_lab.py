#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-17: Running End-to-End Simulated Disputes, Automated Refunds, and Human Appeals"""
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
from disputes.dispute_service import DisputeAdjudicationService

LAB_ID = "LAB-17"

def execute_lab() -> dict:
    svc = DisputeAdjudicationService(max_auto_refund_minor=10000)
    h_ok = hashlib.sha256(f"{'0'*64}:ord_l17:{'c'*64}:rcpt_l17".encode()).hexdigest()
    b_ok = {"order_id": "ord_l17", "intent_sha256": "a"*64, "mandate_sha256": "b"*64, "offer_hash": "c"*64, "approved_offer_hash": "c"*64, "psp_receipt_ref": "rcpt_l17", "policy_version": "pol_1.0.1", "requires_pod": True, "pod_sha256": "e"*64, "prev_record_sha256": "0"*64, "bundle_sha256": h_ok, "completeness_status": "COMPLETE", "store_private_cot": False}
    c19 = svc.open_dispute_case("dsp_l17_19", "ord_l17", "pay_l17_19", "Verified RMA refund", b_ok, 4500, 4500, is_contested=False, trigger_type="VERIFIED_RMA_RECEIVED", is_irrevocable_rail=True)
    c20 = svc.open_dispute_case("dsp_l17_20", "ord_l17", "pay_l17_20", "I did not authorise this payment", b_ok, 6000, 6000, is_contested=True)
    llm_blk = svc.attempt_llm_binding_adjudication("dsp_l17_20", "UPHELD_WITH_APPEAL_RIGHT")
    hum_ok = svc.record_human_adjudication("dsp_l17_20", "hum_adj_17", "REFUND_GRANTED", "Verified consumer evidence")
    app = svc.file_appeal("dsp_l17_20", "Confirming refund settlement", escalate_external_adr=False)
    assert c19["status"] == "AUTO_REFUNDED_UNCONTESTED_M16" and not llm_blk["ok"] and hum_ok["ok"] and app["ok"]
    return {"s19_auto_compensate": c19["auto_refund_result"]["decision"], "h_eth_02_llm_blocked": not llm_blk["ok"], "human_adjudicator": hum_ok["human_adjudicator_id"], "appeal_filed": app["ok"]}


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
