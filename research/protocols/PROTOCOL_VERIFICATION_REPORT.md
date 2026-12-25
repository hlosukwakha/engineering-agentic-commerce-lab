# Protocol and Standards Verification Report (Stage 01  -  Session 0003)

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Session:** `0003` | **Stage:** `Stage 01` (Part 2 of 4) | **Date:** `2026-12-24`  
**Scope:** Comparative architectural and verification audit of all 21 protocols and standards (`PRT-001`–`PRT-021`) mandated by Master Project Directive Section 8.  

---

## 1. Execution & Research Integrity Disclosure (`ISS-005`)
Session `0003` operated under an **offline execution constraint** (no live web search queries permitted in this session). In strict accordance with Sections 6.4 and 8 of the Master Project Directive:
1. **Zero fabricated identifiers:** No unverified specification version numbers, GitHub commit hashes, specification URLs, message field names, or release dates were invented for emerging 2025–2026 protocols (`PRT-001`–`PRT-012`).
2. **Zero invented interoperability:** Cross-protocol interoperability is claimed **only** where established by mature formal standards (e.g., OIDC over OAuth 2.0; RFC 9396 RAR + RFC 9449 DPoP; OpenAPI + JSON Schema) or explicitly corroborated in verified corpus records (`SRC-NB-001`, `SRC-NB-003`).
3. **Clear Four-Tier Verification Classification:**
   - `VERIFIED_FOUNDATIONAL_BASELINE_LIVE_REV_PENDING` (**9 standards:** `PRT-013`–`PRT-021`): Mature formal/industry standards whose architecture, core RFCs/specifications, actors, security/dispute semantics, and limitations are verified; only 2026 minor revision patches require a live check before Gate `G04`.
   - `CORROBORATED_SECONDARY_OFFLINE_LIVE_SPEC_REQUIRED` (**4 protocols:** `PRT-001` ACP, `PRT-003` AP2, `PRT-011` MCP, `PRT-012` A2A): Architectural role corroborated in our verified 2026 corpus (`SRC-NB-001`, `SRC-NB-003`), but primary wire schemas, versions, and licences require a live web pass (`ISS-005`).
   - `SPEC_RESTRICTED_OR_OFFLINE_LIVE_VERIFY_REQUIRED` (**4 protocols:** `PRT-004`–`PRT-007` Visa/Mastercard agentic protocols & programmes): Network-governed/partner-gated specifications; Visa's consumer-permissioned agent support is corroborated in `SRC-NB-003`, while technical APIs and certification requirements remain restricted or require live primary check (`ISS-005`).
   - `OFFLINE_LIVE_SPEC_CHECK_REQUIRED` (**4 protocols:** `PRT-002` UCP, `PRT-008` Shared Payment Tokens, `PRT-009` Machine Payments Protocol, `PRT-010` x402): Require direct live specification retrieval before Stage `04` adapter specification (`ISS-005`).

---

## 2. 21-Dimension Comparative Analysis  -  Mature Foundational Standards (`PRT-013`–`PRT-021`)

All 21 dimensions required by Section 8 are evaluated below across the nine foundational standards that form the stable substrate of the Agentic Commerce Reference Architecture (`ACRA`).

