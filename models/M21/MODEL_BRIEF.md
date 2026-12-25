# Model Implementation Brief  -  M21: Merchant Exposure Fairness (Visibility & Market Concentration)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M21`  -  Merchant Exposure Fairness (Visibility & Market Concentration)
2. **Research Question Mapping:** RQ11, RQ13
3. **Business Problem:** Quantify market-level concentration (`Gini`, `HHI`, top-5 share) and SMB-vs-Enterprise visibility parity across closed gatekeeper platforms, unfair agent scraping, and open-protocol `ACRA` ecosystems (`DEC-017`).
4. **Stakeholder Objectives:** Merchants (SMBs & new entrants): equitable discovery access; Competition authorities: detect gatekeeper self-preferencing (`EU DMA`, `REG-15`).
5. **Existing Approaches:** Platform-internal click-share metrics without open ecosystem Gini/HHI concentration audits.
6. **Research Evidence:** `EV-0004` / `EV-0085` (Zhao & Kang 2026), `EV-0065` (EU DMA/DSA), `M12`.
7. **Mathematical Formulation:** Gini coefficient $G = \frac{2\sum_{i=1}^n i x_{(i)}}{n\sum_i x_i} - \frac{n+1}{n}$, Herfindahl-Hirschman Index $\text{HHI} = \sum_i s_i^2$, and SMB visibility parity ratio $R_{\text{SMB}} = \frac{\text{share}_{\text{imp}}(\text{SMB})}{\text{share}_{\text{pop}}(\text{SMB})}$.
8. **Assumptions:** Unverified merchants (`crypto_ok = 0`) remain intentionally suppressed under open-protocol `ACRA` for consumer safety (`S14`).
9. **Variables and Parameters:** 50 merchants (`60%` SMB population share) across 2,000 simulated impressions per regime.
10. **Constraints:** Fairness visibility must never bypass cryptographic KYB verification (`CF04`).
11. **Feature Definitions:** Merchant impression counts, `organisation_type`, cryptographic verification flag, new-entrant indicator.
12. **Data Requirements:** `medium` `seed=42` `50` canonical merchants across 3 market regimes (`2,000` impressions each).
13. **Baseline Methods:** Closed Gatekeeper Platform (`baseline_closed_gatekeeper`).
14. **Candidate Algorithms:** Unfair Agent Scraping vs Open-Protocol `ACRA` (`M02`+`M12`).
15. **Model Selection Rationale & Verified Results:** **Open-Protocol `ACRA` delivers major market-fairness gains:** Slashes merchant Gini concentration from **`0.5847`** (Closed Gatekeeper) and `0.4385` (Unfair Scraping) down to **`0.1429`**, cuts top-5 seller dominance from `32.6%` to **`13.05%`**, lowers HHI (`0.0496` -> **`0.0215`**), and raises SMB visibility parity ratio from **`0.2592`** to **`0.9958`** (near ideal `1.00`).
16. **Training and Validation Methodology:** 3-regime 2,000-impression seeded ecosystem simulation.
17. **Evaluation Metrics:** Gini, HHI, top-5 merchant share, SMB impression share & parity ratio, new-entrant discovery rate, runtime (`138.9 ms`).
18. **Fairness Considerations:** Core market-level fairness diagnostic for `RQ13` and `EU DMA` anti-gatekeeping analysis.
19. **Security Implications:** Verified-only suppression preserves `S14` impersonation resistance.
20. **Privacy Considerations:** Uses merchant-level aggregate impressions only (zero consumer PII).
21. **Explainability:** Standard antitrust metrics (`Gini`, `HHI`, parity ratio) directly interpretable by economists and regulators.
22. **Failure Modes:** Even open protocols cannot help SMBs that lack structured `GS1`/`MCP` feeds (`M17` adaptation barrier).
23. **Operational Requirements:** Batch/streaming analytics module (`139 ms`).
24. **Deployment Architecture:** Ecosystem fairness telemetry job in `ACRA-C15`.
25. **Monitoring Requirements:** Track rolling weekly Gini, HHI, and SMB parity ratio (`REG-15`).
26. **Human Intervention Requirements:** Marketplace governance & antitrust teams review concentration breaches.
27. **Limitations:** Simulates 50 merchants without strategic seller entry/exit dynamics.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M21_results.json`
