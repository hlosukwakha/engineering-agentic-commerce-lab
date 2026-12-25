"""M17: Merchant Profitability — Conventional Accounting Baseline vs Agentic Monte Carlo Simulator.

Evaluates merchant unit-margin dynamics across SMB vs Enterprise segments under:
  1. CONVENTIONAL_L0 (baseline paid-search CAC, standard return/dispute rates)
  2. BOUNDED_ACRA (lower organic agentic CAC, verified differentiation, ADEF dispute savings)
  3. COMMODITISED_PRICE_COMPRESSION (Zhao & Kang 2026 Prop. 2: aggressive agentic price erosion + SMB fixed adaptation barrier)
"""
from __future__ import annotations

import random
from typing import Any, Dict, List
import numpy as np


def conventional_merchant_unit_margin(
    aov_minor: float,
    cogs_share: float,
    return_rate: float,
    rev_log_cost_share: float,
    cac_minor: float,
    psp_fee_share: float,
    fraud_dispute_share: float,
    serve_cost_minor: float,
) -> float:
    """Exact baseline accounting identity from STAKEHOLDER_BASELINE.md."""
    return (
        aov_minor * (1.0 - cogs_share - return_rate * rev_log_cost_share - psp_fee_share - fraud_dispute_share)
        - cac_minor
        - serve_cost_minor
    )


class AgenticMerchantEconomicsModel:
    """Monte Carlo unit-margin & break-even simulator comparing SMB vs Enterprise segments."""

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed + 1717)

    def simulate_regime(
        self,
        segment: str,
        regime: str,
        n_draws: int = 500,
    ) -> Dict[str, Any]:
        is_smb = segment == "SMB"
        margins: List[float] = []
        profitable_draws = 0
        # Fixed adaptation cost amortised per order (Zhao & Kang 2026 SMB barrier)
        monthly_orders = 250 if is_smb else 8000
        fixed_adapt_monthly = 180000 if (regime != "CONVENTIONAL_L0" and is_smb) else (600000 if regime != "CONVENTIONAL_L0" else 0)
        fixed_per_order = fixed_adapt_monthly / monthly_orders

        for _ in range(n_draws):
            aov = max(1500.0, self.rng.gauss(8500.0 if is_smb else 11000.0, 1800.0))
            cogs = min(0.78, max(0.35, self.rng.gauss(0.60 if is_smb else 0.54, 0.05)))
            ret_rate = min(0.30, max(0.02, self.rng.gauss(0.11, 0.03)))
            rev_log = 0.25
            psp_fee = 0.022 if is_smb else 0.014
            fraud_disp = 0.012 if is_smb else 0.008
            cac = self.rng.gauss(1400.0 if is_smb else 1600.0, 250.0)
            serve = 220.0 if is_smb else 150.0

            if regime == "BOUNDED_ACRA":
                # Open-protocol discovery cuts paid CAC; ADEF cuts dispute overhead; M06 A2A trims fees; modest negotiation discount
                aov *= 0.96
                cac *= 0.62
                psp_fee *= 0.78
                fraud_disp *= 0.70
                ret_rate *= 0.88
            elif regime == "COMMODITISED_PRICE_COMPRESSION":
                # Unconstrained price-bot comparison compresses prices sharply & splits visibility spend
                aov *= 0.87
                cac *= 0.92
                fraud_disp *= 1.20

            unit_m = conventional_merchant_unit_margin(aov, cogs, ret_rate, rev_log, cac, psp_fee, fraud_disp, serve) - fixed_per_order
            margins.append(unit_m)
            if unit_m > 0:
                profitable_draws += 1

        arr = np.array(margins, dtype=float)
        return {
            "segment": segment,
            "regime": regime,
            "mean_unit_margin_minor": round(float(arr.mean()), 2),
            "p10_unit_margin_minor": round(float(np.percentile(arr, 10)), 2),
            "p90_unit_margin_minor": round(float(np.percentile(arr, 90)), 2),
            "probability_positive_margin": round(profitable_draws / n_draws, 4),
            "amortised_adaptation_cost_minor": round(fixed_per_order, 2),
        }
