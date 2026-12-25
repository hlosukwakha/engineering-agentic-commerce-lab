# Domain Literature Synthesis Report: Domains D01–D05

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Stage:** `Stage 01`  -  Research and Literature Gap Analysis (Part 1)  
**Session:** `0002` | **Date:** `2026-12-23`  
**Domains Covered:** D01 (Traditional E- & M-Commerce), D02 (Consumer Behaviour & Behavioural Economics), D03 (HCI & Human Factors), D04 (Autonomous Agents & Multi-Agent Systems), D05 (Agentic AI in Commerce)  
**Corpus Audited:** 34 verified primary sources (`27` peer-reviewed / systematic reviews, `7` open-access preprints) + `3` documented PRISMA screening exclusions (`research/SOURCE_REGISTER.csv`, `research/SCREENING_REGISTER.csv`, `research/EVIDENCE_MATRIX.csv`, `references/references.bib`).  

---

## 1. PRISMA Scoping Retrieval & Evidence Profile Summary
Across 9 documented retrieval streams (`SRCH-0000`–`SRCH-0008`), 62 candidate records were identified, deduplicated to 37 unique items, and screened across Stage A (title/abstract) and Stage B (full-text/metadata appraisal). Thirty-four sources met eligibility criteria; three records (`EXC-0001`–`EXC-0003`) were excluded for non-commercial scope or unverified non-peer-reviewed draft status.

- **Metadata Resolution Completed (`ISS-002` Closed):** All three incomplete notebook seed records from Session `0001` were verified against primary publisher/repository records:
  - `SRC-NB-002` -> Balaskas, S. (2026), *Information*, 17(3), 222, DOI `10.3390/info17030222` (`SYSTEMATIC_REVIEW_META_ANALYSIS`, CC BY 4.0).
  - `SRC-NB-003` -> Zhao, B., & Kang, T. (2026), *Asia Pacific Journal of Marketing and Logistics* (Emerald, Oct 2026), DOI `10.1108/APJML-07-2026-1801` (`PEER_REVIEWED_ACADEMIC`).
  - `SRC-NB-005` -> Dong, L., Luo, K., & Xu, F. (2026), `arXiv:2608.08395` [econ.TH], 9 August 2026 (`ACADEMIC_PREPRINT`).
- **Evidentiary Proportionality:** Closed-access journal articles are explicitly marked `ACCESS_LIMITED` in `SOURCE_REGISTER.csv`, with claims strictly confined to verified abstracts, excerpts, or corroborated findings. Seven 2024–2026 arXiv/TechRxiv papers are clearly tagged `ACADEMIC_PREPRINT`.

---

## 2. Domain D01  -  Traditional Electronic and Mobile Commerce (`RQ01`, `RQ11`, `RQ17`, `RQ18`)
Conventional electronic and mobile commerce rests on four structural pillars that agentic architectures must preserve or deliberately renegotiate:
1. **Search-Cost and Ranking Mediation:** Bakos (1997) established that reducing buyer search costs intensifies price competition unless sellers differentiate or obfuscate attributes, while Ursu (2018) empirically quantified how platform rankings lower human search costs and steer demand through strong position effects (`EV-0006`, `EV-0010`).
2. **Institution-Based Trust:** Pavlou and Gefen (2004) demonstrated that anonymous online marketplaces scale only because institutional safeguards - escrow, reputation/feedback systems, payment-card buyer guarantees, and platform recourse - absorb counterparty risk (`EV-0007`). Removing human checkpoint friction without equivalent institutional recourse destabilises transaction trust.
3. **Intermediary Control Rights:** Hagiu and Wright (2015) formalised the marketplace-versus-reseller distinction around non-contractible control rights over pricing, merchandising, and fulfilment (`EV-0009`). Agentic intermediaries introduce a *third* layer of external control rights over consideration-set formation and checkout execution.
4. **Mobile Architectural Constraints:** Ngai and Gunasekaran (2007) highlighted mobile commerce's structural divergence from desktop web storefronts across wireless latency, mobile middleware, device-bound authentication, and constrained screen real estate (`EV-0008`). These ergonomics directly constrain how approval previews and revocation controls can operate on mobile devices (`RQ18`, Scenario `S25`).

