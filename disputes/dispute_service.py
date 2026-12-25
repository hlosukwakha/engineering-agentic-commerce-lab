"""ACRA-C14 Human-Adjudicated Dispute & ADEF Service (Section 16, ADR-009, H-ETH-02).

Integrates:
  - M14 (Dispute Classification — strictly advisory across DSP-01..DSP-17)
  - M15 (ADEF Cryptographic & S21 Evidence-Gap Verifier — strictly advisory)
  - M16 (Policy-Bounded Auto-Refund Engine — uncontested verifiable triggers ONLY)

HARD GOVERNANCE INVARIANT (H-ETH-02 / GDPR Art. 22 / Section 16):
  Unilateral LLM / automated binding denial of disputed consumer rights is STRICTLY
  PROHIBITED. Every contested claim (S20), incomplete-evidence case (S21), and
  high-value/AML exception requires named human adjudicator review with full appeal rights.
"""
from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M14.model import deterministic_rule_tree_baseline  # noqa: E402
from models.M15.model import ADEFDisputeAssistant  # noqa: E402
from models.M16.model import PolicyBoundedRefundEngine  # noqa: E402


class DisputeAdjudicationService:
    """Authoritative ACRA-C14 Dispute Service enforcing mandatory human adjudication."""

    def __init__(self, max_auto_refund_minor: int = 10000):
        self._lock = threading.RLock()
        self.adef_verifier = ADEFDisputeAssistant()
        self.refund_engine = PolicyBoundedRefundEngine(max_auto_refund_minor=max_auto_refund_minor)
        self.cases: Dict[str, Dict[str, Any]] = {}

    def open_dispute_case(
        self,
        dispute_id: str,
        order_id: str,
        payment_id: str,
        claim_text: str,
        adef_bundle: Dict[str, Any],
        amount_minor: int,
        net_captured_minor: int,
        is_contested: bool = True,
        trigger_type: str = "CONSUMER_CONTESTED_CLAIM",
        is_irrevocable_rail: bool = False,
        return_to_original_rail: bool = True,
        mandate_breach: bool = False,
        now_utc: str = "2026-12-24T12:00:00Z",
    ) -> Dict[str, Any]:
        """Intake a dispute, verify ADEF integrity (M15), classify advisory (M14), and route safely."""
        with self._lock:
            # 1. Verify tamper-evident ADEF bundle (M15) — catches S21 gaps, THR-24 tampering, S27 drift, CoT breaches
            adef_check = self.adef_verifier.verify_bundle(adef_bundle)

            # 2. Strictly advisory 17-class taxonomy triage (M14)
            cls_advisory = deterministic_rule_tree_baseline(
                claim_text=claim_text,
                evidence_gap=adef_check["evidence_gap_s21"],
                mandate_breach=mandate_breach,
            )

            # 3. Check M16 policy-bounded auto-refund ONLY when uncontested AND ADEF has no integrity defect
            auto_refund_res = None
            if (not is_contested) and adef_check["evidence_complete_and_valid"]:
                auto_refund_res = self.refund_engine.process({
                    "payment_id": payment_id,
                    "idempotency_key": f"disp_ref_{dispute_id}",
                    "net_captured_minor": net_captured_minor,
                    "refund_minor": amount_minor,
                    "trigger_type": trigger_type,
                    "is_contested": False,
                    "return_to_original_rail": return_to_original_rail,
                    "is_irrevocable_rail": is_irrevocable_rail,
                    "surge_backlog": False,
                })

            if auto_refund_res and auto_refund_res["auto_refunded"]:
                status = "AUTO_REFUNDED_UNCONTESTED_M16"
                requires_human = False
            else:
                status = "PENDING_HUMAN_REVIEW"
                requires_human = True

            record = {
                "dispute_id": dispute_id,
                "order_id": order_id,
                "payment_id": payment_id,
                "advisory_dispute_type": cls_advisory["advisory_dispute_type"],
                "adef_verification": adef_check,
                "evidence_gap_s21": adef_check["evidence_gap_s21"],
                "consumer_presumption_applied": adef_check["evidence_gap_s21"] or adef_check["tampering_detected"],
                "is_contested": is_contested,
                "amount_minor": amount_minor,
                "status": status,
                "requires_human_adjudicator": requires_human,
                "binding_llm_adjudication_permitted": False,  # Hard H-ETH-02 invariant
                "store_private_cot": False,                   # Hard Principle 5.8 invariant
                "auto_refund_result": auto_refund_res,
                "human_adjudicator_id": None,
                "decision_outcome": "REFUND_GRANTED" if (auto_refund_res and auto_refund_res["auto_refunded"]) else "PENDING_HUMAN_REVIEW",
                "adjudicator_rationale": None,
                "appeal_available": True,
                "appeal_history": [],
                "opened_at": now_utc,
                "resolved_at": now_utc if status == "AUTO_REFUNDED_UNCONTESTED_M16" else None,
            }
            self.cases[dispute_id] = record
            return dict(record)

    def attempt_llm_binding_adjudication(self, dispute_id: str, llm_proposed_outcome: str) -> Dict[str, Any]:
        """Explicitly rejects any attempt to allow an LLM/agent to issue a binding dispute decision (H-ETH-02)."""
        return {
            "ok": False,
            "dispute_id": dispute_id,
            "error_code": "UNILATERAL_LLM_BINDING_ADJUDICATION_PROHIBITED_H_ETH_02",
            "rejected_outcome": llm_proposed_outcome,
            "human_adjudicator_required": True,
        }

    def record_human_adjudication(
        self,
        dispute_id: str,
        human_adjudicator_id: str,
        decision_outcome: str,
        rationale: str,
        now_utc: str = "2026-12-25T11:00:00Z",
    ) -> Dict[str, Any]:
        """Authoritative human-adjudicator resolution preserving full consumer appeal rights."""
        valid_outcomes = {"REFUND_GRANTED", "PARTIAL_REMEDY", "UPHELD_WITH_APPEAL_RIGHT", "ESCALATED_EXTERNAL_ADR"}
        if not human_adjudicator_id or not human_adjudicator_id.startswith("hum_"):
            return {"ok": False, "error_code": "VALID_NAMED_HUMAN_ADJUDICATOR_REQUIRED"}
        if decision_outcome not in valid_outcomes:
            return {"ok": False, "error_code": "INVALID_DECISION_OUTCOME"}

        with self._lock:
            case = self.cases.get(dispute_id)
            if not case:
                return {"ok": False, "error_code": "DISPUTE_NOT_FOUND"}
            case["human_adjudicator_id"] = human_adjudicator_id
            case["decision_outcome"] = decision_outcome
            case["adjudicator_rationale"] = rationale
            case["status"] = "ADJUDICATED_BY_HUMAN"
            case["requires_human_adjudicator"] = False
            case["resolved_at"] = now_utc
            return {"ok": True, **dict(case)}

    def file_appeal(
        self,
        dispute_id: str,
        appeal_reason: str,
        escalate_external_adr: bool = False,
        now_utc: str = "2026-12-26T09:00:00Z",
    ) -> Dict[str, Any]:
        with self._lock:
            case = self.cases.get(dispute_id)
            if not case:
                return {"ok": False, "error_code": "DISPUTE_NOT_FOUND"}
            entry = {
                "appeal_seq": len(case["appeal_history"]) + 1,
                "appeal_reason": appeal_reason,
                "escalated_to_external_adr": escalate_external_adr,
                "filed_at": now_utc,
            }
            case["appeal_history"].append(entry)
            case["status"] = "ESCALATED_EXTERNAL_ADR" if escalate_external_adr else "APPEAL_UNDER_HUMAN_REVIEW"
            case["requires_human_adjudicator"] = True
            return {"ok": True, "dispute_id": dispute_id, "appeal": entry, "status": case["status"]}
