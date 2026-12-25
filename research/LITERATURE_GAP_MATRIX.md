# Literature Gap Validation Matrix (Finalised  -  Gate G01)

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Status:** `FINALISED_FOR_G01_OWNER_APPROVAL` | **Session:** `0005` | **Date:** `2026-12-24`  
**Governance Rule (Section 6.5):** Every proposed contribution is audited across all eight mandatory validation criteria against our 83-source, 17-domain corpus and 14-book competitive audit. Academic originality is classified conservatively - explicitly separating genuine engineering/scientific gaps from mere terminology differences.

---

## 1. Contribution Classification Summary

| Contribution | Final Section 6.5 Classification | Primary Justification | Primary Risk of Overstated Novelty (Explicitly Mitigated) |
| :--- | :--- | :--- | :--- |
| **ACRA** (Agentic Commerce Reference Architecture) | `INTEGRATIVE` | Integrates deterministic policy/ledger enclaves, multi-rail card+A2A payment adapters, protocol adapters (`ACP`/`UCP`/`AP2`/`MCP`/`A2A`), privacy gateways, and `ADEF` into one vendor-neutral blueprint. | Does **not** claim first invention of external deterministic enforcement (explicitly credits `Saltzer & Schroeder 1975` and `Wu et al. 2026`). |
| **DCM** (Delegated Commerce Mandate) | `INCREMENTAL` | Canonical internal mandate representation interoperating with `AP2 v0.2`, `ACP`, `Stripe SPTs`, `OAuth RFC 8693/9396/9449`, `UK VRP`, and `UPI AutoPay` - adding cross-rail atomic aggregate budgets, complete offer-snapshot binding, instant revocation, and independent remedy authority. | Explicitly positioned as an **interoperable canonical profile**, **not** a competing wire standard. |
| **ACMM** (Agentic Commerce Maturity Model) | `INTEGRATIVE` / `EDUCATIONAL` | Specialises `ISO/IEC 42001:2023`, `NIST AI RMF 1.0`, and `EAA` into a 14-dimension commerce readiness rubric decoupled from transaction autonomy (`L0`–`L4`). | Does **not** claim a novel general AI management theory; contribution is commerce-specific operationalisation and migration guidance. |
| **ADEF** (Agentic Dispute Evidence Framework) | `NOVEL` / `INTEGRATIVE` *(Highest Originality)* | Solves a verified cross-disciplinary blind spot: legacy `Visa CE 3.0` breaks under cloud-agent IP/device masking, payment logs miss order-field drift (`You et al. 2026`), `Balaskas (2026)` flags blame/recourse as a near-total empirical gap, and `Mastercard Verifiable Intent` is card-centric and partner-gated. | Acknowledges `AP2` VDCs and `Mastercard Verifiable Intent` as aligned predecessors; novelty lies in open, cross-rail (card + irrevocable instant A2A), non-CoT offer/mandate evidence + human-adjudicated dispute architecture. |
| **MCUM** (Multi-Stakeholder Commerce Utility Model) | `INTEGRATIVE` | Unifies consumer surplus/articulation cost (`Dong et al. 2026`), merchant visibility/margins (`Zhao & Kang 2026`), and PSP interchange/false-decline/dispute economics (`Rochet & Tirole 2002/2003`) under hard statutory/safety constraints. | Uses established constrained multi-objective Pareto & game-theoretic techniques; contribution is the three-sided constrained synthesis. |
| **ACSEE** (Agentic Commerce Simulation & Evaluation Environment) | `REPLICATION_ORIENTED` / `INTEGRATIVE` | Unifies seeded synthetic commerce, multi-rail card+A2A clearing, atomic concurrent budget stress tests, prompt-injection adversarial tests, statutory dispute workflows, OpenTelemetry observability, and `MCUM` evaluation across `S01`–`S30`. | Explicitly credits `WebShop`, `ACES`, `AgentDojo`, `Magentic Marketplace`, and `EComAgentBench`; differentiates by full-lifecycle financial-integrity + multi-stakeholder integration. |

---

## 2. Detailed Section 6.5 Eight-Criteria Gap Validation

