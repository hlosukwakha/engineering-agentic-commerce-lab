# Model Implementation Brief  -  M02: Product Suitability and Recommendation

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M02`  -  Product Suitability and Recommendation
2. **Research Question Mapping:** RQ02, RQ08, RQ13
3. **Business Problem:** Rank eligible candidate products matching consumer constraints while eliminating hard-constraint violations (stock/budget/unverified seller) and undisclosed sponsored steering.
4. **Stakeholder Objectives:** Consumers: high match utility & zero constraint violations; Merchants: fair organic exposure; Regulators: `EU DSA`/`DMA` transparency (`REG-15`).
5. **Existing Approaches:** Collaborative filtering, learning-to-rank, LLM shopping agents (`ACES`, Allouah et al. 2026 proving persistent headless position & sponsored biases).
6. **Research Evidence:** `EV-0003` (Allouah et al. 2026 headless bias), `EV-0010` (Ursu 2018 position bias), `EV-0013` (Longoni & Cian 2022 utilitarian vs hedonic).
7. **Mathematical Formulation:** Deterministic feasibility set $\mathcal{F}(q) = \{i : \text{stock}_i > 0 \wedge p_i \le B \wedge \text{cat}_i \notin \mathcal{B} \wedge \text{crypto\_ok}_i = 1\}$. For $i \in \mathcal{F}(q)$, compute TOPSIS closeness $S_i = \frac{\|\mathbf{v}_i\|_2}{\|\mathbf{w} - \mathbf{v}_i\|_2 + \|\mathbf{v}_i\|_2}$ over normalised price, merchant trust (`M03`), quality tier, and GTIN grounding with zero sponsored-tag weight.
8. **Assumptions:** Catalogue attributes are pre-sanitised by `ACRA-C11`; merchant trust scores supplied by `M03`.
9. **Variables and Parameters:** Candidate catalogue pool, DCM constraints, normalised attribute weights $(w_p, w_t, w_q, w_g) = (0.35, 0.30, 0.25, 0.10)$.
10. **Constraints:** Hard filter $\mathcal{F}(q)$ MUST execute deterministically before ranking; `is_sponsored` metadata preserved for disclosure, never silently boosting rank.
11. **Feature Definitions:** Unit landed price, `M03` merchant trust, quality tier, GTIN presence, stock count, cryptographic verification flag, sponsored flag.
12. **Data Requirements:** `medium` `seed=42` canonical catalogue (`400` products across `50` merchants) evaluated over `200` consumer tasks (`20` candidates each).
13. **Baseline Methods:** Unconstrained storefront ranker (`rank_unconstrained_baseline`) with position decay and sponsored boost (`+0.35`).
14. **Candidate Algorithms:** Hard-Constrained TOPSIS (`ConstrainedSuitabilityRanker`), plus ablations removing the hard filter and re-injecting a `+0.15` sponsored boost.
15. **Model Selection Rationale & Verified Results:** Constrained TOPSIS raises NDCG@5 from `0.4478` (baseline) to **`0.9668`** (`95% CI [0.9633, 0.9699]`), eliminates top-1 constraint violations (`57.5%` -> **`0.0%`**), and cuts sponsored top-1 capture from `100.0%` to **`19.0%`**. Ablation proves removing hard filters crashes NDCG@5 to `0.4089` (`62.0%` violations), while subtle sponsored boosts keep NDCG@5 high (`0.9627`) yet inflate sponsored top-1 share to **`56.5%`**.
16. **Training and Validation Methodology:** 200-query deterministic benchmark with 300-resample bootstrap 95% CIs and dual ablations.
17. **Evaluation Metrics:** NDCG@5, top-1 hard-constraint violation rate, top-1 sponsored share, empty-result rate, latency (`0.115 ms/query`).
18. **Fairness Considerations:** Feeds downstream `M12` (recommendation fairness) and `M21` (SMB merchant exposure parity).
19. **Security Implications:** Deterministic filter rejects unverified/impersonating merchants (`S14`) before ranking.
20. **Privacy Considerations:** Uses privacy-minimal task constraints only (`M24`); requires no raw browsing history.
21. **Explainability:** Returns explicit per-item `observable_explanation` (price/trust/quality components, GTIN groundedness, `is_sponsored`).
22. **Failure Modes:** Returns empty list when no verified in-stock merchant satisfies tight budget caps (triggers `AIF-03` relaxation rather than silent breach).
23. **Operational Requirements:** Sub-millisecond pure-Python TOPSIS execution (`0.12 ms/query`).
24. **Deployment Architecture:** Runs in `ACRA-C02` behind `ACRA-C11` sanitised catalogue adapter.
25. **Monitoring Requirements:** Monitor top-1 sponsored share drift (`S28`), zero-result rate, and return rate on recommended items.
26. **Human Intervention Requirements:** Defaults hedonic/subjective categories to `L1`/`L2` co-assistant selection (`AIF-06`).
27. **Limitations:** Uses linear/TOPSIS utility over structured attributes; unstructured review sentiment is intentionally excluded to prevent prompt-injection vectors (`THR-16`).
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M02_results.json`
