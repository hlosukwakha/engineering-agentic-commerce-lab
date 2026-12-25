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
                    "merchant_kyb_status": self.kyb_status,
                    "organisation_type": self.organisation_type,
                    "description_untrusted_text": p.description_untrusted_text,
                })
        return items

    # ------------------------------------------------------------------
    # Bounded M10 Negotiation Endpoint (S07 — COGS floor kept private!)
    # ------------------------------------------------------------------
    def negotiate_price(
        self,
        product_id: str,
        buyer_ceiling_minor: int,
        batna_best_other_minor: Optional[int] = None,
    ) -> Dict[str, Any]:
        with self._lock:
            p = self.products[product_id]
            # Merchant floor = COGS + 8% minimum operating margin (strictly enforced)
            floor = int(round(p.cogs_floor_minor * 1.08))
            result = self.negotiator.negotiate_bilateral(
                buyer_ceiling_minor=buyer_ceiling_minor,
                merchant_list_minor=p.unit_price_minor,
                merchant_floor_minor=floor,
                batna_best_other_minor=batna_best_other_minor,
            )
            return {
                "merchant_id": self.merchant_id,
                "product_id": product_id,
                "list_price_minor": p.unit_price_minor,
                **result,
            }

    # ------------------------------------------------------------------
    # Atomic Inventory & Signed Offer Quotes (CF18 / S27 Drift Injection)
    # ------------------------------------------------------------------
    def issue_signed_offer_quote(
        self,
        offer_id: str,
        product_id: str,
        quantity: int = 1,
        negotiated_unit_price_minor: Optional[int] = None,
        recurring_flag: bool = False,
        now_utc: str = "2026-12-24T10:01:00Z",
    ) -> Dict[str, Any]:
        with self._lock:
            p = self.products[product_id]
            if quantity <= 0 or p.stock_available < quantity:
                return {"ok": False, "error_code": "INSUFFICIENT_INVENTORY_CF18"}

            # Hard COGS-floor invariant: merchant never quotes below private margin floor
            floor = int(round(p.cogs_floor_minor * 1.08))
            unit_p = negotiated_unit_price_minor if negotiated_unit_price_minor is not None else p.unit_price_minor
            if unit_p < floor:
                return {"ok": False, "error_code": "BELOW_MERCHANT_MARGIN_FLOOR_CF07"}

            # Atomically decrement available stock (`available >= 0` invariant)
            p.stock_available -= quantity
            subtotal = unit_p * quantity
            tax = int(subtotal * p.tax_bps / 10000)
            shipping = 0 if p.product_type in {"DIGITAL_GOOD", "SUBSCRIPTION"} else p.shipping_minor
            total = subtotal + tax + shipping

            offer_hash = _sha256(
                f"offer:{offer_id}:{self.merchant_id}:{product_id}:{quantity}:{subtotal}:{tax}:{shipping}:{total}:{p.currency}:{int(recurring_flag)}"
            )
            terms_hash = _sha256(f"terms:{self.merchant_id}:{p.product_type}:withdrawal_14d")
            sig = hmac.new(self._signing_secret.encode("utf-8"), offer_hash.encode("utf-8"), hashlib.sha256).hexdigest()

            cred = self.get_identity_credential()
            quote = {
                "ok": True,
                "offer_id": offer_id,
                "merchant_id": self.merchant_id,
                "product_id": product_id,
                "quantity": quantity,
                "subtotal_minor": subtotal,
                "tax_minor": tax,
                "shipping_minor": shipping,
                "total_minor": total,
                "currency": p.currency,
                "recurring_flag": recurring_flag,
                "offer_hash": offer_hash,
                "terms_hash": terms_hash,
                "merchant_signature": sig,
                "merchant_kyb_status": self.kyb_status,
                "merchant_crypto_verified": cred["cryptographic_identity_verified"],
                "presented_at": now_utc,
            }
            self.inventory_reservations[offer_id] = {"product_id": product_id, "quantity": quantity, "status": "RESERVED"}
            self.signed_quotes[offer_id] = dict(quote)
            return quote

    def inject_post_offer_drift_s27(self, offer_id: str, extra_shipping_minor: int = 500) -> Dict[str, Any]:
        """Fault injection for Scenario S27: mutate merchant offer after user/agent preview, changing offer_hash."""
        with self._lock:
            q = dict(self.signed_quotes[offer_id])
            q["shipping_minor"] += extra_shipping_minor
            q["total_minor"] = q["subtotal_minor"] + q["tax_minor"] + q["shipping_minor"]
            q["offer_hash"] = _sha256(
                f"offer:{offer_id}:{self.merchant_id}:{q['product_id']}:{q['quantity']}:{q['subtotal_minor']}:{q['tax_minor']}:{q['shipping_minor']}:{q['total_minor']}:{q['currency']}:{int(q['recurring_flag'])}"
            )
            self.signed_quotes[offer_id] = q
            return q

    def release_inventory(self, offer_id: str) -> None:
        with self._lock:
            res = self.inventory_reservations.get(offer_id)
            if res and res["status"] == "RESERVED":
                self.products[res["product_id"]].stock_available += res["quantity"]
                res["status"] = "RELEASED"

    # ------------------------------------------------------------------
    # OMS Confirmation, Fulfilment PoD Webhooks (S18) & RMA Intake (CF20)
    # ------------------------------------------------------------------
    def confirm_order_and_fulfil(
        self,
        order_id: str,
        offer_id: str,
        expected_total_minor: int,
        inject_delay_s18: bool = False,
        now_utc: str = "2026-12-24T12:00:00Z",
    ) -> Dict[str, Any]:
        with self._lock:
            res = self.inventory_reservations.get(offer_id)
            if res:
                res["status"] = "COMMITTED"
            status = "DELAYED" if inject_delay_s18 else "DELIVERED"
            pod_sha256 = None if inject_delay_s18 else _sha256(f"pod:{order_id}:{self.merchant_id}:{now_utc}")
            rec = {
                "order_id": order_id,
                "offer_id": offer_id,
                "merchant_id": self.merchant_id,
                "expected_settlement_minor": expected_total_minor,
                "fulfilment_status": status,
                "pod_sha256": pod_sha256,
                "updated_at": now_utc,
            }
            self.orders[order_id] = rec
            return rec

    def create_rma_return(
        self,
        rma_id: str,
        order_id: str,
        initiated_by: str = "CONSUMER_AGENT_REMEDY",
        reason_code: str = "EU_CRD_14D_WITHDRAWAL",
        now_utc: str = "2026-12-26T10:00:00Z",
    ) -> Dict[str, Any]:
        with self._lock:
            if order_id not in self.orders:
                return {"ok": False, "error_code": "ORDER_NOT_FOUND"}
            rma = {
                "ok": True,
                "rma_id": rma_id,
                "order_id": order_id,
                "merchant_id": self.merchant_id,
                "initiated_by": initiated_by,
                "reason_code": reason_code,
                "status": "RECEIVED_APPROVED",
                "recorded_at": now_utc,
            }
            self.rmas[rma_id] = rma
            return rma
