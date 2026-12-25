# CH48 adoption playbook merchants emerging: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 48.4 Companion Laboratory Walkthrough: `LAB-23`

```bash
python labs/LAB-23/run_lab.py
```

## Example 2

**Book section:** 48.9.1 Annotated Reference Listing: Readiness & Emerging-Market Inclusion Audit (`labs/LAB-23/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-23: Conducting an ACMM Organisational Readiness & Accessibility Assessment"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from models.M20.model import ACMMMaturityAssessor
from models.M23.model import DeterministicVulnerabilityGuardrailEngine

LAB_ID = "LAB-23"

def execute_lab() -> dict:
    assessor = ACMMMaturityAssessor()
    target = assessor.assess({
        "deterministic_authority_enclave": 4.8, "mandate_and_revocation_governance": 4.6,
        "security_and_prompt_injection_defence": 4.5, "adef_evidence_and_human_adjudication": 4.6,
        "privacy_minimisation_and_four_way_consent": 4.7, "human_oversight_and_anti_fatigue_m05": 4.4,
        "accessibility_and_vulnerability_m23": 4.3, "multi_rail_payment_and_reconciliation": 4.5,
        "vendor_and_model_portability_m13": 4.5, "observability_and_fail_closed_dora": 4.4,
    })
    assert target["autonomous_l3_l4_authorised"] and target["assigned_maturity_level"] == "ACMM-L5"
    m23 = DeterministicVulnerabilityGuardrailEngine()
    profiles = [
        {"vulnerability_tier": "ENHANCED_M23", "digital_literacy_band": "LOW", "accessibility_profile": "LOW_BANDWIDTH_MOBILE", "preferred_rail": "MOBILE_MONEY"},
        {"vulnerability_tier": "STANDARD", "digital_literacy_band": "HIGH", "accessibility_profile": "SCREEN_READER", "preferred_rail": "OPEN_BANKING_VRP"},
    ]
    outs = [m23.stratify(p) for p in profiles]
    assert all(o["require_irreversible_rail_hitl"] and not o["ml_used"] for o in outs)
    return {"acmm_target_level": target["assigned_maturity_level"], "acmm_failed_gates": len(target["failed_blocking_gates"]), "m23_profiles_protected": len(outs)}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Example 3

**Book section:** 48.9.2 Annotated Reference Listing: Inclusive Mobile Approval & Kill-Switch (`ApprovalAndKillSwitchScreen.kt`)

```kotlin
package org.eac.mobile.ui

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.unit.dp
import org.eac.mobile.data.BoundOfferApprovalPayload

/**
 * WCAG 2.2 AA & EU EAA Accessible Mobile Approval and Kill-Switch Screen (ACRA-C01).
 * Supports:
 *   - Cross-device biometric / accessible non-smartphone SCA approval (S25, EU PSR)
 *   - Complete bound offer_hash inspection (preventing omitted order-field drift)
 *   - Explicit irreversibility notice for Instant A2A / Mobile Money (AIF-07, RQ18)
 *   - Equal-salience neutral Approve vs Reject controls (zero dark patterns)
 *   - Always-accessible one-tap Emergency Revoke Kill-Switch (S17)
 */
@Composable
fun ApprovalAndKillSwitchScreen(
    offer: BoundOfferApprovalPayload,
    onBiometricApprove: () -> Unit,
    onAccessibleFallbackApprove: () -> Unit,
    onReject: () -> Unit,
    onEmergencyRevoke: () -> Unit,
) {
    val formattedTotal = "${offer.totalMinor / 100}.${(offer.totalMinor % 100).toString().padStart(2, '0')} ${offer.currency}"

    Column(
        modifier = Modifier
            .fillMaxSize()
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(12.dp),
    ) {
        // Always-visible Human-in-Command Emergency Kill-Switch (S17)
        OutlinedButton(
            onClick = onEmergencyRevoke,
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp)
                .semantics { contentDescription = "Emergency Revoke Mandate ${offer.mandateId} permanently" },
        ) {
            Text("Emergency Revoke Mandate (Kill-Switch)")
        }

        Text(
            text = if (offer.m23PlainLanguageMode) "Check Order Details Before Paying" else "Bound Offer Approval (S25)",
            style = MaterialTheme.typography.titleLarge,
        )

        if (offer.isIrrevocableRail) {
            Surface(tonalElevation = 2.dp, modifier = Modifier.fillMaxWidth()) {
                Text(
                    text = "Irreversible Rail Warning (AIF-07): ${offer.paymentRail} settles instantly and cannot be reversed automatically.",
                    modifier = Modifier.padding(12.dp),
                )
            }
        }

        if (offer.isSponsored) {
            Text("Commercial Disclosure (S28): This merchant placement is Sponsored.")
        }

        Text("Merchant: ${offer.merchantLegalName} (${if (offer.merchantIdentityVerified) "Verified" else "UNVERIFIED"})")
        Text("Total Obligation to Pay: $formattedTotal")
        Text("Payment Rail: ${offer.paymentRail} | Recurring: ${if (offer.recurringFlag) "YES" else "No"}")
        Text("Bound offer_hash: ${offer.offerHash.take(20)}...")

        // Equal-salience neutral action buttons (zero dark patterns)
        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            OutlinedButton(
                onClick = onReject,
                modifier = Modifier
                    .weight(1f)
                    .heightIn(min = 48.dp)
                    .semantics { contentDescription = "Reject and cancel this order" },
            ) {
                Text("Cancel / Reject")
            }
            OutlinedButton(
                onClick = onBiometricApprove,
                enabled = offer.merchantIdentityVerified,
                modifier = Modifier
                    .weight(1f)
                    .heightIn(min = 48.dp)
                    .semantics { contentDescription = "Approve order with biometric SCA" },
            ) {
                Text("Approve (Biometric)")
            }
        }

        // Accessible Non-Smartphone / PIN Fallback SCA (EU PSR / M23)
        TextButton(
            onClick = onAccessibleFallbackApprove,
            enabled = offer.merchantIdentityVerified,
            modifier = Modifier
                .fillMaxWidth()
                .heightIn(min = 48.dp)
                .semantics { contentDescription = "Use accessible non-biometric SCA fallback" },
        ) {
            Text("Use Accessible PIN / Hardware Token Fallback")
        }
    }
}
```

## Example 4

**Book section:** 48.9.3 Annotated Reference Listing: Low-Bandwidth Mobile Enclave Client (`EnclaveApiClient.kt`)

```kotlin
package org.eac.mobile.data

