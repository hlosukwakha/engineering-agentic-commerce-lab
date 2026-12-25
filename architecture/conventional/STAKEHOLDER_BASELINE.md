# Conventional Multi-Stakeholder Baseline Model (Stage 02)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 02` (Session `0007`) | **Date:** `2026-12-24`  
**Purpose:** Establish pre-agentic operational baselines, economic mechanics, friction points, and risk allocations across the four primary commercial stakeholder groups before introducing autonomous agents (grounding `RQ01`, `RQ10`, `RQ11`, `RQ12`, `RQ17`, `RQ18`, and `MCUM`/`M19`).  
**Evidentiary Discipline:** Empirical figures cited from verified Stage `01` sources are explicitly attributed; synthetic baseline calibration bands for `ACSEE` (`Stage 05`) are explicitly labelled `SYNTHETIC_CALIBRATION_TARGET` rather than presented as proprietary industry audit data.

---

## 1. Consumers (`ACT-01`)  -  General, Accessibility-Constrained & Emerging-Market Segments

### 1.1 Conventional Mechanics & Verified Evidence Baseline
- **Manual Search Trade-Off:** Consumers manually inspect a narrow subset of listings with high evaluation fidelity but face finite *complexity collapse* on high-dimensional catalogues (`Dong, Luo, & Xu, 2026`, `EV-0005`), while platform search rankings strongly steer clicks and purchases via position effects (`Ursu, 2018`, `EV-0010`).
- **Institutional Trust & Friction:** Consumers rely on institutional guarantees - escrow, seller ratings, statutory withdrawal rights (`EU CRD` 14-day cooling-off), and payment-card chargeback remedies (`Pavlou & Gefen, 2004`, `EV-0007`; `EV-0059`). Mobile-screen ergonomics and multi-step SCA/3DS checkout forms impose tangible cognitive and temporal friction (`Ngai & Gunasekaran, 2007`, `EV-0008`).
- **Global Inclusion & Vulnerability Reality:** World Bank *Global Findex 2025* (`SRC-D15-002`, `EV-0077`) establishes **`79%`** global adult account ownership, **`84%`** LMIC adult mobile-phone ownership (`3 billion` smartphones), and **`44%`** of adults globally lacking reliable emergency funds - making low-bandwidth mobile interfaces, non-card rails (mobile money / `UPI`), and hard spending limits essential baseline safeguards alongside the binding EU European Accessibility Act (`Directive 2019/882`, `EV-0076`).

### 1.2 Conventional Consumer KPI Baseline & Agentic Disruption Hypotheses
| Metric | Conventional Baseline Characteristic | Primary Pre-Agentic Pain Point | Agentic Risk to Guard Against (`Stage 08`) |
| :--- | :--- | :--- | :--- |
| Search & Checkout Effort | High manual time & form-filling friction | Complexity collapse; mobile checkout drop-off | High preference articulation cost; approval fatigue (`S24`) |
| Perceived Autonomy & Control | High direct control (`L0`); consumer executes every click | Repetitive low-stakes routine reorders | Powerlessness & psychological reactance (`Frank & Otterbring, 2024`) |
| Price & Match Quality | High fidelity on narrow shortlist; position-biased | Missed better offers across fragmented merchants | Headless position/endorsement bias (`Allouah et al., 2026`); attribute hallucination (`S15`) |
| Financial & Dispute Protection | Strong on EU/US cards (`PSD2`/Reg Z); weaker on irrevocable instant A2A & mobile money | Slow refund cycles; complex dark-pattern cancellations | Unauthorised agent spend (`S05`); order-field drift (`You et al., 2026`); unclear agent-error blame (`S20`) |

---

## 2. Merchants (`ACT-02`)  -  Independent SMB, Enterprise Omnichannel & Digital Subscription Sellers

### 2.1 Conventional Economic & Operational Mechanics
- **Unit Margin Identity (Baseline for `M17`):**
  $$\pi_{\text{merchant}} = \text{AOV} \cdot (1 - \text{COGS}\% - r_{\text{return}} \cdot c_{\text{rev-log}}) - \text{CAC} - c_{\text{psp}} - c_{\text{fraud+dispute}} - c_{\text{serve}}$$
- **Conventional Cost Pressures:** Merchants bear rising paid-search/retail-media `CAC`, marketplace take-rates, card acquiring/interchange fees (`Rochet & Tirole, 2002`, `EV-0034`), return reverse-logistics costs, and card-not-present (CNP) fraud/chargeback liability (including Visa `VAMP` ratio exposure; `EV-0067`).
- **SMB vs Enterprise Asymmetry:** Enterprise merchants invest heavily in structured `PIM`/`GS1` feeds, multi-PSP routing, and 3DS optimisation; SMBs often rely on unstructured storefront descriptions and single-PSP defaults - creating a fixed-cost barrier to agentic adaptation (`Zhao & Kang, 2026`, `EV-0085`).

### 2.2 Conventional Risk Allocation & Agentic Vulnerabilities
- **Who Bears Conventional Risk:** Under CNP card rules without valid 3DS liability shift, merchants absorb unauthorised fraud losses, chargeback fees, and merchandise loss. Under `EU CRD`, merchants bear statutory 14-day return and 30-day delivery risk (`EV-0059`).
- **Key Agentic Shift:** Without verified differentiation, agentic price comparison compresses merchant margins (`Proposition 2`, `Zhao & Kang, 2026`); ranking mismatch splits platform-facing and agent-facing visibility spend into competing costs (`EV-0085`); and cloud-hosted agents obscure IP/device fingerprints required by `Visa CE 3.0` (`EV-0067`).

