#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-23: Conducting an ACMM Organisational Readiness & Accessibility Assessment"""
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
from models.M20.model import ACMMMaturityAssessor
from models.M23.model import DeterministicVulnerabilityGuardrailEngine

LAB_ID = "LAB-23"

def execute_lab() -> dict:
    assessor = ACMMMaturityAssessor()
    target = assessor.assess({
        "deterministic_authority_enclave": 4.8, "mandate_and_revocation_governance": 4.6,
        "security_and_prompt_injection_defence": 4.5, "adef_evidence_and_human_adjudication": 4.6,
        "privacy_minimisation_and_four_way_consent": 4.7, "human_oversight_and_anti_fatigue_m05": 4.4,
        "accessibility_and_vulnerability_m23": 4.3, "multi_rail_payment_and_reconciliation": 4.5,
        "vendor_and_model_portability_m13": 4.5, "observability_and_fail_closed_dora": 4.4,
    })
    assert target["autonomous_l3_l4_authorised"] and target["assigned_maturity_level"] == "ACMM-L5"
    m23 = DeterministicVulnerabilityGuardrailEngine()
    profiles = [
        {"vulnerability_tier": "ENHANCED_M23", "digital_literacy_band": "LOW", "accessibility_profile": "LOW_BANDWIDTH_MOBILE", "preferred_rail": "MOBILE_MONEY"},
        {"vulnerability_tier": "STANDARD", "digital_literacy_band": "HIGH", "accessibility_profile": "SCREEN_READER", "preferred_rail": "OPEN_BANKING_VRP"},
    ]
    outs = [m23.stratify(p) for p in profiles]
    assert all(o["require_irreversible_rail_hitl"] and not o["ml_used"] for o in outs)
    return {"acmm_target_level": target["assigned_maturity_level"], "acmm_failed_gates": len(target["failed_blocking_gates"]), "m23_profiles_protected": len(outs)}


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
