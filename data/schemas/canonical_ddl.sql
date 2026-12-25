-- =============================================================================
-- Engineering Agentic Commerce (EAC-2026) — Canonical Commerce Data Model DDL
-- Target Engine: PostgreSQL 16 (ANSI SQL subset also verified in SQLite 3.40+)
-- Migration: 0001_initial_canonical_schema.sql
-- Session: 0013 (Stage 05 — Section 12)
--
-- Hard Architectural Invariants Enforced at Schema Level:
--   1. Four-Way Governance Separation: auth_proofs, data_consent_receipts,
--      commercial_mandates, and payment_authorisations are distinct tables.
--   2. Zero Raw PANs / Credentials: payment references strictly require
--      surrogate prefix 'pm_ref_%' (TB-05 PCI Token Vault isolation, PBD-01).
--   3. Atomic Budget Conservation: max_per_transaction_minor <= max_aggregate_minor
--      and spent_minor + reserved_minor <= max_aggregate_minor.
--   4. Non-CoT & Human Adjudication: store_private_cot = 0 and
--      unilateral_llm_binding_adjudication_permitted = 0 enforced via CHECK.
--   5. Synthetic-vs-Human Boundary (DEC-005): satisfaction_outcome_measurements
--      tracks is_synthetic_persona explicitly.
-- =============================================================================

-- 1. Jurisdictions (E26)
CREATE TABLE jurisdictions (
    jurisdiction_code TEXT PRIMARY KEY CHECK (jurisdiction_code LIKE 'JUR-%'),
    iso_region_code TEXT NOT NULL,
    jurisdiction_name TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('PRIMARY_REFERENCE', 'COMPARATIVE', 'COMPARATIVE_EMERGING')),
    default_currency TEXT NOT NULL CHECK (LENGTH(default_currency) = 3),
    withdrawal_days INTEGER NOT NULL CHECK (withdrawal_days >= 0),
    sca_mandatory INTEGER NOT NULL CHECK (sca_mandatory IN (0, 1)),
    data_residency_strict INTEGER NOT NULL CHECK (data_residency_strict IN (0, 1)),
    updated_at TEXT NOT NULL
);

-- 2. Policies and Policy Versions (E25)
CREATE TABLE policy_versions (
    policy_version TEXT PRIMARY KEY CHECK (policy_version LIKE 'pol_%'),
    jurisdiction_code TEXT NOT NULL REFERENCES jurisdictions(jurisdiction_code),
    policy_engine TEXT NOT NULL CHECK (policy_engine IN ('OPA_REGO', 'EMBEDDED_DETERMINISTIC')),
    policy_sha256 TEXT NOT NULL CHECK (LENGTH(policy_sha256) = 64),
    fail_closed INTEGER NOT NULL CHECK (fail_closed = 1),
    effective_from TEXT NOT NULL,
    deprecated_at TEXT,
    created_at TEXT NOT NULL
);

-- 3. Consumers (E01a) — Strictly synthetic pseudonymised identifiers (zero real PII)
CREATE TABLE consumers (
    consumer_id TEXT PRIMARY KEY CHECK (consumer_id LIKE 'usr_%'),
    jurisdiction_code TEXT NOT NULL REFERENCES jurisdictions(jurisdiction_code),
    country_iso2 TEXT NOT NULL CHECK (LENGTH(country_iso2) = 2),
    preferred_currency TEXT NOT NULL CHECK (LENGTH(preferred_currency) = 3),
    accessibility_profile TEXT NOT NULL CHECK (accessibility_profile IN ('STANDARD', 'SCREEN_READER', 'KEYBOARD_ONLY', 'PLAIN_LANGUAGE', 'LOW_BANDWIDTH_MOBILE')),
    vulnerability_tier TEXT NOT NULL CHECK (vulnerability_tier IN ('STANDARD', 'ENHANCED_M23')),
    digital_literacy_band TEXT NOT NULL CHECK (digital_literacy_band IN ('LOW', 'MEDIUM', 'HIGH')),
    is_synthetic_persona INTEGER NOT NULL DEFAULT 1 CHECK (is_synthetic_persona IN (0, 1)),
    created_at TEXT NOT NULL
);

