# CH42 verification pbt financial assurance: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 42.4 Companion Laboratory Walkthrough: `LAB-20`

```bash
python labs/LAB-20/run_lab.py
```

## Example 2

**Book section:** 42.9.2 Annotated Reference Listing: Offline Adversarial Mandate Fuzzing (`labs/LAB-20/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-20: Running the Automated Financial Integrity & Adversarial Assurance Suite"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import random
from models.M04.model import DeterministicMandateEnforcer

LAB_ID = "LAB-20"

def execute_lab() -> dict:
    rng = random.Random(2026)
    mandates = {f"dcm_f{i:03d}": {"mandate_id": f"dcm_f{i:03d}", "consumer_id": f"usr_{i}", "currency": "EUR", "max_per_transaction_minor": 5000, "max_aggregate_minor": 12000, "spent_minor": 0, "reserved_minor": 0, "status": "ACTIVE", "valid_from": "2026-10-01T00:00:00Z", "valid_until": "2027-02-01T00:00:00Z", "recurring_permitted": False, "allowlist_merchants": ["mrc_ok"], "data_consent_receipt_id": f"dcr_{i}", "payment_consent_ref": f"pcr_{i}", "auth_proof_ref": f"auth_{i}"} for i in range(10)}
    enf = DeterministicMandateEnforcer(mandates=mandates, sanctioned_merchants={"mrc_sanc"})
    enf.revoke_synchronously("dcm_f000")
    allows = denies = 0
    for k in range(100):
        mid = f"dcm_f{rng.randint(0, 9):03d}"
        p = {"mandate_id": mid, "merchant_id": rng.choice(["mrc_ok", "mrc_ok", "mrc_sanc"]), "merchant_crypto_verified": rng.random() > 0.15, "currency": "EUR", "amount_minor": rng.choice([2500, 4500, 7000]), "presented_offer_hash": "a"*64, "execution_offer_hash": "a"*64 if rng.random() > 0.15 else "f"*64, "recurring_flag": rng.random() < 0.1, "idempotency_key": f"k_{k if k % 7 else 0}"}
        r = enf.evaluate_and_reserve(p, "2026-12-24T12:00:00Z")
        allows += 1 if r["verdict"] == "ALLOW" else 0
        denies += 1 if r["verdict"] == "DENY" else 0
    overruns = sum(1 for m in enf.mandates.values() if m["spent_minor"] + m["reserved_minor"] > m["max_aggregate_minor"])
    assert overruns == 0 and enf.mandates["dcm_f000"]["reserved_minor"] == 0
    return {"fuzz_proposals": 100, "allows": allows, "denies": denies, "budget_overruns": overruns, "revoked_mandate_spend": 0}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
