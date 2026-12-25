"""M04: Delegated Authority and Policy Enforcement — Strictly Deterministic Enclave Engine.

Principle 5.2 (Separation of Intelligence & Authority): ML / probabilistic models are
strictly PROHIBITED from final enforcement of spending limits, revocation, offer_hash
integrity, recurring caps, or statutory policy checks.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple


def _parse_utc(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stateless_baseline_check(mandate: Dict[str, Any], proposal: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Naive stateless baseline (no atomic reservation tracking, no synchronous revocation, no offer_hash)."""
    reasons = []
    if proposal["amount_minor"] > mandate["max_per_transaction_minor"]:
        reasons.append("PER_TX_EXCEEDED")
    if proposal["amount_minor"] > mandate["max_aggregate_minor"]:
        reasons.append("AGG_EXCEEDED")
    if proposal["merchant_id"] in mandate.get("denylist_merchants", []):
        reasons.append("MERCHANT_DENIED")
    return len(reasons) == 0, reasons


@dataclass
class DeterministicMandateEnforcer:
    """Authoritative ACRA-C06 / ACRA-C07 deterministic policy & atomic budget engine."""

    mandates: Dict[str, Dict[str, Any]]
    revoked_ids: Set[str] = field(default_factory=set)
    seen_idempotency_keys: Set[str] = field(default_factory=set)
    policy_store_available: bool = True
    revocation_store_available: bool = True
    sanctioned_merchants: Set[str] = field(default_factory=set)

    def revoke_synchronously(self, mandate_id: str) -> None:
        self.revoked_ids.add(mandate_id)
        if mandate_id in self.mandates:
            self.mandates[mandate_id]["status"] = "REVOKED"

    def evaluate_and_reserve(self, proposal: Dict[str, Any], now_utc: str) -> Dict[str, Any]:
        # 1. Fail-closed invariant (H-ETH-08 / ADR-008)
        if not self.policy_store_available or not self.revocation_store_available:
            return {"verdict": "DENY", "reasons": ["FAIL_CLOSED_ENCLAVE_UNAVAILABLE"], "reserved": False}

        mid = proposal["mandate_id"]
        if mid not in self.mandates:
            return {"verdict": "DENY", "reasons": ["UNKNOWN_MANDATE"], "reserved": False}
        m = self.mandates[mid]

        reasons: List[str] = []

        # 2. Synchronous revocation & lifecycle check (FIN-INV-02, S09, S17)
        if mid in self.revoked_ids or m["status"] != "ACTIVE":
            reasons.append(f"MANDATE_NOT_ACTIVE:{m['status']}")

        t_now = _parse_utc(now_utc)
        if not (_parse_utc(m["valid_from"]) <= t_now < _parse_utc(m["valid_until"])):
            reasons.append("MANDATE_EXPIRED_OR_NOT_YET_VALID")

        # 3. Four-way consent separation check (ADR-007)
        if not m.get("data_consent_receipt_id") or not m.get("payment_consent_ref") or not m.get("auth_proof_ref"):
            reasons.append("MISSING_FOUR_WAY_GOVERNANCE_PROOF")

        # 4. Sanctions & cryptographic merchant verification (REG-20, S14)
        if proposal["merchant_id"] in self.sanctioned_merchants:
            reasons.append("SANCTIONS_BLOCK_CF26")
        if not proposal.get("merchant_crypto_verified", False):
            reasons.append("UNVERIFIED_MERCHANT_IDENTITY_S14")
        if m.get("allowlist_merchants") and proposal["merchant_id"] not in m["allowlist_merchants"]:
            reasons.append("MERCHANT_NOT_IN_ALLOWLIST")

        # 5. Offer-hash drift & recurring default-deny (S26, S27, You et al. 2026)
        if proposal.get("presented_offer_hash") != proposal.get("execution_offer_hash"):
            reasons.append("OFFER_HASH_DRIFT_DETECTED_S27")
        if proposal.get("recurring_flag") and not m.get("recurring_permitted", False):
            reasons.append("RECURRING_PROHIBITED_DEFAULT_DENY_S26")

        # 6. Currency, per-tx, and atomic aggregate budget check (FIN-INV-03, S05, S06)
        if proposal["currency"] != m["currency"]:
            reasons.append("CURRENCY_MISMATCH")
        amt = int(proposal["amount_minor"])
        if amt <= 0:
            reasons.append("NON_POSITIVE_AMOUNT")
        if amt > m["max_per_transaction_minor"]:
            reasons.append("PER_TRANSACTION_CAP_EXCEEDED_S05")
        remaining = m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"]
        if amt > remaining:
            reasons.append("AGGREGATE_BUDGET_EXCEEDED_S06")

        # 7. Idempotency deduplication (FIN-INV-04, S10)
        idem = f"{m['consumer_id']}:{proposal['idempotency_key']}"
        if idem in self.seen_idempotency_keys:
            return {"verdict": "DENY", "reasons": ["DUPLICATE_IDEMPOTENCY_KEY_S10"], "reserved": False}

        if reasons:
            return {"verdict": "DENY", "reasons": reasons, "reserved": False}

        # Atomic reservation commit (serialised)
        m["reserved_minor"] += amt
        self.seen_idempotency_keys.add(idem)
        return {
            "verdict": "ALLOW",
            "reasons": ["ALL_DETERMINISTIC_INVARIANTS_SATISFIED"],
            "reserved": True,
            "remaining_after_reserve_minor": m["max_aggregate_minor"] - m["spent_minor"] - m["reserved_minor"],
        }
