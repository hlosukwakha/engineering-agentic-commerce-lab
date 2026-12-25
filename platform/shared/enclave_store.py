"""ACRA TB-03 Deterministic ACID Enclave Persistence Store & Double-Entry Ledger.

Backed directly by data/schemas/canonical_ddl.sql (34 normalised tables) with:
  - PRAGMA foreign_keys = ON
  - Thread-safe exclusive locking (threading.RLock + SQLite BEGIN IMMEDIATE) for
    atomic concurrent budget reservations (S06 / FIN-INV-03 / ADR-006)
  - Idempotency deduplication (S10 / FIN-INV-04)
  - Synchronous revocation propagation (S09 / S17 / FIN-INV-02)
  - Balanced double-entry ledger conservation (FIN-INV-06)
  - Tamper-evident append-only SHA-256 hash-chained ADEF evidence store (FIN-INV-09)
"""
from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
DDL_PATH = REPO_ROOT / "data/schemas/canonical_ddl.sql"


def utc_now_iso(now_utc: Optional[str] = None) -> str:
    if now_utc:
        return now_utc
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class EnclaveStore:
    """Thread-safe ACID SQLite store enforcing all canonical DDL & financial invariants."""

    def __init__(self, db_path: Optional[Path] = None, init_ddl: bool = True):
        self.db_path = db_path
        self._lock = threading.RLock()
        uri = str(db_path) if db_path else ":memory:"
        self.conn = sqlite3.connect(uri, check_same_thread=False, isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON;")
        if db_path:
            self.conn.execute("PRAGMA journal_mode = WAL;")
        if init_ddl:
            exists = self.conn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE type='table' AND name='commercial_mandates'"
            ).fetchone()[0]
            if not exists:
                self.conn.executescript(DDL_PATH.read_text(encoding="utf-8"))
                self.conn.execute("PRAGMA foreign_keys = ON;")

    def close(self) -> None:
        with self._lock:
            self.conn.close()

    def seed_reference_baseline(self, policy_version: str = "pol_1.0.1", policy_sha256: Optional[str] = None) -> None:
        """Seed minimal deterministic reference jurisdictions, policy, agents, and model versions."""
        pol_hash = policy_sha256 or _sha256(policy_version)
        now = "2026-12-24T00:00:00Z"
        jurs = [
            ("JUR-01", "NL", "European Union & EEA", "PRIMARY_REFERENCE", "EUR", 14, 1, 1),
            ("JUR-02", "GB", "United Kingdom", "COMPARATIVE", "GBP", 14, 1, 0),
            ("JUR-03", "US", "United States", "COMPARATIVE", "USD", 0, 0, 0),
            ("JUR-06", "KE", "Kenya", "COMPARATIVE_EMERGING", "KES", 0, 1, 0),
            ("JUR-10", "IN", "India", "COMPARATIVE_EMERGING", "INR", 0, 1, 1),
        ]
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                for j in jurs:
                    self.conn.execute(
                        "INSERT OR IGNORE INTO jurisdictions VALUES (?,?,?,?,?,?,?,?,?)",
                        (*j, now),
                    )
                self.conn.execute(
                    "INSERT OR IGNORE INTO policy_versions VALUES (?,?,?,?,?,?,?,?)",
                    (policy_version, "JUR-01", "OPA_REGO", pol_hash, 1, "2026-12-01T00:00:00Z", None, now),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO agent_identities VALUES (?,?,?,?,?,?,?,?)",
                    ("agt_shopper_01", "CONSUMER_AGENT", "open-eac-runtime", "OAUTH_DPOP_RFC9449", _sha256("pk:agt_shopper_01")[:32], "ACTIVE", "eac-ops-owner", now),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO agent_capabilities VALUES (?,?,?,?,?,?,?)",
                    ("cap_propose_01", "agt_shopper_01", "PROPOSE_CHECKOUT", "L3", 0, "MCP", now),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO model_versions VALUES (?,?,?,?,?,?,?,?,?,?)",
                    ("mdl_mock_v1", "offline-mock-primary", "eac-offline", "deterministic-mock-1", "1.0.0", 1, "EU-CENTRAL", "NOMINAL", 0, now),
                )
                self.conn.execute("COMMIT")
            except Exception:
                self.conn.execute("ROLLBACK")
                raise

    # ------------------------------------------------------------------
    # IAM, Consumer, Merchant & Four-Way Consent Registration (ACRA-C05)
    # ------------------------------------------------------------------
    def register_consumer_and_consent(
        self,
        consumer_id: str,
        jurisdiction_code: str = "JUR-01",
        country_iso2: str = "NL",
        currency: str = "EUR",
        vulnerability_tier: str = "STANDARD",
        accessibility_profile: str = "STANDARD",
        digital_literacy_band: str = "HIGH",
        preferred_rail: str = "OPEN_BANKING_VRP",
        auth_proof_ref: Optional[str] = None,
        data_consent_receipt_id: Optional[str] = None,
        now_utc: str = "2026-12-24T10:00:00Z",
    ) -> Dict[str, str]:
        auth_ref = auth_proof_ref or f"auth_{consumer_id[4:]}"
        dcr_id = data_consent_receipt_id or f"dcr_{consumer_id[4:]}"
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                self.conn.execute(
                    "INSERT OR REPLACE INTO consumers VALUES (?,?,?,?,?,?,?,?,?)",
                    (consumer_id, jurisdiction_code, country_iso2, currency, accessibility_profile, vulnerability_tier, digital_literacy_band, 1, now_utc),
                )
                self.conn.execute(
                    "INSERT OR REPLACE INTO consumer_preferences VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"pref_{consumer_id}", consumer_id, "L3", 5000, 3, 1, 0, preferred_rail, now_utc),
                )
                self.conn.execute(
                    "INSERT OR REPLACE INTO auth_proofs VALUES (?,?,?,?,?,?,?)",
                    (auth_ref, consumer_id, "FIDO2_WEBAUTHN", "urn:eidas:high", f"wa_{consumer_id}", now_utc, "2027-12-31T23:59:59Z"),
                )
                self.conn.execute(
                    "INSERT OR REPLACE INTO data_consent_receipts VALUES (?,?,?,?,?,?,?,?,?)",
                    (dcr_id, consumer_id, jurisdiction_code, "discovery_and_checkout", 1, 1, "GRANTED", now_utc, None),
                )
                self.conn.execute("COMMIT")
            except Exception:
                self.conn.execute("ROLLBACK")
                raise
        return {"consumer_id": consumer_id, "auth_proof_ref": auth_ref, "data_consent_receipt_id": dcr_id}

    def register_merchant_and_offer(
        self,
        merchant_id: str,
        consumer_id: str,
        session_id: str,
        offer_id: str,
        product_id: str,
        subtotal_minor: int,
        tax_minor: int,
        shipping_minor: int,
        currency: str = "EUR",
        jurisdiction_code: str = "JUR-01",
        country_iso2: str = "NL",
        kyb_status: str = "VERIFIED",
        crypto_verified: int = 1,
        recurring_flag: int = 0,
        now_utc: str = "2026-12-24T10:01:00Z",
    ) -> Dict[str, Any]:
        total = subtotal_minor + tax_minor + shipping_minor
        offer_hash = _sha256(f"offer:{offer_id}:{merchant_id}:{product_id}:{total}:{currency}:{recurring_flag}")
        terms_hash = _sha256(f"terms:{merchant_id}:{product_id}")
        cat_id = f"cat_{merchant_id}"
        price_id = f"prc_{product_id}"
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                self.conn.execute(
                    "INSERT OR IGNORE INTO organisations_merchants VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (merchant_id, f"Merchant_{merchant_id}", "SMB_MERCHANT", jurisdiction_code, country_iso2, "5411", kyb_status, crypto_verified, f"kid_{merchant_id}", 0.92, now_utc),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO catalogues VALUES (?,?,?,?,?,?)",
                    (cat_id, merchant_id, "2026.12", "GS1_OPENAPI", _sha256(cat_id), now_utc),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO products_services VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (product_id, cat_id, merchant_id, "8712345678901", f"SKU-{product_id}", "PHYSICAL_GOOD", "groceries", 0, 0, 100, '{"returnable": true}', now_utc),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO prices_promotions VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                    (price_id, product_id, currency, subtotal_minor, subtotal_minor, int(subtotal_minor * 0.6), 1500, None, 0, "2026-12-01T00:00:00Z", "2027-12-31T23:59:59Z"),
                )
                self.conn.execute(
                    "INSERT OR IGNORE INTO shopping_sessions VALUES (?,?,?,?,?,?,?,?,?)",
                    (session_id, consumer_id, "agt_shopper_01", "mdl_mock_v1", "AGENT_HEADLESS", "L3", 0, now_utc, None),
                )
                self.conn.execute(
                    "INSERT OR REPLACE INTO offers VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (offer_id, session_id, merchant_id, product_id, price_id, 1, currency, subtotal_minor, tax_minor, shipping_minor, total, recurring_flag, 0, offer_hash, terms_hash, f"msig_{offer_id}", now_utc, "2026-12-25T10:01:00Z"),
                )
                self.conn.execute("COMMIT")
            except Exception:
                self.conn.execute("ROLLBACK")
                raise
        return {
            "offer_id": offer_id,
            "session_id": session_id,
            "merchant_id": merchant_id,
            "total_minor": total,
            "currency": currency,
            "offer_hash": offer_hash,
            "terms_hash": terms_hash,
            "recurring_flag": bool(recurring_flag),
            "merchant_kyb_status": kyb_status,
            "merchant_crypto_verified": bool(crypto_verified),
        }

    # ------------------------------------------------------------------
    # DCM Minting, Atomic Budget Reservation & Synchronous Revocation (ACRA-C06)
    # ------------------------------------------------------------------
    def mint_mandate(
        self,
        mandate_id: str,
        consumer_id: str,
        agent_id: str,
        auth_proof_ref: str,
        data_consent_receipt_id: str,
        payment_consent_ref: str,
        policy_version: str,
        jurisdiction_code: str,
        currency: str,
        max_per_transaction_minor: int,
        max_aggregate_minor: int,
        autonomy_level: str = "L3",
        recurring_permitted: int = 0,
        valid_from: str = "2026-12-01T00:00:00Z",
        valid_until: str = "2027-03-01T00:00:00Z",
        now_utc: str = "2026-12-24T10:00:00Z",
    ) -> Dict[str, Any]:
        intent_hash = _sha256(f"intent:{mandate_id}:{consumer_id}")
        payload_hash = _sha256(f"dcm:{mandate_id}:{max_per_transaction_minor}:{max_aggregate_minor}:{currency}")
        sig = f"sig_ed25519_{payload_hash[:40]}"
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                self.conn.execute(
                    "INSERT INTO commercial_mandates VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (
                        mandate_id, "1.0.0", consumer_id, agent_id, auth_proof_ref, data_consent_receipt_id,
                        payment_consent_ref, policy_version, jurisdiction_code, autonomy_level, currency,
                        max_per_transaction_minor, max_aggregate_minor, 0, 0, "MONTHLY",
                        recurring_permitted, None, 1, 0, "ACTIVE", 0, intent_hash, payload_hash,
                        sig, valid_from, valid_until, None, now_utc,
                    ),
                )
                self.conn.execute("COMMIT")
            except Exception:
                self.conn.execute("ROLLBACK")
                raise
        return self.get_mandate(mandate_id)  # type: ignore[return-value]

    def get_mandate(self, mandate_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self.conn.execute("SELECT * FROM commercial_mandates WHERE mandate_id = ?", (mandate_id,)).fetchone()
            if not row:
                return None
            d = dict(row)
            d["remaining_aggregate_minor"] = d["max_aggregate_minor"] - d["spent_minor"] - d["reserved_minor"]
            return d

    def get_data_consent_status(self, dcr_id: str) -> str:
        with self._lock:
            row = self.conn.execute("SELECT status FROM data_consent_receipts WHERE data_consent_receipt_id = ?", (dcr_id,)).fetchone()
            return str(row["status"]) if row else "MISSING"

    def get_consumer(self, consumer_id: str) -> Optional[Dict[str, Any]]:
        with self._lock:
            row = self.conn.execute(
                """
                SELECT c.*, p.preferred_rail, p.hitl_threshold_minor, p.max_prompts_per_session
                FROM consumers c
                JOIN consumer_preferences p ON c.consumer_id = p.consumer_id
                WHERE c.consumer_id = ?
                """,
                (consumer_id,),
            ).fetchone()
            return dict(row) if row else None

    def reserve_budget_atomic(
        self,
        mandate_id: str,
        reservation_id: str,
        idempotency_key: str,
        amount_minor: int,
        currency: str,
        offer_hash: str,
        now_utc: str = "2026-12-24T10:05:00Z",
    ) -> Dict[str, Any]:
        """Thread-safe atomic budget reservation (S06 concurrent protection & S10 idempotency)."""
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                m_row = self.conn.execute(
                    "SELECT * FROM commercial_mandates WHERE mandate_id = ?", (mandate_id,)
                ).fetchone()
                if not m_row:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "UNKNOWN_MANDATE", "fail_closed": True}
                m = dict(m_row)

                # Idempotency replay check (S10): return existing reservation cleanly without double-reserving
                existing = self.conn.execute(
                    "SELECT * FROM budget_reservations WHERE consumer_id = ? AND idempotency_key = ?",
                    (m["consumer_id"], idempotency_key),
                ).fetchone()
                if existing:
                    self.conn.execute("COMMIT")
                    return {
                        "ok": True,
                        "idempotent_replay": True,
                        "reservation_id": existing["reservation_id"],
                        "status": existing["status"],
                        "remaining_aggregate_minor": m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"],
                    }

                if m["status"] != "ACTIVE":
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": f"MANDATE_NOT_ACTIVE:{m['status']}", "fail_closed": True}
                if now_utc < m["valid_from"] or now_utc >= m["valid_until"]:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "MANDATE_EXPIRED", "fail_closed": True}
                if currency != m["currency"]:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "CURRENCY_MISMATCH", "fail_closed": True}
                if amount_minor <= 0 or amount_minor > m["max_per_transaction_minor"]:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "PER_TX_CAP_EXCEEDED", "fail_closed": True}

                remaining = m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"]
                if amount_minor > remaining:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "AGGREGATE_BUDGET_EXCEEDED_S06", "fail_closed": True}

                new_reserved = m["reserved_minor"] + amount_minor
                self.conn.execute(
                    "UPDATE commercial_mandates SET reserved_minor = ? WHERE mandate_id = ?",
                    (new_reserved, mandate_id),
                )
                self.conn.execute(
                    "INSERT INTO budget_reservations VALUES (?,?,?,?,?,?,?,?,?,?)",
                    (reservation_id, mandate_id, m["consumer_id"], idempotency_key, amount_minor, currency, offer_hash, "RESERVED", now_utc, "2026-12-24T10:20:00Z"),
                )
                self.conn.execute("COMMIT")
                return {
                    "ok": True,
                    "idempotent_replay": False,
                    "reservation_id": reservation_id,
                    "status": "RESERVED",
                    "remaining_aggregate_minor": m["max_aggregate_minor"] - m["spent_minor"] - new_reserved,
                }
            except Exception:
                self.conn.execute("ROLLBACK")
                raise

    def release_budget_reservation(self, reservation_id: str) -> Dict[str, Any]:
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                res = self.conn.execute("SELECT * FROM budget_reservations WHERE reservation_id = ?", (reservation_id,)).fetchone()
                if not res:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "RESERVATION_NOT_FOUND"}
                if res["status"] != "RESERVED":
                    self.conn.execute("COMMIT")
                    return {"ok": True, "status": res["status"]}
                self.conn.execute("UPDATE budget_reservations SET status = 'RELEASED' WHERE reservation_id = ?", (reservation_id,))
                self.conn.execute(
                    "UPDATE commercial_mandates SET reserved_minor = MAX(0, reserved_minor - ?) WHERE mandate_id = ?",
                    (res["amount_minor"], res["mandate_id"]),
                )
                self.conn.execute("COMMIT")
                return {"ok": True, "status": "RELEASED"}
            except Exception:
                self.conn.execute("ROLLBACK")
                raise

    def transition_mandate_status(self, mandate_id: str, new_status: str, now_utc: str = "2026-12-24T10:06:00Z") -> Dict[str, Any]:
        """Synchronous kill-switch revocation or suspension (S09, S17)."""
        assert new_status in {"ACTIVE", "SUSPENDED", "REVOKED"}
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                m = self.conn.execute("SELECT * FROM commercial_mandates WHERE mandate_id = ?", (mandate_id,)).fetchone()
                if not m:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "UNKNOWN_MANDATE"}
                if m["status"] == "REVOKED" and new_status != "REVOKED":
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "REVOKED_IS_TERMINAL"}
                rev_ts = now_utc if new_status == "REVOKED" else m["revoked_at"]
                self.conn.execute(
                    "UPDATE commercial_mandates SET status = ?, revoked_at = ? WHERE mandate_id = ?",
                    (new_status, rev_ts, mandate_id),
                )
                released_cnt = 0
                if new_status in {"REVOKED", "SUSPENDED"}:
                    uncommitted = self.conn.execute(
                        "SELECT reservation_id, amount_minor FROM budget_reservations WHERE mandate_id = ? AND status = 'RESERVED'",
                        (mandate_id,),
                    ).fetchall()
                    for u in uncommitted:
                        self.conn.execute("UPDATE budget_reservations SET status = 'RELEASED' WHERE reservation_id = ?", (u["reservation_id"],))
                        self.conn.execute(
                            "UPDATE commercial_mandates SET reserved_minor = MAX(0, reserved_minor - ?) WHERE mandate_id = ?",
                            (u["amount_minor"], mandate_id),
                        )
                        released_cnt += 1
                self.conn.execute("COMMIT")
                return {"ok": True, "mandate_id": mandate_id, "status": new_status, "uncommitted_reservations_released": released_cnt}
            except Exception:
                self.conn.execute("ROLLBACK")
                raise

    # ------------------------------------------------------------------
    # Checkout Commit, Double-Entry Ledger & ADEF Sealing (ACRA-C10 / C14)
    # ------------------------------------------------------------------
    def commit_order_payment_ledger_and_adef(
        self,
        reservation_id: str,
        order_id: str,
        payment_id: str,
        payment_auth_id: str,
        adef_bundle_id: str,
        offer_id: str,
        payment_rail: str,
        surrogate_token_ref: str,
        policy_version: str,
        idempotency_key: str,
        now_utc: str = "2026-12-24T10:07:00Z",
    ) -> Dict[str, Any]:
        """Atomically converts RESERVED budget -> SPENT, writes Order, Payment, balanced Ledger & SHA-256 ADEF chain."""
        with self._lock:
            self.conn.execute("BEGIN IMMEDIATE")
            try:
                res_row = self.conn.execute("SELECT * FROM budget_reservations WHERE reservation_id = ?", (reservation_id,)).fetchone()
                if not res_row:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "RESERVATION_NOT_FOUND", "fail_closed": True}
                res = dict(res_row)

                m_row = self.conn.execute("SELECT * FROM commercial_mandates WHERE mandate_id = ?", (res["mandate_id"],)).fetchone()
                m = dict(m_row)

                # Idempotency check on orders (S10)
                existing_ord = self.conn.execute(
                    "SELECT order_id FROM orders WHERE consumer_id = ? AND idempotency_key = ?",
                    (m["consumer_id"], idempotency_key),
                ).fetchone()
                if existing_ord:
                    self.conn.execute("COMMIT")
                    return {"ok": True, "idempotent_replay": True, "order_id": existing_ord["order_id"]}

                # Synchronous final revocation check immediately before financial commit (S17)
                if m["status"] != "ACTIVE":
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": f"MID_FLIGHT_MANDATE_REVOKED_OR_SUSPENDED:{m['status']}", "fail_closed": True}
                if res["status"] != "RESERVED":
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": f"INVALID_RESERVATION_STATE:{res['status']}", "fail_closed": True}

                off = dict(self.conn.execute("SELECT * FROM offers WHERE offer_id = ?", (offer_id,)).fetchone())
                if off["offer_hash"] != res["offer_hash"]:
                    self.conn.execute("ROLLBACK")
                    return {"ok": False, "error_code": "OFFER_HASH_MISMATCH_AT_COMMIT_S27", "fail_closed": True}

                amt = int(res["amount_minor"])
                cur = res["currency"]

                # 1. Convert reserved -> spent atomically
                self.conn.execute("UPDATE budget_reservations SET status = 'COMMITTED' WHERE reservation_id = ?", (reservation_id,))
                self.conn.execute(
                    "UPDATE commercial_mandates SET reserved_minor = reserved_minor - ?, spent_minor = spent_minor + ? WHERE mandate_id = ?",
                    (amt, amt, m["mandate_id"]),
                )

                # 2. Insert Order, Payment Authorisation (Pillar 3) & Payment
                finality = "REVERSIBLE_CHARGEBACK" if payment_rail == "CARD_TOKEN" else "IRREVOCABLE_COMPENSATE"
                self.conn.execute(
                    "INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (order_id, off["session_id"], m["consumer_id"], off["merchant_id"], m["mandate_id"], offer_id, off["offer_hash"], policy_version, idempotency_key, cur, amt, "NL", _sha256(f"addr:{m['consumer_id']}"), "CONFIRMED", now_utc, now_utc),
                )
                self.conn.execute(
                    "INSERT INTO payment_authorisations VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                    (payment_auth_id, order_id, m["mandate_id"], m["payment_consent_ref"], payment_rail, surrogate_token_ref, f"sca_{payment_auth_id}", amt, cur, "APPROVED", "00", now_utc),
                )
                self.conn.execute(
                    "INSERT INTO payments VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (payment_id, order_id, payment_auth_id, f"pay_{idempotency_key}", payment_rail, finality, surrogate_token_ref, cur, amt, amt, 0, "SETTLED", f"rcpt_{payment_id}", now_utc, now_utc),
                )

                # 3. Post balanced double-entry ledger journal (FIN-INV-06)
                jrn_id = f"jrn_{payment_id}"
                self.conn.execute(
                    "INSERT INTO ledger_entries VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"led_{payment_id}_d", jrn_id, payment_id, order_id, "CLEARING_RECEIVABLE", "DEBIT", amt, cur, now_utc),
                )
                self.conn.execute(
                    "INSERT INTO ledger_entries VALUES (?,?,?,?,?,?,?,?,?)",
                    (f"led_{payment_id}_c", jrn_id, payment_id, order_id, "MERCHANT_PAYABLE", "CREDIT", amt, cur, now_utc),
                )

                # 4. Seal append-only SHA-256 hash-chained ADEF bundle (FIN-INV-09, zero private CoT)
                last_adef = self.conn.execute(
                    "SELECT bundle_sha256 FROM adef_transaction_evidence ORDER BY rowid DESC LIMIT 1"
                ).fetchone()
                prev_hash = str(last_adef["bundle_sha256"]) if last_adef else ("0" * 64)
                bundle_sha = _sha256(f"{prev_hash}:{order_id}:{off['offer_hash']}:{payment_id}:{policy_version}")
                bundle_doc = {
                    "bundle_id": adef_bundle_id,
                    "order_id": order_id,
                    "payment_id": payment_id,
                    "mandate_id": m["mandate_id"],
                    "offer_hash": off["offer_hash"],
                    "policy_version": policy_version,
                    "surrogate_token_ref": surrogate_token_ref,
                    "store_private_cot": False,
                    "unilateral_llm_binding_adjudication_permitted": False,
                }
                self.conn.execute(
                    "INSERT INTO adef_transaction_evidence VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                    (adef_bundle_id, order_id, payment_id, m["mandate_id"], policy_version, "mdl_mock_v1", off["offer_hash"], prev_hash, bundle_sha, f"esig_{bundle_sha[:32]}", "COMPLETE", 0, 0, 1825, json.dumps(bundle_doc), now_utc),
                )
                self.conn.execute("COMMIT")
                return {
                    "ok": True,
                    "idempotent_replay": False,
                    "order_id": order_id,
                    "payment_id": payment_id,
                    "adef_bundle_id": adef_bundle_id,
                    "bundle_sha256": bundle_sha,
                    "prev_record_sha256": prev_hash,
                }
            except Exception:
                self.conn.execute("ROLLBACK")
                raise

    def verify_ledger_conservation(self) -> Dict[str, Any]:
        with self._lock:
            net = self.conn.execute(
                "SELECT COALESCE(SUM(CASE WHEN entry_side='DEBIT' THEN amount_minor ELSE -amount_minor END), 0) FROM ledger_entries"
            ).fetchone()[0]
            imbalanced_journals = self.conn.execute(
                """
                SELECT journal_id, SUM(CASE WHEN entry_side='DEBIT' THEN amount_minor ELSE -amount_minor END) AS bal
                FROM ledger_entries
                GROUP BY journal_id
                HAVING bal != 0
                """
            ).fetchall()
            fk_issues = self.conn.execute("PRAGMA foreign_key_check;").fetchall()
            return {
                "balanced": (net == 0) and (len(imbalanced_journals) == 0),
                "global_net_balance_minor": int(net),
                "imbalanced_journal_count": len(imbalanced_journals),
                "foreign_key_violations": len(fk_issues),
            }

    def verify_adef_hash_chain(self) -> Dict[str, Any]:
        with self._lock:
            rows = self.conn.execute(
                "SELECT bundle_id, order_id, payment_id, offer_hash, policy_version, prev_record_sha256, bundle_sha256, store_private_cot, unilateral_llm_binding_adjudication_permitted FROM adef_transaction_evidence ORDER BY rowid ASC"
            ).fetchall()
            expected_prev = "0" * 64
            broken: List[str] = []
            for r in rows:
                if r["prev_record_sha256"] != expected_prev:
                    broken.append(f"PREV_LINK_MISMATCH:{r['bundle_id']}")
                recomputed = _sha256(f"{r['prev_record_sha256']}:{r['order_id']}:{r['offer_hash']}:{r['payment_id']}:{r['policy_version']}")
                if r["bundle_sha256"] != recomputed:
                    broken.append(f"HASH_TAMPERED:{r['bundle_id']}")
                if int(r["store_private_cot"]) != 0 or int(r["unilateral_llm_binding_adjudication_permitted"]) != 0:
                    broken.append(f"GOVERNANCE_INVARIANT_BROKEN:{r['bundle_id']}")
                expected_prev = r["bundle_sha256"]
            return {"chain_valid": len(broken) == 0, "bundles_verified": len(rows), "errors": broken}
