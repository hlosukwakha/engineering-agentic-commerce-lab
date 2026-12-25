# Model Implementation Brief  -  M14: Dispute Classification (Strictly Advisory  -  H-ETH-02)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M14`  -  Dispute Classification (Strictly Advisory  -  H-ETH-02)
2. **Research Question Mapping:** RQ07, RQ09
3. **Business Problem:** Triage incoming consumer and merchant dispute claims into the 17-category conventional and agentic dispute taxonomy (`DSP-01`–`DSP-17`) to route evidence collection and human specialist queues without ever performing unilateral binding adjudication.
4. **Stakeholder Objectives:** Consumers: accurate routing to the right statutory remedy; Merchants/PSPs: faster dispute intake; Regulators: strict `GDPR Art. 22` / `H-ETH-02` compliance.
5. **Existing Approaches:** Card-scheme reason-code lookup tables (blind to agentic error/mandate-violation classes); unguarded LLM classifiers risking automated denial.
6. **Research Evidence:** `EV-0067` (Visa CE 3.0 gaps), `EV-0057` (PSD2/PSR burden of proof), `disputes/dispute_taxonomy.csv`.
7. **Mathematical Formulation:** Multi-class L2-regularised linear classifier over TF-IDF unigrams/bigrams $P(y=c \mid x) = \text{softmax}(\mathbf{W}\phi(x) + \mathbf{b})_c$ across $c \in \{\text{DSP-01},\dots,\text{DSP-17}\}$, wrapped by deterministic overrides forcing `DSP-17` on `S21` evidence gaps and `DSP-02` on `M04` mandate breaches; always emits `binding_adjudication_permitted = False`.
8. **Assumptions:** Deterministic `ADEF` gap (`S21`) and `M04` violation flags are passed alongside claim text.
9. **Variables and Parameters:** TF-IDF `(1, 2)` n-grams (`max_features=1200`), `LogisticRegression(C=2.0, class_weight='balanced')`, deterministic override flag.
10. **Constraints:** **`binding_adjudication_permitted = False` and `human_adjudicator_required = True` on 100% of outputs (`H-ETH-02`).**
11. **Feature Definitions:** Redacted claim text + deterministic `evidence_gap` and `mandate_breach` flags.
12. **Data Requirements:** 408 stratified synthetic claims (`24` per class across all `17` dispute types, 70/30 split `272` train / `136` test, `seed=42`).
13. **Baseline Methods:** Deterministic keyword/flag rule tree (`deterministic_rule_tree_baseline`).
14. **Candidate Algorithms:** TF-IDF + L2 Linear Advisory Classifier with deterministic overrides (`DisputeAdvisoryClassifier`) + ablation without overrides.
15. **Model Selection Rationale & Verified Results:** TF-IDF Linear Classifier with deterministic overrides achieved **`1.0000` Macro-F1** and **`1.0000` Top-3 accuracy** (vs `0.8293` Macro-F1 / `0.8162` accuracy for the keyword rule tree) while maintaining `binding_adjudication_permitted = False` and `100%` human-adjudicator routing. Honest caveat: templated synthetic text inflates Macro-F1 relative to noisy multilingual real-world disputes.
16. **Training and Validation Methodology:** Stratified 70/30 train/test split across all 17 classes with override ablation and governance flag assertions.
17. **Evaluation Metrics:** Accuracy, Macro-F1, Top-3 advisory accuracy, binding-adjudication violation count (`0`), latency (`149 ms` fit+score).
18. **Fairness Considerations:** Balanced class weights prevent rare dispute classes (`DSP-15`, `DSP-17`) from being drowned out by frequent non-delivery claims.
19. **Security Implications:** Deterministic overrides prevent adversarial phrasing in claim text from hiding `S21` evidence gaps or `M04` mandate breaches.
20. **Privacy Considerations:** Runs on `M24`-redacted dispute descriptions only (zero PANs or private CoT).
21. **Explainability:** Returns top-3 ranked advisory classes with probabilities and explicit deterministic override tags.
22. **Failure Modes:** Out-of-vocabulary multilingual complaints require human intake fallback.
23. **Operational Requirements:** Fast linear inference (`<1 ms/claim` post-fit) inside `ACRA-C14`.
24. **Deployment Architecture:** Advisory intake service inside `ACRA-C14` (`TB-03`) feeding human adjudicator queues.
25. **Monitoring Requirements:** Track human adjudicator reclassification rate (`advisory_agreement_rate`) per dispute type.
26. **Human Intervention Requirements:** 100% of contested decisions require named human adjudicator sign-off (`CF22`, `H-ETH-02`).
27. **Limitations:** Evaluated on templated English synthetic narratives; real deployment requires multi-language human-labelled corpora.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M14_results.json`
