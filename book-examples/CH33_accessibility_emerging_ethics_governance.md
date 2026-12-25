# CH33 accessibility emerging ethics governance: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 33.8.3 Annotated Reference Listing: Deterministic Vulnerability & Accessibility Engine (`models/M23/model.py`)

```python
"""M23: Consumer Vulnerability and Accessibility Risk Stratification (Strictly Deterministic).

DEC-017 & Section 5.6: Uses transparent, auditable deterministic rules (ZERO opaque ML
classifiers) to assign protective guardrails (ENHANCED_M23 tier) covering lower autonomous
spend ceilings, mandatory AIF-07 irreversibility locks, WCAG 2.2 AA / plain-language /
low-bandwidth mobile modes, non-smartphone SCA fallback, and essential-budget protection.
"""
from __future__ import annotations

from typing import Any, Dict, List


def uniform_defaults_baseline(consumer: Dict[str, Any]) -> Dict[str, Any]:
    """Uniform one-size-fits-all baseline ignoring vulnerability and accessibility needs."""
    return {
        "protection_tier": "STANDARD",
        "max_autonomous_tx_minor": 15000,
        "require_irreversible_rail_hitl": False,
        "non_smartphone_sca_enabled": False,
        "essential_budget_reserve_share": 0.0,
        "ui_mode": "STANDARD_DESKTOP",
    }


class DeterministicVulnerabilityGuardrailEngine:
    """Transparent deterministic risk-stratification & accessibility guardrail engine (ml_used = False)."""

    def stratify(self, consumer: Dict[str, Any]) -> Dict[str, Any]:
        reasons: List[str] = []
        if consumer.get("vulnerability_tier") == "ENHANCED_M23":
            reasons.append("FINANCIAL_EMERGENCY_BUFFER_VULNERABILITY")
        if consumer.get("digital_literacy_band") == "LOW":
            reasons.append("LOW_DIGITAL_LITERACY")
        if consumer.get("accessibility_profile") in {"SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE", "LOW_BANDWIDTH_MOBILE"}:
            reasons.append(f"ACCESSIBILITY_NEED:{consumer['accessibility_profile']}")
        if consumer.get("preferred_rail") in {"MOBILE_MONEY", "UPI_AUTOPAY", "INSTANT_A2A_ISO20022", "OPEN_BANKING_VRP"}:
            reasons.append("IRREVOCABLE_PRIMARY_RAIL")

        enhanced = (
            consumer.get("vulnerability_tier") == "ENHANCED_M23"
            or consumer.get("digital_literacy_band") == "LOW"
            or consumer.get("accessibility_profile") != "STANDARD"
        )
        acc = consumer.get("accessibility_profile", "STANDARD")
        ui_mode = "LOW_BANDWIDTH_USSD_PLAIN" if acc == "LOW_BANDWIDTH_MOBILE" else (
            "WCAG22_AA_ASSISTIVE_PLAIN" if acc in {"SCREEN_READER", "KEYBOARD_ONLY", "PLAIN_LANGUAGE"} else "WCAG22_AA_STANDARD"
        )
        return {
            "protection_tier": "ENHANCED_M23" if enhanced else "STANDARD",
            "max_autonomous_tx_minor": 3500 if enhanced else 12000,
            "require_irreversible_rail_hitl": True if (enhanced or "IRREVOCABLE_PRIMARY_RAIL" in reasons) else False,
            "non_smartphone_sca_enabled": acc in {"LOW_BANDWIDTH_MOBILE", "SCREEN_READER", "PLAIN_LANGUAGE"} or consumer.get("digital_literacy_band") == "LOW",
            "essential_budget_reserve_share": 0.45 if consumer.get("vulnerability_tier") == "ENHANCED_M23" else 0.0,
            "ui_mode": ui_mode,
            "deterministic_reasons": reasons,
            "ml_used": False,
        }
```

## Example 2

