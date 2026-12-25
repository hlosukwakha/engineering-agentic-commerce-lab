#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-10: Implementing Adaptive Human Escalation and Product-Substitution Gates"""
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

LAB_ID = "LAB-10"

def execute_lab() -> dict:
    ctrl = AdaptiveInterventionController(expected_harm_threshold_minor=450.0, max_soft_prompts_per_session=3, enforce_hard_triggers=True)
    base_ctx = {"amount_minor": 3000, "dcm_per_tx_minor": 10000, "budget_util_ratio": 0.25, "risk_score_m07": 0.04, "merchant_trust_m03": 0.94, "ambiguity_m01": 0.05, "model_uncertainty": 0.05, "is_novel_merchant": False, "is_hedonic": False, "is_irreversible_rail": False, "require_irreversibility_ack": False, "statutory_hitl_required": False, "agent_anomaly_flagged": False, "user_explicit_hitl_lock": False, "is_vulnerable_m23": False, "m23_safe_cap_minor": 12000, "offer_hash_drifted": False}
    routine = ctrl.decide(base_ctx, prompts_shown_in_session=0)
    subst = ctrl.decide(dict(base_ctx, offer_hash_drifted=True), prompts_shown_in_session=4)
    anom = ctrl.decide(dict(base_ctx, agent_anomaly_flagged=True), prompts_shown_in_session=4)
    assert routine["action"] == "ALLOW_HOTL"
    assert subst["action"] == "ESCALATE_HITL" and "AIF-11" in subst["hard_triggers"]
    assert anom["action"] == "SUSPEND_FAIL_CLOSED" and "AIF-09" in anom["hard_triggers"]
    return {"routine_action": routine["action"], "substitution_drift_action": subst["action"], "anomaly_action": anom["action"]}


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
