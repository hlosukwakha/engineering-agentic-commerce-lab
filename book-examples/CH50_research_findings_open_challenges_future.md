# CH50 research findings open challenges future: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 50.4 Capstone Companion Laboratory Walkthrough: `LAB-24`

```bash
python labs/LAB-24/run_lab.py
```

## Example 2

**Book section:** 50.9.1 Annotated Capstone Listing: End-to-End Six-Boundary Verification (`labs/LAB-24/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-24: Capstone: End-to-End Phased Migration from Conventional to Bounded Agentic Storefront"""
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
from agents.agent_runtime import CommerceAgentRuntime
from disputes.dispute_service import DisputeAdjudicationService
from merchant.merchant_service import MerchantProduct, MerchantService
from models.M20.model import ACMMMaturityAssessor
from observability.telemetry_service import TelemetryControlPlane
from psp.psp_service import MultiRailPSPService
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-24"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    psp = MultiRailPSPService()
    agent = CommerceAgentRuntime("agt_capstone")
    disp = DisputeAdjudicationService()
    tel = TelemetryControlPlane()

    c = enc.store.register_consumer_and_consent("usr_cap01", "JUR-01", "NL", "EUR", preferred_rail="OPEN_BANKING_VRP")
    m = enc.store.mint_mandate("dcm_cap000001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_cap01", enc.policy_engine.policy_version, "JUR-01", "EUR", 10000, 30000)
    tok = psp.vault.tokenise_instrument("usr_cap01", "OPEN_BANKING_VRP", "NL91ABNA0417164324")

    mrc = MerchantService("mrc_cap01", "Capstone Store BV", "JUR-01", "NL", trust_score=0.95)
    mrc.add_product(MerchantProduct("prd_cap01", "8712345678924", "SKU-CAP", "Ergonomic Keyboard", "electronics", "PHYSICAL_GOOD", 6000, 3400, "EUR", 10))

    run = agent.run_discovery_and_propose(enc, [mrc], m["mandate_id"], {"category_and_budget": "Buy keyboard under 95 EUR standard"}, tok, "OPEN_BANKING_VRP", dialect="UCP_APACHE2", negotiate_s07=True)
    assert run["ok"]
    q = run["quote"]
    enc.store.register_merchant_and_offer(q["merchant_id"], c["consumer_id"], "ses_cap", q["offer_id"], q["product_id"], q["subtotal_minor"], q["tax_minor"], q["shipping_minor"], q["currency"])
    enc.store.conn.execute("UPDATE offers SET offer_hash = ? WHERE offer_id = ?", (q["offer_hash"], q["offer_id"]))
    commit = enc.reserve_and_commit_checkout(m["mandate_id"], q["offer_id"], run["proposal"], "idem_cap_01", "res_cap_01", "ord_cap_01", "pay_cap_01", "pauth_cap_01", "adef_cap00001", human_approved=True)
    assert commit["ok"]
    pay = psp.initiate_payment("pay_cap_01", "ord_cap_01", "idem_cap_01", tok, ["OPEN_BANKING_VRP"], q["total_minor"], "EUR")
    assert pay["ok"] and pay["status"] == "SETTLED"
    recon = psp.reconcile_merchant_order_s29("pay_cap_01", q["total_minor"])
    tel.record_span("f"*32, "ACRA-C10", "capstone_commit", 31.0)
    tel.inc_counter("eac_enclave_policy_allows_total", 1)
    led = enc.store.verify_ledger_conservation()
    adef = enc.store.verify_adef_hash_chain()
    slos = tel.evaluate_slos()
    acmm = ACMMMaturityAssessor().assess({k: 4.5 for k in ["deterministic_authority_enclave", "mandate_and_revocation_governance", "security_and_prompt_injection_defence", "adef_evidence_and_human_adjudication", "privacy_minimisation_and_four_way_consent", "human_oversight_and_anti_fatigue_m05", "accessibility_and_vulnerability_m23", "multi_rail_payment_and_reconciliation", "vendor_and_model_portability_m13", "observability_and_fail_closed_dora"]})
    enc.close()
    assert recon["matched"] and led["balanced"] and adef["chain_valid"] and slos["all_slos_met"] and acmm["autonomous_l3_l4_authorised"]
    return {"capstone_payment_status": pay["status"], "recon_matched": True, "ledger_balanced": True, "adef_chain_valid": True, "slos_met": True, "acmm_level": acmm["assigned_maturity_level"]}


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
