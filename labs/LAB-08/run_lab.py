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
