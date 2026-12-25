# Model Implementation Brief  -  M18: PSP Transaction Economics

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M18`  -  PSP Transaction Economics
2. **Research Question Mapping:** RQ01, RQ06, RQ12, RQ17
3. **Business Problem:** Model PSP risk-adjusted net margins across Card Token, Instant A2A (`ISO 20022`/VRP/UPI), and Mobile Money rails under Visa `VAMP` dispute penalty cliffs, `DORA` fixed compliance overhead, and multi-rail mix shifts.
4. **Stakeholder Objectives:** PSPs/Issuers: maintain positive risk-adjusted margins while avoiding `VAMP` penalties and supporting lower-fee instant A2A / mobile-money rails.
5. **Existing Approaches:** Card-only interchange/acquiring models omitting instant A2A margin compression and `VAMP` dispute cliffs.
6. **Research Evidence:** `EV-0034` (Rochet & Tirole 2002), `EV-0067` (Visa VAMP 0.9% dispute threshold), `EV-0070` (EU DORA).
7. **Mathematical Formulation:** $\pi_{\text{PSP}} = \sum_r Q_r p_{\text{auth},r}\bigl(\text{AOV}(f_{\text{rev},r} - c_{\text{scheme},r} - \ell_{\text{fraud},r}) - c_{\text{ops},r}\bigr) - C_{\text{DORA}} - P_{\text{VAMP}}\,\mathbb{I}[d_{\text{eff}} \ge 0.009]$.
8. **Assumptions:** Monthly volume `100,000` txs, AOV `9,000` minor units, fixed `DORA` compliance `2.5M` minor units, `VAMP` penalty `1.8M` minor units at `>=0.9%` dispute ratio.
9. **Variables and Parameters:** Rail mix shares (`CARD_TOKEN`, `INSTANT_A2A`, `MOBILE_MONEY`), dispute ratio, `ADEF` dispute reduction (`40%`), `S12` failover auth lift (`+2.5%`).
10. **Constraints:** All parameters explicitly labelled synthetic calibration targets (`STAKEHOLDER_BASELINE.md`).
11. **Feature Definitions:** Per-rail fee bps, scheme cost bps, ops minor cost, auth probability, fraud/dispute bps, `VAMP` threshold.
12. **Data Requirements:** 4 comparative 100k-tx monthly portfolio scenarios (`seed=42`).
13. **Baseline Methods:** Conventional Card-Only PSP portfolio (`baseline_card_only`).
14. **Candidate Algorithms:** Unbounded Agent (`VAMP` breach) vs `BOUNDED_ACRA` Balanced Mix (`50%` Card / `35%` A2A / `15%` Mobile Money) vs Heavy `65%` A2A Shift sensitivity.
15. **Model Selection Rationale & Verified Results:** **Critical Structural Insight Retained:** Unbounded agentic traffic pushes dispute ratio to `1.15%`, triggering the `VAMP` penalty cliff and crashing PSP net margin to **`-1,720,037.50`** (`-18.17`/tx). `BOUNDED_ACRA` + `ADEF` cuts effective disputes to `0.60%` (averting `VAMP`), lifts approval rate to **`97.28%`**, and restores positive net margin (`+64,140.50`). **Honest negative sensitivity finding:** rapid migration to `65%` low-margin Instant A2A pushes PSP net margin negative (`-611,021.50`, `-6.26`/tx) despite `97.58%` approvals - proving PSPs must monetise value-added mandate, identity, and `ADEF` orchestration services rather than pure rail bps.
16. **Training and Validation Methodology:** 4-scenario comparative sensitivity analysis.
17. **Evaluation Metrics:** Effective approval rate, gross revenue, net margin, net margin/approved tx, `VAMP` trigger flag, runtime (`0.04 ms`).
18. **Fairness Considerations:** Demonstrates economic necessity of sustainable pricing for emerging-market mobile-money and instant A2A rails (`RQ18`).
19. **Security Implications:** Quantifies direct PSP P&L protection from `ADEF` + `M07` fraud/dispute controls.
20. **Privacy Considerations:** Portfolio-level accounting model (zero PII).
21. **Explainability:** Exact linear revenue/cost/penalty accounting decomposition.
22. **Failure Modes:** Fixed compliance amortisation assumes `100k` monthly volume; smaller PSPs face steeper break-even curves.
23. **Operational Requirements:** Instantaneous closed-form portfolio calculator (`0.04 ms`).
24. **Deployment Architecture:** Economic planning module feeding `M19` (`MCUM`).
25. **Monitoring Requirements:** Monitor real-time `VAMP` dispute ratio (`<0.9%`) and per-rail unit margin.
26. **Human Intervention Requirements:** PSP risk & pricing executives calibrate rail fee schedules and value-added service tiers.
27. **Limitations:** Stylised global blended bps; actual interchange caps (e.g., EU IFR `0.2%/0.3%` vs US unregulated) differ markedly by jurisdiction.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M18_results.json`
