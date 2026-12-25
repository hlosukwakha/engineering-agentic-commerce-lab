#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-21: Instrumenting Agentic Checkout with OpenTelemetry Traces & SLO Alerts"""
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
from observability.telemetry_service import TelemetryControlPlane

LAB_ID = "LAB-21"

def execute_lab() -> dict:
    tel = TelemetryControlPlane()
    tel.record_span("1"*32, "ACRA-C06", "reserve_budget", 12.4, attributes={"detail": "ok"})
    tel.record_span("1"*32, "ACRA-C10", "commit_ledger", 28.2, attributes={"detail": "ok"})
    tel.inc_counter("eac_enclave_policy_allows_total", 5)
    for i in range(5):
        tel.record_human_approval_telemetry(f"a_{i}", response_latency_ms=2600, human_overrode_agent=(i == 0), prompts_in_session=2)
    slos = tel.evaluate_slos()
    prom = tel.export_prometheus_text()
    assert slos["all_slos_met"] and "eac_human_override_rate 0.2" in prom
    return {"all_slos_met": slos["all_slos_met"], "enclave_p95_ms": slos["enclave_p95_latency_ms"], "human_override_rate": slos["oversight_metrics"]["human_override_rate"], "prometheus_lines": len(prom.splitlines())}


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
