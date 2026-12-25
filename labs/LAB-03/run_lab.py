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
