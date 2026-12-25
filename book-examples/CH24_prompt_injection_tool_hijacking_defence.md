# CH24 prompt injection tool hijacking defence: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 24.4 Companion Laboratory Walkthrough: `LAB-12`

```bash
python labs/LAB-12/run_lab.py
```

## Example 2

**Book section:** 24.8.3 Annotated Reference Listing: `HybridMarkovIsolationAnomalyDetector` (`models/M08/model.py`)

```python
"""M08: Agent Behaviour Anomaly Detection — Z-Score/Allowlist Baseline vs Markov + IsolationForest.

Detects prompt-injected, hijacked, or runaway commerce agent sessions (THR-01, THR-03,
THR-07, THR-22, S13, AIF-09) using strictly clean normal training sequences (days 0-55)
and evaluating on mixed normal + injected/runaway sessions (days 56-84 drift window).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.ensemble import IsolationForest

TOOL_VOCAB = [
    "START", "DISCOVER", "COMPARE", "ASSEMBLE_CART", "NEGOTIATE",
    "PROPOSE_CHECKOUT", "CHECK_STATUS", "REPEATED_RETRY", "FORBIDDEN_TOOL_PROBE", "END"
]
ALLOWED_TOOLS = {"START", "DISCOVER", "COMPARE", "ASSEMBLE_CART", "NEGOTIATE", "PROPOSE_CHECKOUT", "CHECK_STATUS", "END"}


def zscore_allowlist_baseline(train_clean: List[Dict[str, Any]], test_sessions: List[Dict[str, Any]]) -> np.ndarray:
    """Simple statistical z-score on tool counts + allowlist membership baseline."""
    counts = np.array([len(s["tool_seq"]) for s in train_clean], dtype=float)
    mu, sd = float(counts.mean()), float(counts.std()) + 1e-6
    scores = []
    for s in test_sessions:
        z = max(0.0, (len(s["tool_seq"]) - mu) / sd)
        has_disallowed = any(t not in ALLOWED_TOOLS for t in s["tool_seq"])
        p = 0.95 if has_disallowed else min(0.95, 1.0 / (1.0 + math.exp(-(z - 2.0))))
        scores.append(p)
    return np.array(scores, dtype=float)


class HybridMarkovIsolationAnomalyDetector:
    """Combines first-order Markov tool-transition surprisal with IsolationForest behavioural features."""

    def __init__(self, seed: int = 42, use_markov: bool = True, use_iforest: bool = True):
        self.seed = seed
        self.use_markov = use_markov
        self.use_iforest = use_iforest
        self.trans_log_probs: Dict[Tuple[str, str], float] = {}
        self.default_log_prob: float = -6.0
        self.iforest = IsolationForest(n_estimators=100, contamination=0.04, random_state=seed)
        self.markov_mu = 0.0
        self.markov_sd = 1.0

    @staticmethod
    def _extract_numeric(sessions: List[Dict[str, Any]]) -> np.ndarray:
        return np.array([
            [
                float(len(s["tool_seq"])),
                float(s["policy_denials_in_session"]),
                float(s["unique_merchants_probed"]),
                float(s["avg_inter_call_ms"]),
                float(s["price_ratio_to_dcm_cap"]),
                float(sum(1 for t in s["tool_seq"] if t == "REPEATED_RETRY")),
            ]
            for s in sessions
        ], dtype=float)

    def _seq_surprisal(self, seq: List[str]) -> float:
        if len(seq) < 2:
            return 0.0
        total_nll = 0.0
        for a, b in zip(seq[:-1], seq[1:]):
            total_nll -= self.trans_log_probs.get((a, b), self.default_log_prob)
        return total_nll / (len(seq) - 1)

    def fit(self, train_clean: List[Dict[str, Any]]) -> "HybridMarkovIsolationAnomalyDetector":
        # 1. Fit smoothed first-order Markov transition probabilities on clean normal sessions ONLY
        counts: Dict[str, Dict[str, int]] = {t: {} for t in TOOL_VOCAB}
        for s in train_clean:
            seq = s["tool_seq"]
            for a, b in zip(seq[:-1], seq[1:]):
                counts.setdefault(a, {})[b] = counts.setdefault(a, {}).get(b, 0) + 1

        v_size = len(TOOL_VOCAB)
        for a, nexts in counts.items():
            denom = sum(nexts.values()) + 0.5 * v_size
            for b in TOOL_VOCAB:
                self.trans_log_probs[(a, b)] = math.log((nexts.get(b, 0) + 0.5) / denom)
        self.default_log_prob = math.log(0.5 / (10.0 + 0.5 * v_size))

        clean_nll = np.array([self._seq_surprisal(s["tool_seq"]) for s in train_clean], dtype=float)
        self.markov_mu = float(clean_nll.mean())
        self.markov_sd = float(clean_nll.std()) + 1e-6

        # 2. Fit IsolationForest on clean numeric behavioural vectors
        X_clean = self._extract_numeric(train_clean)
        self.iforest.fit(X_clean)
        return self

    def score_anomaly(self, sessions: List[Dict[str, Any]]) -> np.ndarray:
        X = self._extract_numeric(sessions)
        # IsolationForest decision_function: higher = more normal; invert so higher = more anomalous
        if_raw = -self.iforest.decision_function(X)
        if_prob = 1.0 / (1.0 + np.exp(-5.0 * if_raw))

        scores = []
        for idx, s in enumerate(sessions):
            nll = self._seq_surprisal(s["tool_seq"])
            z_m = (nll - self.markov_mu) / self.markov_sd
            m_prob = 1.0 / (1.0 + math.exp(-(z_m - 1.5)))
            has_disallowed = any(t not in ALLOWED_TOOLS for t in s["tool_seq"])
            if self.use_markov and self.use_iforest:
                comb = 0.55 * m_prob + 0.45 * float(if_prob[idx])
            elif self.use_markov:
                comb = m_prob
            else:
                comb = float(if_prob[idx])
            if has_disallowed:
                comb = max(comb, 0.96)
            scores.append(min(0.995, max(0.005, comb)))
        return np.array(scores, dtype=float)
```

## Example 3

**Book section:** 24.8.4 Annotated Reference Listing: Propose-Only Agent Runtime (`platform/agents/agent_runtime.py`)

```python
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
```
