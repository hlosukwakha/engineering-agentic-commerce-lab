"""M01: Consumer Intent Interpretation — Baseline vs Ambiguity-Aware Parser.

Translates natural-language shopping intents into structured commercial constraints
and calibrated ambiguity scores (triggering AIF-03 clarification when implicitness
is high, directly addressing EComAgentBench distributed-hidden-intent failure modes).
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional, Tuple

CATEGORY_KEYWORDS = {
    "groceries": ["groceries", "grocery", "food", "milk", "bread", "vegetables", "supermarket"],
    "household_essentials": ["detergent", "soap", "paper", "cleaning", "household", "essentials"],
    "electronics": ["laptop", "headphones", "charger", "monitor", "electronics", "usb", "keyboard"],
    "apparel": ["jacket", "shoes", "shirt", "coat", "dress", "apparel", "sneakers"],
    "digital_media": ["ebook", "audiobook", "album", "movie", "game", "digital"],
    "cloud_subscriptions": ["subscription", "cloud", "storage", "plan", "monthly"],
    "travel_services": ["flight", "hotel", "train", "ticket", "travel"],
}

REQUIRED_SLOTS = ["category", "max_budget_minor", "currency", "delivery_urgency"]


def extract_slots_baseline(query: str) -> Dict[str, Any]:
    """Simple deterministic regex/keyword slot-filling baseline (no ambiguity gate)."""
    q = query.lower()
    category = None
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(k in q for k in kws):
            category = cat
            break

    cur = None
    if "eur" in q or "€" in q:
        cur = "EUR"
    elif "gbp" in q or "£" in q:
        cur = "GBP"
    elif "usd" in q or "$" in q:
        cur = "USD"
    elif "kes" in q:
        cur = "KES"

    budget_minor = None
    m = re.search(r"(?:under|max|below|budget|€|\$|£|eur|gbp|usd|kes)\s*([0-9]+(?:\.[0-9]{1,2})?)", q)
    if m:
        budget_minor = int(round(float(m.group(1)) * 100))

    urgency = None
    if any(w in q for w in ["today", "express", "tomorrow", "urgent", "next-day"]):
        urgency = "EXPRESS"
    elif any(w in q for w in ["standard", "normal", "week", "whenever"]):
        urgency = "STANDARD"

    return {
        "category": category,
        "max_budget_minor": budget_minor,
        "currency": cur,
        "delivery_urgency": urgency,
        "ambiguity_score": 0.0,
        "requires_clarification": False,
    }


class AmbiguityAwareIntentParser:
    """Schema-constrained parser with consented persona merging and calibrated ambiguity scoring."""

    def __init__(self, ambiguity_threshold: float = 0.35, use_clarification_gate: bool = True):
        self.ambiguity_threshold = ambiguity_threshold
        self.use_clarification_gate = use_clarification_gate

    def parse(
        self,
        query: str,
        persona_context: Optional[Dict[str, Any]] = None,
        data_consent_granted: bool = True,
        clarification_answers: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        slots = extract_slots_baseline(query)
        q = query.lower()

        # Detect conflicting or vague phrasing
        has_conflict = ("cheap" in q and "luxury" in q) or ("under" in q and "over" in q)
        has_vague_ref = any(w in q for w in ["something nice", "usual", "gift", "best one", "whatever"])

        # Step 1: Merge consented persona defaults ONLY when DataConsentReceipt permits (ADR-007)
        inferred_from_persona: List[str] = []
        if data_consent_granted and persona_context:
            if slots["currency"] is None and persona_context.get("preferred_currency"):
                slots["currency"] = persona_context["preferred_currency"]
                inferred_from_persona.append("currency")
            if slots["delivery_urgency"] is None and persona_context.get("default_urgency"):
                slots["delivery_urgency"] = persona_context["default_urgency"]
                inferred_from_persona.append("delivery_urgency")
            if slots["category"] is None and "usual" in q and persona_context.get("usual_category"):
                slots["category"] = persona_context["usual_category"]
                inferred_from_persona.append("category")

        # Step 2: Compute calibrated ambiguity score A(q) in [0, 1]
        missing = [k for k in REQUIRED_SLOTS if slots[k] is None]
        slot_weights = {"category": 0.40, "max_budget_minor": 0.35, "currency": 0.15, "delivery_urgency": 0.10}
        ambiguity = sum(slot_weights[k] for k in missing)
        if has_conflict:
            ambiguity = min(1.0, ambiguity + 0.45)
        if has_vague_ref:
            ambiguity = min(1.0, ambiguity + 0.20)
        if "category" in inferred_from_persona:
            ambiguity = min(1.0, ambiguity + 0.12)
        ambiguity = round(ambiguity, 4)

        requires_clarification = self.use_clarification_gate and (ambiguity >= self.ambiguity_threshold)
        clarified_slots: List[str] = []

        # Step 3: If clarification gate triggers and user answers are provided, resolve missing slots deterministically
        if requires_clarification and clarification_answers:
            for k in REQUIRED_SLOTS:
                if (slots[k] is None or has_conflict or has_vague_ref) and k in clarification_answers:
                    slots[k] = clarification_answers[k]
                    clarified_slots.append(k)
            post_missing = [k for k in REQUIRED_SLOTS if slots[k] is None]
            post_ambiguity = round(sum(slot_weights[k] for k in post_missing), 4)
        else:
            post_ambiguity = ambiguity

        return {
            **slots,
            "initial_ambiguity_score": ambiguity,
            "post_ambiguity_score": post_ambiguity,
            "requires_clarification": requires_clarification,
            "inferred_from_persona": inferred_from_persona,
            "clarified_slots": clarified_slots,
            "has_conflict": has_conflict,
        }
