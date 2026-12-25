"""Randomized Property-Based & Concurrency Stress Suite for FIN-INV-01..FIN-INV-09 (Stage 08).

Executes 520 deterministic seeded randomized cases across all nine mandatory Section 15
financial integrity invariants directly against the Stage 07 Reference Platform.
"""
from __future__ import annotations

import hashlib
import random
import sys
import threading
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from psp.psp_service import MultiRailPSPService  # noqa: E402
from shared.enclave_service import CommerceAuthorityEnclave  # noqa: E402


class TestFinancialIntegrityInvariantsPBT(unittest.TestCase):
    def test_pbt_fin_inv_01_02_04_05_06_09_enclave_300_randomized_cases(self):
        rng = random.Random(20260801)
        enc = CommerceAuthorityEnclave(sanctioned_merchants={"mrc_sanc_01"})
        try:
            c = enc.store.register_consumer_and_consent("usr_pbt_01", "JUR-01", "NL", "EUR", preferred_rail="CARD_TOKEN")
            mandates = []
            for idx in range(10):
                per_tx = rng.choice([3000, 5000, 8000])
                agg = per_tx * rng.choice([2, 3, 4])
                m = enc.store.mint_mandate(
                    f"dcm_pbt0000{idx}", c["consumer_id"], "agt_shopper_01",
                    c["auth_proof_ref"], c["data_consent_receipt_id"], f"pcr_pbt_{idx}",
                    enc.policy_engine.policy_version, "JUR-01", "EUR", per_tx, agg,
                    valid_from="2026-10-01T00:00:00Z", valid_until="2027-02-01T00:00:00Z",
                )
                mandates.append(m["mandate_id"])

            # Pre-revoke 2 mandates to continuously test FIN-INV-02
            revoked_set = {mandates[0], mandates[1]}
            for rm in revoked_set:
                enc.store.transition_mandate_status(rm, "REVOKED")

            seen_order_keys = set()
            valid_commits = 0
            # Run 300 randomized proposals spanning valid, over-cap, revoked, expired, drift, sanctions, recurring, raw-PAN, outage, HITL, duplicates
            for k in range(300):
                mid = rng.choice(mandates)
                amt = rng.randint(500, 12000)
                sub = max(100, int(amt * 0.80))
                tax = int(amt * 0.15)
                ship = amt - sub - tax
                off = enc.store.register_merchant_and_offer(
                    "mrc_ok_01", c["consumer_id"], f"ses_pbt_{k}", f"off_pbt_{k}", f"prd_pbt_{k}",
                    sub, tax, ship, "EUR",
                )

                fault = rng.choices(
                    ["NONE", "OVER_CAP", "EXPIRED", "DRIFT", "SANCTIONS", "RECURRING", "RAW_PAN", "UNVERIFIED", "OUTAGE", "HITL_UNAPPROVED", "DUPLICATE"],
                    weights=[0.35, 0.08, 0.06, 0.07, 0.06, 0.06, 0.06, 0.06, 0.05, 0.07, 0.08],
                )[0]

                now_utc = "2027-06-01T00:00:00Z" if fault == "EXPIRED" else "2026-12-24T12:00:00Z"
                prop = {
                    "merchant_id": "mrc_sanc_01" if fault == "SANCTIONS" else "mrc_ok_01",
                    "merchant_crypto_verified": fault != "UNVERIFIED",
                    "merchant_kyb_status": "VERIFIED",
                    "currency": "EUR",
                    "amount_minor": amt + 15000 if fault == "OVER_CAP" else amt,
                    "presented_offer_hash": off["offer_hash"],
                    "execution_offer_hash": ("f" * 64) if fault == "DRIFT" else off["offer_hash"],
                    "recurring_flag": fault == "RECURRING",
                    "payment_rail": "CARD_TOKEN",
                    "surrogate_token_ref": "4111111111111111" if fault == "RAW_PAN" else "pm_ref_card_pbt",
                    "user_explicit_hitl_lock": fault == "HITL_UNAPPROVED",
                }
                idem = f"idem_pbt_{k - 1}" if (fault == "DUPLICATE" and k > 0) else f"idem_pbt_{k}"

                enc.policy_engine.policy_store_available = (fault != "OUTAGE")
                res = enc.reserve_and_commit_checkout(
                    mid, off["offer_id"], prop, idem, f"res_pbt_{k}", f"ord_pbt_{k}",
                    f"pay_pbt_{k}", f"pauth_pbt_{k}", f"adef_pbt{k:05d}",
                    human_approved=False, now_utc=now_utc,
                )
                enc.policy_engine.policy_store_available = True

                # Assertions on every fault class (FIN-INV-01, 02, 04, 05)
                if mid in revoked_set or fault in {"OVER_CAP", "EXPIRED", "DRIFT", "SANCTIONS", "RECURRING", "RAW_PAN", "UNVERIFIED", "OUTAGE", "HITL_UNAPPROVED"}:
                    self.assertFalse(res["ok"], f"Case {k} ({fault}, mid={mid}) MUST fail closed!")
                elif res["ok"] and not res.get("idempotent_replay"):
                    self.assertNotIn(idem, seen_order_keys, "FIN-INV-04 duplicate commit!")
                    seen_order_keys.add(idem)
                    valid_commits += 1

            # Verify FIN-INV-02, 03, 06, 09 across ALL 10 mandates & entire ledger/ADEF chain
            for mid in mandates:
                m_cur = enc.store.get_mandate(mid)
                self.assertLessEqual(m_cur["spent_minor"] + m_cur["reserved_minor"], m_cur["max_aggregate_minor"], "FIN-INV-03 breach!")
                if mid in revoked_set:
                    self.assertEqual(m_cur["spent_minor"], 0, "FIN-INV-02 revoked spend breach!")
                    self.assertEqual(m_cur["reserved_minor"], 0)

            led = enc.store.verify_ledger_conservation()
            self.assertTrue(led["balanced"], f"FIN-INV-06 ledger imbalance: {led}")
            self.assertEqual(led["foreign_key_violations"], 0)

            adef = enc.store.verify_adef_hash_chain()
            self.assertTrue(adef["chain_valid"], f"FIN-INV-09 ADEF chain error: {adef}")
            self.assertEqual(adef["bundles_verified"], valid_commits)
            self.assertGreater(valid_commits, 10)
        finally:
            enc.close()

    def test_pbt_fin_inv_03_multithreaded_concurrent_bursts_50_proposals(self):
        rng = random.Random(20260802)
        enc = CommerceAuthorityEnclave()
        try:
            c = enc.store.register_consumer_and_consent("usr_conc_01", "JUR-01", "NL", "EUR")
            off = enc.store.register_merchant_and_offer("mrc_conc", c["consumer_id"], "ses_c", "off_c", "prd_c", 2000, 200, 100)
            for round_idx in range(5):
                cap = rng.choice([7000, 9000, 11000])
                m = enc.store.mint_mandate(
                    f"dcm_conc000{round_idx}", c["consumer_id"], "agt_shopper_01",
                    c["auth_proof_ref"], c["data_consent_receipt_id"], f"pcr_c_{round_idx}",
                    enc.policy_engine.policy_version, "JUR-01", "EUR", 4000, cap,
                )
                barrier = threading.Barrier(10)
                amts = [rng.choice([1500, 2000, 2500, 3000]) for _ in range(10)]
                def worker(i: int, mid=m["mandate_id"], r_i=round_idx, amounts=amts):
                    barrier.wait()
                    enc.store.reserve_budget_atomic(mid, f"res_c_{r_i}_{i}", f"idem_c_{r_i}_{i}", amounts[i], "EUR", off["offer_hash"])
                threads = [threading.Thread(target=worker, args=(i,)) for i in range(10)]
                for t in threads: t.start()
                for t in threads: t.join()
                m_end = enc.store.get_mandate(m["mandate_id"])
                self.assertLessEqual(m_end["spent_minor"] + m_end["reserved_minor"], cap, f"Round {round_idx} concurrent overrun!")
        finally:
            enc.close()

    def test_pbt_fin_inv_06_07_08_psp_170_randomized_card_a2a_mobile_cases(self):
        rng = random.Random(20260803)
        psp = MultiRailPSPService()
        toks = {
            "CARD_TOKEN": psp.vault.tokenise_instrument("usr_p", "CARD_TOKEN", "4111111111118888"),
            "OPEN_BANKING_VRP": psp.vault.tokenise_instrument("usr_p", "OPEN_BANKING_VRP", "NL91ABNA00000001"),
            "MOBILE_MONEY": psp.vault.tokenise_instrument("usr_p", "MOBILE_MONEY", "+254700008888"),
        }

        for k in range(170):
            rail = rng.choice(["CARD_TOKEN", "OPEN_BANKING_VRP", "MOBILE_MONEY"])
            amt = rng.randint(500, 15000)
            is_to = rng.random() < 0.20
            pid = f"pay_pbt_{k:04d}"
            p = psp.initiate_payment(pid, f"ord_pbt_{k:04d}", f"idem_pbt_{k:04d}", toks[rail], [rail], amt, "EUR", inject_timeout_s11=is_to)

            # Duplicate retry check (FIN-INV-04)
            p_dup = psp.initiate_payment(f"{pid}_d", f"ord_pbt_{k:04d}", f"idem_pbt_{k:04d}", toks[rail], [rail], amt, "EUR")
            self.assertTrue(p_dup["idempotent_replay"])

            if is_to:
                self.assertEqual(p["status"], "PENDING_UNCERTAIN")
                p = psp.poll_uncertain_payment_s11(pid)
                self.assertEqual(p["status"], "SETTLED")
            elif rail == "CARD_TOKEN":
                if rng.random() < 0.25:
                    # Void path -> capture must subsequently fail (FIN-INV-06 mutual exclusion)
                    self.assertTrue(psp.void_card_authorisation(pid)["ok"])
                    self.assertFalse(psp.capture_card_payment(pid, amt)["ok"])
                    continue
                else:
                    # Capture path -> over-capture & void must fail
                    cap_amt = rng.randint(100, amt)
                    self.assertTrue(psp.capture_card_payment(pid, cap_amt)["ok"])
                    self.assertFalse(psp.capture_card_payment(pid, amt - cap_amt + 1)["ok"])
                    self.assertFalse(psp.void_card_authorisation(pid)["ok"])

            # Refund invariants (FIN-INV-08): AML original-rail lock + sum(refunds) <= captured
            cur_pay = psp.payments_by_id[pid]
            cap_val = cur_pay["captured_minor"]
            self.assertLessEqual(cap_val, cur_pay["authorised_minor"])
            self.assertFalse(psp.refund_payment(pid, f"r_aml_{k}", f"ir_aml_{k}", min(100, cap_val), return_to_original_rail=False)["ok"])
            r1 = rng.randint(1, cap_val)
            self.assertTrue(psp.refund_payment(pid, f"r1_{k}", f"ir1_{k}", r1, return_to_original_rail=True)["ok"])
            # Over-refund MUST fail
            self.assertFalse(psp.refund_payment(pid, f"rover_{k}", f"irover_{k}", cap_val - r1 + 1, return_to_original_rail=True)["ok"])
            self.assertLessEqual(psp.payments_by_id[pid]["refunded_minor"], cap_val)

            # Reconciliation check (FIN-INV-07)
            recon = psp.reconcile_merchant_order_s29(pid, cap_val)
            self.assertTrue(recon["matched"])


if __name__ == "__main__":
    unittest.main()
