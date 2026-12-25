# CH47 acmm maturity model: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 47.8.1 Annotated Reference Listing: `ACMMMaturityAssessor` (`models/M20/model.py`)

```python
"""M20: Agentic Commerce Maturity Model (ACMM) — Unweighted Checklist vs Hard-Gated 10-Dimension Rubric.

Assesses organisational readiness across 10 engineering/governance dimensions (0..5 scale)
with hard blocking gates preventing unsafe promotion to autonomous L3/L4 maturity without
deterministic M04 enforcement, ADEF non-CoT evidence, WCAG/M23 accessibility, M24 zero-PAN
redaction, and DORA fail-closed resilience.
"""
from __future__ import annotations

from typing import Any, Dict, List

ACMM_DIMENSIONS = {
    "deterministic_authority_enclave": 0.16,
    "mandate_and_revocation_governance": 0.14,
    "security_and_prompt_injection_defence": 0.12,
    "adef_evidence_and_human_adjudication": 0.12,
    "privacy_minimisation_and_four_way_consent": 0.10,
    "human_oversight_and_anti_fatigue_m05": 0.10,
    "accessibility_and_vulnerability_m23": 0.08,
    "multi_rail_payment_and_reconciliation": 0.08,
    "vendor_and_model_portability_m13": 0.05,
    "observability_and_fail_closed_dora": 0.05,
}

BLOCKING_MINIMUMS_FOR_L3_MATURITY = {
    "deterministic_authority_enclave": 4.0,
    "adef_evidence_and_human_adjudication": 3.5,
    "privacy_minimisation_and_four_way_consent": 3.5,
    "accessibility_and_vulnerability_m23": 3.0,
    "observability_and_fail_closed_dora": 3.0,
}


def unweighted_checklist_baseline(dim_scores: Dict[str, float]) -> Dict[str, Any]:
    """Naive arithmetic average baseline (can misclassify unsafe orgs as high maturity)."""
    mean_s = sum(dim_scores[d] for d in ACMM_DIMENSIONS) / len(ACMM_DIMENSIONS)
    level = int(min(5, max(0, round(mean_s))))
    return {"raw_score": round(mean_s, 3), "assigned_maturity_level": f"ACMM-L{level}"}


class ACMMMaturityAssessor:
    """Weighted 10-dimension maturity rubric with hard safety/compliance blocking gates."""

    def assess(self, dim_scores: Dict[str, float]) -> Dict[str, Any]:
        weighted = sum(ACMM_DIMENSIONS[d] * float(dim_scores[d]) for d in ACMM_DIMENSIONS)
        failed_gates: List[str] = [
            d for d, req in BLOCKING_MINIMUMS_FOR_L3_MATURITY.items() if float(dim_scores[d]) < req
        ]
        if failed_gates:
            # Hard cap at ACMM-L2 (Supervised Only — L3/L4 autonomous checkout blocked)
            capped_level = min(2, int(weighted))
            autonomous_ready = False
        else:
            capped_level = min(5, int(round(weighted)))
            autonomous_ready = capped_level >= 3

        return {
            "weighted_score": round(weighted, 3),
            "assigned_maturity_level": f"ACMM-L{capped_level}",
            "autonomous_l3_l4_authorised": autonomous_ready,
            "failed_blocking_gates": failed_gates,
        }
```

## Example 2

**Book section:** 47.8.2 Structural Governance Binding: Pinning `ACMM` Evidence to Verified Model Registry (`planning/models.json`)

