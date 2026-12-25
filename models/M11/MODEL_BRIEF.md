# Model Implementation Brief  -  M11: Consumer Trust Calibration

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M11`  -  Consumer Trust Calibration
2. **Research Question Mapping:** RQ04, RQ10
3. **Business Problem:** Quantify and optimise alignment between consumer reliance and true agent reliability across routine and uncertain tasks - minimising both misuse (following agent errors) and post-error algorithm aversion (disuse).
4. **Stakeholder Objectives:** Consumers: calibrated reliance and lower purchase regret; Platforms: sustained trustworthy adoption after inevitable occasional agent errors.
5. **Existing Approaches:** Static confidence displays or opaque 'AI-powered' badges lacking calibrated uncertainty or undo recourse.
6. **Research Evidence:** `EV-0018` (Lee & See 2004 trust calibration), `EV-0021` (Dietvorst et al. 2015 algorithm aversion), `EV-0024` (Balaskas 2026 trust & regret).
7. **Mathematical Formulation:** Dynamic trust state $T_{t+1} = T_t + \alpha_+(1-T_t)$ on correct execution and $T_{t+1} = T_t(1 - \alpha_-)$ on error ($\alpha_-^{\text{unexplained}} = 0.32 > \alpha_-^{\text{calibrated+undo}} = 0.14$). Reliance probability $p_{\text{rely},t} = 0.55\,T_t + 0.45\,c_{\text{disp},t}$ (calibrated) vs $0.75\,T_t + 0.25\,(0.92)$ (static overconfident). Evaluate appropriate reliance, misuse, disuse, and Brier score.
8. **Assumptions:** **Strictly synthetic persona model (`DEC-005`)**: behavioural update parameters represent stylised theoretical dynamics from Lee & See (2004) and Dietvorst et al. (2015), NOT empirical human trial measurements.
9. **Variables and Parameters:** $T_0 = 0.72$, $lpha_+ = 0.06$, $lpha_- \in \{0.32, 0.14\}$, reliance threshold `0.55`.
10. **Constraints:** MUST carry `synthetic_only_caveat_dec005 = True`; human validation requires IRB approval under `ETHICS_STUDY_PROTOCOL.md`.
11. **Feature Definitions:** True agent task reliability, displayed calibrated confidence cue, observable outcome feedback, undo availability.
12. **Data Requirements:** 150 synthetic consumer personas × 25 sequential tasks (`3,750` trials, `seed=42`) mixing high-reliability routine tasks (`0.91`) and low-reliability uncertain tasks (`0.35`).
13. **Baseline Methods:** Static overconfident display (`calibrated_display = False`, constant `0.92` confidence without uncertainty cues).
14. **Candidate Algorithms:** Calibrated Uncertainty + Observable Rationale Display (`calibrated_display = True`).
15. **Model Selection Rationale & Verified Results:** **Calibrated Uncertainty Display selected (Synthetic Simulation):** Raises appropriate reliance from `55.81%` (`95% CI [0.5276, 0.5883]`) to **`83.07%`** (`95% CI [0.8203, 0.8388]`), lowers reliance Brier from `0.2210` to **`0.1384`**, reduces misuse (`13.81%` -> `11.63%`), and dramatically attenuates post-error disuse (`30.37%` -> **`5.31%`**; post-error reliance `52.14%` -> **`81.48%`**).
16. **Training and Validation Methodology:** 150-persona × 25-trial seeded trajectory benchmark with 300-resample bootstrap 95% CIs.
17. **Evaluation Metrics:** Appropriate reliance rate, misuse rate, disuse rate, reliance Brier score, post-error reliance rate, runtime (`9.7 ms`).
18. **Fairness Considerations:** Plain-language uncertainty cues (`Why this could be wrong`) prevent over-trust among low-digital-literacy users (`M23`).
19. **Security Implications:** Prevents prompt-injected overconfident recommendations from bypassing human scrutiny (`AIF-04`).
20. **Privacy Considerations:** Tracks aggregate reliance telemetry without storing sensitive personal profiles (`PBD-03`).
21. **Explainability:** Explicitly surfaces calibrated confidence badges and verified vs unverified attribute flags (`OVERSIGHT_FRAMEWORK.md`).
22. **Failure Modes:** Miscalibrated upstream confidence estimates (`M01`/`M02`/`M07`) mislead consumers even with calibrated UIs.
23. **Operational Requirements:** Lightweight state update (`<0.01 ms/trial`) feeding `ACRA-C09`.
24. **Deployment Architecture:** Integrated with `ACRA-C09` Approval Service and `ACRA-C01` Consumer Clients.
25. **Monitoring Requirements:** Track override rates on low-confidence vs high-confidence prompts (`IMDA MGF v1.5`).
26. **Human Intervention Requirements:** Calibrates human vigilance on `L2`/`L3` approvals without substituting for hard deterministic `M04` bounds.
27. **Limitations:** Stylised computational persona parameters (`DEC-005`); empirical human parameter estimation awaits IRB-approved study execution.
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M11_results.json`
