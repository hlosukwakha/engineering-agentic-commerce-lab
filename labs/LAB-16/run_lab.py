#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-16: Generating & Verifying Tamper-Evident ADEF Transaction Evidence Bundles"""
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
from models.M15.model import ADEFDisputeAssistant
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-16"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab16", "JUR-01", "NL", "EUR", preferred_rail="CARD_TOKEN")
    m = enc.store.mint_mandate("dcm_lab160001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab16", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 20000)
    off = enc.store.register_merchant_and_offer("mrc_l16", c["consumer_id"], "ses_l16", "off_l16", "prd_l16", 3500, 300, 200)
    prop = {"merchant_id": "mrc_l16", "merchant_crypto_verified": True, "merchant_kyb_status": "VERIFIED", "currency": "EUR", "amount_minor": 4000, "presented_offer_hash": off["offer_hash"], "execution_offer_hash": off["offer_hash"], "recurring_flag": False, "payment_rail": "CARD_TOKEN", "surrogate_token_ref": "pm_ref_card_l16"}
    c1 = enc.reserve_and_commit_checkout(m["mandate_id"], off["offer_id"], prop, "idem_l16_1", "res_l16_1", "ord_l16_1", "pay_l16_1", "pauth_l16_1", "adef_lab16001")
    c2 = enc.reserve_and_commit_checkout(m["mandate_id"], off["offer_id"], prop, "idem_l16_2", "res_l16_2", "ord_l16_2", "pay_l16_2", "pauth_l16_2", "adef_lab16002")
    chain = enc.store.verify_adef_hash_chain()
    enc.close()
    assert c1["ok"] and c2["ok"] and chain["chain_valid"] and chain["bundles_verified"] == 2
    chk = ADEFDisputeAssistant().verify_bundle({"order_id": "ord_t", "intent_sha256": "a"*64, "mandate_sha256": "b"*64, "offer_hash": "c"*64, "approved_offer_hash": "c"*64, "psp_receipt_ref": "r1", "policy_version": "pol_1.0.1", "requires_pod": True, "pod_sha256": None, "prev_record_sha256": "0"*64, "bundle_sha256": "9"*64, "completeness_status": "PARTIAL_EVIDENCE_GAP_S21", "store_private_cot": True})
    assert chk["tampering_detected"] and chk["evidence_gap_s21"] and chk["private_cot_violation"]
    return {"chained_bundles_verified": chain["bundles_verified"], "chain_valid": True, "tamper_gap_cot_all_caught": True}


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
