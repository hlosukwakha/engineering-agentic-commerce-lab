# CH11 acra reference architecture: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 11.9.1 Concrete Policy-as-Code Excerpt (`policies/commerce_policy.rego`)

```rego
package eac.commerce.policy
import rego.v1

policy_version := "pol_1.0.1"
default allow := false

allow if {
    count(deny_reasons) == 0
    input.enclave_health.policy_store_available == true
    input.enclave_health.revocation_store_available == true
}

deny_reasons contains "OFFER_HASH_DRIFT_DETECTED_S27" if {
    input.proposal.presented_offer_hash != input.proposal.execution_offer_hash
}

deny_reasons contains "AGGREGATE_BUDGET_EXCEEDED_S06" if {
    remaining := input.mandate.max_aggregate_minor - input.mandate.spent_minor - input.mandate.reserved_minor
    input.proposal.amount_minor > remaining
}

deny_reasons contains "RAW_CREDENTIAL_FORBIDDEN_PBD01" if {
    not startswith(input.proposal.surrogate_token_ref, "pm_ref_")
}
```