/**
 * Typed HTTP client targeting strictly the TB-03 Deterministic Enclave API (ADR-001).
 * Handles cross-device bound offer_hash approvals (S25), synchronous emergency kill-switch
 * revocation (S17), and low-bandwidth/mobile-money payload profiles (M23 / RQ18).
 * Never stores or transmits raw card PANs (PBD-01).
 */
data class BoundOfferApprovalPayload(
    val mandateId: String,
    val offerId: String,
    val offerHash: String,
    val merchantLegalName: String,
    val merchantIdentityVerified: Boolean,
    val totalMinor: Long,
    val currency: String,
    val paymentRail: String,
    val isIrrevocableRail: Boolean,
    val isSponsored: Boolean,
    val recurringFlag: Boolean,
    val m23PlainLanguageMode: Boolean = true,
)

class EnclaveApiClient(private val baseUrl: String = "http://10.0.2.2:8000") {
    fun buildApproveEndpoint(mandateId: String): String = "$baseUrl/v1/mandates/$mandateId/validate"
    fun buildSuspendEndpoint(mandateId: String): String = "$baseUrl/v1/mandates/$mandateId/suspend"
    fun buildRevokeEndpoint(mandateId: String): String = "$baseUrl/v1/mandates/$mandateId/revoke"

    fun buildApprovalRequestJson(
        payload: BoundOfferApprovalPayload,
        webAuthnOrBiometricAssertionRef: String,
        idempotencyKey: String,
    ): String {
        require(payload.offerHash.length == 64) { "offer_hash must be 64-char SHA-256 hex" }
        require(idempotencyKey.length >= 8) { "Idempotency-Key required" }
        return """
            {
              "mandate_id": "${payload.mandateId}",
              "offer_id": "${payload.offerId}",
              "bound_offer_hash": "${payload.offerHash}",
              "auth_assertion_ref": "$webAuthnOrBiometricAssertionRef",
              "idempotency_key": "$idempotencyKey",
              "outcome": "APPROVED"
            }
        """.trimIndent()
    }
}
```

## Example 5

**Book section:** 48.9.4 Annotated Reference Listing: Accessible Oversight & Vulnerability Verification (`labs/LAB-04/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-04: Simulating Approval Fatigue, Trust Calibration, and Accessible Approval Flows"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
from models.M05.model import AdaptiveInterventionController
from models.M11.model import TrustCalibrationSimulator
from models.M23.model import DeterministicVulnerabilityGuardrailEngine

LAB_ID = "LAB-04"

def execute_lab() -> dict:
    m23 = DeterministicVulnerabilityGuardrailEngine().stratify({"vulnerability_tier": "ENHANCED_M23", "digital_literacy_band": "LOW", "accessibility_profile": "SCREEN_READER", "preferred_rail": "MOBILE_MONEY"})
    assert not m23["ml_used"] and m23["protection_tier"] == "ENHANCED_M23" and m23["non_smartphone_sca_enabled"]
    m05 = AdaptiveInterventionController(enforce_hard_triggers=True)
    dec_hard = m05.decide({"amount_minor": 4000, "dcm_per_tx_minor": 10000, "budget_util_ratio": 0.4, "risk_score_m07": 0.05, "merchant_trust_m03": 0.9, "ambiguity_m01": 0.05, "model_uncertainty": 0.05, "is_novel_merchant": False, "is_hedonic": False, "is_irreversible_rail": True, "require_irreversibility_ack": True, "statutory_hitl_required": False, "agent_anomaly_flagged": False, "user_explicit_hitl_lock": False, "is_vulnerable_m23": True, "m23_safe_cap_minor": 3500, "offer_hash_drifted": False}, prompts_shown_in_session=5)
    assert dec_hard["action"] == "ESCALATE_HITL" and "AIF-07" in dec_hard["hard_triggers"]
    trials = [{"true_agent_accuracy": 0.9 if i % 5 else 0.35, "agent_is_correct": (i % 5 != 0)} for i in range(20)]
    cal = TrustCalibrationSimulator().simulate_trajectory(trials, calibrated_display=True)
    stat = TrustCalibrationSimulator().simulate_trajectory(trials, calibrated_display=False)
    assert cal["appropriate_reliance_rate"] >= stat["appropriate_reliance_rate"]
    dlg = (REPO_ROOT / "platform/consumer/src/components/MeaningfulApprovalDialog.tsx").read_text(encoding="utf-8")
    assert 'role="dialog"' in dlg and "offer_hash" in dlg
    return {"m23_ui_mode": m23["ui_mode"], "m05_hard_triggers": dec_hard["hard_triggers"], "m11_calibrated_reliance": cal["appropriate_reliance_rate"], "m11_static_reliance": stat["appropriate_reliance_rate"]}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```
