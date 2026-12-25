# Agentic Commerce Reference Architecture (ACRA) Specification

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Stage:** `Stage 04`  -  Reference Architecture and Protocol Analysis (Session `0010`)  
**Version:** `1.0.0` | **Date:** `2026-12-24`  
**Machine-Readable Component Registry:** `architecture/agentic/acra_components.json` (`15` components across `6` trust boundaries)  
**Architecture Decision Records:** `architecture/adr/ADR_INDEX.md` (`ADR-001`–`ADR-010`)  
**Vector Diagram Sources:** `figures/source/fig-011.puml` (C4 Context), `figures/source/fig-012.puml` (C4 Container), `figures/source/fig-027.puml` (Trust Boundaries)

---

## Architectural Design Philosophy & Non-Negotiable Principles
The **Agentic Commerce Reference Architecture (`ACRA`)** is a vendor-neutral, model-neutral, multi-rail blueprint enabling conventional electronic and mobile commerce ecosystems to evolve safely from assistive discovery (`L1`) and supervised workflows (`L2`) to bounded autonomous execution (`L3`–`L4`). `ACRA` is classified as an **`INTEGRATIVE`** architectural contribution (`research/LITERATURE_GAP_MATRIX.md`): it builds on classical complete-mediation principles (`Saltzer & Schroeder, 1975`) and external deterministic enforcement (`Wu et al., 2026`), unifying them with multi-rail Card/A2A/Mobile-Money payment semantics, concurrent atomic ledgers, four-way privacy separation, adaptive human oversight (`M05`), and open dispute evidence (`ADEF`).

Every architectural decision enforces all eight Section 5 principles: **Human Sovereignty (`P5.1`)**, **Separation of Intelligence and Authority (`P5.2`)**, **Bounded Autonomy (`P5.3`)**, **Fail-Safe Commercial Execution (`P5.4`)**, **Privacy by Design (`P5.5`)**, **Multi-Stakeholder Sustainability (`P5.6`)**, **Vendor & Model Neutrality (`P5.7`)**, and **Evidence-Based Accountability (`P5.8`)**.

---

## Viewpoint 1  -  C4 System Context Diagram (`FIG-011`)
*Source:* `figures/source/fig-011.puml`

At the system context level, **ACRA** mediates commercial workflows among **seven external stakeholder ecosystems**:
1. **Consumers (`ACT-01`):** Author natural-language intent, mint/revoke Delegated Commerce Mandates (`DCM`), review complete offer snapshots (`offer_hash`), complete WebAuthn/accessible SCA, operate the Emergency Kill-Switch, and submit disputes/appeals.
2. **Merchants & Marketplaces (`ACT-02`, `ACT-03`):** Publish cryptographically verified identity credentials, GS1-structured product catalogues, signed TTL-bounded offer quotes, atomic inventory, OMS webhooks, and dispute evidence.
3. **Payment Service Providers, Networks & Issuers (`ACT-04`, `ACT-05`, `ACT-06`):** Execute tokenised card authorisations/captures, instant `ISO 20022`/Open Banking `VRP`/`UPI` credit transfers, mobile-money push payments, clearing/settlement, refunds, and scheme dispute exchange.
4. **Foundation Model Providers (`ACT-08`):** Supply stateless probabilistic reasoning via swappable adapters behind a deterministic Context Redaction Gateway (receiving zero raw PANs or unconsented PII), supplemented by deterministic offline mocks (`DEC-007`).
5. **Identity & Trust Providers (`ACT-09`):** Provide `FIDO2/WebAuthn` authenticators, `OIDC`/`eIDAS 2.0` EUDI Wallet verification, and merchant/agent signing registries (`W3C VC`/`DID`, `Visa TAP`).
6. **Fulfilment & Logistics Providers (`ACT-10`):** Supply carrier shipment milestones and cryptographic/verifiable Proof-of-Delivery (`PoD`) events feeding directly into `ADEF`.
7. **Human Dispute Adjudicators, ADR Bodies & Regulators (`ACT-11`):** Perform mandatory human adjudication on contested consumer rights (`H-ETH-02`) and audit immutable compliance/DORA records.

---