-- 4. Consumer Preferences (E01b)
CREATE TABLE consumer_preferences (
    preference_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL UNIQUE REFERENCES consumers(consumer_id),
    default_autonomy_level TEXT NOT NULL CHECK (default_autonomy_level IN ('L0', 'L1', 'L2', 'L3', 'L4')),
    hitl_threshold_minor INTEGER NOT NULL CHECK (hitl_threshold_minor >= 0),
    max_prompts_per_session INTEGER NOT NULL CHECK (max_prompts_per_session BETWEEN 1 AND 10),
    allow_personalisation INTEGER NOT NULL CHECK (allow_personalisation IN (0, 1)),
    allow_recurring_default INTEGER NOT NULL DEFAULT 0 CHECK (allow_recurring_default IN (0, 1)),
    preferred_rail TEXT NOT NULL CHECK (preferred_rail IN ('CARD_TOKEN', 'INSTANT_A2A_ISO20022', 'OPEN_BANKING_VRP', 'UPI_AUTOPAY', 'MOBILE_MONEY')),
    updated_at TEXT NOT NULL
);

-- 5. Organisations and Merchants (E02)
CREATE TABLE organisations_merchants (
    merchant_id TEXT PRIMARY KEY CHECK (merchant_id LIKE 'mrc_%'),
    legal_name TEXT NOT NULL,
    organisation_type TEXT NOT NULL CHECK (organisation_type IN ('SMB_MERCHANT', 'ENTERPRISE_MERCHANT', 'MARKETPLACE', 'SUBSCRIPTION_PROVIDER')),
    jurisdiction_code TEXT NOT NULL REFERENCES jurisdictions(jurisdiction_code),
    country_iso2 TEXT NOT NULL CHECK (LENGTH(country_iso2) = 2),
    mcc TEXT NOT NULL CHECK (LENGTH(mcc) = 4),
    kyb_status TEXT NOT NULL CHECK (kyb_status IN ('PENDING', 'VERIFIED', 'SUSPENDED', 'TERMINATED')),
    cryptographic_identity_verified INTEGER NOT NULL CHECK (cryptographic_identity_verified IN (0, 1)),
    signing_key_id TEXT NOT NULL,
    trust_score REAL NOT NULL CHECK (trust_score >= 0.0 AND trust_score <= 1.0),
    created_at TEXT NOT NULL
);

-- 6. Agent Identities (E03)
CREATE TABLE agent_identities (
    agent_id TEXT PRIMARY KEY CHECK (agent_id LIKE 'agt_%'),
    agent_role TEXT NOT NULL CHECK (agent_role IN ('CONSUMER_AGENT', 'MERCHANT_AGENT', 'PLATFORM_AGENT', 'FULFILMENT_AGENT')),
    agent_provider_id TEXT NOT NULL,
    credential_type TEXT NOT NULL CHECK (credential_type IN ('OAUTH_DPOP_RFC9449', 'W3C_VC', 'VISA_TAP_JWS', 'A2A_SIGNED_AGENT_CARD')),
    public_key_thumbprint TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('ACTIVE', 'SUSPENDED', 'REVOKED')),
    named_accountable_owner TEXT NOT NULL,
    registered_at TEXT NOT NULL
);

-- 7. Agent Capabilities (E04)
CREATE TABLE agent_capabilities (
    capability_id TEXT PRIMARY KEY,
    agent_id TEXT NOT NULL REFERENCES agent_identities(agent_id),
    action_verb TEXT NOT NULL CHECK (action_verb IN (
        'DISCOVER', 'COMPARE', 'ASSEMBLE_CART', 'NEGOTIATE', 'PROPOSE_CHECKOUT',
        'INITIATE_PAYMENT', 'TRACK_ORDER', 'CANCEL_PRE_DISPATCH',
        'INITIATE_RETURN', 'REQUEST_REFUND', 'OPEN_DISPUTE'
    )),
    max_autonomy_level TEXT NOT NULL CHECK (max_autonomy_level IN ('L0', 'L1', 'L2', 'L3', 'L4')),
    direct_payment_commit_allowed INTEGER NOT NULL DEFAULT 0 CHECK (direct_payment_commit_allowed = 0),
    protocol_binding TEXT NOT NULL CHECK (protocol_binding IN ('MCP', 'A2A', 'ACP', 'UCP', 'OPENAPI')),
    granted_at TEXT NOT NULL,
    UNIQUE (agent_id, action_verb, protocol_binding)
);

-- 8. Models and Model Versions (E05)
CREATE TABLE model_versions (
    model_version_id TEXT PRIMARY KEY,
    adapter_name TEXT NOT NULL,
    provider_name TEXT NOT NULL,
    model_identifier TEXT NOT NULL,
    semver TEXT NOT NULL,
    is_deterministic_mock INTEGER NOT NULL CHECK (is_deterministic_mock IN (0, 1)),
    hosting_region TEXT NOT NULL,
    drift_status TEXT NOT NULL CHECK (drift_status IN ('NOMINAL', 'DRIFT_WARNING', 'QUARANTINED')),
    cost_per_1k_tokens_microusd INTEGER NOT NULL CHECK (cost_per_1k_tokens_microusd >= 0),
    registered_at TEXT NOT NULL
);

