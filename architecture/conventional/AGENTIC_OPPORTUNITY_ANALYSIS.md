# Agentic Opportunity Assessment Analysis (Stage 02  -  Section 7)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 02` (Session `0007`) | **Date:** `2026-12-24`  
**Machine-Readable Source:** `architecture/conventional/AGENTIC_OPPORTUNITY_MATRIX.csv` (`27` functions × `8` mandatory criteria)  
**Baseline Anchor:** `architecture/conventional/functions_baseline.json`

---

## 1. Scoring Methodology & Quantitative Formulation
Each of the 27 conventional electronic and mobile commerce functions (`CF01`–`CF27`) is scored on a `1–5` scale across all eight Section 7 dimensions and evaluated via two composite indices plus hard deterministic architectural constraints (Principle 5.2):
- **Positive Enablement Score ($E_i \in [1, 5]$):** $E_i = 0.35 \cdot \text{Expected Value} + 0.25 \cdot \text{Technical Feasibility} + 0.20 \cdot \text{Data Readiness} + 0.20 \cdot \text{Reversibility}$
- **Constraint & Risk Burden Score ($C_i \in [1, 5]$):** $C_i = 0.35 \cdot \text{Risk} + 0.25 \cdot \text{Regulatory Complexity} + 0.20 \cdot \text{Integration Effort} + 0.20 \cdot \text{Human Oversight Requirements}$
- **Net Agentic Opportunity Index ($N_i = E_i - C_i \in [-4, +4]$):** Positive values indicate enablement outweighs constraint burden; negative values indicate constraint/risk dominance.

### Portfolio Summary Statistics (`N = 27` Functions)
- **Mean Enablement Score ($\bar{E}$):** `3.42` (SD `0.93`, min `1.65`, max `4.80`)
- **Mean Constraint Burden ($\bar{C}$):** `3.65` (SD `0.93`, min `2.00`, max `5.00`)
- **Mean Net Opportunity Index ($\bar{N}$):** `-0.23` (SD `1.78`, median `-0.05`, range `-3.15` to `+2.80`)

**Core Empirical Takeaway (Answering `RQ02`):** Agentic AI is **not** unconditionally superior across commerce. Over half of the lifecycle (**`14/27` functions, `51.9%`**) requires either strictly non-agentic deterministic automation (`5/27`) or deterministic core execution with assistive-only `L1` overlays (`9/27`). Genuine high-value early agentic adoption concentrates in **`7/27` (`25.9%`)** reversible, high-friction pre-purchase and post-purchase support functions, while **`6/27` (`22.2%`)** high-value transaction/lifecycle functions require strictly bounded hybrid architectures.

## 2. Four-Tier Opportunity Portfolio

| Tier | Count (%) | Functions | Mean Value | Mean Risk | Mean Reversibility | Mean Net Index | Architectural Mandate |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :--- |
| `HIGH_VALUE_AGENTIC_CANDIDATE` | **7** (25.9%) | CF01, CF02, CF05, CF06, CF08, CF20, CF23 | 4.71 | 2.57 | 4.71 | **+2.04** | Primary Wave 1 adoption; reversible tasks bounded by schema/privacy/fairness guards |
| `SUPERVISED_OR_BOUNDED_HYBRID` | **6** (22.2%) | CF07, CF09, CF11, CF17, CF21, CF24 | 3.83 | 4.33 | 2.50 | **-0.32** | Wave 2–3 adoption ONLY behind deterministic DCM/policy/ledger engines (`M04`) & adaptive oversight (`M05`) |
| `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` | **9** (33.3%) | CF03, CF04, CF15, CF16, CF18, CF19, CF22, CF25, CF27 | 2.78 | 4.11 | 3.00 | **-0.55** | Retain deterministic execution engine; deploy `L1` agents solely for advisory triage, drafting, or explanation |
| `RETAIN_DETERMINISTIC_AUTOMATION` | **5** (18.5%) | CF10, CF12, CF13, CF14, CF26 | 1.00 | 5.00 | 1.20 | **-2.73** | Strictly `L0` non-agentic; zero LLM execution authority permitted (Principle 5.2) |

## 3. Explicit Catalogue of Cases Where Conventional Deterministic Automation Is Preferable

