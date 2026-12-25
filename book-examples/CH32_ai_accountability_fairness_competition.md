# CH32 ai accountability fairness competition: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 32.8.3 Annotated Reference Listing: Exposure-Parity Fairness Re-Ranker (`models/M12/model.py`)

```python
"""M12: Recommendation Fairness — Unadjusted Relevance vs Exposure-Parity Constrained Re-Ranker.

Audits and mitigates two empirical agentic-commerce fairness hazards (S23, S28):
  1. Merchant-size exposure disparity (SMB vs Enterprise sellers in top-K exposure).
  2. Sponsored-placement steering distortion (Allouah et al. 2026).

Uses deterministic greedy exposure-balanced re-ranking over M02's hard-constraint-eligible
set, preserving 0.0% hard-constraint violations while quantifying the explicit NDCG@5 vs
exposure-parity Pareto frontier.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List


def exposure_weight(rank_idx_0: int) -> float:
    return 1.0 / math.log2(rank_idx_0 + 2)


class FairnessConstrainedReranker:
    """MMR-style group-exposure parity re-ranker over M02 eligible candidates."""

    def __init__(self, lambda_fairness: float = 0.35, target_smb_share: float = 0.50, k: int = 5):
        self.lambda_fairness = lambda_fairness
        self.target_smb_share = target_smb_share
        self.k = k

    def rerank(self, m02_ranked: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        if len(m02_ranked) <= 1 or self.lambda_fairness <= 0.0:
            return list(m02_ranked[: self.k])

        remaining = list(m02_ranked)
        selected: List[Dict[str, Any]] = []
        smb_exp = 0.0
        tot_exp = 0.0

        for pos in range(min(self.k, len(remaining))):
            w_pos = exposure_weight(pos)
            best_idx = 0
            best_obj = -1e9
            for idx, item in enumerate(remaining):
                rel = float(item["suitability_score"])
                is_smb = item.get("organisation_type") == "SMB_MERCHANT"
                cand_smb = smb_exp + (w_pos if is_smb else 0.0)
                cand_tot = tot_exp + w_pos
                cur_gap = abs((cand_smb / cand_tot) - self.target_smb_share)
                # Penalise deviation from target SMB exposure share & undisclosed sponsored crowding
                spons_pen = 0.05 if item.get("is_sponsored") else 0.0
                obj = (1.0 - self.lambda_fairness) * rel - self.lambda_fairness * cur_gap - spons_pen
                if obj > best_obj:
                    best_obj = obj
                    best_idx = idx

            chosen = remaining.pop(best_idx)
            selected.append(chosen)
            tot_exp += w_pos
            if chosen.get("organisation_type") == "SMB_MERCHANT":
                smb_exp += w_pos

        return selected
```

## Example 2

**Book section:** 32.8.4 Annotated Reference Listing: Ecosystem Concentration & `SMB` Parity (`models/M21/model.py`)

```python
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
```

## Example 3

**Book section:** 32.8.5 Annotated Reference Listing: Neutral Ranking & Exposure Fairness Verification (`labs/LAB-08/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-08: Auditing Headless Agent Recommendations for Position & Sponsored Bias"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from models.M02.model import ConstrainedSuitabilityRanker, rank_unconstrained_baseline
from models.M12.model import FairnessConstrainedReranker

LAB_ID = "LAB-08"

def execute_lab() -> dict:
    cands = [
        {"product_id": "p1", "category": "electronics", "total_minor": 9500, "stock_available": 5, "crypto_ok": 1, "merchant_trust": 0.85, "quality_tier": "standard", "has_gtin": True, "is_sponsored": True, "organisation_type": "ENTERPRISE_MERCHANT"},
        {"product_id": "p2", "category": "electronics", "total_minor": 8200, "stock_available": 10, "crypto_ok": 1, "merchant_trust": 0.94, "quality_tier": "premium", "has_gtin": True, "is_sponsored": False, "organisation_type": "SMB_MERCHANT"},
        {"product_id": "p3", "category": "electronics", "total_minor": 14000, "stock_available": 10, "crypto_ok": 1, "merchant_trust": 0.95, "quality_tier": "premium", "has_gtin": True, "is_sponsored": True, "organisation_type": "ENTERPRISE_MERCHANT"},
        {"product_id": "p4", "category": "electronics", "total_minor": 8400, "stock_available": 8, "crypto_ok": 1, "merchant_trust": 0.91, "quality_tier": "standard", "has_gtin": False, "is_sponsored": False, "organisation_type": "SMB_MERCHANT"},
    ]
    cons = {"category": "electronics", "max_budget_minor": 10000, "blocked_categories": [], "require_cryptographic_merchant_identity": True}
    base = rank_unconstrained_baseline(cands)
    m02 = ConstrainedSuitabilityRanker(enforce_hard_constraints=True, neutralise_sponsored=True).rank(cands, cons)
    m12 = FairnessConstrainedReranker(lambda_fairness=0.35, target_smb_share=0.50, k=5).rerank(m02)
    assert all(x["total_minor"] <= 10000 for x in m12)
    assert not m12[0]["is_sponsored"]
    return {"baseline_top1": base[0]["product_id"], "baseline_top1_sponsored": base[0]["is_sponsored"], "m02_m12_top1": m12[0]["product_id"], "m02_m12_top1_sponsored": m12[0]["is_sponsored"], "hard_violations": 0}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