## 3. Domain D02  -  Consumer Behaviour and Behavioural Economics (`RQ02`, `RQ04`, `RQ10`, `RQ17`)
Empirical consumer research refutes the assumption that maximising agent autonomy monotonically increases consumer welfare or adoption:
1. **Task-Type and Hedonic/Utilitarian Boundaries:** Consumers readily delegate objective, quantifiable, utilitarian evaluations ("word-of-machine" effect; Castelo et al., 2019; Longoni & Cian, 2022) but resist AI delegation for subjective, hedonic, and identity-expressive consumption (Puntoni et al., 2021; `EV-0011`, `EV-0012`, `EV-0013`).
2. **Choice Autonomy vs Decision Autonomy:** Ahmad Husairi and Rossi (2024) separated *perceived choice autonomy* (narrowing options into consideration sets) from *perceived decision autonomy* (executing the final purchase), proving across three experiments that restricting either reduces adoption even under high evaluation complexity (`EV-0014`).
3. **Powerlessness Mediation & Scarcity Moderation:** Across five pre-registered experiments (`N ~ 2,000`), Frank and Otterbring (2024) found a pronounced consumer preference for low-autonomy over high-autonomy shopping AI (`M = 4.75` vs `2.56`), mediated by perceived powerlessness (`EV-0015`). However, product scarcity attenuates this resistance, shifting adoption toward perceived functional and experiential benefits (Frank et al., 2026; `EV-0016`).
4. **Preference Articulation Scarcity & Adoption Lag:** Dong, Luo, and Xu (2026, preprint) modelled manual inspection (narrow scope, high fidelity; suffers finite *complexity collapse*) versus agentic search (broad scope, noisy fidelity; shifts effort to *preference articulation*, attenuating collapse without eliminating mismatch) (`EV-0005`). Platforms can prefer agentic search at lower complexity thresholds than rational consumers do, generating a structural *adoption lag*.

## 4. Domain D03  -  Human-Computer Interaction and Human Factors (`RQ04`, `RQ09`, `RQ10`, `RQ18`)
1. **Staged Automation & Two-Dimensional Control:** Parasuraman, Sheridan, and Wickens (2000) separated automation across four processing stages and ten levels (`EV-0017`). Shneiderman (2020) reframed human control and computer automation as independent axes - targeting *high human control AND high automation* (`EV-0022`).
2. **Trust Calibration vs Static Trust:** Lee and See (2004) defined safe reliance around dynamic *trust calibration* (`EV-0018`). Non-experts often exhibit initial *algorithm appreciation* (Logg et al., 2019; `EV-0021`), risking over-reliance, followed by disproportionate *algorithm aversion* after visible errors (Dietvorst et al., 2015; `EV-0020`).
3. **Complacency, Automation Bias & Approval Fatigue:** Parasuraman and Manzey (2010) proved automation complacency and omission/commission automation bias affect both novices and experts under multitask load and **cannot** be solved merely by user warnings (`EV-0019`).
4. **Empirical Evidence Deficit in Commerce:** Balaskas's (2026) PRISMA systematic review (`N = 47` peer-reviewed studies) demonstrated that 55.3% rely on cross-sectional intention surveys and only 14.9% capture realistic behavioural evidence, clustering at Level 1 assistive tools (`EV-0002`, `EV-0024`). Balaskas et al. (2026) initiated gaze-based visual verification measurement via a 2x2 eye-tracking lab experiment (recommend-only vs act-on-behalf with undo x minimal vs preview+rationale), though without live payment settlement (`EV-0023`).
5. **Approval Screen Blind Spots:** You et al. (2026, preprint) reconciled 284 test transfers and showed that purchase agents can alter omitted order fields even when displayed item and price match (`EV-0033`), proving approval must bind complete offer snapshots.