### 3.1 Strictly Non-Agentic Deterministic Functions (`RETAIN_DETERMINISTIC_AUTOMATION`  -  5 Functions, Mean Net Index `-2.73`)
Introducing probabilistic LLM reasoning into execution paths here yields negligible or negative value (`Expected Value = 1`) while creating critical financial, security, and legal exposure (`Risk = 5`, `Reversibility = 1.20`):
1. **`CF10` Authentication (`N = -2.95`):** Cryptographic identity verification (`FIDO2/WebAuthn`, `DPoP`) and statutory `PSD2/PSR` dynamic-linked Strong Customer Authentication require exact cryptographic proofs; probabilistic verification breaks security.
2. **`CF12` Authorisation (`N = -3.15`):** Issuer/ASPSP funds reservation, credit-limit checks, and network cryptogram verification (`ISO 8583` / `ISO 20022`) must execute deterministically with sub-second reliability and clear legal liability.
3. **`CF13` Capture where applicable (`N = -1.65`):** Two-step card capture is a deterministic accounting transition governed by verified fulfilment events and the hard invariant $\sum \text{captures} \le \text{authorised\_amount}$.
4. **`CF14` Clearing and settlement (`N = -2.75`):** Interbank clearing, net fee accounting, client-fund safeguarding, and irrevocable instant `ISO 20022` settlement demand exact mathematical conservation (`debits == credits`).
5. **`CF26` Regulatory compliance (`N = -3.15`):** Sanctions screening, AML blocks, statutory withdrawal windows, GDPR consent separation, `EAA` checks, and `DORA` controls must execute fail-closed in deterministic policy-as-code (`OPA`).

### 3.2 Deterministic Execution Core with Assistive-Only `L1` Overlay (`DETERMINISTIC_CORE_WITH_ASSISTIVE_L1`  -  9 Functions, Mean Net Index `-0.55`)
In these nine functions, conventional deterministic engines remain strictly superior for state mutations, approvals, and ledgers, while `L1` agents add bounded value in read-only triage, drafting, or explanation:
- **`CF03` PIM (`+0.45`):** Deterministic schema validation & cryptographic offer signing; `L1` draft enrichment only.
- **`CF04` Merchant onboarding (`-2.00`):** Deterministic KYB/sanctions blocking & human underwriting sign-off; `L1` dossier triage only.
- **`CF15` Reconciliation (`-0.65`):** Deterministic exact-match ledger/bank statement (`camt.054`) matching; `L1` exception explanation only.
- **`CF16` Fraud prevention (`-0.90`):** Deterministic hard rules + calibrated statistical/GBDT scoring (`M07`, `M08`); `L1` analyst summaries only.
- **`CF18` Inventory management (`-0.25`):** Deterministic atomic ATP stock ledger (`available >= 0`) with anti-hoarding rate caps; `L1` forecasting only.
- **`CF19` Fulfilment (`-0.30`):** Deterministic post-approval address immutability & PoD binding; `L1` proactive SLA-delay monitoring only.
- **`CF22` Disputes (`-2.00`):** Deterministic `ADEF` evidence integrity verification & mandatory human adjudication; `L1` intake/advisory classification (`M14`/`M15`) only  -  **unilateral LLM adjudication strictly prohibited**.
- **`CF25` Loyalty (`+0.85`):** Deterministic atomic points ledger & return clawback; `L1` net-effective-price comparison only.
- **`CF27` Operational monitoring (`-0.15`):** Deterministic OpenTelemetry traces, SLI/SLO alerts & fail-closed circuit breakers; `L1` SRE incident triage only.

## 4. Complete Ranked 27-Function Assessment Table (Sorted by Net Opportunity Index)