### 2.1 Agentic Commerce Reference Architecture (`ACRA`)  -  Classification: `INTEGRATIVE`
- **Existing Coverage:** `Zhang et al. (2026)` survey 7 lifecycle stages and 5 agent roles; `Wu et al. (2026)` formalise external deterministic admissibility checks outside the LLM; `AAIF` standardises `MCP` (tools) and `A2A v1.0` (agent messaging); `ACP` and `UCP`+`AP2` standardise checkout/mandate flows.
- **Competing Frameworks:** `Wu et al. (2026)` Graded Delegation Architecture; `Magentic Marketplace`; `ACP` (`OpenAI`/`Stripe`); `UCP`+`AP2` (`Google`/`FIDO Alliance`); `Visa Intelligent Commerce`; `Mastercard Agent Pay`.
- **Methodological Limitations of Existing Work:** Emerging protocols are bifurcated (`ACP`+`SPT` vs `UCP`+`AP2`) or scheme-locked (Visa/Mastercard); academic architectures omit double-entry payment clearing, reconciliation discrepancies (`S29`), irrevocable instant A2A rails (`ISO 20022`), `DORA` exit portability (`S16`), and statutory consumer remedies.
- **Genuine Gap vs Terminology Check:** Genuine architectural integration gap. While "guardrails" and "tool sandboxes" share terminology with `ACRA`, no published open reference architecture proves nine financial-integrity invariants across both card and instant A2A rails with swappable LLM and protocol adapters.
- **Research Methods:** C4/UML architecture design, Architecture Decision Records (ADRs), executable FastAPI/PostgreSQL/OPA reference platform (`Stage 07`), property-based/concurrency/chaos verification (`Stage 08`).
- **Measurable Outcomes:** 100% pass rate on all 9 mandatory financial-integrity invariants and all 30 scenarios (`S01`–`S30`); zero single-vendor LLM or payment-network hard lock-in.
- **Limitations & Threats to Validity:** Reference platform runs against deterministic simulators/sandboxes rather than live production clearing networks; passing lab tests does not prove absolute production security (`RSK-004`, `RSK-005`).

### 2.2 Delegated Commerce Mandate (`DCM`)  -  Classification: `INCREMENTAL`
- **Existing Coverage:** `AP2 v0.2` defines Open/Closed Checkout & Payment Mandates (VDCs); `Stripe SPTs` provide amount/currency/expiry-bounded revocable tokens; `OAuth RFC 8693/9396/9449` provide actor chains, structured `authorization_details`, and DPoP; `UK VRP` and `UPI AutoPay` provide bounded A2A mandates; `Wu et al. (2026)` add independent remedy authority.
- **Competing Frameworks:** `AP2` VDC mandates, `Stripe SPT`, `OAuth 2.0 RAR`, `W3C Verifiable Credentials`, `UK VRP`, `UPI AutoPay`.
- **Methodological Limitations of Existing Work:** No single mandate object unifies cross-rail atomic aggregate budget locking under concurrent agents (`S06`), cryptographic binding of full merchant offer snapshots against order-field drift (`You et al., 2026`), instant mid-flight revocation (`S17`), four-way GDPR/contract/payment/auth separation, and independent post-commitment remedy authority.
- **Genuine Gap vs Terminology Check:** Incremental capability gap - *not* a justification to invent a rival transport protocol. `DCM` is strictly a canonical internal data model with bidirectional adapters to `AP2`/`ACP`/`RAR`/`VRP`.
- **Research Methods:** Formal JSON Schema specification, positive/negative test vectors, state-machine & concurrency verification (`Stage 04`, `Stage 07`, `Stage 08`).
- **Measurable Outcomes:** Zero budget overruns across concurrent purchase races (`S06`); 100% rejection of expired/revoked/tampered/replayed mandates (`S09`, `S17`); 100% detection of post-approval order-field drift (`S27`).
- **Limitations & Threats to Validity:** Legal enforceability of cryptographic mandates as statutory agency instruments varies across jurisdictions and requires qualified legal review (`Stage 03`).

### 2.3 Agentic Commerce Maturity Model (`ACMM`)  -  Classification: `INTEGRATIVE` / `EDUCATIONAL`
- **Existing Coverage:** `ISO/IEC 42001:2023` (AIMS), `NIST AI RMF 1.0`, `Harjika (2026)`, `Krasadakis (2026)`, `Balaskas (2026)` six governance building blocks, and `Shneiderman (2020)` 2D control/automation separation.
- **Competing Frameworks:** `ISO/IEC 42001`, `NIST AI RMF`, generic enterprise AI maturity frameworks.
- **Methodological Limitations of Existing Work:** Generic AI maturity models lack commerce-critical dimensions (payment rail readiness, reconciliation, scheme dispute evidence, `EAA`/`WCAG 2.2` accessibility, and model/protocol portability) and often conflate agent autonomy with organisational readiness.
- **Genuine Gap vs Terminology Check:** Integrative domain-specialisation gap; honestly classified as applied/educational rather than novel theoretical discovery.
- **Research Methods:** Rubric formalisation (`M20`), alignment with `Stage 02` conventional baseline and `Stage 03` regulatory traceability, phased merchant/PSP migration playbooks (`LAB-23`, `LAB-24`).
- **Measurable Outcomes:** Reproducible 14-dimension gated maturity scoring (`M20`) preventing organisations from enabling `L3`/`L4` execution before deterministic security, dispute, and observability gates are satisfied.
- **Limitations & Threats to Validity:** Weights and gate thresholds are analytically and evidence-grounded rather than validated by longitudinal multi-firm empirical adoption surveys.

