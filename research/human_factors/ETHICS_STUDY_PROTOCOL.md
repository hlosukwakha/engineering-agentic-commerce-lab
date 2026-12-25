# Empirical Human-Subject Study Protocol (IRB / REC Ready  -  Stage 03, Section 10)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Protocol Version:** `1.0.0-irb-ready`  
**Session:** `0009` (`Stage 03`) | **Date:** `2026-12-24` | **Governance Basis:** `DEC-005` (`APPROVED_BY_OWNER`) & Master Project Directive Section 10.

---

## 1. Mandatory Ethical & Methodological Boundary (Zero Misrepresentation Rule)
1. **No Recruitment Without Prior Ethics Approval:** No human participants may be recruited, screened, or tested under this protocol until formal written approval is obtained from a recognised Institutional Review Board (IRB) or Research Ethics Committee (REC).
2. **Strict Separation Between Simulation (`ACSEE`) and Human Trials:** Per `DEC-005`, unless the Project Owner sponsors an independently approved human-subject trial using this protocol, all `Stage 06`–`08` evaluations executed inside `ACSEE` use **synthetic consumer personas** and MUST ALWAYS be reported strictly as *computational simulation experiments*  -  **never** represented as empirical human-subject findings.

---

## 2. Study Objectives & Hypotheses (Directly Addressing `Balaskas, 2026` Empirical Gaps)
This protocol empirically evaluates how **autonomy level** and **meaningful oversight scaffolding** affect cognitive workload, usability, calibrated reliance, approval fatigue, perceived control, and post-error purchase regret across realistic e-commerce tasks:
- **H1 (Autonomy vs Perceived Control):** Unscaffolded `L3` autonomous checkout reduces perceived control and increases psychological reactance relative to `L2` co-assistant checkout in routine shopping (`Frank & Otterbring, 2024`).
- **H2 (Meaningful Control vs Nominal UI):** Replacing nominal price/item confirmation dialogs with complete `offer_hash` snapshots, calibrated uncertainty cues, and one-tap undo significantly improves **error-detection rate** (catching injected order-field drift per `You et al., 2026`) and **trust calibration** (`Brier/ECE alignment`) without significantly increasing **NASA-TLX** workload.
- **H3 (Approval Fatigue Mitigation):** Adaptive `M05` intervention reduces approval fatigue (higher verification dwell time, lower rubber-stamping rate on injected defects, lower NASA-TLX frustration) compared to static every-step confirmation prompts (`Scenario S24`).
- **H4 (Post-Error Recovery & Regret):** Transparent constraint explanations paired with instant undo/remedy recourse reduce post-error purchase regret and attenuate algorithm aversion (`Dietvorst et al., 2015`) after a controlled agent error.

---

## 3. Experimental Design & Sample Plan
- **Design:** `3 × 2` mixed factorial controlled laboratory/online-sandbox experiment (within-subject task context: *routine utilitarian* vs *time-pressured scarcity* + *1 controlled injected order-field drift / attribute error trial*):
  - **Factor A  -  Autonomy Mode (3 levels):** `L1` (Assistive recommendation only), `L2` (Supervised cart assembly + approval gate), `L3` (Bounded autonomous checkout under participant-authored DCM + undo window).
  - **Factor B  -  Oversight Scaffolding (2 levels):** *Nominal UI* (item name + headline price + single "Approve" button) vs *Meaningful Human Control UI* (complete bound offer snapshot, uncertainty & constraint-match badges, sponsored disclosure, accessible kill-switch, and adaptive `M05` escalation).
- **Target Sample Size (Power Calculation Basis):** `N = 180` adult participants (`30` per between-subject cell; `alpha = 0.05`, `power >= 0.80` for medium effect size `f = 0.25`, with `~15%` attrition buffer -> target recruitment `~210`).
- **Stratified Inclusion & Accessibility Sub-Cohort:** Stratified across age bands (`18–34`, `35–54`, `55+`), digital literacy levels, and an explicitly recruited accessibility/assistive-technology usability sub-cohort (`n >= 24`, screen-reader / keyboard-only users) evaluated separately under `WCAG 2.2 AA` usability protocols.
- **Exclusion Criteria:** Minors (`<18` years), individuals unable to provide independent informed consent, or participants failing baseline attention/comprehension checks (logged transparently without silent dropping).

