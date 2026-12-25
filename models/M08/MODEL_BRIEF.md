# Model Implementation Brief  -  M08: Agent Behaviour Anomaly Detection

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M08`  -  Agent Behaviour Anomaly Detection
2. **Research Question Mapping:** RQ05, RQ15
3. **Business Problem:** Detect subtle prompt-injected tool loops, policy-probing bursts, and runaway agent sessions (`THR-01`, `THR-03`, `THR-07`, `THR-22`, `S13`) in real time to trigger fail-closed `AIF-09` suspension.
4. **Stakeholder Objectives:** Consumers/Merchants/PSPs: rapid containment of hijacked agents before blast radius expands; minimal false alarms interrupting legitimate shopping.
5. **Existing Approaches:** Static tool-count z-scores & allowlists (miss in-vocabulary prompt-injected sequence reorderings).
6. **Research Evidence:** `EV-0026` (Greshake et al. 2023 indirect prompt injection), `EV-0027` (Debenedetti et al. 2024 AgentDojo), `EV-0041` (OWASP LLM01/LLM06).
7. **Mathematical Formulation:** Trained strictly on clean normal sessions ($\mathcal{D}_{\text{clean}}$, zero anomaly leakage). Compute smoothed first-order Markov negative log-likelihood $\text{NLL}(s) = -\frac{1}{|s|-1}\sum_t \log \hat{P}(a_{t+1}\mid a_t)$ (normalised via sigmoid $p_M$) and `IsolationForest` inverted decision score $p_{\text{IF}}$ over 6 numeric session features; combine $p_{\text{anom}} = 0.55\,p_M + 0.45\,p_{\text{IF}}$, overridden to $\ge 0.96$ on any disallowed tool probe.
8. **Assumptions:** All agent tool calls pass through `ACRA-C02`/`C11` instrumented with `OpenTelemetry` (`ACRA-C15`).
9. **Variables and Parameters:** Laplace smoothing `0.5`, `IsolationForest(n_estimators=100, contamination=0.04)`, fusion weights `(0.55, 0.45)`, suspension threshold `0.55`.
10. **Constraints:** Zero anomaly labels used during training (`zero_anomaly_leakage_in_train = True`); detection triggers reversible `SUSPENDED` status (`AIF-09`), not silent money movement.
11. **Feature Definitions:** Ordered tool-call transition sequence + 6 numeric behavioural features (tool count, policy denials, unique merchants probed, avg inter-call ms, price/DCM-cap ratio, retry count).
12. **Data Requirements:** 500 strictly clean training sessions (`train_clean`) + 400 mixed test sessions (`360` normal, `40` anomalous across subtle injection loops, runaway retries, and forbidden tool probes; `seed=42`).
13. **Baseline Methods:** Statistical z-score on tool count + tool allowlist (`zscore_allowlist_baseline`).
14. **Candidate Algorithms:** Hybrid Markov + IsolationForest (`HybridMarkovIsolationAnomalyDetector`), plus Markov-only and IsolationForest-only ablations.
15. **Model Selection Rationale & Verified Results:** **Hybrid Markov + IsolationForest selected:** Elevates PR-AUC from `0.7440` (baseline) to **`1.0000`** and F1@0.55 from `0.7692` to **`0.9524`**, outperforming both Markov-only (`F1 0.4819`, high `23.89%` false-alarm rate) and IsolationForest-only (`F1 0.9195`, `1.94%` FAR) at only **`1.11%` false-alarm rate**. Honest trade-off: non-zero `1.11%` FAR (vs `0.0%` baseline) necessitates reversible suspend-with-principal-resume rather than permanent lockout.
16. **Training and Validation Methodology:** Unsupervised clean-only fit + mixed anomaly test evaluation + component ablations.
17. **Evaluation Metrics:** ROC-AUC, PR-AUC, F1@0.55, false-alarm rate on normal sessions, total fit+score ms (`208 ms`).
18. **Fairness Considerations:** Monitor false-alarm parity across assistive/screen-reader slower inter-call pacing (`M23`, `REG-18`).
19. **Security Implications:** Primary behavioural tripwire for `THR-01`, `THR-03`, `THR-07`, `THR-22`, consolidating `M22` per `DEC-017`.
20. **Privacy Considerations:** Operates strictly on tool names and numeric session telemetry (zero prompt PII or private CoT).
21. **Explainability:** Flags exact anomalous transition pair or elevated policy-denial/latency feature in `AIF-09` alert.
22. **Failure Modes:** Slow-and-low mimicking attacks staying within normal cadence and sequence still bounded by deterministic `M04` caps.
23. **Operational Requirements:** Sub-millisecond per-session scoring after offline fit (`208 ms` total for 500 fit + 400 score).
24. **Deployment Architecture:** Hosted inside `ACRA-C08` Risk & Anomaly Engine (`TB-03`) wired to `ACRA-C06` `/suspend`.
25. **Monitoring Requirements:** Track false-alarm rate, `AIF-09` manual-resume ratio, and unseen tool-transition drift (`CF27`).
26. **Human Intervention Requirements:** Triggers `AIF-09` HIC suspension requiring explicit principal review/resume.
27. **Limitations:** Synthetic anomaly patterns have clean separation (`1.000` ROC-AUC); real adversarial red-team prompts are noisier and require continual threshold tuning.
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M08_results.json`
