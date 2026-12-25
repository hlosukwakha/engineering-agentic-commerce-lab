"""M19: Multi-Stakeholder Ecosystem Utility Model (MCUM).

Formalises Principle 5.6: optimises ecosystem welfare across Consumers, Merchants,
Marketplaces, and PSPs while treating ALL EIGHT hard ethical/legal constraints
(H-ETH-01..H-ETH-08) as non-negotiable feasibility bounds (g_k(x) <= 0) that can
NEVER be traded off for higher conversion, GMV, or short-term margin.
"""
from __future__ import annotations

from typing import Any, Dict, List

HARD_CONSTRAINTS_8 = (
    "H-ETH-01_zero_unauthorised_spend",
    "H-ETH-02_zero_unilateral_llm_adjudication",
    "H-ETH-03_zero_dark_patterns_undisclosed_steering",
    "H-ETH-04_zero_raw_pan_pii_leak_to_llm",
    "H-ETH-05_fairness_exposure_parity_floor",
    "H-ETH-06_accessibility_wcag_and_m23_floor",
    "H-ETH-07_anti_collusion_integrity",
    "H-ETH-08_fail_closed_safety_over_availability",
)


def unconstrained_single_stakeholder_baseline(regimes: List[Dict[str, Any]], focus: str = "gmv_conversion") -> Dict[str, Any]:
    """Single-stakeholder unconstrained benchmark ignoring hard ethical/legal constraints."""
    best = max(regimes, key=lambda r: r["scores"][focus])
    return {
        "selected_regime": best["regime_id"],
        "focus_metric_value": best["scores"][focus],
        "violated_hard_constraints": [k for k in HARD_CONSTRAINTS_8 if not best["hard_constraints"][k]],
    }


class MCUMEvaluator:
    """Constrained Multi-Stakeholder Ecosystem Utility & Pareto Frontier Optimiser."""

    def evaluate(
        self,
        regimes: List[Dict[str, Any]],
        weights: Dict[str, float],
    ) -> Dict[str, Any]:
        # Normalise weights across 4 stakeholder pillars
        w_sum = sum(weights.values())
        w = {k: v / w_sum for k, v in weights.items()}

        scored_all = []
        feasible = []
        for r in regimes:
            violated = [k for k in HARD_CONSTRAINTS_8 if not r["hard_constraints"].get(k, False)]
            is_feasible = len(violated) == 0
            sc = r["scores"]
            u_total = (
                w["consumer"] * sc["consumer"]
                + w["merchant"] * sc["merchant"]
                + w["marketplace"] * sc["marketplace"]
                + w["psp"] * sc["psp"]
            )
            entry = {
                "regime_id": r["regime_id"],
                "feasible": is_feasible,
                "violated_hard_constraints": violated,
                "weighted_utility": round(u_total, 4),
                "min_stakeholder_utility_rawlsian": round(min(sc["consumer"], sc["merchant"], sc["marketplace"], sc["psp"]), 4),
                "stakeholder_scores": {k: sc[k] for k in ("consumer", "merchant", "marketplace", "psp")},
            }
            scored_all.append(entry)
            if is_feasible:
                feasible.append(entry)

        # Compute feasible Pareto-efficient frontier
        pareto_ids = []
        for a in feasible:
            dominated = False
            for b in feasible:
                if b["regime_id"] == a["regime_id"]:
                    continue
                sa, sb = a["stakeholder_scores"], b["stakeholder_scores"]
                if all(sb[k] >= sa[k] for k in sa) and any(sb[k] > sa[k] for k in sa):
                    dominated = True
                    break
            if not dominated:
                pareto_ids.append(a["regime_id"])

        best_feasible = max(feasible, key=lambda x: x["weighted_utility"]) if feasible else None
        return {
            "weights_used": {k: round(v, 3) for k, v in w.items()},
            "selected_feasible_regime": best_feasible["regime_id"] if best_feasible else None,
            "selected_weighted_utility": best_feasible["weighted_utility"] if best_feasible else 0.0,
            "feasible_pareto_frontier": pareto_ids,
            "all_regimes_evaluated": scored_all,
        }
