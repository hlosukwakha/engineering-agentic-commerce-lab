# CH15 model independence data acsee: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 15.4 Companion Laboratory Walkthrough: `LAB-07`

```bash
python labs/LAB-07/run_lab.py
```

## Example 2

**Book section:** 15.8.6 SQL Forensic Audit Queries Against `canonical_ddl.sql`

```sql
-- 1. Verify global double-entry ledger conservation (FIN-INV-06 == 0)
SELECT COALESCE(SUM(CASE WHEN entry_side='DEBIT' THEN amount_minor ELSE -amount_minor END), 0)
       AS global_imbalance_minor
FROM ledger_entries;

-- 2. Verify zero budget overruns across all mandates (FIN-INV-03 == 0 rows)
SELECT mandate_id, spent_minor, reserved_minor, max_aggregate_minor
FROM commercial_mandates
WHERE (spent_minor + reserved_minor) > max_aggregate_minor;

-- 3. Verify zero private chain-of-thought persistence (PBD-05 == 0 rows)
SELECT COUNT(*) AS cot_violations FROM adef_transaction_evidence WHERE store_private_cot != 0;
```

## Example 3

**Book section:** 15.8.8 Annotated Reference Listing: Canonical Domain Event Schema (`commerce_event.schema.json`)

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://eac-2026.reference/schemas/events/v1.0.0/commerce_event.schema.json",
  "title": "EAC Canonical Commerce Event Envelope",
  "description": "Immutable event contract for transactional outbox, OpenTelemetry correlation, ADEF sealing, and ACSEE simulation replay.",
  "type": "object",
  "additionalProperties": false,
  "required": [
    "event_id",
    "schema_version",
    "event_type",
    "occurred_at",
    "trace_id",
    "producer_component",
    "jurisdiction_code",
    "policy_version",
    "correlation",
    "privacy_envelope",
    "payload"
  ],
  "properties": {
    "event_id": {
      "type": "string",
      "pattern": "^evt_[a-z0-9]{8,64}$"
    },
    "schema_version": {
      "type": "string",
      "pattern": "^[0-9]+\\.[0-9]+\\.[0-9]+$"
    },
    "event_type": {
      "type": "string",
      "enum": [
        "MANDATE_MINTED",
        "MANDATE_SUSPENDED",
        "MANDATE_REVOKED",
        "BUDGET_RESERVED",
        "BUDGET_RELEASED",
        "OFFER_PRESENTED",
        "OFFER_DRIFT_DETECTED",
        "APPROVAL_REQUESTED",
        "APPROVAL_RECORDED",
        "ORDER_CREATED",
        "PAYMENT_INITIATED",
        "PAYMENT_AUTHORISED",
        "PAYMENT_UNCERTAIN_TIMEOUT",
        "PAYMENT_SETTLED",
        "PAYMENT_FAILED",
        "RECONCILIATION_MISMATCH",
        "FULFILMENT_UPDATED",
        "RETURN_REQUESTED",
        "REFUND_ISSUED",
        "ADEF_BUNDLE_SEALED",
        "DISPUTE_OPENED",
        "DISPUTE_ADJUDICATED_HUMAN",
        "FRAUD_SCORED",
        "SECURITY_INCIDENT_DETECTED",
        "MODEL_FAILOVER_TRIGGERED"
      ]
    },
    "occurred_at": {
      "type": "string",
      "pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$"
    },
    "trace_id": {
      "type": "string",
      "pattern": "^[a-f0-9]{32}$"
    },
    "producer_component": {
      "type": "string",
      "pattern": "^ACRA-C(0[1-9]|1[0-5])$"
    },
    "jurisdiction_code": {
      "type": "string",
      "pattern": "^JUR-[0-9]{2}$"
    },
    "policy_version": {
      "type": "string",
      "pattern": "^pol_[0-9]+\\.[0-9]+\\.[0-9]+$"
    },
    "correlation": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "consumer_id",
        "idempotency_key"
      ],
      "properties": {
        "consumer_id": {
          "type": "string",
          "pattern": "^usr_[a-zA-Z0-9_-]{4,64}$"
        },
        "agent_id": {
          "type": [
            "string",
            "null"
          ],
          "pattern": "^agt_[a-zA-Z0-9_-]{4,64}$"
        },
        "mandate_id": {
          "type": [
            "string",
            "null"
          ],
          "pattern": "^dcm_[a-z0-9]{8,64}$"
        },
        "order_id": {
          "type": [
            "string",
            "null"
          ],
          "minLength": 4,
          "maxLength": 64
        },
        "payment_id": {
          "type": [
            "string",
            "null"
          ],
          "minLength": 4,
          "maxLength": 64
        },
        "offer_hash": {
          "type": [
            "string",
            "null"
          ],
          "pattern": "^[a-f0-9]{64}$"
        },
        "idempotency_key": {
          "type": "string",
          "minLength": 8,
          "maxLength": 128
        }
      }
    },
    "privacy_envelope": {
      "type": "object",
      "additionalProperties": false,
      "required": [
        "contains_raw_pan",
```
