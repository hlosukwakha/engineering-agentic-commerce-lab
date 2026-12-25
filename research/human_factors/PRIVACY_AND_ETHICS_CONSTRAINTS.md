# Privacy-by-Design and Ethical Governance Constraints (Stage 03  -  Section 5.5 & 5.6)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 03` (Session `0009`) | **Date:** `2026-12-24`  
**Applies To:** `ACRA` (`Stage 04`), Canonical Data Model (`Stage 05`), `M02`/`M12`/`M19`/`M21`/`M23`/`M24` (`Stage 06`), Reference Platform (`Stage 07`), and `ADEF` (`Stage 07`–`08`).

---

## 1. Strict Four-Way Legal and Technical Governance Separation (Mandatory Invariant)
In accordance with Principle 5.5, EU `GDPR` (`Reg. 2016/679`), `PSD2/PSD3/PSR`, `eIDAS 2.0`, Nigeria `NDPA 2023`, and India `DPDP Rules 2025`, the reference architecture MUST store, enforce, audit, and revoke four legally distinct primitives in **separate schemas and policy gates**  -  never collapsing them into a single blanket checkbox or OAuth token:

| Governance Primitive | Legal & Normative Basis | Technical Representation in EAC | Revocation & Expiry Semantics | Prohibition |
| :--- | :--- | :--- | :--- | :--- |
| **1. Data-Processing Consent** | `GDPR` Arts. 6–7, 25; `NDPA 2023`; `DPDP Rules 2025`; `APPI`; `CCPA/CPRA` | Granular `DataConsentReceipt` scoped by purpose (`discovery`, `personalisation`, `dispute_evidence`), field categories, and retention TTL (`M24`). | Instantly withdrawable as easily as given; withdrawing personalisation consent falls back to non-personalised mode without blocking checkout. | NEVER implies permission to enter a contract or charge a payment rail. |
| **2. Contractual Authority** | Contract & agency law (`EU CRD`, `US UETA Sec. 14`, `ZA ECTA s. 20`, `PSD3` agency bounds) | Signed canonical **Delegated Commerce Mandate (`DCM`)** bounding merchants, SKUs, price ceilings, delivery terms, and recurring rules (`M04`). | Principal can suspend/revoke synchronously (`S17`); expires automatically at `valid_until`. | Valid `DCM` alone NEVER overrides statutory SCA or GDPR data-minimisation rules. |
| **3. Payment Consent / Authorisation** | `EU PSD2/PSR` Art. 64; `UK VRP`; `AU PayTo`; `IN UPI AutoPay`; `US Reg E/Z` | Rail-specific payment authorisation proof (`AP2` Payment Mandate / `SPT` / `VRP` mandate / live SCA confirmation) dynamically linked to exact amount & payee. | Revocable via PSP/ASPSP/TSP (`SPT` hard rejection, `VRP` revocation); single-use or strictly capped. | NEVER conflated with merchant data-sharing consent or unrestricted wallet access. |
| **4. Technical Authentication** | `FIDO2/WebAuthn`; `OIDC Core 1.0`; `OAuth RFC 8693/9449`; `Visa TAP`; `eIDAS 2.0` | Verifiable cryptographic identity of principal (`WebAuthn`), agent (`DPoP`/`act`), and merchant (`VC`/Agent Card). | Short-lived sender-constrained tokens + revocation registries. | Valid technical credentials NEVER confer unrestricted commercial or spending authority (`Principle 5.1`). |

---

## 2. Privacy-by-Design & Context Minimisation Specification (Anchoring Deterministic `M24`)
Directly addressing **You et al. (2026)** (`EV-0033`  -  purchase agents unnecessarily disclosing buyer personal data during execution) and `GDPR Art. 25` (`EV-0060`):
1. **Zero Raw Payment Credentials in LLM Contexts (`PBD-01`):** Raw card PANs, CVVs, bank account numbers, mobile-money PINs, and raw SCA tokens MUST NEVER enter any foundation-model prompt, context window, or external LLM API payload. All payment instruments are represented to agents strictly as opaque, non-redeemable surrogate references (`pm_ref_xxxx`) resolved only inside the deterministic Payment Gateway/Token Vault (`EMV Tokenisation` / `SPT`).
2. **Deterministic Context Redaction Gateway (`PBD-02`, `M24`):** Before any outbound model call, a deterministic proxy strips or tokenises direct identifiers (full name, street address, phone, email, IBAN, tax ID), passing only task-essential attributes (e.g., postal zone for shipping calculation, sizing/functional constraints). Model `M24` computes an auditable **Field-Sensitivity Exposure Score** per hop (`User -> Agent -> LLM -> Merchant -> PSP`) and blocks calls exceeding purpose-bound disclosure budgets.
3. **Purpose-Bound Retention & Statutory Reconciliation (`PBD-03`):**
   - Ephemeral conversational reasoning context: session-only or short-TTL encrypted storage (configurable opt-out).
   - `ADEF` Dispute & Financial Evidence Bundles: privacy-minimised structured hashes & role-scoped records retained strictly for statutory AML/tax/dispute periods (e.g., `1 year` India DPDP Rule 6(1)(e) security logs; `5 years` AML/RBI financial records), with cryptographic erasure of non-statutory PII upon request.
