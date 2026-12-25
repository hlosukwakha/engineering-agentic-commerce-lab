# Model Implementation Brief  -  M19: Multi-Stakeholder Ecosystem Utility (MCUM)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M19`  -  Multi-Stakeholder Ecosystem Utility (MCUM)
2. **Research Question Mapping:** RQ10, RQ11, RQ12, RQ17
3. **Business Problem:** Evaluate competing agentic commerce architectures across Consumers, Merchants, Marketplaces, and PSPs while strictly prohibiting trade-offs against the 8 hard ethical and legal invariants (`H-ETH-01`–`H-ETH-08`).
4. **Stakeholder Objectives:** Whole-ecosystem sustainability (`Principle 5.6`): identify Pareto-efficient feasible architectures rather than single-party exploitation.
5. **Existing Approaches:** Unconstrained GMV/conversion maximisation (selects unsafe dark-pattern or unbounded agent regimes).
6. **Research Evidence:** `PRIVACY_AND_ETHICS_CONSTRAINTS.md` (`H-ETH-01`–`08`), `STAKEHOLDER_BASELINE.md`, `M09`/`M11`/`M12`/`M17`/`M18`.
7. **Mathematical Formulation:** $\max_{x \in \mathcal{X}_{\text{feas}}} U_{\text{MCUM}}(x; \mathbf{w}) = \sum_{s \in \{C,M,P,S\}} w_s u_s(x)$ subject to $\mathcal{X}_{\text{feas}} = \{x : \bigwedge_{k=1}^{8} \text{H-ETH-}k(x) = \text{True}\}$, accompanied by feasible Pareto frontier and Rawlsian $\min_s u_s(x)$ diagnostic.
8. **Assumptions:** Stakeholder utility scores $u_s(x) \in [0, 1]$ aggregate verified Stage 05–06 model outputs (`ACSEE`, `M11`, `M12`, `M17`, `M18`).
9. **Variables and Parameters:** 5 ecosystem regimes (`CONVENTIONAL_L0`, `UNBOUNDED_NAIVE_AGENT`, `CLOSED_GATEKEEPER_AGENT`, `SUPERVISED_L2_ACRA`, `BOUNDED_L3_ACRA`), 4 weight simplex profiles.
10. **Constraints:** **All 8 hard ethical/legal constraints (`H-ETH-01`–`H-ETH-08`) are non-negotiable feasibility bounds.**
11. **Feature Definitions:** 4 normalised stakeholder utilities + 8 binary hard-constraint satisfaction flags.
12. **Data Requirements:** 5 architectural regimes evaluated across 4 stakeholder weight profiles (`seed=42`).
13. **Baseline Methods:** Unconstrained single-stakeholder GMV maximiser (`unconstrained_single_stakeholder_baseline`).
14. **Candidate Algorithms:** Hard-Constraint-Feasible `MCUM` Evaluator (`MCUMEvaluator`).
15. **Model Selection Rationale & Verified Results:** **`MCUM` Constrained Frontier Verified:** Unconstrained GMV maximisation dangerously picks `UNBOUNDED_NAIVE_AGENT` (`GMV=0.94`, **violating all 8 hard constraints**). `CLOSED_GATEKEEPER_AGENT` is also ruled infeasible (violates `H-ETH-03` & `H-ETH-05`). Across all four weight simplex profiles, **`BOUNDED_L3_ACRA`** leads weighted utility (**`0.7875`** equal weights, `0.8125` consumer-centric, `0.7885` merchant-centric, `0.7870` PSP-centric), while **`SUPERVISED_L2_ACRA`** remains **Pareto non-dominated** with higher Rawlsian min-stakeholder score (`0.75` vs `0.74`) and higher PSP/Marketplace utility (`0.79`/`0.75` vs `0.77`/`0.74`).
16. **Training and Validation Methodology:** 4-profile simplex sensitivity sweep + Pareto dominance & hard-constraint feasibility verification.
17. **Evaluation Metrics:** Weighted utility, Rawlsian minimum utility, feasible Pareto frontier, hard constraints violated (`0` for feasible set).
18. **Fairness Considerations:** Prevents sacrificing consumer rights or SMB viability (`H-ETH-05`, `H-ETH-06`) for platform take-rates.
19. **Security Implications:** Infeasible regimes failing `H-ETH-01`, `H-ETH-04`, or `H-ETH-08` are automatically excluded.
20. **Privacy Considerations:** Enforces `H-ETH-04` zero-PAN/PII leakage as a hard feasibility boundary.
21. **Explainability:** Explicit per-stakeholder score breakdown + exact violated-constraint list.
22. **Failure Modes:** Subjective stakeholder weights $w_s$ require transparent sensitivity reporting (never hidden single-weight claims).
23. **Operational Requirements:** Instantaneous evaluation (`0.13 ms`).
24. **Deployment Architecture:** Core Stage `08` `ACSEE` multi-stakeholder evaluation harness (`LAB-18`, `LAB-24`).
25. **Monitoring Requirements:** Periodic ecosystem-balance scorecard across all 4 stakeholder pillars.
26. **Human Intervention Requirements:** Policy/architecture governance boards select operating point along the feasible Pareto frontier (`L2` vs `L3`).
27. **Limitations:** Normalised utility scores depend on upstream synthetic model calibrations (`M17`/`M18`); full end-to-end empirical calibration executes in Stage `08`.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M19_results.json`
