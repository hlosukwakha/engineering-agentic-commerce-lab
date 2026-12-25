# CH09 intent to bounded mandates: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 9.7.1 Concrete Artefact Compilation: From Raw Utterance to Canonical `DCM` JSON

```json
   {
     "category_and_budget": "Buy weekly groceries under 50 EUR standard shipping card [REDACTED_PAN]",
     "preferred_currency": "EUR",
     "consent_personalisation": true
   }
```

## Example 2

**Book section:** 9.7.1 Concrete Artefact Compilation: From Raw Utterance to Canonical `DCM` JSON

```json
   {
     "category": "groceries",
     "max_budget_minor": 5000,
     "currency": "EUR",
     "urgency": "STANDARD",
     "recurring_flag": false,
     "ambiguity_score": 0.0,
     "requires_clarification": false,
     "consent_hydrated_fields": []
   }
```

## Example 3

**Book section:** 9.7.1 Concrete Artefact Compilation: From Raw Utterance to Canonical `DCM` JSON

```json
   {
     "mandate_id": "dcm_enclave0001",
     "schema_version": "1.0.0",
     "consumer_id": "usr_eu_0100",
     "agent_id": "agt_shopper_01",
     "auth_proof_ref": "auth_eu_0100",
     "data_consent_receipt_id": "dcr_eu_0100",
     "payment_consent_ref": "pcr_eu_0100",
     "policy_version": "pol_1.0.1",
     "jurisdiction_code": "JUR-01",
     "autonomy_level": "L3",
     "currency": "EUR",
     "max_per_transaction_minor": 5000,
     "max_aggregate_minor": 10000,
     "recurring_permitted": false,
     "store_private_cot": false,
     "status": "ACTIVE",
     "valid_from": "2026-12-01T00:00:00Z",
     "valid_until": "2027-03-01T00:00:00Z"
   }
```
