# CH43 observability tracing slos drift: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 43.5 Companion Laboratory Walkthrough: `LAB-21`

```bash
python labs/LAB-21/run_lab.py
```

## Example 2

**Book section:** Inside `TelemetryControlPlane.record_span()` (`observability/telemetry_service.py`)

```python
def _scrub(value: Any) -> Any:
    if isinstance(value, str):
        return PAN_RE.sub("[REDACTED_PAN]", value)
    return value
```

## Example 3

**Book section:** 43.8 Prometheus Exposition Format & `7`-Panel Grafana Control Plane

```text
# HELP eac_unauthorised_commits_total Count of unauthorised commits (SLO-FIN-01 target == 0)
# TYPE eac_unauthorised_commits_total counter
eac_unauthorised_commits_total 0
# HELP eac_ledger_imbalance_minor Global double-entry ledger imbalance (SLO-FIN-02 target == 0.0)
# TYPE eac_ledger_imbalance_minor gauge
eac_ledger_imbalance_minor 0.0
# HELP eac_adef_chain_integrity ADEF SHA-256 chain validity 1.0=valid 0.0=broken (SLO-EVID-01)
# TYPE eac_adef_chain_integrity gauge
eac_adef_chain_integrity 1.0
# HELP eac_human_override_rate Human override ratio on escalated HITL prompts (IMDA MGF v1.5)
# TYPE eac_human_override_rate gauge
eac_human_override_rate 0.2
# HELP eac_rubber_stamp_alert 1.0 if p50 < 800ms or override_rate < 0.02 over >=5 approvals
# TYPE eac_rubber_stamp_alert gauge
eac_rubber_stamp_alert 0.0
```

## Example 4

**Book section:** 43.9.2 Annotated Production Telemetry Specifications (`slo_definitions.yaml`, `otel-collector-config.yaml`, `prometheus.yml`)

```yaml
# observability/slo_definitions.yaml
# EAC-2026 Service Level Indicators & Objectives (ACRA-C15 / EU DORA / ADR-010)
version: "1.0.0"
updated: "2026-12-24"
safety_over_availability_rule: "Principle 5.4 / H-ETH-08: Financial integrity and policy safety ALWAYS override availability."

slos:
  - id: SLO-FIN-01
    metric: eac_unauthorised_commits_total
    target: "== 0"
    severity: CRITICAL_PAGE
    action: "Trip global L3/L4 circuit breaker immediately; enter Incident Runbook S30."
  - id: SLO-FIN-02
    metric: eac_ledger_imbalance_minor
    target: "== 0"
    severity: CRITICAL_PAGE
    action: "Freeze automated settlement release; execute Incident Runbook S29."
  - id: SLO-EVID-01
    metric: eac_adef_chain_integrity
    target: "== 1.0"
    severity: CRITICAL_PAGE
    action: "Halt financially consequential commits fail-closed; forensic audit THR-24."
  - id: SLO-LAT-01
    metric: enclave_p95_latency_ms
    target: "<= 250.0"
    severity: WARNING
    action: "Inspect PostgreSQL lock contention and Redis revocation latency."
  - id: SLO-HF-01
    metric: eac_rubber_stamp_alert
    target: "== 0"
    severity: WARNING
    action: "IMDA MGF v1.5 alert: tune M05 fatigue penalty or pause low-stakes prompts (S24)."
```

## Example 5

**Book section:** 43.9.2 Annotated Production Telemetry Specifications (`slo_definitions.yaml`, `otel-collector-config.yaml`, `prometheus.yml`)

```yaml
# infrastructure/otel-collector-config.yaml
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
      http:
        endpoint: 0.0.0.0:4318

processors:
  batch:
    timeout: 2s

exporters:
  prometheus:
    endpoint: "0.0.0.0:8889"
  debug:
    verbosity: basic

service:
  pipelines:
    traces:
      receivers: [otlp]
      processors: [batch]
      exporters: [debug]
    metrics:
      receivers: [otlp]
      processors: [batch]
      exporters: [prometheus]
```

## Example 6

**Book section:** 43.9.2 Annotated Production Telemetry Specifications (`slo_definitions.yaml`, `otel-collector-config.yaml`, `prometheus.yml`)

```yaml
# infrastructure/prometheus.yml
global:
  scrape_interval: 10s
  evaluation_interval: 10s

scrape_configs:
  - job_name: "eac-otel-collector"
    static_configs:
      - targets: ["otel-collector:8889"]
```