| Rank | ID | Function | Phase | EV | TF | RSK | DR | REG | INT | REV | HOR | Enable ($E$) | Burden ($C$) | Net ($N$) | Max Auto | Opportunity Tier |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | **CF02** | Product discovery | Pre-Purchase | 5 | 5 | 2 | 4 | 2 | 2 | 5 | 2 | 4.80 | 2.00 | **+2.80** | `L1` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 2 | **CF08** | Shopping carts | Pre-Purchase | 5 | 5 | 2 | 4 | 2 | 2 | 5 | 2 | 4.80 | 2.00 | **+2.80** | `L2` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 3 | **CF06** | Search and ranking | Pre-Purchase | 5 | 5 | 2 | 4 | 3 | 3 | 5 | 2 | 4.80 | 2.45 | **+2.35** | `L1` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 4 | **CF05** | Product recommendation | Pre-Purchase | 5 | 5 | 3 | 4 | 3 | 2 | 5 | 2 | 4.80 | 2.60 | **+2.20** | `L1` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 5 | **CF23** | Customer support | Post-Transaction | 5 | 5 | 3 | 4 | 3 | 2 | 4 | 3 | 4.60 | 2.80 | **+1.80** | `L2` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 6 | **CF01** | Consumer acquisition | Pre-Purchase | 4 | 4 | 3 | 4 | 3 | 3 | 5 | 2 | 4.20 | 2.80 | **+1.40** | `L1` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 7 | **CF20** | Returns | Post-Transaction | 4 | 4 | 3 | 4 | 4 | 3 | 4 | 2 | 4.00 | 3.05 | **+0.95** | `L2` | `HIGH_VALUE_AGENTIC_CANDIDATE` |
| 8 | **CF25** | Loyalty | Post-Transaction | 3 | 4 | 3 | 4 | 3 | 3 | 4 | 2 | 3.65 | 2.80 | **+0.85** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 9 | **CF03** | Product information management | Pre-Purchase | 3 | 4 | 3 | 3 | 3 | 3 | 4 | 3 | 3.45 | 3.00 | **+0.45** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 10 | **CF17** | Order management | Post-Transaction | 3 | 4 | 4 | 4 | 3 | 3 | 3 | 3 | 3.45 | 3.35 | **+0.10** | `L2` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 11 | **CF27** | Operational monitoring | Cross-Cutting | 3 | 4 | 4 | 4 | 4 | 3 | 4 | 3 | 3.65 | 3.60 | **+0.05** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 12 | **CF21** | Refunds | Post-Transaction | 4 | 4 | 4 | 4 | 4 | 3 | 2 | 3 | 3.60 | 3.60 | **+0.00** | `L3` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 13 | **CF24** | Subscription management | Post-Transaction | 4 | 4 | 4 | 4 | 4 | 3 | 3 | 4 | 3.80 | 3.80 | **+0.00** | `L2` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 14 | **CF07** | Promotions and pricing | Pre-Purchase | 4 | 3 | 4 | 4 | 4 | 3 | 3 | 3 | 3.55 | 3.60 | **-0.05** | `L2` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 15 | **CF18** | Inventory management | Post-Transaction | 2 | 4 | 4 | 3 | 2 | 3 | 3 | 3 | 2.90 | 3.10 | **-0.20** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 16 | **CF19** | Fulfilment | Post-Transaction | 3 | 4 | 4 | 3 | 3 | 4 | 2 | 3 | 3.05 | 3.55 | **-0.50** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 17 | **CF15** | Reconciliation | Post-Transaction | 2 | 4 | 4 | 4 | 4 | 3 | 3 | 4 | 3.10 | 3.80 | **-0.70** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 18 | **CF16** | Fraud prevention | Transaction | 3 | 4 | 5 | 4 | 4 | 4 | 3 | 4 | 3.45 | 4.35 | **-0.90** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 19 | **CF09** | Checkout | Transaction | 4 | 4 | 5 | 4 | 5 | 4 | 2 | 4 | 3.60 | 4.60 | **-1.00** | `L2` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 20 | **CF11** | Payment initiation | Transaction | 4 | 4 | 5 | 4 | 5 | 4 | 2 | 4 | 3.60 | 4.60 | **-1.00** | `L3` | `SUPERVISED_OR_BOUNDED_HYBRID` |
| 21 | **CF13** | Capture where applicable | Transaction | 1 | 3 | 5 | 5 | 4 | 3 | 2 | 4 | 2.50 | 4.15 | **-1.65** | `L0` | `RETAIN_DETERMINISTIC_AUTOMATION` |
| 22 | **CF04** | Merchant onboarding | Pre-Purchase | 3 | 3 | 5 | 3 | 5 | 4 | 2 | 5 | 2.80 | 4.80 | **-2.00** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 23 | **CF22** | Disputes | Post-Transaction | 3 | 3 | 5 | 3 | 5 | 4 | 2 | 5 | 2.80 | 4.80 | **-2.00** | `L1` | `DETERMINISTIC_CORE_WITH_ASSISTIVE_L1` |
| 24 | **CF14** | Clearing and settlement | Post-Transaction | 1 | 2 | 5 | 5 | 5 | 5 | 1 | 4 | 2.05 | 4.80 | **-2.75** | `L0` | `RETAIN_DETERMINISTIC_AUTOMATION` |
| 25 | **CF10** | Authentication | Transaction | 1 | 2 | 5 | 4 | 5 | 4 | 1 | 5 | 1.85 | 4.80 | **-2.95** | `L0` | `RETAIN_DETERMINISTIC_AUTOMATION` |
| 26 | **CF12** | Authorisation | Transaction | 1 | 2 | 5 | 4 | 5 | 5 | 1 | 5 | 1.85 | 5.00 | **-3.15** | `L0` | `RETAIN_DETERMINISTIC_AUTOMATION` |
| 27 | **CF26** | Regulatory compliance | Cross-Cutting | 1 | 2 | 5 | 3 | 5 | 4 | 1 | 5 | 1.65 | 4.80 | **-3.15** | `L0` | `RETAIN_DETERMINISTIC_AUTOMATION` |