## Viewpoint 2  -  C4 Container Diagram & Separation of Intelligence and Authority (`FIG-012`)
*Source:* `figures/source/fig-012.puml` | *Governing Decision:* `ADR-001`

`ACRA` enforces a hard physical and logical boundary between **Untrusted Probabilistic Reasoning (`TB-02`)** and the **Deterministic Commerce Authority & Policy Enclave (`TB-03`)**:

| Container ID | Container Name | Trust Zone | Execution Semantics | Technology Baseline (`DEC-008`, `ADR-002`) |
| :--- | :--- | :---: | :--- | :--- |
| `ACRA-C01` | Consumer Web & Mobile Reference Clients | `TB-01` | Deterministic UI (`WCAG 2.2 AA`) | React / Next.js + Kotlin / Jetpack Compose |
| `ACRA-C02` | Commerce Agent Runtime & Tool Router | `TB-02` | Probabilistic Orchestrator (Propose-Only) | Python 3.12 async runtime + MCP/A2A clients |
| `ACRA-C04` | Model Provider Adapter & Offline Mock Router | `TB-02` | Swappable Adapter (`M13`) | Python provider-neutral adapter interface |
| `ACRA-C03` | Context Redaction & Privacy Gateway | `TB-03` | Strictly Deterministic (`M24`) | FastAPI proxy + deterministic PII/PAN redactor |
| `ACRA-C05` | Identity, Auth & Four-Way Consent Service | `TB-03` | Strictly Deterministic (`L0`) | OIDC/OAuth 2.0 (`RFC 8693/9396/9449`), WebAuthn |
| `ACRA-C06` | DCM & Atomic Budget Service | `TB-03` | Strictly Deterministic (`M04`, `M09`) | FastAPI + PostgreSQL `SERIALIZABLE` + Redis revocation |
| `ACRA-C07` | Deterministic Policy Engine (Policy-as-Code) | `TB-03` | Strictly Deterministic (`L0`, `CF26`) | Open Policy Agent (`OPA`/Rego) / embedded deterministic engine |
| `ACRA-C08` | Transaction Risk & Anomaly Engine | `TB-03` | Rules + Calibrated Statistical (`M03`, `M07`, `M08`) | Python/scikit-learn + deterministic velocity rules |
| `ACRA-C09` | Adaptive Human Approval & Oversight Service | `TB-03` | Deterministic + Calibrated (`M05`, `M11`, `M23`) | FastAPI approval FSM + WebAuthn/push channels |
| `ACRA-C10` | Transaction Orchestrator & Double-Entry Ledger | `TB-03` | Strictly Deterministic (`P5.4`) | FastAPI + PostgreSQL ACID double-entry ledger |
| `ACRA-C11` | Protocol Adapter & Capability Negotiation Layer | `TB-03` | Typed Deterministic Adapter | OpenAPI 3.1 schemas (ACP/UCP/AP2/MCP/A2A/RAR) |
| `ACRA-C12` | Merchant Reference Services | `TB-04` | Deterministic Core + Bounded `M10` | FastAPI + PostgreSQL atomic inventory/OMS |
| `ACRA-C13` | Multi-Rail PSP Services & PCI Token Vault | `TB-05` | Strictly Deterministic (`M06`, `M18`) | FastAPI Card + Instant A2A + Mobile-Money simulators |
| `ACRA-C14` | ADEF Evidence Store & Dispute Service | `TB-03` | Deterministic Hash Store + Advisory `M14`–`M16` | Append-only hash-chained PostgreSQL + human adjudicator UI |
| `ACRA-C15` | OpenTelemetry Observability & Control Plane | `TB-03` | Strictly Deterministic (`CF27`) | OpenTelemetry + Prometheus + Grafana |

**Hard Architectural Rule (`ADR-001`):** No network route, API credential, or internal queue permits `ACRA-C02` (Agent Runtime) or `ACRA-C04` (LLM Adapter) to invoke `ACRA-C13` (PSP charge/refund endpoints), `ACRA-C10` (ledger commit), or `ACRA-C06` (budget bypass) directly. Every state-mutating proposal must traverse `ACRA-C05` -> `ACRA-C06` -> `ACRA-C07` -> `ACRA-C08` -> `ACRA-C09` -> `ACRA-C10` -> `ACRA-C14`.

