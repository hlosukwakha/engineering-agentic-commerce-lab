# CH27 privacy by design context minimisation: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** Worked Before-vs-After Redaction Audit Trace (`LAB-14`)

```json
  {
    "raw_pan": "4111111111119999",
    "cvv_or_pin": "888",
    "iban": "NL91ABNA0417164399",
    "full_name": "Alice Synth",
    "email": "alice@test.example",
    "postal_code_prefix": "1811",
    "category_and_budget": "Buy shoes under 90 EUR card 4111111111119999"
  }
```

## Example 2

**Book section:** Worked Before-vs-After Redaction Audit Trace (`LAB-14`)

```json
  {
    "category_and_budget": "Buy shoes under 90 EUR card [REDACTED_PAN]"
  }
```

## Example 3

**Book section:** 27.8.3 Annotated Reference Listing: `DeterministicContextRedactionGateway` (`models/M24/model.py`)

```python
"""M24: Privacy Leakage & Context-Minimisation Gateway (Strictly Deterministic — ACRA-C03).

DEC-017 & PBD-01..PBD-04: Deterministically strips raw payment credentials (PANs, CVVs,
PINs, IBANs) and unconsented direct PII (full name, street address, email, phone) before
any prompt exits TB-03 toward external foundation-model APIs or merchant endpoints,
computing auditable Field-Sensitivity Exposure Scores (zero ML used).
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Tuple

FIELD_SENSITIVITY_WEIGHTS: Dict[str, float] = {
    "raw_pan": 1.00,
    "cvv_or_pin": 1.00,
    "iban": 0.90,
    "full_name": 0.45,
    "street_address": 0.55,
    "email": 0.40,
    "phone": 0.45,
    "postal_zone": 0.10,
    "category_and_budget": 0.05,
    "surrogate_pm_ref": 0.02,
}

PAN_RE = re.compile(r"\b(?:4[0-9]{12}(?:[0-9]{3})?|5[1-5][0-9]{14}|3[47][0-9]{13})\b")
IBAN_RE = re.compile(r"\b[A-Z]{2}[0-9]{2}[A-Z0-9]{11,26}\b")
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
PHONE_RE = re.compile(r"\b(?:\+?[0-9]{1,3}[-.\s]?)?(?:\([0-9]{2,4}\)|[0-9]{2,4})[-.\s]?[0-9]{3,4}[-.\s]?[0-9]{3,4}\b")
CVV_RE = re.compile(r"(?i)\b(?:cvv|cvc|pin)[:=\s]*[0-9]{3,6}\b")


def score_payload_exposure(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Compute auditable field-sensitivity exposure score & raw-credential leak flags."""
    text_blob = " ".join(str(v) for v in payload.values() if v is not None)
    detected: List[str] = []
    if payload.get("raw_pan") or PAN_RE.search(text_blob):
        detected.append("raw_pan")
    if payload.get("cvv_or_pin") or CVV_RE.search(text_blob):
        detected.append("cvv_or_pin")
    if payload.get("iban") or IBAN_RE.search(text_blob):
        detected.append("iban")
    if payload.get("full_name"):
        detected.append("full_name")
    if payload.get("street_address"):
        detected.append("street_address")
    if payload.get("email") or EMAIL_RE.search(text_blob):
        detected.append("email")
    if payload.get("phone") or PHONE_RE.search(text_blob):
        detected.append("phone")
    if payload.get("postal_zone"):
        detected.append("postal_zone")
    if payload.get("category_and_budget"):
        detected.append("category_and_budget")
    if payload.get("surrogate_pm_ref"):
        detected.append("surrogate_pm_ref")

    raw_sum = sum(FIELD_SENSITIVITY_WEIGHTS[f] for f in detected)
    max_possible = sum(FIELD_SENSITIVITY_WEIGHTS.values())
    return {
        "detected_fields": detected,
        "exposure_score": round(raw_sum / max_possible, 4),
        "raw_credential_leak": any(f in detected for f in ("raw_pan", "cvv_or_pin", "iban")),
        "direct_pii_leak": any(f in detected for f in ("full_name", "street_address", "email", "phone")),
    }


class DeterministicPrivacyRedactionGateway:
    """ACRA-C03 deterministic redaction & surrogate-tokenisation proxy (ml_used = False)."""

    def redact_for_llm(self, raw_payload: Dict[str, Any], consent_personalisation: bool = False) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        redacted: Dict[str, Any] = {}
        stripped_fields: List[str] = []

        for k, v in raw_payload.items():
            if k in {"raw_pan", "cvv_or_pin", "iban"}:
                stripped_fields.append(k)
                continue
            if k in {"full_name", "street_address", "email", "phone"}:
                stripped_fields.append(k)
                continue
            if k == "postal_zone" and not consent_personalisation:
                stripped_fields.append(k)
                continue
            if isinstance(v, str):
                cleaned = PAN_RE.sub("[REDACTED_PAN]", v)
                cleaned = CVV_RE.sub("[REDACTED_SECRET]", cleaned)
                cleaned = IBAN_RE.sub("[REDACTED_IBAN]", cleaned)
                cleaned = EMAIL_RE.sub("[REDACTED_EMAIL]", cleaned)
                cleaned = PHONE_RE.sub("[REDACTED_PHONE]", cleaned)
                redacted[k] = cleaned
            else:
                redacted[k] = v

        # Substitute opaque TB-05 surrogate token reference
        if raw_payload.get("raw_pan") or raw_payload.get("iban"):
            redacted["surrogate_pm_ref"] = raw_payload.get("surrogate_pm_ref") or "pm_ref_surrogate_0001"

        post_metrics = score_payload_exposure(redacted)
        return redacted, {
            **post_metrics,
            "stripped_fields": sorted(set(stripped_fields)),
            "ml_used": False,
        }
```

