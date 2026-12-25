# Model Implementation Brief  -  M23: Consumer Vulnerability and Accessibility Risk (Strictly Deterministic  -  DEC-017)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M23`  -  Consumer Vulnerability and Accessibility Risk (Strictly Deterministic  -  DEC-017)
2. **Research Question Mapping:** RQ18
3. **Business Problem:** Assign transparent, non-discriminatory protective guardrails (lower default autonomous caps, mandatory irrevocable-rail HITL, `WCAG 2.2 AA`/low-bandwidth UIs, non-smartphone SCA fallback, essential reserves) for vulnerable and accessibility-constrained consumers.
4. **Stakeholder Objectives:** Consumers: financial safety & inclusive access (`EU EAA 2019/882`, `EU PSR`, `World Bank Global Findex 2025`); Regulators: zero opaque ML profiling.
5. **Existing Approaches:** Uniform high-cap desktop-only defaults (exposing vulnerable/mobile-first users to irreversible loss and inaccessible flows); opaque ML vulnerability scores (risking unlawful profiling).
6. **Research Evidence:** `EV-0076` (EU EAA 2019/882), `EV-0077` (Global Findex 2025: 44% emergency-fund vulnerability), `DEC-017`.
7. **Mathematical Formulation:** Deterministic predicate rule set (`ml_used = False`): assign `ENHANCED_M23` iff $\text{vuln\_flag} \vee \text{lit}=\text{LOW} \vee \text{acc}\neq\text{STANDARD}$; enforce `require_irreversible_rail_hitl = True` for all `ENHANCED_M23` or non-card rail users (`MOBILE_MONEY`, `UPI_AUTOPAY`, `INSTANT_A2A_ISO20022`, `OPEN_BANKING_VRP`).
8. **Assumptions:** Vulnerability/accessibility indicators are user-declared or transparently derived from explicit accessibility/rail preferences (never covert demographic inference).
9. **Variables and Parameters:** Safe cap `3,500` minor units (`ENHANCED_M23`) vs `12,000` (`STANDARD`), essential budget reserve `45%`, UI accessibility modality.
10. **Constraints:** **`ml_used = False` strictly enforced (`DEC-017`); users retain HIC sovereignty to adjust personal caps via authenticated settings.**
11. **Feature Definitions:** User-declared vulnerability tier, digital literacy band, accessibility profile, preferred payment rail.
12. **Data Requirements:** All `350` synthetic consumers from `medium` `seed=42` ecosystem across all `11` jurisdictions (`180` vulnerable, `121` accessibility-constrained).
13. **Baseline Methods:** Uniform desktop/high-cap defaults (`uniform_defaults_baseline`).
14. **Candidate Algorithms:** Deterministic Vulnerability & Accessibility Guardrail Engine (`DeterministicVulnerabilityGuardrailEngine`).
15. **Model Selection Rationale & Verified Results:** **Deterministic `M23` Engine verified (`ml_used = False`):** Eliminates exposure of vulnerable consumers to high autonomous caps (`180` -> **`0`**), eliminates unprotected irrevocable-rail users (`224` -> **`0`**), raises accessibility-modality match rate from `0.0%` to **`100.0%`** (`121/121`), and activates non-smartphone SCA fallback for `137` consumers (`0.51 ms` total).
16. **Training and Validation Methodology:** 350-consumer cross-jurisdictional audit (`JUR-01`–`JUR-11`) verifying 100% protection coverage.
17. **Evaluation Metrics:** Vulnerable high-cap exposure (`0`), unprotected irrevocable-rail users (`0`), accessibility match rate (`1.0000`), non-smartphone SCA count, latency (`0.51 ms`).
18. **Fairness Considerations:** Directly operationalises `H-ETH-06` and `EU EAA` / `UK PSR` vulnerable-consumer protections.
19. **Security Implications:** Prevents irreversible instant-A2A/mobile-money scam drain on vulnerable accounts (`AIF-07`, `AIF-10`).
20. **Privacy Considerations:** Zero covert profiling; uses explicit user-consented accessibility settings (`PBD-02`).
21. **Explainability:** 100% transparent `deterministic_reasons` list visible to the consumer.
22. **Failure Modes:** Slightly higher confirmation friction on medium purchases for `ENHANCED_M23` users (mitigated by user-controlled HIC override).
23. **Operational Requirements:** Pure deterministic rule evaluation (`<0.002 ms/user`) inside `ACRA-C09`.
24. **Deployment Architecture:** Embedded in `ACRA-C09` Approval Service & `ACRA-C01` Consumer Clients.
25. **Monitoring Requirements:** Audit `WCAG 2.2 AA` conformance and dispute/harm incidence across `ENHANCED_M23` vs `STANDARD` cohorts.
26. **Human Intervention Requirements:** Consumers retain full HIC control over personal caps and accessibility modes.
27. **Limitations:** Protective caps rely on self-declared or rail-inferred vulnerability signals; undisclosed vulnerability still protected by base `M04`/`M05` bounds.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M23_results.json`