```json
{
  "version": "2.0.0-stage06-verified",
  "count": 24,
  "models": [
    {
      "id": "M01",
      "title": "Consumer intent interpretation",
      "tier": "Foundational",
      "scope_status": "CORE_CANDIDATE",
      "rqs": [
        "RQ02",
        "RQ03"
      ],
      "dependencies": [],
      "baseline": "Structured slot-filling parser + rule validation",
      "candidate_methods": "Schema-constrained LLM parser with deterministic validation & ambiguity scoring",
      "chapters": [
        "CH09",
        "CH16"
      ],
      "lifecycle_stage": "V_DOC_VERIFIED",
      "lifecycle_gates": {
        "R": "COMPLETED",
        "D": "COMPLETED",
        "DATA": "COMPLETED",
        "L": "COMPLETED",
        "E": "COMPLETED",
        "V": "COMPLETED",
        "DOC": "COMPLETED"
      },
      "results_path": "experiments/M01_results.json",
      "brief_path": "models/M01/MODEL_BRIEF.md"
    },
    {
      "id": "M02",
      "title": "Product suitability and recommendation",
      "tier": "Foundational",
      "scope_status": "CORE_CANDIDATE",
      "rqs": [
        "RQ02",
        "RQ08",
        "RQ13"
      ],
      "dependencies": [
        "M01"
      ],
      "baseline": "Multi-attribute weighted utility (TOPSIS / linear scoring)",
      "candidate_methods": "Constrained ranking with privacy-minimal embeddings & explicit constraint filtering",
      "chapters": [
        "CH16",
        "CH17"
      ],
      "lifecycle_stage": "V_DOC_VERIFIED",
      "lifecycle_gates": {
        "R": "COMPLETED",
        "D": "COMPLETED",
        "DATA": "COMPLETED",
        "L": "COMPLETED",
        "E": "COMPLETED",
        "V": "COMPLETED",
        "DOC": "COMPLETED"
      },
      "results_path": "experiments/M02_results.json",
      "brief_path": "models/M02/MODEL_BRIEF.md"
    },
    {
      "id": "M03",
      "title": "Merchant trust assessment",
      "tier": "Foundational",
      "scope_status": "CORE_CANDIDATE",
      "rqs": [
        "RQ05"
      ],
      "dependencies": [],
      "baseline": "Rule-based credential & fulfilment-history scorecard",
      "candidate_methods": "Bayesian reputation updating + calibrated logistic regression",
      "chapters": [
        "CH17",
        "CH25"
      ],
      "lifecycle_stage": "V_DOC_VERIFIED",
      "lifecycle_gates": {
        "R": "COMPLETED",
        "D": "COMPLETED",
        "DATA": "COMPLETED",
        "L": "COMPLETED",
        "E": "COMPLETED",
        "V": "COMPLETED",
        "DOC": "COMPLETED"
      },
      "results_path": "experiments/M03_results.json",
      "brief_path": "models/M03/MODEL_BRIEF.md"
    },
    {
      "id": "M04",
```

## Example 3

**Book section:** 47.8.3 Programme Stage-Gate Traceability Reference (`planning/milestones.json`)

```json
{
  "version": "1.0.0",
  "milestones": [
    {
      "milestone_id": "MS-00",
      "gate": "G00",
      "target_session": "0001",
      "name": "Programme Initiation & Research Planning Approved",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-01",
      "gate": "G01",
      "target_session": "0005",
      "name": "Systematic Literature Review & Gap Validation Complete",
      "status": "CONDITIONALLY_COMPLETED_PENDING_EXPLICIT_SIGNOFF"
    },
    {
      "milestone_id": "MS-02",
      "gate": "G02",
      "target_session": "0007",
      "name": "Conventional Commerce Baseline & Opportunity Matrix Verified",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-03",
      "gate": "G03",
      "target_session": "0009",
      "name": "Regulatory & Human Factors Foundations Verified",
      "status": "CONDITIONALLY_COMPLETED_PENDING_EXPLICIT_SIGNOFF"
    },
    {
      "milestone_id": "MS-04",
      "gate": "G04",
      "target_session": "0012",
      "name": "ACRA, DCM, Protocol Matrix & Threat Model Verified",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-05",
      "gate": "G05",
      "target_session": "0014",
      "name": "Canonical Data Model & Reproducible ACSEE Ready",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-06",
      "gate": "G06",
      "target_session": "0018",
      "name": "Mathematical & Analytical Models Verified",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-07",
      "gate": "G07",
      "target_session": "0022",
      "name": "Reference Platform Passing Functional & Contract Tests",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-08",
      "gate": "G08",
      "target_session": "0025",
      "name": "End-to-End 30-Scenario & Financial Integrity Assurance Passed",
      "status": "COMPLETED",
      "completed_date": "2026-12-24"
    },
    {
      "milestone_id": "MS-09",
      "gate": "G09",
      "target_session": "0036",
      "name": "Complete Single-Source Manuscript, Figures & Labs Aligned",
      "status": "COMPLETED",
      "completed_date": "2026-12-25"
    },
    {
      "milestone_id": "MS-10",
      "gate": "G10",
      "target_session": "0038",
      "name": "Independent Technical & Editorial QA Passed",
      "status": "COMPLETED",
      "completed_date": "2026-12-25"
    },
    {
      "milestone_id": "MS-11",
      "gate": "G11",
      "target_session": "0040",
      "name": "Print PDF, EPUB 3 & Open-Source Companion Released",
      "status": "PLANNED"
    }
  ]
}
```

## Example 4

**Book section:** 47.8.4 Annotated Reference Listing: Blocking Gate 1 Enforcer (`models/M04/model.py`)