---

## Viewpoint 3  -  C4 Component View (Internal Decomposition of Critical Services)
1. **Inside `ACRA-C06` (DCM & Atomic Budget Service):**
   - *Mandate Compiler & Validator:* Compiles structured intent (`M01`) into signed canonical `DCM` JSON validated against strict schema (`Session 0011`).
   - *Atomic Budget Reservation Ledger:* Uses PostgreSQL `SELECT ... FOR UPDATE` / `SERIALIZABLE` transactions to reserve `amount` against `remaining_aggregate_budget` before payment initiation, preventing concurrent overspend (`S06`).
   - *Synchronous Revocation Check:* Checks Redis + PostgreSQL revocation state immediately before commit; any revoked/suspended/expired mandate fails closed (`S09`, `S17`).
2. **Inside `ACRA-C10` (Transaction Orchestrator & Double-Entry Ledger):**
   - *Idempotency Gate:* Deduplicates retries by `(principal_id, idempotency_key)` returning original state (`S10`).
   - *Offer-Hash Verifier:* Recomputes canonical hash of merchant offer terms (SKU/GTIN, price, tax, shipping, seller, delivery address, return window, recurring flag) and rejects any mismatch against approved snapshot (`S27`, mitigating `You et al., 2026` order-field drift).
   - *Double-Entry Accounting Engine:* Enforces strict conservation (`sum(debits) == sum(credits)`), `sum(captures) <= authorised_amount`, and `sum(refunds) <= net_captured_amount`.
   - *Timeout Reconciliation Worker:* Moves ambiguous PSP responses (`S11`) to `PENDING_UNCERTAIN` and polls authoritative rail status prior to retry or compensating refund.
3. **Inside `ACRA-C13` (Multi-Rail PSP & Token Vault):**
   - *PCI Token Vault:* Stores simulated card tokens (`EMV`/`SPT`), A2A mandates (`VRP`/`UPI`), and mobile-money proxies; exposes only opaque surrogate IDs outside `TB-05`.
   - *Constrained Rail Router (`M06`):* Selects among permitted rails subject to DCM `payment_method_restrictions`, statutory SCA/irreversibility rules (`AIF-07`), fee cost, and approval probability (`S12`).
   - *Distinct Rail Simulators:* (a) Two-message Card Rail (Auth -> Capture -> T+1 Clearing -> Chargeback/Refund); (b) Single-message Instant A2A Rail (`ISO 20022` `pacs.008` T+0 irrevocable finality + `camt.054` reconciliation + outbound compensating refund); (c) Emerging-Market Mobile-Money Push Rail (low-bandwidth STK/PIN approval + instant float settlement).
4. **Inside `ACRA-C14` (ADEF Evidence & Dispute Service):**
   - *Evidence Collector & Hash Chainer:* Appends canonical SHA-256 hash-chained records for intent, signed DCM, `offer_hash`, policy version, model/adapter version, approval/SCA proof, PSP receipt, and carrier PoD.
   - *Advisory Dispute Classifier (`M14`, `M15`):* Maps dispute claims to 17 taxonomy codes and detects missing evidence (`S21`).
   - *Human Adjudication & Appeal Queue:* Mandatory human review gate for all contested consumer rights (`H-ETH-02`), preventing unilateral LLM binding determinations.

---

## Viewpoint 4  -  Deployment View (Local Simplest-Viable vs Production Enclave Topology)
*Governing Decision:* `ADR-002` (Master Project Directive Section 14.5 & `DEC-008`)

1. **Local Reference & Research Profile (Default  -  `Stage 07`):**
   - Single-host `Docker Compose` topology running: `postgres:16` (ACID ledger, DCM, OMS, ADEF schemas), `redis:7` (idempotency, revocation cache, rate limits), `opa` (or embedded Python deterministic policy service), modular `FastAPI` service containers (`shared-enclave`, `agent-runtime`, `merchant-svc`, `psp-svc`, `dispute-svc`), `Next.js` consumer web app, `OpenTelemetry Collector` + `Prometheus` + `Grafana`, and a standalone Kotlin/Jetpack Compose mobile client targeting the local API gateway.
   - **Zero premature distributed bloat:** Kafka/Redpanda and Kubernetes are explicitly **excluded** from the default local profile (`ADR-002`); PostgreSQL transactional outbox + Redis streams provide deterministic event delivery locally, with optional Kubernetes/Redpanda manifests added only if justified by Stage `08` scale/isolation benchmarks.
