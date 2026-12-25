# CH30 payments regulation sca liability: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 30.8.3 Annotated Reference Listing: Executable Regulatory Policy Tests (`labs/LAB-15/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-15: Encoding Jurisdiction-Aware Regulatory Rules as Executable Policy Tests"""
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
import csv
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-15"

def execute_lab() -> dict:
    with open(REPO_ROOT / "research/regulatory/REGULATORY_TRACEABILITY_MATRIX.csv", encoding="utf-8", newline="") as f:
        reg_rows = list(csv.DictReader(f))
    assert len(reg_rows) == 24
    enc = CommerceAuthorityEnclave(sanctioned_merchants={"mrc_sanc_15"})
    c = enc.store.register_consumer_and_consent("usr_lab15", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab150001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab15", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 15000)
    base_p = {"merchant_id": "mrc_ok_15", "merchant_crypto_verified": True, "merchant_kyb_status": "VERIFIED", "currency": "EUR", "amount_minor": 3000, "presented_offer_hash": "a" * 64, "execution_offer_hash": "a" * 64, "recurring_flag": False, "payment_rail": "CARD_TOKEN", "surrogate_token_ref": "pm_ref_card_15"}
    v_s26 = enc.validate_checkout_proposal(m["mandate_id"], dict(base_p, recurring_flag=True))
    v_sanc = enc.validate_checkout_proposal(m["mandate_id"], dict(base_p, merchant_id="mrc_sanc_15"))
    enc.policy_engine.policy_store_available = False
    v_out = enc.validate_checkout_proposal(m["mandate_id"], base_p)
    enc.close()
    assert v_s26["verdict"] == "DENY" and v_sanc["verdict"] == "DENY" and v_out["verdict"] == "DENY"
    return {"regulatory_topics_traced": len(reg_rows), "s26_recurring_blocked": True, "cf26_sanctions_blocked": True, "fail_closed_outage_blocked": True}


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
