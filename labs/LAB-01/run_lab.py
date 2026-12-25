#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-01: Baseline Conventional Checkout State Machine & Cost Ledger"""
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
from merchant.merchant_service import MerchantProduct, MerchantService
from models.M17.model import conventional_merchant_unit_margin
from models.M18.model import evaluate_psp_portfolio
from psp.psp_service import MultiRailPSPService
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-01"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    psp = MultiRailPSPService()
    mrc = MerchantService("mrc_lab01", "Conventional Shop BV", "JUR-01", "NL")
    mrc.add_product(MerchantProduct("prd_01", "8712345678901", "SKU-01", "Coffee Maker", "electronics", "PHYSICAL_GOOD", 8000, 4600, "EUR", 15))
    cons = enc.store.register_consumer_and_consent("usr_lab01", "JUR-01", "NL", "EUR", preferred_rail="CARD_TOKEN")
    tok = psp.vault.tokenise_instrument("usr_lab01", "CARD_TOKEN", "4111111111110001")
    q = mrc.issue_signed_offer_quote("off_lab01", "prd_01", 1)
    assert q["ok"]
    auth = psp.initiate_payment("pay_lab01", "ord_lab01", "idem_lab01", tok, ["CARD_TOKEN"], q["total_minor"], "EUR")
    assert auth["status"] == "AUTHORISED"
    cap = psp.capture_card_payment("pay_lab01", q["total_minor"])
    assert cap["status"] == "CAPTURED"
    m17_margin = round(conventional_merchant_unit_margin(q["total_minor"], 0.56, 0.10, 0.25, 1400.0, 0.022, 0.010, 200.0), 2)
    m18_card = evaluate_psp_portfolio(100000, 9000.0, {"CARD_TOKEN": 1.0, "INSTANT_A2A": 0.0, "MOBILE_MONEY": 0.0}, 0.008)
    led = enc.store.verify_ledger_conservation()
    enc.close()
    assert led["balanced"]
    return {"card_capture_status": cap["status"], "captured_minor": cap["captured_minor"], "m17_unit_margin_minor": m17_margin, "m18_card_net_margin": m18_card["net_margin_minor"], "ledger_balanced": led["balanced"]}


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