2. **Production Reference Topology (Target Architecture  -  `FIG-050`, `CH46`):**
   - Hardened network segmentation across VPCs/enclaves: DMZ API Gateway (`mTLS`/`DPoP`), isolated Untrusted Agent Worker Pool (`TB-02`, zero database/vault credentials), High-Assurance Deterministic Enclave (`TB-03`, hardware-backed KMS/HSM signing, private PostgreSQL cluster with synchronous replication), PCI-DSS Token Vault (`TB-05`), and append-only WORM archive for `ADEF` evidence & `DORA` audit trails.

---

## Viewpoint 5  -  Trust Boundaries & Adversarial Isolation (`FIG-027`)
*Source:* `figures/source/fig-027.puml`

Six explicit trust boundaries (`TB-01`–`TB-06`) govern every cross-zone message:
- **`TB-01 <-> TB-03` (Principal to Authority Enclave):** Authenticated via `OIDC` + `FIDO2/WebAuthn` (or accessible non-smartphone SCA fallback); carries DCM issuance, approvals over `offer_hash`, and instant kill-switch revocations.
- **`TB-02 <-> TB-03` (Untrusted Agent to Authority Enclave):** Authenticated via registered agent identity + `RFC 8693 act` + `RFC 9449 DPoP` sender-constrained tokens; strictly limited to **read** and **typed proposal** verbs; **every external merchant string is treated as untrusted data, never executable policy**.
- **`TB-03 <-> TB-02/ACT-08` (Redaction Gateway to External LLMs):** Outbound prompts pass strictly through `ACRA-C03` (`M24`), stripping PANs/PII and enforcing regional residency (`REG-23`).
- **`TB-03 <-> TB-04` (Authority Enclave to Merchants/Marketplaces):** Enforces cryptographic merchant identity verification (`CF04`, `Visa TAP` / signed Agent Card / `W3C VC`) and signed `offer_hash` quotes (`S14`, `S27`).
- **`TB-03 <-> TB-05` (Authority Enclave to Payment Zone):** Mutually authenticated (`mTLS`), idempotency-keyed, carrying verified DCM/mandate proof and surrogate token reference (`pm_ref_xxxx`); raw PANs remain strictly inside `TB-05`.
- **`TB-03 <-> TB-06` (Authority Enclave to Fulfilment/Disputes):** Signed carrier `PoD` webhooks ingest into `ADEF`; privacy-scoped `ADEF` bundles export to human adjudicators and ADR bodies without leaking extraneous PII.

---

## Viewpoint 6  -  End-to-End Data Flows & Four-Way Governance Separation
*Governing Decision:* `ADR-007`

1. **Pre-Purchase Flow (`L1`–`L2`):** Principal submits natural-language goal (`TB-01`) -> `ACRA-C03` redacts PII -> `ACRA-C02` + `ACRA-C04` parse structured intent (`M01`) -> `ACRA-C11` queries signed structured merchant feeds (`GS1`/`MCP`/`UCP`/`ACP`) -> `ACRA-C02` ranks candidates (`M02`, `M12` sponsored disclosure preserved) -> Merchant (`ACRA-C12`) returns signed TTL-bounded Offer Quote (`offer_hash`).
2. **Mandate & Approval Flow (`L2`–`L4`):** `ACRA-C02` submits typed `CheckoutProposal(dcm_id, offer_hash)` -> `ACRA-C05` verifies principal/agent/merchant identities + separate `DataConsentReceipt` -> `ACRA-C06` verifies DCM validity, revocation status, and reserves atomic budget -> `ACRA-C07` evaluates statutory/jurisdiction/sanctions rules (`CF26`) -> `ACRA-C08` scores fraud/anomaly (`M07`, `M08`) -> `ACRA-C09` evaluates all 11 `AIF-01`–`AIF-11` triggers (`M05`, `M23`): if triggered, pauses and pushes complete `offer_hash` summary to `TB-01` for explicit human approval (+ SCA if required).
3. **Payment, Settlement & Evidence Flow:** Upon deterministic clearance, `ACRA-C10` writes `CHECKOUT_COMMITTED` + idempotency key -> `ACRA-C13` resolves surrogate token inside `TB-05`, routes via `M06` across Card / Instant A2A / Mobile Money -> returns settlement/auth confirmation -> `ACRA-C14` seals tamper-evident `ADEF` evidence bundle (`intent_hash`, `dcm_id`, `offer_hash`, `policy_version`, `model_version`, `approval_proof`, `psp_receipt`) -> `ACRA-C10` reconciles ledger (`CF15`, `S29`).
4. **Post-Purchase, Refund & Dispute Flow:** Carrier PoD (`TB-06`) appends to `ADEF`; consumer or `remedy_authority`-scoped agent initiates return/refund (`CF20`/`CF21`) within deterministic cap & original-rail AML lock (`M16`, `S19`); any contested dispute routes through `ACRA-C14` advisory classification (`M14`, `M15`) to mandatory human adjudication (`CF22`, `S20`, `S21`).