## Example 7

**Book section:** 43.9.3 Annotated Reference Listing: `TelemetryControlPlane` (`observability/telemetry_service.py`)

```python
"""ACRA-C15 OpenTelemetry Observability, Anti-Fatigue Telemetry & SLO Evaluator (ADR-010).

Provides vendor-neutral instrumentation across all ACRA trust boundaries:
  - Structured OpenTelemetry-compatible span recording (zero raw PANs / zero PII)
  - Singapore IMDA MGF v1.5 human-oversight anti-automation-bias telemetry:
      * human override rate (`eac_human_override_rate`)
      * approval response latency p50/p95 (`eac_approval_latency_ms`)
      * rubber-stamping early warning (`rubber_stamp_alert`)
  - Prometheus text exposition exporter (`export_prometheus_text`)
  - Automated SLI/SLO & fail-closed circuit-breaker evaluator (`evaluate_slos`)
"""
from __future__ import annotations

import hashlib
import re
import threading
from typing import Any, Dict, List
import numpy as np

PAN_RE = re.compile(r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14})\b")


class TelemetryControlPlane:
    """Vendor-neutral OTel span recorder & Prometheus metrics exporter (ACRA-C15)."""

    def __init__(self):
        self._lock = threading.RLock()
        self.spans: List[Dict[str, Any]] = []
        self.approval_events: List[Dict[str, Any]] = []
        self.counters: Dict[str, int] = {
            "eac_enclave_policy_allows_total": 0,
            "eac_enclave_policy_denials_total": 0,
            "eac_m08_anomaly_suspensions_total": 0,
            "eac_m13_model_failovers_total": 0,
            "eac_s17_kill_switch_revocations_total": 0,
            "eac_unauthorised_commits_total": 0,
        }
        self.gauges: Dict[str, float] = {
            "eac_ledger_imbalance_minor": 0.0,
            "eac_s29_reconciliation_variance_minor": 0.0,
            "eac_adef_chain_integrity": 1.0,
        }

    def record_span(
        self,
        trace_id: str,
        component_id: str,
        operation: str,
        latency_ms: float,
        status: str = "OK",
        attributes: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        # Strictly scrub any accidental PAN string from telemetry attributes (PBD-01)
        safe_attrs = {}
        for k, v in (attributes or {}).items():
            safe_attrs[k] = PAN_RE.sub("[REDACTED_PAN]", str(v)) if isinstance(v, str) else v

        span_id = hashlib.sha256(f"{trace_id}:{component_id}:{operation}:{len(self.spans)}".encode()).hexdigest()[:16]
        span = {
            "trace_id": trace_id,
            "span_id": span_id,
            "component_id": component_id,
            "operation": operation,
            "latency_ms": round(float(latency_ms), 3),
            "status": status,
            "attributes": safe_attrs,
        }
        with self._lock:
            self.spans.append(span)
        return span

    def record_human_approval_telemetry(
        self,
        approval_id: str,
        response_latency_ms: int,
        human_overrode_agent: bool,
        prompts_in_session: int,
    ) -> None:
        """Record Singapore IMDA MGF v1.5 anti-automation-bias oversight telemetry."""
        with self._lock:
            self.approval_events.append({
                "approval_id": approval_id,
                "response_latency_ms": int(response_latency_ms),
                "human_overrode_agent": bool(human_overrode_agent),
                "prompts_in_session": int(prompts_in_session),
            })

    def inc_counter(self, name: str, delta: int = 1) -> None:
        with self._lock:
            self.counters[name] = self.counters.get(name, 0) + int(delta)

    def set_gauge(self, name: str, value: float) -> None:
        with self._lock:
            self.gauges[name] = float(value)

    def compute_oversight_metrics(self) -> Dict[str, Any]:
        with self._lock:
            if not self.approval_events:
                return {
                    "approvals_recorded": 0,
                    "human_override_rate": 0.0,
                    "approval_latency_p50_ms": 0.0,
                    "approval_latency_p95_ms": 0.0,
                    "rubber_stamp_alert": False,
                }
            lats = np.array([e["response_latency_ms"] for e in self.approval_events], dtype=float)
            ov_rate = float(np.mean([1.0 if e["human_overrode_agent"] else 0.0 for e in self.approval_events]))
            p50 = float(np.percentile(lats, 50))
            p95 = float(np.percentile(lats, 95))
            # IMDA MGF v1.5 rubber-stamp early warning: median review < 800ms OR override rate < 2% across >= 5 prompts
            rubber_alert = (len(self.approval_events) >= 5) and (p50 < 800.0 or ov_rate < 0.02)
            return {
                "approvals_recorded": len(self.approval_events),
                "human_override_rate": round(ov_rate, 4),
                "approval_latency_p50_ms": round(p50, 2),
                "approval_latency_p95_ms": round(p95, 2),
                "rubber_stamp_alert": rubber_alert,
            }

    def evaluate_slos(self) -> Dict[str, Any]:
        with self._lock:
            ov = self.compute_oversight_metrics()
            enclave_lats = [s["latency_ms"] for s in self.spans if s["component_id"] in {"ACRA-C06", "ACRA-C07", "ACRA-C10"}]
            p95_enclave = float(np.percentile(enclave_lats, 95)) if enclave_lats else 0.0

            checks = {
                "slo_zero_unauthorised_commits": self.counters["eac_unauthorised_commits_total"] == 0,
                "slo_zero_ledger_imbalance": self.gauges["eac_ledger_imbalance_minor"] == 0.0,
                "slo_adef_chain_integrity": self.gauges["eac_adef_chain_integrity"] == 1.0,
                "slo_enclave_p95_latency_under_250ms": p95_enclave <= 250.0,
                "slo_no_rubber_stamping_alert": not ov["rubber_stamp_alert"],
            }
            return {
                "all_slos_met": all(checks.values()),
                "checks": checks,
                "enclave_p95_latency_ms": round(p95_enclave, 2),
                "oversight_metrics": ov,
            }

    def export_prometheus_text(self) -> str:
        """Export metrics in standard Prometheus text exposition format 0.0.4."""
        with self._lock:
            ov = self.compute_oversight_metrics()
            lines: List[str] = []
            for k, v in sorted(self.counters.items()):
```

