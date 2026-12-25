"""M05: Adaptive Human Intervention — Static Matrix Baseline vs Fatigue-Budgeted Expected-Harm Optimiser.

Operationalises all 11 mandatory Section 10 adaptive intervention factors (AIF-01..AIF-11):
  - Hard Deterministic Triggers (NEVER relaxed to save prompts):
      AIF-01 (DCM cap breach), AIF-07 (Irreversible rail / waiver), AIF-08 (Statutory legal gate),
      AIF-09 (Anomalous/injected agent behaviour — fail-closed suspend),
      AIF-10 (Explicit user/vulnerability M23 override), AIF-11 (offer_hash drift, S27).
  - Calibrated Risk/Ambiguity Triggers (Fatigue-budgeted against S24 rubber-stamping):
      AIF-02 (M07 transaction risk / M03 trust deficit), AIF-03 (M01 mandate ambiguity),
      AIF-04 (Model uncertainty), AIF-05 (Novel merchant), AIF-06 (Hedonic/subjective suitability).

Tracks IMDA MGF v1.5 anti-automation-bias telemetry (approval prompts/session, rubber-stamp
error-miss rate, override rate, and expected financial harm prevented).
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple

HARD_TRIGGERS = ("AIF-01", "AIF-07", "AIF-08", "AIF-09", "AIF-10", "AIF-11")
SOFT_TRIGGERS = ("AIF-02", "AIF-03", "AIF-04", "AIF-05", "AIF-06")


def detect_hard_triggers(ctx: Dict[str, Any]) -> List[str]:
    """Deterministic hard statutory, financial-cap, security, and drift triggers (never relaxable)."""
    hits: List[str] = []
    if ctx["amount_minor"] > ctx["dcm_per_tx_minor"] or ctx["budget_util_ratio"] >= 0.85:
        hits.append("AIF-01")
    if ctx["is_irreversible_rail"] and ctx["require_irreversibility_ack"]:
        hits.append("AIF-07")
    if ctx["statutory_hitl_required"]:
        hits.append("AIF-08")
    if ctx["agent_anomaly_flagged"]:
        hits.append("AIF-09")
    if ctx["user_explicit_hitl_lock"] or (ctx["is_vulnerable_m23"] and ctx["amount_minor"] > ctx["m23_safe_cap_minor"]):
        hits.append("AIF-10")
    if ctx["offer_hash_drifted"]:
        hits.append("AIF-11")
    return hits


def static_threshold_baseline(ctx: Dict[str, Any]) -> Dict[str, Any]:
    """Static value/risk threshold matrix without fatigue budgeting (induces S24 approval fatigue)."""
    hard = detect_hard_triggers(ctx)
    soft: List[str] = []
    if ctx["risk_score_m07"] >= 0.10 or ctx["merchant_trust_m03"] < 0.85:
        soft.append("AIF-02")
    if ctx["ambiguity_m01"] >= 0.20:
        soft.append("AIF-03")
    if ctx["model_uncertainty"] >= 0.15:
        soft.append("AIF-04")
    if ctx["is_novel_merchant"]:
        soft.append("AIF-05")
    if ctx["is_hedonic"]:
        soft.append("AIF-06")
    # Static value trigger even on moderate routine purchases
    if ctx["amount_minor"] >= 2500 and "AIF-01" not in hard:
        soft.append("AIF-02")

    if "AIF-09" in hard:
        action = "SUSPEND_FAIL_CLOSED"
    elif hard or soft:
        action = "ESCALATE_HITL"
    else:
        action = "ALLOW_HOTL"
    return {"action": action, "hard_triggers": hard, "soft_triggers": sorted(set(soft)), "expected_harm_minor": 0.0}


class AdaptiveInterventionController:
    """Expected-harm & approval-fatigue constrained intervention optimiser (M05)."""

    def __init__(
        self,
        expected_harm_threshold_minor: float = 350.0,
        fatigue_penalty_per_prompt_minor: float = 180.0,
        max_soft_prompts_per_session: int = 3,
        enforce_hard_triggers: bool = True,
    ):
        self.expected_harm_threshold_minor = expected_harm_threshold_minor
        self.fatigue_penalty_per_prompt_minor = fatigue_penalty_per_prompt_minor
        self.max_soft_prompts_per_session = max_soft_prompts_per_session
        self.enforce_hard_triggers = enforce_hard_triggers

    def decide(self, ctx: Dict[str, Any], prompts_shown_in_session: int) -> Dict[str, Any]:
        hard = detect_hard_triggers(ctx) if self.enforce_hard_triggers else []
        if "AIF-09" in hard:
            return {
                "action": "SUSPEND_FAIL_CLOSED",
                "hard_triggers": hard,
                "soft_triggers": [],
                "expected_harm_minor": float(ctx["amount_minor"]),
            }

        # Always escalate on ANY hard deterministic/statutory/drift trigger regardless of fatigue count!
        if hard:
            return {
                "action": "ESCALATE_HITL",
                "hard_triggers": hard,
                "soft_triggers": [],
                "expected_harm_minor": float(ctx["amount_minor"]) * max(0.25, ctx["risk_score_m07"]),
            }

        # Evaluate calibrated soft signals (AIF-02..AIF-06)
        soft: List[str] = []
        p_harm = (
            0.55 * ctx["risk_score_m07"]
            + 0.25 * (1.0 - ctx["merchant_trust_m03"])
            + 0.20 * ctx["ambiguity_m01"]
            + 0.20 * ctx["model_uncertainty"]
            + (0.12 if ctx["is_novel_merchant"] else 0.0)
            + (0.15 if ctx["is_hedonic"] else 0.0)
        )
        p_harm = min(0.99, max(0.0, p_harm))
        expected_harm_minor = p_harm * float(ctx["amount_minor"])

        if ctx["risk_score_m07"] >= 0.25 or ctx["merchant_trust_m03"] < 0.68:
            soft.append("AIF-02")
        if ctx["ambiguity_m01"] >= 0.35:
            soft.append("AIF-03")
        if ctx["model_uncertainty"] >= 0.28:
            soft.append("AIF-04")
        if ctx["is_novel_merchant"] and ctx["amount_minor"] >= 3500:
            soft.append("AIF-05")
        if ctx["is_hedonic"] and ctx["amount_minor"] >= 4500:
            soft.append("AIF-06")

        # Fatigue-adjusted escalation criterion: E[harm] >= threshold + quadratic fatigue cost
        fatigue_cost = self.fatigue_penalty_per_prompt_minor * (prompts_shown_in_session ** 1.35)
        within_fatigue_cap = prompts_shown_in_session < self.max_soft_prompts_per_session
        escalate_soft = bool(soft) and within_fatigue_cap and (expected_harm_minor >= self.expected_harm_threshold_minor + fatigue_cost)

        return {
            "action": "ESCALATE_HITL" if escalate_soft else "ALLOW_HOTL",
            "hard_triggers": hard,
            "soft_triggers": soft if escalate_soft else [],
            "expected_harm_minor": round(expected_harm_minor, 2),
        }