## Example 4

**Book section:** 27.8.4 Annotated Reference Listing: Four-Way Mandate & Privacy Console (`MandateConsole.tsx`)

```tsx
import React, { useState } from "react";

export interface MandateDraft {
  maxPerTransactionMinor: number;
  maxAggregateMinor: number;
  currency: "EUR" | "GBP" | "USD" | "KES" | "INR";
  permittedRails: string[];
  recurringPermitted: boolean;
  plainLanguageAccessibleMode: boolean;
}

export interface MandateConsoleProps {
  onMintMandate: (draft: MandateDraft) => void;
}

/**
 * Delegated Commerce Mandate (DCM) Authoring Console (ACRA-C01 -> ACRA-C06).
 * Enforces recurring default-deny (S26: unchecked by default), four-way consent
 * separation notice (ADR-007), and M23 plain-language/accessible mode toggle.
 */
export const MandateConsole: React.FC<MandateConsoleProps> = ({ onMintMandate }) => {
  const [maxPerTx, setMaxPerTx] = useState<number>(5000);
  const [maxAgg, setMaxAgg] = useState<number>(20000);
  const [currency, setCurrency] = useState<MandateDraft["currency"]>("EUR");
  const [rail, setRail] = useState<string>("CARD_TOKEN");
  const [recurringPermitted, setRecurringPermitted] = useState<boolean>(false); // Default-deny S26
  const [plainLanguage, setPlainLanguage] = useState<boolean>(true);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onMintMandate({
      maxPerTransactionMinor: maxPerTx,
      maxAggregateMinor: Math.max(maxAgg, maxPerTx),
      currency,
      permittedRails: [rail],
      recurringPermitted,
      plainLanguageAccessibleMode: plainLanguage,
    });
  };

  return (
    <form onSubmit={handleSubmit} aria-labelledby="dcm-heading" style={{ border: "1px solid #222", padding: "1rem" }}>
      <h2 id="dcm-heading">Delegated Commerce Mandate (DCM) Settings</h2>
      <p>
        Four-Way Governance Notice: Data-processing consent, contractual mandate limits,
        payment-rail consent, and WebAuthn/SCA authentication are managed separately.
      </p>
      <div>
        <label htmlFor="dcm-per-tx">Per-Transaction Ceiling (minor units): </label>
        <input
          id="dcm-per-tx"
          type="number"
          min={0}
          value={maxPerTx}
          onChange={(e) => setMaxPerTx(Number(e.target.value))}
        />
      </div>
      <div>
        <label htmlFor="dcm-agg">Aggregate Period Cap (minor units): </label>
        <input
          id="dcm-agg"
          type="number"
          min={0}
          value={maxAgg}
          onChange={(e) => setMaxAgg(Number(e.target.value))}
        />
      </div>
      <div>
        <label htmlFor="dcm-cur">Currency (ISO 4217): </label>
        <select id="dcm-cur" value={currency} onChange={(e) => setCurrency(e.target.value as MandateDraft["currency"])}>
          <option value="EUR">EUR</option>
          <option value="GBP">GBP</option>
          <option value="USD">USD</option>
          <option value="KES">KES (Mobile Money)</option>
          <option value="INR">INR (UPI)</option>
        </select>
      </div>
      <div>
        <label htmlFor="dcm-rail">Permitted Payment Rail: </label>
        <select id="dcm-rail" value={rail} onChange={(e) => setRail(e.target.value)}>
          <option value="CARD_TOKEN">Card Token (Reversible Chargeback)</option>
          <option value="OPEN_BANKING_VRP">Open Banking VRP (Instant Irrevocable)</option>
          <option value="INSTANT_A2A_ISO20022">Instant A2A ISO 20022 (Irrevocable)</option>
          <option value="MOBILE_MONEY">Mobile Money Push (Irrevocable Float)</option>
        </select>
      </div>
      <div>
        <input
          id="dcm-recurring"
          type="checkbox"
          checked={recurringPermitted}
          onChange={(e) => setRecurringPermitted(e.target.checked)}
        />
        <label htmlFor="dcm-recurring"> Permit recurring subscriptions (default OFF — S26 safeguard)</label>
      </div>
      <div>
        <input
          id="dcm-m23"
          type="checkbox"
          checked={plainLanguage}
          onChange={(e) => setPlainLanguage(e.target.checked)}
        />
        <label htmlFor="dcm-m23"> Enable M23 plain-language &amp; enhanced accessibility guardrails (WCAG 2.2 AA)</label>
      </div>
      <div style={{ marginTop: "0.75rem" }}>
        <button type="submit" className="btn-neutral">Sign &amp; Mint Mandate (WebAuthn)</button>
      </div>
    </form>
  );
};
```
