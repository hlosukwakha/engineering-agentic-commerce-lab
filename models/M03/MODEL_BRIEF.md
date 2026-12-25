# Model Implementation Brief  -  M03: Merchant Trust Assessment

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M03`  -  Merchant Trust Assessment
2. **Research Question Mapping:** RQ05
3. **Business Problem:** Estimate merchant counterparty reliability and epistemic uncertainty from verifiable credentials and fulfilment/dispute history to flag fraudulent or novel merchants (`AIF-05`, `S14`).
4. **Stakeholder Objectives:** Consumers: avoid fraudulent/unreliable sellers (`DSP-07`, `DSP-08`); Merchants: fair cold-start onboarding path; PSPs: upstream fraud-risk signal for `M07`.
5. **Existing Approaches:** Static marketplace star ratings (vulnerable to fake reviews), KYB binary checks, Bayesian reputation systems (`Pavlou & Gefen, 2004`).
6. **Research Evidence:** `EV-0007` (institution-based trust), `EV-0028` (Magentic Marketplace fake-credential vulnerability).
7. **Mathematical Formulation:** Conjugate Beta-Binomial update: $\alpha_{\text{post}} = \alpha_0 + n_{\text{delivered}}$, $\beta_{\text{post}} = \beta_0 + 3 n_{\text{dispute}} + n_{\text{delay}} + 4 n_{\text{fraud}}$; $\hat{T} = \frac{\alpha_{\text{post}}}{\alpha_{\text{post}} + \beta_{\text{post}}} \cdot (1 - \gamma \mathbb{I}[\neg \text{crypto\_ok} \vee \text{KYB} \neq \text{VERIFIED}])$, with 95% credible width $W_{95} \approx 3.92\sqrt{\text{Var}(\text{Beta}(\alpha_{\text{post}}, \beta_{\text{post}}))}$.
8. **Assumptions:** Fulfilment, dispute, and fraud feedback events are integrity-verified by `ACRA-C14` (`ADEF`).
9. **Variables and Parameters:** Prior $(lpha_0=3.0, eta_0=1.5)$, unverified penalty $\gamma=0.55$, novel-merchant thresholds ($n < 5$ or $W_{95} > 0.25$).
10. **Constraints:** Unverified KYB/cryptographic credentials can NEVER achieve high trust regardless of past volume.
11. **Feature Definitions:** KYB status, cryptographic verification flag, delivered/delayed/disputed/fraud counts, missing-GTIN rate.
12. **Data Requirements:** `medium` `seed=42` `50` merchants (`92%` reliable, `8%` shady/impersonating) split temporally (`days 0–55` train, `days 56–84` test).
13. **Baseline Methods:** Static rule scorecard (`rule_scorecard_baseline`).
14. **Candidate Algorithms:** Bayesian Beta-Binomial Reputation Model (`BayesianMerchantTrustModel`) vs L2 Logistic Regression (`LogisticMerchantTrustModel`).
15. **Model Selection Rationale & Verified Results:** **Bayesian Beta-Binomial selected** per Section 13 simplicity-first discipline: achieves `0.9701` ROC-AUC and **`0.9972` PR-AUC** (outperforming Logistic ROC-AUC `0.9565` at `28x` lower latency: `0.27 ms` vs `7.36 ms` total) while natively quantifying 95% credible uncertainty (`mean CI width 0.5403`) for `AIF-05`. Honest caveat: Logistic Regression achieves lower Brier (`0.0597` vs `0.0839`) and ECE (`0.1491` vs `0.2212`), so prior hyperparameters $(lpha_0, eta_0)$ should be empirically calibrated as transaction volume scales.
16. **Training and Validation Methodology:** Strict temporal holdout (`days 0–55` vs `56–84`) across ROC-AUC, PR-AUC, Brier, ECE, and inference time.
17. **Evaluation Metrics:** ROC-AUC, PR-AUC, Brier score, ECE, novel-merchant flag count, latency.
18. **Fairness Considerations:** Avoids penalising legitimate new SMBs permanently by routing sparse-history merchants to `AIF-05` HITL approval rather than permanent bans.
19. **Security Implications:** Defeats merchant impersonation (`S14`) and feeds `M07` fraud detection (ablation in `M07` confirms removing `M03` collapses fraud ROC-AUC to `0.51`).
20. **Privacy Considerations:** Uses merchant-level aggregate operational records only (zero consumer PII).
21. **Explainability:** Closed-form conjugate counts + credible interval width directly explainable to consumers and compliance teams.
22. **Failure Modes:** Bust-out fraud (legitimate history followed by sudden defection) requires time-decay weighting and rolling settlement reserves (`CF14`).
23. **Operational Requirements:** Updates in $O(1)$ per order event inside `ACRA-C08`.
24. **Deployment Architecture:** Hosted in `ACRA-C08` (TB-03) serving `ACRA-C02`, `ACRA-C09`, and `M07`.
25. **Monitoring Requirements:** Monitor ECE drift, bust-out detection lag, and SMB vs enterprise trust-score parity.
26. **Human Intervention Requirements:** Triggers `AIF-05` novel-merchant confirmation; compliance officers handle KYB suspension (`CF04`).
27. **Limitations:** Small synthetic merchant count (`N=50`, `4` shady merchants in `medium`) creates wide confidence bounds on ROC-AUC comparisons.
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M03_results.json`
