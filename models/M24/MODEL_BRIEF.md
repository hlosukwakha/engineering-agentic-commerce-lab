# Model Implementation Brief  -  M24: Privacy Exposure and Data Minimisation Gateway (Strictly Deterministic  -  DEC-017)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M24`  -  Privacy Exposure and Data Minimisation Gateway (Strictly Deterministic  -  DEC-017)
2. **Research Question Mapping:** RQ08
3. **Business Problem:** Deterministically redact raw payment credentials (`PAN`, `CVV`, `PIN`, `IBAN`) and unconsented direct PII before outbound LLM/merchant prompts leave `TB-03`, directly mitigating `You et al. (2026)` buyer data-leakage findings.
4. **Stakeholder Objectives:** Consumers: zero credential/PII leakage to external AI APIs; Organisations: `GDPR Art. 25` & `PCI-DSS` scope isolation (`H-ETH-04`).
5. **Existing Approaches:** Unredacted context pass-through to hosted LLM APIs (causing direct PAN/PII exposure).
6. **Research Evidence:** `EV-0033` (You et al. 2026 unnecessary personal data disclosure), `EV-0060` (GDPR Art. 25), `DEC-017`, `PBD-01`–`PBD-04`.
7. **Mathematical Formulation:** Weighted Field-Sensitivity Exposure Score $E(p) = \frac{\sum_{f \in \mathcal{D}(p)} w_f}{\sum_{f \in \mathcal{F}} w_f} \in [0, 1]$ with $w_{\text{PAN}}=w_{\text{CVV}}=1.0$, $w_{\text{IBAN}}=0.9$; deterministic proxy strips all sensitive keys and applies compiled regex scrubbing on free text, substituting `pm_ref_*` surrogates (`ml_used = False`).
8. **Assumptions:** All outbound external LLM calls route mandatorily through `ACRA-C03` (`ADR-007`).
9. **Variables and Parameters:** 10 sensitivity-weighted field classes, 5 compiled credential/PII regex patterns, `consent_personalisation` toggle.
10. **Constraints:** **`ml_used = False`; `0` raw PAN/CVV/PIN/IBAN leaks and `0` direct PII leaks permitted (`H-ETH-04`).**
11. **Feature Definitions:** Typed payload fields + free-text query strings.
12. **Data Requirements:** 300 adversarial/realistic checkout payloads embedding raw PANs, CVVs, IBANs, full names, street addresses, emails, and phones in both structured fields and free-text prompts (`seed=42`).
13. **Baseline Methods:** Unredacted full-context pass-through (`score_payload_exposure` pre-gateway).
14. **Candidate Algorithms:** Deterministic Context Redaction & Surrogate Tokenisation Gateway (`DeterministicPrivacyRedactionGateway`).
15. **Model Selection Rationale & Verified Results:** **Deterministic `M24` Gateway verified (`ml_used = False`):** Eliminates **`100.0%` of raw payment credential leaks (`300` -> `0`)** and **`100.0%` of direct PII leaks (`300` -> `0`)**, slashing mean Field-Sensitivity Exposure Score by **`96.91%`** (`0.7904` -> **`0.0244`**) at **`0.0619 ms/payload`**.
16. **Training and Validation Methodology:** 300-payload adversarial leakage test suite verifying 0 raw credential and 0 direct PII escapes.
17. **Evaluation Metrics:** Mean exposure score, exposure reduction %, raw credential leaks (`0`), direct PII leaks (`0`), latency (`0.06 ms/payload`).
18. **Fairness Considerations:** Uniform privacy protection across all consumers and jurisdictions (`JUR-01`–`JUR-11`).
19. **Security Implications:** Directly enforces `H-ETH-04`, `PBD-01`, `PBD-02`, and mitigates `THR-05` & `THR-14`.
20. **Privacy Considerations:** Enforces `GDPR Art. 25` data minimisation and `REG-23` cross-border redaction before offshore LLM hops.
21. **Explainability:** Returns explicit `stripped_fields` and pre/post exposure scores for audit logs.
22. **Failure Modes:** Regex free-text scrubbing cannot catch deliberately steganographic/encoded covert channels (`THR-14` residual risk).
23. **Operational Requirements:** Ultra-fast deterministic proxy (`0.06 ms/payload`) in `ACRA-C03`.
24. **Deployment Architecture:** Mandatory inline egress proxy `ACRA-C03` (`TB-03`) fronting `ACRA-C02`/`C04`.
25. **Monitoring Requirements:** Fatal CI & runtime alert on any detected PAN/IBAN pattern leaving `TB-03`.
26. **Human Intervention Requirements:** DPO audits `M24` exposure telemetry and reviews `consent_personalisation` policies.
27. **Limitations:** Focuses on standard structured fields and common international credential/PII formats; national ID regex extensions are jurisdiction-configurable.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M24_results.json`
