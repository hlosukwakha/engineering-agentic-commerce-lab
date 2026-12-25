# CH22 settlement reconciliation fulfilment subscriptions: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 22.5 Companion Laboratory Walkthrough: `LAB-11`

```bash
python labs/LAB-11/run_lab.py
```

## Example 2

**Book section:** Concrete Code Walkthrough: `reconcile_merchant_order_s29()` (`Scenario S29`)

```python
# Exact reconciliation invariant in MultiRailPSPService.reconcile_merchant_order_s29()
variance_minor = psp_reported_settled_minor - merchant_expected_minor
matched = (variance_minor == 0)
status = "MATCHED" if matched else "DISCREPANCY_OPEN_S29"
payout_frozen = not matched   # Automatically halts merchant settlement release!
```

## Example 3

**Book section:** 22.8.5 Annotated Reference Listing: Multi-Rail Timeout, Failover & Reconciliation (`labs/LAB-11/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-11: Multi-Rail Payment Routing, Timeout Uncertainty, and Reconciliation"""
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
from psp.psp_service import MultiRailPSPService

LAB_ID = "LAB-11"

def execute_lab() -> dict:
    psp = MultiRailPSPService()
    tok = psp.vault.tokenise_instrument("usr_lab11", "OPEN_BANKING_VRP", "NL91ABNA0417164311")
    # S11 timeout + poll + S10 idempotent retry
    t1 = psp.initiate_payment("pay_l11_s11", "ord_l11_1", "idem_l11_1", tok, ["OPEN_BANKING_VRP"], 3500, "EUR", inject_timeout_s11=True)
    assert t1["status"] == "PENDING_UNCERTAIN"
    t1_dup = psp.initiate_payment("pay_l11_dup", "ord_l11_1", "idem_l11_1", tok, ["OPEN_BANKING_VRP"], 3500, "EUR")
    assert t1_dup["idempotent_replay"]
    polled = psp.poll_uncertain_payment_s11("pay_l11_s11")
    assert polled["status"] == "SETTLED"
    # S12 failover on soft decline
    psp.rail_soft_decline_once.add("OPEN_BANKING_VRP")
    fo = psp.initiate_payment("pay_l11_s12", "ord_l11_2", "idem_l11_2", tok, ["OPEN_BANKING_VRP", "CARD_TOKEN"], 4000, "EUR")
    assert fo["ok"] and fo["failover_used_s12"] and fo["rail"] == "CARD_TOKEN"
    # S29 reconciliation discrepancy
    psp.capture_card_payment("pay_l11_s12", 4000, inject_recon_variance_minor_s29=50)
    recon = psp.reconcile_merchant_order_s29("pay_l11_s12", 4000)
    assert not recon["matched"] and recon["variance_minor"] == 50
    return {"s11_polled_status": polled["status"], "s12_failover_rail": fo["rail"], "s29_variance_minor": recon["variance_minor"]}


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
