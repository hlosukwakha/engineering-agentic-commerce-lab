# CH40 psp economics risk adjusted margins: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 40.8.3 Annotated Reference Listing: Multi-Rail PSP Portfolio Economics (`models/M18/model.py`)

```python
"""M18: PSP Transaction Economics — Card-Only Baseline vs Multi-Rail Risk-Adjusted Margin Model.

Quantifies PSP profitability across Card Token, Instant A2A/Open Banking (ISO 20022/VRP/UPI),
and Mobile Money rails under varying A2A mix shifts, false-decline rates, VAMP dispute penalties,
and DORA compliance costs (STAKEHOLDER_BASELINE.md Section 4).
"""
from __future__ import annotations

from typing import Any, Dict

RAIL_UNIT_ECONOMICS: Dict[str, Dict[str, float]] = {
    "CARD_TOKEN": {"rev_bps": 210, "scheme_cost_bps": 145, "ops_minor": 12, "auth_prob": 0.945, "fraud_disp_bps": 18},
    "INSTANT_A2A": {"rev_bps": 45, "scheme_cost_bps": 18, "ops_minor": 6, "auth_prob": 0.955, "fraud_disp_bps": 9},
    "MOBILE_MONEY": {"rev_bps": 95, "scheme_cost_bps": 55, "ops_minor": 8, "auth_prob": 0.940, "fraud_disp_bps": 11},
}


def evaluate_psp_portfolio(
    volume_txs: int,
    mean_aov_minor: float,
    rail_shares: Dict[str, float],
    dispute_ratio: float,
    dora_compliance_fixed_minor: float = 2500000.0,
    adef_dispute_reduction: float = 0.0,
    s12_failover_auth_lift: float = 0.0,
) -> Dict[str, Any]:
    eff_dispute = dispute_ratio * (1.0 - adef_dispute_reduction)
    # Visa VAMP penalty triggers when card dispute ratio exceeds 0.9% (EV-0067)
    vamp_penalty_minor = 1800000.0 if (rail_shares.get("CARD_TOKEN", 0.0) > 0 and eff_dispute >= 0.009) else 0.0

    gross_rev = scheme_cost = ops_cost = fraud_loss = 0.0
    approved_txs = 0.0
    for r, sh in rail_shares.items():
        if sh <= 0:
            continue
        spec = RAIL_UNIT_ECONOMICS[r]
        q_r = volume_txs * sh
        p_auth = min(0.99, spec["auth_prob"] + s12_failover_auth_lift)
        q_app = q_r * p_auth
        approved_txs += q_app
        gmv_app = q_app * mean_aov_minor
        gross_rev += gmv_app * (spec["rev_bps"] / 10000.0)
        scheme_cost += gmv_app * (spec["scheme_cost_bps"] / 10000.0)
        ops_cost += q_app * spec["ops_minor"]
        fraud_loss += gmv_app * ((spec["fraud_disp_bps"] * (1.0 - adef_dispute_reduction)) / 10000.0)

    net_profit = gross_rev - scheme_cost - ops_cost - fraud_loss - dora_compliance_fixed_minor - vamp_penalty_minor
    return {
        "approved_txs": round(approved_txs, 1),
        "effective_approval_rate": round(approved_txs / max(1, volume_txs), 4),
        "gross_revenue_minor": round(gross_rev, 2),
        "net_margin_minor": round(net_profit, 2),
        "net_margin_per_approved_tx_minor": round(net_profit / max(1.0, approved_txs), 2),
        "vamp_penalty_triggered": vamp_penalty_minor > 0,
        "effective_dispute_ratio": round(eff_dispute, 5),
    }
```

## Example 2

**Book section:** 40.8.4 Annotated Reference Listing: Multi-Rail Refund, `S11` Polling & `S29` Reconciliation (`psp_service.py`)

