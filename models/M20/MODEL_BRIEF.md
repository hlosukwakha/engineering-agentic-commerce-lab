# Model Implementation Brief  -  M20: Ecosystem Maturity and Readiness (ACMM)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M20`  -  Ecosystem Maturity and Readiness (ACMM)
2. **Research Question Mapping:** RQ02, RQ16
3. **Business Problem:** Assess whether an organisation is genuinely ready to deploy autonomous (`L3`/`L4`) agentic commerce safely, preventing premature deployment by firms with flashy UIs/LLMs that lack deterministic enclaves, ADEF, or accessibility.
4. **Stakeholder Objectives:** Engineering leaders & regulators: objective, hard-gated readiness criteria (`ACMM-L0`–`L5`).
5. **Existing Approaches:** Unweighted self-assessment checklists allowing strong marketing/API scores to mask missing security/compliance fundamentals.
6. **Research Evidence:** `EV-0098` (Singapore IMDA MGF v1.5 / MAS Oct 2026), `EV-0070` (EU DORA), `ACRA_SPECIFICATION.md`.
7. **Mathematical Formulation:** Weighted score $S = \sum_{d=1}^{10} w_d s_d$ ($s_d \in [0, 5]$) with 5 hard blocking gates $\mathcal{B}$ (`enclave >= 4.0`, `adef >= 3.5`, `privacy >= 3.5`, `accessibility >= 3.0`, `dora >= 3.0`). If any gate fails, maturity is hard-capped at `ACMM-L2` (`autonomous_l3_l4_authorised = False`).
8. **Assumptions:** Dimension scores are substantiated by verifiable automated tests/audits rather than unverified self-attestation.
9. **Variables and Parameters:** 10 weighted dimensions ($\sum w_d = 1$), 5 mandatory blocking minimums.
10. **Constraints:** Zero bypass of blocking gates for `ACMM-L3+` autonomous authorisation.
11. **Feature Definitions:** 10 organisational capability scores (`0.0–5.0`).
12. **Data Requirements:** 3 archetypal organisational profiles (`ORG_A_UNSAFE_FAST_MOVER`, `ORG_B_SUPERVISED_L2_ENTERPRISE`, `ORG_C_ACRA_REFERENCE_TARGET`).
13. **Baseline Methods:** Unweighted arithmetic average checklist (`unweighted_checklist_baseline`).
14. **Candidate Algorithms:** Hard-Gated 10-Dimension `ACMM` Assessor (`ACMMMaturityAssessor`).
15. **Model Selection Rationale & Verified Results:** **Hard-Gated `ACMM` selected:** Unweighted checklist dangerously misclassified `ORG_A_UNSAFE_FAST_MOVER` as `ACMM-L3` (`3.15`) and `ORG_B` as `ACMM-L4` (`3.50`). `ACMMMaturityAssessor` caught `3` failed blocking gates on `ORG_A` and `1` failed gate (`ADEF`) on `ORG_B`, capping both at **`ACMM-L2` (`autonomous_l3_l4_authorised = False`)**, while clearing `ORG_C_ACRA_REFERENCE_TARGET` at **`ACMM-L5` (`4.563`, `0` failed gates)**.
16. **Training and Validation Methodology:** 3-profile comparative audit verifying blocking-gate enforcement.
17. **Evaluation Metrics:** Weighted score, assigned maturity level, `autonomous_l3_l4_authorised`, failed blocking gates list, latency (`0.03 ms`).
18. **Fairness Considerations:** Accessibility & vulnerability (`M23`) is a mandatory blocking gate (`>= 3.0`) for autonomous deployment.
19. **Security Implications:** Deterministic authority enclave (`>= 4.0`) and `DORA` fail-closed resilience (`>= 3.0`) are blocking gates.
20. **Privacy Considerations:** Privacy minimisation & 4-way consent (`>= 3.5`) is a blocking gate.
21. **Explainability:** Outputs exact list of failed blocking gates with actionable remediation targets.
22. **Failure Modes:** Subjective scoring inflation if scores are not tied to automated CI/Stage-08 test outputs (`LAB-23`).
23. **Operational Requirements:** Instantaneous deterministic scoring (`0.03 ms`).
24. **Deployment Architecture:** Governance audit tool used in `CH44` and `LAB-23`.
25. **Monitoring Requirements:** Re-assess maturity prior to any autonomy-level expansion (`L2 -> L3 -> L4`).
26. **Human Intervention Requirements:** Independent QA / Risk Committee verifies evidence backing each dimension score.
27. **Limitations:** Rubric weights reflect EU/EEA-anchored engineering risk priorities; regional regulatory nuances require legal review (`ISS-007`).
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M20_results.json`
