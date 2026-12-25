# CH36 dispute investigation assisted resolution: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 36.7 Programmatic Enforcement of `H-ETH-02` (`disputes/dispute_service.py`)

```python
def attempt_llm_binding_adjudication(self, dispute_id: str, llm_decision: str) -> Dict[str, Any]:
    return {
        "ok": False,
        "error_code": "UNILATERAL_LLM_BINDING_ADJUDICATION_PROHIBITED_H_ETH_02",
        "binding_adjudication_permitted": False,
        "required_actor": "HUMAN_ADJUDICATOR_WITH_WRITTEN_RATIONALE",
    }
```

## Example 2

**Book section:** 36.9.6 Annotated Reference Listing: `DisputeAdjudicationService` (`disputes/dispute_service.py`)

```python
"""ACRA-C14 Human-Adjudicated Dispute & ADEF Service (Section 16, ADR-009, H-ETH-02).

Integrates:
  - M14 (Dispute Classification — strictly advisory across DSP-01..DSP-17)
  - M15 (ADEF Cryptographic & S21 Evidence-Gap Verifier — strictly advisory)
  - M16 (Policy-Bounded Auto-Refund Engine — uncontested verifiable triggers ONLY)

HARD GOVERNANCE INVARIANT (H-ETH-02 / GDPR Art. 22 / Section 16):
  Unilateral LLM / automated binding denial of disputed consumer rights is STRICTLY
  PROHIBITED. Every contested claim (S20), incomplete-evidence case (S21), and
  high-value/AML exception requires named human adjudicator review with full appeal rights.
"""
from __future__ import annotations

import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M14.model import deterministic_rule_tree_baseline  # noqa: E402
from models.M15.model import ADEFDisputeAssistant  # noqa: E402
from models.M16.model import PolicyBoundedRefundEngine  # noqa: E402


class DisputeAdjudicationService:
    """Authoritative ACRA-C14 Dispute Service enforcing mandatory human adjudication."""

    def __init__(self, max_auto_refund_minor: int = 10000):
        self._lock = threading.RLock()
        self.adef_verifier = ADEFDisputeAssistant()
        self.refund_engine = PolicyBoundedRefundEngine(max_auto_refund_minor=max_auto_refund_minor)
        self.cases: Dict[str, Dict[str, Any]] = {}

    def open_dispute_case(
        self,
        dispute_id: str,
        order_id: str,
        payment_id: str,
        claim_text: str,
        adef_bundle: Dict[str, Any],
        amount_minor: int,
        net_captured_minor: int,
        is_contested: bool = True,
        trigger_type: str = "CONSUMER_CONTESTED_CLAIM",
        is_irrevocable_rail: bool = False,
        return_to_original_rail: bool = True,
        mandate_breach: bool = False,
        now_utc: str = "2026-12-24T12:00:00Z",
    ) -> Dict[str, Any]:
        """Intake a dispute, verify ADEF integrity (M15), classify advisory (M14), and route safely."""
        with self._lock:
            # 1. Verify tamper-evident ADEF bundle (M15) — catches S21 gaps, THR-24 tampering, S27 drift, CoT breaches
            adef_check = self.adef_verifier.verify_bundle(adef_bundle)

            # 2. Strictly advisory 17-class taxonomy triage (M14)
            cls_advisory = deterministic_rule_tree_baseline(
                claim_text=claim_text,
                evidence_gap=adef_check["evidence_gap_s21"],
                mandate_breach=mandate_breach,
            )

            # 3. Check M16 policy-bounded auto-refund ONLY when uncontested AND ADEF has no integrity defect
            auto_refund_res = None
            if (not is_contested) and adef_check["evidence_complete_and_valid"]:
                auto_refund_res = self.refund_engine.process({
                    "payment_id": payment_id,
                    "idempotency_key": f"disp_ref_{dispute_id}",
                    "net_captured_minor": net_captured_minor,
                    "refund_minor": amount_minor,
                    "trigger_type": trigger_type,
                    "is_contested": False,
                    "return_to_original_rail": return_to_original_rail,
                    "is_irrevocable_rail": is_irrevocable_rail,
                    "surge_backlog": False,
                })

            if auto_refund_res and auto_refund_res["auto_refunded"]:
                status = "AUTO_REFUNDED_UNCONTESTED_M16"
                requires_human = False
            else:
                status = "PENDING_HUMAN_REVIEW"
                requires_human = True

            record = {
                "dispute_id": dispute_id,
                "order_id": order_id,
                "payment_id": payment_id,
                "advisory_dispute_type": cls_advisory["advisory_dispute_type"],
                "adef_verification": adef_check,
                "evidence_gap_s21": adef_check["evidence_gap_s21"],
                "consumer_presumption_applied": adef_check["evidence_gap_s21"] or adef_check["tampering_detected"],
                "is_contested": is_contested,
                "amount_minor": amount_minor,
                "status": status,
                "requires_human_adjudicator": requires_human,
                "binding_llm_adjudication_permitted": False,  # Hard H-ETH-02 invariant
                "store_private_cot": False,                   # Hard Principle 5.8 invariant
                "auto_refund_result": auto_refund_res,
                "human_adjudicator_id": None,
                "decision_outcome": "REFUND_GRANTED" if (auto_refund_res and auto_refund_res["auto_refunded"]) else "PENDING_HUMAN_REVIEW",
                "adjudicator_rationale": None,
                "appeal_available": True,
                "appeal_history": [],
                "opened_at": now_utc,
                "resolved_at": now_utc if status == "AUTO_REFUNDED_UNCONTESTED_M16" else None,
            }
            self.cases[dispute_id] = record
            return dict(record)

    def attempt_llm_binding_adjudication(self, dispute_id: str, llm_proposed_outcome: str) -> Dict[str, Any]:
        """Explicitly rejects any attempt to allow an LLM/agent to issue a binding dispute decision (H-ETH-02)."""
        return {
            "ok": False,
            "dispute_id": dispute_id,
            "error_code": "UNILATERAL_LLM_BINDING_ADJUDICATION_PROHIBITED_H_ETH_02",
            "rejected_outcome": llm_proposed_outcome,
            "human_adjudicator_required": True,
        }

    def record_human_adjudication(
        self,
        dispute_id: str,
        human_adjudicator_id: str,
        decision_outcome: str,
        rationale: str,
        now_utc: str = "2026-12-25T11:00:00Z",
    ) -> Dict[str, Any]:
        """Authoritative human-adjudicator resolution preserving full consumer appeal rights."""
        valid_outcomes = {"REFUND_GRANTED", "PARTIAL_REMEDY", "UPHELD_WITH_APPEAL_RIGHT", "ESCALATED_EXTERNAL_ADR"}
        if not human_adjudicator_id or not human_adjudicator_id.startswith("hum_"):
            return {"ok": False, "error_code": "VALID_NAMED_HUMAN_ADJUDICATOR_REQUIRED"}
        if decision_outcome not in valid_outcomes:
            return {"ok": False, "error_code": "INVALID_DECISION_OUTCOME"}

        with self._lock:
            case = self.cases.get(dispute_id)
            if not case:
                return {"ok": False, "error_code": "DISPUTE_NOT_FOUND"}
            case["human_adjudicator_id"] = human_adjudicator_id
            case["decision_outcome"] = decision_outcome
            case["adjudicator_rationale"] = rationale
            case["status"] = "ADJUDICATED_BY_HUMAN"
            case["requires_human_adjudicator"] = False
            case["resolved_at"] = now_utc
            return {"ok": True, **dict(case)}
```

