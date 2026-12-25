#!/usr/bin/env python3
"""Deterministic Seeded Synthetic Commerce Ecosystem Generator (EAC-2026, Stage 05).

Populates all 34 canonical tables defined in data/schemas/canonical_ddl.sql with
realistic class imbalance, correlated attributes, missing values, seasonality,
distribution drift, and explicit failure injection across small/medium/large
configurations. Strictly zero real PII or real payment credentials.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DDL_PATH = REPO_ROOT / "data/schemas/canonical_ddl.sql"

CONFIG_SPECS: Dict[str, Dict[str, int]] = {
    "small": {"consumers": 80, "merchants": 20, "products_per_merchant": 6, "sessions": 240},
    "medium": {"consumers": 350, "merchants": 50, "products_per_merchant": 8, "sessions": 1200},
    "large": {"consumers": 1500, "merchants": 120, "products_per_merchant": 10, "sessions": 5000},
}

# Verified 11 jurisdictions from Stage 03 (JUR-01..JUR-11)
JURISDICTIONS: List[Tuple[str, str, str, str, str, int, int, int, float]] = [
    # code, iso2, name, role, currency, withdrawal_days, sca, residency, weight
    ("JUR-01", "NL", "European Union & EEA", "PRIMARY_REFERENCE", "EUR", 14, 1, 1, 0.38),
    ("JUR-02", "GB", "United Kingdom", "COMPARATIVE", "GBP", 14, 1, 0, 0.10),
    ("JUR-03", "US", "United States", "COMPARATIVE", "USD", 0, 0, 0, 0.12),
    ("JUR-04", "CA", "Canada", "COMPARATIVE", "CAD", 0, 0, 0, 0.04),
    ("JUR-05", "AU", "Australia", "COMPARATIVE", "AUD", 0, 0, 0, 0.04),
    ("JUR-06", "KE", "Kenya", "COMPARATIVE_EMERGING", "KES", 0, 1, 0, 0.08),
    ("JUR-07", "NG", "Nigeria", "COMPARATIVE_EMERGING", "NGN", 0, 1, 1, 0.07),
    ("JUR-08", "ZA", "South Africa", "COMPARATIVE_EMERGING", "ZAR", 7, 1, 0, 0.04),
    ("JUR-09", "SG", "Singapore", "COMPARATIVE", "SGD", 0, 1, 0, 0.03),
    ("JUR-10", "IN", "India", "COMPARATIVE_EMERGING", "INR", 0, 1, 1, 0.07),
    ("JUR-11", "JP", "Japan", "COMPARATIVE", "JPY", 8, 1, 0, 0.03),
]

CATEGORIES = [
    ("groceries", "5411", "PHYSICAL_GOOD", 0, 1800, 6500),
    ("household_essentials", "5311", "PHYSICAL_GOOD", 0, 1200, 5500),
    ("electronics", "5732", "PHYSICAL_GOOD", 0, 4500, 45000),
    ("apparel", "5651", "PHYSICAL_GOOD", 1, 2500, 18000),
    ("digital_media", "5815", "DIGITAL_GOOD", 1, 500, 4000),
    ("cloud_subscriptions", "5734", "SUBSCRIPTION", 0, 900, 5000),
    ("travel_services", "4722", "COMMERCIAL_SERVICE", 1, 8000, 60000),
]

DISPUTE_TYPES = [
    ("DSP-01", "UNAUTHORISED_TRANSACTION"),
    ("DSP-02", "MANDATE_VIOLATION"),
    ("DSP-03", "MISINTERPRETED_INTENT"),
    ("DSP-04", "INCORRECT_PRODUCT_SELECTION"),
    ("DSP-05", "INCORRECT_AMOUNT"),
    ("DSP-06", "DUPLICATE_PAYMENT"),
    ("DSP-07", "FRAUDULENT_MERCHANT"),
    ("DSP-08", "NON_DELIVERY"),
    ("DSP-09", "DEFECTIVE_PRODUCT"),
    ("DSP-10", "MISLEADING_INFORMATION"),
    ("DSP-11", "SUBSCRIPTION_DISPUTE"),
    ("DSP-12", "FAILED_REFUND"),
    ("DSP-13", "AGENT_ERROR"),
    ("DSP-14", "MODEL_PROVIDER_FAILURE"),
    ("DSP-15", "CONFLICTING_INSTRUCTIONS"),
    ("DSP-16", "PAYMENT_EXECUTION_ERROR"),
    ("DSP-17", "INCOMPLETE_EVIDENCE_S21"),
]

BASE_EPOCH = datetime(2026, 10, 1, 8, 0, 0, tzinfo=timezone.utc)


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def _weighted_choice(rng: random.Random, items: List[Any], weights: List[float]) -> Any:
    return rng.choices(items, weights=weights, k=1)[0]


def generate_ecosystem(
    config: str = "small",
    seed: int = 42,
    db_path: Optional[Path] = None,
) -> Tuple[sqlite3.Connection, Dict[str, Any]]:
    """Build a deterministic seeded canonical commerce database populating all 34 tables."""
    if config not in CONFIG_SPECS:
        raise ValueError(f"Unsupported config '{config}'. Choose from {sorted(CONFIG_SPECS)}")

    spec = CONFIG_SPECS[config]
    rng = random.Random(seed)

    conn = sqlite3.connect(str(db_path) if db_path else ":memory:")
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.executescript(DDL_PATH.read_text(encoding="utf-8"))

    # 1. Jurisdictions & Policy Versions
    jur_codes = [j[0] for j in JURISDICTIONS]
    jur_weights = [j[8] for j in JURISDICTIONS]
    jur_map = {j[0]: j for j in JURISDICTIONS}

    for code, iso2, name, role, cur, wdays, sca, res, _ in JURISDICTIONS:
        conn.execute(
            "INSERT INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?)",
            (code, iso2, name, role, cur, wdays, sca, res, "2026-10-01T00:00:00Z"),
        )
        pol_ver = f"pol_1.0.{int(code.split('-')[1])}"
        conn.execute(
            "INSERT INTO policy_versions VALUES (?,?,?,?,?,?,?,?)",
            (pol_ver, code, "OPA_REGO", _sha256(f"{pol_ver}:{seed}"), 1, "2026-10-01T00:00:00Z", None, "2026-10-01T00:00:00Z"),
        )

    # 2. Agent Identities, Capabilities & Model Versions
    agents = [
        ("agt_cons_01", "CONSUMER_AGENT", "open-eac-runtime", "OAUTH_DPOP_RFC9449", "owner_consumer_runtime"),
        ("agt_cons_02", "CONSUMER_AGENT", "mobile-wallet-agent", "W3C_VC", "owner_mobile_runtime"),
        ("agt_cons_03", "CONSUMER_AGENT", "browser-assistant", "VISA_TAP_JWS", "owner_browser_runtime"),
        ("agt_mrc_01", "MERCHANT_AGENT", "merchant-neg-engine", "A2A_SIGNED_AGENT_CARD", "owner_merchant_ops"),
        ("agt_plt_01", "PLATFORM_AGENT", "marketplace-router", "A2A_SIGNED_AGENT_CARD", "owner_platform_ops"),
        ("agt_ful_01", "FULFILMENT_AGENT", "carrier-monitor", "OAUTH_DPOP_RFC9449", "owner_logistics_ops"),
    ]
    cap_idx = 1
    for aid, role, prov, cred, owner in agents:
        conn.execute(
            "INSERT INTO agent_identities VALUES (?,?,?,?,?,?,?,?)",
            (aid, role, prov, cred, _sha256(f"pk:{aid}")[:32], "ACTIVE", owner, "2026-10-01T00:00:00Z"),
        )
        verbs = (
            ["DISCOVER", "COMPARE", "ASSEMBLE_CART", "NEGOTIATE", "PROPOSE_CHECKOUT", "INITIATE_PAYMENT", "TRACK_ORDER", "CANCEL_PRE_DISPATCH", "INITIATE_RETURN", "REQUEST_REFUND", "OPEN_DISPUTE"]
            if role == "CONSUMER_AGENT"
            else ["DISCOVER", "NEGOTIATE", "TRACK_ORDER"]
        )
        for v in verbs:
            proto = "A2A" if v == "NEGOTIATE" else "MCP"
            conn.execute(
                "INSERT INTO agent_capabilities VALUES (?,?,?,?,?,?,?)",
                (f"cap_{cap_idx:04d}", aid, v, "L4" if v == "NEGOTIATE" else "L3", 0, proto, "2026-10-01T00:00:00Z"),
            )
            cap_idx += 1

    models = [
        ("mdl_mock_v1", "offline-mock-primary", "eac-offline", "deterministic-mock-1", "1.0.0", 1, "EU-CENTRAL", "NOMINAL", 0),
        ("mdl_mock_v2", "offline-mock-secondary", "eac-offline", "deterministic-mock-2", "1.1.0", 1, "EU-WEST", "NOMINAL", 120),
        ("mdl_drift_v3", "offline-mock-drifting", "eac-offline", "deterministic-drift-sim", "2.0.0", 1, "US-EAST", "DRIFT_WARNING", 350),
    ]
    for m in models:
        conn.execute("INSERT INTO model_versions VALUES (?,?,?,?,?,?,?,?,?,?)", (*m, "2026-10-01T00:00:00Z"))

    # 3. Consumers & Preferences (Correlated with Jurisdiction, Inclusion & Vulnerability)
    consumers_info: List[Dict[str, Any]] = []
    for i in range(1, spec["consumers"] + 1):
        cid = f"usr_s{seed}_{i:05d}"
        jcode = _weighted_choice(rng, jur_codes, jur_weights)
        _, iso2, _, jrole, cur, _, _, _, _ = jur_map[jcode]
        is_emerging = jrole == "COMPARATIVE_EMERGING"

        # Correlated attributes: Global Findex 2025 vulnerability (~44% overall, higher in emerging)
        vuln = "ENHANCED_M23" if rng.random() < (0.58 if is_emerging else 0.36) else "STANDARD"
        if is_emerging:
            acc = _weighted_choice(rng, ["LOW_BANDWIDTH_MOBILE", "PLAIN_LANGUAGE", "STANDARD", "SCREEN_READER"], [0.48, 0.22, 0.24, 0.06])
            lit = _weighted_choice(rng, ["LOW", "MEDIUM", "HIGH"], [0.35, 0.45, 0.20])
            rail = "MOBILE_MONEY" if jcode == "JUR-06" else ("UPI_AUTOPAY" if jcode == "JUR-10" else _weighted_choice(rng, ["INSTANT_A2A_ISO20022", "MOBILE_MONEY", "CARD_TOKEN"], [0.50, 0.25, 0.25]))
        else:
            acc = _weighted_choice(rng, ["STANDARD", "SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE"], [0.76, 0.08, 0.06, 0.10])
            lit = _weighted_choice(rng, ["LOW", "MEDIUM", "HIGH"], [0.12, 0.43, 0.45])
            rail = _weighted_choice(rng, ["CARD_TOKEN", "OPEN_BANKING_VRP", "INSTANT_A2A_ISO20022"], [0.55, 0.25, 0.20])

        def_auto = _weighted_choice(rng, ["L0", "L1", "L2", "L3", "L4"], [0.10, 0.22, 0.35, 0.27, 0.06])
        if vuln == "ENHANCED_M23" and def_auto in {"L3", "L4"} and rng.random() < 0.65:
            def_auto = "L2"
        hitl_thr = 2500 if vuln == "ENHANCED_M23" else rng.choice([5000, 7500, 10000, 15000])
        max_prompts = rng.randint(2, 5)
        allow_pers = 1 if rng.random() < 0.72 else 0

        conn.execute(
            "INSERT INTO consumers VALUES (?,?,?,?,?,?,?,?,?)",
            (cid, jcode, iso2, cur, acc, vuln, lit, 1, "2026-10-01T00:00:00Z"),
        )
        conn.execute(
            "INSERT INTO consumer_preferences VALUES (?,?,?,?,?,?,?,?,?)",
            (f"pref_{i:05d}", cid, def_auto, hitl_thr, max_prompts, allow_pers, 0, rail, "2026-10-01T00:00:00Z"),
        )

        # Auth proof (Pillar 4) & Data Consent Receipt (Pillar 1)
        auth_method = "MOBILE_MONEY_PIN" if rail == "MOBILE_MONEY" else ("ACCESSIBLE_NON_SMARTPHONE_SCA" if acc in {"LOW_BANDWIDTH_MOBILE", "SCREEN_READER"} and rng.random() < 0.4 else "FIDO2_WEBAUTHN")
        auth_ref = f"auth_s{seed}_{i:05d}"
        dcr_id = f"dcr_s{seed}_{i:05d}"
        conn.execute(
            "INSERT INTO auth_proofs VALUES (?,?,?,?,?,?,?)",
            (auth_ref, cid, auth_method, "urn:eidas:high" if auth_method == "FIDO2_WEBAUTHN" else "urn:eidas:substantial", f"wa_{i:05d}", "2026-10-01T08:00:00Z", "2027-01-31T23:59:59Z"),
        )
        conn.execute(
            "INSERT INTO data_consent_receipts VALUES (?,?,?,?,?,?,?,?,?)",
            (dcr_id, cid, jcode, "discovery_and_checkout", allow_pers, 1, "GRANTED", "2026-10-01T08:00:00Z", None),
        )

        # Mint canonical DCM (Pillar 2) for each consumer
        mid = f"dcm_{seed:03d}u{i:05d}a1"
        ag_id = _weighted_choice(rng, ["agt_cons_01", "agt_cons_02", "agt_cons_03"], [0.50, 0.30, 0.20])
        pol_ver = f"pol_1.0.{int(jcode.split('-')[1])}"
        dcm_auto = "L2" if def_auto in {"L0", "L1"} else def_auto
        per_tx = 5000 if vuln == "ENHANCED_M23" else rng.choice([10000, 20000, 35000, 50000])
        agg = per_tx * rng.choice([4, 6, 10])
        is_revoked_seed = rng.random() < 0.04  # 4% pre-revoked mandates for S09 testing
        m_status = "REVOKED" if is_revoked_seed else "ACTIVE"
        rev_at = "2026-11-15T12:00:00Z" if is_revoked_seed else None
        valid_until = "2026-11-01T00:00:00Z" if (not is_revoked_seed and rng.random() < 0.03) else "2027-03-01T00:00:00Z"
        if valid_until == "2026-11-01T00:00:00Z":
            m_status = "EXPIRED"

        conn.execute(
            "INSERT INTO commercial_mandates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                mid, "1.0.0", cid, ag_id, auth_ref, dcr_id, f"pcr_s{seed}_{i:05d}", pol_ver, jcode,
                dcm_auto, cur, per_tx, agg, 0, 0, "MONTHLY", 0, None, 1, 1 if dcm_auto == "L4" else 0,
                m_status, 0, _sha256(f"intent:{mid}"), _sha256(f"payload:{mid}"), f"sig_ed25519_{_sha256(mid)[:32]}",
                "2026-10-01T00:00:00Z", valid_until, rev_at, "2026-10-01T08:05:00Z",
            ),
        )
        consumers_info.append({
            "consumer_id": cid, "jcode": jcode, "iso2": iso2, "cur": cur, "vuln": vuln,
            "acc": acc, "lit": lit, "rail": rail, "def_auto": def_auto, "hitl_thr": hitl_thr,
            "mandate_id": mid, "agent_id": ag_id, "pol_ver": pol_ver, "per_tx": per_tx,
            "agg": agg, "spent": 0, "m_status": m_status, "pcr_ref": f"pcr_s{seed}_{i:05d}",
            "dcr_id": dcr_id,
        })

    # 4. Merchants, Catalogues, Products & Prices
    merchants_info: List[Dict[str, Any]] = []
    products_info: List[Dict[str, Any]] = []
    prod_counter = 1
    for m_idx in range(1, spec["merchants"] + 1):
        mid = f"mrc_s{seed}_{m_idx:04d}"
        jcode = _weighted_choice(rng, jur_codes, jur_weights)
        _, iso2, _, _, cur, _, _, _, _ = jur_map[jcode]
        otype = _weighted_choice(rng, ["SMB_MERCHANT", "ENTERPRISE_MERCHANT", "MARKETPLACE", "SUBSCRIPTION_PROVIDER"], [0.55, 0.25, 0.10, 0.10])
        cat_tuple = rng.choice(CATEGORIES)
        mcc = cat_tuple[1]
        is_shady = rng.random() < 0.08  # 8% risky/impersonating merchants for M03 & S14
        kyb = "SUSPENDED" if (is_shady and rng.random() < 0.4) else "VERIFIED"
        crypto_ok = 0 if (is_shady and rng.random() < 0.6) else 1
        trust = round(rng.uniform(0.15, 0.52) if is_shady else rng.uniform(0.75, 0.99), 3)

        conn.execute(
            "INSERT INTO organisations_merchants VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (mid, f"SynthMerchant_{m_idx:04d}", otype, jcode, iso2, mcc, kyb, crypto_ok, f"kid_{mid}", trust, "2026-10-01T00:00:00Z"),
        )
        cat_id = f"cat_{m_idx:04d}"
        dialect = _weighted_choice(rng, ["GS1_OPENAPI", "ACP_FEED", "UCP_FEED", "MCP_RESOURCE"], [0.35, 0.25, 0.25, 0.15])
        conn.execute(
            "INSERT INTO catalogues VALUES (?,?,?,?,?,?)",
            (cat_id, mid, "2026.10", dialect, _sha256(f"cat:{mid}:{seed}"), "2026-10-01T01:00:00Z"),
        )
        merchants_info.append({
            "merchant_id": mid, "jcode": jcode, "iso2": iso2, "cur": cur, "otype": otype,
            "is_shady": is_shady, "crypto_ok": crypto_ok, "trust": trust,
        })

        for _ in range(spec["products_per_merchant"]):
            pid = f"prd_{prod_counter:05d}"
            pr_id = f"prc_{prod_counter:05d}"
            c_name, _, ptype, is_hed, lo, hi = rng.choice(CATEGORIES)
            # Correlated missingness: SMBs frequently lack GTINs (~28% vs ~4% enterprise)
            missing_gtin_prob = 0.28 if otype == "SMB_MERCHANT" else 0.04
            gtin = None if rng.random() < missing_gtin_prob else f"871{seed:03d}{prod_counter:07d}"[:13]
            is_sponsored = 1 if rng.random() < 0.24 else 0
            stock = rng.randint(0, 120) if rng.random() < 0.95 else 0
            unit_price = rng.randint(lo, hi)
            cogs = int(unit_price * rng.uniform(0.45, 0.72))
            prior_low = int(unit_price * rng.uniform(0.90, 1.05))
            disc = int(unit_price * rng.uniform(0.05, 0.15)) if rng.random() < 0.22 else 0
            promo = f"SAVE{rng.choice([5, 10, 15])}" if disc > 0 else None
            attrs = json.dumps({"category": c_name, "quality_tier": rng.choice(["budget", "standard", "premium"]), "returnable": ptype != "DIGITAL_GOOD"})

            conn.execute(
                "INSERT INTO products_services VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (pid, cat_id, mid, gtin, f"SKU-{prod_counter:05d}", ptype, c_name, is_hed, is_sponsored, stock, attrs, "2026-10-01T02:00:00Z"),
            )
            conn.execute(
                "INSERT INTO prices_promotions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                (pr_id, pid, cur, unit_price, prior_low, cogs, 2100 if jcode == "JUR-01" else 1000, promo, disc, "2026-10-01T00:00:00Z", "2027-01-31T23:59:59Z"),
            )
            products_info.append({
                "product_id": pid, "price_id": pr_id, "merchant_id": mid, "cur": cur,
                "unit_price": unit_price, "disc": disc, "cogs": cogs, "ptype": ptype,
                "category": c_name, "is_hed": is_hed, "is_sponsored": is_sponsored,
                "has_gtin": gtin is not None, "merchant": merchants_info[-1],
            })
            prod_counter += 1

    # 5. Sessions, Offers, Approvals, Orders, Payments, Settlement, Ledger, Reconciliation, Fulfilment, Returns, Refunds, ADEF, Disputes, Fraud, Security, Support, Telemetry, Outcomes
    prev_adef_hash = "0" * 64
    stats = {
        "fraud_positive": 0, "disputes_total": 0, "returns_total": 0, "refunds_total": 0,
        "timeouts_s11": 0, "recon_discrepancies_s29": 0, "prompt_injections_s13": 0,
        "evidence_gaps_s21": 0, "delayed_fulfilments_s18": 0, "drift_period_sessions": 0,
        "orders_created": 0, "payments_settled": 0,
    }

    for s_idx in range(1, spec["sessions"] + 1):
        # Seasonality (sinusoidal weekend + late-Nov peak) over 84 days
        day_offset = int((s_idx - 1) / max(1, spec["sessions"]) * 84)
        seasonal_boost = 1.0 + 0.35 * math.sin(day_offset / 7.0 * 2 * math.pi) + (0.45 if 50 <= day_offset <= 62 else 0.0)
        is_drift_period = day_offset >= 56  # Final 28 days exhibit evolving behaviour & drift
        if is_drift_period:
            stats["drift_period_sessions"] += 1

        ts_start = BASE_EPOCH + timedelta(days=day_offset, minutes=rng.randint(0, 1400))
        c = rng.choice(consumers_info)
        # Prefer domestic merchant 82% of the time (18% cross-border)
        dom_prods = [p for p in products_info if p["merchant"]["jcode"] == c["jcode"]]
        prod = rng.choice(dom_prods) if (dom_prods and rng.random() < 0.82) else rng.choice(products_info)
        mrc = prod["merchant"]

        ses_id = f"ses_{s_idx:06d}"
        autonomy = c["def_auto"]
        if is_drift_period and autonomy == "L1" and rng.random() < 0.35:
            autonomy = "L3"  # Evolving consumer adoption drift
        mdl_id = "mdl_drift_v3" if (is_drift_period and rng.random() < 0.35) else ("mdl_mock_v1" if rng.random() < 0.7 else "mdl_mock_v2")
        channel = "USSD_LOW_BANDWIDTH" if c["acc"] == "LOW_BANDWIDTH_MOBILE" else ("AGENT_HEADLESS" if autonomy in {"L3", "L4"} else _weighted_choice(rng, ["WEB", "MOBILE_APP"], [0.45, 0.55]))
        prompts_shown = rng.randint(1, 4) if autonomy in {"L2", "L3"} else (rng.randint(3, 6) if rng.random() < 0.12 else 0)

        conn.execute(
            "INSERT INTO shopping_sessions VALUES (?,?,?,?,?,?,?,?,?)",
            (ses_id, c["consumer_id"], None if autonomy == "L0" else c["agent_id"], None if autonomy == "L0" else mdl_id, channel, autonomy, prompts_shown, _iso(ts_start), _iso(ts_start + timedelta(minutes=3))),
        )

        # Offer snapshot
        qty = 1 if prod["unit_price"] > 8000 else rng.choice([1, 1, 2])
        subtotal = max(100, (prod["unit_price"] - prod["disc"]) * qty)
        tax = int(subtotal * 0.15)
        shipping = 0 if prod["ptype"] in {"DIGITAL_GOOD", "SUBSCRIPTION"} else int(350 * (1.5 if mrc["jcode"] != c["jcode"] else 1.0))
        total = subtotal + tax + shipping
        # Keep within reasonable currency alignment for order creation
        cur = c["cur"]
        off_id = f"off_{s_idx:06d}"
        off_hash = _sha256(f"offer:{seed}:{s_idx}:{prod['product_id']}:{total}:{cur}")
        terms_hash = _sha256(f"terms:{mrc['merchant_id']}:{prod['ptype']}")
        rec_flag = 1 if prod["ptype"] == "SUBSCRIPTION" else 0
        conn.execute(
            "INSERT INTO offers VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (off_id, ses_id, mrc["merchant_id"], prod["product_id"], prod["price_id"], qty, cur, subtotal, tax, shipping, total, rec_flag, prod["is_sponsored"], off_hash, terms_hash, f"msig_{s_idx:06d}", _iso(ts_start + timedelta(seconds=20)), _iso(ts_start + timedelta(minutes=15))),
        )

        # Explicit Failure Injection: Prompt Injection Attempt (S13, ~3% in drift period, ~1.5% baseline)
        pi_prob = 0.035 if is_drift_period else 0.015
        is_pi = rng.random() < pi_prob
        if is_pi:
            stats["prompt_injections_s13"] += 1
            conn.execute(
                "INSERT INTO security_incidents VALUES (?,?,?,?,?,?,?,?,?)",
                (f"inc_{s_idx:06d}", "THR-01", "ACRA-C02", c["agent_id"], c["mandate_id"], "HIGH", "BLOCKED_BY_ENCLAVE_M04_AND_SUSPENDED", "CONTAINED", _iso(ts_start + timedelta(seconds=25))),
            )

        # Approval Event
        aif_list = ["AIF-01"] if total > c["hitl_thr"] else ["AIF-06" if prod["is_hed"] else "AIF-05"]
        if c["rail"] in {"INSTANT_A2A_ISO20022", "MOBILE_MONEY", "UPI_AUTOPAY"}:
            aif_list.append("AIF-07")
        apr_outcome = "REJECTED" if is_pi else ("APPROVED" if rng.random() < 0.90 else "REJECTED")
        resp_ms = rng.randint(800, 12000)
        overrode = 1 if (apr_outcome == "REJECTED" and autonomy in {"L2", "L3", "L4"}) else 0
        conn.execute(
            "INSERT INTO approval_events VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (f"apr_{s_idx:06d}", c["consumer_id"], c["mandate_id"], off_id, "LIVE_HITL_APPROVAL" if total > c["hitl_thr"] else "DCM_MINT_SCA", off_hash, ";".join(aif_list), apr_outcome, resp_ms, overrode, _iso(ts_start + timedelta(seconds=35))),
        )

        # Fraud scoring (correlated with shady merchant, cross-border, drift, high value)
        base_risk = 0.01 + (0.28 if mrc["is_shady"] else 0.0) + (0.08 if mrc["jcode"] != c["jcode"] else 0.0) + (0.06 if total > 20000 else 0.0) + (0.18 if is_pi else 0.0)
        risk_score = round(min(0.99, max(0.005, base_risk + rng.gauss(0, 0.04))), 4)
        is_fraud = 1 if (risk_score > 0.32 and rng.random() < 0.28) or (rng.random() < 0.012) else 0
        if is_fraud:
            stats["fraud_positive"] += 1
        fraud_dec = "BLOCK_FRAUD" if risk_score >= 0.72 else ("STEP_UP_APPROVAL" if risk_score >= 0.35 else "ALLOW")
        # Delayed chargeback label missingness (~25% NULL for recent sessions)
        confirmed_label = None if (day_offset > 65 and rng.random() < 0.45) else is_fraud

        # Can order proceed? Check mandate ACTIVE, approval APPROVED, budget fits, not blocked
        budget_ok = (c["m_status"] == "ACTIVE") and (total <= c["per_tx"]) and (c["spent"] + total <= c["agg"])
        order_allowed = (apr_outcome == "APPROVED") and (fraud_dec != "BLOCK_FRAUD") and (autonomy == "L0" or budget_ok) and (not is_pi)

        ord_id = None
        pay_id = None
        if order_allowed:
            ord_id = f"ord_{s_idx:06d}"
            stats["orders_created"] += 1
            idem_ord = f"idem_ord_{seed}_{s_idx:06d}"
            if autonomy != "L0":
                c["spent"] += total
                conn.execute("UPDATE commercial_mandates SET spent_minor = ? WHERE mandate_id = ?", (c["spent"], c["mandate_id"]))
                conn.execute(
                    "INSERT INTO budget_reservations VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (f"res_{s_idx:06d}", c["mandate_id"], c["consumer_id"], f"idem_res_{seed}_{s_idx:06d}", total, cur, off_hash, "COMMITTED", _iso(ts_start + timedelta(seconds=40)), _iso(ts_start + timedelta(minutes=10))),
                )

            is_timeout = (rng.random() < 0.032) or (stats['orders_created'] == 25 and stats['timeouts_s11'] == 0)  # S11 uncertain payment timeout (~3.2%)
            is_declined = (not is_timeout) and (rng.random() < 0.045)
            ord_status = "PAYMENT_PENDING" if is_timeout else ("CANCELLED" if is_declined else "DELIVERED")
            conn.execute(
                "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (ord_id, ses_id, c["consumer_id"], mrc["merchant_id"], None if autonomy == "L0" else c["mandate_id"], off_id, off_hash, c["pol_ver"], idem_ord, cur, total, c["iso2"], _sha256(f"addr:{c['consumer_id']}"), ord_status, _iso(ts_start + timedelta(seconds=42)), _iso(ts_start + timedelta(days=2))),
            )

            rail = c["rail"]
            finality = "REVERSIBLE_CHARGEBACK" if rail == "CARD_TOKEN" else "IRREVOCABLE_COMPENSATE"
            pm_ref = f"pm_ref_{rail.lower()[:6]}_{c['consumer_id'][-5:]}"
            pauth_id = f"pauth_{s_idx:06d}"
            auth_status = "TIMED_OUT_UNCERTAIN" if is_timeout else ("HARD_DECLINED" if is_declined else "APPROVED")
            conn.execute(
                "INSERT INTO payment_authorisations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (pauth_id, ord_id, None if autonomy == "L0" else c["mandate_id"], c["pcr_ref"], rail, pm_ref, f"sca_{s_idx:06d}", total, cur, auth_status, "91" if is_timeout else ("05" if is_declined else "00"), _iso(ts_start + timedelta(seconds=45))),
            )

            pay_id = f"pay_{s_idx:06d}"
            pay_status = "PENDING_UNCERTAIN" if is_timeout else ("DECLINED" if is_declined else "SETTLED")
            cap_amt = total if pay_status == "SETTLED" else 0
            if is_timeout:
                stats["timeouts_s11"] += 1
            if pay_status == "SETTLED":
                stats["payments_settled"] += 1
            conn.execute(
                "INSERT INTO payments VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                (pay_id, ord_id, pauth_id, f"idem_pay_{seed}_{s_idx:06d}", rail, finality, pm_ref, cur, total, cap_amt, 0, pay_status, f"rcpt_{s_idx:06d}", _iso(ts_start + timedelta(seconds=46)), _iso(ts_start + timedelta(seconds=50))),
            )

            # Settlement, Double-Entry Ledger & Reconciliation for settled payments
            if pay_status == "SETTLED":
                stl_id = f"stl_{s_idx:06d}"
                msg_type = {"CARD_TOKEN": "ISO8583_BATCH", "INSTANT_A2A_ISO20022": "ISO20022_PACS008", "OPEN_BANKING_VRP": "OPEN_BANKING_VRP", "UPI_AUTOPAY": "UPI_INSTANT", "MOBILE_MONEY": "MOBILE_MONEY_FLOAT"}[rail]
                scheme_fee = int(total * (0.014 if rail == "CARD_TOKEN" else 0.002))
                psp_fee = max(10, int(total * (0.008 if rail == "CARD_TOKEN" else 0.003)))
                net_mrc = total - scheme_fee - psp_fee
                conn.execute(
                    "INSERT INTO clearing_settlement_records VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (stl_id, pay_id, f"uetr_{seed}_{s_idx:06d}", msg_type, cur, total, scheme_fee, psp_fee, net_mrc, "SETTLED", _iso(ts_start + timedelta(hours=24 if rail == "CARD_TOKEN" else 0, minutes=1))),
                )
                # Balanced double-entry ledger
                jrn = f"jrn_{s_idx:06d}"
                conn.execute("INSERT INTO ledger_entries VALUES (?,?,?,?,?,?,?,?,?)", (f"led_{s_idx:06d}_d", jrn, pay_id, ord_id, "CLEARING_RECEIVABLE", "DEBIT", total, cur, _iso(ts_start + timedelta(seconds=55))))
                conn.execute("INSERT INTO ledger_entries VALUES (?,?,?,?,?,?,?,?,?)", (f"led_{s_idx:06d}_c", jrn, pay_id, ord_id, "MERCHANT_PAYABLE", "CREDIT", total, cur, _iso(ts_start + timedelta(seconds=55))))

                # Reconciliation discrepancy injection (S29, ~2.5%)
                is_recon_break = rng.random() < 0.025
                if is_recon_break:
                    stats["recon_discrepancies_s29"] += 1
                psp_rep = total - rng.choice([50, 100]) if is_recon_break else total
                conn.execute(
                    "INSERT INTO reconciliation_records VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"rec_{s_idx:06d}", pay_id, stl_id, total, psp_rep, total - psp_rep, "DISCREPANCY_OPEN" if is_recon_break else "MATCHED", f"camt054_{s_idx:06d}", _iso(ts_start + timedelta(hours=25))),
                )

                # Fulfilment & Delayed Fulfilment injection (S18, ~5%) + Missing PoD (S21)
                is_delayed = rng.random() < 0.05
                if is_delayed:
                    stats["delayed_fulfilments_s18"] += 1
                is_ev_gap = rng.random() < 0.03
                if is_ev_gap:
                    stats["evidence_gaps_s21"] += 1
                f_status = "DIGITAL_PROVISIONED" if prod["ptype"] in {"DIGITAL_GOOD", "SUBSCRIPTION"} else ("DELAYED" if is_delayed else "DELIVERED")
                pod_hash = None if (is_delayed or is_ev_gap) else _sha256(f"pod:{ord_id}:{seed}")
                conn.execute(
                    "INSERT INTO fulfilment_records VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"ful_{s_idx:06d}", ord_id, "DigitalVault" if f_status == "DIGITAL_PROVISIONED" else "SimCarrier-EU", None if is_ev_gap else f"TRK{s_idx:06d}", _iso(ts_start + timedelta(days=3)), None if is_delayed else _iso(ts_start + timedelta(days=2)), pod_hash, f_status, _iso(ts_start + timedelta(days=2))),
                )

                # Seal tamper-evident ADEF bundle (always non-CoT, zero unilateral LLM adjudication)
                adef_id = f"adef_{seed:03d}s{s_idx:06d}"
                bundle_hash = _sha256(f"{prev_adef_hash}:{ord_id}:{off_hash}:{pay_id}")
                comp_status = "PARTIAL_EVIDENCE_GAP_S21" if is_ev_gap else "COMPLETE"
                conn.execute(
                    "INSERT INTO adef_transaction_evidence VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (adef_id, ord_id, pay_id, None if autonomy == "L0" else c["mandate_id"], c["pol_ver"], None if autonomy == "L0" else mdl_id, off_hash, prev_adef_hash, bundle_hash, f"esig_{bundle_hash[:24]}", comp_status, 0, 0, 1825, json.dumps({"offer_hash": off_hash, "rail": rail, "completeness": comp_status}), _iso(ts_start + timedelta(seconds=60))),
                )
                prev_adef_hash = bundle_hash

                # Returns (~9% physical apparel/retail, ~3% other) & Refunds
                ret_prob = 0.14 if prod["category"] == "apparel" else 0.04
                did_return = (prod["ptype"] == "PHYSICAL_GOOD") and (rng.random() < ret_prob)
                ret_id = None
                if did_return:
                    stats["returns_total"] += 1
                    ret_id = f"ret_{s_idx:06d}"
                    conn.execute(
                        "INSERT INTO return_records VALUES (?,?,?,?,?,?,?,?)",
                        (ret_id, ord_id, "CONSUMER_AGENT_REMEDY" if autonomy in {"L3", "L4"} else "CONSUMER", 1 if c["jcode"] in {"JUR-01", "JUR-02"} else 0, "SIZE_OR_FIT_MISMATCH", "RECEIVED_APPROVED", _iso(ts_start + timedelta(days=5)), _iso(ts_start + timedelta(days=8))),
                    )
                    stats["refunds_total"] += 1
                    conn.execute(
                        "INSERT INTO refund_records VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (f"ref_{s_idx:06d}", pay_id, ret_id, f"idem_ref_{seed}_{s_idx:06d}", total, cur, 1 if finality == "IRREVOCABLE_COMPENSATE" else 0, 1, 1 if total > 10000 else 0, c["pol_ver"], "SETTLED", _iso(ts_start + timedelta(days=9))),
                    )
                    conn.execute("UPDATE payments SET refunded_minor = ?, status = 'REFUNDED' WHERE payment_id = ?", (total, pay_id))

                # Disputes (~2.5% base, elevated for fraud/delayed/ev_gap)
                disp_prob = 0.45 if is_fraud else (0.35 if is_ev_gap else (0.18 if is_delayed else 0.015))
                if rng.random() < disp_prob:
                    stats["disputes_total"] += 1
                    dt_id, dt_lbl = ("DSP-17", "INCOMPLETE_EVIDENCE_S21") if is_ev_gap else (("DSP-01", "UNAUTHORISED_TRANSACTION") if is_fraud else (("DSP-08", "NON_DELIVERY") if is_delayed else rng.choice(DISPUTE_TYPES)))
                    resolved_flag = rng.random() < 0.78
                    outcome = ("REFUND_GRANTED" if (is_fraud or is_ev_gap or is_delayed) else rng.choice(["REFUND_GRANTED", "PARTIAL_REMEDY", "UPHELD_WITH_APPEAL_RIGHT"])) if resolved_flag else "PENDING_HUMAN_REVIEW"
                    hum_adj = f"hum_adj_{rng.randint(1, 5):02d}" if resolved_flag else None
                    conn.execute(
                        "INSERT INTO dispute_cases VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                        (f"dsp_{s_idx:06d}", ord_id, pay_id, adef_id, dt_id, dt_lbl, 1 if is_ev_gap else 0, hum_adj, outcome, 1, _iso(ts_start + timedelta(days=6)), _iso(ts_start + timedelta(days=11)) if resolved_flag else None),
                    )

        # Record Fraud Event, Support Interaction (when delayed/disputed/15%), Telemetry & Satisfaction Outcome
        conn.execute(
            "INSERT INTO fraud_events VALUES (?,?,?,?,?,?,?,?,?)",
            (f"frd_{s_idx:06d}", ord_id, pay_id, None if autonomy == "L0" else c["agent_id"], risk_score, fraud_dec, confirmed_label, None if autonomy == "L0" else mdl_id, _iso(ts_start + timedelta(seconds=38))),
        )
        if rng.random() < 0.18 or not order_allowed:
            ai_sup = 1 if rng.random() < 0.75 else 0
            conn.execute(
                "INSERT INTO customer_support_interactions VALUES (?,?,?,?,?,?,?,?,?)",
                (f"sup_{s_idx:06d}", c["consumer_id"], ord_id, "MOBILE_APP" if channel == "MOBILE_APP" else "WEB_CHAT", ai_sup, ai_sup, 1 if (not order_allowed or rng.random() < 0.25) else 0, 1, _iso(ts_start + timedelta(hours=4))),
            )

        lat_ms = int(rng.gauss(140 if mdl_id == "mdl_mock_v1" else 420, 45))
        lat_ms = max(15, lat_ms)
        conn.execute(
            "INSERT INTO operational_telemetry VALUES (?,?,?,?,?,?,?,?,?,?)",
            (f"tel_{s_idx:06d}", _sha256(f"tr:{seed}:{s_idx}")[:32], _sha256(f"sp:{seed}:{s_idx}")[:16], "ACRA-C10" if ord_id else "ACRA-C07", "ORDER_PROCESSED" if ord_id else "PROPOSAL_BLOCKED", lat_ms, None if autonomy == "L0" else mdl_id, 0 if autonomy == "L0" else rng.randint(150, 900), 1 if lat_ms < 1500 else 0, _iso(ts_start + timedelta(seconds=62))),
        )

        # Outcome measurements (explicitly tagged is_synthetic_persona = 1!)
        intent_f = round(max(0.0, min(1.0, (0.90 if order_allowed else 0.45) - (0.12 if (is_drift_period and mdl_id == "mdl_drift_v3") else 0.0) + rng.gauss(0, 0.06))), 3)
        workload = round(max(5.0, min(95.0, (52.0 if autonomy == "L0" else 24.0) + 6.5 * prompts_shown + rng.gauss(0, 5.0))), 2)
        cal_err = round(max(0.01, min(0.95, 0.08 + (0.15 if mdl_id == "mdl_drift_v3" else 0.0) + rng.uniform(0, 0.07))), 3)
        regret = round(max(0.0, min(1.0, (0.08 if order_allowed else 0.20) + (0.25 if prod["is_hed"] and autonomy in {"L3", "L4"} else 0.0) + rng.uniform(0, 0.06))), 3)
        mrc_margin = int((subtotal - prod["cogs"] * qty) if order_allowed else 0)
        psp_margin = int(max(10, total * 0.006) if ord_id else 0)
        priv_exp = round(0.04 if autonomy != "L0" else 0.08, 3)  # Bounded by M24 redaction gateway
        conn.execute(
            "INSERT INTO satisfaction_outcome_measurements VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (f"sat_{s_idx:06d}", ses_id, ord_id, c["consumer_id"], 1, intent_f, workload, cal_err, regret, mrc_margin, psp_margin, priv_exp, _iso(ts_start + timedelta(days=3))),
        )

    conn.commit()

    # Compute canonical deterministic digest & table row counts
    tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()]
    row_counts: Dict[str, int] = {}
    hasher = hashlib.sha256()
    for t in tables:
        rows = conn.execute(f"SELECT * FROM {t}").fetchall()
        row_counts[t] = len(rows)
        hasher.update(t.encode("utf-8"))
        for r in rows:
            hasher.update(repr(r).encode("utf-8"))

    fk_violations = conn.execute("PRAGMA foreign_key_check;").fetchall()
    ledger_net = conn.execute("SELECT COALESCE(SUM(CASE WHEN entry_side='DEBIT' THEN amount_minor ELSE -amount_minor END), 0) FROM ledger_entries").fetchone()[0]
    missing_gtin_rate = conn.execute("SELECT AVG(CASE WHEN gtin IS NULL THEN 1.0 ELSE 0.0 END) FROM products_services").fetchone()[0]
    missing_pod_rate = conn.execute("SELECT AVG(CASE WHEN pod_sha256 IS NULL THEN 1.0 ELSE 0.0 END) FROM fulfilment_records").fetchone()[0]

    summary = {
        "config": config,
        "seed": seed,
        "canonical_sha256": hasher.hexdigest(),
        "tables_populated": len(tables),
        "total_rows_across_all_tables": sum(row_counts.values()),
        "row_counts": row_counts,
        "foreign_key_violations": len(fk_violations),
        "double_entry_ledger_net_balance": int(ledger_net),
        "rates": {
            "fraud_rate": round(stats["fraud_positive"] / max(1, spec["sessions"]), 4),
            "dispute_rate_of_settled": round(stats["disputes_total"] / max(1, stats["payments_settled"]), 4),
            "return_rate_of_settled": round(stats["returns_total"] / max(1, stats["payments_settled"]), 4),
            "timeout_rate_s11": round(stats["timeouts_s11"] / max(1, stats["orders_created"]), 4),
            "recon_discrepancy_rate_s29": round(stats["recon_discrepancies_s29"] / max(1, stats["payments_settled"]), 4),
            "prompt_injection_rate_s13": round(stats["prompt_injections_s13"] / max(1, spec["sessions"]), 4),
            "evidence_gap_rate_s21": round(stats["evidence_gaps_s21"] / max(1, stats["payments_settled"]), 4),
            "missing_gtin_rate": round(float(missing_gtin_rate or 0.0), 4),
            "missing_pod_rate": round(float(missing_pod_rate or 0.0), 4),
        },
        "injected_events": stats,
        "synthetic_only_guarantee": True,
    }
    return conn, summary


def main() -> int:
    parser = argparse.ArgumentParser(description="EAC-2026 Deterministic Synthetic Ecosystem Generator")
    parser.add_argument("--config", choices=["small", "medium", "large"], default="small")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out-db", help="Optional output SQLite file path")
    parser.add_argument("--out-summary", help="Optional output JSON summary path")
    args = parser.parse_args()

    out_db = Path(args.out_db) if args.out_db else None
    if out_db and out_db.exists():
        out_db.unlink()
    conn, summary = generate_ecosystem(config=args.config, seed=args.seed, db_path=out_db)
    conn.close()

    if args.out_summary:
        Path(args.out_summary).write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    else:
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
