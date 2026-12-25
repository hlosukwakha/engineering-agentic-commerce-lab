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
                lines.append(f"# TYPE {k} counter")
                lines.append(f"{k} {v}")
            all_gauges = {
                **self.gauges,
                "eac_human_override_rate": ov["human_override_rate"],
                "eac_approval_latency_p50_ms": ov["approval_latency_p50_ms"],
                "eac_approval_latency_p95_ms": ov["approval_latency_p95_ms"],
                "eac_rubber_stamp_alert": 1.0 if ov["rubber_stamp_alert"] else 0.0,
            }
            for k, v in sorted(all_gauges.items()):
                lines.append(f"# TYPE {k} gauge")
                lines.append(f"{k} {v}")
            return "\n".join(lines) + "\n"
