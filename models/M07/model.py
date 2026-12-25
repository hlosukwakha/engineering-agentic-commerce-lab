"""M07: Agent Transaction Risk — Deterministic Rules vs Calibrated Logistic vs Monotonic GBDT.

Enforces strict temporal train/test separation (days 0-55 train, days 56-84 drift test)
and strictly excludes all post-outcome leakage features (disputes, refunds, chargebacks,
reconciliation outcomes).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline

# Strictly pre-authorisation observable features ONLY (zero post-outcome leakage)
FEATURE_NAMES = [
    "log_total_minor",
    "is_cross_border",
    "merchant_trust_m03",
    "merchant_crypto_verified",
    "is_prompt_injection_signal",
    "is_high_autonomy_l3_l4",
    "is_hedonic",
    "is_irreversible_rail",
    "is_vulnerable_consumer",
    "approval_prompts_shown",
]


def extract_feature_matrix(records: List[Dict[str, Any]], include_m03_trust: bool = True) -> np.ndarray:
    rows = []
    for r in records:
        rows.append([
            math.log1p(max(0, r["total_minor"])),
            float(r["is_cross_border"]),
            float(r["merchant_trust_m03"]) if include_m03_trust else 0.5,
            float(r["merchant_crypto_verified"]),
            float(r["is_prompt_injection_signal"]),
            float(r["is_high_autonomy_l3_l4"]),
            float(r["is_hedonic"]),
            float(r["is_irreversible_rail"]),
            float(r["is_vulnerable_consumer"]),
            float(r["approval_prompts_shown"]),
        ])
    return np.array(rows, dtype=float)


def rule_based_risk_baseline(records: List[Dict[str, Any]]) -> np.ndarray:
    """Simple deterministic velocity & fraud-rule scoring baseline."""
    scores = []
    for r in records:
        s = 0.02
        if r["merchant_trust_m03"] < 0.55 or not r["merchant_crypto_verified"]:
            s += 0.32
        if r["is_prompt_injection_signal"]:
            s += 0.28
        if r["is_cross_border"]:
            s += 0.10
        if r["total_minor"] > 20000:
            s += 0.08
        scores.append(min(0.99, s))
    return np.array(scores, dtype=float)


class CalibratedLogisticRiskModel:
    """Interpretable L2 logistic regression with sigmoid probability calibration."""

    def __init__(self, seed: int = 42, include_m03_trust: bool = True):
        self.include_m03_trust = include_m03_trust
        base = Pipeline([
            ("scaler", StandardScaler()),
            ("clf", LogisticRegression(C=0.5, class_weight="balanced", random_state=seed, max_iter=500)),
        ])
        self.model = CalibratedClassifierCV(base, method="sigmoid", cv=3)

    def fit(self, records: List[Dict[str, Any]], y: np.ndarray) -> "CalibratedLogisticRiskModel":
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        self.model.fit(X, y)
        return self

    def predict_proba(self, records: List[Dict[str, Any]]) -> np.ndarray:
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        return self.model.predict_proba(X)[:, 1]


class MonotonicGBDTRiskModel:
    """Gradient-boosted decision trees with domain monotonic constraints."""

    def __init__(self, seed: int = 42, include_m03_trust: bool = True):
        self.include_m03_trust = include_m03_trust
        # Monotonic: +1 log_total, +1 cross_border, -1 merchant_trust, -1 crypto_ok, +1 prompt_inj, rest 0
        mono = [1, 1, -1, -1, 1, 0, 0, 0, 0, 0]
        self.model = HistGradientBoostingClassifier(
            max_iter=80,
            max_depth=3,
            learning_rate=0.06,
            min_samples_leaf=15,
            l2_regularization=1.0,
            monotonic_cst=mono,
            random_state=seed,
        )

    def fit(self, records: List[Dict[str, Any]], y: np.ndarray) -> "MonotonicGBDTRiskModel":
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        # Mild class weighting via sample_weight
        pos_w = max(1.0, float((y == 0).sum()) / max(1.0, float((y == 1).sum())))
        sw = np.where(y == 1, min(pos_w, 12.0), 1.0)
        self.model.fit(X, y, sample_weight=sw)
        return self

    def predict_proba(self, records: List[Dict[str, Any]]) -> np.ndarray:
        X = extract_feature_matrix(records, include_m03_trust=self.include_m03_trust)
        return self.model.predict_proba(X)[:, 1]
