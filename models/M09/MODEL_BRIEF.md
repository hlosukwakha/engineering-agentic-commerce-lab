# Model Implementation Brief  -  M09: Consumer Spending and Budget Allocation

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M09`  -  Consumer Spending and Budget Allocation
2. **Research Question Mapping:** RQ10
3. **Business Problem:** Allocate a consumer's bounded DCM aggregate budget across competing shopping tasks maximising consumer utility while strictly obeying per-transaction/aggregate caps and optional essential-category reserves (`M23`).
4. **Stakeholder Objectives:** Consumers: higher realised welfare without exceeding spending caps or crowding out essentials.
5. **Existing Approaches:** Simple arrival-order (FIFO) spending caps; classical 0–1 knapsack & constrained integer programming.
6. **Research Evidence:** `EV-0077` (World Bank Global Findex 2025: 44% emergency financial vulnerability motivating hard caps and essential reserves).
7. **Mathematical Formulation:** Exact 0–1 MILP: $\max_{\mathbf{x}\in\{0,1\}^n} \sum_i u_i x_i$ subject to $\sum_i c_i x_i \le B_{\text{agg}}$, $x_i = 0$ if $c_i > B_{\text{tx}}$, and optional essential reserve $\sum_i (r_{\text{ess}} - e_i) c_i x_i \le 0$.
8. **Assumptions:** Task utilities $u_i$ are elicited from `M01`/`M02`; hard budget enforcement remains backed by `M04`.
9. **Variables and Parameters:** Item costs $c_i$, utilities $u_i$, essential flags $e_i$, aggregate cap $B_{	ext{agg}}$, per-tx cap $B_{	ext{tx}}$, essential reserve $r_{	ext{ess}} \in \{0.0, 0.30, 0.50\}$.
10. **Constraints:** Zero budget-cap violations (`0.0%` hard invariant); deterministic fallback to FIFO if solver fails.
11. **Feature Definitions:** Item minor-unit cost, suitability utility, essential-category indicator, remaining DCM budget.
12. **Data Requirements:** 150 seeded weekly consumer baskets (`10` competing items each, arbitrary arrival order, `seed=42`).
13. **Baseline Methods:** FIFO arrival-order hard-cap baseline (`allocate_fifo_baseline`).
14. **Candidate Algorithms:** Exact MILP allocator (`scipy.optimize.milp`) at `0%`, `30%`, and `50%` essential-category reserve sensitivity levels.
15. **Model Selection Rationale & Verified Results:** **Exact MILP selected:** Increases mean consumer utility by **`+31.3%`** over FIFO (`2.8276` -> **`3.7128`**, non-overlapping 95% CIs `[2.686, 2.9592]` vs `[3.551, 3.8793]`) with **`0.0%` budget violations** in `2.94 ms/basket`. Adding a `50%` essential reserve lifts essential spend share from `42.5%` (FIFO) to **`69.6%`** at only a `-2.4%` utility trade-off (`3.6226`).
16. **Training and Validation Methodology:** 150-basket deterministic benchmark, bootstrap 95% CIs, sensitivity sweep over essential reserves, hard violation checks.
17. **Evaluation Metrics:** Mean realised utility, 95% CI, essential spend share, hard budget violation rate (`0.0%`), solver latency (`2.9–4.2 ms`).
18. **Fairness Considerations:** Directly protects financially vulnerable households (`M23`, `RQ18`) from discretionary impulse crowding out essentials.
19. **Security Implications:** Final spend still gated by atomic `M04` budget reservation (`ACRA-C06`).
20. **Privacy Considerations:** Runs inside user/enclave scope (`TB-03`); budget caps never exposed to merchants (`M10` negotiation confidentiality).
21. **Explainability:** Exact binary selection + marginal utility-per-currency ratio explainable in plain language.
22. **Failure Modes:** Mis-estimated subjective utilities $u_i$ can misallocate discretionary items (mitigated by `L2` co-assistant approval on hedonic tasks).
23. **Operational Requirements:** Uses `scipy.optimize.milp` (HiGHS solver), averaging `<4.2 ms` per basket.
24. **Deployment Architecture:** Runs inside `ACRA-C06` / consumer planning helper feeding `M19` (`MCUM`).
25. **Monitoring Requirements:** Track budget-utilisation rate, essential-reserve fulfilment, and purchase-regret proxy.
26. **Human Intervention Requirements:** Principal configures caps and essential-reserve preferences (`AIF-10`); reviews non-essential selections.
27. **Limitations:** Assumes batch basket planning; streaming online arrivals require dynamic reserve heuristics (`CH19`).
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M09_results.json`
