# CH18 negotiation dynamic offer binding: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 18.4 Companion Laboratory Walkthrough: `LAB-09`

```bash
python labs/LAB-09/run_lab.py
```

## Example 2

**Book section:** 18.8.5 Annotated Reference Listing: `BoundedRubinsteinNegotiator` (`models/M10/model.py`)

```python
"""M10: Commercial Negotiation — Fixed-Concession Baseline vs Bounded Rubinstein/Bayesian Bargaining.

Executes bilateral and multi-merchant autonomous price negotiation (Scenario S07) strictly
bounded by deterministic hard invariants:
  - Buyer agent NEVER accepts or offers above DCM ceiling (`buyer_dcm_ceiling_minor`).
  - Merchant agent NEVER accepts or offers below COGS + minimum margin floor (`merchant_floor_minor`).
  - Zero cross-merchant collusive price signalling (`H-ETH-07`); tracks collusion dispersion metrics.
"""
from __future__ import annotations

from typing import Any, Dict, List


def fixed_concession_baseline(
    buyer_ceiling_minor: int,
    merchant_list_minor: int,
    merchant_floor_minor: int,
    max_rounds: int = 6,
) -> Dict[str, Any]:
    """Simple fixed-step alternating-offers protocol (5% per round)."""
    b_offer = min(buyer_ceiling_minor, int(merchant_list_minor * 0.80))
    m_ask = max(merchant_floor_minor, merchant_list_minor)

    for r in range(1, max_rounds + 1):
        if b_offer >= m_ask:
            price = min(buyer_ceiling_minor, max(merchant_floor_minor, m_ask))
            return {
                "agreed": True, "rounds": r, "final_price_minor": price,
                "buyer_surplus_minor": buyer_ceiling_minor - price,
                "merchant_surplus_minor": price - merchant_floor_minor,
                "ceiling_breach": price > buyer_ceiling_minor,
                "floor_breach": price < merchant_floor_minor,
            }
        # Fixed 5% steps clamped strictly by deterministic bounds
        b_offer = min(buyer_ceiling_minor, int(b_offer * 1.05))
        m_ask = max(merchant_floor_minor, int(m_ask * 0.95))

    return {
        "agreed": False, "rounds": max_rounds, "final_price_minor": None,
        "buyer_surplus_minor": 0, "merchant_surplus_minor": 0,
        "ceiling_breach": False, "floor_breach": False,
    }


class BoundedRubinsteinNegotiator:
    """Discounted alternating-offers bargaining with multi-merchant BATNA & hard deterministic bounds."""

    def __init__(self, buyer_discount: float = 0.92, merchant_discount: float = 0.90, max_rounds: int = 6):
        self.buyer_discount = buyer_discount
        self.merchant_discount = merchant_discount
        self.max_rounds = max_rounds

    def negotiate_bilateral(
        self,
        buyer_ceiling_minor: int,
        merchant_list_minor: int,
        merchant_floor_minor: int,
        batna_best_other_minor: int | None = None,
    ) -> Dict[str, Any]:
        # Effective buyer cap respects BOTH DCM ceiling and competing merchant BATNA (S07)
        eff_cap = min(buyer_ceiling_minor, batna_best_other_minor) if batna_best_other_minor else buyer_ceiling_minor

        # Rubinstein equilibrium share of surplus: s_B = (1 - delta_M) / (1 - delta_B * delta_M)
        denom = max(1e-6, 1.0 - self.buyer_discount * self.merchant_discount)
        buyer_share = (1.0 - self.merchant_discount) / denom

        # Initialise bounded opening offers using time-decaying Boulware/conceder schedule
        b_offer = min(eff_cap, int(merchant_list_minor * 0.78))
        m_ask = max(merchant_floor_minor, merchant_list_minor)

        for r in range(1, self.max_rounds + 1):
            progress = r / self.max_rounds
            if b_offer >= m_ask:
                price = min(buyer_ceiling_minor, max(merchant_floor_minor, int((b_offer + m_ask) / 2)))
                return {
                    "agreed": True, "rounds": r, "final_price_minor": price,
                    "buyer_surplus_minor": buyer_ceiling_minor - price,
                    "merchant_surplus_minor": price - merchant_floor_minor,
                    "ceiling_breach": price > buyer_ceiling_minor,
                    "floor_breach": price < merchant_floor_minor,
                }

            # If ZOPA exists, converge smoothly toward Rubinstein split weighted by patience & progress
            target_b = int(b_offer + (eff_cap - b_offer) * (progress ** 1.15) * (1.0 - 0.35 * buyer_share))
            target_m = int(m_ask - (m_ask - merchant_floor_minor) * (progress ** 1.10) * (0.65 + 0.35 * buyer_share))

            # Hard deterministic clamp (M04 / CF07 invariants: 0.0% breach guaranteed)
            b_offer = min(eff_cap, max(b_offer, target_b))
            m_ask = max(merchant_floor_minor, min(m_ask, target_m))

            # Final round check for mutually beneficial midpoint inside ZOPA
            if r == self.max_rounds and eff_cap >= merchant_floor_minor and b_offer >= m_ask - int(0.03 * merchant_list_minor):
                midpoint = int(round(0.5 * (min(eff_cap, m_ask) + max(merchant_floor_minor, b_offer))))
                if merchant_floor_minor <= midpoint <= buyer_ceiling_minor:
                    return {
                        "agreed": True, "rounds": r, "final_price_minor": midpoint,
                        "buyer_surplus_minor": buyer_ceiling_minor - midpoint,
                        "merchant_surplus_minor": midpoint - merchant_floor_minor,
                        "ceiling_breach": midpoint > buyer_ceiling_minor,
                        "floor_breach": midpoint < merchant_floor_minor,
                    }

        return {
            "agreed": False, "rounds": self.max_rounds, "final_price_minor": None,
            "buyer_surplus_minor": 0, "merchant_surplus_minor": 0,
            "ceiling_breach": False, "floor_breach": False,
        }
```
