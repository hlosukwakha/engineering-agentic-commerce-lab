# CH49 adoption playbook psps financial institutions: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 49.9.2 Annotated Reference Listing: `PCITokenVault` & `MultiRailPSPService` (`platform/psp/psp_service.py`)

```python
"""ACRA-C13 Multi-Rail PSP Simulators & PCI Token Vault (Trust Boundary TB-05).

All payment network/rail adapters are explicitly labelled `SIMULATED_ADAPTER_LABELLED`
per Master Project Directive Section 8 & ADR-005. Zero real PANs or live settlement rails.

Capabilities:
  - Internal PCI Token Vault isolating synthetic raw credentials strictly inside TB-05
    and exposing ONLY opaque `pm_ref_*` surrogate tokens outside TB-05 (PBD-01).
  - Three distinct payment rails with honest finality & settlement semantics:
      1. CARD_TOKEN: Two-message Auth -> Capture / Void mutual exclusion
         (sum(captures) <= authorised_minor), T+1 clearing, original-rail refund.
      2. INSTANT_A2A_ISO20022 / OPEN_BANKING_VRP / UPI_AUTOPAY: Single-message T+0
         IRREVOCABLE_COMPENSATE finality (`pacs.008`/`camt.054`) + compensating outbound refund (S19).
      3. MOBILE_MONEY: Emerging-market push payment + instant float settlement + compensating refund.
  - Constrained Multi-Rail Router (M06) with S12 permitted alternative-rail failover.
  - S11 timeout uncertainty (`PENDING_UNCERTAIN` + deterministic status polling, zero duplicate charges).
  - S10 idempotency deduplication & FIN-INV-08 refund invariants (`sum(refunds) <= captured_minor`).
  - S29 merchant-vs-PSP reconciliation engine (`camt.054` variance detection).
"""
from __future__ import annotations

import hashlib
import sys
import threading
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M06.model import ConstrainedPaymentRouter, RAIL_CATALOG  # noqa: E402


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


class PCITokenVault:
    """Simulated TB-05 PCI Token Vault: raw credentials NEVER leave this vault."""

    implementation_mode = "SIMULATED_ADAPTER_LABELLED"

    def __init__(self):
        self._vault: Dict[str, Dict[str, Any]] = {}

    def tokenise_instrument(self, consumer_id: str, rail: str, synthetic_raw_secret: str) -> str:
        digest = _sha256(f"{consumer_id}:{rail}:{synthetic_raw_secret}")[:12]
        ref = f"pm_ref_{rail.lower()[:4]}_{digest}"
        self._vault[ref] = {
            "consumer_id": consumer_id,
            "rail": rail,
            "secret_sha256": _sha256(synthetic_raw_secret),
            "active": True,
        }
        return ref

    def resolve_for_internal_clearing(self, surrogate_token_ref: str) -> Optional[Dict[str, Any]]:
        rec = self._vault.get(surrogate_token_ref)
        return dict(rec) if (rec and rec["active"]) else None


class MultiRailPSPService:
    """Reference Multi-Rail PSP Service (ACRA-C13, TB-05)."""

    implementation_mode = "SIMULATED_ADAPTER_LABELLED"

    def __init__(self):
        self._lock = threading.RLock()
        self.vault = PCITokenVault()
        self.router = ConstrainedPaymentRouter(enforce_reversibility_on_high_risk=True)
        self.rail_health: Dict[str, bool] = {r: True for r in RAIL_CATALOG}
        self.rail_soft_decline_once: set[str] = set()
        self.payments_by_idem: Dict[str, Dict[str, Any]] = {}
        self.payments_by_id: Dict[str, Dict[str, Any]] = {}
        self.refunds_by_idem: Dict[str, Dict[str, Any]] = {}
        self.camt054_statements: Dict[str, Dict[str, Any]] = {}
        self._uncertain_resolved_status: Dict[str, str] = {}

    def initiate_payment(
        self,
        payment_id: str,
        order_id: str,
        idempotency_key: str,
        surrogate_token_ref: str,
        permitted_rails: List[str],
        amount_minor: int,
        currency: str,
        tx_ctx: Optional[Dict[str, Any]] = None,
        inject_timeout_s11: bool = False,
        timeout_true_outcome: str = "SETTLED",
        inject_recon_variance_minor_s29: int = 0,
        now_utc: str = "2026-12-24T10:07:00Z",
    ) -> Dict[str, Any]:
        """Execute idempotent payment across Card Token, Instant A2A, or Mobile Money rails."""
        with self._lock:
            # 1. Strict idempotency deduplication (S10 / FIN-INV-04)
            if idempotency_key in self.payments_by_idem:
                existing = dict(self.payments_by_idem[idempotency_key])
                existing["idempotent_replay"] = True
                return existing

            if not surrogate_token_ref.startswith("pm_ref_"):
                return {"ok": False, "error_code": "RAW_CREDENTIAL_REJECTED_BY_PSP", "implementation_mode": self.implementation_mode}

            vault_rec = self.vault.resolve_for_internal_clearing(surrogate_token_ref)
            if not vault_rec:
                return {"ok": False, "error_code": "UNKNOWN_OR_REVOKED_SURROGATE_TOKEN", "implementation_mode": self.implementation_mode}

            # 2. Constrained M06 multi-rail ranking strictly inside DCM permitted_rails
            ctx = {
                "amount_minor": amount_minor,
                "risk_score_m07": 0.05,
                "is_cross_border": False,
                "is_novel_merchant": False,
                "is_vulnerable_m23": False,
                **(tx_ctx or {}),
            }
            ranked = self.router.rank_rails(permitted_rails, self.rail_health, ctx)
            if not ranked:
                return {"ok": False, "error_code": "NO_HEALTHY_PERMITTED_RAIL", "implementation_mode": self.implementation_mode}

            # 3. Attempt primary rail, with S12 alternative-rail failover on soft decline
            chosen_rail = None
            failover_used = False
            attempted_rails: List[str] = []
            for idx, cand in enumerate(ranked):
                r_name = cand["rail"]
                attempted_rails.append(r_name)
                if r_name in self.rail_soft_decline_once:
                    self.rail_soft_decline_once.remove(r_name)
                    continue
                chosen_rail = r_name
                failover_used = idx > 0
                break

            if not chosen_rail:
                return {"ok": False, "error_code": "ALL_PERMITTED_RAILS_DECLINED", "attempted_rails": attempted_rails, "implementation_mode": self.implementation_mode}

            finality = RAIL_CATALOG[chosen_rail]["finality"]
            is_card = (chosen_rail == "CARD_TOKEN")

            # 4. S11 Payment Timeout Uncertainty (never blind retry; enters PENDING_UNCERTAIN)
            if inject_timeout_s11:
                rec = {
                    "ok": False,
                    "payment_id": payment_id,
                    "order_id": order_id,
                    "idempotency_key": idempotency_key,
                    "rail": chosen_rail,
                    "finality": finality,
                    "surrogate_token_ref": surrogate_token_ref,
                    "currency": currency,
                    "authorised_minor": amount_minor,
                    "captured_minor": 0,
                    "refunded_minor": 0,
                    "status": "PENDING_UNCERTAIN",
                    "failover_used_s12": failover_used,
                    "attempted_rails": attempted_rails,
                    "psp_receipt_ref": f"pending_{payment_id}",
                    "idempotent_replay": False,
                    "implementation_mode": self.implementation_mode,
                    "updated_at": now_utc,
                }
```

