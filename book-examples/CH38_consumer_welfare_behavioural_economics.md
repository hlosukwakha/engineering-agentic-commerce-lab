# CH38 consumer welfare behavioural economics: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 38.8.2 Annotated Reference Listing: Exact 0-1 `MILP` Household Allocator (`models/M09/model.py`)

```python
"""M09: Consumer Spending and Budget Allocation — Greedy FIFO vs Exact Constrained MILP.

Allocates bounded DCM aggregate consumer budgets across competing shopping tasks
maximising consumer utility while respecting hard per-transaction/aggregate caps
and essential-category reserve constraints.
"""
from __future__ import annotations

from typing import Any, Dict, List
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp


def allocate_fifo_baseline(
    items: List[Dict[str, Any]],
    aggregate_budget_minor: int,
    per_tx_cap_minor: int,
) -> Dict[str, Any]:
    """Simple deterministic FIFO arrival-order spending cap baseline."""
    selected = []
    spent = 0
    for it in items:
        cost = int(it["cost_minor"])
        if cost <= per_tx_cap_minor and spent + cost <= aggregate_budget_minor:
            selected.append(it)
            spent += cost
    return {
        "selected_ids": [x["item_id"] for x in selected],
        "total_utility": round(sum(x["utility"] for x in selected), 4),
        "total_spend_minor": spent,
        "essential_spend_minor": sum(x["cost_minor"] for x in selected if x["is_essential"]),
        "essential_count": sum(1 for x in selected if x["is_essential"]),
        "budget_cap_violated": (spent > aggregate_budget_minor) or any(x["cost_minor"] > per_tx_cap_minor for x in selected),
    }


class ConstrainedBudgetAllocator:
    """Exact 0-1 integer linear programme (scipy.optimize.milp) under hard DCM & essential-reserve bounds."""

    def __init__(self, min_essential_share: float = 0.0):
        self.min_essential_share = min_essential_share

    def allocate(
        self,
        items: List[Dict[str, Any]],
        aggregate_budget_minor: int,
        per_tx_cap_minor: int,
    ) -> Dict[str, Any]:
        # Hard pre-filter: items exceeding per_tx_cap_minor are strictly inadmissible
        admissible = [it for it in items if 0 < int(it["cost_minor"]) <= per_tx_cap_minor]
        n = len(admissible)
        if n == 0 or aggregate_budget_minor <= 0:
            return {
                "selected_ids": [], "total_utility": 0.0, "total_spend_minor": 0,
                "essential_spend_minor": 0, "essential_count": 0, "budget_cap_violated": False,
            }

        costs = np.array([int(it["cost_minor"]) for it in admissible], dtype=float)
        ess = np.array([1.0 if it["is_essential"] else 0.0 for it in admissible], dtype=float)
        # Small priority bonus for essential items when reserve > 0
        utils = np.array([float(it["utility"]) * (1.0 + 0.15 * self.min_essential_share * e) for it, e in zip(admissible, ess)], dtype=float)

        # Objective: minimise -utils^T x
        c_obj = -utils
        integrality = np.ones(n, dtype=int)
        bounds = Bounds(lb=np.zeros(n), ub=np.ones(n))

        constraints = [LinearConstraint(costs.reshape(1, -1), lb=-np.inf, ub=float(aggregate_budget_minor))]

        # Optional essential-category spending floor: sum(ess_i * cost_i * x_i) >= share * sum(cost_i * x_i)
        # Equivalent to: sum((share - ess_i) * cost_i * x_i) <= 0
        if self.min_essential_share > 0.0 and ess.sum() > 0:
            ess_row = ((self.min_essential_share - ess) * costs).reshape(1, -1)
            constraints.append(LinearConstraint(ess_row, lb=-np.inf, ub=0.0))

        res = milp(c=c_obj, integrality=integrality, bounds=bounds, constraints=constraints)
        if not res.success or res.x is None:
            # Safe deterministic fallback (never violates budget)
            return allocate_fifo_baseline(admissible, aggregate_budget_minor, per_tx_cap_minor)

        chosen = [admissible[i] for i in range(n) if res.x[i] > 0.5]
        spent = sum(int(x["cost_minor"]) for x in chosen)
        return {
            "selected_ids": [x["item_id"] for x in chosen],
            "total_utility": round(sum(float(x["utility"]) for x in chosen), 4),
            "total_spend_minor": spent,
            "essential_spend_minor": sum(int(x["cost_minor"]) for x in chosen if x["is_essential"]),
            "essential_count": sum(1 for x in chosen if x["is_essential"]),
            "budget_cap_violated": (spent > aggregate_budget_minor) or any(int(x["cost_minor"]) > per_tx_cap_minor for x in chosen),
        }
```

