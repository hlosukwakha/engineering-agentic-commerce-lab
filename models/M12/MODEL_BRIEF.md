# Model Implementation Brief  -  M12: Recommendation Fairness

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M12`  -  Recommendation Fairness
2. **Research Question Mapping:** RQ13
3. **Business Problem:** Audit and mitigate unfair seller-size exposure disparities (SMB vs Enterprise) and sponsored-placement crowding in agentic recommendations (`S23`, `S28`) while preserving high consumer match relevance and zero hard-constraint violations.
4. **Stakeholder Objectives:** Merchants (especially SMBs): fair organic discovery exposure; Consumers: high relevance without hidden sponsored bias; Regulators: `EU DMA`/`DSA` neutrality (`REG-14`, `REG-15`).
5. **Existing Approaches:** Unadjusted relevance ranking (amplifying Enterprise GTIN/data-readiness advantage & sponsored placements); unconstrained random re-ranking (hurting relevance).
6. **Research Evidence:** `EV-0003` (Allouah et al. 2026 sponsored/position bias), `EV-0085` (Zhao & Kang 2026 SMB adaptation cost barrier), `EV-0065` (EU DSA/DMA).
7. **Mathematical Formulation:** Over `M02`'s deterministic feasible set $\mathcal{F}(q)$, iteratively pick $i^* = \arg\max_{i \in \mathcal{R}} \bigl[(1-\lambda)\,\text{rel}_i - \lambda\,\bigl|\frac{E_{\text{SMB}} + w_k \mathbb{I}[\text{SMB}_i]}{E_{\text{tot}} + w_k} - \rho^*\bigr| - 0.05\,\mathbb{I}[\text{sponsored}_i]\bigr]$ where $w_k = 1/\log_2(k+2)$ and $\rho^* = 0.50$.
8. **Assumptions:** Operates strictly post-`M02` hard filtering so unverified, out-of-stock, or over-budget sellers can NEVER be promoted for fairness.
9. **Variables and Parameters:** Fairness weight $\lambda \in \{0.00, 0.15, 0.35, 0.60, 0.85\}$, target SMB exposure share $
ho^* = 0.50$, top-$K = 5$.
10. **Constraints:** Zero hard-constraint violations (`0`); explicit `is_sponsored` metadata preserved.
11. **Feature Definitions:** `M02` suitability score, merchant `organisation_type` (SMB vs Enterprise), `is_sponsored`, rank discount $w_k$.
12. **Data Requirements:** 150 mixed-merchant queries drawn from `medium` `seed=42` canonical catalogue (each containing both verified SMB and Enterprise eligible sellers).
13. **Baseline Methods:** Unadjusted `M02` relevance ranking (`lambda = 0.00`).
14. **Candidate Algorithms:** Exposure-Parity Constrained Re-Ranker (`FairnessConstrainedReranker`) across 5-point Pareto frontier (`lambda = 0.00..0.85`).
15. **Model Selection Rationale & Verified Results:** **Fairness Re-Ranker (`lambda = 0.35`) selected:** Slashes mean SMB exposure-parity gap by **`52.5%`** (`0.2222` -> **`0.1055`**, non-overlapping 95% CIs `[0.2014, 0.2443]` vs `[0.0909, 0.1227]`) and cuts top-1 sponsored share from `16.67%` to **`4.00%`** while retaining **`98.79%`** of baseline NDCG@5 with **`0` hard-constraint violations** (`0.11 ms/query`). Honest Pareto trade-off: pushing `lambda = 0.85` shrinks gap further to `0.0168` but cuts NDCG retention to `95.11%`.
16. **Training and Validation Methodology:** 150-query deterministic Pareto sweep with 300-resample bootstrap 95% CIs.
17. **Evaluation Metrics:** NDCG retention vs `M02`, SMB exposure share, exposure parity gap, top-1 sponsored share, hard violations (`0`), latency (`0.11 ms`).
18. **Fairness Considerations:** Directly enforces `H-ETH-05` exposure-parity floor and feeds `M21` Merchant Visibility & Market Fairness.
19. **Security Implications:** Cannot override `M02`/`M03` cryptographic merchant identity or stock filters (`S14`).
20. **Privacy Considerations:** Uses merchant-tier metadata only (zero consumer protected attributes).
21. **Explainability:** Explicit $\lambda$ trade-off parameter and per-rank exposure weights auditable by regulators.
22. **Failure Modes:** Over-aggressive $\lambda \ge 0.85$ degrades consumer relevance without proportional fairness gains.
23. **Operational Requirements:** Greedy top-5 re-ranking executes in `0.11 ms/query` inside `ACRA-C02`.
24. **Deployment Architecture:** Post-processor immediately following `M02` inside `ACRA-C02`.
25. **Monitoring Requirements:** Continuous exposure-parity and sponsored-share dashboards in `ACRA-C15` (`S23`, `S28`).
26. **Human Intervention Requirements:** Fairness governance committee reviews quarterly $\lambda$ calibration and disparity threshold alerts (`REG-14`).
27. **Limitations:** Targets binary SMB vs Enterprise parity; multi-axis intersectional fairness (regional/new-entrant + consumer cohort price parity) extended in `M21` (`Session 0017`).
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M12_results.json`
