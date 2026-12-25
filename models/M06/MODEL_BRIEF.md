# Model Implementation Brief  -  M06: Payment Routing Optimisation

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M06`  -  Payment Routing Optimisation
2. **Research Question Mapping:** RQ06, RQ12
3. **Business Problem:** Select optimal payment rails among DCM-permitted options (`CARD_TOKEN`, `OPEN_BANKING_VRP`, `INSTANT_A2A_ISO20022`, `UPI_AUTOPAY`, `MOBILE_MONEY`) balancing approval probability, fees, SCA friction, reversibility protection, and `S12` failover.
4. **Stakeholder Objectives:** Merchants/PSPs: maximise completion & control processing fees (`M18`); Consumers: avoid false declines and protect high-risk/novel/vulnerable purchases via reversible chargeback rails when available.
5. **Existing Approaches:** Static lowest-fee waterfalls; single-rail card acquirers ignoring instant A2A/VRP/UPI/mobile money.
6. **Research Evidence:** `EV-0034` (Rochet & Tirole 2002 card fees), `EV-0038`/`EV-0039` (ISO 20022 & UK VRP), `EV-0077` (Global Findex mobile-first inclusion).
7. **Mathematical Formulation:** Filter $\mathcal{R}_{\text{ok}} = \{r \in \text{DCM.permitted\_rails} : \text{healthy}_r\}$. Under high risk/novelty/vulnerability ($p_{\text{fraud}} \ge 0.22 \vee (\text{cb/novel} \wedge a \ge 10000) \vee (\text{M23} \wedge a \ge 8000)$), restrict to reversible rails if available. Maximise $V(r) = 0.40\,\hat{p}_{\text{auth}}(r) + 0.25\,(1 - \hat{f}_r) + w_{\text{rev}}\,\text{rev}_r - 0.10\,\text{sca}_r$ and return ranked list for `S12` failover.
8. **Assumptions:** Rail health probes and fee schedules are accurate; failover respects idempotency keys (`ACRA-C10`) and never double-charges.
9. **Variables and Parameters:** Weights $(0.40, 0.25, 0.25, 0.10)$, `enforce_reversibility_on_high_risk = True`, 5-rail fee/auth/reversibility catalogue.
10. **Constraints:** Zero DCM `permitted_rails` violations (`0`); zero blind retries after uncertain timeouts (`S11`).
11. **Feature Definitions:** Transaction amount, cross-border flag, `M03` merchant novelty, `M23` vulnerability tier, `M07` risk score, DCM permitted rails, live rail health.
12. **Data Requirements:** 400 multi-jurisdictional orders (`JUR-01`–`JUR-11`, incl. Kenya Mobile Money, India UPI, EU/UK VRP & Card) from `medium` `seed=42` ecosystem.
13. **Baseline Methods:** Static lowest-fee waterfall (`static_fee_waterfall_baseline`) ignoring risk, reversibility, and `S12` failover.
14. **Candidate Algorithms:** Constrained Multi-Rail Router (`ConstrainedPaymentRouter`) + ablation disabling high-risk reversibility guard.
15. **Model Selection Rationale & Verified Results:** **Constrained Multi-Rail Router selected:** Lifts approval completion rate from `94.00%` to **`98.25%`** via **`14` `S12` failover recoveries**, eliminates avoidable high-risk irrevocable-rail exposure (`62` -> **`0`**), and enforces **`0` DCM rail violations**. Honest cost trade-off: mean fee rises from `32.04` minor units (lowest-fee A2A waterfall) to `75.53` (`49.32` without reversibility guard, which re-exposes `36` high-risk transactions).
16. **Training and Validation Methodology:** 400-order multi-rail benchmark comparing baseline, constrained router, and no-reversibility ablation.
17. **Evaluation Metrics:** Approval completion rate, `S12` failovers, mean fee/tx, high-risk irrevocable exposure (`0`), DCM violations (`0`), latency (`0.015 ms`).
18. **Fairness Considerations:** Supports emerging-market `MOBILE_MONEY` and `UPI_AUTOPAY` natively without excluding non-card populations (`RQ18`).
19. **Security Implications:** Operates strictly on opaque `pm_ref_*` surrogates inside `TB-05` (`PBD-01`).
20. **Privacy Considerations:** Zero raw card/bank credentials exposed outside `ACRA-C13` Token Vault.
21. **Explainability:** Emits ranked rail scores, expected fee, auth probability, and finality semantics (`REVERSIBLE_CHARGEBACK` vs `IRREVOCABLE_COMPENSATE`).
22. **Failure Modes:** Simultaneous outage of all DCM-permitted rails fails closed safely without unauthorised rail substitution.
23. **Operational Requirements:** Sub-millisecond (`0.015 ms/tx`) inside `ACRA-C13`.
24. **Deployment Architecture:** Embedded in `ACRA-C13` Multi-Rail PSP Orchestrator (`TB-05`).
25. **Monitoring Requirements:** Track per-rail auth rate, failover count, fee bps, and irrevocable dispute incidence (`CF27`).
26. **Human Intervention Requirements:** Irrevocable rail selections trigger `AIF-07` explicit irreversibility confirmation banner.
27. **Limitations:** Rail auth probabilities use calibrated synthetic parameters (`STAKEHOLDER_BASELINE.md`); live PSP BIN-level routing requires online bandit updates.
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M06_results.json`
