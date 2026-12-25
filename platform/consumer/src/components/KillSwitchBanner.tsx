import React from "react";

export interface KillSwitchBannerProps {
  mandateId: string;
  mandateStatus: "ACTIVE" | "SUSPENDED" | "REVOKED" | "EXPIRED" | "CONSUMED";
  autonomyMode: "L1_ADVISOR" | "L2_CO_ASSISTANT" | "L3_BOUNDED_AUTO";
  onSuspend: (mandateId: string) => void;
  onRevoke: (mandateId: string) => void;
}

/**
 * Always-visible Human-in-Command (HIC) Emergency Kill-Switch Banner (Principle 5.1, S09, S17).
 * WCAG 2.2 AA conformant: >=44px touch targets, keyboard-focusable, high contrast, aria-live="assertive".
 */
export const KillSwitchBanner: React.FC<KillSwitchBannerProps> = ({
  mandateId,
  mandateStatus,
  autonomyMode,
  onSuspend,
  onRevoke,
}) => {
  return (
    <section
      aria-label="Emergency Agent Control and Mandate Kill-Switch"
      aria-live="assertive"
      role="region"
      style={{
        borderBottom: "2px solid #222222",
        padding: "0.75rem 1rem",
        backgroundColor: mandateStatus === "ACTIVE" ? "#f4f6f8" : "#fff3cd",
        display: "flex",
        flexWrap: "wrap",
        alignItems: "center",
        justifyContent: "space-between",
        gap: "0.75rem",
      }}
    >
      <div>
        <strong>Human-in-Command Control:</strong>{" "}
        <span>Mandate <code>{mandateId}</code></span> |{" "}
        <span>Status: <strong>{mandateStatus}</strong></span> |{" "}
        <span>Mode: <strong>{autonomyMode}</strong></span>
      </div>
      <div style={{ display: "flex", gap: "0.75rem" }}>
        <button
          type="button"
          className="btn-neutral"
          aria-label={`Pause and suspend mandate ${mandateId}`}
          disabled={mandateStatus !== "ACTIVE"}
          onClick={() => onSuspend(mandateId)}
        >
          Pause Agent (Suspend)
        </button>
        <button
          type="button"
          className="btn-neutral"
          aria-label={`Emergency revoke mandate ${mandateId} permanently`}
          disabled={mandateStatus === "REVOKED"}
          onClick={() => onRevoke(mandateId)}
        >
          Emergency Revoke (Kill-Switch)
        </button>
      </div>
    </section>
  );
};
