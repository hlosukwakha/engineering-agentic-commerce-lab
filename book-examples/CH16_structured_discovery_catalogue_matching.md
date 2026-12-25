# CH16 structured discovery catalogue matching: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 16.5 Visualising Three-Zone Structured Discovery (`FIG-020`)

```json
{
  "merchant_id": "mrc_nl_001",
  "kyb_status": "VERIFIED",
  "cryptographic_identity_verified": true,
  "items": [
    {
      "zone1_verified": {
        "sku_id": "SKU-01",
        "gtin": "8712345678901",
        "title": "Precision Burr Coffee Grinder",
        "category": "home",
        "currency": "EUR",
        "unit_price_minor": 8000,
        "tax_bps": 2100,
        "shipping_minor": 300,
        "stock_available": 18,
        "delivery_days_p90": 2,
        "return_window_days": 14
      },
      "zone2_governance": {
        "is_sponsored": false,
        "is_hedonic": false,
        "recurring_eligible": false
      },
      "zone3_quarantined_untrusted": {
        "description_untrusted_text": "Ceramic burrs, 40 grind settings, 2-year EU warranty."
      }
    }
  ]
}
```

## Example 2

**Book section:** 16.8.6 Annotated Reference Listing: Hard-Filtered Constrained `TOPSIS` (`models/M02/model.py`)

```python
"""M02: Product Suitability and Recommendation — Biased Baseline vs Hard-Constrained TOPSIS.

Demonstrates decoupling of deterministic hard-constraint filtering (stock, budget,
blocked categories, verified merchant identity) from neutral multi-attribute utility
scoring, eliminating sponsored-steering bias and hard-constraint violations.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional


def rank_unconstrained_baseline(
    candidates: List[Dict[str, Any]],
    sponsored_boost: float = 0.35,
    position_weight: float = 0.20,
) -> List[Dict[str, Any]]:
    """Conventional storefront baseline: position + sponsored boost without hard DCM filters."""
    scored = []
    for idx, item in enumerate(candidates):
        pos_score = 1.0 / math.log2(idx + 2)
        spons_score = sponsored_boost if item.get("is_sponsored") else 0.0
        price_norm = 1.0 / (1.0 + item["total_minor"] / 10000.0)
        score = 0.45 * price_norm + position_weight * pos_score + spons_score + 0.25 * item["merchant_trust"]
        scored.append({**item, "suitability_score": round(score, 4)})
    return sorted(scored, key=lambda x: (-x["suitability_score"], x["product_id"]))


class ConstrainedSuitabilityRanker:
    """Hard-constraint deterministic filter + neutral TOPSIS multi-attribute utility ranker."""

    def __init__(
        self,
        w_price: float = 0.35,
        w_trust: float = 0.30,
        w_quality: float = 0.25,
        w_gtin: float = 0.10,
        enforce_hard_constraints: bool = True,
        neutralise_sponsored: bool = True,
    ):
        total_w = w_price + w_trust + w_quality + w_gtin
        self.w_price = w_price / total_w
        self.w_trust = w_trust / total_w
        self.w_quality = w_quality / total_w
        self.w_gtin = w_gtin / total_w
        self.enforce_hard_constraints = enforce_hard_constraints
        self.neutralise_sponsored = neutralise_sponsored

    def filter_eligible(self, candidates: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        if not self.enforce_hard_constraints:
            return list(candidates)
        max_budget = constraints.get("max_budget_minor", 10**9)
        blocked = set(constraints.get("blocked_categories", []))
        req_cat = constraints.get("category")
        req_crypto = constraints.get("require_cryptographic_merchant_identity", True)

        eligible = []
        for item in candidates:
            if item.get("stock_available", 0) <= 0:
                continue
            if item["total_minor"] > max_budget:
                continue
            if item["category"] in blocked:
                continue
            if req_cat and item["category"] != req_cat:
                continue
            if req_crypto and not item.get("crypto_ok", 1):
                continue
            eligible.append(item)
        return eligible

    def rank(self, candidates: List[Dict[str, Any]], constraints: Dict[str, Any]) -> List[Dict[str, Any]]:
        pool = self.filter_eligible(candidates, constraints)
        if not pool:
            return []

        prices = [max(1, x["total_minor"]) for x in pool]
        min_p, max_p = min(prices), max(prices)
        denom_p = max(1, max_p - min_p)

        qual_map = {"budget": 0.45, "standard": 0.75, "premium": 1.0}
        ranked = []
        for item in pool:
            p_norm = 1.0 - (item["total_minor"] - min_p) / denom_p if denom_p > 0 else 1.0
            t_norm = float(item["merchant_trust"])
            q_norm = qual_map.get(item.get("quality_tier", "standard"), 0.75)
            g_norm = 1.0 if item.get("has_gtin") else 0.0

            # TOPSIS closeness to ideal (1, 1, 1, 1) vs anti-ideal (0, 0, 0, 0)
            v = (
                self.w_price * p_norm,
                self.w_trust * t_norm,
                self.w_quality * q_norm,
                self.w_gtin * g_norm,
            )
            w_vec = (self.w_price, self.w_trust, self.w_quality, self.w_gtin)
            d_pos = math.sqrt(sum((wi - vi) ** 2 for wi, vi in zip(w_vec, v)))
            d_neg = math.sqrt(sum(vi ** 2 for vi in v))
            closeness = d_neg / (d_pos + d_neg + 1e-12)

            if not self.neutralise_sponsored and item.get("is_sponsored"):
                closeness = min(1.0, closeness + 0.15)

            ranked.append({
                **item,
                "suitability_score": round(closeness, 4),
                "observable_explanation": {
                    "price_component": round(p_norm, 3),
                    "trust_component": round(t_norm, 3),
                    "quality_component": round(q_norm, 3),
                    "gtin_grounded": bool(item.get("has_gtin")),
                    "is_sponsored": bool(item.get("is_sponsored")),
                },
            })
        return sorted(ranked, key=lambda x: (-x["suitability_score"], x["product_id"]))
```
