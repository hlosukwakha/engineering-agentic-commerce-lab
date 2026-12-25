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
