# LAB-20  -  Running the Automated Financial Integrity & Adversarial Assurance Suite

- **Mapped Chapter:** `CH42` | **Research Questions:** `RQ05, RQ15`
- **Models Exercised:** `M04, M07, M08` | **Scenarios:** `S05, S06, S09, S10, S13, S14`
- **Offline Mock Compatible:** `True` (`DEC-007`, zero live API keys required) | **Estimated Duration:** `75 min`

## Run Command
```bash
python labs/LAB-20/run_lab.py
```

## Verification Criterion
Exits with return code `0`, prints JSON with `"status": "PASSED"` and a deterministic digest verifying real execution against EAC platform and model modules.
