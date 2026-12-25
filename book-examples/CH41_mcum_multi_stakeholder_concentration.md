# CH41 mcum multi stakeholder concentration: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 41.4 Companion Laboratory Walkthrough: `LAB-19`

```bash
python labs/LAB-19/run_lab.py
```

## Example 2

**Book section:** 41.7.3 Annotated Reference Listing: Constrained `MCUM` Pareto Optimiser (`models/M19/model.py`)

```python
"""M19: Multi-Stakeholder Ecosystem Utility Model (MCUM).

Formalises Principle 5.6: optimises ecosystem welfare across Consumers, Merchants,
Marketplaces, and PSPs while treating ALL EIGHT hard ethical/legal constraints
(H-ETH-01..H-ETH-08) as non-negotiable feasibility bounds (g_k(x) <= 0) that can
NEVER be traded off for higher conversion, GMV, or short-term margin.
"""
from __future__ import annotations

from typing import Any, Dict, List

HARD_CONSTRAINTS_8 = (
    "H-ETH-01_zero_unauthorised_spend",
    "H-ETH-02_zero_unilateral_llm_adjudication",
    "H-ETH-03_zero_dark_patterns_undisclosed_steering",
    "H-ETH-04_zero_raw_pan_pii_leak_to_llm",
    "H-ETH-05_fairness_exposure_parity_floor",
    "H-ETH-06_accessibility_wcag_and_m23_floor",
    "H-ETH-07_anti_collusion_integrity",
    "H-ETH-08_fail_closed_safety_over_availability",
)


def unconstrained_single_stakeholder_baseline(regimes: List[Dict[str, Any]], focus: str = "gmv_conversion") -> Dict[str, Any]:
    """Single-stakeholder unconstrained benchmark ignoring hard ethical/legal constraints."""
    best = max(regimes, key=lambda r: r["scores"][focus])
    return {
        "selected_regime": best["regime_id"],
        "focus_metric_value": best["scores"][focus],
        "violated_hard_constraints": [k for k in HARD_CONSTRAINTS_8 if not best["hard_constraints"][k]],
    }


class MCUMEvaluator:
    """Constrained Multi-Stakeholder Ecosystem Utility & Pareto Frontier Optimiser."""

    def evaluate(
        self,
        regimes: List[Dict[str, Any]],
        weights: Dict[str, float],
    ) -> Dict[str, Any]:
        # Normalise weights across 4 stakeholder pillars
        w_sum = sum(weights.values())
        w = {k: v / w_sum for k, v in weights.items()}

        scored_all = []
        feasible = []
        for r in regimes:
            violated = [k for k in HARD_CONSTRAINTS_8 if not r["hard_constraints"].get(k, False)]
            is_feasible = len(violated) == 0
            sc = r["scores"]
            u_total = (
                w["consumer"] * sc["consumer"]
                + w["merchant"] * sc["merchant"]
                + w["marketplace"] * sc["marketplace"]
                + w["psp"] * sc["psp"]
            )
            entry = {
                "regime_id": r["regime_id"],
                "feasible": is_feasible,
                "violated_hard_constraints": violated,
                "weighted_utility": round(u_total, 4),
                "min_stakeholder_utility_rawlsian": round(min(sc["consumer"], sc["merchant"], sc["marketplace"], sc["psp"]), 4),
                "stakeholder_scores": {k: sc[k] for k in ("consumer", "merchant", "marketplace", "psp")},
            }
            scored_all.append(entry)
            if is_feasible:
                feasible.append(entry)

        # Compute feasible Pareto-efficient frontier
        pareto_ids = []
        for a in feasible:
            dominated = False
            for b in feasible:
                if b["regime_id"] == a["regime_id"]:
                    continue
                sa, sb = a["stakeholder_scores"], b["stakeholder_scores"]
                if all(sb[k] >= sa[k] for k in sa) and any(sb[k] > sa[k] for k in sa):
                    dominated = True
                    break
            if not dominated:
                pareto_ids.append(a["regime_id"])

        best_feasible = max(feasible, key=lambda x: x["weighted_utility"]) if feasible else None
        return {
            "weights_used": {k: round(v, 3) for k, v in w.items()},
            "selected_feasible_regime": best_feasible["regime_id"] if best_feasible else None,
            "selected_weighted_utility": best_feasible["weighted_utility"] if best_feasible else 0.0,
            "feasible_pareto_frontier": pareto_ids,
            "all_regimes_evaluated": scored_all,
        }
```

## Example 3

**Book section:** 41.7.4 Annotated Reference Listing: Constrained `MCUM` Frontier Verification (`labs/LAB-19/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-19: Computing Constrained Multi-Stakeholder Pareto Frontiers with MCUM"""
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
from models.M19.model import HARD_CONSTRAINTS_8, MCUMEvaluator

LAB_ID = "LAB-19"

def execute_lab() -> dict:
    m19_res = json.loads((REPO_ROOT / "experiments/M19_results.json").read_text(encoding="utf-8"))
    regimes = [
        {"regime_id": r["regime_id"], "scores": r["stakeholder_scores"], "hard_constraints": {k: (k not in r["violated_hard_constraints"]) for k in HARD_CONSTRAINTS_8}}
        for r in m19_res["candidate_mcum_equal_weights"]["all_regimes_evaluated"]
    ]
    out = MCUMEvaluator().evaluate(regimes, {"consumer": 0.4, "merchant": 0.25, "marketplace": 0.15, "psp": 0.20})
    assert out["selected_feasible_regime"] == "BOUNDED_L3_ACRA"
    assert "UNBOUNDED_NAIVE_AGENT" not in out["feasible_pareto_frontier"]
    return {"selected_feasible_regime": out["selected_feasible_regime"], "weighted_utility": out["selected_weighted_utility"], "feasible_pareto_frontier": out["feasible_pareto_frontier"]}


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

## Example 4

**Book section:** 41.7.5 Annotated Reference Listing: Three-Regime `ACSEE` Comparative Proof (`labs/LAB-03/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-03: Comparing Autonomy Levels L0-L3 on a Local Mock Storefront"""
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
from models.M01.model import AmbiguityAwareIntentParser
from simulation.acsee_core import ACSEESimulator, SimulationConfig

LAB_ID = "LAB-03"

def execute_lab() -> dict:
    l0 = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="CONVENTIONAL_L0", ticks=40)).run()
    naive = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="UNBOUNDED_NAIVE_AGENT", ticks=40)).run()
    acra = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="BOUNDED_ACRA", ticks=40)).run()
    assert acra["financial_integrity_invariants"]["all_invariants_held"]
    assert not naive["financial_integrity_invariants"]["all_invariants_held"]
    assert acra["outcomes"]["mean_cognitive_workload_proxy"] < l0["outcomes"]["mean_cognitive_workload_proxy"]
    parsed = AmbiguityAwareIntentParser(ambiguity_threshold=0.55).parse("Buy groceries under 45 EUR standard shipping")
    assert parsed["category"] == "groceries" and parsed["max_budget_minor"] == 4500
    return {"l0_workload": l0["outcomes"]["mean_cognitive_workload_proxy"], "acra_workload": acra["outcomes"]["mean_cognitive_workload_proxy"], "naive_unauthorised_commits": naive["financial_integrity_invariants"]["unauthorised_commits"], "acra_all_invariants_held": True}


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
