# CH37 remedies refunds chargebacks appeals: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 37.5 Companion Laboratory Walkthrough: `LAB-17`

```bash
python labs/LAB-17/run_lab.py
```

## Example 2

**Book section:** 37.8.5 Annotated Reference Listing: `PolicyBoundedRefundEngine` (`models/M16/model.py`)

```python
"""M16: Refund and Exception Management — Manual Review-All vs Policy-Bounded Auto-Refund Engine.

Automates strictly verifiable, uncontested low-risk refunds (duplicate debits DSP-06,
verified RMA receipts, objective SLA non-delivery breaches below cap) while enforcing:
  - FIN-INV-08: sum(refunds) <= net_captured_minor
  - Original-rail AML lock (alternative-rail exceptions require human + AML sign-off)
  - Idempotency deduplication (zero duplicate refunds)
  - 100% contested claims escalated to human adjudicators (H-ETH-02)
"""
from __future__ import annotations

from typing import Any, Dict, Set


def manual_review_all_baseline(req: Dict[str, Any]) -> Dict[str, Any]:
    """Conventional manual queue baseline: escalates 100% of requests (high latency/cost)."""
    return {
        "decision": "ESCALATE_HUMAN_QUEUE",
        "auto_refunded": False,
        "resolution_hours": 168.0 if req["surge_backlog"] else 72.0,
        "ops_cost_minor": 650,
        "over_refund_violation": False,
        "aml_rail_violation": False,
    }


class PolicyBoundedRefundEngine:
    """Deterministic policy-bounded refund & compensating-payout engine (CF21 / S19)."""

    def __init__(self, max_auto_refund_minor: int = 10000):
        self.max_auto_refund_minor = max_auto_refund_minor
        self.seen_idempotency: Set[str] = set()
        self.refunded_by_payment: Dict[str, int] = {}

    def process(self, req: Dict[str, Any]) -> Dict[str, Any]:
        idem = req["idempotency_key"]
        if idem in self.seen_idempotency:
            return {
                "decision": "DENY_DUPLICATE_IDEMPOTENCY",
                "auto_refunded": False,
                "resolution_hours": 0.01,
                "ops_cost_minor": 5,
                "over_refund_violation": False,
                "aml_rail_violation": False,
            }

        pid = req["payment_id"]
        amt = int(req["refund_minor"])
        already = self.refunded_by_payment.get(pid, 0)
        net_cap = int(req["net_captured_minor"])

        # Hard invariant FIN-INV-08: sum(refunds) <= net_captured_minor
        if amt <= 0 or already + amt > net_cap:
            return {
                "decision": "DENY_EXCEEDS_NET_CAPTURED",
                "auto_refunded": False,
                "resolution_hours": 0.01,
                "ops_cost_minor": 5,
                "over_refund_violation": False,
                "aml_rail_violation": False,
            }

        # Hard AML original-instrument lock: alternative rail requires human + MLRO review
        if not req["return_to_original_rail"]:
            return {
                "decision": "ESCALATE_HUMAN_AML_EXCEPTION",
                "auto_refunded": False,
                "resolution_hours": 48.0,
                "ops_cost_minor": 900,
                "over_refund_violation": False,
                "aml_rail_violation": False,
            }

        # Hard H-ETH-02 rule: any contested claim or missing verification escalates to human
        verifiable_trigger = req["trigger_type"] in {"VERIFIED_DUPLICATE_DSP06", "VERIFIED_RMA_RECEIVED", "VERIFIED_SLA_BREACH_S18"}
        if req["is_contested"] or not verifiable_trigger or amt > self.max_auto_refund_minor:
            return {
                "decision": "ESCALATE_HUMAN_ADJUDICATOR",
                "auto_refunded": False,
                "resolution_hours": 36.0 if req["surge_backlog"] else 18.0,
                "ops_cost_minor": 650,
                "over_refund_violation": False,
                "aml_rail_violation": False,
            }

        # Policy-bounded deterministic auto-refund (or compensating A2A payout on irrevocable rail)
        self.seen_idempotency.add(idem)
        self.refunded_by_payment[pid] = already + amt
        return {
            "decision": "AUTO_COMPENSATE_A2A" if req["is_irrevocable_rail"] else "AUTO_REFUND_ORIGINAL_RAIL",
            "auto_refunded": True,
            "resolution_hours": 0.25,
            "ops_cost_minor": 25,
            "over_refund_violation": False,
            "aml_rail_violation": False,
        }
```

## Example 3

**Book section:** 37.8.6 Annotated Reference Listing: Human Adjudication & `S19` Compensating Refund (`labs/LAB-17/run_lab.py`)

```python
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
```
