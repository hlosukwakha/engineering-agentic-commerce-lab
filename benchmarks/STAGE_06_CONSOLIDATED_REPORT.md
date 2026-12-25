# Stage 06 Consolidated 23-Model Benchmark and Validation Report

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 06` (Session `0018`) | **Date:** `2026-12-24`  
**Active Model Portfolio (`DEC-017`):** **`23` active models** (`M01`–`M21`, `M23`, `M24`; **`15` strictly deterministic / exact optimisation** [`65.2%`], **`8` probabilistic / calibrated ML / advisory** [`34.8%`]) + `1` formally consolidated (`M22 -> M04/M08`).  
**Machine-Readable Summary:** `benchmarks/MODEL_BENCHMARK_SUMMARY.csv`  
**Publication Vector Charts:** `figures/rendered/fig-024.svg` (`M05`), `figures/rendered/fig-034.svg` (`M12`/`M21`), `figures/rendered/fig-036.svg` (`M17`/`M18`/`M19`)

---

## 1. Large-Scale Temporal Validation of `M07` (`config = large`, `68,873` Rows, Zero Leakage)
To resolve the small-positive-sample limitation flagged in Session `0015` (`medium`: `9` drift positives), `M07` was re-evaluated on the full deterministic `large` canonical ecosystem (`seed=42`, `68,873` total rows, strict temporal split: **train `days 0–55` `N=3,311` with `58` fraud positives** vs **drift test `days 56–84` `N=1,207` with `22` fraud positives**; `strict_zero_temporal_leakage = True`):

| Model Variant (`M07` Large-Scale Drift Test) | ROC-AUC | PR-AUC | Brier Score | ECE | FDR @ 70% Recall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Baseline Deterministic Rules** | `0.6201` | `0.0411` | `0.0301` | `0.0638` | `1.0000` |
| **Calibrated Logistic Regression (`M03` included)** | **`0.6107`** | **`0.0384`** | **`0.0178`** | **`0.0016`** | **`0.6194`** |
| **Monotonic GBDT (`HistGradientBoosting`)** | `0.6179` | `0.0365` | `0.0410` | `0.1125` | `0.5089` |
| **Ablation: Calibrated Logistic WITHOUT `M03` Trust** | `0.5720` | `0.0336` | `0.0178` | `0.0011` | `0.5949` |

**Honest Large-Scale Finding (Section 13.3):** Under severe class imbalance (`1.82%` drift-window fraud, `22/1,207` positives) and 28-day drift, no single ML model dominates every metric: **Calibrated Logistic Regression** delivers dramatically better probability calibration (`Brier 0.0178`, `ECE 0.0016`) than Monotonic GBDT (`ECE 0.1125`) and coarse rules (`ECE 0.0638`); **Monotonic GBDT** achieves the lowest false-decline rate at 70% recall (`0.5089` vs `0.6194` Logistic and `1.0000` tied coarse rules); and **Deterministic Rules** retain competitive raw PR-AUC (`0.0411` vs `0.0384` Logistic / `0.0365` GBDT). Removing `M03` merchant trust degrades Logistic ROC-AUC (`0.6107 -> 0.5720`) and PR-AUC (`0.0384 -> 0.0336`). This directly validates `CF16`'s architectural mandate: combine **deterministic hard rules (`M04`)** with **calibrated statistical scoring (`M07` + `M03`)** rather than relying on standalone black-box ML.

---

## 2. Consolidated 23-Active-Model Benchmark Matrix
*(Portfolio Composition: `15` strictly deterministic / exact mathematical models + `8` statistical/ML/advisory models)*

| ID | Model | Deterministic? | Baseline Metric | Candidate Metric | Hard Invariant Verified |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **M01** | Consumer intent interpretation | `False` | slot_acc=0.4906; unsafe_commit=52.5% | slot_acc=1.0000; unsafe_commit=0.0% | 0.0% unsafe unclarified commits; DataConsentReceipt gated |
| **M02** | Product suitability and recommendation | `True` | NDCG@5=0.4478; top1_viol=57.5% | NDCG@5=0.9668; top1_viol=0.0%; spons=19.0% | 0.0% top-1 hard-constraint violations |
| **M03** | Merchant trust assessment | `False` | ROC-AUC=0.9755; PR-AUC=0.9963; Brier=0.1138 | ROC-AUC=0.9701; PR-AUC=0.9972; CI95=0.5403 | Unverified KYB/crypto merchants strictly capped; native AIF-05 uncertainty |
| **M04** | Delegated authority and policy enforcement | `True` | budget_overruns=364; revoked_leaks=74 | budget_overruns=0; revoked_leaks=0; drift_leaks=0; dup_leaks=0; fail_closed=True | ml_used=False; 0/500 invariant violations; fail-closed on outage verified |
| **M05** | Adaptive human intervention | `False` | prompts=5.833; rubber_stamps=33; cliff=120/120 | prompts=3.475; rubber_stamps=11; hard_bypass=0 | 0/262 hard statutory/drift/security triggers bypassed |
| **M06** | Payment routing optimisation | `True` | approval=94.00%; high_risk_irrev=62; fee=32.04 | approval=98.25%; high_risk_irrev=0; fee=75.53 | 0 DCM rail violations; 0 high-risk avoidable irrevocable exposure |
| **M07** | Agent transaction risk | `False` | med PR-AUC=0.1868 | large PR-AUC=0.0411 | large LR ROC=0.6107, PR=0.0384, ECE=0.0016 | GBDT ROC=0.6179, PR=0.0365 | strict_zero_temporal_leakage=True (days 0-55 vs 56-84) in both medium & large |
| **M08** | Agent behaviour anomaly detection | `False` | PR-AUC=0.7440; F1=0.7692; FAR=0.0% | PR-AUC=1.0000; F1=0.9524; FAR=1.11% | zero_anomaly_leakage_in_train=True; triggers reversible AIF-09 suspend |
| **M09** | Consumer spending and budget allocation | `True` | utility=2.8276; ess_share=42.5% | utility=3.7128 (+31.3%); 50%_res_ess=69.6% | 0.0% hard budget violations across all reserve settings |
| **M10** | Commercial negotiation | `True` | ZOPA_agree=80.36%; p/list=0.8387 | ZOPA_agree=100.0%; p/list=0.7894; std=0.0662 | 0 buyer ceiling breaches; 0 merchant COGS-floor breaches; non-collusive dispersion |
| **M11** | Consumer trust calibration | `False` | app_rely=55.81%; disuse=30.37%; Brier=0.2210 | app_rely=83.07%; disuse=5.31%; Brier=0.1384 | synthetic_only_caveat_dec005=True explicitly enforced |
| **M12** | Recommendation fairness | `True` | SMB_gap=0.2222; spons_top1=16.67% | SMB_gap=0.1055 (-52.5%); NDCG_ret=98.79%; spons=4.00% | 0 hard-constraint violations across all 5 Pareto lambda points |
| **M13** | Model selection and dependency | `True` | avail=89.75%; S16_drops=41; HHI=1.000 | avail=100.0%; S16_drops=0; REG23_viol=0.0%; drift_routes=0; HHI=0.4870 | 0% EU residency violations; 0 drifting-model routes; DORA exit portability |
| **M14** | Dispute classification | `False` | Macro-F1=0.8293; acc=0.8162 | Macro-F1=1.0000; Top3=1.0000 | binding_adjudication_permitted=False; 100% human adjudicator required (H-ETH-02) |
| **M15** | Evidence-based dispute assistance | `True` | defect_recall=0.0%; tampered_caught=0; drift_caught=0 | defect_recall=100.0% (94/94: tamper=18, drift=31, S21=40, CoT=5) | binding_adjudication_permitted=False; 100% human routing; CoT violations flagged |
| **M16** | Refund and exception management | `True` | auto=0.0%; resolution=98.88h; ops_cost=650 | auto=46.0%; resolution=12.84h (-87%); ops_cost=326 | 0 over-refunds (FIN-INV-08); 0 AML alt-rail violations; 0 contested auto-decisions |
| **M17** | Merchant profitability | `False` | SMB=1268.4; Ent=2741.8 | ACRA: SMB=1020.3, Ent=3226.1 (+17.7%) | Commod SMB=273.3 | SYNTHETIC_CALIBRATION_TARGET caveat explicitly attached |
| **M18** | PSP transaction economics | `True` | Card=363,350 | Unbounded VAMP=-1,720,038 | margin=+64,140; VAMP=False; auth=97.28% | ADEF averts VAMP cliff (0.60% < 0.90%); synthetic calibration labelled |
| **M19** | Multi-stakeholder ecosystem utility (MCUM) | `True` | Selects UNBOUNDED_NAIVE_AGENT (GMV=0.94, 8/8 hard constraints violated) | BOUNDED_L3_ACRA=0.7875; Pareto=[SUPERVISED_L2_ACRA, BOUNDED_L3_ACRA] | 0/8 hard ethical constraints violated on feasible Pareto frontier |
| **M20** | Ecosystem maturity and readiness (ACMM) | `True` | Misclassifies ORG_A (enclave=1.5) as ACMM-L3 & ORG_B as ACMM-L4 | Caps ORG_A & ORG_B at ACMM-L2 (auto=False); clears ORG_C at ACMM-L5 (4.563) | Zero L3/L4 authorisation when any of 5 safety/compliance blocking gates fail |
| **M21** | Merchant exposure fairness | `True` | Gini=0.5847; SMB_parity=0.2592; Top5=32.6% | Gini=0.1429; SMB_parity=0.9958; Top5=13.1% | Unverified merchants remain suppressed (S14 safety preserved) |
| **M23** | Consumer vulnerability and accessibility risk | `True` | vuln_high_cap=180; irrev_unprot=224; acc_match=0.0% | vuln_high_cap=0; irrev_unprot=0; acc_match=100.0%; non_smart_SCA=137 | ml_used=False; 100% accessibility & irrevocable-rail protection coverage |
| **M24** | Privacy exposure and data minimisation gateway | `True` | exposure=0.7904; cred_leaks=300; pii_leaks=300 | exposure=0.0244 (-96.91%); cred_leaks=0; pii_leaks=0 | ml_used=False; 0/300 raw PAN/CVV/IBAN leaks; 0/300 direct PII leaks |

---

## 3. Cross-Cutting Stage 06 Scientific Findings & Honest Limitations
1. **Deterministic Enclaves Are Non-Negotiable (`M04`, `M15`, `M16`, `M23`, `M24`):** Every hard safety, financial, privacy, and compliance guarantee (`0` budget overruns, `0` revocation leaks, `0` offer-drift escapes, `0` over-refunds, `0` raw PAN/PII leaks, `0` vulnerable high-cap exposures) comes from deterministic engines - never from LLM self-restraint.
2. **Real Multi-Stakeholder Tensions Exist (`M06`, `M10`, `M12`, `M13`, `M17`, `M18`, `M19`):** Consumer safety and open fairness incur concrete, quantifiable economic trade-offs: reversible card routing raises mean rail fees (`M06`), multi-merchant negotiation compresses merchant surplus (`M10`), SMB adaptation fixed costs challenge standalone profitability (`M17`), rapid 65% Instant A2A migration squeezes PSP transaction margins (`M18`), and DORA residency/portability adds `+8.4%` token cost (`M13`).
3. **Mandatory Synthetic-Data Caveats (`DEC-005`, `STAKEHOLDER_BASELINE.md`):** Behavioural outputs (`M05`, `M11`) use computational synthetic personas rather than human participants (awaiting IRB-approved execution of `ETHICS_STUDY_PROTOCOL.md`), and economic models (`M17`, `M18`) use explicitly tagged `SYNTHETIC_CALIBRATION_TARGET` parameters rather than proprietary audited P&Ls.