---

## 4. Validated Measurement Instruments & Behavioural Telemetry

| Construct | Instrument / Behavioural Metric | Primary Validation Source | Administration Point |
| :--- | :--- | :--- | :--- |
| **Cognitive Workload** | **NASA-TLX** (6 subscales: Mental, Physical, Temporal Demand, Performance, Effort, Frustration; weighted & Raw TLX `0–100`) | `Hart & Staveland (1988)`, DOI `10.1016/S0166-4115(08)62386-9` (`SRC-D03-008`) | Immediately post-task block |
| **Global Usability** | **System Usability Scale (SUS)** (10 alternating 5-point Likert items scored `0–100`) | `Brooke (1996)` (`SRC-D03-009`) | Post-session (prior to debrief) |
| **Subjective Trust in Automation** | **Empirically Determined Trust in Automated Systems Scale** (12 items covering trust & distrust subscales, 7-point Likert) | `Jian, Bisantz, & Drury (2000)`, DOI `10.1207/S15327566IJCE0401_04` (`SRC-D03-010`) | Pre-error & post-error waves |
| **Trust Calibration & Appropriate Reliance** | Behavioural *reliance vs agent accuracy* (`correct-advice acceptance` vs `error-following / commission rate`), `Brier/ECE` confidence-accuracy alignment, and verification dwell/inspection rate | `Lee & See (2004)`; `Balaskas (2026)`; `Balaskas et al. (2026)` | Continuous sandbox telemetry |
| **Approval Fatigue & Automation Bias** | Approval response latency (ms), override rate, injected order-field-drift catch rate (`You et al., 2026`), and prompt drop-off rate | `Parasuraman & Manzey (2010)`; `Singapore IMDA MGF v1.5 (2026)` | Continuous sandbox telemetry |
| **Perceived Control, Reactance, Regret & Blame** | Validated multi-item scales for perceived choice/decision autonomy, powerlessness, psychological reactance, counterfactual purchase regret, and 4-party blame allocation (self / agent / merchant / platform) | `Ahmad Husairi & Rossi (2024)`; `Frank & Otterbring (2024)`; `Balaskas (2026)` | Post-task & post-error waves |

---

## 5. Informed Consent, Risk Minimisation, Debriefing & Data Protection Safeguards
1. **Zero Real Financial Stakes or Real Credentials:** All trials execute inside an isolated `ACSEE` sandbox using **virtual study currency / budget tokens** (`e.g., €150` simulated budget) and synthetic merchant catalogues. Participants are strictly prohibited from entering real credit-card numbers, IBANs, passwords, or real home addresses.
2. **Written Plain-Language Informed Consent:** Prior to participation, every volunteer receives an accessible (`WCAG 2.2 AA`) Information Sheet detailing study purpose, tasks, estimated duration (`~35–45 minutes`), fair non-coercive compensation, right to withdraw at any moment without penalty, and data-deletion rights.
3. **Controlled Error & Debriefing Protocol:** Because the protocol includes one controlled agent error/order-field-drift trial to measure calibration and post-error recovery, full transparent debriefing is mandatory immediately upon task completion, explaining the injected error and confirming no real money was spent.
4. **GDPR-Compliant Privacy Safeguards:**
   - **Pseudonymisation at Intake:** Random participant IDs (`P-001`–`P-210`) stored strictly separate from recruitment/payment contact records; contact records purged immediately after compensation disbursement.
   - **Zero External LLM Exposure of Participant Data:** Trials run against deterministic local mock adapters or isolated zero-retention local models; zero participant identifiers or free-text demographics are ever transmitted to external third-party AI APIs.
   - **Retention & Open Science:** Only fully anonymised, k-anonymous tabular outcome datasets (`k >= 10`) are archived for reproducibility under `CC-BY-4.0` (consistent with `DEC-002`).
5. **Pre-Registration & Statistical Integrity:** Hypotheses, exclusion rules, primary endpoints, and analysis scripts will be pre-registered (e.g., OSF) prior to data collection; null and negative findings will be reported alongside positive results (`Section 13.3`).