4. **Data Residency & Model-Adapter Routing (`PBD-04`, `REG-23`):** Jurisdictions with strict payment-data localisation (`India RBI`, `Nigeria CBN`, `EU GDPR Ch. V`) enforce deterministic regional endpoint pinning (`M13`) and local redaction prior to any cross-border inference hop.
5. **No Private Chain-of-Thought Storage (`PBD-05`, `Principle 5.8`):** `ADEF` records observable structured inputs, policy versions, signed offers, and decision summaries  -  never raw private model chain-of-thought logs, which risk sensitive-data leakage and offer unreliable post-hoc rationalisations.

---

## 3. Hard Ethical & Multi-Stakeholder Constraints (Non-Negotiable Feasibility Bounds for `MCUM` / `M19`)
Per Master Project Directive Principle 5.6, financial optimisation across Consumers, Merchants, and PSPs MUST treat the following eight ethical and legal invariants as **hard feasibility constraints (`g_k(x) <= 0`)**, never as weighted preferences that can be traded off for higher conversion or margin:

| Constraint ID | Hard Ethical / Legal Boundary | Formal Enforcement Mechanism |
| :--- | :--- | :--- |
| **`H-ETH-01`** | **Zero Unauthorised Financial Execution:** No transaction executes without valid deterministic DCM or live principal approval + required SCA. | Deterministic `M04` Policy Engine + `CF10`/`CF11`/`CF12` fail-closed gates. |
| **`H-ETH-02`** | **Zero Unilateral LLM Dispute Adjudication:** No LLM may issue a legally binding denial of disputed consumer rights without human adjudication and appeal. | Deterministic `CF22` workflow forcing human adjudicator sign-off (`M14`/`M15` advisory only). |
| **`H-ETH-03`** | **Zero Manipulative Dark Patterns & Undisclosed Steering:** Sponsored placements, affiliate commissions, and recurring commitments must be explicitly labelled; zero deceptive urgency or roach-motel revocations. | Offer-schema validation (`is_sponsored`, `recurring_permitted: false` default) + UI neutrality audit (`S26`, `S28`). |
| **`H-ETH-04`** | **Zero Raw Credential / Excessive PII Leakage to Models:** Zero PANs/PINs/unredacted PII sent to external LLM APIs. | Deterministic `M24` Context Redaction Gateway + CI secret/PII leakage assertions. |
| **`H-ETH-05`** | **Protected-Group Non-Discrimination & Exposure Fairness Floor:** Recommendations, pricing, and fraud scoring must satisfy documented disparity bounds across consumer cohorts and SMB vs enterprise merchants. | Continuous `M12` & `M21` fairness audits blocking deployment on threshold breach (`S23`). |
| **`H-ETH-06`** | **Mandatory Accessibility & Vulnerable-Consumer Protection Floor:** All consumer oversight controls must meet `WCAG 2.2 AA` and enforce `M23` protective spend/irreversibility defaults for vulnerable users. | Automated accessibility checks + deterministic `M23` guardrails (`LAB-04`, `LAB-23`). |
| **`H-ETH-07`** | **Anti-Collusion & Competition Integrity:** Autonomous merchant pricing/negotiation agents (`M10`) are prohibited from cross-merchant collusive signalling or margin-floor circumvention. | Deterministic negotiation guardrails + collusion-pattern telemetry (`REG-15`). |
| **`H-ETH-08`** | **Financial Integrity & Safety Over Availability:** During policy-engine, revocation-store, or ledger outages, payment execution MUST fail closed rather than failing open (`Principle 5.4`, `S16`, `S30`). | Fail-closed circuit breakers (`CF26`, `CF27`) verified under chaos tests. |
