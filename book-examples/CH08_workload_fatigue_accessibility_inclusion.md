# CH08 workload fatigue accessibility inclusion: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 8.4 Companion Laboratory Walkthrough: `LAB-04`

```bash
python labs/LAB-04/run_lab.py
```

## Example 2

**Book section:** 8.6 Inside `models/M23/model.py`: Auditing Every Deterministic Rule

```python
# Canonical M23 deterministic stratification rules (models/M23/model.py):
# Trigger ENHANCED_M23 if ANY user-declared protective predicate holds:
#   1. vulnerability_tier == "ENHANCED_M23"  (declared liquidity/vulnerability preference)
#   2. digital_literacy_band == "LOW"        (declared plain-language preference)
#   3. accessibility_profile in {"SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE", "LOW_BANDWIDTH_MOBILE"}
#   4. preferred_rail in {"MOBILE_MONEY", "UPI_AUTOPAY", "INSTANT_A2A_ISO20022", "OPEN_BANKING_VRP"}
```
