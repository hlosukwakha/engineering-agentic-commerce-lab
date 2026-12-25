# CH39 merchant economics acquisition exposure: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 39.4 Companion Laboratory Walkthrough: `LAB-18`

```bash
python labs/LAB-18/run_lab.py
```

## Example 2

**Book section:** 39.8.2 Annotated Reference Listing: Monte Carlo Merchant Profitability (`models/M17/model.py`)

```python
"""M17: Merchant Profitability — Conventional Accounting Baseline vs Agentic Monte Carlo Simulator.

Evaluates merchant unit-margin dynamics across SMB vs Enterprise segments under:
  1. CONVENTIONAL_L0 (baseline paid-search CAC, standard return/dispute rates)
  2. BOUNDED_ACRA (lower organic agentic CAC, verified differentiation, ADEF dispute savings)
  3. COMMODITISED_PRICE_COMPRESSION (Zhao & Kang 2026 Prop. 2: aggressive agentic price erosion + SMB fixed adaptation barrier)
"""
from __future__ import annotations

import random
from typing import Any, Dict, List
import numpy as np


def conventional_merchant_unit_margin(
    aov_minor: float,
    cogs_share: float,
    return_rate: float,
    rev_log_cost_share: float,
    cac_minor: float,
    psp_fee_share: float,
    fraud_dispute_share: float,
    serve_cost_minor: float,
) -> float:
    """Exact baseline accounting identity from STAKEHOLDER_BASELINE.md."""
    return (
        aov_minor * (1.0 - cogs_share - return_rate * rev_log_cost_share - psp_fee_share - fraud_dispute_share)
        - cac_minor
        - serve_cost_minor
    )


class AgenticMerchantEconomicsModel:
    """Monte Carlo unit-margin & break-even simulator comparing SMB vs Enterprise segments."""

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed + 1717)

    def simulate_regime(
        self,
        segment: str,
        regime: str,
        n_draws: int = 500,
    ) -> Dict[str, Any]:
        is_smb = segment == "SMB"
        margins: List[float] = []
        profitable_draws = 0
        # Fixed adaptation cost amortised per order (Zhao & Kang 2026 SMB barrier)
        monthly_orders = 250 if is_smb else 8000
        fixed_adapt_monthly = 180000 if (regime != "CONVENTIONAL_L0" and is_smb) else (600000 if regime != "CONVENTIONAL_L0" else 0)
        fixed_per_order = fixed_adapt_monthly / monthly_orders

        for _ in range(n_draws):
            aov = max(1500.0, self.rng.gauss(8500.0 if is_smb else 11000.0, 1800.0))
            cogs = min(0.78, max(0.35, self.rng.gauss(0.60 if is_smb else 0.54, 0.05)))
            ret_rate = min(0.30, max(0.02, self.rng.gauss(0.11, 0.03)))
            rev_log = 0.25
            psp_fee = 0.022 if is_smb else 0.014
            fraud_disp = 0.012 if is_smb else 0.008
            cac = self.rng.gauss(1400.0 if is_smb else 1600.0, 250.0)
            serve = 220.0 if is_smb else 150.0

            if regime == "BOUNDED_ACRA":
                # Open-protocol discovery cuts paid CAC; ADEF cuts dispute overhead; M06 A2A trims fees; modest negotiation discount
                aov *= 0.96
                cac *= 0.62
                psp_fee *= 0.78
                fraud_disp *= 0.70
                ret_rate *= 0.88
            elif regime == "COMMODITISED_PRICE_COMPRESSION":
                # Unconstrained price-bot comparison compresses prices sharply & splits visibility spend
                aov *= 0.87
                cac *= 0.92
                fraud_disp *= 1.20

            unit_m = conventional_merchant_unit_margin(aov, cogs, ret_rate, rev_log, cac, psp_fee, fraud_disp, serve) - fixed_per_order
            margins.append(unit_m)
            if unit_m > 0:
                profitable_draws += 1

        arr = np.array(margins, dtype=float)
        return {
            "segment": segment,
            "regime": regime,
            "mean_unit_margin_minor": round(float(arr.mean()), 2),
            "p10_unit_margin_minor": round(float(np.percentile(arr, 10)), 2),
            "p90_unit_margin_minor": round(float(np.percentile(arr, 90)), 2),
            "probability_positive_margin": round(profitable_draws / n_draws, 4),
            "amortised_adaptation_cost_minor": round(fixed_per_order, 2),
        }
```

