# CH05 taxonomies autonomy realism: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 5.5 Empirical Proof of System Boundaries: `ACSEE` Regime Benchmark & `LAB-03`

```bash
python labs/LAB-03/run_lab.py
```

## Example 2

**Book section:** 5.9 Code Walkthrough: Inside `ACSEE` (`simulation/acsee_core.py`) and `LAB-03`

```python
l0    = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="CONVENTIONAL_L0", ticks=40)).run()
naive = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="UNBOUNDED_NAIVE_AGENT", ticks=40)).run()
acra  = ACSEESimulator(SimulationConfig(ecosystem_size="small", seed=42, regime="BOUNDED_ACRA", ticks=40)).run()
```
