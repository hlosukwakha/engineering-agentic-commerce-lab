# Model Implementation Brief  -  M05: Adaptive Human Intervention

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M05`  -  Adaptive Human Intervention
2. **Research Question Mapping:** RQ04, RQ10, RQ18
3. **Business Problem:** Determine when an agentic commerce workflow must escalate from HOTL to explicit HITL approval or fail-closed suspension - preventing financial/legal harm while avoiding approval fatigue and rubber-stamping (`S24`).
4. **Stakeholder Objectives:** Consumers: meaningful informed control without prompt overload; Merchants/PSPs: high genuine error capture without conversion-destroying false prompts; Regulators: zero bypassed statutory/SCA/drift gates.
5. **Existing Approaches:** Static value/risk threshold matrices; binary HITL-for-everything modals (inducing automation bias per Parasuraman & Manzey, 2010 and Singapore IMDA MGF v1.5).
6. **Research Evidence:** `EV-0019` (Parasuraman & Manzey 2010 automation bias), `EV-0022` (Shneiderman 2020 HCAI 2D control), `EV-0033` (You et al. 2026 omitted order-field drift), `EV-0098` (IMDA MGF v1.5 override-rate monitoring).
7. **Mathematical Formulation:** Partition the 11 Section 10 triggers into hard deterministic set $\mathcal{H} = \{\text{AIF-01, 07, 08, 09, 10, 11}\}$ and soft calibrated set $\mathcal{S} = \{\text{AIF-02..06}\}$. If $\text{AIF-09} \in \mathcal{H}(x)$ -> `SUSPEND_FAIL_CLOSED`; else if $\mathcal{H}(x) \neq \varnothing$ -> mandatory `ESCALATE_HITL`. Otherwise escalate on $\mathcal{S}(x)$ iff $k < K_{\max}$ and $\mathbb{E}[\text{harm}(x)] \ge \tau_{\text{harm}} + \lambda_{\text{fat}} k^{1.35}$ where $k$ is session prompt count.
8. **Assumptions:** Upstream risk (`M07`), merchant trust (`M03`), ambiguity (`M01`), and anomaly (`M08`) signals are calibrated; simulated fatigue decay follows Parasuraman & Manzey (2010) monotonic attention drop above 2–3 prompts.
9. **Variables and Parameters:** Expected-harm threshold $	au_{	ext{harm}} \in \{200, 450, 900\}$ minor units, fatigue penalty $\lambda_{	ext{fat}} = 200$, soft prompt cap $K_{\max} = 3$, `enforce_hard_triggers = True`.
10. **Constraints:** Hard deterministic triggers $\mathcal{H}$ (`AIF-01`, `07`, `08`, `09`, `10`, `11`) MUST NEVER be bypassed to satisfy a prompt budget (`0` bypasses).
11. **Feature Definitions:** Transaction amount, DCM cap & budget utilisation, `M07` risk, `M03` trust, `M01` ambiguity, model uncertainty, novel merchant, hedonic flag, rail irreversibility, statutory flag, `M08` anomaly, `M23` vulnerability tier, `offer_hash` drift.
12. **Data Requirements:** 120 multi-step synthetic sessions (`720` candidate commercial actions, `seed=42`) incorporating `262` hard-trigger events and realistic attention decay above 2–3 prompts.
13. **Baseline Methods:** Static value/risk threshold matrix (`static_threshold_baseline`) prompting on routine moderate-value and mild-uncertainty steps.
14. **Candidate Algorithms:** Fatigue-Budgeted Adaptive Intervention Controller (`AdaptiveInterventionController`), no-hard-trigger ablation, and 3-point harm-threshold sensitivity sweep.
15. **Model Selection Rationale & Verified Results:** **Adaptive Fatigue-Budgeted Controller (`tau_harm=450`) selected:** Cuts mean prompts/session by **`40.4%`** (`5.833` -> **`3.475`**, non-overlapping 95% CIs), drops sessions breaching the >3-prompt fatigue cliff from `120/120` to **`49/120`** (`-59.2%`), slashes `S24` rubber-stamped errors by **`66.7%`** (`33` -> **`11`**), preserves **`0/262` bypassed hard triggers**, and edges harm-prevented share higher (`73.36%` -> **`73.94%`**; `75.88%` at `tau=900`). Ablation without hard triggers proves catastrophic (`107` hard triggers bypassed, harm prevented crashes to `54.82%`).
16. **Training and Validation Methodology:** 720-action multi-session simulation with 300-resample bootstrap 95% CIs, hard-trigger ablation, and threshold sensitivity sweep.
17. **Evaluation Metrics:** Mean prompts/session, >3-prompt cliff rate, hard triggers bypassed (`0`), rubber-stamped errors, harm-prevented share, latency (`0.006 ms/action`).
18. **Fairness Considerations:** Enforces stricter `M23` vulnerability cap escalation (`AIF-10`) for financially vulnerable and accessibility-constrained consumers.
19. **Security Implications:** Fail-closed `AIF-09` suspension on anomaly and mandatory `AIF-11` re-approval on `offer_hash` drift (`S13`, `S27`).
20. **Privacy Considerations:** Displays redacted complete `offer_hash` summaries without leaking raw credentials (`PBD-01`).
21. **Explainability:** Returns exact triggered `AIF-*` factor codes and expected harm for plain-language UI cues.
22. **Failure Modes:** Soft prompt caps allow occasional low-severity soft errors through unprompted (explicitly retained trade-off; mitigated by post-purchase undo/returns).
23. **Operational Requirements:** Pure-Python deterministic state check (`0.006 ms/action`) inside `ACRA-C09`.
24. **Deployment Architecture:** Hosted in `ACRA-C09` Adaptive Human Approval & Oversight Service (`TB-03`).
25. **Monitoring Requirements:** Exports `IMDA MGF v1.5` human override rates, approval response latencies, and session prompt histograms to `ACRA-C15`.
26. **Human Intervention Requirements:** Is itself the primary meaningful human oversight gate (`HITL`/`HOTL`/`HIC`).
27. **Limitations:** Attention-decay slope is a computational calibration parameter (`DEC-005`) requiring empirical validation under `ETHICS_STUDY_PROTOCOL.md`.
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M05_results.json`
