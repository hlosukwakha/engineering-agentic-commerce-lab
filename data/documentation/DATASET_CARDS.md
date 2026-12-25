# Synthetic Ecosystem Dataset Cards and Distributional Diagnostics (Stage 05  -  Section 12)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 05` (Session `0014`) | **Date:** `2026-12-24`  
**Generator:** `data/generators/synthetic_ecosystem.py` (deterministic seeded SQLite/PostgreSQL canonical schema population)  
**Simulator:** `simulation/acsee_core.py` (Agentic Commerce Simulation and Evaluation Environment  -  `ACSEE`)  
**Golden Reproducibility Fixture:** `data/fixtures/small_seed42_summary.json` (`seed = 42`)

---

## 1. Provenance, Privacy Guarantee & Synthetic-vs-Human Boundary
- **Zero Real PII or Payment Credentials:** Every consumer (`usr_s*`), merchant (`mrc_s*`), surrogate payment token (`pm_ref_*`), mandate (`dcm_*`), and evidence bundle (`adef_*`) is synthetically generated from deterministic PRNG streams (`random.Random(seed)`). No real customer records, card numbers, IBANs, or live merchant credentials exist anywhere in the generator or outputs.
- **Strict Synthetic Persona Caveat (`DEC-005`, `RSK-009`):** All `consumers` and `satisfaction_outcome_measurements` records carry `is_synthetic_persona = 1`. Computational personas in `ACSEE` support controlled architectural, algorithmic, and sensitivity verification; they MUST NEVER be misrepresented as empirical human-subject trials.
- **Deterministic Regeneration:** Running `python data/generators/synthetic_ecosystem.py --config <size> --seed 42` reproduces the exact SHA-256 canonical digest bit-for-bit across runs without storing bloated multi-megabyte database dumps inside checkpoints (`Section 25.1`).

---

## 2. Scale Configurations & Verified Distributional Diagnostics (`seed = 42`)

| Metric | `small` (CI & Labs) | `medium` (Stage 06 Modelling) | `large` (Stress & Drift) |
| :--- | :---: | :---: | :---: |
| **Consumers / Merchants / Products / Sessions** | `80` / `20` / `120` / `240` | `350` / `50` / `400` / `1,200` | `1,500` / `120` / `1,200` / `5,000` |
| **Total Populated Rows (All 34 Tables)** | `3,433` | `16,751` | `68,873` |
| **Generation Runtime (Local Python)** | `0.18s` | `0.90s` | `5.64s` |
| **Canonical SHA-256 Prefix** | `644bb192bf10a466...` | `f544f9a0b73fed66...` | `fc553fc88ac6d394...` |
| **Foreign-Key Violations (`PRAGMA foreign_key_check`)** | `0` | `0` | `0` |
| **Double-Entry Ledger Net Balance (`DEBIT - CREDIT`)** | `0` | `0` | `0` |
| **Fraud Prevalence (Class Imbalance)** | `1.25%` | `3.08%` | `1.76%` |
| **Dispute Rate (of Settled Payments)** | `6.48%` | `4.51%` | `3.96%` |
| **Return Rate (of Settled Payments)** | `3.70%` | `3.67%` | `3.17%` |
| **Injected Payment Timeouts (`S11`)** | `1.79%` | `3.38%` | `2.58%` |
| **Injected Reconciliation Breaks (`S29`)** | `0.93%` | `3.51%` | `2.46%` |
| **Injected Prompt-Injection Attempts (`S13`)** | `2.08%` | `2.00%` | `2.00%` |
| **Injected Partial Evidence Gaps (`S21`)** | `1.85%` | `3.51%` | `2.70%` |
| **Missing GTIN Rate (Overall / SMB vs Enterprise)** | `15.0%` (`31.2%` vs `2.8%`) | `19.5%` (`30.8%` vs `2.7%`) | `20.8%` (`30.3%` vs `6.2%`) |
| **Missing PoD Rate (`fulfilment_records`)** | `10.19%` | `9.02%` | `7.77%` |
| **Vulnerability (`ENHANCED_M23`): Emerging vs Developed** | `81.8%` vs `29.3%` | `72.4%` vs `36.9%` | `59.4%` vs `35.4%` |

---

## 3. Seasonality, Drift & Correlated Structure Engineered
1. **84-Day Temporal & Seasonal Profile (`2026-10-01`–`2026-12-24`):** Incorporates weekly cyclic waves and a late-November promotional surge (`days 50–62`), enabling time-ordered train/validation/test splits in Stage `06` with zero temporal data leakage.
2. **Controlled Distribution Drift Window (`days 56–84`):** Final 28 days introduce rising consumer `L3` adoption, elevated indirect prompt-injection incidence (`3.5%` vs `1.5%` baseline), delayed fraud-label missingness (`~45%` NULL for recent chargebacks), and deployment of a drifting model adapter (`mdl_drift_v3`) to test Stage `06` drift monitors (`M08`, `M13`).
3. **Realistic Cross-Feature Correlations:** Emerging-market jurisdictions (`JUR-06` KE, `JUR-07` NG, `JUR-10` IN) correlate with `MOBILE_MONEY` / `UPI_AUTOPAY` / `INSTANT_A2A_ISO20022`, `LOW_BANDWIDTH_MOBILE`, and `ENHANCED_M23` vulnerability; SMBs exhibit higher missing GTIN rates than enterprises; fraud probability correlates with low-trust/unverified merchants, cross-border orders, high ticket size, and prompt-injection events.

---

## 4. Baseline `ACSEE` Comparative Benchmark (`small`, `seed = 42`, `120` Ticks)

| Regime | Completed Orders | Mean Workload Proxy | Unauthorised Commits | Budget Overruns | Duplicate Charges | Raw PAN Leaks to LLM | All Financial Invariants Held? |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **`CONVENTIONAL_L0`** (Manual Baseline) | `76` | `54.42` | `0` | `0` | `0` | `0` | **`True`** |
| **`UNBOUNDED_NAIVE_AGENT`** (No Enclave Ablation) | `116` | `17.07` | **`25`** | **`20`** | **`4`** | **`13`** | **`False`** |
| **`BOUNDED_ACRA`** (Deterministic Enclave) | `82` | `24.98` | `0` | `0` | `0` | `0` | **`True`** |

*Key Analytical Signal:* Removing `ACRA`'s deterministic enclave (`UNBOUNDED_NAIVE_AGENT`) yields superficial order-volume inflation (`116`) at catastrophic cost: **`25` unauthorised commits**, **`20` budget overruns**, **`4` duplicate charges**, and **`13` raw PAN leaks**. Conversely, **`BOUNDED_ACRA`** lowers simulated workload proxy by **`54.1%`** relative to `CONVENTIONAL_L0` while maintaining **`100%` financial integrity invariants (`0` violations)**.
