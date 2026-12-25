# Delegated Commerce Mandate (DCM) Specification

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Stage:** `Stage 04`  -  Reference Architecture and Protocol Analysis (Session `0011`)  
**Version:** `1.0.0` | **Date:** `2026-12-24`  
**Governing ADR:** `ADR-004` (Canonical Internal DCM with Bidirectional Protocol Adapters)  
**Machine-Readable Schema:** `architecture/agentic/dcm.schema.json` (JSON Schema Draft 2020-12)  
**Service Interface Contract:** `architecture/agentic/dcm_openapi.yaml` (OpenAPI 3.1.0 for `ACRA-C06`)  
**Verification Vectors:** `architecture/agentic/dcm_test_vectors.json` (`5` positive + `17` negative vectors validated by `tests/test_dcm_schema.py`)  
**Vector Diagram Sources:** `FIG-014` (`figures/source/fig-014.mmd`, ER Schema), `FIG-015` (`figures/source/fig-015.mmd`, Lifecycle State Machine)

---

## 1. Purpose and Positioning (Avoiding Protocol Proliferation)
Per Master Project Directive Section 11.2 and our Stage `01` Literature Gap Validation (`research/LITERATURE_GAP_MATRIX.md`), the **Delegated Commerce Mandate (`DCM`)** is classified as an **`INCREMENTAL`** interoperable canonical internal data model  -  **not** a competing wire transport standard. While existing 2025–2026 specifications (`AP2 v0.2`, `ACP`, `Stripe SPTs`, `OAuth 2.0 RAR`, `UK VRP`, `India UPI AutoPay`) address isolated transport or rail-specific subsets of delegation, none unify all five deterministic guarantees required across Card, Instant A2A, and Mobile Money rails:
1. **Cross-rail atomic concurrent aggregate budget enforcement** under `SERIALIZABLE` locking (`S06`, `ADR-006`).
2. **Complete cryptographically bound offer-snapshot pinning (`offer_hash`)** defeating post-approval order-field drift (`You et al., 2026`, `S27`).
3. **Synchronous mid-flight revocation semantics** checked immediately before payment commit (`S09`, `S17`).
4. **Strict four-way legal/technical governance separation** (`DataConsentReceipt` ≠ `DCM` ≠ `PaymentConsent` ≠ `WebAuthn/DPoP Auth`, `ADR-007`).
5. **Independent `remedy_authority`** (`Wu et al., 2026`) enabling post-purchase returns/refunds/dispute intake without granting purchasing spend power (`PV-04`).

---

## 2. Coverage of All 18 Mandatory Section 11.2 Mandate Dimensions (`FIG-014`)

