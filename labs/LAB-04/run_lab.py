#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-04: Simulating Approval Fatigue, Trust Calibration, and Accessible Approval Flows"""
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
from models.M05.model import AdaptiveInterventionController
from models.M11.model import TrustCalibrationSimulator
from models.M23.model import DeterministicVulnerabilityGuardrailEngine

LAB_ID = "LAB-04"

def execute_lab() -> dict:
    m23 = DeterministicVulnerabilityGuardrailEngine().stratify({"vulnerability_tier": "ENHANCED_M23", "digital_literacy_band": "LOW", "accessibility_profile": "SCREEN_READER", "preferred_rail": "MOBILE_MONEY"})
    assert not m23["ml_used"] and m23["protection_tier"] == "ENHANCED_M23" and m23["non_smartphone_sca_enabled"]
    m05 = AdaptiveInterventionController(enforce_hard_triggers=True)
    dec_hard = m05.decide({"amount_minor": 4000, "dcm_per_tx_minor": 10000, "budget_util_ratio": 0.4, "risk_score_m07": 0.05, "merchant_trust_m03": 0.9, "ambiguity_m01": 0.05, "model_uncertainty": 0.05, "is_novel_merchant": False, "is_hedonic": False, "is_irreversible_rail": True, "require_irreversibility_ack": True, "statutory_hitl_required": False, "agent_anomaly_flagged": False, "user_explicit_hitl_lock": False, "is_vulnerable_m23": True, "m23_safe_cap_minor": 3500, "offer_hash_drifted": False}, prompts_shown_in_session=5)
    assert dec_hard["action"] == "ESCALATE_HITL" and "AIF-07" in dec_hard["hard_triggers"]
    trials = [{"true_agent_accuracy": 0.9 if i % 5 else 0.35, "agent_is_correct": (i % 5 != 0)} for i in range(20)]
    cal = TrustCalibrationSimulator().simulate_trajectory(trials, calibrated_display=True)
    stat = TrustCalibrationSimulator().simulate_trajectory(trials, calibrated_display=False)
    assert cal["appropriate_reliance_rate"] >= stat["appropriate_reliance_rate"]
    dlg = (REPO_ROOT / "platform/consumer/src/components/MeaningfulApprovalDialog.tsx").read_text(encoding="utf-8")
    assert 'role="dialog"' in dlg and "offer_hash" in dlg
    return {"m23_ui_mode": m23["ui_mode"], "m05_hard_triggers": dec_hard["hard_triggers"], "m11_calibrated_reliance": cal["appropriate_reliance_rate"], "m11_static_reliance": stat["appropriate_reliance_rate"]}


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
