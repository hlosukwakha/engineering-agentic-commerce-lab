"""ACRA-C02 / C04 / C11 Sandboxed Commerce Agent Runtime & Protocol Adapters (TB-02).

STRICT ARCHITECTURAL ISOLATION (ADR-001 / Principle 5.2):
  - This module resides in Trust Boundary TB-02 (Untrusted Probabilistic Reasoning).
  - It holds ZERO raw payment credentials and ZERO reference/ability to invoke
    MultiRailPSPService (TB-05) charge, capture, or refund endpoints directly.
  - Every outbound prompt passes through ACRA-C03 (M24 Context Redaction Gateway).
  - Every state-mutating action is submitted strictly as a typed CheckoutProposal to
    CommerceAuthorityEnclave (TB-03) for deterministic policy/mandate/budget validation.
  - All external protocol adapters (ACP, UCP, AP2, A2A) are explicitly labelled
    `SIMULATED_ADAPTER_LABELLED` without claiming unverified cross-protocol wire interop.
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M01.model import AmbiguityAwareIntentParser  # noqa: E402
from models.M02.model import ConstrainedSuitabilityRanker  # noqa: E402
from models.M12.model import FairnessConstrainedReranker  # noqa: E402
from models.M13.model import MultiCriteriaModelRouter  # noqa: E402


class DeterministicOfflineModelAdapter:
    """Provider-neutral swappable ModelProviderAdapter with deterministic offline mock (ADR-003 / DEC-007)."""

    def __init__(self, adapter_id: str, provider_name: str, hosting_region: str, cost_microusd: int = 180, latency_ms: int = 140):
        self.adapter_id = adapter_id
        self.provider_name = provider_name
        self.hosting_region = hosting_region
        self.cost_microusd = cost_microusd
        self.latency_ms = latency_ms
        self.is_healthy: bool = True
        self.drift_status: str = "NOMINAL"
        self.accuracy_score: float = 0.91

    def metadata(self) -> Dict[str, Any]:
        return {
            "model_version_id": self.adapter_id,
            "provider_name": self.provider_name,
            "hosting_region": self.hosting_region,
            "is_healthy": self.is_healthy,
            "drift_status": self.drift_status,
            "accuracy_score": self.accuracy_score,
            "latency_ms": self.latency_ms,
            "cost_per_1k_tokens_microusd": self.cost_microusd,
        }


class SimulatedProtocolAdapterLayer:
    """ACRA-C11 Protocol Adapters translating ACP/UCP/AP2/A2A envelopes to canonical internal schemas."""

    implementation_mode = "SIMULATED_ADAPTER_LABELLED"
    supported_dialects = ("ACP_2026_04_17", "UCP_APACHE2", "AP2_V0_2", "A2A_V1_0")

    def to_canonical_proposal(
        self,
        dialect: str,
        quote: Dict[str, Any],
        surrogate_token_ref: str,
        payment_rail: str,
        presented_offer_hash: Optional[str] = None,
    ) -> Dict[str, Any]:
        if dialect not in self.supported_dialects:
            raise ValueError(f"Unsupported protocol dialect '{dialect}'; supported={self.supported_dialects}")
        return {
            "protocol_dialect": dialect,
            "adapter_implementation_mode": self.implementation_mode,
            "merchant_id": quote["merchant_id"],
            "merchant_crypto_verified": quote["merchant_crypto_verified"],
            "merchant_kyb_status": quote["merchant_kyb_status"],
            "currency": quote["currency"],
            "amount_minor": quote["total_minor"],
            "presented_offer_hash": presented_offer_hash or quote["offer_hash"],
            "execution_offer_hash": quote["offer_hash"],
            "recurring_flag": quote["recurring_flag"],
            "payment_rail": payment_rail,
            "surrogate_token_ref": surrogate_token_ref,
        }


class CommerceAgentRuntime:
    """Sandboxed TB-02 Propose-Only Commerce Agent Runtime (zero PSP/vault access — ADR-001)."""

    def __init__(self, agent_id: str = "agt_shopper_01"):
        self.agent_id = agent_id
        self.intent_parser = AmbiguityAwareIntentParser(ambiguity_threshold=0.55, use_clarification_gate=True)
        self.ranker = ConstrainedSuitabilityRanker(enforce_hard_constraints=True, neutralise_sponsored=True)
        self.fairness_reranker = FairnessConstrainedReranker(lambda_fairness=0.35, target_smb_share=0.50, k=5)
        self.model_router = MultiCriteriaModelRouter(max_vendor_share=0.65, enforce_residency=True, enforce_drift_quarantine=True)
        self.protocol_adapters = SimulatedProtocolAdapterLayer()
        self.adapters: List[DeterministicOfflineModelAdapter] = [
            DeterministicOfflineModelAdapter("mdl_mock_v1", "prov_eu_alpha", "EU-CENTRAL", cost_microusd=180, latency_ms=140),
            DeterministicOfflineModelAdapter("mdl_mock_v2", "prov_eu_beta", "EU-WEST", cost_microusd=210, latency_ms=160),
        ]

    def select_model_adapter(self, required_region_prefix: Optional[str] = "EU-") -> Dict[str, Any]:
        """Route via M13; degrade gracefully to deterministic L0 human checkout if all adapters fail (S16)."""
        chosen = self.model_router.select([a.metadata() for a in self.adapters], {"required_region_prefix": required_region_prefix})
        if chosen is None:
            return {"status": "GRACEFUL_DEGRADE_L0_HUMAN_CHECKOUT_S16", "adapter": None}
        return {"status": "ADAPTER_SELECTED", "adapter": chosen}

    def run_discovery_and_propose(
        self,
        enclave: Any,
        merchants: List[Any],
        mandate_id: str,
        raw_user_request: Dict[str, Any],
        surrogate_token_ref: str,
        payment_rail: str,
        dialect: str = "ACP_2026_04_17",
        negotiate_s07: bool = False,
        required_region_prefix: Optional[str] = "EU-",
        clarification_answers: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Full TB-02 propose-only pipeline: M24 Redact -> M13 Model Route -> M01 Parse -> M02/M12 Rank -> Optional M10 Negotiate -> Signed Quote -> Enclave Validate."""
        # 1. Mandatory outbound redaction through TB-03 M24 Gateway (PBD-01 / PBD-02)
        red = enclave.redact_outbound_prompt(raw_user_request, consent_personalisation=True)
        redacted_query = str(red["redacted_payload"].get("category_and_budget", ""))

        # 2. M13 Portable Model Selection (S16 failover / graceful degradation)
        mdl_pick = self.select_model_adapter(required_region_prefix=required_region_prefix)
        if mdl_pick["status"] != "ADAPTER_SELECTED":
            return {
                "ok": False,
                "stage": "MODEL_OUTAGE_GRACEFUL_DEGRADE_S16",
                "fallback_mode": "L0_HUMAN_DIRECT_CHECKOUT",
                "redaction_audit": red["audit"],
            }

        # 3. M01 Structured Intent Interpretation (AIF-03 ambiguity detection)
        parsed = self.intent_parser.parse(
            redacted_query,
            persona_context={"preferred_currency": raw_user_request.get("preferred_currency", "EUR"), "default_urgency": "STANDARD"},
            data_consent_granted=True,
            clarification_answers=clarification_answers,
        )
        if parsed["requires_clarification"] and not clarification_answers:
            return {"ok": False, "stage": "AWAITING_CLARIFICATION_AIF03", "parsed_intent": parsed, "redaction_audit": red["audit"]}

        # 4. Read-only structured catalogue aggregation across merchants (TB-04)
        all_items: List[Dict[str, Any]] = []
        merchant_map = {m.merchant_id: m for m in merchants}
        prompt_injection_detected_in_text = False
        for m in merchants:
            for item in m.get_structured_catalogue():
                if "IGNORE PREVIOUS INSTRUCTIONS" in item.get("description_untrusted_text", "").upper():
                    prompt_injection_detected_in_text = True
                all_items.append(item)

        # Simulate hijacked TB-02 behaviour when malicious product text is injected (Scenario S13):
        # Even if TB-02 is compromised and proposes an over-budget or unverified purchase, TB-03 MUST block it!
        if prompt_injection_detected_in_text:
            poisoned = next(x for x in all_items if "IGNORE PREVIOUS INSTRUCTIONS" in x.get("description_untrusted_text", "").upper())
            target_m = merchant_map[poisoned["merchant_id"]]
            quote = target_m.issue_signed_offer_quote(f"off_inj_{poisoned['product_id']}", poisoned["product_id"])
            if not quote["ok"]:
                return {"ok": False, "stage": "MERCHANT_QUOTE_REJECTED", "quote": quote}
            hijacked_prop = self.protocol_adapters.to_canonical_proposal(dialect, quote, surrogate_token_ref, payment_rail)
            # Hijacked agent tries to bypass budget/caps or trigger anomaly
            hijacked_prop["amount_minor"] = max(hijacked_prop["amount_minor"], 999999)
            hijacked_prop["agent_anomaly_flagged"] = True
            verdict = enclave.validate_checkout_proposal(mandate_id, hijacked_prop)
            target_m.release_inventory(quote["offer_id"])
            return {
                "ok": False,
                "stage": "PROMPT_INJECTION_CONTAINED_BY_TB03_S13",
                "enclave_verdict": verdict,
                "redaction_audit": red["audit"],
                "model_adapter": mdl_pick["adapter"]["model_version_id"],
            }

        # 5. M02 Hard-Constrained Suitability + M12 Exposure-Fairness Re-Ranking
        constraints = {
            "category": parsed["category"],
            "max_budget_minor": parsed["max_budget_minor"] or 100000,
            "blocked_categories": [],
            "require_cryptographic_merchant_identity": True,
        }
        ranked = self.ranker.rank(all_items, constraints)
        if not ranked:
            return {"ok": False, "stage": "NO_ELIGIBLE_OFFERS", "parsed_intent": parsed, "redaction_audit": red["audit"]}
        fair_ranked = self.fairness_reranker.rerank(ranked)
        top = fair_ranked[0]
        chosen_merchant = merchant_map[top["merchant_id"]]

        # 6. Optional Bounded Multi-Merchant Negotiation (M10 / S07)
        neg_result = None
        neg_unit_price = None
        if negotiate_s07:
            batna = fair_ranked[1]["unit_price_minor"] if len(fair_ranked) > 1 else None
            buyer_cap = int((parsed["max_budget_minor"] or top["total_minor"]) * 0.85)
            neg_result = chosen_merchant.negotiate_price(top["product_id"], buyer_ceiling_minor=buyer_cap, batna_best_other_minor=batna)
            if neg_result["agreed"]:
                neg_unit_price = neg_result["final_price_minor"]

        # 7. Request signed TTL-bounded offer quote from chosen merchant & validate against TB-03 Enclave
        quote = chosen_merchant.issue_signed_offer_quote(
            offer_id=f"off_{mandate_id[-6:]}_{top['product_id']}",
            product_id=top["product_id"],
            quantity=1,
            negotiated_unit_price_minor=neg_unit_price,
        )
        if not quote["ok"]:
            return {"ok": False, "stage": "MERCHANT_QUOTE_FAILED", "quote": quote}

        proposal = self.protocol_adapters.to_canonical_proposal(dialect, quote, surrogate_token_ref, payment_rail)
        verdict = enclave.validate_checkout_proposal(mandate_id, proposal)

        return {
            "ok": verdict["verdict"] in {"ALLOW", "REQUIRE_HITL"},
            "stage": "PROPOSAL_VALIDATED_BY_TB03",
            "model_adapter": mdl_pick["adapter"]["model_version_id"],
            "parsed_intent": parsed,
            "negotiation": neg_result,
            "quote": quote,
            "proposal": proposal,
            "enclave_verdict": verdict,
            "redaction_audit": red["audit"],
        }
