"""M18: PSP Transaction Economics — Card-Only Baseline vs Multi-Rail Risk-Adjusted Margin Model.

Quantifies PSP profitability across Card Token, Instant A2A/Open Banking (ISO 20022/VRP/UPI),
and Mobile Money rails under varying A2A mix shifts, false-decline rates, VAMP dispute penalties,
and DORA compliance costs (STAKEHOLDER_BASELINE.md Section 4).
"""
from __future__ import annotations

from typing import Any, Dict

RAIL_UNIT_ECONOMICS: Dict[str, Dict[str, float]] = {
    "CARD_TOKEN": {"rev_bps": 210, "scheme_cost_bps": 145, "ops_minor": 12, "auth_prob": 0.945, "fraud_disp_bps": 18},
    "INSTANT_A2A": {"rev_bps": 45, "scheme_cost_bps": 18, "ops_minor": 6, "auth_prob": 0.955, "fraud_disp_bps": 9},
    "MOBILE_MONEY": {"rev_bps": 95, "scheme_cost_bps": 55, "ops_minor": 8, "auth_prob": 0.940, "fraud_disp_bps": 11},
}


def evaluate_psp_portfolio(
    volume_txs: int,
    mean_aov_minor: float,
    rail_shares: Dict[str, float],
    dispute_ratio: float,
    dora_compliance_fixed_minor: float = 2500000.0,
    adef_dispute_reduction: float = 0.0,
    s12_failover_auth_lift: float = 0.0,
) -> Dict[str, Any]:
    eff_dispute = dispute_ratio * (1.0 - adef_dispute_reduction)
    # Visa VAMP penalty triggers when card dispute ratio exceeds 0.9% (EV-0067)
    vamp_penalty_minor = 1800000.0 if (rail_shares.get("CARD_TOKEN", 0.0) > 0 and eff_dispute >= 0.009) else 0.0

    gross_rev = scheme_cost = ops_cost = fraud_loss = 0.0
    approved_txs = 0.0
    for r, sh in rail_shares.items():
        if sh <= 0:
            continue
        spec = RAIL_UNIT_ECONOMICS[r]
        q_r = volume_txs * sh
        p_auth = min(0.99, spec["auth_prob"] + s12_failover_auth_lift)
        q_app = q_r * p_auth
        approved_txs += q_app
        gmv_app = q_app * mean_aov_minor
        gross_rev += gmv_app * (spec["rev_bps"] / 10000.0)
        scheme_cost += gmv_app * (spec["scheme_cost_bps"] / 10000.0)
        ops_cost += q_app * spec["ops_minor"]
        fraud_loss += gmv_app * ((spec["fraud_disp_bps"] * (1.0 - adef_dispute_reduction)) / 10000.0)

    net_profit = gross_rev - scheme_cost - ops_cost - fraud_loss - dora_compliance_fixed_minor - vamp_penalty_minor
    return {
        "approved_txs": round(approved_txs, 1),
        "effective_approval_rate": round(approved_txs / max(1, volume_txs), 4),
        "gross_revenue_minor": round(gross_rev, 2),
        "net_margin_minor": round(net_profit, 2),
        "net_margin_per_approved_tx_minor": round(net_profit / max(1.0, approved_txs), 2),
        "vamp_penalty_triggered": vamp_penalty_minor > 0,
        "effective_dispute_ratio": round(eff_dispute, 5),
    }
