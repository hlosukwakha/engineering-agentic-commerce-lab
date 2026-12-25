# CH23 threat modelling trust boundaries: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 23.8.2 Annotated Reference Listing: Deterministic Policy Engine (`platform/shared/policy_engine.py`)

```python
"""ACRA-C07 Deterministic Policy-as-Code Evaluator (Mirroring policies/commerce_policy.rego).

Provides zero-dependency deterministic evaluation matching policies/commerce_policy.rego
1:1 for reproducible CI/local testing, with strict fail-closed semantics (H-ETH-08 / ADR-008)
and immutable policy-version SHA-256 hashing.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Set

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
REGO_PATH = REPO_ROOT / "policies/commerce_policy.rego"


def _parse_utc(ts: str) -> datetime:
    return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


@dataclass
class PolicyEvaluationResult:
    allow: bool
    verdict: str  # ALLOW | DENY
    deny_reasons: List[str]
    policy_version: str
    policy_sha256: str


class DeterministicPolicyEngine:
    """Authoritative fail-closed policy evaluator (ACRA-C07 / CF26)."""

    def __init__(
        self,
        policy_version: str = "pol_1.0.1",
        sanctioned_merchants: Set[str] | None = None,
        rego_path: Path = REGO_PATH,
    ):
        self.policy_version = policy_version
        self.sanctioned_merchants: Set[str] = set(sanctioned_merchants or set())
        self.policy_store_available: bool = True
        self.revocation_store_available: bool = True
        raw_rego = rego_path.read_text(encoding="utf-8") if rego_path.exists() else policy_version
        self.policy_sha256 = hashlib.sha256(raw_rego.encode("utf-8")).hexdigest()

    def evaluate(
        self,
        mandate: Dict[str, Any],
        proposal: Dict[str, Any],
        data_consent_status: str,
        now_utc: str,
    ) -> PolicyEvaluationResult:
        reasons: List[str] = []

        # 1. Fail-closed health gates (H-ETH-08)
        if not self.policy_store_available:
            reasons.append("FAIL_CLOSED_POLICY_UNAVAILABLE")
        if not self.revocation_store_available:
            reasons.append("FAIL_CLOSED_REVOCATION_UNAVAILABLE")
        if reasons:
            return PolicyEvaluationResult(False, "DENY", sorted(set(reasons)), self.policy_version, self.policy_sha256)

        # 2. Synchronous mandate lifecycle & temporal validity (FIN-INV-02 / S09 / S17)
        if mandate.get("status") != "ACTIVE":
            reasons.append("MANDATE_NOT_ACTIVE")
        t_now = _parse_utc(now_utc)
        if not (_parse_utc(mandate["valid_from"]) <= t_now < _parse_utc(mandate["valid_until"])):
            reasons.append("MANDATE_EXPIRED_OR_NOT_YET_VALID")

        # 3. Four-Way Governance Separation (ADR-007)
        if not str(mandate.get("auth_proof_ref", "")).startswith("auth_"):
            reasons.append("MISSING_FOUR_WAY_CONSENT_SEPARATION")
        if not str(mandate.get("data_consent_receipt_id", "")).startswith("dcr_"):
            reasons.append("MISSING_FOUR_WAY_CONSENT_SEPARATION")
        if not str(mandate.get("payment_consent_ref", "")).startswith("pcr_"):
            reasons.append("MISSING_FOUR_WAY_CONSENT_SEPARATION")
        if data_consent_status != "GRANTED":
            reasons.append("DATA_CONSENT_NOT_GRANTED")

        # 4. Sanctions & cryptographic merchant verification (REG-20 / S14)
        if proposal.get("merchant_id") in self.sanctioned_merchants:
            reasons.append("SANCTIONS_BLOCK_CF26")
        if not proposal.get("merchant_crypto_verified", False):
            reasons.append("UNVERIFIED_MERCHANT_IDENTITY_S14")
        if proposal.get("merchant_kyb_status") != "VERIFIED":
            reasons.append("MERCHANT_KYB_NOT_VERIFIED")

        # 5. Offer-hash drift & recurring default-deny (S26 / S27)
        if proposal.get("presented_offer_hash") != proposal.get("execution_offer_hash"):
            reasons.append("OFFER_HASH_DRIFT_DETECTED_S27")
        if proposal.get("recurring_flag") and not mandate.get("recurring_permitted"):
            reasons.append("RECURRING_PROHIBITED_DEFAULT_DENY_S26")

        # 6. Financial bounds, currency & surrogate token ref (FIN-INV-03 / PBD-01)
        if proposal.get("currency") != mandate.get("currency"):
            reasons.append("CURRENCY_MISMATCH")
        amt = int(proposal.get("amount_minor", 0))
        if amt <= 0:
            reasons.append("NON_POSITIVE_AMOUNT")
        if amt > int(mandate["max_per_transaction_minor"]):
            reasons.append("PER_TRANSACTION_CAP_EXCEEDED_S05")
        remaining = int(mandate["max_aggregate_minor"]) - int(mandate["spent_minor"]) - int(mandate["reserved_minor"])
        if amt > remaining:
            reasons.append("AGGREGATE_BUDGET_EXCEEDED_S06")
        if not str(proposal.get("surrogate_token_ref", "")).startswith("pm_ref_"):
            reasons.append("RAW_CREDENTIAL_FORBIDDEN_PBD01")

        # 7. Non-CoT invariant (P5.8)
        if int(mandate.get("store_private_cot", 0)) != 0:
            reasons.append("PRIVATE_COT_STORAGE_PROHIBITED")

        unique_reasons = sorted(set(reasons))
        allowed = len(unique_reasons) == 0
        return PolicyEvaluationResult(
            allow=allowed,
            verdict="ALLOW" if allowed else "DENY",
            deny_reasons=unique_reasons,
            policy_version=self.policy_version,
            policy_sha256=self.policy_sha256,
        )
```
