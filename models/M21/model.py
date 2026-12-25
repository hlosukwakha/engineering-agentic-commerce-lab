"""M21: Merchant Visibility and Market Fairness — Closed Gatekeeper vs Open-Protocol ACRA.

Quantifies market-level seller visibility concentration (Gini coefficient, HHI,
top-5 seller share, SMB impression share, and new-entrant discovery rate) across
platform regimes (DEC-017; RQ11, RQ13; Zhao & Kang 2026).
"""
from __future__ import annotations

from typing import Any, Dict, List
import numpy as np


def gini_coefficient(values: List[float]) -> float:
    arr = np.sort(np.array(values, dtype=float))
    n = len(arr)
    if n == 0 or arr.sum() <= 0:
        return 0.0
    idx = np.arange(1, n + 1)
    return round(float((2.0 * np.sum(idx * arr)) / (n * np.sum(arr)) - (n + 1.0) / n), 4)


def hhi_index(values: List[float]) -> float:
    arr = np.array(values, dtype=float)
    tot = arr.sum()
    if tot <= 0:
        return 0.0
    shares = arr / tot
    return round(float(np.sum(shares ** 2)), 4)


def compute_market_fairness_metrics(merchants: List[Dict[str, Any]], impressions: Dict[str, float]) -> Dict[str, Any]:
    vals = [float(impressions.get(m["merchant_id"], 0.0)) for m in merchants]
    tot = sum(vals) or 1.0
    sorted_vals = sorted(vals, reverse=True)
    top5_share = sum(sorted_vals[:5]) / tot
    smb_imp = sum(impressions.get(m["merchant_id"], 0.0) for m in merchants if m["organisation_type"] == "SMB_MERCHANT")
    smb_pop = sum(1 for m in merchants if m["organisation_type"] == "SMB_MERCHANT") / max(1, len(merchants))
    new_ent_discovered = sum(1 for m in merchants if m["is_new_entrant"] and impressions.get(m["merchant_id"], 0.0) > 0)
    new_ent_total = sum(1 for m in merchants if m["is_new_entrant"])
    return {
        "gini_concentration": gini_coefficient(vals),
        "hhi_concentration": hhi_index(vals),
        "top5_merchant_share": round(top5_share, 4),
        "smb_impression_share": round(smb_imp / tot, 4),
        "smb_population_share": round(smb_pop, 4),
        "smb_parity_ratio": round((smb_imp / tot) / max(1e-6, smb_pop), 4),
        "new_entrant_discovery_rate": round(new_ent_discovered / max(1, new_ent_total), 4),
    }