---

## 3. Marketplaces and Commerce Platforms (`ACT-03`)

### 3.1 Conventional Intermediary Mechanics
- **Control-Rights & Two-Sided Monetisation:** Marketplaces monetise via seller transaction commissions (take-rates) and sponsored search/ranking advertisements while balancing buyer liquidity and seller participation (`Hagiu & Wright, 2015`, `EV-0009`; `Rochet & Tirole, 2003`, `EV-0035`).
- **Institutional Governance Duties:** Under the EU `DSA` (`2022/2065`) and `DMA` (`2022/1925`), marketplaces face KYBC seller traceability, ad/recommender transparency, dark-pattern bans, and gatekeeper anti-self-preferencing obligations (`EV-0065`).
- **Conventional vs Agentic Tension:** External third-party shopping agents bypass storefront ad inventory and can separate information access from transaction execution (`Zhao & Kang, 2026`, `EV-0004`), creating a strategic wedge between privately optimal platform openness and consumer/social welfare.

---

## 4. Payment Service Providers, Networks and Issuers (`ACT-04`, `ACT-05`, `ACT-06`)

### 4.1 Conventional Multi-Rail Unit Economics (Baseline for `M18`)
- **PSP Risk-Adjusted Margin Identity:**
  $$\pi_{\text{PSP}} = \sum_{r \in \{\text{card, A2A, mobile}\}} Q_r \cdot p_{\text{auth}, r} \cdot \bigl(f_{\text{rev}, r} - c_{\text{scheme/rail}, r} - c_{\text{ops}, r} - \ell_{\text{fraud+dispute}, r}\bigr) - C_{\text{compliance/DORA}}$$
- **Cross-Rail Structural Divergence (EU/EEA vs Emerging Markets):**
  - **Card Rails:** Higher merchant/PSP unit fee revenue and mature chargeback machinery, offset by interchange/scheme fees, T+1/T+2 settlement lag, 3DS friction/abandonment, and false-decline opportunity losses (`EV-0034`, `EV-0037`).
  - **Instant A2A / Open Banking (`SEPA Instant`, `UK FPS/VRP`, `India UPI`):** Lower per-transaction rail cost and T+0 settlement finality (`ISO 20022`), but narrower PSP processing margins, fragmented regional bank APIs, and irrevocable settlement requiring explicit compensating-refund and APP-fraud reimbursement workflows (`EV-0038`, `EV-0039`).
  - **Mobile Money (e.g., Kenya `M-Pesa`, emerging-market wallets):** Dominant retail accessibility for unbanked/mobile-first populations (`EV-0077`), instant float settlement, and SIM/PIN verification, but limited standardised cross-border APIs or automated chargeback protocols.
- **Regulatory & Operational Floor:** EU `PSD2/PSD3/PSR` SCA & fraud-liability rules (`EV-0057`) and `DORA` ICT operational resilience & critical third-party provider oversight (`EV-0070`) act as non-negotiable hard constraints on PSP architecture.

---

## 5. Pre-Agentic Stakeholder Conflict & Synthetic Calibration Baseline (`ACSEE` Reference)

| Stakeholder Group | Primary Conventional Objective | Structural Tension with Peer Stakeholders | `SYNTHETIC_CALIBRATION_TARGET` Baseline Parameters (For `Stage 05` `ACSEE` Parameterisation) |
| :--- | :--- | :--- | :--- |
| **Consumers (`ACT-01`)** | Fit, low total cost, safety, low effort, inclusion | Frictionless convenience vs merchant/PSP fraud & SCA checks | Conventional cart abandonment `~65–72%`; manual inspection scope `m = 3–8` listings; baseline dispute incidence `~0.4–0.8%` |
| **Merchants (`ACT-02`)** | Gross margin, sustainable CAC, low returns/fraud | Conversion maximisation vs PSP false declines & consumer withdrawal costs | Gross margin `~25–45%` (category-dependent); physical apparel/retail return rate `~8–22%`; CNP chargeback ceiling `<0.9%` (VAMP threshold sensitivity) |
| **Marketplaces (`ACT-03`)** | GMV, take-rate + ad revenue, ecosystem trust | Sponsored-ranking monetisation vs consumer match quality & `DMA/DSA` neutrality | Marketplace take-rate `~8–15%`; sponsored share of top-row impressions `~20–35%` |
| **PSPs / Issuers (`ACT-04`–`ACT-06`)** | Auth approval rate, low fraud/disputes, compliance, SLO uptime | Minimising false declines vs eliminating unauthorised fraud & `PSD2/3` penalties | Card auth approval `~91–96%`; instant A2A/VRP completion `~88–95%`; false-decline share of declines `~15–30%`; target availability SLO `>=99.95%` |

*Methodological Note:* All numeric ranges in the rightmost column are explicitly designated `SYNTHETIC_CALIBRATION_TARGET` assumptions to seed realistic, reproducible `ACSEE` comparative simulations in Stages `05`–`08` and will undergo sensitivity analysis (`M17`–`M19`) rather than being asserted as universal empirical constants.