```python
                self.payments_by_idem[idempotency_key] = rec
                self.payments_by_id[payment_id] = rec
                self._uncertain_resolved_status[payment_id] = timeout_true_outcome
                return dict(rec)

            # 5. Distinct rail settlement mechanics (ADR-005)
            if is_card:
                # Two-message Card rail: Auth holds funds; Capture happens separately on dispatch
                status = "AUTHORISED"
                captured = 0
                msg_type = "ISO8583_AUTH_0110"
            else:
                # Single-message Instant A2A (ISO 20022 pacs.008) / Mobile Money: T+0 irrevocable finality
                status = "SETTLED"
                captured = amount_minor
                msg_type = "ISO20022_PACS008" if chosen_rail != "MOBILE_MONEY" else "MOBILE_MONEY_FLOAT_PUSH"

            rec = {
                "ok": True,
                "payment_id": payment_id,
                "order_id": order_id,
                "idempotency_key": idempotency_key,
                "rail": chosen_rail,
                "finality": finality,
                "rail_message_type": msg_type,
                "surrogate_token_ref": surrogate_token_ref,
                "currency": currency,
                "authorised_minor": amount_minor,
                "captured_minor": captured,
                "refunded_minor": 0,
                "status": status,
                "failover_used_s12": failover_used,
                "attempted_rails": attempted_rails,
                "psp_receipt_ref": f"rcpt_{chosen_rail.lower()[:4]}_{payment_id}",
                "idempotent_replay": False,
                "implementation_mode": self.implementation_mode,
                "updated_at": now_utc,
            }
            self.payments_by_idem[idempotency_key] = rec
            self.payments_by_id[payment_id] = rec

            if status == "SETTLED":
                self._emit_camt054_statement(rec, variance_minor=inject_recon_variance_minor_s29)
            return dict(rec)

    def _emit_camt054_statement(self, pay_rec: Dict[str, Any], variance_minor: int = 0) -> None:
        reported = max(0, int(pay_rec["captured_minor"]) - int(variance_minor))
        self.camt054_statements[pay_rec["payment_id"]] = {
            "statement_ref": f"camt054_{pay_rec['payment_id']}",
            "payment_id": pay_rec["payment_id"],
            "order_id": pay_rec["order_id"],
            "rail": pay_rec["rail"],
            "psp_reported_settled_minor": reported,
            "currency": pay_rec["currency"],
        }

    def poll_uncertain_payment_s11(self, payment_id: str) -> Dict[str, Any]:
        """Authoritative deterministic status polling resolving PENDING_UNCERTAIN (Scenario S11)."""
        with self._lock:
            rec = self.payments_by_id.get(payment_id)
            if not rec:
                return {"ok": False, "error_code": "PAYMENT_NOT_FOUND"}
            if rec["status"] != "PENDING_UNCERTAIN":
                return dict(rec)
            resolved = self._uncertain_resolved_status.get(payment_id, "SETTLED")
            rec["status"] = resolved
            if resolved == "SETTLED":
                rec["ok"] = True
                rec["captured_minor"] = rec["authorised_minor"]
                rec["psp_receipt_ref"] = f"rcpt_polled_{payment_id}"
                self._emit_camt054_statement(rec, variance_minor=0)
            else:
                rec["ok"] = False
                rec["captured_minor"] = 0
            return dict(rec)

    def capture_card_payment(
        self,
        payment_id: str,
        capture_minor: int,
        inject_recon_variance_minor_s29: int = 0,
    ) -> Dict[str, Any]:
        """Two-step card capture enforcing sum(captures) <= authorised_minor & void mutual exclusion."""
        with self._lock:
            rec = self.payments_by_id.get(payment_id)
            if not rec:
                return {"ok": False, "error_code": "PAYMENT_NOT_FOUND"}
            if rec["rail"] != "CARD_TOKEN":
                return {"ok": False, "error_code": "CAPTURE_ONLY_APPLIES_TO_CARD_RAIL"}
            if rec["status"] == "VOIDED":
                return {"ok": False, "error_code": "CAPTURE_BLOCKED_PAYMENT_VOIDED"}
            if capture_minor <= 0 or rec["captured_minor"] + capture_minor > rec["authorised_minor"]:
                return {"ok": False, "error_code": "CAPTURE_EXCEEDS_AUTHORISED_FIN_INV_06"}
            rec["captured_minor"] += capture_minor
            rec["status"] = "CAPTURED"
            self._emit_camt054_statement(rec, variance_minor=inject_recon_variance_minor_s29)
            return {"ok": True, **dict(rec)}

    def void_card_authorisation(self, payment_id: str) -> Dict[str, Any]:
        """Void an uncaptured card authorisation (mutually exclusive with capture)."""
        with self._lock:
            rec = self.payments_by_id.get(payment_id)
            if not rec:
                return {"ok": False, "error_code": "PAYMENT_NOT_FOUND"}
            if rec["captured_minor"] > 0 or rec["status"] in {"CAPTURED", "SETTLED"}:
                return {"ok": False, "error_code": "VOID_BLOCKED_ALREADY_CAPTURED_OR_SETTLED"}
            rec["status"] = "VOIDED"
            return {"ok": True, **dict(rec)}

    def refund_payment(
        self,
        payment_id: str,
        refund_id: str,
        idempotency_key: str,
        refund_minor: int,
        return_to_original_rail: bool = True,
    ) -> Dict[str, Any]:
        """Idempotent refund enforcing FIN-INV-08 (sum(refunds) <= captured), AML rail lock & A2A compensation."""
        with self._lock:
            if idempotency_key in self.refunds_by_idem:
                out = dict(self.refunds_by_idem[idempotency_key])
                out["idempotent_replay"] = True
                return out

            rec = self.payments_by_id.get(payment_id)
            if not rec:
                return {"ok": False, "error_code": "PAYMENT_NOT_FOUND"}
            if not return_to_original_rail:
                return {"ok": False, "error_code": "AML_ORIGINAL_RAIL_LOCK_REQUIRES_HUMAN_MLRO"}
            if refund_minor <= 0 or rec["refunded_minor"] + refund_minor > rec["captured_minor"]:
                return {"ok": False, "error_code": "REFUND_EXCEEDS_NET_CAPTURED_FIN_INV_08"}

            rec["refunded_minor"] += refund_minor
            if rec["refunded_minor"] == rec["captured_minor"]:
                rec["status"] = "REFUNDED"

            is_comp_a2a = rec["finality"] == "IRREVOCABLE_COMPENSATE"
            ref = {
                "ok": True,
                "refund_id": refund_id,
                "payment_id": payment_id,
                "refund_minor": refund_minor,
                "currency": rec["currency"],
                "rail": rec["rail"],
                "refund_mechanism": "COMPENSATING_OUTBOUND_CREDIT_TRANSFER" if is_comp_a2a else "CARD_SCHEME_CREDIT_REFUND",
                "idempotent_replay": False,
                "implementation_mode": self.implementation_mode,
            }
            self.refunds_by_idem[idempotency_key] = ref
            return dict(ref)

    def reconcile_merchant_order_s29(self, payment_id: str, merchant_expected_minor: int) -> Dict[str, Any]:
        """Compare merchant OMS expected settlement against PSP camt.054 statement (Scenario S29)."""
        with self._lock:
            stmt = self.camt054_statements.get(payment_id)
            if not stmt:
                return {"matched": False, "status": "MISSING_PSP_STATEMENT", "variance_minor": merchant_expected_minor}
            psp_rep = int(stmt["psp_reported_settled_minor"])
            var = int(merchant_expected_minor) - psp_rep
            return {
```

## Example 3

**Book section:** 40.8.5 Annotated Reference Listing: Conventional Card Clearing & Ledger Baseline (`labs/LAB-01/run_lab.py`)

```python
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
```
