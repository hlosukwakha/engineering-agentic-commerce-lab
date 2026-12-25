# PRISMA 2020 / PRISMA-ScR Flow Summary & RQ01–RQ18 Literature Coverage

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 01` Complete (`Session 0005`) | **Date:** `2026-12-24`

## 1. PRISMA 2020 / Scoping Review Flow Accounting

| PRISMA Stage | Count | Reconciled Source Artefact & Notes |
| :--- | :---: | :--- |
| **Identification:** Search streams executed (`SRCH-0000`–`SRCH-0017`) | **18** | `research/SEARCH_LOG.csv` across 18 database/repository categories |
| **Identification:** Total candidate records returned across streams | **157** | Sum of `records_returned` in `SEARCH_LOG.csv` |
| **Identification:** Records after within-stream deduplication | **114** | Sum of `records_after_dedup` (43 within-stream duplicates removed) |
| **Identification:** Cross-stream duplicate / catalogue overlap removed | **24** | Cross-domain overlapping standards/books deduplicated prior to screening |
| **Screening:** Unique records screened at Stage A (Title/Abstract) | **90** | Logged 1:1 in `research/SCREENING_REGISTER.csv` |
| **Screening:** Excluded at Stage A (Non-commercial domain `E2`) | **2** | `EXC-0002` (AEC construction), `EXC-0003` (mechatronics substring match) |
| **Eligibility:** Full-text / primary-record reports assessed at Stage B | **88** | Assessed against Section 6.3 source-quality tiers & eligibility rules |
| **Eligibility:** Excluded at Stage B (Marketing / Unverified draft `E1`) | **5** | `EXC-0001` (unverified RG draft), `EXC-0004`/`0006`/`0007` (vendor marketing/forecasts), `EXC-0005` (unverified offline announcement) |
| **Included:** Final verified corpus in Stage 01 synthesis | **83** | `research/SOURCE_REGISTER.csv` & `references/references.bib` (100% 1:1 key match) |
| **Synthesis:** Granular traceable evidence entries mapped to RQs | **88** | `research/EVIDENCE_MATRIX.csv` (100% traced to included sources) |

## 2. Source Quality Distribution (Section 6.3  -  Zero Marketing Claims Included)

| Source Quality Tier | Count | Share (%) |
| :--- | :---: | :---: |
| `PEER_REVIEWED_ACADEMIC` | 32 | 38.6% |
| `FORMAL_STANDARD` | 12 | 14.5% |
| `ACADEMIC_PREPRINT` | 11 | 13.3% |
| `INDUSTRY_SPECIFICATION` | 10 | 12.0% |
| `PRIMARY_LEGISLATION` | 8 | 9.6% |
| `EXPERT_COMMENTARY` | 4 | 4.8% |
| `REGULATORY_GUIDANCE` | 2 | 2.4% |
| `SYSTEMATIC_REVIEW_META_ANALYSIS` | 2 | 2.4% |
| `INDUSTRY_RESEARCH` | 1 | 1.2% |
| `VENDOR_DOCUMENTATION` | 1 | 1.2% |
| `MARKETING_MATERIAL` *(Excluded from empirical tier)* | **0** | **0.0%** |

## 3. Seventeen-Domain Literature Coverage (`D01`–`D17`)

| Domain | Description | Sources Tagged | Primary Evidence Rows | Synthesis Report |
| :--- | :--- | :---: | :---: | :--- |
| **D01** | Traditional electronic and mobile commerce | 7 | 5 | `D01_D05_SYNTHESIS.md` |
| **D02** | Consumer behaviour and behavioural economics | 13 | 6 | `D01_D05_SYNTHESIS.md` |
| **D03** | Human-computer interaction and human factors | 12 | 9 | `D01_D05_SYNTHESIS.md` |
| **D04** | Autonomous agents and multi-agent systems | 12 | 5 | `D01_D05_SYNTHESIS.md` |
| **D05** | Agentic AI in commerce | 21 | 8 | `D01_D05_SYNTHESIS.md` |
| **D06** | Payment systems and payment orchestration | 15 | 7 | `D06_D08_D16_SYNTHESIS.md` |
| **D07** | Agent identity, delegation and authorisation | 15 | 7 | `D06_D08_D16_SYNTHESIS.md` |
| **D08** | Security, fraud and adversarial AI | 14 | 5 | `D06_D08_D16_SYNTHESIS.md` |
| **D09** | Commercial and consumer protection law | 11 | 4 | `D09_D15_D17_SYNTHESIS.md` |
| **D10** | Privacy and data governance | 3 | 3 | `D09_D15_D17_SYNTHESIS.md` |
| **D11** | Algorithmic fairness and market competition | 9 | 5 | `D09_D15_D17_SYNTHESIS.md` |
| **D12** | Dispute resolution and evidence management | 5 | 4 | `D09_D15_D17_SYNTHESIS.md` |
| **D13** | Operational resilience and observability | 6 | 3 | `D09_D15_D17_SYNTHESIS.md` |
| **D14** | Agentic commerce economics | 13 | 4 | `D09_D15_D17_SYNTHESIS.md` |
| **D15** | Accessibility and financial inclusion | 5 | 2 | `D09_D15_D17_SYNTHESIS.md` |
| **D16** | Standards and protocol interoperability | 21 | 9 | `D06_D08_D16_SYNTHESIS.md & PROTOCOL_VERIFICATION_REPORT.md` |
| **D17** | Adoption and organisational transformation | 5 | 2 | `D09_D15_D17_SYNTHESIS.md` |

## 4. Research Question Coverage Matrix (`RQ01`–`RQ18`  -  18/18 Verified)

Full machine-readable traceability stored in `governance/traceability/rq_literature_traceability.csv`.

| RQ | Theme | Sources | Evidence Rows | Key Stage 01 Verified Finding |
| :--- | :--- | :---: | :---: | :--- |
| **RQ01** | Conventional commerce | 9 | 6 | Conventional e-/m-commerce scales via search-cost reduction, platform rankings, institution-based trust (escrow/guarantees), intermediary control rights, and mobile constraints; deterministic workflows already perform reliably. |
| **RQ02** | Agentic opportunities | 13 | 5 | Consumer delegation is beneficial for objective/utilitarian tasks and high-complexity catalog screening but resisted for subjective/hedonic choices; frontier agents achieve only 19.5%-57.1% accuracy under distributed hidden intent. |
| **RQ03** | Delegated authority | 14 | 4 | Prompt-level restrictions are strictly advisory and bypassed by prompt injection; enforceable delegation requires external deterministic policy checks, structured OAuth RAR/Token Exchange/DPoP, AP2 VDCs, UK VRP/UPI AutoPay patterns, and canonical DCM. |
| **RQ04** | Human oversight | 16 | 10 | Nominal human-in-the-loop dialogs fail under automation complacency, approval fatigue, and order-field drift; meaningful control requires 2D high-control/high-automation design, calibrated escalation, undo/recourse, and complete offer snapshots. |
| **RQ05** | Transaction security | 17 | 8 | Indirect prompt injection, fake credentials, persuasion, bearer-token replay, and excessive agency make prompt hardening insufficient; defence-in-depth requires complete mediation, tokenisation, DPoP, Visa TAP/DID identity, and anomaly monitoring. |
| **RQ06** | Payment interoperability | 18 | 11 | Emerging protocols bifurcate across ACP+SPT vs UCP+AP2 plus partner-gated card schemes; vendor neutrality requires an adapter layer spanning card tokenisation/3DS, irrevocable ISO 20022 instant A2A, and regional open banking/VRP/UPI rails. |
| **RQ07** | Legal attribution | 15 | 4 | US UETA Sec. 14 recognises electronic agents, while EU law (AI Act, PSD3/PSR agreement, CRD, GDPR) imposes mandatory consumer, SCA, and oversight duties; liability for ambiguous-intent agent errors remains legally unsettled (requires legal review). |
| **RQ08** | Privacy | 8 | 3 | GDPR Art. 25/22 and privacy engineering forbid conflating data consent with contractual/payment authority; empirical evidence of unnecessary data disclosure by purchase agents mandates redaction gateways and tokenised credentials. |
| **RQ09** | Disputes | 7 | 4 | Legacy card compelling evidence (Visa CE 3.0 IP/device matching) breaks under cloud-agent intermediation and payment logs miss order-field drift; open cross-rail cryptographic evidence (ADEF) + human adjudication are required. |
| **RQ10** | Consumer outcomes | 16 | 5 | Consumer acceptance depends on balancing friction reduction against perceived powerlessness/reactance and preference articulation cost; static trust surveys fail to measure calibration, regret, or post-error algorithm aversion. |
| **RQ11** | Merchant outcomes | 7 | 3 | Sellers face fixed agent-adaptation thresholds, dual-channel ranking mismatch, and model-induced share concentration/sponsored penalties; merchant sustainability requires verified differentiation and fair exposure. |
| **RQ12** | PSP outcomes | 8 | 3 | PSPs face two-sided interchange/routing trade-offs, 3DS liability-shift ambiguity for AITs, VAMP/CE 3.0 dispute inflation, and DORA ICT third-party resilience obligations. |
| **RQ13** | Bias and fairness | 10 | 3 | Headless JSON feeds still exhibit model-dependent position bias, endorsement premiums, and sponsored penalties; statistical fairness criteria are mutually incompatible (Barocas et al. 2023), and DMA/DSA prohibit self-preferencing and dark patterns. |
| **RQ14** | Model dependency | 13 | 3 | Model choice sharply alters purchasing outcomes and DORA mandates critical-ICT exit portability; AAIF MCP + A2A v1.0, OpenAPI 3.1, and provider-neutral model adapters mitigate single-vendor lock-in. |
| **RQ15** | Operational assurance | 10 | 4 | EU DORA, NIST AI RMF, OpenTelemetry (CNCF Graduated 2026), and fail-closed SRE invariants establish observability and graceful-degradation requirements where financial integrity overrides availability. |
| **RQ16** | Adoption and migration | 5 | 2 | ISO/IEC 42001:2023 and enterprise AI failure analyses confirm organisations must decouple 14-dimension organisational readiness (ACMM) from transaction autonomy (L0-L4) and migrate in bounded phases. |
| **RQ17** | Commercial economics | 15 | 8 | Agentic markets reshape search, bargaining, and platform openness, risking platform–welfare divergence, intermediary rent extraction, and autonomous algorithmic pricing collusion (Calvano 2020; Keppo 2026). |
| **RQ18** | Accessibility and inclusion | 7 | 2 | EU EAA (applicable June 2025) + WCAG 2.2 mandate accessible commerce/payments, while Global Findex 2025 (84% LMIC mobile ownership; 44% emergency financial vulnerability) confirms mobile-money, low-bandwidth UX, and hard spend caps are vital. |
