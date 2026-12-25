# Agentic Dispute Evidence Framework (ADEF) Specification (Stage 04  -  Sections 11.4 & 16)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 04` (Session `0012`) | **Date:** `2026-12-24`  
**Novelty Classification (`research/LITERATURE_GAP_MATRIX.md`):** **`NOVEL` / `INTEGRATIVE`** *(Highest originality EAC contribution)*  
**Machine-Readable Evidence Schema:** `disputes/adef_bundle.schema.json` (JSON Schema Draft 2020-12)  
**17-Category Dispute Taxonomy:** `disputes/dispute_taxonomy.csv` (`DSP-01`–`DSP-17` × `11` mandatory Section 16 fields)

---

## 1. Why Existing Payment Scheme Evidence Rules Fail Under Agentic Commerce
1. **Collapse of Legacy Device/IP Matching (`Visa CE 3.0`):** Under `Visa Compelling Evidence 3.0` (`Reason Code 10.4`, `EV-0067`), merchants rebut card-not-present fraud claims by linking two prior undisputed orders via identical consumer IP address or device fingerprint. Cloud-hosted AI shopping agents proxy requests from shared cloud IPs, breaking legacy compelling evidence and exposing merchants and PSPs to elevated `VAMP` dispute penalties (`EV-0088`).
2. **Payment Logs Miss Order-Field Drift (`You et al., 2026`):** Reconciling settled payment records alone cannot detect when an agent altered omitted order fields while matching the item and headline price shown on a narrow approval screen (`EV-0033`).
3. **Closed Card-Centric Predecessors vs Multi-Rail Reality:** `Mastercard Verifiable Intent` (`March 2026`, `PRT-007`) and `AP2 v0.2` VDC chains (`PRT-003`) confirm industry demand for cryptographic intent proofs, but `Mastercard Verifiable Intent` is card-centric and partner-gated, while irrevocable instant A2A rails (`ISO 20022`, `SEPA Instant`, `UPI`) and mobile money lack card-style chargeback schemes.
4. **Why Private Model Chain-of-Thought Is Prohibited (`Principle 5.8`):** `ADEF` strictly enforces `store_private_cot: false`. Private LLM reasoning traces are unfaithful post-hoc rationalisations, pose severe PII/trade-secret leakage hazards, and vary non-portably across closed-weights vendors. `ADEF` relies exclusively on **observable actions, signed mandates, bound offer snapshots, policy versions, model/software versions, and external cryptographic receipts**.

---

## 2. All 14 Mandatory Section 11.4 ADEF Evidence Dimensions (`adef_bundle.schema.json`)

| # | Section 11.4 Attribute | Schema Path | Deterministic Integrity & Privacy Rule |
| :---: | :--- | :--- | :--- |
| 1 | **Original intent** | `original_intent` | SHA-256 `intent_sha256`, redacted structured summary, timestamp, `M01` ambiguity score. |
| 2 | **Delegated authority** | `delegated_authority` | `mandate_id`, version, `mandate_sha256`, principal/agent IDs, autonomy level, revocation status at commit. |
| 3 | **Offer information & relevant terms** | `offer_snapshot` | Complete canonical `offer_hash`, verified merchant ID, amount/currency, `terms_hash`, recurring flag. |
| 4 | **Agent actions** | `agent_actions` | Ordered sequence of observable tool invocations, `model_adapter_version`, and structured decision summaries (**zero private CoT**). |
| 5 | **Approval events** | `approval_events` | Cryptographic `approval_id`, type (`DCM_MINT_SCA`, `LIVE_HITL_APPROVAL`, `DIFF_REAPPROVAL`, etc.), pinned `bound_offer_hash`, outcome. |
| 6 | **Payment events** | `payment_events` | Rail (`CARD_TOKEN`, `INSTANT_A2A_ISO20022`, `OPEN_BANKING_VRP`, `UPI_AUTOPAY`, `MOBILE_MONEY`), surrogate `pm_ref_*` (**zero raw PANs**), idempotency key, PSP receipt. |
| 7 | **Fulfilment events** | `fulfilment_events` | Carrier/digital-provisioning milestones and verifiable `pod_sha256` Proof-of-Delivery hashes. |
| 8 | **Relevant policy decisions** | `policy_decisions` | Immutable `policy_version`, `jurisdiction_code`, deterministic verdict (`ALLOW`/`REQUIRE_HITL`/`DENY`), and reason codes. |
| 9 | **Exceptions** | `exceptions` | Structured timeouts (`S11`), drift alerts (`S27`), revocation races (`S17`), reconciliation breaks (`S29`), and outages (`S16`). |
| 10 | **Evidence provenance** | `evidence_provenance` | Collector service ID, software version, explicit `COMPLETE` vs `PARTIAL_EVIDENCE_GAP_S21` completeness flag (`S21`). |
| 11 | **Integrity verification** | `integrity_verification` | `SHA-256` append-only hash chain (`prev_record_sha256`, `bundle_sha256`) signed by `ACRA-C14` enclave key. |
| 12 | **Privacy & access restrictions** | `privacy_and_access` | `data_consent_receipt_id`, list of redacted fields (`M24`), role-based viewer allowlist, `pii_minimised: true`. |
| 13 | **Retention requirements** | `retention` | Statutory retention window (`365..3650` days), legal basis (e.g., AML 5-yr vs DPDP 1-yr security logs), deletion timestamp. |
| 14 | **Remedy & appeal history** | `remedy_and_appeal_history` | Dispute type (`DSP-01`–`DSP-17`), advisory classification (`M14`/`M15`), mandatory `human_adjudicator_id`, decision outcome, and appeal flag. |