### 2.4 Agentic Dispute Evidence Framework (`ADEF`)  -  Classification: `NOVEL` / `INTEGRATIVE`
- **Existing Coverage:** `Visa CE 3.0` (`RC 10.4` historical IP/device matching), `EMV 3DS` CAVV logs, `ISO 20022` `camt.054` settlement notices, `AP2` VDC chains, and `Mastercard Verifiable Intent` (March 2026 announcement).
- **Competing Frameworks:** `Visa CE 3.0`, `Mastercard Verifiable Intent` (partner-gated), `AP2` audit trails.
- **Methodological Limitations of Existing Work:** `Visa CE 3.0` breaks when cloud agents proxy consumer requests; `You et al. (2026)` prove payment logs alone miss silent order-field alterations; `Balaskas (2026)` documents near-zero empirical research on post-delegation regret, blame allocation, and recourse; `Mastercard Verifiable Intent` is card-centric and partner-gated; instant A2A rails lack chargeback parity; and relying on private LLM chain-of-thought is legally/technically unsound.
- **Genuine Gap vs Terminology Check:** Genuine high-value scientific and engineering gap - no open, rail-neutral, privacy-preserving, observable-evidence dispute framework exists spanning intent, mandate, offer snapshot, approvals, multi-rail payment, fulfilment, advisory classification, and mandatory human adjudication.
- **Research Methods:** 17-category dispute taxonomy (`Stage 04`/`07`), tamper-evident evidence-bundle schema, simulated dispute intake/verification/classification/escalation service (`M14`–`M16`, `S18`–`S21`, `S26`–`S27`, `S29`).
- **Measurable Outcomes:** 100% tamper detection on altered evidence bundles; explicit missing-evidence classification (`S21`); 0% unilateral LLM binding adjudication on contested consumer rights.
- **Limitations & Threats to Validity:** Admissibility of `ADEF` bundles in actual card-scheme arbitration or statutory ADR/courts depends on scheme rule adoption and judicial precedent outside laboratory control.

### 2.5 Multi-Stakeholder Commerce Utility Model (`MCUM`)  -  Classification: `INTEGRATIVE`
- **Existing Coverage:** `Rochet & Tirole (2002, 2003)` (two-sided payment pricing), `Hagiu & Wright (2015)` (marketplace control rights), `Calvano et al. (2020)` & `Keppo et al. (2026)` (algorithmic collusion), `Zhao & Kang (2026)` (platform access & seller visibility), `Dong et al. (2026)` (preference articulation & adoption lag), `Hadfield & Koh (2025)`, `Tomasev et al. (2025)`.
- **Competing Frameworks:** Two-sided market models, single-stakeholder conversion optimisation, unconstrained social-welfare models.
- **Methodological Limitations of Existing Work:** Existing papers analyse bilateral subsets (consumer–platform or merchant–platform or issuer–acquirer) while omitting PSP fraud/false-decline/dispute economics, merchant exposure fairness (`M21`), and hard non-negotiable legal/safety constraints.
- **Genuine Gap vs Terminology Check:** Genuine integrative modelling gap across three commercial stakeholder classes under hard statutory boundaries.
- **Research Methods:** Constrained multi-objective Pareto optimisation, game-theoretic negotiation (`M10`), sensitivity and scenario analyses (`M17`–`M19`, `M21`, `Stage 06` & `Stage 08`).
- **Measurable Outcomes:** Reproducible Pareto frontiers identifying regimes where one stakeholder gains at another's expense (e.g., rent extraction, false-decline spikes, SMB exposure collapse) while maintaining 100% hard-constraint feasibility.
- **Limitations & Threats to Validity:** Parameterised on synthetic ecosystem distributions (`ACSEE`) rather than proprietary multi-PSP production ledgers; conclusions must be framed as comparative regime insights with full sensitivity bounds.

### 2.6 Agentic Commerce Simulation and Evaluation Environment (`ACSEE`)  -  Classification: `REPLICATION_ORIENTED` / `INTEGRATIVE`
- **Existing Coverage:** `WebShop (2022)`, `NegotiationArena (2024)`, `AgentDojo (2024)`, `Magentic Marketplace (2025)`, `EcomBench (2025)`, `ShoppingBench (2026)`, `ACES (WWW '26)`, `EComAgentBench (EMNLP '26)`, and `You et al. (2026)` disposable ledger testbed.
- **Competing Frameworks:** `ACES`, `AgentDojo`, `Magentic Marketplace`, `EComAgentBench`, `WebShop`.
- **Methodological Limitations of Existing Work:** Each benchmark isolates one slice (search, product choice, QA, abstract negotiation, or prompt injection). None unify deterministic multi-rail payment execution (card + irrevocable A2A), atomic concurrent budget contention, prompt injection, statutory dispute workflows, OpenTelemetry observability, and three-sided economics in one seeded, offline-reproducible platform.
- **Genuine Gap vs Terminology Check:** Genuine replication-enabling engineering gap directly answering `Balaskas (2026)` and `Zhang et al. (2026)` calls for holistic end-to-end behavioural and operational testbeds.
- **Research Methods:** Seeded synthetic data generation (`Stage 05`), offline deterministic mock LLM adapters (`DEC-007`), end-to-end scenario harness (`S01`–`S30`), property-based & chaos testing (`Stage 08`).
- **Measurable Outcomes:** Bit-for-bit deterministic seeded regeneration across small/medium/large configs; zero real PII; full local execution via `Docker Compose` + offline mocks.
- **Limitations & Threats to Validity:** Synthetic consumer personas and mock LLMs cannot substitute for IRB-approved human-subject trials (`DEC-005`) or live production traffic distributions.