| # | Section 11.2 Dimension | Canonical JSON Schema Path | Hard Deterministic Validation Rule |
| :---: | :--- | :--- | :--- |
| 1 | **Issuer & principal identity** | `issuer_and_principal` | Non-empty `issuer_id`, `principal_id`, ISO country `principal_jurisdiction`, and `auth_proof_ref` (`^auth_`). |
| 2 | **Agent identity** | `agent_identity` | Registered `agent_id` (`^agt_`), `agent_credential_type`, and RFC 8693 `act_chain` (`1..3` hops). |
| 3 | **Mandate purpose** | `mandate_purpose` | Plain-language summary, harmonised `autonomy_level` (`L1`–`L4`), task categories, and `original_intent_sha256`. |
| 4 | **Permitted actions** | `permitted_actions` | Strict enum allowlist (excludes `ADJUDICATE_DISPUTE` & direct ledger mutation); paired with independent `remedy_authority`. |
| 5 | **Permitted merchants** | `permitted_merchants` | `ALLOWLIST_ONLY` or `VERIFIED_REGISTRY_WITH_DENYLIST`, MCC allowlist, and `require_cryptographic_merchant_identity: true` (`const`). |
| 6 | **Product restrictions** | `product_restrictions` | Allowed/blocked categories, optional GTINs, `substitution_policy`, and `require_bound_offer_hash: true` (`const`). |
| 7 | **Financial limits** | `financial_limits` | Non-negative integer minor units (`max_per_transaction_minor <= max_aggregate_minor`), rolling window, `spent + reserved <= aggregate`, `enforce_atomic_reservation: true` (`const`). |
| 8 | **Currency** | `financial_limits.currency` | Strict ISO 4217 3-letter uppercase code (`^[A-Z]{3}$`); cross-currency charges rejected unless converted inside bound offer. |
| 9 | **Temporal validity** | `temporal_validity` | Strict RFC 3339 UTC timestamps (`valid_from < valid_until`, `issued_at <= valid_until`), bounded `max_offer_ttl_seconds` (`30..86400`). |
| 10 | **Payment methods** | `payment_method_restrictions` | Permitted rails (`CARD_TOKEN`, `INSTANT_A2A_ISO20022`, `OPEN_BANKING_VRP`, `UPI_AUTOPAY`, `MOBILE_MONEY`), opaque surrogate refs (`^pm_ref_`, **zero raw PANs**), and `require_explicit_irreversibility_confirmation`. |
| 11 | **Geographic restrictions** | `geographic_restrictions` | ISO 3166-1 alpha-2 merchant & delivery country allowlists plus `cross_border_policy` (`FORBID` / `REQUIRE_HUMAN_APPROVAL` / `ALLOW_WITH_STRICTER_LAW`). |
| 12 | **Approval thresholds** | `approval_thresholds` | `hitl_above_minor`, novel-merchant/substitution/irreversible-rail HITL flags, `max_prompts_per_session_fatigue_cap` (`1..10`), and `M23` `vulnerability_protection_tier`. |
| 13 | **Delegation restrictions** | `delegation_restrictions` | Hard cap `max_delegation_depth <= 2`, `current_depth <= max_delegation_depth`; if `allow_sub_delegation == false`, `max_delegation_depth` MUST equal `0`. |
| 14 | **Revocation status** | `revocation` | 6-state lifecycle (`DRAFT`, `ACTIVE`, `SUSPENDED`, `REVOKED`, `EXPIRED`, `CONSUMED`), `synchronous_check_required: true` (`const`), and mandatory `revoked_at` when `REVOKED`. |
| 15 | **Legal & policy references** | `legal_and_policy_references` | `jurisdiction_code` (`JUR-01`–`JUR-11`), `policy_version`, strictly separated `data_consent_receipt_id` (`^dcr_`) & `payment_consent_ref` (`^pcr_`), `terms_hash`, and statutory refs. |
| 16 | **Cryptographic integrity** | `cryptographic_integrity` | `Ed25519`/`ES256`/`RS256`, `key_id`, `principal_signature`, `signed_payload_sha256`, and `webauthn_assertion_ref` (`^wa_`). |
| 17 | **Mandate version** | `mandate_version` + `schema_uri` | SemVer (`1.0.0`) pinned to canonical `schema_uri`. |
| 18 | **Evidence requirements** | `evidence_requirements` | `adef_enabled: true` (`const`), `store_private_cot: false` (`const`), required observable artifact list, and statutory `retention_days` (`365..3650`). |

*Additional Hard Safety Extensions Enforced:* `recurring_restrictions` (default `recurring_permitted: false`; if enabled, requires explicit `max_renewal_minor <= max_per_transaction_minor` and `max_billing_cycles >= 1` to prevent `S26` silent renewals) and `offer_binding` (`CLOSED_OFFER_HASH` mandates a 64-hex SHA-256 `bound_offer_hash` preventing `S27` price/term drift).

---

## 3. Lifecycle State Machine & Synchronous Revocation Semantics (`FIG-015`)
1. **Six Authoritative States:** `DRAFT` -> `ACTIVE` -> (`SUSPENDED` <-> `ACTIVE`) -> terminal states `{REVOKED, EXPIRED, CONSUMED}`.
2. **Atomic Budget Reservation (`ACRA-C06`, `ADR-006`):** Within `ACTIVE`, every payment proposal executes a PostgreSQL `SERIALIZABLE` row lock on `mandate_id`:
   - Checks `status == "ACTIVE"`, `valid_from <= now_utc < valid_until`, and synchronous Redis/DB revocation flag.
   - Checks `amount_minor <= max_per_transaction_minor` and `spent_minor + reserved_minor + amount_minor <= max_aggregate_minor`.
   - Increments `reserved_minor += amount_minor` with an idempotency key and reservation TTL (`30..900s`).
   - On confirmed settlement: `reserved_minor -= amount_minor`, `spent_minor += amount_minor`; if `SINGLE_USE` or remaining budget `== 0`, transitions to `CONSUMED`.
   - On decline, abort, or timeout rollback: releases `reserved_minor -= amount_minor`.
