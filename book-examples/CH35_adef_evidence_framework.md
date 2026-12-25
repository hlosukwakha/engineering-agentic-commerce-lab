# CH35 adef evidence framework: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 35.4 Companion Laboratory Walkthrough: `LAB-16`

```bash
python labs/LAB-16/run_lab.py
```

## Example 2

**Book section:** 35.6 Normative `ADEF` Bundle JSON Schema (`disputes/adef_bundle.schema.json`)

```json
{
  "bundle_id": "adef_ord_s04_9a1c",
  "schema_version": "1.0.0",
  "order_id": "ord_s04_9a1c",
  "jurisdiction_code": "JUR-01",
  "principal_pseudonym_id": "usr_eu_0100",
  "governance_bindings": {
    "auth_proof_ref": "auth_eu_0100",
    "data_consent_receipt_id": "dcr_eu_0100",
    "mandate_id": "dcm_enclave0001",
    "payment_consent_ref": "pcr_eu_0100",
    "surrogate_token_ref": "pm_ref_a2a_0100"
  },
  "commercial_commitments": {
    "intent_sha256": "4b8c...64hex",
    "presented_offer_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "execution_offer_hash": "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
    "currency": "EUR",
    "total_minor": 4000,
    "payment_rail": "OPEN_BANKING_VRP",
    "psp_receipt_ref": "psp_a2a_88120",
    "pod_sha256": "9f1a...64hex"
  },
  "runtime_provenance": {
    "policy_version": "pol_1.0.1",
    "policy_sha256": "1c7d...64hex",
    "model_version_id": "mdl_eu_alpha_2026q4",
    "protocol_dialect": "UCP_APACHE2",
    "adapter_implementation_mode": "SIMULATED_ADAPTER_LABELLED"
  },
  "integrity_and_privacy_invariants": {
    "store_private_cot": false,
    "binding_llm_adjudication_permitted": false,
    "completeness_status": "COMPLETE",
    "prev_record_sha256": "0000000000000000000000000000000000000000000000000000000000000000",
    "bundle_sha256": "7e41...64hex"
  }
}
```

## Example 3

**Book section:** 35.7 Formal Tamper-Evidence Proof and `M15` Verification Engine (`models/M15/model.py`)

```python
def verify_bundle(bundle: Dict[str, Any], expected_prev_hash: str) -> Dict[str, Any]:
    defects = []
    if bundle.get("prev_record_sha256") != expected_prev_hash:
        defects.append("BROKEN_CHAIN_PREV_HASH_MISMATCH")
    recomputed = compute_adef_hash(
        bundle["prev_record_sha256"], bundle["order_id"],
        bundle["execution_offer_hash"], bundle["psp_receipt_ref"],
    )
    if recomputed != bundle.get("bundle_sha256"):
        defects.append("CRYPTOGRAPHIC_HASH_TAMPER_DETECTED")
    if bundle.get("presented_offer_hash") != bundle.get("execution_offer_hash"):
        defects.append("OFFER_HASH_DRIFT_S27")
    if bundle.get("store_private_cot", True) is not False:
        defects.append("FORBIDDEN_PRIVATE_COT_PERSISTED_ADR009")
    for req_field in ("auth_proof_ref", "mandate_id", "psp_receipt_ref", "pod_sha256"):
        if not bundle.get(req_field):
            defects.append(f"MISSING_MANDATORY_EVIDENCE_S21:{req_field}")
    return {"valid": len(defects) == 0, "defects": defects}
```

## Example 4

**Book section:** 35.8.7 Annotated Reference Listing: `ADEFCompletenessAndIntegrityVerifier` (`models/M15/model.py`)