## Example 3

**Book section:** 36.9.7 Annotated Reference Listing: Accessible Human Adjudicator Workbench (`disputes/adjudicator_ui.html`)

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>EAC Human Dispute Adjudicator Workbench (ACRA-C14)</title>
  <style>
    body { font-family: system-ui, sans-serif; color: #111; background: #fff; margin: 0; padding: 1.25rem; line-height: 1.5; }
    .banner { border: 2px solid #222; background: #f4f4f4; padding: 0.75rem 1rem; margin-bottom: 1rem; }
    .card { border: 1px solid #222; padding: 1rem; margin-bottom: 1rem; }
    button { min-width: 150px; min-height: 44px; padding: 0.5rem 1rem; font-weight: 600; border: 2px solid #111; background: #f5f5f5; color: #111; }
    button:focus-visible, select:focus-visible, textarea:focus-visible { outline: 3px solid #ffbf47; }
  </style>
</head>
<body>
  <header role="banner" class="banner">
    <h1>ACRA-C14 Human Dispute Adjudicator Workbench</h1>
    <p><strong>Governance Mandate (H-ETH-02 / GDPR Art. 22):</strong> M14/M15 outputs are <em>ADVISORY ONLY</em>. Unilateral LLM binding adjudication is technically disabled. Private model chain-of-thought is never stored or displayed (<code>store_private_cot = false</code>).</p>
  </header>
  <main role="main">
    <section class="card" aria-labelledby="adef-panel">
      <h2 id="adef-panel">1. Tamper-Evident ADEF Observable Evidence Bundle (M15)</h2>
      <dl>
        <dt>Advisory Taxonomy Class (M14)</dt><dd><code>DSP-17 / DSP-01</code> (Advisory Triage Only)</dd>
        <dt>SHA-256 Hash Chain Integrity</dt><dd>Verified against enclave signing key (zero tampering)</dd>
        <dt>Offer-Hash Alignment (S27)</dt><dd><code>approved_offer_hash == execution_offer_hash</code></dd>
        <dt>Evidence Gap Status (S21)</dt><dd>Flagged explicitly; statutory burden-of-proof presumption favours consumer on incomplete merchant/PSP records</dd>
      </dl>
    </section>
    <section class="card" aria-labelledby="human-decision-panel">
      <h2 id="human-decision-panel">2. Mandatory Named Human Adjudicator Sign-Off</h2>
      <form aria-label="Human Adjudication Decision Form">
        <label for="adjudicator-id">Human Adjudicator ID (<code>hum_*</code>): </label>
        <input id="adjudicator-id" type="text" placeholder="hum_adj_01" required /><br /><br />
        <label for="outcome-select">Binding Decision Outcome: </label>
        <select id="outcome-select">
          <option value="REFUND_GRANTED">Refund Granted</option>
          <option value="PARTIAL_REMEDY">Partial Remedy</option>
          <option value="UPHELD_WITH_APPEAL_RIGHT">Upheld (Consumer Appeal &amp; External ADR Right Preserved)</option>
          <option value="ESCALATED_EXTERNAL_ADR">Escalate to External Consumer ADR / Ombudsman</option>
        </select><br /><br />
        <label for="rationale-box">Written Adjudicator Rationale: </label><br />
        <textarea id="rationale-box" rows="4" cols="60" required></textarea><br /><br />
        <button type="submit">Record Signed Human Adjudication</button>
      </form>
    </section>
  </main>
</body>
</html>
```
