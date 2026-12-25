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
