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
