# CH44 graceful degradation outage resilience: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 44.7 Concrete Code Walkthrough: Surviving a `100%` AI-Layer Blackout (`Scenario S16`)

```python
selected_model = self.model_router.select_adapter(
    principal_region=principal_region,
    adapters=self.registered_adapters,
)
if selected_model is None:
    return {
        "ok": False,
        "stage": "MODEL_OUTAGE_GRACEFUL_DEGRADE_S16",
        "fallback_mode": "L0_HUMAN_DIRECT_CHECKOUT",
        "autonomous_commit_attempted": False,
        "enclave_core_available": True,
    }
```

## Example 2

**Book section:** 44.9.2 Annotated Reference Listing: Provider-Neutral Portable Routing (`models/M13/model.py`)

```python
"""M13: Model Selection and Dependency — Static Primary vs Multi-Criteria Portable Adapter Router.

Operationalises Principle 5.7 (Vendor & Model Neutrality) and EU DORA critical
third-party ICT exit portability: routes inference across swappable model adapters
subject to residency constraints (REG-23), drift detection, outage failover (S16),
and vendor-concentration caps (HHI).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional


class StaticPrimaryRouterBaseline:
    """Static single-provider baseline without automatic failover or residency routing."""

    def __init__(self, primary_model_id: str):
        self.primary_model_id = primary_model_id

    def select(self, adapters: List[Dict[str, Any]], req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        for a in adapters:
            if a["model_version_id"] == self.primary_model_id:
                return a if a["is_healthy"] else None
        return None


class MultiCriteriaModelRouter:
    """Multi-criteria vendor-neutral router with residency, drift, failover, and HHI concentration cap."""

    def __init__(
        self,
        w_accuracy: float = 0.45,
        w_latency: float = 0.25,
        w_cost: float = 0.20,
        w_diversity: float = 0.10,
        max_vendor_share: float = 0.65,
        enforce_residency: bool = True,
        enforce_drift_quarantine: bool = True,
    ):
        self.w_accuracy = w_accuracy
        self.w_latency = w_latency
        self.w_cost = w_cost
        self.w_diversity = w_diversity
        self.max_vendor_share = max_vendor_share
        self.enforce_residency = enforce_residency
        self.enforce_drift_quarantine = enforce_drift_quarantine
        self.provider_counts: Dict[str, int] = {}
        self.total_routed: int = 0

    def select(self, adapters: List[Dict[str, Any]], req: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        eligible = [a for a in adapters if a["is_healthy"]]

        # Hard residency filter (REG-23: EU/IN/NG data localisation)
        if self.enforce_residency and req.get("required_region_prefix"):
            pref = req["required_region_prefix"]
            eligible = [a for a in eligible if a["hosting_region"].startswith(pref)]

        # Hard drift quarantine filter (avoid drifting models when nominal models exist)
        if self.enforce_drift_quarantine:
            nominal = [a for a in eligible if a["drift_status"] == "NOMINAL"]
            if nominal:
                eligible = nominal

        if not eligible:
            return None

        # Soft concentration cap (prefer under-allocated vendors once warm-up > 10 calls)
        if self.total_routed >= 10:
            under_cap = [
                a for a in eligible
                if (self.provider_counts.get(a["provider_name"], 0) / self.total_routed) < self.max_vendor_share
            ]
            if under_cap:
                eligible = under_cap

        max_lat = max(a["latency_ms"] for a in eligible) or 1.0
        max_cost = max(a["cost_per_1k_tokens_microusd"] for a in eligible) or 1.0

        best = None
        best_score = -1e9
        for a in eligible:
            acc_n = a["accuracy_score"]
            lat_n = 1.0 - (a["latency_ms"] / (max_lat + 1.0))
            cost_n = 1.0 - (a["cost_per_1k_tokens_microusd"] / (max_cost + 1.0))
            cur_share = self.provider_counts.get(a["provider_name"], 0) / max(1, self.total_routed)
            div_n = 1.0 - cur_share
            score = self.w_accuracy * acc_n + self.w_latency * lat_n + self.w_cost * cost_n + self.w_diversity * div_n
            if score > best_score:
                best_score = score
                best = a

        if best is not None:
            self.provider_counts[best["provider_name"]] = self.provider_counts.get(best["provider_name"], 0) + 1
            self.total_routed += 1
        return best
```
