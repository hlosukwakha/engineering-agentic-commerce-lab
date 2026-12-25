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
