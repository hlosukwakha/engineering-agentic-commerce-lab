# Terminology and Taxonomy Register (Harmonised  -  Stage 01 Part 1)

**Version:** `1.1.0-harmonised-d01-d05` | **Session:** `0002` | **Updated:** `2026-12-23` | **Language Standard:** British English

## 1. Editorial Orthography & Terminology Rules
- **Spelling Standard:** British English (`authorisation`, `tokenisation`, `fulfilment`, `modelling`, `catalogue`, `behaviour`, `organisation`, `programme`, `artefact`, `minimisation`, `personalisation`, `licence` [noun], `practice` [noun]).
- **Anti-Anthropomorphism Rule:** Avoid attributing human moral agency, beliefs, emotions, or legal personhood to AI models or software agents.
- **Strict Four-Way Legal/Technical Separation:** Never conflate (1) *Data-Processing Consent*, (2) *Contractual Authority*, (3) *Payment Authorisation/Consent*, and (4) *Technical Authentication*.

## 2. Harmonised Agentic Commerce Taxonomies (Reconciled with D01–D05 Literature)

### 2.1 Commercial Lifecycle Taxonomy (Aligned with Zhang et al., 2026 & Project Scope)
1. **Pre-Purchase:** Awareness -> Discovery -> Product Comparison -> Engagement & Negotiation -> Cart Assembly & Decision.
2. **Transaction:** Mandate Validation -> Human Oversight/Approval -> Authentication -> Payment Initiation & Routing -> Authorisation -> Capture.
3. **Post-Transaction:** Clearing & Settlement -> Reconciliation -> Order Management & Fulfilment -> Returns & Refunds -> Customer Support & Subscription Management -> Dispute Resolution & Remedies.

### 2.2 Harmonised Operational Autonomy Taxonomy (L0–L4)
Reconciles Parasuraman, Sheridan, & Wickens (2000), Shneiderman (2020), Balaskas (2026) `0–3` autonomy levels, and Wu et al. (2026) graded delegation axes:

| EAC Level | Label | Balaskas (2026) Mapping | Parasuraman et al. (2000) Stages Automated | Permitted Execution Boundary | Human Oversight & Governance | Independent Remedy Authority (Wu et al., 2026) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **L0** | Reactive / Non-Agentic | Level 0 | None / Info Lookup (LOA 1) | Static Q&A, catalogue lookup; no shopping state mutation | Human performs all discovery, cart, and checkout actions | None |
| **L1** | Assistive Discovery & Advice | Level 1 | Info Acquisition & Analysis (LOA 2–3) | Search, compare, summarise, recommend; read-only tool scope | Human selects items, builds cart, and executes payment | Advisory refund/return guidance only |
| **L2** | Supervised Workflow & Cart Assembly | Level 2 | Decision Selection / Action Preview (LOA 4–5) | Multi-step retrieval, cart assembly, coupon/shipping prep, draft order; **payment strictly blocked without live human approval** | Mandatory explicit approval over **complete offer snapshot** (mitigating You et al., 2026 field-drift risk) + undo/edit | Draft dispute/refund preparation requiring human submission |
| **L3** | Bounded Autonomous Execution | Level 3 (Single-Agent Execution) | Action Implementation within Mandate (LOA 6–7) | End-to-end order & payment initiation strictly within a verified, revocable **Delegated Commerce Mandate (DCM)** | Human authors DCM bounds, receives calibrated exception alerts (`M05`), retains instant revocation & emergency kill-switch | Independently scoped parameter (e.g., policy-bounded refund/cancellation without expanding purchase spend) |
| **L4** | Multi-Agent Negotiated Execution | Level 3+ (Extension) | Cross-Agent Negotiation + Bounded Action (LOA 7–8) | Consumer-agent negotiates price/terms with merchant-agent(s) prior to cryptographically bound offer settlement inside DCM ceilings | Human-on-the-loop with mandatory escalation on material term variance, novel counterparties, or high stakes | Independently scoped claim intake & ADEF evidence assembly; human adjudication required for contested rights |

### 2.3 Harmonised Evidence Realism Taxonomy (Aligned Directly with Balaskas, 2026)
- **E0 (Conceptual / Claimed Capability):** Architectural proposal, theoretical model, or capability assertion without user evaluation or executable transaction testbed.
- **E1 (Perceived / Scenario-Based):** Autonomy or delegation measured solely via self-reported perceptions, vignettes, or adoption intentions without observed delegation behaviour.
- **E2 (Behavioural in Simulated / Sandbox Tasks):** Observed agent or human delegation behaviour in controlled tasks, mock checkouts, disposable ledgers, or synthetic marketplaces.
- **E3 (Demonstrated Field / Real Execution):** Observed execution-level outcomes in realistic or live production commercial contexts with real stakes and verifiable control-rights transfer.

### 2.4 Stakeholder Agent Role Taxonomy (Aligned with Zhang et al., 2026)
1. **Consumer-Agent** | 2. **Merchant-Agent** | 3. **Platform-Agent** | 4. **Supply-Side / Fulfilment Agent** | 5. **Payment-Agent / Deterministic Payment Orchestrator**

Full machine-readable register maintained in `research/terminology_register.csv` (`24` terms, updated with `TRM-021`–`TRM-024`).
