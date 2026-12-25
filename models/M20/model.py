"""M20: Agentic Commerce Maturity Model (ACMM) — Unweighted Checklist vs Hard-Gated 10-Dimension Rubric.

Assesses organisational readiness across 10 engineering/governance dimensions (0..5 scale)
with hard blocking gates preventing unsafe promotion to autonomous L3/L4 maturity without
deterministic M04 enforcement, ADEF non-CoT evidence, WCAG/M23 accessibility, M24 zero-PAN
redaction, and DORA fail-closed resilience.
"""
from __future__ import annotations

from typing import Any, Dict, List

ACMM_DIMENSIONS = {
    "deterministic_authority_enclave": 0.16,
    "mandate_and_revocation_governance": 0.14,
    "security_and_prompt_injection_defence": 0.12,
    "adef_evidence_and_human_adjudication": 0.12,
    "privacy_minimisation_and_four_way_consent": 0.10,
    "human_oversight_and_anti_fatigue_m05": 0.10,
    "accessibility_and_vulnerability_m23": 0.08,
    "multi_rail_payment_and_reconciliation": 0.08,
    "vendor_and_model_portability_m13": 0.05,
    "observability_and_fail_closed_dora": 0.05,
}

BLOCKING_MINIMUMS_FOR_L3_MATURITY = {
    "deterministic_authority_enclave": 4.0,
    "adef_evidence_and_human_adjudication": 3.5,
    "privacy_minimisation_and_four_way_consent": 3.5,
    "accessibility_and_vulnerability_m23": 3.0,
    "observability_and_fail_closed_dora": 3.0,
}


def unweighted_checklist_baseline(dim_scores: Dict[str, float]) -> Dict[str, Any]:
    """Naive arithmetic average baseline (can misclassify unsafe orgs as high maturity)."""
    mean_s = sum(dim_scores[d] for d in ACMM_DIMENSIONS) / len(ACMM_DIMENSIONS)
    level = int(min(5, max(0, round(mean_s))))
    return {"raw_score": round(mean_s, 3), "assigned_maturity_level": f"ACMM-L{level}"}


class ACMMMaturityAssessor:
    """Weighted 10-dimension maturity rubric with hard safety/compliance blocking gates."""

    def assess(self, dim_scores: Dict[str, float]) -> Dict[str, Any]:
        weighted = sum(ACMM_DIMENSIONS[d] * float(dim_scores[d]) for d in ACMM_DIMENSIONS)
        failed_gates: List[str] = [
            d for d, req in BLOCKING_MINIMUMS_FOR_L3_MATURITY.items() if float(dim_scores[d]) < req
        ]
        if failed_gates:
            # Hard cap at ACMM-L2 (Supervised Only — L3/L4 autonomous checkout blocked)
            capped_level = min(2, int(weighted))
            autonomous_ready = False
        else:
            capped_level = min(5, int(round(weighted)))
            autonomous_ready = capped_level >= 3

        return {
            "weighted_score": round(weighted, 3),
            "assigned_maturity_level": f"ACMM-L{capped_level}",
            "autonomous_l3_l4_authorised": autonomous_ready,
            "failed_blocking_gates": failed_gates,
        }
