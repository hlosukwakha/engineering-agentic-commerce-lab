# Model Implementation Brief  -  M04: Delegated Authority and Policy Enforcement (Strictly Deterministic)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0015`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M04`  -  Delegated Authority and Policy Enforcement (Strictly Deterministic)
2. **Research Question Mapping:** RQ03, RQ05, RQ07
3. **Business Problem:** Deterministically enforce every DCM boundary, synchronous revocation, four-way consent separation, sanctions block, offer-hash integrity, and atomic aggregate budget invariant before payment execution.
4. **Stakeholder Objectives:** All stakeholders: zero unauthorised financial commits (`FIN-INV-01`–`05`, `H-ETH-01`, `H-ETH-08`).
5. **Existing Approaches:** Open Policy Agent (`OPA`), `OAuth RFC 9396 RAR`, `Wu et al. (2026)` external deterministic admissibility gates.
6. **Research Evidence:** `EV-0029` (Wu et al. 2026), `EV-0033` (You et al. 2026 offer-field drift), `EV-0040` (Saltzer & Schroeder Complete Mediation).
7. **Mathematical Formulation:** Deterministic conjunction $\mathcal{A}(m, p, t) = \bigwedge_{k=1}^{10} \phi_k(m, p, t) \in \{\text{ALLOW}, \text{DENY}\}$ enforcing active status, $t \in [t_{\text{from}}, t_{\text{until}})$, 4-way proof presence, non-sanctioned verified merchant, $\text{hash}_{\text{presented}} = \text{hash}_{\text{exec}}$, recurring default-deny, currency match, $a \le L_{\text{tx}}$, $s + r + a \le L_{\text{agg}}$, and unseen idempotency key; fails closed if enclave store unavailable.
8. **Assumptions:** All write mutations execute under PostgreSQL `SERIALIZABLE` row locks in production (`ADR-006`).
9. **Variables and Parameters:** Canonical `DCM` state, synchronous revocation set, idempotency set, sanctions set, proposal payload, policy/revocation store health booleans.
10. **Constraints:** **ML PROHIBITED (`Principle 5.2`)**; fail-closed mandatory (`H-ETH-08`).
11. **Feature Definitions:** Structured typed DCM and proposal fields only (zero free-text reasoning).
12. **Data Requirements:** 500 seeded mixed valid & adversarial proposals (`seed=42`) across 50 mandates spanning budget races, revocations, expirations, offer-hash drift, recurring attempts, unverified merchants, sanctions, and duplicates + policy-outage fault injection.
13. **Baseline Methods:** Stateless predicate validator (`stateless_baseline_check`) lacking atomic reservation, synchronous revocation, and offer-hash checks.
14. **Candidate Algorithms:** Deterministic Stateful Enclave Engine (`DeterministicMandateEnforcer`).
15. **Model Selection Rationale & Verified Results:** **Deterministic Stateful Enclave strictly required:** Stateless baseline suffered **`364` aggregate budget overruns**, `74` revoked/expired leaks, `45` offer-drift leaks, and `31` duplicate leaks. `DeterministicMandateEnforcer` achieved **`0` violations across every single invariant** (`119` allowed, `381` denied), verified `fail_closed_on_policy_outage = True`, at **`0.0411 ms/proposal`**.
16. **Training and Validation Methodology:** Adversarial test battery + outage fault injection + property-based concurrency tests in Stage 08 (`LAB-13`, `LAB-20`).
17. **Evaluation Metrics:** Budget overruns (`0`), revoked leaks (`0`), offer-drift leaks (`0`), duplicate leaks (`0`), fail-closed outage check (`True`), p99 latency.
18. **Fairness Considerations:** Uniform rule application across all consumers and merchants; zero hidden scoring bias.
19. **Security Implications:** Core enforcement boundary defeating `THR-01`, `THR-03`, `THR-07`–`THR-13`, `THR-22`.
20. **Privacy Considerations:** Enforces four-way consent separation (`REG-16`, `ADR-007`) without exposing PII to `TB-02`.
21. **Explainability:** 100% deterministic machine-readable `reasons` codes logged verbatim into `ADEF`.
22. **Failure Modes:** Policy/revocation store outage halts autonomous commits (intentional fail-closed safety trade-off over availability, `H-ETH-08`).
23. **Operational Requirements:** Sub-millisecond evaluation (`0.04 ms`) inside `ACRA-C06`/`C07`.
24. **Deployment Architecture:** High-assurance deterministic enclave (`TB-03`) backed by PostgreSQL + Redis.
25. **Monitoring Requirements:** 100% policy-decision audit logging (`CF26`/`CF27`); fatal alert on any invariant failure.
26. **Human Intervention Requirements:** Principal controls DCM creation, suspension, and instant kill-switch revocation (`P5.1`).
27. **Limitations:** Cannot detect physical merchant parcel mis-packing (handled post-delivery via `CF20`/`CF22`).
28. **Reproduction Instructions:** `python experiments/run_foundational_models.py --seed 42` -> `experiments/M04_results.json`