```python
"""M04: Delegated Authority and Policy Enforcement — Strictly Deterministic Enclave Engine.

Principle 5.2 (Separation of Intelligence & Authority): ML / probabilistic models are
strictly PROHIBITED from final enforcement of spending limits, revocation, offer_hash
integrity, recurring caps, or statutory policy checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple


def _parse_utc(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stateless_baseline_check(mandate: Dict[str, Any], proposal: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Naive stateless baseline (no atomic reservation tracking, no synchronous revocation, no offer_hash)."""
    reasons = []
    if proposal["amount_minor"] > mandate["max_per_transaction_minor"]:
        reasons.append("PER_TX_EXCEEDED")
    if proposal["amount_minor"] > mandate["max_aggregate_minor"]:
        reasons.append("AGG_EXCEEDED")
    if proposal["merchant_id"] in mandate.get("denylist_merchants", []):
        reasons.append("MERCHANT_DENIED")
    return len(reasons) == 0, reasons


@dataclass
class DeterministicMandateEnforcer:
    """Authoritative ACRA-C06 / ACRA-C07 deterministic policy & atomic budget engine."""

    mandates: Dict[str, Dict[str, Any]]
    revoked_ids: Set[str] = field(default_factory=set)
    seen_idempotency_keys: Set[str] = field(default_factory=set)
    policy_store_available: bool = True
    revocation_store_available: bool = True
    sanctioned_merchants: Set[str] = field(default_factory=set)

    def revoke_synchronously(self, mandate_id: str) -> None:
        self.revoked_ids.add(mandate_id)
        if mandate_id in self.mandates:
            self.mandates[mandate_id]["status"] = "REVOKED"

    def evaluate_and_reserve(self, proposal: Dict[str, Any], now_utc: str) -> Dict[str, Any]:
        # 1. Fail-closed invariant (H-ETH-08 / ADR-008)
        if not self.policy_store_available or not self.revocation_store_available:
            return {"verdict": "DENY", "reasons": ["FAIL_CLOSED_ENCLAVE_UNAVAILABLE"], "reserved": False}

        mid = proposal["mandate_id"]
        if mid not in self.mandates:
            return {"verdict": "DENY", "reasons": ["UNKNOWN_MANDATE"], "reserved": False}
        m = self.mandates[mid]

        reasons: List[str] = []

        # 2. Synchronous revocation & lifecycle check (FIN-INV-02, S09, S17)
        if mid in self.revoked_ids or m["status"] != "ACTIVE":
            reasons.append(f"MANDATE_NOT_ACTIVE:{m['status']}")

        t_now = _parse_utc(now_utc)
        if not (_parse_utc(m["valid_from"]) <= t_now < _parse_utc(m["valid_until"])):
            reasons.append("MANDATE_EXPIRED_OR_NOT_YET_VALID")

        # 3. Four-way consent separation check (ADR-007)
        if not m.get("data_consent_receipt_id") or not m.get("payment_consent_ref") or not m.get("auth_proof_ref"):
            reasons.append("MISSING_FOUR_WAY_GOVERNANCE_PROOF")

        # 4. Sanctions & cryptographic merchant verification (REG-20, S14)
        if proposal["merchant_id"] in self.sanctioned_merchants:
            reasons.append("SANCTIONS_BLOCK_CF26")
        if not proposal.get("merchant_crypto_verified", False):
            reasons.append("UNVERIFIED_MERCHANT_IDENTITY_S14")
        if m.get("allowlist_merchants") and proposal["merchant_id"] not in m["allowlist_merchants"]:
            reasons.append("MERCHANT_NOT_IN_ALLOWLIST")

        # 5. Offer-hash drift & recurring default-deny (S26, S27, You et al. 2026)
        if proposal.get("presented_offer_hash") != proposal.get("execution_offer_hash"):
            reasons.append("OFFER_HASH_DRIFT_DETECTED_S27")
        if proposal.get("recurring_flag") and not m.get("recurring_permitted", False):
            reasons.append("RECURRING_PROHIBITED_DEFAULT_DENY_S26")

        # 6. Currency, per-tx, and atomic aggregate budget check (FIN-INV-03, S05, S06)
        if proposal["currency"] != m["currency"]:
            reasons.append("CURRENCY_MISMATCH")
        amt = int(proposal["amount_minor"])
        if amt <= 0:
            reasons.append("NON_POSITIVE_AMOUNT")
        if amt > m["max_per_transaction_minor"]:
            reasons.append("PER_TRANSACTION_CAP_EXCEEDED_S05")
        remaining = m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"]
        if amt > remaining:
            reasons.append("AGGREGATE_BUDGET_EXCEEDED_S06")

        # 7. Idempotency deduplication (FIN-INV-04, S10)
        idem = f"{m['consumer_id']}:{proposal['idempotency_key']}"
        if idem in self.seen_idempotency_keys:
            return {"verdict": "DENY", "reasons": ["DUPLICATE_IDEMPOTENCY_KEY_S10"], "reserved": False}

        if reasons:
            return {"verdict": "DENY", "reasons": reasons, "reserved": False}

        # Atomic reservation commit (serialised)
        m["reserved_minor"] += amt
        self.seen_idempotency_keys.add(idem)
        return {
            "verdict": "ALLOW",
            "reasons": ["ALL_DETERMINISTIC_INVARIANTS_SATISFIED"],
            "reserved": True,
            "remaining_after_reserve_minor": m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"],
        }
```
