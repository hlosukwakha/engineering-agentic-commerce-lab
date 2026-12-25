# CH13 engineering dcm: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 13.4 Companion Laboratory Walkthrough: `LAB-05`

```bash
python labs/LAB-05/run_lab.py
```

## Example 2

**Book section:** 13.6 Complete Annotated JSON Schema Contract (`architecture/agentic/dcm.schema.json`)

```json
{
  "mandate_id": "dcm_eu012026a1b2",
  "schema_version": "1.0.0",
  "principal_id": "usr_eu_0100",
  "agent_id": "agt_shopper_01",
  "delegation_depth": 0,
  "four_way_governance": {
    "auth_proof_ref": "auth_eu_0100",
    "data_consent_receipt_id": "dcr_eu_0100",
    "payment_consent_ref": "pcr_eu_0100",
    "surrogate_token_ref": "pm_ref_card_91fa0c228b10"
  },
  "scope": {
    "jurisdiction_code": "JUR-01",
    "autonomy_level": "L3",
    "currency": "EUR",
    "max_per_transaction_minor": 5000,
    "max_aggregate_minor": 20000,
    "period_type": "MONTHLY",
    "permitted_rails": ["CARD_TOKEN", "OPEN_BANKING_VRP"],
    "allowlist_merchants": ["mrc_nl_001", "mrc_nl_002"],
    "blocked_categories": ["gambling", "digital_gift_cards"],
    "recurring_permitted": false
  },
  "privacy_and_audit": {
    "store_private_cot": false,
    "policy_version": "pol_1.0.1"
  },
  "validity": {
    "status": "ACTIVE",
    "valid_from": "2026-12-01T00:00:00Z",
    "valid_until": "2027-03-01T00:00:00Z"
  },
  "cryptographic_proof": {
    "intent_sha256": "a3f9...64hex",
    "payload_sha256": "7b21...64hex",
    "signature_alg": "Ed25519",
    "signature_value": "sig_ed25519_..."
  }
}
```