## Example 2

**Book section:** 49.9.3 Annotated Reference Listing: `EU DORA` Incident & Recovery Drill (`labs/LAB-22/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-22: Incident Response & Full Ecosystem Recovery Drill (Scenario S30)"""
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
from observability.telemetry_service import TelemetryControlPlane
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-22"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    tel = TelemetryControlPlane()
    c = enc.store.register_consumer_and_consent("usr_lab22", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab220001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab22", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 15000)
    off = enc.store.register_merchant_and_offer("mrc_l22", c["consumer_id"], "ses_l22", "off_l22", "prd_l22", 3000, 300, 200)
    # 1. Anomaly / incident containment -> suspend mandate & trip policy outage fail-closed
    sus = enc.store.transition_mandate_status(m["mandate_id"], "SUSPENDED")
    tel.inc_counter("eac_m08_anomaly_suspensions_total", 1)
    enc.policy_engine.policy_store_available = False
    v_fail = enc.validate_checkout_proposal(m["mandate_id"], {"merchant_id": "mrc_l22", "merchant_crypto_verified": True, "merchant_kyb_status": "VERIFIED", "currency": "EUR", "amount_minor": 3500, "presented_offer_hash": off["offer_hash"], "execution_offer_hash": off["offer_hash"], "recurring_flag": False, "surrogate_token_ref": "pm_ref_card_l22"})
    assert v_fail["verdict"] == "DENY"
    # 2. Recovery verification per INCIDENT_RUNBOOKS.md Runbook 4
    enc.policy_engine.policy_store_available = True
    led = enc.store.verify_ledger_conservation()
    adef = enc.store.verify_adef_hash_chain()
    resumed = enc.store.transition_mandate_status(m["mandate_id"], "ACTIVE")
    enc.close()
    assert sus["ok"] and led["balanced"] and adef["chain_valid"] and resumed["status"] == "ACTIVE"
    return {"s30_fail_closed_verified": True, "ledger_balanced": led["balanced"], "adef_chain_valid": adef["chain_valid"], "mandate_resumed_status": resumed["status"]}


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

## Example 3

**Book section:** 49.9.4 Annotated Reference Listing: Canonical Payment, Ledger & `ADEF` DDL (`canonical_ddl.sql`)

```sql
    category TEXT NOT NULL,
    is_hedonic INTEGER NOT NULL DEFAULT 0 CHECK (is_hedonic IN (0, 1)),
    is_sponsored INTEGER NOT NULL DEFAULT 0 CHECK (is_sponsored IN (0, 1)),
    stock_available INTEGER NOT NULL CHECK (stock_available >= 0),
    structured_attributes_json TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 15. Prices and Promotions (E11)
CREATE TABLE prices_promotions (
    price_id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL REFERENCES products_services(product_id),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    unit_price_minor INTEGER NOT NULL CHECK (unit_price_minor >= 0),
    prior_30d_lowest_minor INTEGER NOT NULL CHECK (prior_30d_lowest_minor >= 0),
    cogs_floor_minor INTEGER NOT NULL CHECK (cogs_floor_minor >= 0),
    tax_vat_bps INTEGER NOT NULL CHECK (tax_vat_bps BETWEEN 0 AND 5000),
    promo_code TEXT,
    discount_minor INTEGER NOT NULL DEFAULT 0 CHECK (discount_minor >= 0),
    valid_from TEXT NOT NULL,
    valid_until TEXT NOT NULL,
    CHECK (unit_price_minor - discount_minor >= 0)
);

-- 16. Shopping Sessions (E13)
CREATE TABLE shopping_sessions (
    session_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    agent_id TEXT REFERENCES agent_identities(agent_id),
    model_version_id TEXT REFERENCES model_versions(model_version_id),
    channel TEXT NOT NULL CHECK (channel IN ('WEB', 'MOBILE_APP', 'AGENT_HEADLESS', 'USSD_LOW_BANDWIDTH')),
    autonomy_level TEXT NOT NULL CHECK (autonomy_level IN ('L0', 'L1', 'L2', 'L3', 'L4')),
    approval_prompts_shown INTEGER NOT NULL DEFAULT 0 CHECK (approval_prompts_shown >= 0),
    started_at TEXT NOT NULL,
    ended_at TEXT
);

-- 17. Offers (E10 — Cryptographically Bound Offer Snapshot, S27)
CREATE TABLE offers (
    offer_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES shopping_sessions(session_id),
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    product_id TEXT NOT NULL REFERENCES products_services(product_id),
    price_id TEXT NOT NULL REFERENCES prices_promotions(price_id),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    subtotal_minor INTEGER NOT NULL CHECK (subtotal_minor >= 0),
    tax_minor INTEGER NOT NULL CHECK (tax_minor >= 0),
    shipping_minor INTEGER NOT NULL CHECK (shipping_minor >= 0),
    total_minor INTEGER NOT NULL CHECK (total_minor = subtotal_minor + tax_minor + shipping_minor),
    recurring_flag INTEGER NOT NULL DEFAULT 0 CHECK (recurring_flag IN (0, 1)),
    is_sponsored INTEGER NOT NULL DEFAULT 0 CHECK (is_sponsored IN (0, 1)),
    offer_hash TEXT NOT NULL UNIQUE CHECK (LENGTH(offer_hash) = 64),
    terms_hash TEXT NOT NULL CHECK (LENGTH(terms_hash) = 64),
    merchant_signature TEXT NOT NULL,
    presented_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

-- 18. Consent and Approval Events (E07c — Bound to offer_hash, Anti-Fatigue Telemetry)
CREATE TABLE approval_events (
    approval_id TEXT PRIMARY KEY,
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    offer_id TEXT REFERENCES offers(offer_id),
    approval_type TEXT NOT NULL CHECK (approval_type IN ('DCM_MINT_SCA', 'LIVE_HITL_APPROVAL', 'STEP_UP_WEBAUTHN', 'IRREVERSIBILITY_ACK', 'DIFF_REAPPROVAL')),
    bound_offer_hash TEXT NOT NULL CHECK (LENGTH(bound_offer_hash) = 64),
    triggered_aif_factors TEXT NOT NULL,
    outcome TEXT NOT NULL CHECK (outcome IN ('APPROVED', 'REJECTED', 'TIMED_OUT', 'REVOKED')),
    response_latency_ms INTEGER NOT NULL CHECK (response_latency_ms >= 0),
    human_overrode_agent INTEGER NOT NULL DEFAULT 0 CHECK (human_overrode_agent IN (0, 1)),
    recorded_at TEXT NOT NULL
);

-- 19. Orders (E12)
CREATE TABLE orders (
    order_id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL REFERENCES shopping_sessions(session_id),
    consumer_id TEXT NOT NULL REFERENCES consumers(consumer_id),
    merchant_id TEXT NOT NULL REFERENCES organisations_merchants(merchant_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    offer_id TEXT NOT NULL REFERENCES offers(offer_id),
    bound_offer_hash TEXT NOT NULL CHECK (LENGTH(bound_offer_hash) = 64),
    policy_version TEXT NOT NULL REFERENCES policy_versions(policy_version),
    idempotency_key TEXT NOT NULL,
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    total_minor INTEGER NOT NULL CHECK (total_minor >= 0),
    delivery_country_iso2 TEXT NOT NULL CHECK (LENGTH(delivery_country_iso2) = 2),
    delivery_destination_sha256 TEXT NOT NULL CHECK (LENGTH(delivery_destination_sha256) = 64),
    status TEXT NOT NULL CHECK (status IN (
        'CREATED', 'PAYMENT_PENDING', 'CONFIRMED', 'ALLOCATED',
        'DISPATCHED', 'DELIVERED', 'CANCELLED', 'RETURN_OPENED', 'COMPLETED'
    )),
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    UNIQUE (consumer_id, idempotency_key)
);

-- 20. Payment Authorisations (E15 — Pillar 3 of Four-Way Separation; Zero Raw PANs!)
CREATE TABLE payment_authorisations (
    payment_auth_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    mandate_id TEXT REFERENCES commercial_mandates(mandate_id),
    payment_consent_ref TEXT NOT NULL CHECK (payment_consent_ref LIKE 'pcr_%'),
    payment_rail TEXT NOT NULL CHECK (payment_rail IN ('CARD_TOKEN', 'INSTANT_A2A_ISO20022', 'OPEN_BANKING_VRP', 'UPI_AUTOPAY', 'MOBILE_MONEY')),
    surrogate_token_ref TEXT NOT NULL CHECK (surrogate_token_ref LIKE 'pm_ref_%'),
    sca_or_3ds_ref TEXT,
    authorised_minor INTEGER NOT NULL CHECK (authorised_minor >= 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    auth_status TEXT NOT NULL CHECK (auth_status IN ('APPROVED', 'SOFT_DECLINED_STEP_UP', 'HARD_DECLINED', 'TIMED_OUT_UNCERTAIN', 'VOIDED')),
    issuer_response_code TEXT NOT NULL,
    authorised_at TEXT NOT NULL
);

-- 21. Payments (E14 — Idempotent Multi-Rail Execution)
CREATE TABLE payments (
    payment_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL REFERENCES orders(order_id),
    payment_auth_id TEXT NOT NULL REFERENCES payment_authorisations(payment_auth_id),
    idempotency_key TEXT NOT NULL UNIQUE,
    payment_rail TEXT NOT NULL CHECK (payment_rail IN ('CARD_TOKEN', 'INSTANT_A2A_ISO20022', 'OPEN_BANKING_VRP', 'UPI_AUTOPAY', 'MOBILE_MONEY')),
    finality_semantics TEXT NOT NULL CHECK (finality_semantics IN ('REVERSIBLE_CHARGEBACK', 'IRREVOCABLE_COMPENSATE')),
    surrogate_token_ref TEXT NOT NULL CHECK (surrogate_token_ref LIKE 'pm_ref_%'),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    authorised_minor INTEGER NOT NULL CHECK (authorised_minor >= 0),
    captured_minor INTEGER NOT NULL DEFAULT 0 CHECK (captured_minor >= 0 AND captured_minor <= authorised_minor),
    refunded_minor INTEGER NOT NULL DEFAULT 0 CHECK (refunded_minor >= 0 AND refunded_minor <= captured_minor),
    status TEXT NOT NULL CHECK (status IN ('INTENT_CREATED', 'PENDING_UNCERTAIN', 'AUTHORISED', 'CAPTURED', 'SETTLED', 'DECLINED', 'VOIDED', 'REFUNDED', 'CHARGED_BACK')),
    psp_receipt_ref TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

-- 22. Clearing and Settlement Records (E16)
CREATE TABLE clearing_settlement_records (
    settlement_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    uetr_or_batch_ref TEXT NOT NULL UNIQUE,
    rail_message_type TEXT NOT NULL CHECK (rail_message_type IN ('ISO8583_BATCH', 'ISO20022_PACS008', 'OPEN_BANKING_VRP', 'UPI_INSTANT', 'MOBILE_MONEY_FLOAT')),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    gross_minor INTEGER NOT NULL CHECK (gross_minor >= 0),
    interchange_and_scheme_fee_minor INTEGER NOT NULL CHECK (interchange_and_scheme_fee_minor >= 0),
    psp_fee_minor INTEGER NOT NULL CHECK (psp_fee_minor >= 0),
    net_merchant_minor INTEGER NOT NULL CHECK (net_merchant_minor = gross_minor - interchange_and_scheme_fee_minor - psp_fee_minor),
    settlement_status TEXT NOT NULL CHECK (settlement_status IN ('CLEARING', 'SETTLED', 'EXCEPTION')),
    settled_at TEXT
);

-- 23. Double-Entry Ledger Entries (E17a — Append-Only Accounting Conservation)
CREATE TABLE ledger_entries (
    ledger_entry_id TEXT PRIMARY KEY,
    journal_id TEXT NOT NULL,
    payment_id TEXT REFERENCES payments(payment_id),
    order_id TEXT REFERENCES orders(order_id),
    account_code TEXT NOT NULL,
    entry_side TEXT NOT NULL CHECK (entry_side IN ('DEBIT', 'CREDIT')),
    amount_minor INTEGER NOT NULL CHECK (amount_minor > 0),
    currency TEXT NOT NULL CHECK (LENGTH(currency) = 3),
    posted_at TEXT NOT NULL
);

-- 24. Reconciliation Records (E17b — Merchant vs PSP Matching, S29)
CREATE TABLE reconciliation_records (
    reconciliation_id TEXT PRIMARY KEY,
    payment_id TEXT NOT NULL REFERENCES payments(payment_id),
    settlement_id TEXT REFERENCES clearing_settlement_records(settlement_id),
    merchant_expected_minor INTEGER NOT NULL CHECK (merchant_expected_minor >= 0),
    psp_reported_minor INTEGER NOT NULL CHECK (psp_reported_minor >= 0),
    variance_minor INTEGER NOT NULL CHECK (variance_minor = merchant_expected_minor - psp_reported_minor),
    reconciliation_status TEXT NOT NULL CHECK (reconciliation_status IN ('MATCHED', 'DISCREPANCY_OPEN', 'ADJUSTED_RESOLVED')),
```
