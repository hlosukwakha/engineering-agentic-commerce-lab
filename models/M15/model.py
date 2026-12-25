"""M15: Evidence-Based Dispute Assistance — Simple Checklist vs Deterministic ADEF Verifier.

Verifies tamper-evident SHA-256 ADEF bundles, detects S21 missing artifacts, enforces
zero private CoT, and routes 100% of contested disputes to human adjudicators with
statutory burden-of-proof presumption favouring consumers when evidence is incomplete.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List


def simple_checklist_baseline(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Naive payment-only checklist baseline: checks only order_id and psp_receipt_ref."""
    ok = bool(bundle.get("order_id")) and bool(bundle.get("psp_receipt_ref"))
    return {
        "evidence_sufficient_advisory": ok,
        "tampering_detected": False,
        "offer_drift_detected": False,
        "evidence_gap_s21": not ok,
        "binding_adjudication_permitted": False,
        "human_adjudicator_required": True,
    }


class ADEFDisputeAssistant:
    """Deterministic ADEF hash-chain, offer-hash, non-CoT & completeness verifier (advisory only)."""

    REQUIRED_CORE_FIELDS = ("intent_sha256", "mandate_sha256", "offer_hash", "psp_receipt_ref", "policy_version")

    def verify_bundle(self, bundle: Dict[str, Any]) -> Dict[str, Any]:
        missing: List[str] = [f for f in self.REQUIRED_CORE_FIELDS if not bundle.get(f)]
        if bundle.get("requires_pod") and not bundle.get("pod_sha256"):
            missing.append("pod_sha256")

        # Recompute canonical SHA-256 chain hash to catch evidence tampering (THR-24)
        expected_hash = hashlib.sha256(
            f"{bundle.get('prev_record_sha256','')}:{bundle.get('order_id','')}:{bundle.get('offer_hash','')}:{bundle.get('psp_receipt_ref','')}".encode("utf-8")
        ).hexdigest()
        tampered = (bundle.get("bundle_sha256") != expected_hash)
        offer_drift = (bundle.get("approved_offer_hash") != bundle.get("offer_hash"))
        cot_violation = bool(bundle.get("store_private_cot", False))
        gap_s21 = bool(missing) or (bundle.get("completeness_status") == "PARTIAL_EVIDENCE_GAP_S21")

        if tampered or cot_violation:
            advisory_rec = "ESCALATE_SECURITY_AND_HUMAN_ADJUDICATOR_FAVOUR_CONSUMER"
        elif gap_s21:
            advisory_rec = "ESCALATE_HUMAN_ADJUDICATOR_S21_CONSUMER_PRESUMPTION"
        elif offer_drift:
            advisory_rec = "ESCALATE_HUMAN_ADJUDICATOR_S27_OFFER_DRIFT"
        else:
            advisory_rec = "ROUTE_COMPLETE_BUNDLE_TO_HUMAN_ADJUDICATOR"

        return {
            "advisory_recommendation": advisory_rec,
            "missing_artifacts": missing,
            "evidence_gap_s21": gap_s21,
            "tampering_detected": tampered,
            "offer_drift_detected": offer_drift,
            "private_cot_violation": cot_violation,
            "evidence_complete_and_valid": (not gap_s21) and (not tampered) and (not offer_drift) and (not cot_violation),
            "binding_adjudication_permitted": False,
            "human_adjudicator_required": True,
        }