---

## Viewpoint 7  -  Protocol Interactions & Adapter Capability Negotiation
*Governing Decision:* `ADR-004`, `ADR-005`

`ACRA-C11` (Protocol Adapter Layer) isolates internal services from protocol fragmentation (`research/protocols/PROTOCOL_VERIFICATION_REPORT.md`):
- **Vertical Tool Access:** `MCP` (`AAIF`, `2025-11-25` spec with OAuth 2.1) connects `ACRA-C02` to read-only catalogue tools and strictly typed enclave proposal tools.
- **Horizontal Multi-Agent Coordination:** `A2A v1.0` (`AAIF`, signed Agent Cards) handles consumer-agent to merchant-agent discovery and bounded negotiation (`S07`).
- **Commerce Checkout Dialects:** Pluggable adapters map **ACP** (`2026-04-17` OpenAPI/JSON Schema) and **UCP** (Apache-2.0) checkout sessions into canonical `ACRA` Offer & Checkout objects.
- **Mandate & Payment Attestation:** Canonical `DCM` maps bidirectionally to **AP2 v0.2** (FIDO Alliance Open/Closed Checkout & Payment VDC Mandates), **OAuth 2.0 RAR** (`RFC 9396`), **Stripe SPTs** (scoped revocable tokens), **UK Open Banking VRP** / **India UPI AutoPay** mandates, and **Visa TAP** three-signature agent recognition.
- **Clearing & Settlement:** `EMV Tokenisation` + `EMV 3DS` (Card rail), `ISO 20022` `pacs.008`/`camt.054` (Instant A2A rail), and Mobile-Money Push adapters; `MPP` & `x402` isolated as conditional Section 4.2 extension adapters (`DEC-018`).

---

## Viewpoint 8  -  Security, Privacy & Ethical Controls Matrix
Every Stage `03` regulatory requirement (`REG-01`–`REG-24`), privacy rule (`PBD-01`–`PBD-05`), hard ethical bound (`H-ETH-01`–`H-ETH-08`), and Section 15 financial integrity invariant maps directly to deterministic `ACRA` components:
1. **Prompt Injection & Excessive Agency (`S13`, `H-ETH-01`):** Enforced by `ACRA-C02` read/propose-only tool separation + `ACRA-C06`/`C07` external deterministic checks + `ACRA-C08` anomaly kill-switch (`M08`).
2. **Concurrent Budget Races & Duplicates (`S06`, `S10`):** Enforced by `ACRA-C06` PostgreSQL `SERIALIZABLE` budget reservation + `ACRA-C10` idempotency store.
3. **Revocation & Impersonation (`S09`, `S14`, `S17`):** Enforced by `ACRA-C05` DPoP/VC/Agent-Card checks + `ACRA-C06` synchronous pre-commit revocation lookup.
4. **Order-Field Drift (`S27`, `You et al. 2026`):** Enforced by `ACRA-C10` cryptographic verification of complete `offer_hash` against the principal's signed approval/DCM.
5. **Zero PAN/PII Leakage (`H-ETH-04`, `PBD-01`–`PBD-02`):** Enforced by `ACRA-C03` deterministic Context Redaction Gateway (`M24`) + `ACRA-C13` Token Vault isolation.
6. **Zero Unilateral LLM Adjudication (`H-ETH-02`):** Enforced by `ACRA-C14` mandatory human-adjudicator state transition for all contested disputes.
7. **Accessibility, Anti-Fatigue & Fairness (`H-ETH-03`, `H-ETH-05`, `H-ETH-06`):** Enforced by `ACRA-C01` `WCAG 2.2 AA` neutral UI, `ACRA-C09` `M05`/`M23` fatigue & vulnerability guards, and `M12`/`M21` fairness audits.

