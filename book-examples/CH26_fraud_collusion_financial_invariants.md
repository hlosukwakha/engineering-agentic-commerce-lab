# CH26 fraud collusion financial invariants: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 26.8.3 Annotated Reference Listing: Calibrated Out-of-Time Transaction Risk (`models/M07/model.py`)

```python
"""M07: Agent Transaction Risk — Deterministic Rules vs Calibrated Logistic vs Monotonic GBDT.

Enforces strict temporal train/test separation (days 0-55 train, days 56-84 drift test)
and strictly excludes all post-outcome leakage features (disputes, refunds, chargebacks,
reconciliation outcomes).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Strictly pre-authorisation observable features ONLY (zero post-outcome leakage)
FEATURE_NAMES = [
    "log_total_minor",
    "is_cross_border",
    "merchant_trust_m03",
    "merchant_crypto_verified",
    "is_prompt_injection_signal",
    "is_high_autonomy_l3_l4",
    "is_hedonic",
    "is_irreversible_rail",
    "is_vulnerable_consumer",
    "approval_prompts_shown",
]


def extract_feature_matrix(records: List[Dict[str, Any]], include_m03_trust: bool = True) -> np.ndarray:
    rows = []
    for r in records:
        rows.append([
            math.log1p(max(0, r["total_minor"])),
            float(r["is_cross_border"]),
            float(r["merchant_trust_m03"]) if include_m03_trust else 0.5,
            float(r["merchant_crypto_verified"]),
            float(r["is_prompt_injection_signal"]),
            float(r["is_high_autonomy_l3_l4"]),
            float(r["is_hedonic"]),
            float(r["is_irreversible_rail"]),
            float(r["is_vulnerable_consumer"]),
            float(r["approval_prompts_shown"]),
        ])
    return np.array(rows, dtype=float)


def rule_based_risk_baseline(records: List[Dict[str, Any]]) -> np.ndarray:
    """Simple deterministic velocity & fraud-rule scoring baseline."""
    scores = []
    for r in records:
        s = 0.02
        if r["merchant_trust_m03"] < 0.55 or not r["merchant_crypto_verified"]:
            s += 0.32
        if r["is_prompt_injection_signal"]:
            s += 0.28
        if r["is_cross_border"]:
            s += 0.10
        if r["total_minor"] > 20000:
            s += 0.08
        scores.append(min(0.99, s))
    return np.array(scores, dtype=float)


class CalibratedLogisticRiskModel:
    """Interpretable L2 logistic regression with sigmoid probability calibration."""

    def __init__(self, seed: int = 42, include_m03_trust: bool = True):
        self.include_m03_trust = include_m03_trust
        base = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=0.5, class_weight="balanced", random_state=seed, max_iter=500)),
        ])
        self.model = CalibratedClassifierCV(base, method="sigmoid", cv=3)

    def fit(self, records: List[Dict[str, Any]], y: np.ndarray) -> "CalibratedLogisticRiskModel":
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        self.model.fit(X, y)
        return self

    def predict_proba(self, records: List[Dict[str, Any]]) -> np.ndarray:
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        return self.model.predict_proba(X)[:, 1]


class MonotonicGBDTRiskModel:
    """Gradient-boosted decision trees with domain monotonic constraints."""

    def __init__(self, seed: int = 42, include_m03_trust: bool = True):
        self.include_m03_trust = include_m03_trust
        # Monotonic: +1 log_total, +1 cross_border, -1 merchant_trust, -1 crypto_ok, +1 prompt_inj, rest 0
        mono = [1, 1, -1, -1, 1, 0, 0, 0, 0, 0]
        self.model = HistGradientBoostingClassifier(
            max_iter=80,
            max_depth=3,
            learning_rate=0.06,
            min_samples_leaf=15,
            l2_regularization=1.0,
            monotonic_cst=mono,
            random_state=seed,
        )

    def fit(self, records: List[Dict[str, Any]], y: np.ndarray) -> "MonotonicGBDTRiskModel":
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        # Mild class weighting via sample_weight
        pos_w = max(1.0, float((y == 0).sum()) / max(1.0, float((y == 1).sum())))
        sw = np.where(y == 1, min(pos_w, 12.0), 1.0)
        self.model.fit(X, y, sample_weight=sw)
        return self

    def predict_proba(self, records: List[Dict[str, Any]]) -> np.ndarray:
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        return self.model.predict_proba(X)[:, 1]
```

## Example 2

**Book section:** 26.8.4 Annotated Reference Listing: Seeded Financial Invariant PBT (`test_financial_invariants_pbt.py`)

```python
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
```
