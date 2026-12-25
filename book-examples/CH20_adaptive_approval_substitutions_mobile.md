# CH20 adaptive approval substitutions mobile: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 20.5 Companion Laboratory Walkthrough: `LAB-10`

```bash
python labs/LAB-10/run_lab.py
```

## Example 2

**Book section:** 20.7 Mobile Cross-Device Dynamic Linking and Emerging-Market `SCA` (`Scenario S25`)

```kotlin
// EnclaveApiClient.kt & ApprovalAndKillSwitchScreen.kt (verified in test_session_0021.py)
data class ApprovalDecisionRequest(
    val approvalId: String,
    val mandateId: String,
    val offerHash: String,        // 64-hex SHA-256 dynamically bound to BiometricPrompt / PIN
    val approved: Boolean,
    val authMethod: String,       // "ANDROID_BIOMETRIC_PROMPT" | "ACCESSIBLE_PIN_OR_HARDWARE_TOKEN"
    val idempotencyKey: String,   // >= 8 chars scoped to prevent replay
)
```

## Example 3

**Book section:** 20.8.5 Annotated Reference Listing: `MeaningfulApprovalDialog.tsx` (`WCAG 2.2 AA` & `H-ETH-03`)

```tsx
import React from "react";

export interface OfferSnapshot {
  offerId: string;
  offerHash: string;
  presentedOfferHash?: string;
  merchantLegalName: string;
  merchantIdentityVerified: boolean;
  skuTitle: string;
  gtin?: string;
  currency: string;
  subtotalMinor: number;
  taxMinor: number;
  shippingMinor: number;
  totalMinor: number;
  paymentRail: string;
  isIrrevocableRail: boolean;
  isSponsored: boolean;
  recurringFlag: boolean;
  returnWindowDays: number;
  calibratedConfidence: number;
  triggeredAifFactors: string[];
}

export interface MeaningfulApprovalDialogProps {
  offer: OfferSnapshot;
  onApprove: (offerHash: string) => void;
  onReject: (offerHash: string) => void;
}

/**
 * Meaningful Human Control Approval Dialog (Section 10, OVERSIGHT_FRAMEWORK.md).
 * Strictly rejects nominal confirmation UIs & dark patterns:
 *   - Displays complete cryptographically bound `offer_hash` snapshot (You et al. 2026)
 *   - Prominent non-coercive irreversibility banner for instant A2A / Mobile Money (AIF-07)
 *   - Explicit sponsored-placement disclosure (S28 / EU DSA)
 *   - Explicit before-vs-after offer-hash drift alert (S27 / AIF-11)
 *   - Equal visual weight & salience for Approve vs Cancel/Reject (zero dark patterns, zero countdown timers)
 */
export const MeaningfulApprovalDialog: React.FC<MeaningfulApprovalDialogProps> = ({
  offer,
  onApprove,
  onReject,
}) => {
  const hasDrift = Boolean(offer.presentedOfferHash && offer.presentedOfferHash !== offer.offerHash);
  const fmt = (minor: number) => `${(minor / 100).toFixed(2)} ${offer.currency}`;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-labelledby="approval-dialog-title"
      aria-describedby="approval-dialog-summary"
      style={{ border: "2px solid #111111", padding: "1.25rem", background: "#ffffff", maxWidth: "680px" }}
    >
      <h2 id="approval-dialog-title">Review Complete Bound Offer Before Commitment</h2>
      <p id="approval-dialog-summary">
        Verify every commercial field below. Approval binds cryptographically to{" "}
        <code>offer_hash={offer.offerHash.slice(0, 16)}...</code>.
      </p>

      {hasDrift && (
        <div role="alert" style={{ border: "2px solid #8b0000", padding: "0.75rem", marginBottom: "0.75rem" }}>
          <strong>Offer-Field Drift Detected (S27 / AIF-11):</strong> Merchant terms changed after preview.
          Prior approval has been invalidated; review updated totals carefully before deciding.
        </div>
      )}

      {offer.isIrrevocableRail && (
        <div role="alert" style={{ border: "2px solid #222222", padding: "0.75rem", marginBottom: "0.75rem", background: "#f8f8f8" }}>
          <strong>Irreversible Payment Rail Notice (AIF-07):</strong>{" "}
          {offer.paymentRail} settles immediately and cannot be automatically reversed via card chargeback.
        </div>
      )}

      {offer.isSponsored && (
        <p role="note">
          <strong>Commercial Disclosure (EU DSA / S28):</strong> This listing was marked as Sponsored.
        </p>
      )}

      <dl>
        <dt>Verified Merchant</dt>
        <dd>{offer.merchantLegalName} ({offer.merchantIdentityVerified ? "Cryptographically Verified" : "UNVERIFIED — CAUTION"})</dd>
        <dt>Item &amp; GTIN</dt>
        <dd>{offer.skuTitle} {offer.gtin ? `(GTIN: ${offer.gtin})` : "(No GTIN provided)"}</dd>
        <dt>Total Landed Cost (EU CRD Art. 8(2))</dt>
        <dd>
          Subtotal {fmt(offer.subtotalMinor)} + Tax {fmt(offer.taxMinor)} + Shipping {fmt(offer.shippingMinor)} ={" "}
          <strong>{fmt(offer.totalMinor)}</strong>
        </dd>
        <dt>Recurring Commitment</dt>
        <dd>{offer.recurringFlag ? "YES — Recurring Subscription" : "No — One-Time Purchase"}</dd>
        <dt>Statutory Withdrawal / Return Window</dt>
        <dd>{offer.returnWindowDays} days</dd>
        <dt>Calibrated Agent Confidence (M11 — Why this could be wrong)</dt>
        <dd>{Math.round(offer.calibratedConfidence * 100)}% | Oversight Triggers: {offer.triggeredAifFactors.join(", ") || "None"}</dd>
        <dt>Bound Offer SHA-256</dt>
        <dd><code>{offer.offerHash}</code></dd>
      </dl>

      {/* Equal-salience neutral action buttons: zero asymmetric dark patterns */}
      <div style={{ display: "flex", gap: "1rem", marginTop: "1rem" }}>
        <button
          type="button"
          className="btn-neutral"
          aria-label="Cancel and reject this order proposal"
          onClick={() => onReject(offer.offerHash)}
        >
          Cancel / Reject Order
        </button>
        <button
          type="button"
          className="btn-neutral"
          aria-label="Confirm order with obligation to pay"
          disabled={!offer.merchantIdentityVerified}
          onClick={() => onApprove(offer.offerHash)}
        >
          Confirm Order with Obligation to Pay
        </button>
      </div>
    </div>
  );
};
```