---

## 3. Mandatory Governance Rule: Advisory Assistance vs Binding Human Adjudication (`H-ETH-02`)
Per Master Project Directive Section 16 and `EU GDPR Art. 22` (`REG-17`), **an LLM MUST NEVER act as the sole adjudicator of disputed consumer rights**:
- `adef_bundle.schema.json` enforces `"unilateral_llm_binding_adjudication_permitted": {"const": false}`.
- Models `M14` (Dispute Classification) and `M15` (Evidence-Based Dispute Assistance) operate strictly in **advisory triage mode**: validating SHA-256 bundle integrity, flagging missing artifacts (`S21`), classifying against `DSP-01`–`DSP-17`, and routing clearly uncontested policy-bounded refunds (`M16`, e.g., verified duplicate debit or RMA receipt) while **escalating every contested claim to a named human adjudicator** with full consumer appeal rights (`S20`, `S21`, `LAB-17`).

---

## 4. Summary of the 17-Category Conventional & Agentic Dispute Taxonomy (`disputes/dispute_taxonomy.csv`)

| ID | Dispute Type | Core Trigger | Decision Authority & Mandatory Human Review |
| :--- | :--- | :--- | :--- |
| `DSP-01` | Unauthorised transactions | Consumer denies authorising purchase/payment | Issuer/PSP & Human Adjudicator (statutory burden of proof) |
| `DSP-02` | Mandate violations | Executed transaction breached DCM bounds | Human Adjudicator & Enclave Operator |
| `DSP-03` | Misinterpreted consumer intent | Broad-cap purchase missed consumer's true goal | Merchant (withdrawal) / Human Adjudicator (contested) |
| `DSP-04` | Incorrect product selection | Wrong SKU/size or unapproved substitution (`S08`/`S15`) | Merchant / Human Adjudicator |
| `DSP-05` | Incorrect amounts | Charged total differs from `offer_hash` (`S27`) | Deterministic check (uncontested) / Human Adjudicator |
| `DSP-06` | Duplicate payments | Multiple debits for one order (`S10`/`S11`) | Deterministic refund (`M16`) / Human Adjudicator (cross-rail) |
| `DSP-07` | Fraudulent merchants | Impersonation (`S14`) or shell non-delivery | Issuer/Acquirer Compliance & Human Adjudicator + AML |
| `DSP-08` | Non-delivery | Paid order never arrived or provisioned (`S18`) | Policy refund (`M16`) / Human Adjudicator (contested PoD) |
| `DSP-09` | Defective products | Damaged, unsafe, or non-conforming goods | Merchant / Human Adjudicator (safety/defect review) |
| `DSP-10` | Misleading information | Deceptive listing, dark patterns, or sponsored bias (`S28`) | Human Adjudicator (representation audit) |
| `DSP-11` | Subscription disputes | Unwanted renewal or price hike beyond cap (`S26`) | Human Adjudicator (contested recurring consent) |
| `DSP-12` | Failed refunds | Approved refund never settled to consumer | Human Finance/Dispute Adjudicator + AML exception check |
| `DSP-13` | Agent errors | Software bug or order-field drift (`You 2026`) | Human Adjudicator & Agent Provider Liability Desk |
| `DSP-14` | Model-provider failures | Upstream LLM outage/drift broke checkout (`S15`/`S16`) | Human Adjudicator & SRE/Vendor Governance |
| `DSP-15` | Conflicting agent instructions | Competing agents or user-vs-agent race (`S06`/`S17`) | Human Adjudicator using deterministic causal timestamps |
| `DSP-16` | Payment execution errors | Timeout uncertainty (`S11`) or reconciliation break (`S29`) | PSP Ops & Human Adjudicator |
| `DSP-17` | Incomplete transaction evidence | Missing/corrupted ADEF artifacts (`S21`) | **Human Adjudicator ONLY** (presumption favours consumer on unproven claims) |
