# Model Implementation Brief  -  M16: Refund and Exception Management

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0017`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M16`  -  Refund and Exception Management
2. **Research Question Mapping:** RQ09
3. **Business Problem:** Accelerate consumer refunds for objectively verified uncontested triggers (`DSP-06` duplicate debits, confirmed RMAs, `S18` SLA non-delivery) while enforcing `FIN-INV-08` (`sum(refunds) <= net_captured`), AML original-rail locks, and human escalation for contested claims.
4. **Stakeholder Objectives:** Consumers: sub-hour refunds for clear errors & EU CRD 14-day compliance; Merchants/PSPs: lower ops cost & zero over-refund or AML violations.
5. **Existing Approaches:** Manual review-all queues (slow, expensive, breach statutory clocks during surges); unguarded auto-refund scripts risking over-refund or money laundering.
6. **Research Evidence:** `EV-0059` (EU CRD Art. 13 14-day refund deadline), `EV-0069` (AMLR original-rail safeguards), `Scenario S19`.
7. **Mathematical Formulation:** Deterministic predicate gate: auto-approve iff unseen idempotency key $\wedge$ $r > 0 \wedge \sum r \le \text{net\_captured}$ $\wedge$ `original_rail` $\wedge$ $\neg\text{contested}$ $\wedge$ `verified_trigger` $\wedge$ $r \le R_{\max}$ (`10,000` minor units); emit compensating outbound transfer if rail is irrevocable A2A.
8. **Assumptions:** Upstream RMA receipt, duplicate-debit reconciliation, and SLA breach flags are deterministically verified by `ACRA-C10`/`C12`.
9. **Variables and Parameters:** Auto-refund ceiling $R_{\max} = 10,000$ minor units, idempotency set, cumulative per-payment refund ledger.
10. **Constraints:** **`0` over-refunds (`FIN-INV-08`), `0` AML alternative-rail auto-refunds, `0` contested auto-decisions.**
11. **Feature Definitions:** Payment ID, idempotency key, `net_captured_minor`, `refund_minor`, trigger type, contested flag, original-rail flag, rail finality.
12. **Data Requirements:** 250 seeded refund requests (`seed=42`) spanning verified RMAs, duplicate debits, SLA breaches, contested claims, over-refund attacks, AML alternative-rail requests, and duplicate retries.
13. **Baseline Methods:** Manual review-all queue (`manual_review_all_baseline`).
14. **Candidate Algorithms:** Policy-Bounded Deterministic Refund Engine (`PolicyBoundedRefundEngine`).
15. **Model Selection Rationale & Verified Results:** **Policy-Bounded Engine selected:** Automates **`46.0%`** of requests (including `48` compensating instant-A2A payouts), slashes mean resolution time by **`87.0%`** (`98.88h` -> **`12.84h`**), halves mean ops cost (`650` -> **`326` minor units**), blocks `8` duplicate retries, and maintains **`0` over-refunds, `0` AML breaches, and `0` contested auto-decisions**.
16. **Training and Validation Methodology:** 250-request adversarial/operational benchmark verifying every hard financial and AML invariant.
17. **Evaluation Metrics:** Auto-refund rate, resolution hours, ops cost, invariant violations (`0`), duplicates blocked, latency (`0.31 ms` total).
18. **Fairness Considerations:** Ensures rapid compensating refunds on irrevocable emerging-market / A2A rails alongside cards.
19. **Security Implications:** Blocks `FIN-INV-08` over-refund exploitation and duplicate-refund replay attacks.
20. **Privacy Considerations:** Processes structured order/payment IDs only (zero raw account details in logs).
21. **Explainability:** Explicit deterministic reason code (`AUTO_REFUND_ORIGINAL_RAIL`, `ESCALATE_HUMAN_AML_EXCEPTION`, etc.) logged in `ADEF`.
22. **Failure Modes:** High-value legitimate RMAs above `10,000` minor units incur human-review latency (intentional safety cap).
23. **Operational Requirements:** Sub-millisecond deterministic execution (`0.31 ms` for 250 requests) in `ACRA-C10`/`C14`.
24. **Deployment Architecture:** Integrated into `ACRA-C10` Transaction Orchestrator & `ACRA-C14` Dispute Service.
25. **Monitoring Requirements:** Track auto-refund share, EU CRD 14-day SLA adherence, and alternative-rail AML escalation queue depth.
26. **Human Intervention Requirements:** Mandatory human + MLRO review for alternative-rail AML exceptions and all contested claims.
27. **Limitations:** Optimal $R_{\max}$ threshold varies by merchant vertical and fraud profile.
28. **Reproduction Instructions:** `python experiments/run_models_part3.py --seed 42` -> `experiments/M16_results.json`
