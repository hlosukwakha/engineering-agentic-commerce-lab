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
