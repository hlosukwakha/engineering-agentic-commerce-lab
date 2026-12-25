#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-06: Protocol Adapter Harness: Mapping ACP/AP2/UCP Payloads to Canonical DCM"""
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

LAB_ID = "LAB-06"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab06", "JUR-01", "NL", "EUR", preferred_rail="CARD_TOKEN")
    m = enc.store.mint_mandate("dcm_lab060001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab06", enc.policy_engine.policy_version, "JUR-01", "EUR", 10000, 30000)
    mrc = MerchantService("mrc_lab06", "OpenProto Shop", "JUR-01", "NL")
    mrc.add_product(MerchantProduct("prd_l06", "8712345678906", "SKU-06", "USB-C Hub", "electronics", "PHYSICAL_GOOD", 4000, 2200, "EUR", 20))
    q = mrc.issue_signed_offer_quote("off_lab06", "prd_l06", 1)
    adapter = SimulatedProtocolAdapterLayer()
    verdicts = {}
    for dialect in adapter.supported_dialects:
        prop = adapter.to_canonical_proposal(dialect, q, "pm_ref_card_lab06", "CARD_TOKEN")
        assert prop["adapter_implementation_mode"] == "SIMULATED_ADAPTER_LABELLED"
        v = enc.validate_checkout_proposal(m["mandate_id"], prop)
        assert v["verdict"] == "ALLOW"
        verdicts[dialect] = v["verdict"]
    enc.close()
    return {"dialects_mapped_and_validated": len(verdicts), "verdicts": verdicts, "adapter_mode": adapter.implementation_mode}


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
