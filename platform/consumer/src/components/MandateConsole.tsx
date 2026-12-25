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