## Example 2

**Book section:** 38.8.3 Annotated Reference Listing: Trust-Calibration Welfare Simulator (`models/M11/model.py`)

```python
"""M11: Consumer Trust Calibration — Static Confidence Baseline vs Dynamic Calibration Model.

Models dynamic consumer reliance calibration (Lee & See 2004; Dietvorst et al. 2015;
Balaskas 2026) comparing:
  - Static Overconfident Display (no uncertainty cue, no post-error transparency) -> misuse
    on errors followed by steep algorithm aversion (disuse) after a salient error.
  - Calibrated Uncertainty + Observable Rationale Display -> aligns simulated user reliance
    with true agent reliability (minimising ECE, misuse, and post-error disuse).

NOTE (DEC-005): Computational behavioural model over synthetic consumer personas; NOT human trials.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List


class TrustCalibrationSimulator:
    """State-space trust & reliance dynamics with asymmetric negative-error updating."""

    def __init__(
        self,
        initial_trust: float = 0.72,
        alpha_pos: float = 0.06,
        alpha_neg_unexplained: float = 0.32,
        alpha_neg_calibrated_with_undo: float = 0.14,
    ):
        self.initial_trust = initial_trust
        self.alpha_pos = alpha_pos
        self.alpha_neg_unexplained = alpha_neg_unexplained
        self.alpha_neg_calibrated_with_undo = alpha_neg_calibrated_with_undo

    def simulate_trajectory(
        self,
        trials: List[Dict[str, Any]],
        calibrated_display: bool = True,
    ) -> Dict[str, Any]:
        trust = self.initial_trust
        relied_probs: List[float] = []
        true_accs: List[float] = []
        misuse_count = 0
        disuse_count = 0
        appropriate_count = 0
        post_error_relied = []
        saw_error = False

        for t in trials:
            true_p = float(t["true_agent_accuracy"])
            is_correct = bool(t["agent_is_correct"])
            # Static display hides uncertainty (always shows confident ~0.92); calibrated shows true_p + cue
            displayed_conf = true_p if calibrated_display else 0.92
            # Reliance probability combines dynamic trust state and displayed confidence cue
            p_rely = max(0.02, min(0.98, 0.55 * trust + 0.45 * displayed_conf if calibrated_display else 0.75 * trust + 0.25 * displayed_conf))
            user_relies = p_rely >= 0.55

            relied_probs.append(p_rely)
            true_accs.append(1.0 if is_correct else 0.0)
            if saw_error:
                post_error_relied.append(1.0 if user_relies else 0.0)

            if user_relies and is_correct:
                appropriate_count += 1
            elif (not user_relies) and (not is_correct):
                appropriate_count += 1
            elif user_relies and (not is_correct):
                misuse_count += 1
            else:
                disuse_count += 1

            # Asymmetric trust state update (algorithm aversion after salient errors)
            if is_correct:
                trust = min(0.98, trust + self.alpha_pos * (1.0 - trust))
            else:
                saw_error = True
                decay = self.alpha_neg_calibrated_with_undo if calibrated_display else self.alpha_neg_unexplained
                trust = max(0.05, trust * (1.0 - decay))

        n = max(1, len(trials))
        brier = sum((p - y) ** 2 for p, y in zip(relied_probs, true_accs)) / n
        cal_gap = abs(sum(relied_probs) / n - sum(true_accs) / n)
        return {
            "appropriate_reliance_rate": round(appropriate_count / n, 4),
            "misuse_rate_error_following": round(misuse_count / n, 4),
            "disuse_rate_under_reliance": round(disuse_count / n, 4),
            "reliance_brier_score": round(brier, 4),
            "mean_calibration_gap": round(cal_gap, 4),
            "post_error_reliance_rate": round(sum(post_error_relied) / max(1, len(post_error_relied)), 4),
            "final_trust_state": round(trust, 4),
        }
```
