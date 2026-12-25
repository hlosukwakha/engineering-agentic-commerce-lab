# Model Implementation Brief  -  M01: Consumer Intent Interpretation

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M01`  -  Consumer Intent Interpretation
2. **Research Question Mapping:** RQ02, RQ03
3. **Business Problem:** Translate ambiguous, distributed natural-language consumer shopping instructions into verifiable, schema-valid commercial constraint vectors and trigger clarification (`AIF-03`) before autonomous commitment.
4. **Stakeholder Objectives:** Consumers: accurate fulfilment without unwanted purchases or excessive articulation friction; Merchants/PSPs: fewer intent-mismatch returns and disputes (`DSP-03`).
5. **Existing Approaches:** Slot-filling NLU parsers, LLM JSON-mode extraction (`ShoppingBench`, `EComAgentBench` Du et al., 2026 showing 19.5%–57.1% accuracy under distributed hidden intent).
6. **Research Evidence:** `EV-0005` (Dong et al., 2026 preference articulation cost), `EV-0032` (Du et al., 2026 hidden-intent drop).
7. **Mathematical Formulation:** Let $S = \{s_1, \dots, s_4\}$ be required slots (`category`, `max_budget_minor`, `currency`, `delivery_urgency`) with criticality weights $w_k$ ($\sum w_k = 1$). Ambiguity score $A(q) = \min\bigl(1,\ \sum_{k: s_k = \varnothing} w_k + 0.45\,\mathbb{I}[\text{conflict}] + 0.20\,\mathbb{I}[\text{vague}] + 0.12\,\mathbb{I}[\text{inferred\_cat}]\bigr)$. Escalate to `AIF-03` clarification iff $A(q) \ge \tau_{\text{amb}}$.
8. **Assumptions:** Consented persona defaults are merged ONLY when `DataConsentReceipt.status == GRANTED` (`ADR-007`).
9. **Variables and Parameters:** Input query $q$, optional consented persona context $P$, threshold $	au_{	ext{amb}} \in [0, 1]$ (default $0.35$, sensitivity tested across $\{0.15, 0.35, 0.55, 0.75\}$).
10. **Constraints:** Zero raw PII forwarded to external LLMs (`M24`); missing budget or category must never silently default to unrestricted spend.
11. **Feature Definitions:** Regex/keyword slot matches, conflict flags (`cheap`+`luxury`), vagueness markers, consented persona currency/urgency/usual category.
12. **Data Requirements:** 400 seeded synthetic intent tasks (`seed=42`) stratified across explicit (`40%`), distributed-implicit (`45%`), and conflicting (`15%`) prompts, with a 120-query drift window raising implicitness to `55%`.
13. **Baseline Methods:** Deterministic regex/keyword slot-filling parser (`extract_slots_baseline`) without persona merging or clarification gate.
14. **Candidate Algorithms:** Ambiguity-aware schema-constrained parser with clarification gate (`AmbiguityAwareIntentParser`) and no-clarification ablation.
15. **Model Selection Rationale & Verified Results:** Candidate with clarification gate (`tau=0.55` Pareto-optimal) cuts unsafe unclarified commits from `52.5%` (baseline) and `52.5%` (no-gate ablation) to **`0.0%`**, raising slot accuracy from `0.4906` to **`1.0000`** at `52.5%` clarification rate (vs `71.8%` at `tau=0.35`).
16. **Training and Validation Methodology:** Deterministic seeded benchmark with 300-resample bootstrap 95% CIs, threshold sensitivity sweep, and drift-window accuracy tracking.
17. **Evaluation Metrics:** Mean slot accuracy, 95% bootstrap CI, exact match rate, unsafe unclarified commit rate, clarification trigger rate, latency (`0.021 ms/query`).
18. **Fairness Considerations:** Must support multilingual and low-digital-literacy plain-language queries (`RQ18`, `M23`) without penalising non-standard phrasing.
19. **Security Implications:** Prevents prompt-injected hidden constraints from bypassing explicit user confirmation (`THR-01`).
20. **Privacy Considerations:** Strict `DataConsentReceipt` check before merging persona context (`PBD-02`).
21. **Explainability:** Outputs explicit `inferred_from_persona`, `missing_slots`, and `initial_ambiguity_score` for the `AIF-03` UI chip display.
22. **Failure Modes:** Overly low $	au_{	ext{amb}}$ induces approval/clarification fatigue (`S24`); overly high $	au_{	ext{amb}}=0.75$ lets `52.5%` unsafe commits pass.
23. **Operational Requirements:** Runs locally in `<0.03 ms/query` in `ACRA-C02`; deterministic offline mock compatible.
24. **Deployment Architecture:** Embedded inside `ACRA-C02` Commerce Agent Runtime feeding `ACRA-C06` DCM Compiler and `ACRA-C09` Approval Service.
25. **Monitoring Requirements:** Track clarification trigger rate, clarification abandonment rate, and post-purchase `DSP-03` intent-mismatch dispute rate.
26. **Human Intervention Requirements:** Triggers `AIF-03` HITL clarification whenever $A(q) \ge 	au_{	ext{amb}}$.
27. **Limitations:** Evaluated on templated English synthetic prompts; real multilingual colloquial speech requires live LLM adapter evaluation in production.
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M01_results.json`