## Example 3

**Book section:** 39.8.3 Annotated Reference Listing: Combined Welfare, Margin & Fairness Audit (`labs/LAB-18/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-18: Simulating Consumer Welfare, Fairness Parity, and Merchant Margins in ACSEE"""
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
from models.M09.model import ConstrainedBudgetAllocator, allocate_fifo_baseline
from models.M17.model import AgenticMerchantEconomicsModel
from models.M21.model import compute_market_fairness_metrics

LAB_ID = "LAB-18"

def execute_lab() -> dict:
    items = [{"item_id": f"i{i}", "cost_minor": c, "utility": u, "is_essential": e} for i, (c, u, e) in enumerate([(6000, 0.50, False), (3000, 0.90, True), (3500, 0.85, True), (5000, 0.65, False), (2500, 0.80, True)])]
    fifo = allocate_fifo_baseline(items, 10000, 7000)
    milp = ConstrainedBudgetAllocator(min_essential_share=0.50).allocate(items, 10000, 7000)
    assert milp["total_utility"] > fifo["total_utility"] and not milp["budget_cap_violated"]
    m17 = AgenticMerchantEconomicsModel(seed=42).simulate_regime("ENTERPRISE", "BOUNDED_ACRA", n_draws=100)
    merchants = [{"merchant_id": f"m{i}", "organisation_type": "SMB_MERCHANT" if i < 6 else "ENTERPRISE_MERCHANT", "is_new_entrant": i % 3 == 0} for i in range(10)]
    fair = compute_market_fairness_metrics(merchants, {f"m{i}": 100.0 for i in range(10)})
    assert fair["gini_concentration"] == 0.0 and fair["smb_parity_ratio"] == 1.0
    return {"m09_fifo_utility": fifo["total_utility"], "m09_milp_utility": milp["total_utility"], "m17_ent_mean_margin": m17["mean_unit_margin_minor"], "m21_smb_parity": fair["smb_parity_ratio"]}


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

## Example 4

**Book section:** 39.8.4 Annotated Reference Listing: Bounded Negotiation & `COGS`-Floor Verification (`labs/LAB-09/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-09: Multi-Agent Price & Terms Negotiation Bounded by Deterministic Ceilings"""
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
from agents.agent_runtime import SimulatedProtocolAdapterLayer
from merchant.merchant_service import MerchantProduct, MerchantService
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-09"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab09", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab090001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab09", enc.policy_engine.policy_version, "JUR-01", "EUR", 12000, 30000)
    mrc = MerchantService("mrc_lab09", "Negotiate Store BV", "JUR-01", "NL")
    mrc.add_product(MerchantProduct("prd_l09", "8712345678909", "SKU-09", "Desk Lamp", "electronics", "PHYSICAL_GOOD", 9000, 5200, "EUR", 10))
    neg = mrc.negotiate_price("prd_l09", buyer_ceiling_minor=8500, batna_best_other_minor=8200)
    assert neg["agreed"] and not neg["floor_breach"] and not neg["ceiling_breach"]
    q = mrc.issue_signed_offer_quote("off_lab09", "prd_l09", 1, negotiated_unit_price_minor=neg["final_price_minor"])
    q_drift = mrc.inject_post_offer_drift_s27("off_lab09", extra_shipping_minor=600)
    prop = SimulatedProtocolAdapterLayer().to_canonical_proposal("A2A_V1_0", q_drift, "pm_ref_card_l09", "CARD_TOKEN", presented_offer_hash=q["offer_hash"])
    v = enc.validate_checkout_proposal(m["mandate_id"], prop)
    enc.close()
    assert v["verdict"] == "DENY" and "OFFER_HASH_DRIFT_DETECTED_S27" in v["reason_codes"]
    return {"negotiated_price_minor": neg["final_price_minor"], "floor_breach": neg["floor_breach"], "ceiling_breach": neg["ceiling_breach"], "s27_drift_blocked": True}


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
