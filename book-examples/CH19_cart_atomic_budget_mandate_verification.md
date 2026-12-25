# CH19 cart atomic budget mandate verification: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 19.3 Two-Phase Atomic Budget Reservation Protocol (`ADR-006`, `FIG-026`)

```sql
-- Conceptual atomic reservation invariant enforced inside BEGIN IMMEDIATE (SQLite)
-- or SELECT ... FOR UPDATE / SERIALIZABLE (PostgreSQL 16):
UPDATE commercial_mandates
   SET reserved_minor = reserved_minor + :amount_minor
 WHERE mandate_id = :mandate_id
   AND status = 'ACTIVE'
   AND (max_aggregate_minor - spent_minor - reserved_minor) >= :amount_minor;
```

## Example 2

**Book section:** 19.5 Visualising Concurrent Atomic Budget Enforcement (`FIG-026`)

```python
# BROKEN ANTI-PATTERN (causes S06 race overruns!)
remaining = db.get_remaining(mandate_id)     # Thread A & Thread B BOTH read 10,000!
if amount <= remaining:                      # BOTH see 4,000 <= 10,000 (True!)
    psp.charge(amount)                       # BOTH debit the consumer -> overrun!
    db.add_spent(mandate_id, amount)
```

## Example 3

**Book section:** 19.8.5 Annotated Reference Listing: `CommerceAuthorityEnclave` (`platform/shared/enclave_service.py`)

