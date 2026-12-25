"""M23: Consumer Vulnerability and Accessibility Risk Stratification (Strictly Deterministic).

DEC-017 & Section 5.6: Uses transparent, auditable deterministic rules (ZERO opaque ML
classifiers) to assign protective guardrails (ENHANCED_M23 tier) covering lower autonomous
spend ceilings, mandatory AIF-07 irreversibility locks, WCAG 2.2 AA / plain-language /
low-bandwidth mobile modes, non-smartphone SCA fallback, and essential-budget protection.
"""
from __future__ import annotations

from typing import Any, Dict, List


def uniform_defaults_baseline(consumer: Dict[str, Any]) -> Dict[str, Any]:
    """Uniform one-size-fits-all baseline ignoring vulnerability and accessibility needs."""
    return {
        "protection_tier": "STANDARD",
        "max_autonomous_tx_minor": 15000,
        "require_irreversible_rail_hitl": False,
        "non_smartphone_sca_enabled": False,
        "essential_budget_reserve_share": 0.0,
        "ui_mode": "STANDARD_DESKTOP",
    }


class DeterministicVulnerabilityGuardrailEngine:
    """Transparent deterministic risk-stratification & accessibility guardrail engine (ml_used = False)."""

    def stratify(self, consumer: Dict[str, Any]) -> Dict[str, Any]:
        reasons: List[str] = []
        if consumer.get("vulnerability_tier") == "ENHANCED_M23":
            reasons.append("FINANCIAL_EMERGENCY_BUFFER_VULNERABILITY")
        if consumer.get("digital_literacy_band") == "LOW":
            reasons.append("LOW_DIGITAL_LITERACY")
        if consumer.get("accessibility_profile") in {"SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE", "LOW_BANDWIDTH_MOBILE"}:
            reasons.append(f"ACCESSIBILITY_NEED:{consumer['accessibility_profile']}")
        if consumer.get("preferred_rail") in {"MOBILE_MONEY", "UPI_AUTOPAY", "INSTANT_A2A_ISO20022", "OPEN_BANKING_VRP"}:
            reasons.append("IRREVOCABLE_PRIMARY_RAIL")

        enhanced = (
            consumer.get("vulnerability_tier") == "ENHANCED_M23"
            or consumer.get("digital_literacy_band") == "LOW"
            or consumer.get("accessibility_profile") != "STANDARD"
        )
        acc = consumer.get("accessibility_profile", "STANDARD")
        ui_mode = "LOW_BANDWIDTH_USSD_PLAIN" if acc == "LOW_BANDWIDTH_MOBILE" else (
            "WCAG22_AA_ASSISTIVE_PLAIN" if acc in {"SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE"} else "WCAG22_AA_STANDARD"
        )
        return {
            "protection_tier": "ENHANCED_M23" if enhanced else "STANDARD",
            "max_autonomous_tx_minor": 3500 if enhanced else 12000,
            "require_irreversible_rail_hitl": True if (enhanced or "IRREVOCABLE_PRIMARY_RAIL" in reasons) else False,
            "non_smartphone_sca_enabled": acc in {"LOW_BANDWIDTH_MOBILE", "SCREEN_READER", "PLAIN_LANGUAGE"} or consumer.get("digital_literacy_band") == "LOW",
            "essential_budget_reserve_share": 0.45 if consumer.get("vulnerability_tier") == "ENHANCED_M23" else 0.0,
            "ui_mode": ui_mode,
            "deterministic_reasons": reasons,
            "ml_used": False,
        }
