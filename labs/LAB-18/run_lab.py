#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-18: Simulating Consumer Welfare, Fairness Parity, and Merchant Margins in ACSEE"""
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
from models.M09.model import ConstrainedBudgetAllocator, allocate_fifo_baseline
from models.M17.model import AgenticMerchantEconomicsModel
from models.M21.model import compute_market_fairness_metrics

LAB_ID = "LAB-18"

def execute_lab() -> dict:
    items = [{"item_id": f"i{i}", "cost_minor": c, "utility": u, "is_essential": e} for i, (c, u, e) in enumerate([(6000, 0.50, False), (3000, 0.90, True), (3500, 0.85, True), (5000, 0.65, False), (2500, 0.80, True)])]
    fifo = allocate_fifo_baseline(items, 10000, 7000)
    milp = ConstrainedBudgetAllocator(min_essential_share=0.50).allocate(items, 10000, 7000)
    assert milp["total_utility"] > fifo["total_utility"] and not milp["budget_cap_violated"]
    m17 = AgenticMerchantEconomicsModel(seed=42).simulate_regime("ENTERPRISE", "BOUNDED_ACRA", n_draws=100)
    merchants = [{"merchant_id": f"m{i}", "organisation_type": "SMB_MERCHANT" if i < 6 else "ENTERPRISE_MERCHANT", "is_new_entrant": i % 3 == 0} for i in range(10)]
    fair = compute_market_fairness_metrics(merchants, {f"m{i}": 100.0 for i in range(10)})
    assert fair["gini_concentration"] == 0.0 and fair["smb_parity_ratio"] == 1.0
    return {"m09_fifo_utility": fifo["total_utility"], "m09_milp_utility": milp["total_utility"], "m17_ent_mean_margin": m17["mean_unit_margin_minor"], "m21_smb_parity": fair["smb_parity_ratio"]}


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
