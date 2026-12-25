# LAB-16  -  Generating & Verifying Tamper-Evident ADEF Transaction Evidence Bundles

- **Mapped Chapter:** `CH35` | **Research Questions:** `RQ09`
- **Models Exercised:** `M14, M15` | **Scenarios:** `S20, S21`
- **Offline Mock Compatible:** `True` (`DEC-007`, zero live API keys required) | **Estimated Duration:** `60 min`

## Run Command
```bash
python labs/LAB-16/run_lab.py
```

## Verification Criterion
Exits with return code `0`, prints JSON with `"status": "PASSED"` and a deterministic digest verifying real execution against EAC platform and model modules.