## Example 8

**Book section:** 43.9.4 Annotated Reference Listing: OpenTelemetry & `IMDA MGF v1.5` SLO Check (`labs/LAB-21/run_lab.py`)

```python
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
```

## Example 9

**Book section:** 43.9.5 Annotated Reference Listing: `7`-Panel Operational Control Plane (`grafana_dashboard.json`)

```json
{
  "uid": "eac-acra-control-plane",
  "title": "EAC-2026 Agentic Commerce Control Plane (ACRA-C15)",
  "schemaVersion": 39,
  "version": 1,
  "refresh": "10s",
  "tags": [
    "eac-2026",
    "acra",
    "dora",
    "imda-mgf"
  ],
  "panels": [
    {
      "id": 1,
      "type": "stat",
      "title": "Ledger Imbalance (Must = 0)",
      "targets": [
        {
          "expr": "eac_ledger_imbalance_minor"
        }
      ]
    },
    {
      "id": 2,
      "type": "stat",
      "title": "ADEF Hash-Chain Integrity (Must = 1)",
      "targets": [
        {
          "expr": "eac_adef_chain_integrity"
        }
      ]
    },
    {
      "id": 3,
      "type": "timeseries",
      "title": "Enclave Policy Allows vs Denials",
      "targets": [
        {
          "expr": "rate(eac_enclave_policy_allows_total[5m])"
        },
        {
          "expr": "rate(eac_enclave_policy_denials_total[5m])"
        }
      ]
    },
    {
      "id": 4,
      "type": "gauge",
      "title": "Human Override Rate (IMDA MGF v1.5 Anti-Fatigue)",
      "targets": [
        {
          "expr": "eac_human_override_rate"
        }
      ]
    },
    {
      "id": 5,
      "type": "timeseries",
      "title": "Approval Review Latency p50/p95 (ms)",
      "targets": [
        {
          "expr": "eac_approval_latency_p50_ms"
        },
        {
          "expr": "eac_approval_latency_p95_ms"
        }
      ]
    },
    {
      "id": 6,
      "type": "stat",
      "title": "S29 Reconciliation Variance (minor units)",
      "targets": [
        {
          "expr": "eac_s29_reconciliation_variance_minor"
        }
      ]
    },
    {
      "id": 7,
      "type": "timeseries",
      "title": "M08 Anomaly Suspensions & M13 Model Failovers",
      "targets": [
        {
          "expr": "eac_m08_anomaly_suspensions_total"
        },
        {
          "expr": "eac_m13_model_failovers_total"
        }
```
