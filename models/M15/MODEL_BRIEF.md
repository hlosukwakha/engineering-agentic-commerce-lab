# Model Implementation Brief  -  M15: Evidence-Based Dispute Assistance (ADEF Verifier  -  Advisory Only)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M15`  -  Evidence-Based Dispute Assistance (ADEF Verifier  -  Advisory Only)
2. **Research Question Mapping:** RQ07, RQ09
3. **Business Problem:** Automatically verify cryptographic hash-chain integrity, `offer_hash` alignment, non-CoT compliance, and artifact completeness (`S21`) of `ADEF` bundles to prepare trustworthy dossiers for human adjudicators.
4. **Stakeholder Objectives:** Consumers: protect statutory burden of proof when evidence is missing (`DSP-17`); Merchants/PSPs: fast verifiable rebuttal of friendly fraud (`Visa CE 3.0` replacement); Regulators: tamper-evident auditability (`P5.8`).
5. **Existing Approaches:** Payment-receipt-only checklists (blind to order-field drift `You et al. 2026` and hash tampering); card-centric partner-gated schemes.
6. **Research Evidence:** `EV-0033` (You et al. 2026), `EV-0067` (Visa CE 3.0), `disputes/ADEF_SPECIFICATION.md`.
7. **Mathematical Formulation:** Deterministic verification tuple $V(B) = \bigl(\text{missing}(B),\, h(B) \neq \text{SHA256}(\text{prev}\|o\|\text{off}\|p),\, \text{off}_{\text{appr}} \neq \text{off}_{\text{exec}},\, \text{cot}(B)\bigr)$. Any violation routes bundle with explicit consumer-favouring advisory recommendation to a human adjudicator.
8. **Assumptions:** `ADEF` hash chains are sealed by `ACRA-C14` enclave signing keys at transaction commit.
9. **Variables and Parameters:** 5 mandatory core fields (`intent_sha256`, `mandate_sha256`, `offer_hash`, `psp_receipt_ref`, `policy_version`) + conditional `pod_sha256`.
10. **Constraints:** **Strictly advisory (`binding_adjudication_permitted = False`, `human_adjudicator_required = True`); zero private CoT permitted.**
11. **Feature Definitions:** Canonical `ADEF` bundle hashes, `approved_offer_hash` vs `offer_hash`, `pod_sha256`, `store_private_cot` flag.
12. **Data Requirements:** 200 seeded synthetic `ADEF` bundles (`94` defective across `S21` missing PoD, `THR-24` hash tampering, `S27` offer drift, and private-CoT violations; `seed=42`).
13. **Baseline Methods:** Payment-only checklist (`simple_checklist_baseline`) verifying only `order_id` and `psp_receipt_ref`.
14. **Candidate Algorithms:** Deterministic `ADEF` Verifier (`ADEFDisputeAssistant`).
15. **Model Selection Rationale & Verified Results:** **Deterministic `ADEF` Verifier selected:** Achieved **`100.0%` defect-detection recall** (`94/94`: `18` tampered hashes, `31` offer-hash drifts, `40` `S21` gaps, `5` private-CoT violations) in `0.64 ms`, compared to **`0.0%` recall** for the payment-only checklist.
16. **Training and Validation Methodology:** 200-bundle fault-injection benchmark verifying every defect class and governance invariant.
17. **Evaluation Metrics:** Defect detection recall (`1.0000`), per-class catch counts, latency (`0.62 ms`), human routing (`100%`).
18. **Fairness Considerations:** Enforces statutory consumer-favouring presumption whenever merchant/PSP fails to produce verifiable `ADEF` proof (`DSP-17`).
19. **Security Implications:** Directly detects `THR-24` evidence tampering and `THR-13` transaction manipulation.
20. **Privacy Considerations:** Flags and rejects any bundle violating `store_private_cot = False` (`PBD-05`).
21. **Explainability:** Enumerates exact `missing_artifacts`, hash-mismatch flags, and `offer_drift_detected` booleans.
22. **Failure Modes:** Cannot verify physical contents inside a sealed delivered parcel (must remain human-adjudicated).
23. **Operational Requirements:** Pure deterministic SHA-256 verification (`<0.01 ms/bundle`) in `ACRA-C14`.
24. **Deployment Architecture:** Core verification step inside `ACRA-C14` Dispute Service (`TB-03`).
25. **Monitoring Requirements:** Critical security alert on any `tampering_detected` or `private_cot_violation` event.
26. **Human Intervention Requirements:** Outputs structured dossier exclusively to human adjudicators (`H-ETH-02`).
27. **Limitations:** Requires upstream `ACRA-C10`/`C12`/`C13` participation; legacy merchants without signed quotes trigger `S21` gaps.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M15_results.json`
