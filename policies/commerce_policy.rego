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
