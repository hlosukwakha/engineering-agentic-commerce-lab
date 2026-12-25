# Canonical Commerce Conceptual and Logical Data Model (Stage 05  -  Section 12)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 05` (Session `0013`) | **Date:** `2026-12-24`  
**Physical DDL:** `data/schemas/canonical_ddl.sql` (`34` normalised tables + `15` operational indexes)  
**Ordered Migrations:** `data/schemas/migrations/0001_initial_canonical_schema.sql`, `0002_audit_and_ledger_indexes.sql`  
**Event Envelope Schema:** `data/schemas/events/commerce_event.schema.json` (JSON Schema Draft 2020-12)  
**Editable ER Diagram:** `FIG-019` (`figures/source/fig-019.dot`)

---

## 1. Conceptual Domain Decomposition (6 Clusters Covering All 29 Section 12 Entity Groups)
To unify `ACRA`, `DCM`, `ADEF`, `MCUM`, `ACSEE`, all `23` active mathematical models, and the Stage `07` reference platform on a single source of truth, all **29 mandatory Section 12 entity bullets** are normalised into **34 relational tables** across six domain clusters:
1. **Governance, Identity & Four-Way Consent (`6` tables):** `jurisdictions`, `policy_versions`, `consumers`, `consumer_preferences`, `auth_proofs` (Pillar 4), `data_consent_receipts` (Pillar 1).
2. **Agents, Models & Mandates (`5` tables):** `agent_identities`, `agent_capabilities`, `model_versions`, `commercial_mandates` (`DCM`, Pillar 2), `budget_reservations` (atomic concurrent locks).
3. **Merchants, Catalogues, Offers & Orders (`8` tables):** `organisations_merchants`, `catalogues`, `products_services`, `prices_promotions`, `shopping_sessions`, `offers` (cryptographically bound `offer_hash`), `approval_events`, `orders`.
4. **Multi-Rail Payments, Settlement & Double-Entry Ledger (`5` tables):** `payment_authorisations` (Pillar 3, surrogate `pm_ref_*` only), `payments`, `clearing_settlement_records`, `ledger_entries`, `reconciliation_records`.
5. **Fulfilment, Returns, Refunds, ADEF & Disputes (`5` tables):** `fulfilment_records`, `return_records`, `refund_records`, `adef_transaction_evidence`, `dispute_cases`.
6. **Risk, Security, Support, Telemetry & Outcomes (`5` tables):** `fraud_events`, `security_incidents`, `customer_support_interactions`, `operational_telemetry`, `satisfaction_outcome_measurements`.

---

## 2. Hard Database-Level Invariants Enforced by DDL (`canonical_ddl.sql`)
1. **Zero Raw PAN / Credential Storage (`PBD-01`):** No table contains `pan`, `card_number`, `cvv`, or `card_pin` columns; `payment_authorisations.surrogate_token_ref` and `payments.surrogate_token_ref` enforce `CHECK (surrogate_token_ref LIKE 'pm_ref_%')`.
2. **Four-Way Governance Separation (`ADR-007`):** `data_consent_receipts`, `commercial_mandates`, `payment_authorisations`, and `auth_proofs` are physically distinct tables linked by foreign keys rather than collapsed into a single column or token.
3. **Atomic Budget & Monetary Conservation (`ADR-006`):** All currency amounts use exact integer minor units (`*_minor`, zero floating-point rounding drift); `commercial_mandates` enforces `max_aggregate_minor >= max_per_transaction_minor` and `spent_minor + reserved_minor <= max_aggregate_minor`; `payments` enforces `0 <= refunded_minor <= captured_minor <= authorised_minor`; `offers` enforces `total_minor = subtotal_minor + tax_minor + shipping_minor`.
4. **Idempotency Keys (`FIN-INV-04`):** `UNIQUE(consumer_id, idempotency_key)` on `budget_reservations` and `orders`, and `UNIQUE(idempotency_key)` on `payments` and `refund_records`.
5. **Non-CoT & Mandatory Human Adjudication (`ADR-009`, `H-ETH-02`):** `adef_transaction_evidence` enforces `CHECK (store_private_cot = 0)` and `CHECK (unilateral_llm_binding_adjudication_permitted = 0)`; `dispute_cases` enforces `CHECK (decision_outcome IN ('OPEN_INTAKE', 'PENDING_HUMAN_REVIEW') OR human_adjudicator_id IS NOT NULL)`.
6. **AI Disclosure & Synthetic-Persona Honesty (`EU AI Act Art. 50`, `DEC-005`):** `customer_support_interactions` enforces `CHECK (ai_assisted = 0 OR ai_disclosed = 1)`; `consumers` and `satisfaction_outcome_measurements` record `is_synthetic_persona` explicitly.
