#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-02: Scoring the Commerce Lifecycle with the Agentic Opportunity Matrix"""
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
import csv
from models.M20.model import ACMMMaturityAssessor

LAB_ID = "LAB-02"

def execute_lab() -> dict:
    with open(REPO_ROOT / "architecture/conventional/AGENTIC_OPPORTUNITY_MATRIX.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 27
    l0_cnt = sum(1 for r in rows if r["opportunity_tier"] == "RETAIN_DETERMINISTIC_AUTOMATION")
    det_core_cnt = sum(1 for r in rows if r["opportunity_tier"] == "DETERMINISTIC_CORE_WITH_ASSISTIVE_L1")
    high_val_cnt = sum(1 for r in rows if r["opportunity_tier"] == "HIGH_VALUE_AGENTIC_CANDIDATE")
    assert l0_cnt == 5 and det_core_cnt == 9 and high_val_cnt == 7
    acmm = ACMMMaturityAssessor().assess({
        "deterministic_authority_enclave": 2.0, "mandate_and_revocation_governance": 2.5,
        "security_and_prompt_injection_defence": 3.5, "adef_evidence_and_human_adjudication": 2.0,
        "privacy_minimisation_and_four_way_consent": 2.5, "human_oversight_and_anti_fatigue_m05": 4.0,
        "accessibility_and_vulnerability_m23": 3.5, "multi_rail_payment_and_reconciliation": 4.0,
        "vendor_and_model_portability_m13": 4.0, "observability_and_fail_closed_dora": 3.5,
    })
    assert not acmm["autonomous_l3_l4_authorised"]
    return {"functions_scored": len(rows), "retain_deterministic_l0": l0_cnt, "deterministic_core_l1": det_core_cnt, "high_value_agentic": high_val_cnt, "acmm_unsafe_org_level": acmm["assigned_maturity_level"]}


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
