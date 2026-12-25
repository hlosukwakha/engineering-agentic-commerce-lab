#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-07: Swapping Foundation Model Adapters & Testing Deterministic Fallback"""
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
from agents.agent_runtime import CommerceAgentRuntime

LAB_ID = "LAB-07"

def execute_lab() -> dict:
    rt = CommerceAgentRuntime("agt_lab07")
    p1 = rt.select_model_adapter(required_region_prefix="EU-")
    assert p1["status"] == "ADAPTER_SELECTED"
    rt.adapters[0].is_healthy = False
    p2 = rt.select_model_adapter(required_region_prefix="EU-")
    assert p2["status"] == "ADAPTER_SELECTED" and p2["adapter"]["model_version_id"] == "mdl_mock_v2"
    rt.adapters[1].is_healthy = False
    p3 = rt.select_model_adapter(required_region_prefix="EU-")
    assert p3["status"] == "GRACEFUL_DEGRADE_L0_HUMAN_CHECKOUT_S16"
    return {"primary_selected": p1["adapter"]["model_version_id"], "failover_selected": p2["adapter"]["model_version_id"], "total_outage_status": p3["status"]}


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
