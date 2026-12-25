# Model Implementation Brief  -  M17: Merchant Profitability (Economic Impact)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M17`  -  Merchant Profitability (Economic Impact)
2. **Research Question Mapping:** RQ01, RQ11, RQ17
3. **Business Problem:** Quantify how agentic commerce alters merchant contribution margins across SMB vs Enterprise segments under CAC reduction, negotiation discounts, ADEF dispute savings, and fixed adaptation costs (`Zhao & Kang 2026`).
4. **Stakeholder Objectives:** Merchants: sustainable positive unit economics; Ecosystem designers: prevent SMB exclusion caused by high fixed adaptation barriers.
5. **Existing Approaches:** Static conventional contribution-margin accounting ignoring agentic price compression and SMB fixed-cost asymmetries.
6. **Research Evidence:** `EV-0004` / `EV-0085` (Zhao & Kang 2026 margin compression & adaptation barrier), `STAKEHOLDER_BASELINE.md`.
7. **Mathematical Formulation:** $\pi_{\text{merchant}} = \text{AOV}(1 - \text{COGS}\% - r_{\text{ret}} c_{\text{rev}} - f_{\text{psp}} - f_{\text{fraud}}) - \text{CAC} - c_{\text{serve}} - \frac{C_{\text{adapt}}}{Q_{\text{monthly}}}$, evaluated via 500-draw Monte Carlo simulation per segment × regime.
8. **Assumptions:** Uses explicitly labelled `SYNTHETIC_CALIBRATION_TARGET` parameters from `STAKEHOLDER_BASELINE.md` (not proprietary audited merchant P&L).
9. **Variables and Parameters:** SMB (`250` orders/mo) vs Enterprise (`8,000` orders/mo), 3 regimes (`CONVENTIONAL_L0`, `BOUNDED_ACRA`, `COMMODITISED_PRICE_COMPRESSION`), `500` draws/cell.
10. **Constraints:** Honest calibration caveat required; must not extrapolate synthetic margins as universal industry averages.
11. **Feature Definitions:** AOV, COGS%, return rate, reverse logistics cost, CAC, PSP fee%, fraud/dispute%, serve cost, amortised adaptation cost.
12. **Data Requirements:** 3,000 seeded Monte Carlo draws (`6` segment × regime cells × `500` draws, `seed=42`).
13. **Baseline Methods:** Conventional `L0` unit-margin accounting identity.
14. **Candidate Algorithms:** `BOUNDED_ACRA` vs `COMMODITISED_PRICE_COMPRESSION` across SMB and Enterprise.
15. **Model Selection Rationale & Verified Results:** **Key Economic Finding (`Zhao & Kang 2026` corroborated):** Enterprise merchants gain **`+17.7%`** mean unit margin under `BOUNDED_ACRA` (`2741.83` -> **`3226.13`** minor units, `100%` profitable). In stark contrast, small-volume SMBs absorb `720.0` minor units/order of fixed adaptation cost, causing mean margin to dip modestly under standalone `BOUNDED_ACRA` (`1268.40` -> `1020.30`, `92.0%` profitable) and collapse under `COMMODITISED_PRICE_COMPRESSION` (`273.27`, p10 **`-574.80`**, only `62.0%` profitable) - proving shared open-protocol / GS1 tooling is essential for SMB viability.
16. **Training and Validation Methodology:** 500-draw seeded Monte Carlo quantiles (mean, p10, p90, probability of positive margin).
17. **Evaluation Metrics:** Mean/p10/p90 unit margin (minor units), P(margin > 0), amortised fixed cost, runtime (`25.1 ms`).
18. **Fairness Considerations:** Directly highlights SMB structural disadvantage driving `M12`/`M21` open-protocol fairness policies.
19. **Security Implications:** Quantifies economic value of `ADEF` fraud/dispute reduction (`-30%` dispute drag).
20. **Privacy Considerations:** Aggregate financial model (zero consumer PII).
21. **Explainability:** Closed-form accounting decomposition across CAC, fees, returns, and fixed costs.
22. **Failure Modes:** Under-pricing fixed integration costs leads to overly optimistic SMB profitability projections.
23. **Operational Requirements:** Offline analytical/Monte Carlo simulation (`25 ms`) feeding `M19` (`MCUM`).
24. **Deployment Architecture:** Research & strategic planning module in `models/M17/`.
25. **Monitoring Requirements:** Compare realised merchant CAC and return rates against synthetic assumptions in production pilots.
26. **Human Intervention Requirements:** Merchant CFOs set deterministic `M10` COGS/margin floors based on `M17` break-even sensitivity.
27. **Limitations:** Stylised two-segment parameterisation; vertical-specific returns (e.g., fast fashion vs digital SaaS) vary widely.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M17_results.json`
