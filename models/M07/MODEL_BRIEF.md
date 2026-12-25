# Model Implementation Brief  -  M07: Agent Transaction Risk

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M07`  -  Agent Transaction Risk
2. **Research Question Mapping:** RQ05, RQ12
3. **Business Problem:** Estimate pre-authorisation transaction fraud probability under strong class imbalance (~3%) and 28-day distribution drift to inform PSP step-up (`AIF-02`) and fraud blocks while limiting false declines.
4. **Stakeholder Objectives:** PSPs/Issuers: minimise fraud loss bps and false declines (`M18`); Consumers: avoid unauthorised charges and spurious declines.
5. **Existing Approaches:** Static velocity/rule fraud engines, calibrated logistic regression, monotonic gradient-boosted decision trees.
6. **Research Evidence:** `EV-0028` (adversarial agent market fraud), `EV-0037` (3DS risk-based auth), `EV-0067` (VAMP fraud-ratio exposure).
7. **Mathematical Formulation:** Calibrated probability estimator $\hat{p}_{\text{fraud}} = \sigma(f_\theta(\mathbf{x}_{\text{pre}})) \in [0, 1]$ over strictly pre-authorisation features $\mathbf{x}_{\text{pre}} \in \mathbb{R}^{10}$, trained on temporal window $t \in [0, 55]$ and evaluated on drift window $t \in [56, 84]$.
8. **Assumptions:** Training uses ONLY resolved labels (`confirmed_fraud_label IS NOT NULL`) strictly preceding the temporal cut-off (`max_train_day = 55 < min_test_day = 56`); zero post-outcome leakage.
9. **Variables and Parameters:** 10 pre-authorisation features (`log_total_minor`, `is_cross_border`, `merchant_trust_m03`, `merchant_crypto_verified`, `is_prompt_injection_signal`, `is_high_autonomy_l3_l4`, `is_hedonic`, `is_irreversible_rail`, `is_vulnerable_consumer`, `approval_prompts_shown`).
10. **Constraints:** Zero post-outcome features (disputes, refunds, reconciliation, fulfilment); cannot override deterministic sanctions/DCM denials (`M04`).
11. **Feature Definitions:** See 10 pre-authorisation features above (`models/M07/model.py:FEATURE_NAMES`).
12. **Data Requirements:** `medium` `seed=42` labelled sessions: train `days 0–55` (`N=797`, `23` fraud positives, `2.89%`), drift test `days 56–84` (`N=288`, `9` fraud positives, `3.13%`).
13. **Baseline Methods:** Deterministic heuristic fraud rules (`rule_based_risk_baseline`).
14. **Candidate Algorithms:** Sigmoid-calibrated L2 Logistic Regression (`CalibratedLogisticRiskModel`) vs Monotonic `HistGradientBoostingClassifier` (`MonotonicGBDTRiskModel`), plus ablation dropping `M03` merchant trust.
15. **Model Selection Rationale & Verified Results:** **Honest nuanced result retained (Section 13.3):** Under small-sample imbalance (`9` drift positives), Monotonic GBDT achieved the highest ROC-AUC (`0.7519`) and lowest FDR@70% recall (`0.4373` vs `0.6523` LR and `1.000` coarse rules), **but** suffered worse probability calibration (Brier `0.0690`, ECE `0.1350`) and lower PR-AUC (`0.1384`) than Calibrated Logistic (Brier **`0.0288`**, ECE **`0.0113`**, PR-AUC `0.1634`) and Rules (PR-AUC `0.1868`). Crucially, **ablation removing `M03` merchant trust collapsed Logistic ROC-AUC from `0.6420` to `0.5106`** (and PR-AUC to `0.0579`). Recommended deployment: **Hybrid Rule + Calibrated Logistic** at small data scale, upgrading to calibrated Monotonic GBDT only once positive fraud labels exceed `>=500`.
16. **Training and Validation Methodology:** Strict temporal train/test split (`strict_zero_temporal_leakage = True`), drift evaluation, and `M03` feature ablation.
17. **Evaluation Metrics:** ROC-AUC, PR-AUC, Brier score, ECE, False Decline Rate @ 70% recall, inference latency.
18. **Fairness Considerations:** Audit false-decline parity across `is_vulnerable_consumer` and emerging-market rails (`M23`, `REG-14`) before setting hard block thresholds.
19. **Security Implications:** Adversarial monotonicity constraints prevent fraudsters from lowering scores by inflating ticket size or triggering prompt-injection flags.
20. **Privacy Considerations:** Uses strictly pre-redacted transaction signals; zero raw PANs or demographic protected attributes.
21. **Explainability:** Linear log-odds coefficients (Logistic) or monotonic feature contributions surfaced to fraud analysts (`CF16`).
22. **Failure Modes:** Delayed chargeback labels (`~45%` NULL in final 20 days) create label-lag drift requiring continuous recalibration.
23. **Operational Requirements:** Logistic scores 288 rows in `46 ms` (including fit) / `<0.2 ms` per single live transaction.
24. **Deployment Architecture:** Hosted inside `ACRA-C08` (TB-03) feeding `ACRA-C09` (`AIF-02`) and `M06` routing.
25. **Monitoring Requirements:** Track rolling PR-AUC, ECE, false-decline rate, and score-distribution PSI drift.
26. **Human Intervention Requirements:** Moderate risk triggers `AIF-02` step-up approval; high-risk manual review queues remain human-staffed.
27. **Limitations:** Small positive count (`9` drift positives in `medium`) makes PR-AUC estimates noisy; `large` config benchmarks scheduled in Session 0018.
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M07_results.json`
