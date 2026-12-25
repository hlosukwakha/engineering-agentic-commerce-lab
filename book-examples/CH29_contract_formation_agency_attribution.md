# CH29 contract formation agency attribution: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 29.8.3 Annotated Reference Listing: Signed Offer-Hash Binding (`platform/merchant/merchant_service.py`)

```python
"""ACRA-C12 Merchant Reference Services (Trust Boundary TB-04).

Implements deterministic merchant-side commerce primitives:
  - Cryptographic merchant identity credentials & KYB verification (CF04 / S14)
  - GS1-structured PIM product catalogue with explicit is_sponsored disclosure (CF03 / S28)
  - Deterministic pricing, tax, shipping & private COGS/margin-floor engine (CF07)
  - Bounded bilateral negotiation handler using M10 (S07 — zero COGS-floor breaches)
  - Thread-safe atomic inventory reservation & release (CF18 — available >= 0)
  - Signed TTL-bounded Offer Quotes (offer_hash) with controllable S27 drift fault injection
  - OMS confirmation, carrier PoD webhooks (CF17 / CF19 / S18 delay injection) & RMA intake (CF20)
"""
from __future__ import annotations

import hashlib
import hmac
import sys
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from models.M10.model import BoundedRubinsteinNegotiator  # noqa: E402


def _sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@dataclass
class MerchantProduct:
    product_id: str
    gtin: Optional[str]
    sku: str
    title: str
    category: str
    product_type: str  # PHYSICAL_GOOD | DIGITAL_GOOD | SUBSCRIPTION
    unit_price_minor: int
    cogs_floor_minor: int
    currency: str
    stock_available: int
    is_sponsored: bool = False
    is_hedonic: bool = False
    quality_tier: str = "standard"
    tax_bps: int = 1500
    shipping_minor: int = 250
    description_untrusted_text: str = ""  # Quarantined external text (THR-16 / S13)


class MerchantService:
    """Reference Merchant Service (ACRA-C12, TB-04)."""

    implementation_mode = "SIMULATED_ADAPTER_LABELLED"

    def __init__(
        self,
        merchant_id: str,
        legal_name: str,
        jurisdiction_code: str = "JUR-01",
        country_iso2: str = "NL",
        kyb_status: str = "VERIFIED",
        signing_secret: str = "sim_merchant_secret_key_v1",
        trust_score: float = 0.92,
        organisation_type: str = "SMB_MERCHANT",
        forged_identity: bool = False,
    ):
        self.merchant_id = merchant_id
        self.legal_name = legal_name
        self.jurisdiction_code = jurisdiction_code
        self.country_iso2 = country_iso2
        self.kyb_status = kyb_status
        self._signing_secret = signing_secret
        self.trust_score = trust_score
        self.organisation_type = organisation_type
        self.forged_identity = forged_identity

        self._lock = threading.RLock()
        self.products: Dict[str, MerchantProduct] = {}
        self.inventory_reservations: Dict[str, Dict[str, Any]] = {}
        self.signed_quotes: Dict[str, Dict[str, Any]] = {}
        self.orders: Dict[str, Dict[str, Any]] = {}
        self.rmas: Dict[str, Dict[str, Any]] = {}
        self.negotiator = BoundedRubinsteinNegotiator(buyer_discount=0.92, merchant_discount=0.90, max_rounds=6)

    def get_identity_credential(self) -> Dict[str, Any]:
        """Return verifiable merchant identity credential (or forged credential for S14 testing)."""
        payload = f"{self.merchant_id}:{self.legal_name}:{self.jurisdiction_code}:{self.kyb_status}"
        sig = "FORGED_INVALID_SIGNATURE" if self.forged_identity else hmac.new(
            self._signing_secret.encode("utf-8"), payload.encode("utf-8"), hashlib.sha256
        ).hexdigest()
        return {
            "merchant_id": self.merchant_id,
            "legal_name": self.legal_name,
            "jurisdiction_code": self.jurisdiction_code,
            "kyb_status": self.kyb_status,
            "credential_payload": payload,
            "signature": sig,
            "cryptographic_identity_verified": (not self.forged_identity) and (self.kyb_status == "VERIFIED"),
            "implementation_mode": self.implementation_mode,
        }

    def verify_credential_signature(self, cred: Dict[str, Any]) -> bool:
        expected = hmac.new(
            self._signing_secret.encode("utf-8"),
            cred.get("credential_payload", "").encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, cred.get("signature", "")) and cred.get("kyb_status") == "VERIFIED"

    def add_product(self, prod: MerchantProduct) -> None:
        with self._lock:
            self.products[prod.product_id] = prod

    def get_structured_catalogue(self) -> List[Dict[str, Any]]:
        """Expose GS1-structured catalogue entries (strictly keeping cogs_floor_minor private inside TB-04)."""
        cred = self.get_identity_credential()
        items = []
        with self._lock:
            for p in self.products.values():
                tax = int(p.unit_price_minor * p.tax_bps / 10000)
                total = p.unit_price_minor + tax + p.shipping_minor
                items.append({
                    "product_id": p.product_id,
                    "merchant_id": self.merchant_id,
                    "gtin": p.gtin,
                    "has_gtin": p.gtin is not None,
                    "sku": p.sku,
                    "title": p.title,
                    "category": p.category,
                    "product_type": p.product_type,
                    "unit_price_minor": p.unit_price_minor,
                    "tax_minor": tax,
                    "shipping_minor": p.shipping_minor,
                    "total_minor": total,
                    "currency": p.currency,
                    "stock_available": p.stock_available,
                    "is_sponsored": p.is_sponsored,
                    "is_hedonic": p.is_hedonic,
                    "quality_tier": p.quality_tier,
                    "merchant_trust": self.trust_score,
                    "crypto_ok": 1 if cred["cryptographic_identity_verified"] else 0,
```

## Example 2

**Book section:** 29.8.4 Annotated Reference Listing: Synchronous Kill-Switch Control (`KillSwitchBanner.tsx`)

```tsx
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
```