## 5. Domain D04  -  Autonomous Agents and Multi-Agent Systems (`RQ02`, `RQ03`, `RQ05`, `RQ17`)
1. **From Classic Commerce Agents to LLM Multi-Agent Markets:** Wooldridge and Jennings (1995) codified agenthood (`EV-0025`), and Maes, Guttman, and Moukas (1999) mapped the 6-stage Consumer Buying Behaviour agent model while keeping payment authorisation human (`EV-0026`).
2. **Negotiation Irrationality & Market Vulnerabilities:** *NegotiationArena* (Bianchi et al., 2024, preprint) exposed anchoring bias and over-valuation in LLM bargaining (`EV-0027`). *Magentic Marketplace* (Bansal et al., 2025, preprint) showed two-sided LLM markets expand consideration sets yet remain vulnerable to persuasion, fake credentials, and indirect prompt injection (`EV-0028`).
3. **External Deterministic Enforcement & Graded Delegation:** Wu et al. (2026, preprint submitted to IEEE TDSC) formalised *A Graded Delegation Architecture for Agentic Commerce* (`EV-0029`), proving prompt-text rules are advisory and requiring external deterministic admissibility checks, token-based delegation level certification, and an independent authority parameter for post-commitment remedies.

## 6. Domain D05  -  Agentic AI in Commerce (`RQ02`, `RQ05`, `RQ11`, `RQ13`, `RQ14`, `RQ17`)
1. **Lifecycle & Stakeholder Taxonomies:** Zhang et al. (2026, preprint) organised A-Commerce into seven lifecycle stages and five stakeholder agent roles (`EV-0001`).
2. **Persistent Hidden-Intent Failure Rates:** While WebShop (Yao et al., 2022), EcomBench (Min et al., 2025), and ShoppingBench (Wang et al., 2026) expanded shopping benchmarks (`EV-0030`), *EComAgentBench* (Du, Li, & Zhang, 2026, EMNLP) showed frontier LLMs achieve only **19.5%–57.1% accuracy** when requirements are distributed across query, persona, and clarification, dropping nearly by half under high implicitness (`EV-0032`).
3. **Bias & Model Dependence Beyond Visual UIs:** Allouah et al. (2026, WWW '26) showed heterogeneous position bias, endorsement rewards, sponsored penalties, and model-dependent concentration persist even in headless JSON feeds (`EV-0003`).
4. **Channel Governance & Welfare Divergence:** Zhao and Kang (2026, APJML) showed platforms may separate open information access from restricted execution and that private openness diverges from social welfare (`EV-0004`), while Wang et al. (2025, ISR) provided rare E3 field evidence on assistive shopping AI (`EV-0031`).

## 7. Preliminary Gap Validation Signals (For Gate G01 Consolidation in Session 0005)
- **ACRA & DCM:** Wu et al. (2026) corroborate Principle 5.2 (Separation of Intelligence & Authority). EAC must cite Wu et al. explicitly and differentiate ACRA/DCM via multi-rail card/A2A payment semantics, concurrency/reconciliation invariants, multi-jurisdictional regulatory traceability, and ADEF dispute workflows.
- **ADEF:** You et al. (2026) and Balaskas (2026) demonstrate that payment-only audits and narrow approval logs fail to catch order-field drift or support blame/recourse resolution - validating ADEF as a high-value contribution.
- **ACSEE:** Existing benchmarks (WebShop, ACES, EcomBench, ShoppingBench, EComAgentBench, Magentic Marketplace) evaluate isolated slices; none unify multi-rail payment execution, concurrent budget contention, prompt injection, statutory disputes, and three-sided stakeholder utility (consumers + merchants + PSPs).