| Dimension | `PRT-014` OAuth 2.0/OIDC (RFC 6749/8693/9396/9449) | `PRT-015` FIDO2 / WebAuthn | `PRT-016` EMV Tokenisation | `PRT-017` EMV 3DS | `PRT-018` ISO 20022 | `PRT-021` Open Banking / VRP / UPI | `PRT-013` OpenAPI / `PRT-019` GS1 / `PRT-020` W3C |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **1. Purpose** | Delegated API authorisation & federated user identity | Phishing-resistant cryptographic user auth | Replace PANs with scoped network tokens | Cardholder authentication & liability shift | Structured financial clearing/settlement messaging | Regulated A2A payment initiation & mandates | API contracts (`OAS`), product ID (`GS1`), identity/accessibility (`W3C`) |
| **2. Layer** | Identity & Authorisation | Strong Authentication | Card Tokenisation | Card Authentication | Interbank Clearing & Settlement | Regional A2A / Open Banking | Contract, Catalogue, Trust & UI Accessibility |
| **3. Actors** | Principal, Client/Agent, AS, RS | User, Authenticator, Relying Party | Cardholder, Wallet/Agent, TSP, Merchant, Issuer | Cardholder, Merchant/3DSS, DS, Issuer/ACS | Debtor, Creditor, Debtor/Creditor Agents, CSM | PSU, PISP/TPP, ASPSP (Bank), Scheme | API providers/consumers, Brands/Merchants, Issuers/Verifiers |
| **4. Discovery** | OIDC Discovery / AS Metadata | WebAuthn RP origin binding | Token Requestor registration | BIN-range / 3DS Method URL | Scheme directory / BIC routing | National OB directories / NPCI | OpenAPI docs; GS1 Digital Link; DID resolution |
| **5. Identity** | `sub`, `client_id`, `act` (RFC 8693) | Origin-bound public key credential | Token Requestor ID + Token Ref | Merchant ID + Card/Token PAN | BIC / IBAN / LEI | Regulated TPP eIDAS / OB certs | GTIN/GLN (GS1); DIDs (W3C) |
| **6. Auth** | OIDC `id_token`, `amr`, `acr` | Asymmetric challenge-response + user verification | Cryptogram verification by TSP/Issuer | Frictionless risk or ACS challenge | Bank-level channel auth / PKI | Bank SCA redirect / decoupled app | Transport/API layer (delegated) |
| **7. Authorisation** | Scopes + RFC 9396 `authorization_details` | User presence/verification assertion | Domain/channel token restriction | Issuer ACS CAVV/AAV | Debtor-agent debit validation | Consent/VRP/AutoPay mandate validation | N/A (OAS/GS1); VC claims (W3C) |
| **8. Delegated Authority** | Technical API delegation (`act`, RAR); **NOT** legal contract | Authenticates principal at delegation grant | Limited domain-scoped credential use | Human-session centric; weak native AIT support | Standing orders / direct debit mandates | **Strong precedent:** UK VRP & UPI AutoPay bounded mandates | W3C Verifiable Credentials can carry signed DCM attestations |
| **9. Message Format** | JSON / JWT / HTTP | CBOR (CTAP2) / JSON (WebAuthn) | ISO 8583 / JSON APIs (TSP-specific) | JSON over HTTPS | XML / JSON (`pain`, `pacs`, `camt`) | JSON REST (regional schemas) | YAML/JSON (`OAS`); URI/JSON-LD (`GS1`/`W3C`) |
| **10. Credential Handling** | Sender-constrained via DPoP (RFC 9449) / mTLS | Private keys never leave authenticator | Raw PAN vaulted at TSP; token+cryptogram in transit | Encrypted card/token & device signals | Account identifiers (IBAN/proxy) | No card PAN; bank-hosted credentials | No payment credentials (`OAS`/`GS1`); selective disclosure (`W3C`) |
| **11. Payment Capabilities** | Carrier for payment intent (`RAR`), not a rail | Transaction confirmation / SCA enabler | Card-rail payment credential | Card-rail authentication step | Instant/batch A2A settlement & reconciliation | Live A2A PIS, VRP, UPI AutoPay | Browser checkout shell (`W3C Payment Request`) |
| **12. Revocation** | Token revocation (RFC 7009) + short TTLs | Credential deletion at RP/device | TSP token suspension/deletion | Per-transaction only | Recall requests (non-guaranteed after instant finality) | Real-time bank/app consent & VRP revocation | VC StatusList / revocation registry |
| **13. Security Model** | Token scoping + DPoP/PKCE/mTLS | Origin-bound anti-phishing cryptography | Domain restriction + dynamic cryptograms | Risk-based SCA + cryptographic CAVV | Closed interbank network + PKI | Mutual TLS (FAPI/OB) + bank SCA | Schema validation (`OAS`); cryptographic proofs (`W3C`) |
| **14. Privacy Model** | Minimal claims; consent separation required | Pairwise per-origin keys (non-correlatable) | Masks PAN from merchants/LLMs | Rich device/behavioural telemetry (minimisation tension) | Structured remittance (PII hygiene needed) | Regulated purpose-bound consent | Selective disclosure VCs (`W3C`); public product ID (`GS1`) |
| **15. Transaction Evidence** | Token issuance & `act` chain logs | Signed WebAuthn assertion (`clientDataHash`) | Token cryptogram & TSP logs | 3DS `dsTransID` + CAVV | `EndToEndId`, `UETR`, `camt.054` | Consent ID, mandate ID, bank execution receipt | Signed VC proofs (`W3C`); immutable GTIN/offer snapshot (`GS1`) |
| **16. Dispute Capabilities** | None natively | Proves principal presence at sign-off | Integrates with card-scheme chargebacks | Drives card-scheme fraud liability shift | Limited recall; relies on regional scheme/statutory rules | Divergent regional dispute rights (generally weaker than cards) | Supports evidence integrity (`W3C` VC/ADEF) |
| **17. Interoperability** | Very high (universal web/API) | Very high across modern OS/browsers | Cross-acquirer within card schemes | Global across participating card schemes | Global A2A messaging backbone | Low cross-border interoperability (regional silos) | Very high (`OAS`, `GS1`, `WCAG`); mixed (`W3C` Payment APIs) |
| **18. Known Limitations** | Cannot enforce atomic aggregate budgets or legal agency alone | Does not govern post-delegation agent runtime | Card-only; lacks SKU/substitution semantics | Built for live human sessions; AIT liability unclear | Instant transfers irrevocable (needs compensation) | Fragmented APIs & uneven commercial VRP rollout | Uneven SMB `GS1` adoption; fragmented browser payment APIs |
| **19. Implementation Availability** | Ubiquitous open-source & managed | Ubiquitous native OS/browser/libraries | Commercial TSPs & sandbox simulators | Commercial 3DSS/ACS & test simulators | Open ISO schemas + bank/sandbox kits | Open specs + regulated sandboxes | Ubiquitous open-source tooling |
| **20. Certification / Membership** | OpenID Certification (optional) | FIDO Certification | Mandatory EMVCo & scheme certification | Mandatory EMVCo & scheme certification | Scheme onboarding for live clearing | Mandatory regulatory licence (PISP/TPP) | GS1 prefix membership; none for `OAS`/`W3C` |
| **21. Vendor Dependencies** | None | Low (device/OS authenticators) | High (card networks/TSPs) | High (card networks/issuers) | Low (standard) / Regional CSMs | Regional regulators & bank ASPSPs | None (`OAS`/`W3C`); GS1 registry |

