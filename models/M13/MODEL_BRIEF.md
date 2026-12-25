# Model Implementation Brief  -  M13: Model Selection and Dependency

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M13`  -  Model Selection and Dependency
2. **Research Question Mapping:** RQ14
3. **Business Problem:** Route agentic reasoning requests across heterogeneous model adapters to prevent single-vendor lock-in, survive provider outages (`S16`), quarantine drifting models (`THR-19`), and enforce jurisdictional data residency (`REG-23`, `EU DORA`).
4. **Stakeholder Objectives:** Organisations/PSPs: 100% outage resilience, 0% residency breaches, low vendor HHI concentration, bounded inference cost.
5. **Existing Approaches:** Static single-provider SDK wiring; cost-only LLM routers (ignoring residency, drift, and concentration).
6. **Research Evidence:** `EV-0003` (Allouah et al. 2026 model-dependent choice shifts), `EV-0070` (EU DORA third-party ICT exit portability).
7. **Mathematical Formulation:** Filter eligible adapters $\mathcal{E}(r) = \{a : \text{healthy}_a \wedge \text{residency}(a, r) \wedge \text{drift}_a = \text{NOMINAL}\}$, apply soft vendor-share cap $\text{share}(v) < \rho_{\max}$ ($0.65$), and maximise $U(a) = 0.45\,\text{acc}_a + 0.25\,(1 - \hat{\ell}_a) + 0.20\,(1 - \hat{c}_a) + 0.10\,(1 - \text{share}(v_a))$.
8. **Assumptions:** All adapters conform to `ACRA-C04` provider-neutral contract (`ADR-003`) with deterministic offline fallback.
9. **Variables and Parameters:** Weights $(0.45, 0.25, 0.20, 0.10)$, concentration cap $
ho_{\max} = 0.65$, residency & drift-quarantine hard flags.
10. **Constraints:** Zero residency violations (`REG-23`); fail over or degrade gracefully to `L0` human checkout if $\mathcal{E}(r) = arnothing$ (`S16`).
11. **Feature Definitions:** Adapter health probe, hosting region prefix, drift status, rolling accuracy, latency (ms), cost per 1k tokens, cumulative vendor share.
12. **Data Requirements:** 400 simulated inference requests (`seed=42`, `70%` requiring `EU-` residency) across 3 adapters with primary outage (`ticks 240–280`, `S16`) and offshore drift (`ticks >= 180`).
13. **Baseline Methods:** Static single-primary configuration (`StaticPrimaryRouterBaseline`) on `mdl_mock_v1`.
14. **Candidate Algorithms:** Multi-Criteria Portable Router (`MultiCriteriaModelRouter`) vs Cost-Only Unconstrained Ablation.
15. **Model Selection Rationale & Verified Results:** **Multi-Criteria Portable Router selected:** Elevates availability from `89.75%` (`41` outage drops) to **`100.0%` (`0` drops)**, maintains **`0.0%` residency violations** and **`0` drifting-model routes**, and cuts vendor concentration HHI from `1.000` (static) and `0.995` (cost-only) to **`0.4870`**. Honest cost trade-off: cost-only routing is cheapest (`32,100` micro-USD) but causes **`69.75%` EU residency violations** and **`221` drifting-model errors**, whereas portable routing costs `70,040` micro-USD (`+8.4%` over static).
16. **Training and Validation Methodology:** 400-tick deterministic outage + drift + residency simulation comparing static, cost-only, and multi-criteria policies.
17. **Evaluation Metrics:** Availability rate, `S16` dropped requests, `REG-23` residency violation rate, drifting routes, vendor HHI, total token cost, routing latency (`0.007 ms`).
18. **Fairness Considerations:** Cross-model diversity mitigates monoculture brand/position bias (`Allouah et al., 2026`).
19. **Security Implications:** Prevents silent routing to untrusted offshore or compromised model endpoints (`THR-19`, `THR-20`).
20. **Privacy Considerations:** Enforces hard regional residency pinning (`REG-23`, `PBD-04`).
21. **Explainability:** Deterministic weighted score and filter-rejection reasons logged to `OpenTelemetry` (`ACRA-C15`).
22. **Failure Modes:** Simultaneous outage of all resident adapters triggers deterministic graceful degradation to `L0` human checkout (`S16`).
23. **Operational Requirements:** Negligible overhead (`0.007 ms/request`) inside `ACRA-C04`.
24. **Deployment Architecture:** Embedded in `ACRA-C04` Model Provider Adapter Router.
25. **Monitoring Requirements:** Track vendor HHI, failover counts, accuracy drift alarms, and per-provider token burn (`CF27`).
26. **Human Intervention Requirements:** SREs review drift-quarantine alerts and approve onboarding of replacement model adapters.
27. **Limitations:** Assumes accurate external health and drift-detection probes; silent unmeasured drift requires golden-set synthetic probes (`CF27`).
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M13_results.json`