3. **Mid-Flight Revocation Semantics (`S09`, `S17`):**
   - Triggering `POST /v1/mandates/{mandate_id}/revoke` immediately writes `REVOKED` to PostgreSQL and synchronous Redis cache.
   - Any checkout proposal not yet submitted to the external PSP fails closed immediately (`409 MANDATE_REVOKED`).
   - If a payment instruction was already transmitted to an external rail milliseconds prior to revocation, `ACRA-C10` records the exact causal timestamps in `ADEF`, prevents capture (on two-step cards via void) or initiates an automatic policy-bounded cancellation/compensating refund (`CF13`/`CF21`).
   - **Independent Remedy Survival:** Transitioning a purchasing mandate to `CONSUMED` or `EXPIRED` does NOT strip an independently scoped `remedy_authority` from pursuing returns or dispute intake on already-completed orders (unless explicitly revoked by the principal).

---

## 4. Bidirectional Protocol Interoperability Mapping Table (`ACRA-C11`)
*Strict Anti-Invention Rule (Section 8):* Maps only verified primary protocol capabilities audited in Session `0004` (`research/protocols/PROTOCOL_VERIFICATION_REPORT.md`); gaps not supported natively by an external protocol remain enforced inside `ACRA-C06` (`TB-03`).

| Canonical DCM Concept | `AP2 v0.2` (FIDO Alliance, Apache-2.0) | `ACP` (`2026-04-17`) + `Stripe SPT` | `OAuth 2.0` (`RFC 8693` / `9396` / `9449`) | `UK VRP` / `India UPI AutoPay` | Gap Enforced Exclusively in `ACRA-C06` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Principal & Agent Identity** | Chained Verifiable Digital Credentials (VDCs) | Session auth + checkout caller credentials | `sub` + `act` chain (`RFC 8693`) + `DPoP` (`RFC 9449`) | Bank PSU SCA + TPP eIDAS / NPCI handle | Unified cross-rail identity provenance in `ADEF` |
| **Intent & Offer Binding** | Open/Closed Checkout Mandate VDC | Checkout session cart/line items | `authorization_details` JSON (`RFC 9396`) | Payee & fixed/variable amount consent | Full canonical `offer_hash` drift check (`S27`, `You et al. 2026`) |
| **Financial & Concurrent Limits** | Payment Mandate amount bounds | SPT `max_amount`, currency, expiry | `authorization_details` monetary fields | VRP per-tx & periodic max caps / UPI AutoPay cap | Cross-rail atomic `SERIALIZABLE` aggregate budget lock (`S06`) |
| **Payment Credentials** | Payment Mandate referencing rail instrument | Scoped revocable `SPT` (`fpan`/`agentic_token`/`dpan`) | Access token referencing payment resource | Bank account consent / UPI mandate UMN | Surrogate `pm_ref_*` isolation (zero PANs in `TB-02`) |
| **Revocation** | VDC revocation / status check | Hard rejection of revoked SPTs + webhooks | Token revocation (`RFC 7009`) + short TTL | Instant bank/app VRP or UPI mandate revocation | Unified synchronous pre-commit kill-switch across all rails (`S17`) |
| **Independent Remedy Authority** | Not natively separated | Order/refund webhooks (no separate remedy scope) | Custom RAR action type | Not natively separated | Dedicated `remedy_authority` object (`Wu et al., 2026`, `PV-04`) |
| **Non-CoT Evidence & Human Adjudication** | VDC audit chain | Order & SPT lifecycle webhooks | Token issuance logs only | Bank execution & `camt.054` receipts | Tamper-evident `ADEF` bundle + `store_private_cot: false` + `H-ETH-02` |