---

## 3. Emerging Agentic Protocol Landscape (`PRT-001`–`PRT-012`)  -  Overlap, Complementarity & Gap Analysis

Based strictly on verified secondary corroboration (`SRC-NB-001`, `SRC-NB-003`) and foundational layer analysis (without fabricating unverified wire fields):

### 3.1 Complementary Layers vs Overlapping Competition
- **Complementary Separation of Concerns:**
  - `PRT-011` (**MCP**) operates at the **agent-to-tool/context** layer (reading merchant catalogues, checking inventory, invoking local tools).
  - `PRT-012` (**A2A**) operates at the **multi-agent coordination** layer (consumer-agent communicating with merchant-agent for discovery and negotiation).
  - `PRT-001` (**ACP**) and `PRT-002` (**UCP**) target the **commerce discovery-to-checkout** layer.
  - `PRT-003` (**AP2**), `PRT-004`–`PRT-007` (**Visa/Mastercard agentic protocols**), and `PRT-008` (**Shared Payment Tokens**) target the **mandate attestation, agent identity, and tokenised payment execution** layer.
  - `PRT-009` (**Machine Payments Protocol**) and `PRT-010` (**x402**) target **programmatic HTTP/M2M micropayments** (Section 4.2 extended scope).
- **Structural Overlap & Fragmentation Risks:**
  - Multiple competing checkout and mandate ecosystems (`ACP` vs `UCP` vs `AP2` vs card-scheme proprietary programmes `Visa Intelligent Commerce` / `Mastercard Agent Pay`) create a severe merchant and PSP integration burden (`RSK-002`, `RQ06`, `RQ14`).
  - Proprietary network programmes (`PRT-004`–`PRT-007`) inherently tie agent trust and tokenisation to a single card scheme, failing Principle 5.7 (Vendor Neutrality) and excluding A2A/mobile-money rails vital for Europe (`ISO 20022`/SEPA Instant/Open Banking) and emerging markets (`UPI`, mobile money).
  - Machine-payment protocols (`PRT-009`, `PRT-010`) settle programmatically (often irrevocably on-chain) without statutory B2C withdrawal rights, SCA, or consumer dispute adjudication - reinforcing why they must remain conditional extensions rather than primary B2C rails.

