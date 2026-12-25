# CH17 comparison ranking merchant trust: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 17.5 Companion Laboratory Walkthrough: `LAB-08`

```bash
python labs/LAB-08/run_lab.py
```

## Example 2

**Book section:** 17.7.4 Annotated Reference Listing: `BayesianMerchantTrustModel` (`models/M03/model.py`)

```python
"""M03: Merchant Trust Assessment — Rule Scorecard vs Bayesian Beta-Binomial vs Calibrated Logistic.

Quantifies merchant reliability and uncertainty (supporting AIF-05 novel-merchant
escalation and THR-04/THR-17 impersonation/fraudulent-merchant defence).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.linear_model import LogisticRegression


def rule_scorecard_baseline(m: Dict[str, Any]) -> float:
    """Simple deterministic credential & fulfilment scorecard baseline."""
    if m["kyb_status"] != "VERIFIED" or not m["crypto_ok"]:
        return 0.15
    score = 0.70
    if m["delivered_count"] >= 5:
        score += 0.15
    if m["dispute_rate"] > 0.08:
        score -= 0.35
    if m["delay_rate"] > 0.15:
        score -= 0.15
    return round(max(0.01, min(0.99, score)), 4)


class BayesianMerchantTrustModel:
    """Conjugate Beta-Binomial merchant trust estimator with explicit uncertainty intervals."""

    def __init__(self, prior_alpha: float = 3.0, prior_beta: float = 1.5, crypto_penalty: float = 0.55):
        self.prior_alpha = prior_alpha
        self.prior_beta = prior_beta
        self.crypto_penalty = crypto_penalty

    def score_merchant(self, m: Dict[str, Any]) -> Dict[str, Any]:
        # Hard cryptographic/KYB gate: unverified merchants cannot achieve high trust
        successes = float(m["delivered_count"])
        failures = float(m["dispute_count"] * 3.0 + m["delay_count"] * 1.0 + m["fraud_count"] * 4.0)
        alpha_post = self.prior_alpha + successes
        beta_post = self.prior_beta + failures
        mean_trust = alpha_post / (alpha_post + beta_post)
        var_post = (alpha_post * beta_post) / (((alpha_post + beta_post) ** 2) * (alpha_post + beta_post + 1.0))
        ci_width = 3.92 * math.sqrt(var_post)  # ~95% normal approx width

        if not m["crypto_ok"] or m["kyb_status"] != "VERIFIED":
            mean_trust *= (1.0 - self.crypto_penalty)

        is_novel = (m["total_orders"] < 5) or (ci_width > 0.25)
        return {
            "merchant_id": m["merchant_id"],
            "trust_probability": round(max(0.01, min(0.99, mean_trust)), 4),
            "uncertainty_ci95_width": round(ci_width, 4),
            "trigger_novel_merchant_aif05": is_novel,
        }


class LogisticMerchantTrustModel:
    """L2-regularised logistic regression candidate trained on historical merchant features."""

    def __init__(self, seed: int = 42):
        self.clf = LogisticRegression(C=1.0, class_weight="balanced", random_state=seed, max_iter=500)
        self.fitted = False

    @staticmethod
    def _featurise(rows: List[Dict[str, Any]]) -> np.ndarray:
        return np.array([
            [
                1.0 if r["kyb_status"] == "VERIFIED" else 0.0,
                float(r["crypto_ok"]),
                float(r["dispute_rate"]),
                float(r["delay_rate"]),
                float(r["fraud_rate"]),
                math.log1p(r["total_orders"]),
                1.0 if r["missing_gtin_rate"] > 0.25 else 0.0,
            ]
            for r in rows
        ], dtype=float)

    def fit(self, train_rows: List[Dict[str, Any]], y_reliable: List[int]) -> "LogisticMerchantTrustModel":
        X = self._featurise(train_rows)
        self.clf.fit(X, np.array(y_reliable, dtype=int))
        self.fitted = True
        return self

    def predict_proba(self, rows: List[Dict[str, Any]]) -> List[float]:
        X = self._featurise(rows)
        return [round(float(p), 4) for p in self.clf.predict_proba(X)[:, 1]]
```
