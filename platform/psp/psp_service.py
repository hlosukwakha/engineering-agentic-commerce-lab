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
                "payment_id": payment_id,
                "statement_ref": stmt["statement_ref"],
                "merchant_expected_minor": int(merchant_expected_minor),
                "psp_reported_minor": psp_rep,
                "variance_minor": var,
                "matched": var == 0,
                "status": "MATCHED" if var == 0 else "DISCREPANCY_OPEN_S29",
            }