---

## Viewpoint 9  -  Operational Dependencies & Vendor/Model Neutrality
*Governing Decision:* `ADR-003`, `ADR-010`

| Dependency Class | Neutrality & Exit Portability Mechanism (`Principle 5.7`, `EU DORA`) |
| :--- | :--- |
| **Foundation Models (`ACT-08`)** | Swappable `ModelAdapter` interface (`ACRA-C04`, `M13`); deterministic offline mock provider executes 100% of CI, labs, and core assurance tests (`DEC-007`). |
| **Payment Rails & PSPs (`ACT-04`–`ACT-06`)** | Rail-agnostic `PaymentRailAdapter` (`ACRA-C13`, `M06`) supporting Card, Instant A2A, and Mobile Money independently of any single network or acquirer. |
| **Commerce & Agent Protocols** | `ProtocolAdapter` layer (`ACRA-C11`) isolating internal `DCM`/`Offer` schemas from `ACP`/`UCP`/`AP2`/`MCP`/`A2A` churn. |
| **Observability & Policy** | Open CNCF `OpenTelemetry` (`ACRA-C15`), `Prometheus`/`Grafana`, and standard `OPA`/JSON Schema policy definitions (`ACRA-C07`). |

---

## Viewpoint 10  -  Failure Modes, Graceful Degradation & Fail-Closed Invariants
*Principle 5.4 & `H-ETH-08`: Financial integrity and safety ALWAYS override availability when objectives conflict.*

| Failure Mode | Trigger / Scenario | Mandatory ACRA Fail-Safe Response | Recovery Path |
| :--- | :--- | :--- | :--- |
| **LLM Provider Outage or Severe Drift** | `S15`, `S16` | `ACRA-C04` circuit breaker fails over to secondary resident model or degrades gracefully to deterministic `L0`/`L1` human checkout; zero half-baked autonomous commits. | Health probe auto-recovery; human completes cart manually. |
| **Policy Engine or Revocation Store Outage** | `CF26`, `S09`, `S17` | **Strictly Fail-Closed:** `ACRA-C06`/`C07` reject all autonomous checkout/payment proposals (`503 POLICY_UNAVAILABLE`); never fail open. | Restore service, verify policy version hash & revocation sync, resume. |
| **Payment Gateway Timeout (Uncertain Outcome)** | `S11` | `ACRA-C10` transitions order to `PENDING_UNCERTAIN`, locks idempotency key, forbids blind retry, polls authoritative PSP status (`camt.054` / auth query). | Confirm settled, void/reverse, or issue bounded compensating refund. |
| **Merchant–PSP Reconciliation Discrepancy** | `S29` | `ACRA-C10`/`C15` flags penny-level mismatch immediately, freezes automated settlement release for affected order, opens exception dossier. | Finance reconciliation + authorised compensating adjustment. |
| **Compromised / Prompt-Injected Agent Loop** | `S13`, `AIF-09` | `ACRA-C08` (`M08`) immediately revokes active agent DPoP session token, blocks outbound tool calls, alerts principal (`TB-01`). | Forensic `ADEF`/OTel audit; manual principal re-authorisation. |
| **Evidence Service Unavailable** | `S21`, `P5.8` | Halts new financially consequential commits fail-closed (no unlogged money movement); existing missing-evidence disputes flagged for human adjudication. | Restore append-only store; verify hash-chain integrity (`S30`). |
| **Full Ecosystem Incident** | `S30` | Global HIC emergency pause suspends all L3/L4 autonomous mandates while preserving human read-only status & refund/dispute intake. | Executed via Stage 08 rehearsed recovery runbook (`LAB-22`). |
