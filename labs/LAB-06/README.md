# LAB-06  -  Protocol Adapter Harness: Mapping ACP/AP2/UCP Payloads to Canonical DCM

- **Mapped Chapter:** `CH14` | **Research Questions:** `RQ06`
- **Models Exercised:** `M04` | **Scenarios:** `S04, S12`
- **Offline Mock Compatible:** `True` (`DEC-007`, zero live API keys required) | **Estimated Duration:** `60 min`

## Run Command
```bash
python labs/LAB-06/run_lab.py
```

## Verification Criterion
Exits with return code `0`, prints JSON with `"status": "PASSED"` and a deterministic digest verifying real execution against EAC platform and model modules.
