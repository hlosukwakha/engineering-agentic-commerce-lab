"""M14: Dispute Classification — Deterministic Rule Tree vs TF-IDF Linear Advisory Classifier.

Maps dispute claims across all 17 mandatory Section 16 dispute types (DSP-01..DSP-17).
STRICT GOVERNANCE INVARIANT (H-ETH-02 / Section 16): Strictly ADVISORY triage only;
unilateral LLM/ML binding adjudication of contested consumer rights is prohibited.
"""
from __future__ import annotations

from typing import Any, Dict, List, Tuple
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

DISPUTE_KEYWORDS: List[Tuple[str, List[str]]] = [
    ("DSP-17", ["missing evidence", "no pod", "corrupted hash", "incomplete record", "missing artifact"]),
    ("DSP-02", ["exceeded budget", "revoked mandate", "mandate violation", "over cap", "unlisted merchant"]),
    ("DSP-01", ["unauthorised", "did not authorise", "never ordered", "stolen credential", "fraudulent charge"]),
    ("DSP-06", ["charged twice", "duplicate debit", "billed multiple", "double charge"]),
    ("DSP-11", ["unwanted renewal", "subscription", "recurring charge", "blocked cancellation", "auto-renew"]),
    ("DSP-08", ["never arrived", "not delivered", "non-delivery", "missing parcel", "never provisioned"]),
    ("DSP-09", ["damaged", "broken", "defective", "does not work", "unsafe product"]),
    ("DSP-05", ["wrong amount", "overcharged", "price changed", "higher total", "tax mismatch"]),
    ("DSP-07", ["scam seller", "fake merchant", "impersonated", "shell store"]),
    ("DSP-10", ["misleading", "sponsored bias", "fake description", "dark pattern", "not as advertised"]),
    ("DSP-12", ["refund never arrived", "failed refund", "missing credit", "refund not settled"]),
    ("DSP-14", ["model outage", "provider failure", "upstream api error", "llm crashed"]),
    ("DSP-15", ["conflicting agent", "two agents", "cancelled while agent bought", "simultaneous order"]),
    ("DSP-16", ["timeout", "reconciliation mismatch", "settlement error", "pending uncertain"]),
    ("DSP-04", ["wrong size", "wrong sku", "unapproved substitution", "wrong item"]),
    ("DSP-03", ["misunderstood", "wrong goal", "not what i meant", "misinterpreted intent"]),
    ("DSP-13", ["agent bug", "order-field drift", "software glitch", "agent error"]),
]


def deterministic_rule_tree_baseline(claim_text: str, evidence_gap: bool = False, mandate_breach: bool = False) -> Dict[str, Any]:
    """Deterministic taxonomy keyword/flag rule tree baseline (strictly advisory)."""
    if evidence_gap:
        pred = "DSP-17"
    elif mandate_breach:
        pred = "DSP-02"
    else:
        txt = claim_text.lower()
        pred = "DSP-13"
        for code, kws in DISPUTE_KEYWORDS:
            if any(k in txt for k in kws):
                pred = code
                break
    return {
        "advisory_dispute_type": pred,
        "binding_adjudication_permitted": False,
        "human_adjudicator_required": True,
    }


class DisputeAdvisoryClassifier:
    """TF-IDF + L2 Logistic Regression advisory classifier with deterministic safety overrides."""

    def __init__(self, seed: int = 42, use_deterministic_overrides: bool = True):
        self.use_deterministic_overrides = use_deterministic_overrides
        self.pipe = Pipeline([
            ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_features=1200)),
            ("clf", LogisticRegression(C=2.0, class_weight="balanced", max_iter=500, random_state=seed)),
        ])
        self.classes_: List[str] = []

    def fit(self, texts: List[str], labels: List[str]) -> "DisputeAdvisoryClassifier":
        self.pipe.fit(texts, labels)
        self.classes_ = list(self.pipe.classes_)
        return self

    def predict_advisory(self, records: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        texts = [r["text"] for r in records]
        probs = self.pipe.predict_proba(texts)
        outputs = []
        for idx, r in enumerate(records):
            p_vec = probs[idx]
            order = np.argsort(-p_vec)
            top3 = [(self.classes_[i], round(float(p_vec[i]), 4)) for i in order[:3]]
            pred = top3[0][0]
            conf = top3[0][1]
            override = None
            if self.use_deterministic_overrides:
                if r.get("evidence_gap"):
                    pred = "DSP-17"
                    override = "DETERMINISTIC_S21_EVIDENCE_GAP"
                elif r.get("mandate_breach"):
                    pred = "DSP-02"
                    override = "DETERMINISTIC_M04_MANDATE_BREACH"
            outputs.append({
                "advisory_dispute_type": pred,
                "confidence": conf,
                "top3_advisory": top3,
                "deterministic_override": override,
                "binding_adjudication_permitted": False,
                "human_adjudicator_required": True,
            })
        return outputs