### 3.2 Verified vs Unverified Interoperability Boundary (Section 8 Guardrail)
- **Verified Interoperable Pairings (Foundational):** `OAuth 2.0 + OIDC + RFC 8693 + RFC 9396 + RFC 9449`; `WebAuthn/FIDO2` as SCA step-up inside `OAuth/OIDC/Open Banking`; `OpenAPI 3.1 + JSON Schema`; `EMV Tokenisation + EMV 3DS` on card rails; `ISO 20022 + Open Banking PIS/VRP` on A2A rails.
- **Unverified Pairings (DO NOT CLAIM UNTIL LIVE VERIFICATION & ADAPTER TESTING):** Wire-level interoperability between `ACP <-> AP2`, `ACP <-> UCP`, `AP2 <-> Visa/Mastercard proprietary agent tokens`, `MCP <-> A2A` security-context propagation, and `x402 <-> fiat B2C dispute schemes`.

### 3.3 Live Primary-Specification Audit Queue (`ISS-005`)
Before closing Gate `G01` (Session `0005`) and before finalising Stage `04` architecture/DCM adapters (Sessions `0010`–`0012`), a web-enabled verification pass MUST retrieve and record exact versions, URLs, licences, message formats, revocation mechanics, and dispute evidence fields for:
1. `PRT-001` (ACP), `PRT-002` (UCP), `PRT-003` (AP2), `PRT-008` (Shared Payment Tokens), `PRT-009` (Machine Payments Protocol), `PRT-010` (x402), `PRT-011` (MCP), `PRT-012` (A2A).
2. Public developer documentation and partner/certification status for `PRT-004`–`PRT-007` (Visa Trusted Agent Protocol, Visa Intelligent Commerce, Mastercard Agent Pay, Mastercard Verifiable Intent).
3. Exact 2026 minor revisions of `PRT-013`–`PRT-021` (e.g., OAuth 2.1 draft/RFC status, WebAuthn Level 3, W3C VC 2.0, EMV 3DS 2.3.x, OpenAPI 3.1.x).

---