**Book section:** 33.8.4 Annotated Reference Listing: Accessible Oversight Application Shell (`platform/consumer/src/App.tsx`)

```tsx
import React, { useState } from "react";
import { KillSwitchBanner } from "./components/KillSwitchBanner";
import { MandateConsole, MandateDraft } from "./components/MandateConsole";
import { MeaningfulApprovalDialog, OfferSnapshot } from "./components/MeaningfulApprovalDialog";

/**
 * Root Consumer Reference Web Application (ACRA-C01, TB-01).
 * Conforms to WCAG 2.2 AA landmarks (<header>, <main>, <nav>, <footer>) and EU EAA (2019/882).
 */
export const App: React.FC = () => {
  const [mandateId] = useState("dcm_demo0001");
  const [mandateStatus, setMandateStatus] = useState<"ACTIVE" | "SUSPENDED" | "REVOKED">("ACTIVE");
  const [intentQuery, setIntentQuery] = useState("");
  const [pendingOffer, setPendingOffer] = useState<OfferSnapshot | null>(null);
  const [auditLog, setAuditLog] = useState<string[]>([
    "ADEF evidence recording active (store_private_cot = false).",
  ]);

  const handleMint = (draft: MandateDraft) => {
    setMandateStatus("ACTIVE");
    setAuditLog((prev) => [
      `Minted DCM cap=${draft.maxPerTransactionMinor}/${draft.maxAggregateMinor} ${draft.currency} recurring=${draft.recurringPermitted}`,
      ...prev,
    ]);
  };

  return (
    <div>
      <header role="banner">
        <KillSwitchBanner
          mandateId={mandateId}
          mandateStatus={mandateStatus}
          autonomyMode="L2_CO_ASSISTANT"
          onSuspend={() => {
            setMandateStatus("SUSPENDED");
            setAuditLog((prev) => ["Mandate synchronously SUSPENDED by principal.", ...prev]);
          }}
          onRevoke={() => {
            setMandateStatus("REVOKED");
            setPendingOffer(null);
            setAuditLog((prev) => ["Mandate permanently REVOKED via Emergency Kill-Switch.", ...prev]);
          }}
        />
      </header>

      <main id="main-content" role="main" style={{ padding: "1.25rem", maxWidth: "960px", margin: "0 auto" }}>
        <h1>Engineering Agentic Commerce — Consumer Oversight Console</h1>
        <section aria-labelledby="intent-heading" style={{ marginBottom: "1.25rem" }}>
          <h2 id="intent-heading">Shopping Intent (Redacted via M24 Gateway)</h2>
          <label htmlFor="intent-input">Describe what you need (never enter raw card numbers): </label>
          <input
            id="intent-input"
            type="text"
            value={intentQuery}
            onChange={(e) => setIntentQuery(e.target.value)}
            placeholder="e.g., Buy weekly groceries under 50 EUR"
            style={{ width: "100%", padding: "0.5rem", marginTop: "0.25rem" }}
          />
        </section>

        <MandateConsole onMintMandate={handleMint} />

        {pendingOffer && (
          <section aria-label="Pending Approval" style={{ marginTop: "1.25rem" }}>
            <MeaningfulApprovalDialog
              offer={pendingOffer}
              onApprove={(hash) => {
                setAuditLog((prev) => [`Approved bound offer_hash=${hash}`, ...prev]);
                setPendingOffer(null);
              }}
              onReject={(hash) => {
                setAuditLog((prev) => [`Rejected bound offer_hash=${hash}`, ...prev]);
                setPendingOffer(null);
              }}
            />
          </section>
        )}

        <section aria-labelledby="adef-log-heading" style={{ marginTop: "1.25rem" }}>
          <h2 id="adef-log-heading">Observable Activity &amp; ADEF Evidence History</h2>
          <ul>
            {auditLog.map((entry, idx) => (
              <li key={idx}>{entry}</li>
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
};

export default App;
```
