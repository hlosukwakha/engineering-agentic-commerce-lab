package org.eac.mobile

import android.os.Bundle
import androidx.activity.compose.setContent
import androidx.biometric.BiometricPrompt
import androidx.core.content.ContextCompat
import androidx.fragment.app.FragmentActivity
import org.eac.mobile.data.BoundOfferApprovalPayload
import org.eac.mobile.data.EnclaveApiClient
import org.eac.mobile.ui.ApprovalAndKillSwitchScreen

/**
 * Main Android Entry Point wiring BiometricPrompt SCA (S25) and TB-03 Enclave API Client.
 */
class MainActivity : FragmentActivity() {
    private val apiClient = EnclaveApiClient()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val sampleOffer = BoundOfferApprovalPayload(
            mandateId = "dcm_mobile0001",
            offerId = "off_mobile_01",
            offerHash = "a".repeat(64),
            merchantLegalName = "Nairobi Essentials Ltd",
            merchantIdentityVerified = true,
            totalMinor = 23700L,
            currency = "KES",
            paymentRail = "MOBILE_MONEY",
            isIrrevocableRail = true,
            isSponsored = false,
            recurringFlag = false,
            m23PlainLanguageMode = true,
        )

        setContent {
            ApprovalAndKillSwitchScreen(
                offer = sampleOffer,
                onBiometricApprove = { triggerBiometricSca(sampleOffer) },
                onAccessibleFallbackApprove = {
                    apiClient.buildApprovalRequestJson(sampleOffer, "wa_accessible_pin_01", "idem_mob_0001")
                },
                onReject = { /* Send REJECTED outcome to TB-03 enclave */ },
                onEmergencyRevoke = { apiClient.buildRevokeEndpoint(sampleOffer.mandateId) },
            )
        }
    }

    private fun triggerBiometricSca(offer: BoundOfferApprovalPayload) {
        val executor = ContextCompat.getMainExecutor(this)
        val prompt = BiometricPrompt(
            this,
            executor,
            object : BiometricPrompt.AuthenticationCallback() {
                override fun onAuthenticationSucceeded(result: BiometricPrompt.AuthenticationResult) {
                    apiClient.buildApprovalRequestJson(offer, "wa_biometric_verified", "idem_mob_0001")
                }
            },
        )
        val info = BiometricPrompt.PromptInfo.Builder()
            .setTitle("Confirm Bound Order (${offer.currency})")
            .setSubtitle("Bound offer_hash: ${offer.offerHash.take(16)}...")
            .setNegativeButtonText("Cancel")
            .build()
        prompt.authenticate(info)
    }
}