-- 9. Technical Authentication Proofs (E07a — Pillar 4 of Four-Way Separation)
CREATE TABLE auth_proofs (
    auth_proof_ref TEXT PRIMARY KEY CHECK (auth_proof_ref LIKE 'auth_%'),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    auth_method TEXT NOT NULL CHECK (auth_method IN ('FIDO2_WEBAUTHN', 'OIDC_PASSKEY', 'ACCESSIBLE_NON_SMARTPHONE_SCA', 'MOBILE_MONEY_PIN')),
    acr_level TEXT NOT NULL,
    webauthn_assertion_ref TEXT,
    authenticated_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

-- 10. Data-Processing Consent Receipts (E07b — Pillar 1 of Four-Way Separation)
CREATE TABLE data_consent_receipts (
    data_consent_receipt_id TEXT PRIMARY KEY CHECK (data_consent_receipt_id LIKE 'dcr_%'),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    jurisdiction_code TEXT NOT NULL REFERENCES jurisdictions(jurisdiction_code),
    purpose_scope TEXT NOT NULL,
    personalisation_granted INTEGER NOT NULL CHECK (personalisation_granted IN (0, 1)),
    pii_minimisation_enforced INTEGER NOT NULL CHECK (pii_minimisation_enforced = 1),
    status TEXT NOT NULL CHECK (status IN ('GRANTED', 'WITHDRAWN', 'EXPIRED')),
    granted_at TEXT NOT NULL,
    withdrawn_at TEXT
);

-- 11. Commercial Mandates / DCM (E06a — Pillar 2 of Four-Way Separation)
CREATE TABLE commercial_mandates (
    mandate_id TEXT PRIMARY KEY CHECK (mandate_id LIKE 'dcm_%'),
    mandate_version TEXT NOT NULL,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    agent_id TEXT NOT NULL REFERENCES agent_identities(agent_id),
    auth_proof_ref TEXT NOT NULL REFERENCES auth_proofs(auth_proof_ref),
    data_consent_receipt_id TEXT NOT NULL REFERENCES data_consent_receipts(data_consent_receipt_id),
    payment_consent_ref TEXT NOT NULL CHECK (payment_consent_ref LIKE 'pcr_%'),
    policy_version TEXT NOT NULL REFERENCES policy_versions(policy_version),
    jurisdiction_code TEXT NOT NULL REFERENCES jurisdictions(jurisdiction_code),
    autonomy_level TEXT NOT NULL CHECK (autonomy_level IN ('L1', 'L2', 'L3', 'L4')),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    max_per_transaction_minor INTEGER NOT NULL CHECK (max_per_transaction_minor >= 0),
    max_aggregate_minor INTEGER NOT NULL CHECK (max_aggregate_minor >= max_per_transaction_minor),
    reserved_minor INTEGER NOT NULL DEFAULT 0 CHECK (reserved_minor >= 0),
    spent_minor INTEGER NOT NULL DEFAULT 0 CHECK (spent_minor >= 0),
    aggregate_window TEXT NOT NULL CHECK (aggregate_window IN ('SINGLE_USE', 'DAILY', 'WEEKLY', 'MONTHLY', 'MANDATE_LIFETIME')),
    recurring_permitted INTEGER NOT NULL DEFAULT 0 CHECK (recurring_permitted IN (0, 1)),
    max_renewal_minor INTEGER CHECK (max_renewal_minor IS NULL OR max_renewal_minor >= 0),
    remedy_authority_enabled INTEGER NOT NULL DEFAULT 1 CHECK (remedy_authority_enabled IN (0, 1)),
    max_delegation_depth INTEGER NOT NULL DEFAULT 0 CHECK (max_delegation_depth BETWEEN 0 AND 2),
    status TEXT NOT NULL CHECK (status IN ('DRAFT', 'ACTIVE', 'SUSPENDED', 'REVOKED', 'EXPIRED', 'CONSUMED')),
    store_private_cot INTEGER NOT NULL DEFAULT 0 CHECK (store_private_cot = 0),
    original_intent_sha256 TEXT NOT NULL CHECK (LENGTH(original_intent_sha256) = 64),
    signed_payload_sha256 TEXT NOT NULL CHECK (LENGTH(signed_payload_sha256) = 64),
    principal_signature TEXT NOT NULL,
    valid_from TEXT NOT NULL,
    valid_until TEXT NOT NULL,
    revoked_at TEXT,
    created_at TEXT NOT NULL,
    CHECK (spent_minor + reserved_minor <= max_aggregate_minor),
    CHECK (valid_from < valid_until),
    CHECK (recurring_permitted = 0 OR (max_renewal_minor IS NOT NULL AND max_renewal_minor <= max_per_transaction_minor))
);

-- 12. Atomic Budget Reservations (E06b — SERIALIZABLE Concurrency Control, S06)
CREATE TABLE budget_reservations (
    reservation_id TEXT PRIMARY KEY,
    mandate_id TEXT NOT NULL REFERENCES commercial_mandates(mandate_id),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    idempotency_key TEXT NOT NULL,
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    offer_hash TEXT NOT NULL CHECK (LENGTH(offer_hash) = 64),
    status TEXT NOT NULL CHECK (status IN ('RESERVED', 'COMMITTED', 'RELEASED', 'EXPIRED')),
    reserved_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    UNIQUE (consumer_id, idempotency_key)
);

-- 13. Catalogues (E09)
CREATE TABLE catalogues (
    catalogue_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    catalogue_version TEXT NOT NULL,
    protocol_dialect TEXT NOT NULL CHECK (protocol_dialect IN ('GS1_OPENAPI', 'ACP_FEED', 'UCP_FEED', 'MCP_RESOURCE')),
    signed_catalog_sha256 TEXT NOT NULL CHECK (LENGTH(signed_catalog_sha256) = 64),
    published_at TEXT NOT NULL
);

-- 14. Products and Services (E08)
CREATE TABLE products_services (
    product_id TEXT PRIMARY KEY,
    catalogue_id TEXT NOT NULL REFERENCES catalogues(catalogue_id),
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    gtin TEXT CHECK (gtin IS NULL OR (LENGTH(gtin) BETWEEN 8 AND 14)),
    sku TEXT NOT NULL,
    product_type TEXT NOT NULL CHECK (product_type IN ('PHYSICAL_GOOD', 'DIGITAL_GOOD', 'COMMERCIAL_SERVICE', 'SUBSCRIPTION')),
    category TEXT NOT NULL,
    is_hedonic INTEGER NOT NULL DEFAULT 0 CHECK (is_hedonic IN (0, 1)),
    is_sponsored INTEGER NOT NULL DEFAULT 0 CHECK (is_sponsored IN (0, 1)),
    stock_available INTEGER NOT NULL CHECK (stock_available >= 0),
    structured_attributes_json TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 15. Prices and Promotions (E11)
CREATE TABLE prices_promotions (
    price_id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL REFERENCES products_services(product_id),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    unit_price_minor INTEGER NOT NULL CHECK (unit_price_minor >= 0),
    prior_30d_lowest_minor INTEGER NOT NULL CHECK (prior_30d_lowest_minor >= 0),
    cogs_floor_minor INTEGER NOT NULL CHECK (cogs_floor_minor >= 0),
    tax_vat_bps INTEGER NOT NULL CHECK (tax_vat_bps BETWEEN 0 AND 5000),
    promo_code TEXT,
    discount_minor INTEGER NOT NULL DEFAULT 0 CHECK (discount_minor >= 0),
    valid_from TEXT NOT NULL,
    valid_until TEXT NOT NULL,
    CHECK (unit_price_minor - discount_minor >= 0)
);

-- 16. Shopping Sessions (E13)
CREATE TABLE shopping_sessions (
    session_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    agent_id TEXT REFERENCES agent_identities(agent_id),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    channel TEXT NOT NULL CHECK (channel IN ('WEB', 'MOBILE_APP', 'AGENT_HEADLESS', 'USSD_LOW_BANDWIDTH')),
    autonomy_level TEXT NOT NULL CHECK (autonomy_level IN ('L0', 'L1', 'L2', 'L3', 'L4')),
    approval_prompts_shown INTEGER NOT NULL DEFAULT 0 CHECK (approval_prompts_shown >= 0),
    started_at TEXT NOT NULL,
    ended_at TEXT
);

-- 17. Offers (E10 — Cryptographically Bound Offer Snapshot, S27)
CREATE TABLE offers (
    offer_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES shopping_sessions(session_id),
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    product_id TEXT NOT NULL REFERENCES products_services(product_id),
    price_id TEXT NOT NULL REFERENCES prices_promotions(price_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    subtotal_minor INTEGER NOT NULL CHECK (subtotal_minor >= 0),
    tax_minor INTEGER NOT NULL CHECK (tax_minor >= 0),
    shipping_minor INTEGER NOT NULL CHECK (shipping_minor >= 0),
    total_minor INTEGER NOT NULL CHECK (total_minor = subtotal_minor + tax_minor + shipping_minor),
    recurring_flag INTEGER NOT NULL DEFAULT 0 CHECK (recurring_flag IN (0, 1)),
    is_sponsored INTEGER NOT NULL DEFAULT 0 CHECK (is_sponsored IN (0, 1)),
    offer_hash TEXT NOT NULL UNIQUE CHECK (LENGTH(offer_hash) = 64),
    terms_hash TEXT NOT NULL CHECK (LENGTH(terms_hash) = 64),
    merchant_signature TEXT NOT NULL,
    presented_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

-- 18. Consent and Approval Events (E07c — Bound to offer_hash, Anti-Fatigue Telemetry)
CREATE TABLE approval_events (
    approval_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    offer_id TEXT REFERENCES offers(offer_id),
    approval_type TEXT NOT NULL CHECK (approval_type IN ('DCM_MINT_SCA', 'LIVE_HITL_APPROVAL', 'STEP_UP_WEBAUTHN', 'IRREVERSIBILITY_ACK', 'DIFF_REAPPROVAL')),
    bound_offer_hash TEXT NOT NULL CHECK (LENGTH(bound_offer_hash) = 64),
    triggered_aif_factors TEXT NOT NULL,
    outcome TEXT NOT NULL CHECK (outcome IN ('APPROVED', 'REJECTED', 'TIMED_OUT', 'REVOKED')),
    response_latency_ms INTEGER NOT NULL CHECK (response_latency_ms >= 0),
    human_overrode_agent INTEGER NOT NULL DEFAULT 0 CHECK (human_overrode_agent IN (0, 1)),
    recorded_at TEXT NOT NULL
);

-- 19. Orders (E12)
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES shopping_sessions(session_id),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    offer_id TEXT NOT NULL REFERENCES offers(offer_id),
    bound_offer_hash TEXT NOT NULL CHECK (LENGTH(bound_offer_hash) = 64),
    policy_version TEXT NOT NULL REFERENCES policy_versions(policy_version),
    idempotency_key TEXT NOT NULL,
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    total_minor INTEGER NOT NULL CHECK (total_minor >= 0),
    delivery_country_iso2 TEXT NOT NULL CHECK (LENGTH(delivery_country_iso2) = 2),
    delivery_destination_sha256 TEXT NOT NULL CHECK (LENGTH(delivery_destination_sha256) = 64),
    status TEXT NOT NULL CHECK (status IN (
        'CREATED', 'PAYMENT_PENDING', 'CONFIRMED', 'ALLOCATED',
        'DISPATCHED', 'DELIVERED', 'CANCELLED', 'RETURN_OPENED', 'COMPLETED'
    )),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (consumer_id, idempotency_key)
);

-- 20. Payment Authorisations (E15 — Pillar 3 of Four-Way Separation; Zero Raw PANs!)
CREATE TABLE payment_authorisations (
    payment_auth_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    payment_consent_ref TEXT NOT NULL CHECK (payment_consent_ref LIKE 'pcr_%'),
    payment_rail TEXT NOT NULL CHECK (payment_rail IN ('CARD_TOKEN', 'INSTANT_A2A_ISO20022', 'OPEN_BANKING_VRP', 'UPI_AUTOPAY', 'MOBILE_MONEY')),
    surrogate_token_ref TEXT NOT NULL CHECK (surrogate_token_ref LIKE 'pm_ref_%'),
    sca_or_3ds_ref TEXT,
    authorised_minor INTEGER NOT NULL CHECK (authorised_minor >= 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    auth_status TEXT NOT NULL CHECK (auth_status IN ('APPROVED', 'SOFT_DECLINED_STEP_UP', 'HARD_DECLINED', 'TIMED_OUT_UNCERTAIN', 'VOIDED')),
    issuer_response_code TEXT NOT NULL,
    authorised_at TEXT NOT NULL
);

-- 21. Payments (E14 — Idempotent Multi-Rail Execution)
CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    payment_auth_id TEXT NOT NULL REFERENCES payment_authorisations(payment_auth_id),
    idempotency_key TEXT NOT NULL UNIQUE,
    payment_rail TEXT NOT NULL CHECK (payment_rail IN ('CARD_TOKEN', 'INSTANT_A2A_ISO20022', 'OPEN_BANKING_VRP', 'UPI_AUTOPAY', 'MOBILE_MONEY')),
    finality_semantics TEXT NOT NULL CHECK (finality_semantics IN ('REVERSIBLE_CHARGEBACK', 'IRREVOCABLE_COMPENSATE')),
    surrogate_token_ref TEXT NOT NULL CHECK (surrogate_token_ref LIKE 'pm_ref_%'),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    authorised_minor INTEGER NOT NULL CHECK (authorised_minor >= 0),
    captured_minor INTEGER NOT NULL DEFAULT 0 CHECK (captured_minor >= 0 AND captured_minor <= authorised_minor),
    refunded_minor INTEGER NOT NULL DEFAULT 0 CHECK (refunded_minor >= 0 AND refunded_minor <= captured_minor),
    status TEXT NOT NULL CHECK (status IN ('INTENT_CREATED', 'PENDING_UNCERTAIN', 'AUTHORISED', 'CAPTURED', 'SETTLED', 'DECLINED', 'VOIDED', 'REFUNDED', 'CHARGED_BACK')),
    psp_receipt_ref TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 22. Clearing and Settlement Records (E16)
CREATE TABLE clearing_settlement_records (
    settlement_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    uetr_or_batch_ref TEXT NOT NULL UNIQUE,
    rail_message_type TEXT NOT NULL CHECK (rail_message_type IN ('ISO8583_BATCH', 'ISO20022_PACS008', 'OPEN_BANKING_VRP', 'UPI_INSTANT', 'MOBILE_MONEY_FLOAT')),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    gross_minor INTEGER NOT NULL CHECK (gross_minor >= 0),
    interchange_and_scheme_fee_minor INTEGER NOT NULL CHECK (interchange_and_scheme_fee_minor >= 0),
    psp_fee_minor INTEGER NOT NULL CHECK (psp_fee_minor >= 0),
    net_merchant_minor INTEGER NOT NULL CHECK (net_merchant_minor = gross_minor - interchange_and_scheme_fee_minor - psp_fee_minor),
    settlement_status TEXT NOT NULL CHECK (settlement_status IN ('CLEARING', 'SETTLED', 'EXCEPTION')),
    settled_at TEXT
);

-- 23. Double-Entry Ledger Entries (E17a — Append-Only Accounting Conservation)
CREATE TABLE ledger_entries (
    ledger_entry_id TEXT PRIMARY KEY,
    journal_id TEXT NOT NULL,
    payment_id TEXT REFERENCES payments(payment_id),
    order_id TEXT REFERENCES orders(order_id),
    account_code TEXT NOT NULL,
    entry_side TEXT NOT NULL CHECK (entry_side IN ('DEBIT', 'CREDIT')),
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    posted_at TEXT NOT NULL
);

-- 24. Reconciliation Records (E17b — Merchant vs PSP Matching, S29)
CREATE TABLE reconciliation_records (
    reconciliation_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    settlement_id TEXT REFERENCES clearing_settlement_records(settlement_id),
    merchant_expected_minor INTEGER NOT NULL CHECK (merchant_expected_minor >= 0),
    psp_reported_minor INTEGER NOT NULL CHECK (psp_reported_minor >= 0),
    variance_minor INTEGER NOT NULL CHECK (variance_minor = merchant_expected_minor - psp_reported_minor),
    reconciliation_status TEXT NOT NULL CHECK (reconciliation_status IN ('MATCHED', 'DISCREPANCY_OPEN', 'ADJUSTED_RESOLVED')),
    camt_or_statement_ref TEXT,
    reconciled_at TEXT NOT NULL
);

-- 25. Fulfilment Records (E18)
CREATE TABLE fulfilment_records (
    fulfilment_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    carrier_or_provider TEXT NOT NULL,
    tracking_ref TEXT,
    promised_delivery_at TEXT NOT NULL,
    actual_delivery_at TEXT,
    pod_sha256 TEXT CHECK (pod_sha256 IS NULL OR LENGTH(pod_sha256) = 64),
    status TEXT NOT NULL CHECK (status IN ('ALLOCATED', 'DISPATCHED', 'DELAYED', 'DELIVERED', 'DIGITAL_PROVISIONED', 'FAILED')),
    updated_at TEXT NOT NULL
);

-- 26. Return Records (E19)
CREATE TABLE return_records (
    return_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    initiated_by_actor TEXT NOT NULL CHECK (initiated_by_actor IN ('CONSUMER', 'CONSUMER_AGENT_REMEDY')),
    statutory_withdrawal INTEGER NOT NULL CHECK (statutory_withdrawal IN (0, 1)),
    reason_code TEXT NOT NULL,
    rma_status TEXT NOT NULL CHECK (rma_status IN ('REQUESTED', 'RMA_ISSUED', 'IN_TRANSIT', 'RECEIVED_APPROVED', 'CONTESTED_ESCALATED', 'DENIED')),
    requested_at TEXT NOT NULL,
    resolved_at TEXT
);

-- 27. Refund Records (E20 — Original-Rail AML Lock & Idempotency, S19)
CREATE TABLE refund_records (
    refund_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    return_id TEXT REFERENCES return_records(return_id),
    idempotency_key TEXT NOT NULL UNIQUE,
    refund_minor INTEGER NOT NULL CHECK (refund_minor > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    is_compensating_a2a_payout INTEGER NOT NULL DEFAULT 0 CHECK (is_compensating_a2a_payout IN (0, 1)),
    returned_to_original_rail INTEGER NOT NULL DEFAULT 1 CHECK (returned_to_original_rail IN (0, 1)),
    human_approved INTEGER NOT NULL CHECK (human_approved IN (0, 1)),
    policy_version TEXT NOT NULL REFERENCES policy_versions(policy_version),
    status TEXT NOT NULL CHECK (status IN ('REQUESTED', 'AUTHORISED', 'SETTLED', 'FAILED_ESCALATED')),
    created_at TEXT NOT NULL
);

-- 28. Transaction Evidence / ADEF Bundles (E22 — Non-CoT, Tamper-Evident)
CREATE TABLE adef_transaction_evidence (
    bundle_id TEXT PRIMARY KEY CHECK (bundle_id LIKE 'adef_%'),
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    payment_id TEXT REFERENCES payments(payment_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    policy_version TEXT NOT NULL REFERENCES policy_versions(policy_version),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    offer_hash TEXT NOT NULL CHECK (LENGTH(offer_hash) = 64),
    prev_record_sha256 TEXT NOT NULL CHECK (LENGTH(prev_record_sha256) = 64),
    bundle_sha256 TEXT NOT NULL UNIQUE CHECK (LENGTH(bundle_sha256) = 64),
    enclave_signature TEXT NOT NULL,
    completeness_status TEXT NOT NULL CHECK (completeness_status IN ('COMPLETE', 'PARTIAL_EVIDENCE_GAP_S21')),
    store_private_cot INTEGER NOT NULL DEFAULT 0 CHECK (store_private_cot = 0),
    unilateral_llm_binding_adjudication_permitted INTEGER NOT NULL DEFAULT 0 CHECK (unilateral_llm_binding_adjudication_permitted = 0),
    retention_days INTEGER NOT NULL CHECK (retention_days BETWEEN 365 AND 3650),
    bundle_json TEXT NOT NULL,
    sealed_at TEXT NOT NULL
);

-- 29. Disputes (E21 — 17-Type Taxonomy + Mandatory Human Adjudication, H-ETH-02)
CREATE TABLE dispute_cases (
    dispute_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    adef_bundle_id TEXT NOT NULL REFERENCES adef_transaction_evidence(bundle_id),
    dispute_type_id TEXT NOT NULL CHECK (dispute_type_id LIKE 'DSP-%'),
    advisory_classification TEXT NOT NULL,
    evidence_gap_detected INTEGER NOT NULL DEFAULT 0 CHECK (evidence_gap_detected IN (0, 1)),
    human_adjudicator_id TEXT,
    decision_outcome TEXT NOT NULL CHECK (decision_outcome IN ('OPEN_INTAKE', 'PENDING_HUMAN_REVIEW', 'REFUND_GRANTED', 'PARTIAL_REMEDY', 'UPHELD_WITH_APPEAL_RIGHT', 'ESCALATED_EXTERNAL_ADR')),
    appeal_available INTEGER NOT NULL DEFAULT 1 CHECK (appeal_available = 1),
    opened_at TEXT NOT NULL,
    resolved_at TEXT,
    CHECK (decision_outcome IN ('OPEN_INTAKE', 'PENDING_HUMAN_REVIEW') OR human_adjudicator_id IS NOT NULL)
);

-- 30. Fraud Events (E23)
CREATE TABLE fraud_events (
    fraud_event_id TEXT PRIMARY KEY,
    order_id TEXT REFERENCES orders(order_id),
    payment_id TEXT REFERENCES payments(payment_id),
    agent_id TEXT REFERENCES agent_identities(agent_id),
    risk_score REAL NOT NULL CHECK (risk_score >= 0.0 AND risk_score <= 1.0),
    decision TEXT NOT NULL CHECK (decision IN ('ALLOW', 'STEP_UP_APPROVAL', 'MANUAL_REVIEW', 'BLOCK_FRAUD')),
    confirmed_fraud_label INTEGER CHECK (confirmed_fraud_label IS NULL OR confirmed_fraud_label IN (0, 1)),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    scored_at TEXT NOT NULL
);

-- 31. Security Incidents (E24)
CREATE TABLE security_incidents (
    incident_id TEXT PRIMARY KEY,
    threat_id TEXT NOT NULL CHECK (threat_id LIKE 'THR-%'),
    component_id TEXT NOT NULL CHECK (component_id LIKE 'ACRA-C%'),
    agent_id TEXT REFERENCES agent_identities(agent_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    severity TEXT NOT NULL CHECK (severity IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    containment_action TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('DETECTED', 'CONTAINED', 'RESOLVED')),
    detected_at TEXT NOT NULL
);

-- 32. Customer Support Interactions (E27 — Mandatory AI Disclosure, EU AI Act Art. 50)
CREATE TABLE customer_support_interactions (
    interaction_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    order_id TEXT REFERENCES orders(order_id),
    channel TEXT NOT NULL CHECK (channel IN ('WEB_CHAT', 'MOBILE_APP', 'VOICE', 'EMAIL')),
    ai_assisted INTEGER NOT NULL CHECK (ai_assisted IN (0, 1)),
    ai_disclosed INTEGER NOT NULL CHECK (ai_assisted = 0 OR ai_disclosed = 1),
    escalated_to_human INTEGER NOT NULL CHECK (escalated_to_human IN (0, 1)),
    resolved INTEGER NOT NULL CHECK (resolved IN (0, 1)),
    created_at TEXT NOT NULL
);

-- 33. Operational Telemetry (E28 — OpenTelemetry Spans & SLIs)
CREATE TABLE operational_telemetry (
    telemetry_id TEXT PRIMARY KEY,
    trace_id TEXT NOT NULL,
    span_id TEXT NOT NULL,
    component_id TEXT NOT NULL CHECK (component_id LIKE 'ACRA-C%'),
    event_type TEXT NOT NULL,
    latency_ms INTEGER NOT NULL CHECK (latency_ms >= 0),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    token_cost_microusd INTEGER NOT NULL DEFAULT 0 CHECK (token_cost_microusd >= 0),
    sli_met INTEGER NOT NULL CHECK (sli_met IN (0, 1)),
    recorded_at TEXT NOT NULL
);

-- 34. Satisfaction and Outcome Measurements (E29 — Explicit Synthetic Flag, DEC-005)
CREATE TABLE satisfaction_outcome_measurements (
    measurement_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES shopping_sessions(session_id),
    order_id TEXT REFERENCES orders(order_id),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    is_synthetic_persona INTEGER NOT NULL DEFAULT 1 CHECK (is_synthetic_persona IN (0, 1)),
    intent_fulfilment_score REAL NOT NULL CHECK (intent_fulfilment_score >= 0.0 AND intent_fulfilment_score <= 1.0),
    cognitive_workload_score REAL NOT NULL CHECK (cognitive_workload_score >= 0.0 AND cognitive_workload_score <= 100.0),
    trust_calibration_error REAL NOT NULL CHECK (trust_calibration_error >= 0.0 AND trust_calibration_error <= 1.0),
    purchase_regret_score REAL NOT NULL CHECK (purchase_regret_score >= 0.0 AND purchase_regret_score <= 1.0),
    merchant_net_margin_minor INTEGER NOT NULL,
    psp_net_margin_minor INTEGER NOT NULL,
    privacy_exposure_score REAL NOT NULL CHECK (privacy_exposure_score >= 0.0 AND privacy_exposure_score <= 1.0),
    measured_at TEXT NOT NULL
);

-- =============================================================================
-- Migration: 0002_audit_and_ledger_indexes.sql
-- Purpose: Operational, concurrency, reconciliation, and ADEF audit indexes
-- =============================================================================

CREATE INDEX idx_mandates_consumer_status ON commercial_mandates(consumer_id, status);
CREATE INDEX idx_mandates_agent_status ON commercial_mandates(agent_id, status);
CREATE INDEX idx_budget_res_mandate_status ON budget_reservations(mandate_id, status);
CREATE INDEX idx_offers_merchant_hash ON offers(merchant_id, offer_hash);
CREATE INDEX idx_orders_consumer_status ON orders(consumer_id, status);
CREATE INDEX idx_orders_merchant_status ON orders(merchant_id, status);
CREATE INDEX idx_payments_order_status ON payments(order_id, status);
CREATE INDEX idx_ledger_journal ON ledger_entries(journal_id);
CREATE INDEX idx_ledger_payment ON ledger_entries(payment_id);
CREATE INDEX idx_recon_status ON reconciliation_records(reconciliation_status);
CREATE INDEX idx_adef_order ON adef_transaction_evidence(order_id);
CREATE INDEX idx_disputes_type_outcome ON dispute_cases(dispute_type_id, decision_outcome);
CREATE INDEX idx_fraud_order ON fraud_events(order_id, decision);
CREATE INDEX idx_sec_inc_threat ON security_incidents(threat_id, severity);
CREATE INDEX idx_otel_trace ON operational_telemetry(trace_id, component_id);