## 4. Architectural Verdict for EAC (`ACRA` & `DCM`)
No single existing or emerging protocol satisfies all eight EAC non-negotiable principles across both card and A2A rails while providing statutory B2C dispute evidence (`ADEF`), atomic concurrent aggregate-budget enforcement, and model/vendor neutrality. Therefore:
- **ACRA** MUST adopt an **adapter-based canonical architecture** grounded in open foundational standards (`OpenAPI 3.1`, `OAuth 2.0` + `RFC 8693`/`9396`/`9449`, `WebAuthn/FIDO2`, `ISO 20022`, `W3C VC/WCAG 2.2`, `GS1`) with pluggable adapters for emerging protocols (`MCP`, `A2A`, `ACP`, `AP2`, `UCP`, card tokenisation, A2A/VRP).
- **DCM** should be engineered as a **canonical internal mandate model** interoperable with `RFC 9396` `authorization_details`, `W3C Verifiable Credentials`, UK `VRP`/UPI AutoPay bounds, and (once live-verified) `AP2`/`ACP` mandate carriers - avoiding unnecessary reinvention of transport standards while closing the missing gaps (atomic cross-rail aggregate budgets, complete offer-snapshot binding, instant revocation, and independent remedy authority).


---

## 5. Live Primary-Specification Verification Addendum (Session 0004  -  `ISS-005` Resolved, `2026-12-24`)

Live primary-source checks executed on `2026-12-24` resolved the `ISS-005` offline audit gap across all 12 emerging protocols (`PRT-001`–`PRT-012`), materially strengthening EAC's Stage 04 interoperability design:

1. **Neutral Foundation Convergence (`MCP`, `A2A`, `AP2`):** Both **MCP** (donated Dec 9, 2025; `2025-11-25` spec with OAuth 2.1) and **A2A** (`v1.0` stable March 2026 with signed Agent Cards; joined Aug 2026) now sit under neutral governance at the Linux Foundation's **Agentic AI Foundation (AAIF)**. **AP2** (`v0.2`, Apache-2.0) was donated to the **FIDO Alliance** (Agentic Authentication & Payments Technical Working Groups) and formally defines chained Open/Closed **Checkout Mandates** and **Payment Mandates** using Verifiable Digital Credentials (VDCs).
2. **Checkout & Mandate Ecosystem Bifurcation (`ACP` vs `UCP`+`AP2`):** **ACP** (`spec/2026-04-17`, maintained by OpenAI & Stripe, beta) provides OpenAPI/JSON-Schema checkout endpoints paired with **Stripe Shared Payment Tokens (SPTs)** (`fpan`, `agentic_token`, `dpan`, hard revocation, encrypted Resolve API for third-party processors). **UCP** (Apache-2.0, `ucp.dev`, live in US Google AI Mode/Gemini) natively supports **AP2 mandates**, verifiable credentials, and webhook order lifecycle updates. This dual-stack reality directly validates EAC's provider-neutral adapter architecture (**ACRA** + canonical **DCM**).
3. **Card-Network Trust & Verifiable Intent (`PRT-004`–`PRT-007`):** **Visa Trusted Agent Protocol** publishes a concrete three-signature specification (HTTP Message Signatures/JWS agent recognition with nonces/timestamps, linked consumer/device identity, and linked payment container) backed by Visa's Key Store. **Mastercard Verifiable Intent** (announced March 5, 2026, co-developed with Google) and **Mastercard Agent Pay** explicitly target cryptographic intent-to-transaction audit trails for dispute resolution, though full network wire specs remain partner-gated.
4. **HTTP 402 Machine-Payment Rail Coexistence (`MPP` & `x402`):** **MPP** (launched March 18, 2026 by Stripe & Tempo, `mpp.dev`, individual IETF Internet-Draft using RFC 9110 `WWW-Authenticate: Payment`) supports multi-rail programmatic payments (Tempo stablecoins, Stripe SPTs/Visa cards, Bitcoin Lightning) and explicitly advises using **ACP/Checkout** rather than MPP for human-facing B2C retail. **x402** (V2 Dec 2025, `x402-foundation`) remains on-chain-first and interoperates with AP2 (`Human Not Present x402` sample) and MPP dual-402 challenges. Both remain appropriately scoped under Section 4.2 extensions.
