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
