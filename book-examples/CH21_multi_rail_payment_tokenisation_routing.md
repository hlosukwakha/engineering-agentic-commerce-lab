# CH21 multi rail payment tokenisation routing: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 21.8.5 Annotated Reference Listing: `ConstrainedPaymentRouter` (`models/M06/model.py`)

```python
"""M06: Payment Routing Optimisation — Static Fee Waterfall vs Constrained Multi-Rail Router.

Selects among DCM-permitted payment rails (CARD_TOKEN, INSTANT_A2A_ISO20022,
OPEN_BANKING_VRP, UPI_AUTOPAY, MOBILE_MONEY) optimising expected risk-adjusted
completion value: approval probability, rail fee cost, SCA friction, and dispute/reversibility
protection, with deterministic alternative-rail failover (Scenario S12).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

RAIL_CATALOG: Dict[str, Dict[str, Any]] = {
    "CARD_TOKEN": {
        "fixed_fee_minor": 20, "bps_fee": 195, "base_auth_prob": 0.945,
        "sca_friction": 0.14, "finality": "REVERSIBLE_CHARGEBACK", "reversibility_score": 0.95,
    },
    "OPEN_BANKING_VRP": {
        "fixed_fee_minor": 8, "bps_fee": 45, "base_auth_prob": 0.955,
        "sca_friction": 0.04, "finality": "IRREVOCABLE_COMPENSATE", "reversibility_score": 0.45,
    },
    "INSTANT_A2A_ISO20022": {
        "fixed_fee_minor": 5, "bps_fee": 30, "base_auth_prob": 0.935,
        "sca_friction": 0.12, "finality": "IRREVOCABLE_COMPENSATE", "reversibility_score": 0.40,
    },
    "UPI_AUTOPAY": {
        "fixed_fee_minor": 2, "bps_fee": 15, "base_auth_prob": 0.960,
        "sca_friction": 0.05, "finality": "IRREVOCABLE_COMPENSATE", "reversibility_score": 0.42,
    },
    "MOBILE_MONEY": {
        "fixed_fee_minor": 10, "bps_fee": 85, "base_auth_prob": 0.940,
        "sca_friction": 0.09, "finality": "IRREVOCABLE_COMPENSATE", "reversibility_score": 0.35,
    },
}


def static_fee_waterfall_baseline(
    permitted_rails: List[str],
    rail_health: Dict[str, bool],
    amount_minor: int,
) -> Optional[str]:
    """Simple static lowest-fee waterfall ignoring auth probability, risk, and reversibility."""
    avail = [r for r in permitted_rails if rail_health.get(r, False) and r in RAIL_CATALOG]
    if not avail:
        return None
    return min(avail, key=lambda r: RAIL_CATALOG[r]["fixed_fee_minor"] + (amount_minor * RAIL_CATALOG[r]["bps_fee"] / 10000.0))


class ConstrainedPaymentRouter:
    """Multi-objective constrained payment rail router with deterministic DCM/reversibility guards."""

    def __init__(
        self,
        w_auth: float = 0.40,
        w_cost: float = 0.25,
        w_reversibility: float = 0.25,
        w_friction: float = 0.10,
        enforce_reversibility_on_high_risk: bool = True,
    ):
        self.w_auth = w_auth
        self.w_cost = w_cost
        self.w_reversibility = w_reversibility
        self.w_friction = w_friction
        self.enforce_reversibility_on_high_risk = enforce_reversibility_on_high_risk

    def rank_rails(
        self,
        permitted_rails: List[str],
        rail_health: Dict[str, bool],
        tx_ctx: Dict[str, Any],
    ) -> List[Dict[str, Any]]:
        """Return ordered candidate rails strictly within DCM permitted_rails (supports S12 failover)."""
        eligible = [r for r in permitted_rails if rail_health.get(r, False) and r in RAIL_CATALOG]
        if not eligible:
            return []

        amount = max(1, int(tx_ctx["amount_minor"]))
        risk = float(tx_ctx["risk_score_m07"])
        is_novel_or_crossborder = bool(tx_ctx["is_cross_border"] or tx_ctx["is_novel_merchant"])
        is_vuln = bool(tx_ctx["is_vulnerable_m23"])

        # Hard consumer-protection preference: when risk/novelty is elevated and a reversible rail is permitted, prefer reversible rail
        if self.enforce_reversibility_on_high_risk and (risk >= 0.22 or (is_novel_or_crossborder and amount >= 10000) or (is_vuln and amount >= 8000)):
            rev_only = [r for r in eligible if RAIL_CATALOG[r]["finality"] == "REVERSIBLE_CHARGEBACK"]
            if rev_only:
                eligible = rev_only

        scored = []
        max_fee = max(RAIL_CATALOG[r]["fixed_fee_minor"] + amount * RAIL_CATALOG[r]["bps_fee"] / 10000.0 for r in eligible) + 1.0
        for r in eligible:
            spec = RAIL_CATALOG[r]
            fee_minor = spec["fixed_fee_minor"] + amount * spec["bps_fee"] / 10000.0
            # Effective approval probability adjusts for cross-border card false declines & SCA friction
            auth_p = spec["base_auth_prob"] - (0.045 if (r == "CARD_TOKEN" and tx_ctx["is_cross_border"]) else 0.0) - 0.10 * risk
            auth_p = max(0.50, min(0.995, auth_p))

            cost_n = 1.0 - (fee_minor / max_fee)
            rev_weight = self.w_reversibility * (1.6 if (is_novel_or_crossborder or risk >= 0.15) else 0.7)
            score = (
                self.w_auth * auth_p
                + self.w_cost * cost_n
                + rev_weight * spec["reversibility_score"]
                - self.w_friction * spec["sca_friction"]
            )
            scored.append({
                "rail": r,
                "score": round(score, 4),
                "expected_fee_minor": round(fee_minor, 2),
                "expected_auth_prob": round(auth_p, 4),
                "finality": spec["finality"],
            })
        return sorted(scored, key=lambda x: (-x["score"], x["rail"]))
```