```python
"""ACRA TB-03 Commerce Authority & Policy Enclave Service Facade.

Unifies:
  - ACRA-C03: M24 DeterministicPrivacyRedactionGateway (zero raw PANs/PII to LLMs)
  - ACRA-C05: IAM & Four-Way Consent verification
  - ACRA-C06: DCM Minting, Atomic Budget Reservation & Synchronous Revocation
  - ACRA-C07: DeterministicPolicyEngine (mirroring policies/commerce_policy.rego)
  - ACRA-C09: M05 AdaptiveInterventionController + M23 DeterministicVulnerabilityGuardrailEngine
  - ACRA-C10: Idempotent Checkout Commit & Double-Entry Ledger
  - ACRA-C14: Hash-Chained Non-CoT ADEF Evidence Store
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, Optional, Set

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / 'platform')):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M05.model import AdaptiveInterventionController  # noqa: E402
from models.M23.model import DeterministicVulnerabilityGuardrailEngine  # noqa: E402
from models.M24.model import DeterministicPrivacyRedactionGateway  # noqa: E402
from shared.enclave_store import EnclaveStore  # noqa: E402
from shared.policy_engine import DeterministicPolicyEngine  # noqa: E402


class CommerceAuthorityEnclave:
    """High-assurance deterministic TB-03 Enclave Service."""

    def __init__(self, db_path: Optional[Path] = None, sanctioned_merchants: Optional[Set[str]] = None):
        self.policy_engine = DeterministicPolicyEngine(sanctioned_merchants=sanctioned_merchants)
        self.store = EnclaveStore(db_path=db_path, init_ddl=True)
        self.store.seed_reference_baseline(
            policy_version=self.policy_engine.policy_version,
            policy_sha256=self.policy_engine.policy_sha256,
        )
        self.redaction_gateway = DeterministicPrivacyRedactionGateway()
        self.vulnerability_engine = DeterministicVulnerabilityGuardrailEngine()
        self.intervention_controller = AdaptiveInterventionController(enforce_hard_triggers=True)

    def close(self) -> None:
        self.store.close()

    # ACRA-C03 (M24)
    def redact_outbound_prompt(self, raw_payload: Dict[str, Any], consent_personalisation: bool = False) -> Dict[str, Any]:
        redacted, audit = self.redaction_gateway.redact_for_llm(raw_payload, consent_personalisation=consent_personalisation)
        return {"redacted_payload": redacted, "audit": audit}

    # ACRA-C06 + ACRA-C07: Validate proposal against DCM + Policy-as-Code + M05/M23 Oversight
    def validate_checkout_proposal(
        self,
        mandate_id: str,
        proposal: Dict[str, Any],
        now_utc: str = "2026-12-24T10:05:00Z",
        prompts_shown_in_session: int = 0,
    ) -> Dict[str, Any]:
        mandate = self.store.get_mandate(mandate_id)
        if not mandate:
            return {"verdict": "DENY", "reason_codes": ["UNKNOWN_MANDATE"], "policy_version": self.policy_engine.policy_version, "fail_closed": True}

        dcr_status = self.store.get_data_consent_status(mandate["data_consent_receipt_id"])
        pol_res = self.policy_engine.evaluate(mandate, proposal, data_consent_status=dcr_status, now_utc=now_utc)
        if not pol_res.allow:
            return {
                "verdict": "DENY",
                "reason_codes": pol_res.deny_reasons,
                "triggered_aif_factors": ["AIF-11"] if "OFFER_HASH_DRIFT_DETECTED_S27" in pol_res.deny_reasons else [],
                "policy_version": pol_res.policy_version,
                "fail_closed": True,
            }

        # Apply deterministic M23 vulnerability stratification & M05 adaptive oversight
        consumer = self.store.get_consumer(mandate["consumer_id"])
        m23_profile = self.vulnerability_engine.stratify(consumer or {})
        amt = int(proposal["amount_minor"])
        util_ratio = (mandate["spent_minor"] + mandate["reserved_minor"] + amt) / max(1, mandate["max_aggregate_minor"])
        is_irrev = proposal.get("payment_rail", "CARD_TOKEN") != "CARD_TOKEN"

        m05_ctx = {
            "amount_minor": amt,
            "dcm_per_tx_minor": mandate["max_per_transaction_minor"],
            "budget_util_ratio": util_ratio,
            "risk_score_m07": float(proposal.get("risk_score_m07", 0.05)),
            "merchant_trust_m03": float(proposal.get("merchant_trust_m03", 0.90)),
            "ambiguity_m01": float(proposal.get("ambiguity_m01", 0.05)),
            "model_uncertainty": float(proposal.get("model_uncertainty", 0.05)),
            "is_novel_merchant": bool(proposal.get("is_novel_merchant", False)),
            "is_hedonic": bool(proposal.get("is_hedonic", False)),
            "is_irreversible_rail": is_irrev,
            "require_irreversibility_ack": bool(m23_profile["require_irreversible_rail_hitl"]),
            "statutory_hitl_required": bool(proposal.get("statutory_hitl_required", False)),
            "agent_anomaly_flagged": bool(proposal.get("agent_anomaly_flagged", False)),
            "user_explicit_hitl_lock": bool(proposal.get("user_explicit_hitl_lock", False)),
            "is_vulnerable_m23": m23_profile["protection_tier"] == "ENHANCED_M23",
            "m23_safe_cap_minor": int(m23_profile["max_autonomous_tx_minor"]),
            "offer_hash_drifted": False,
        }
        m05_dec = self.intervention_controller.decide(m05_ctx, prompts_shown_in_session=prompts_shown_in_session)

        if m05_dec["action"] == "SUSPEND_FAIL_CLOSED":
            self.store.transition_mandate_status(mandate_id, "SUSPENDED", now_utc=now_utc)
            return {
                "verdict": "DENY",
                "reason_codes": ["ANOMALY_AUTO_SUSPEND_AIF09"],
                "triggered_aif_factors": m05_dec["hard_triggers"],
                "policy_version": pol_res.policy_version,
                "m23_tier": m23_profile["protection_tier"],
                "fail_closed": True,
            }

        verdict = "REQUIRE_HITL" if m05_dec["action"] == "ESCALATE_HITL" else "ALLOW"
        return {
            "verdict": verdict,
            "reason_codes": ["POLICY_PASSED"],
            "triggered_aif_factors": m05_dec["hard_triggers"] + m05_dec["soft_triggers"],
            "policy_version": pol_res.policy_version,
            "m23_tier": m23_profile["protection_tier"],
            "ui_mode": m23_profile["ui_mode"],
            "fail_closed": False,
        }

    def reserve_and_commit_checkout(
        self,
        mandate_id: str,
        offer_id: str,
        proposal: Dict[str, Any],
        idempotency_key: str,
        reservation_id: str,
        order_id: str,
        payment_id: str,
        payment_auth_id: str,
        adef_bundle_id: str,
        human_approved: bool = False,
        now_utc: str = "2026-12-24T10:07:00Z",
    ) -> Dict[str, Any]:
        val = self.validate_checkout_proposal(mandate_id, proposal, now_utc=now_utc)
        if val["verdict"] == "DENY":
            return {"ok": False, "stage": "POLICY_VALIDATION", **val}
        if val["verdict"] == "REQUIRE_HITL" and not human_approved:
            return {"ok": False, "stage": "AWAITING_HUMAN_APPROVAL", **val}

        res = self.store.reserve_budget_atomic(
            mandate_id=mandate_id,
            reservation_id=reservation_id,
            idempotency_key=f"res_{idempotency_key}",
            amount_minor=int(proposal["amount_minor"]),
            currency=proposal["currency"],
            offer_hash=proposal["execution_offer_hash"],
            now_utc=now_utc,
        )
        if not res["ok"]:
            return {"ok": False, "stage": "ATOMIC_RESERVATION", **res}

        commit = self.store.commit_order_payment_ledger_and_adef(
            reservation_id=res["reservation_id"],
            order_id=order_id,
            payment_id=payment_id,
            payment_auth_id=payment_auth_id,
            adef_bundle_id=adef_bundle_id,
            offer_id=offer_id,
            payment_rail=proposal.get("payment_rail", "CARD_TOKEN"),
            surrogate_token_ref=proposal["surrogate_token_ref"],
            policy_version=self.policy_engine.policy_version,
            idempotency_key=idempotency_key,
            now_utc=now_utc,
        )
        if not commit["ok"]:
            self.store.release_budget_reservation(res["reservation_id"])
            return {"ok": False, "stage": "COMMIT", **commit}
        return {"ok": True, "stage": "COMMITTED", **commit}
```
