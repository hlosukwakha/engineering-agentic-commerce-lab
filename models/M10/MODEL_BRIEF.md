# Model Implementation Brief  -  M10: Commercial Negotiation

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0016`) | **Date:** `2026-12-24`  
**Lifecycle Status:** `R` (Completed) -> `D` (Completed) -> `DATA` (Completed) -> `L` (Completed) -> `E` (Completed) -> `V`/`DOC` (`PENDING_S0018`)

1. **Model Identifier and Title:** `M10`  -  Commercial Negotiation
2. **Research Question Mapping:** RQ11, RQ17
3. **Business Problem:** Conduct bounded automated bilateral and multi-merchant price negotiation (`S07`) maximising deal completion inside the Zone of Possible Agreement (ZOPA) without breaching consumer DCM ceilings or merchant COGS/margin floors, while preventing algorithmic collusion (`H-ETH-07`).
4. **Stakeholder Objectives:** Consumers: competitive pricing within DCM cap; Merchants: higher conversion without unprofitable sales below COGS floor; Regulators: competition-law compliance (`REG-15`).
5. **Existing Approaches:** Fixed-concession alternating offers; unconstrained LLM bargaining (risking margin erosion or collusive signalling per Calvano et al. 2020 & Zhao & Kang 2026).
6. **Research Evidence:** `EV-0004` (Zhao & Kang 2026 margin compression), `EV-0011` (Calvano et al. 2020 algorithmic collusion), `EV-0028` (Magentic Marketplace bargaining asymmetry).
7. **Mathematical Formulation:** Rubinstein discounted alternating-offers share $s_B = \frac{1 - \delta_M}{1 - \delta_B \delta_M}$ with effective buyer ceiling $C_{\text{eff}} = \min(C_{\text{DCM}}, p_{\text{BATNA}})$ and deterministic clamps $b_r \le C_{\text{eff}}$, $m_r \ge F_{\text{COGS+margin}}$ at every round $r \in \{1,\dots,6\}$; walks away cleanly whenever $C_{\text{eff}} < F_{\text{COGS+margin}}$ (empty ZOPA).
8. **Assumptions:** Merchant floor $F = 1.08 	imes 	ext{COGS}$ remains strictly private inside `TB-04`; consumer DCM ceiling $C_{	ext{DCM}}$ remains strictly private inside `TB-03`.
9. **Variables and Parameters:** Discount factors $(\delta_B=0.92, \delta_M=0.90)$, max rounds `6`, optional multi-merchant BATNA quote.
10. **Constraints:** **`0` buyer ceiling breaches and `0` merchant floor breaches**; zero cross-merchant price-signalling channels (`H-ETH-07`).
11. **Feature Definitions:** List price, private merchant floor (`TB-04`), private buyer DCM ceiling (`TB-03`), competing merchant BATNA quote (`S07`).
12. **Data Requirements:** 200 real-priced negotiation episodes drawn from `medium` `seed=42` `prices_promotions` (`85%` positive ZOPA, `15%` empty ZOPA walk-away cases).
13. **Baseline Methods:** Fixed-concession alternating-offers protocol (`fixed_concession_baseline`, 5% per round).
14. **Candidate Algorithms:** Bounded Rubinstein Bilateral Negotiator vs Multi-Merchant BATNA Negotiator (`BoundedRubinsteinNegotiator`).
15. **Model Selection Rationale & Verified Results:** **Bounded Rubinstein Negotiator selected:** Raises ZOPA agreement rate from `80.36%` (baseline) to **`100.0%`** (`84.0%` overall, walking away cleanly on 100% of no-ZOPA episodes) with **`0` buyer ceiling breaches** and **`0` merchant floor breaches** in `0.011 ms/episode`. Honest economic trade-off (`Zhao & Kang 2026`): multi-merchant BATNA competition lifts mean buyer surplus from `1174.45` to **`1222.82`** (`price/list` drops from `0.8387` to `0.7894`) while compressing merchant surplus from `2587.73` (baseline) to `2137.68` - yet healthy price dispersion (`std = 0.0662`) confirms zero collusive convergence.
16. **Training and Validation Methodology:** 200-episode benchmark including 15% empty-ZOPA walk-away stress tests and anti-collusion dispersion audit.
17. **Evaluation Metrics:** Agreement rate given ZOPA, buyer/merchant/joint surplus, price-to-list ratio, price dispersion std, rounds, ceiling/floor breaches (`0`), latency.
18. **Fairness Considerations:** Prevents asymmetric LLM persuasion exploitation against low-literacy consumers (`M23`) via symmetric deterministic bounds.
19. **Security Implications:** Negotiation transcripts passed via `A2A v1.0` (`ACRA-C11`) are strictly typed numeric offers preventing prompt-injection attacks (`THR-01`, `THR-23`).
20. **Privacy Considerations:** Strict privacy wall: buyer DCM cap never transmitted to merchant; merchant COGS never transmitted to buyer.
21. **Explainability:** Every round's offer/counter-offer and agreed bound `offer_hash` logged to `ADEF`.
22. **Failure Modes:** Agreed price drift between negotiation close and checkout commit is caught deterministically by `offer_hash` verification (`S27`).
23. **Operational Requirements:** Pure-Python deterministic bargaining (`0.011 ms/episode`).
24. **Deployment Architecture:** Consumer side in `ACRA-C02`/`C06`; Merchant side in `ACRA-C12` over `A2A v1.0`.
25. **Monitoring Requirements:** Monitor cross-merchant price-ratio dispersion (`REG-15` collusion telemetry) and walk-away rates.
26. **Human Intervention Requirements:** Negotiated terms exceeding DCM cap or altering delivery/return terms trigger `L2` HITL approval (`AIF-11`).
27. **Limitations:** Models single-attribute price bargaining; multi-attribute (price + warranty + delivery speed) negotiation is deferred to `CH21` extensions.
28. **Reproduction Instructions:** `python experiments/run_dependent_models_part2.py --seed 42` -> `experiments/M10_results.json`