```python
"""M15: Evidence-Based Dispute Assistance — Simple Checklist vs Deterministic ADEF Verifier.

Verifies tamper-evident SHA-256 ADEF bundles, detects S21 missing artifacts, enforces
zero private CoT, and routes 100% of contested disputes to human adjudicators with
statutory burden-of-proof presumption favouring consumers when evidence is incomplete.
"""
from __future__ import annotations

import hashlib
from typing import Any, Dict, List


def simple_checklist_baseline(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Naive payment-only checklist baseline: checks only order_id and psp_receipt_ref."""
    ok = bool(bundle.get("order_id")) and bool(bundle.get("psp_receipt_ref"))
    return {
        "evidence_sufficient_advisory": ok,
        "tampering_detected": False,
        "offer_drift_detected": False,
        "evidence_gap_s21": not ok,
        "binding_adjudication_permitted": False,
        "human_adjudicator_required": True,
    }


class ADEFDisputeAssistant:
    """Deterministic ADEF hash-chain, offer-hash, non-CoT & completeness verifier (advisory only)."""

    REQUIRED_CORE_FIELDS = ("intent_sha256", "mandate_sha256", "offer_hash", "psp_receipt_ref", "policy_version")

    def verify_bundle(self, bundle: Dict[str, Any]) -> Dict[str, Any]:
        missing: List[str] = [f for f in self.REQUIRED_CORE_FIELDS if not bundle.get(f)]
        if bundle.get("requires_pod") and not bundle.get("pod_sha256"):
            missing.append("pod_sha256")

        # Recompute canonical SHA-256 chain hash to catch evidence tampering (THR-24)
        expected_hash = hashlib.sha256(
            f"{bundle.get('prev_record_sha256','')}:{bundle.get('order_id','')}:{bundle.get('offer_hash','')}:{bundle.get('psp_receipt_ref','')}".encode("utf-8")
        ).hexdigest()
        tampered = (bundle.get("bundle_sha256") != expected_hash)
        offer_drift = (bundle.get("approved_offer_hash") != bundle.get("offer_hash"))
        cot_violation = bool(bundle.get("store_private_cot", False))
        gap_s21 = bool(missing) or (bundle.get("completeness_status") == "PARTIAL_EVIDENCE_GAP_S21")

        if tampered or cot_violation:
            advisory_rec = "ESCALATE_SECURITY_AND_HUMAN_ADJUDICATOR_FAVOUR_CONSUMER"
        elif gap_s21:
            advisory_rec = "ESCALATE_HUMAN_ADJUDICATOR_S21_CONSUMER_PRESUMPTION"
        elif offer_drift:
            advisory_rec = "ESCALATE_HUMAN_ADJUDICATOR_S27_OFFER_DRIFT"
        else:
            advisory_rec = "ROUTE_COMPLETE_BUNDLE_TO_HUMAN_ADJUDICATOR"

        return {
            "advisory_recommendation": advisory_rec,
            "missing_artifacts": missing,
            "evidence_gap_s21": gap_s21,
            "tampering_detected": tampered,
            "offer_drift_detected": offer_drift,
            "private_cot_violation": cot_violation,
            "evidence_complete_and_valid": (not gap_s21) and (not tampered) and (not offer_drift) and (not cot_violation),
            "binding_adjudication_permitted": False,
            "human_adjudicator_required": True,
        }
```

## Example 5

**Book section:** 35.8.8 Annotated Reference Listing: Normative `ADEF` Draft `2020-12` Schema (`adef_bundle.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://eac-2026.reference/schemas/adef/v1.0.0/adef_bundle.schema.json",
  "title": "Agentic Dispute Evidence Framework (ADEF) Observable Evidence Bundle",
  "description": "Tamper-evident, privacy-conscious, non-CoT commercial transaction and dispute evidence bundle (Master Project Directive Sections 5.8, 11.4 & 16).",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "bundle_id",
    "schema_version",
    "transaction_id",
    "order_id",
    "original_intent",
    "delegated_authority",
    "offer_snapshot",
    "agent_actions",
    "approval_events",
    "payment_events",
    "fulfilment_events",
    "policy_decisions",
    "exceptions",
    "evidence_provenance",
    "integrity_verification",
    "privacy_and_access",
    "retention",
    "remedy_and_appeal_history",
    "store_private_cot",
    "unilateral_llm_binding_adjudication_permitted"
  ],
  "properties": {
    "bundle_id": {
      "type": "string",
      "pattern": "^adef_[a-z0-9]{8,64}$"
    },
    "schema_version": {
      "type": "string",
      "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"
    },
    "transaction_id": {
      "type": "string",
      "minLength": 4,
      "maxLength": 128
    },
    "order_id": {
      "type": "string",
      "minLength": 4,
      "maxLength": 128
    },
    "store_private_cot": {
      "type": "boolean",
      "const": false
    },
    "unilateral_llm_binding_adjudication_permitted": {
      "type": "boolean",
      "const": false
    },
    "original_intent": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "intent_sha256",
        "structured_summary",
        "captured_at",
        "ambiguity_score"
      ],
      "properties": {
        "intent_sha256": {
          "type": "string",
          "pattern": "^[a-f0-9]{64}$"
        },
        "structured_summary": {
          "type": "string",
          "minLength": 5,
          "maxLength": 512
        },
        "captured_at": {
          "type": "string",
          "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
        },
        "ambiguity_score": {
          "type": "number",
          "minimum": 0.0,
          "maximum": 1.0
        }
      }
    },
    "delegated_authority": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "mandate_id",
        "mandate_version",
        "mandate_sha256",
        "principal_id",
        "agent_id",
        "autonomy_level",
        "revocation_status_at_commit"
      ],
      "properties": {
        "mandate_id": {
          "type": "string",
          "pattern": "^dcm_[a-z0-9]{8,64}$"
        },
        "mandate_version": {
          "type": "string",
          "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"
        },
        "mandate_sha256": {
          "type": "string",
          "pattern": "^[a-f0-9]{64}$"
        },
        "principal_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128
        },
        "agent_id": {
          "type": "string",
          "pattern": "^agt_[a-zA-Z0-9_-]{4,64}$"
        },
        "autonomy_level": {
          "type": "string",
          "enum": [
            "L0",
            "L1",
            "L2",
            "L3",
            "L4"
          ]
        },
        "revocation_status_at_commit": {
          "type": "string",
          "enum": [
            "ACTIVE",
            "REVOKED",
            "EXPIRED",
            "SUSPENDED",
            "CONSUMED"
          ]
        }
      }
    },
    "offer_snapshot": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "offer_hash",
        "merchant_id",
        "merchant_identity_verified",
        "currency",
        "total_minor",
        "terms_hash",
        "recurring_flag",
        "presented_at"
      ],
      "properties": {
        "offer_hash": {
          "type": "string",
          "pattern": "^[a-f0-9]{64}$"
        },
        "merchant_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 64
        },
```
