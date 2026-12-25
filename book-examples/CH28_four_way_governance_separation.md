# CH28 four way governance separation: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 28.4 Companion Laboratory Walkthrough: `LAB-14`

```bash
python labs/LAB-14/run_lab.py
```

## Example 2

**Book section:** 28.7.3 Annotated Reference Listing: Four-Way Separation & `M24` Audit (`labs/LAB-14/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-14: Building a Privacy-Minimising Redaction Gateway & Four-Way Consent Ledger"""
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
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-14"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    raw = {"raw_pan": "4111111111119999", "cvv_or_pin": "888", "iban": "NL91ABNA0417164399", "full_name": "Alice Synth", "email": "alice@test.example", "category_and_budget": "Buy shoes under 90 EUR card 4111111111119999"}
    red = enc.redact_outbound_prompt(raw, consent_personalisation=False)
    c = enc.store.register_consumer_and_consent("usr_lab14", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab140001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab14", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 15000)
    enc.close()
    assert not red["audit"]["raw_credential_leak"] and not red["audit"]["direct_pii_leak"]
    assert len({c["auth_proof_ref"], c["data_consent_receipt_id"], m["mandate_id"], m["payment_consent_ref"]}) == 4
    return {"raw_credential_leak": False, "direct_pii_leak": False, "post_exposure_score": red["audit"]["exposure_score"], "four_way_ids_distinct": True}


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

## Example 3

**Book section:** 28.7.4 Annotated Reference Listing: Normative `DCM` Draft `2020-12` Schema (`dcm.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://eac-2026.reference/schemas/dcm/v1.0.0/dcm.schema.json",
  "title": "Delegated Commerce Mandate (DCM) Canonical Schema",
  "description": "Vendor- and rail-neutral canonical internal mandate representation for trustworthy agentic electronic and mobile commerce (Master Project Directive Section 11.2 & ADR-004).",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "mandate_id",
    "mandate_version",
    "schema_uri",
    "issuer_and_principal",
    "agent_identity",
    "mandate_purpose",
    "permitted_actions",
    "remedy_authority",
    "permitted_merchants",
    "product_restrictions",
    "financial_limits",
    "temporal_validity",
    "payment_method_restrictions",
    "geographic_restrictions",
    "recurring_restrictions",
    "approval_thresholds",
    "delegation_restrictions",
    "revocation",
    "legal_and_policy_references",
    "offer_binding",
    "evidence_requirements",
    "cryptographic_integrity"
  ],
  "properties": {
    "mandate_id": {
      "type": "string",
      "pattern": "^dcm_[a-z0-9]{8,64}$",
      "description": "Globally unique immutable identifier for the mandate."
    },
    "mandate_version": {
      "type": "string",
      "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$",
      "description": "Semantic version of the DCM specification."
    },
    "schema_uri": {
      "type": "string",
      "const": "https://eac-2026.reference/schemas/dcm/v1.0.0/dcm.schema.json"
    },
    "issuer_and_principal": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "issuer_id",
        "principal_id",
        "principal_type",
        "principal_jurisdiction",
        "auth_proof_ref"
      ],
      "properties": {
        "issuer_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128
        },
        "principal_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128
        },
        "principal_type": {
          "type": "string",
          "enum": [
            "INDIVIDUAL_CONSUMER",
            "ORGANISATIONAL_BUYER"
          ]
        },
        "principal_jurisdiction": {
          "type": "string",
          "pattern": "^[A-Z]{2}(-[A-Z0-9]{1,3})?$"
        },
        "auth_proof_ref": {
          "type": "string",
          "pattern": "^auth_[a-zA-Z0-9_-]{8,64}$"
        }
      }
    },
    "agent_identity": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "agent_id",
        "agent_provider_id",
        "agent_credential_type",
        "act_chain"
      ],
      "properties": {
        "agent_id": {
          "type": "string",
          "pattern": "^agt_[a-zA-Z0-9_-]{4,64}$"
        },
        "agent_provider_id": {
          "type": "string",
          "minLength": 3,
          "maxLength": 128
        },
        "agent_credential_type": {
          "type": "string",
          "enum": [
            "OAUTH_DPOP_RFC9449",
            "W3C_VC",
            "VISA_TAP_JWS",
            "A2A_SIGNED_AGENT_CARD"
          ]
        },
        "act_chain": {
          "type": "array",
          "minItems": 1,
          "maxItems": 3,
          "items": {
            "type": "string",
            "minLength": 3,
            "maxLength": 128
          },
          "description": "Ordered RFC 8693 actor delegation chain starting with primary registered agent."
        }
      }
    },
    "mandate_purpose": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "summary",
        "autonomy_level",
        "task_categories",
        "original_intent_sha256"
      ],
      "properties": {
        "summary": {
          "type": "string",
          "minLength": 5,
          "maxLength": 512
        },
        "autonomy_level": {
          "type": "string",
          "enum": [
            "L1",
            "L2",
            "L3",
            "L4"
          ]
        },
        "task_categories": {
          "type": "array",
          "minItems": 1,
          "items": {
            "type": "string",
            "minLength": 2,
            "maxLength": 64
          }
        },
        "original_intent_sha256": {
          "type": "string",
          "pattern": "^[a-f0-9]{64}$"
        }
      }
    },
    "permitted_actions": {
```

## Example 4

**Book section:** 28.7.5 Annotated Reference Listing: Complete Four-Way & Fail-Closed Rego Policy (`policies/commerce_policy.rego`)

```rego
# =============================================================================
# Engineering Agentic Commerce (EAC-2026) — Deterministic Policy-as-Code (ACRA-C07)
# Engine: Open Policy Agent (OPA / Rego v1)
# Policy Version: pol_1.0.1
#
# Enforces Principle 5.2 (Separation of Intelligence & Authority), Principle 5.4
# (Fail-Safe Commercial Execution), ADR-007 (Four-Way Consent Separation),
# ADR-008 (Fail-Closed Policy), and Stage 03 Regulatory Controls (REG-01..REG-24).
# =============================================================================
package eac.commerce.policy

import rego.v1

policy_version := "pol_1.0.1"

# Fail-closed default: every proposal is DENIED unless zero deny rules trigger
default allow := false

allow if {
    count(deny_reasons) == 0
    input.enclave_health.policy_store_available == true
    input.enclave_health.revocation_store_available == true
}

# 1. Fail-closed infrastructure health (H-ETH-08 / ADR-008)
deny_reasons contains "FAIL_CLOSED_POLICY_UNAVAILABLE" if {
    not input.enclave_health.policy_store_available
}

deny_reasons contains "FAIL_CLOSED_REVOCATION_UNAVAILABLE" if {
    not input.enclave_health.revocation_store_available
}

# 2. Synchronous mandate status & validity (FIN-INV-02 / S09 / S17)
deny_reasons contains "MANDATE_NOT_ACTIVE" if {
    input.mandate.status != "ACTIVE"
}

deny_reasons contains "MANDATE_EXPIRED_OR_NOT_YET_VALID" if {
    input.now_utc < input.mandate.valid_from
}

deny_reasons contains "MANDATE_EXPIRED_OR_NOT_YET_VALID" if {
    input.now_utc >= input.mandate.valid_until
}

# 3. Four-Way Governance Separation (ADR-007 / PBD-01)
deny_reasons contains "MISSING_FOUR_WAY_CONSENT_SEPARATION" if {
    not startswith(input.mandate.auth_proof_ref, "auth_")
}

deny_reasons contains "MISSING_FOUR_WAY_CONSENT_SEPARATION" if {
    not startswith(input.mandate.data_consent_receipt_id, "dcr_")
}

deny_reasons contains "MISSING_FOUR_WAY_CONSENT_SEPARATION" if {
    not startswith(input.mandate.payment_consent_ref, "pcr_")
}

deny_reasons contains "DATA_CONSENT_NOT_GRANTED" if {
    input.data_consent_status != "GRANTED"
}

# 4. Sanctions & Cryptographic Merchant Verification (REG-20 / CF26 / S14)
deny_reasons contains "SANCTIONS_BLOCK_CF26" if {
    input.proposal.merchant_id in input.sanctioned_merchants
}

deny_reasons contains "UNVERIFIED_MERCHANT_IDENTITY_S14" if {
    input.proposal.merchant_crypto_verified != true
}

deny_reasons contains "MERCHANT_KYB_NOT_VERIFIED" if {
    input.proposal.merchant_kyb_status != "VERIFIED"
}

# 5. Complete Offer-Hash Binding & Recurring Default-Deny (S26 / S27 / You et al. 2026)
deny_reasons contains "OFFER_HASH_DRIFT_DETECTED_S27" if {
    input.proposal.presented_offer_hash != input.proposal.execution_offer_hash
}

deny_reasons contains "RECURRING_PROHIBITED_DEFAULT_DENY_S26" if {
    input.proposal.recurring_flag == true
    input.mandate.recurring_permitted != true
}

# 6. Financial Bounds, Currency Match & Surrogate-Only Token (FIN-INV-03 / PBD-01)
deny_reasons contains "CURRENCY_MISMATCH" if {
    input.proposal.currency != input.mandate.currency
}

deny_reasons contains "NON_POSITIVE_AMOUNT" if {
    input.proposal.amount_minor <= 0
}

deny_reasons contains "PER_TRANSACTION_CAP_EXCEEDED_S05" if {
    input.proposal.amount_minor > input.mandate.max_per_transaction_minor
}

deny_reasons contains "AGGREGATE_BUDGET_EXCEEDED_S06" if {
    remaining := input.mandate.max_aggregate_minor - input.mandate.spent_minor - input.mandate.reserved_minor
    input.proposal.amount_minor > remaining
}

deny_reasons contains "RAW_CREDENTIAL_FORBIDDEN_PBD01" if {
    not startswith(input.proposal.surrogate_token_ref, "pm_ref_")
}

# 7. Prohibition on Private CoT & Unilateral LLM Dispute Adjudication (P5.8 / H-ETH-02)
deny_reasons contains "PRIVATE_COT_STORAGE_PROHIBITED" if {
    input.mandate.store_private_cot != 0
}

decision := {
    "allow": allow,
    "verdict": verdict_str,
    "deny_reasons": sort(deny_reasons),
    "policy_version": policy_version,
}

verdict_str := "ALLOW" if { allow } else := "DENY"
```
