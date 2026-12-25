# Canonical Commerce Data Dictionary (Stage 05  -  Section 12)

**Version:** `1.0.0` | **Session:** `0013` | **Date:** `2026-12-24` | **Physical Tables:** `34` | **DDL Source:** `data/schemas/canonical_ddl.sql`

Cross-references: `data/documentation/data_classification_register.csv` (`M24` sensitivity & redaction policies) and `data/documentation/retention_policy_matrix.csv` (statutory vs ephemeral retention rules).

| # | Table Name | Section 12 Entity Group | Cluster | Trust Zone | Classification | Retention (Days) | M24 Redaction Policy |
| :---: | :--- | :--- | :--- | :---: | :--- | :---: | :--- |
| 1 | `jurisdictions` | E26: Jurisdictions | Governance | `TB-03` | `PUBLIC_REFERENCE` | 3650 | `PASS_ALLOWED` |
| 2 | `policy_versions` | E25: Policies and policy versions | Governance | `TB-03` | `INTERNAL_AUDIT` | 3650 | `PASS_VERSION_ID_ONLY` |
| 3 | `consumers` | E01a: Consumers | Identity & Consent | `TB-03` | `PSEUDONYMISED_PII` | 1095 | `REDACT_TO_BANDS_ONLY_M24` |
| 4 | `consumer_preferences` | E01b: Consumer preferences | Identity & Consent | `TB-03` | `PERSONAL_PREFERENCE` | 1095 | `REDACT_UNCONSENTED_M24` |
| 5 | `organisations_merchants` | E02: Organisations and merchants | Commerce | `TB-04` | `COMMERCIAL_REGISTRY` | 2555 | `PASS_VERIFIED_IDENTITY` |
| 6 | `agent_identities` | E03: Agent identities | Agents & Mandates | `TB-03` | `SECURITY_IDENTITY` | 1825 | `PASS_AGENT_ID_ONLY` |
| 7 | `agent_capabilities` | E04: Agent capabilities | Agents & Mandates | `TB-03` | `SECURITY_POLICY` | 1825 | `PASS_ALLOWED_VERBS_ONLY` |
| 8 | `model_versions` | E05: Models and model versions | Agents & Mandates | `TB-02` | `INTERNAL_METADATA` | 1825 | `PASS_VERSION_TAG` |
| 9 | `auth_proofs` | E07a: Technical Authentication (Pillar 4) | Identity & Consent | `TB-03` | `SECURITY_SENSITIVE` | 1825 | `BLOCK_FROM_LLM_M24` |
| 10 | `data_consent_receipts` | E07b: Data-Processing Consent (Pillar 1) | Identity & Consent | `TB-03` | `REGULATORY_CONSENT` | 1825 | `BLOCK_FROM_LLM_M24` |
| 11 | `commercial_mandates` | E06a: Commercial mandates (DCM, Pillar 2) | Agents & Mandates | `TB-03` | `FINANCIAL_AUTHORITY` | 1825 | `SUMMARY_BOUNDS_ONLY_M24` |
| 12 | `budget_reservations` | E06b: Atomic budget reservations | Agents & Mandates | `TB-03` | `FINANCIAL_LEDGER` | 1825 | `BLOCK_FROM_LLM_M24` |
| 13 | `catalogues` | E09: Catalogues | Commerce | `TB-04` | `PUBLIC_CATALOGUE` | 730 | `PASS_SIGNED_STRUCTURED` |
| 14 | `products_services` | E08: Products and services | Commerce | `TB-04` | `PUBLIC_CATALOGUE` | 730 | `PASS_SANITIZED_STRUCTURED` |
| 15 | `prices_promotions` | E11: Prices and promotions | Commerce | `TB-04` | `CONFIDENTIAL_MERCHANT_COGS` | 1095 | `REDACT_COGS_FLOOR_M24` |
| 16 | `shopping_sessions` | E13: Shopping sessions | Commerce | `TB-03` | `PERSONAL_BEHAVIOURAL` | 365 | `EPHEMERAL_REDACT_M24` |
| 17 | `offers` | E10: Offers | Commerce | `TB-04` | `CONTRACTUAL_RECORD` | 1825 | `PASS_BOUND_OFFER_SUMMARY` |
| 18 | `approval_events` | E07c: Consent and approval events | Identity & Consent | `TB-03` | `LEGAL_EVIDENCE` | 1825 | `BLOCK_FROM_LLM_M24` |
| 19 | `orders` | E12: Orders | Commerce | `TB-03` | `FINANCIAL_CONTRACTUAL` | 2555 | `PASS_ORDER_STATUS_ONLY` |
| 20 | `payment_authorisations` | E15: Payment authorisations (Pillar 3) | Payments & Ledger | `TB-05` | `PCI_SCOPED_SURROGATE` | 1825 | `STRICT_BLOCK_FROM_LLM_M24` |
| 21 | `payments` | E14: Payments | Payments & Ledger | `TB-05` | `PCI_SCOPED_FINANCIAL` | 2555 | `STRICT_BLOCK_FROM_LLM_M24` |
| 22 | `clearing_settlement_records` | E16: Clearing and settlement records | Payments & Ledger | `TB-05` | `FINANCIAL_REGULATED` | 2555 | `STRICT_BLOCK_FROM_LLM_M24` |
| 23 | `ledger_entries` | E17a: Double-entry ledgers | Payments & Ledger | `TB-03` | `FINANCIAL_REGULATED` | 2555 | `STRICT_BLOCK_FROM_LLM_M24` |
| 24 | `reconciliation_records` | E17b: Reconciliation records | Payments & Ledger | `TB-03` | `FINANCIAL_AUDIT` | 2555 | `STRICT_BLOCK_FROM_LLM_M24` |
| 25 | `fulfilment_records` | E18: Fulfilment | Post-Purchase & ADEF | `TB-06` | `OPERATIONAL_EVIDENCE` | 1825 | `PASS_TRACKING_MILESTONE` |
| 26 | `return_records` | E19: Returns | Post-Purchase & ADEF | `TB-04` | `CONTRACTUAL_REMEDY` | 1825 | `PASS_RMA_STATUS` |
| 27 | `refund_records` | E20: Refunds | Post-Purchase & ADEF | `TB-05` | `FINANCIAL_REGULATED` | 2555 | `PASS_REFUND_STATUS_ONLY` |
| 28 | `adef_transaction_evidence` | E22: Transaction evidence (ADEF) | Post-Purchase & ADEF | `TB-03` | `TAMPER_EVIDENT_LEGAL` | 1825 | `STRICT_BLOCK_FROM_LLM_M24` |
| 29 | `dispute_cases` | E21: Disputes | Post-Purchase & ADEF | `TB-03` | `LEGAL_SENSITIVE` | 2555 | `ADVISORY_REDACTED_ONLY` |
| 30 | `fraud_events` | E23: Fraud events | Assurance & Outcomes | `TB-03` | `SECURITY_FINANCIAL` | 1825 | `STRICT_BLOCK_FROM_LLM_M24` |
| 31 | `security_incidents` | E24: Security incidents | Assurance & Outcomes | `TB-03` | `SECURITY_CONFIDENTIAL` | 1825 | `STRICT_BLOCK_FROM_LLM_M24` |
| 32 | `customer_support_interactions` | E27: Customer support interactions | Assurance & Outcomes | `TB-03` | `PERSONAL_COMMUNICATION` | 730 | `REDACT_PII_M24` |
| 33 | `operational_telemetry` | E28: Operational telemetry | Assurance & Outcomes | `TB-03` | `OPERATIONAL_METRIC` | 365 | `NO_PII_INGESTED` |
| 34 | `satisfaction_outcome_measurements` | E29: Satisfaction and outcome measurements | Assurance & Outcomes | `TB-03` | `RESEARCH_ANALYTICS` | 1095 | `AGGREGATED_ONLY` |

## Canonical Event Envelope (`data/schemas/events/commerce_event.schema.json`)
- Covers `25` strongly typed domain event types spanning mandate minting/revocation, atomic budget reservations, offer drift detection, approvals, multi-rail payment outcomes (`PAYMENT_UNCERTAIN_TIMEOUT`, `PAYMENT_SETTLED`), reconciliation mismatches, fulfilment, refunds, ADEF sealing, human dispute adjudication, fraud scoring, security incidents, and model failover.
- Enforces `privacy_envelope`: `contains_raw_pan: false`, `contains_private_cot: false`, and `pii_redacted: true` at the JSON Schema level.
