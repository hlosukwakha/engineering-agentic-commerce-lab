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
