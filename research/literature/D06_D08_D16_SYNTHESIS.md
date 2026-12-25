# Domain Literature Synthesis Report: Domains D06, D07, D08 & D16

**Programme:** Engineering Agentic Commerce (`EAC-2026`)  
**Stage:** `Stage 01`  -  Research and Literature Gap Analysis (Part 2 of 4)  
**Session:** `0003` | **Date:** `2026-12-24`  
**Domains Covered:** D06 (Payment Systems & Payment Orchestration), D07 (Agent Identity, Delegation & Authorisation), D08 (Security, Fraud & Adversarial AI), D16 (Standards & Protocol Interoperability)  
**Cumulative Programme Corpus:** 53 verified records (`34` from Sessions 0001–0002 + `19` foundational standards/RFCs/security & payment works added in Session 0003) + `5` documented PRISMA exclusions (`research/SOURCE_REGISTER.csv`, `research/SCREENING_REGISTER.csv`, `research/EVIDENCE_MATRIX.csv`, `references/references.bib`).  

---

## 1. Retrieval Scope & Offline Transparency Notice (`ISS-005`)
Session `0003` executed under an offline environment constraint (no live web search queries permitted). Accordingly, searches `SRCH-0009`–`SRCH-0012` compiled the canonical foundational standards, IETF RFCs, EMV/ISO/W3C specifications, and landmark peer-reviewed security and payment-economics works, cross-checked against our verified 2026 notebook corpus (`SRC-NB-001`, `SRC-NB-003`, `SRC-D04-004`, `SRC-D04-005`, `SRC-D05-006`). Live web verification of 2025–2026 emerging protocol specifications (`PRT-001`–`PRT-012`), 2026 standard patch revisions, and exact DOIs for offline-indexed classic papers is tracked transparently in `ISS-005` and queued prior to Gate `G01`/`G04`.

---

## 2. Domain D06  -  Payment Systems and Payment Orchestration (`RQ01`, `RQ06`, `RQ12`, `RQ17`)
1. **Two-Sided Payment Economics & Multi-Rail Divergence:** Rochet and Tirole (2002, 2003) established how four-party payment schemes balance issuer and merchant participation via interchange fees and acceptance externalities, and how single-homing versus multi-homing elasticities govern platform rent extraction (`EV-0034`, `EV-0035`). In agentic commerce, if consumer agents single-home on one network or PSP wallet, merchants face heightened fee extraction and reduced routing leverage (`RQ11`, `RQ12`, `RQ17`).
2. **Card Rails (Tokenisation & 3DS) vs Agent-Initiated Transactions (AITs):** EMV Payment Tokenisation (`SRC-D06-003`) replaces raw PANs with domain-restricted network tokens and dynamic cryptograms - an essential primitive for keeping raw payment credentials out of LLM contexts (`EV-0036`). However, EMV 3-D Secure (`SRC-D06-004`) was architected for live human browser/app authentication and card-scheme liability shift (`EV-0037`). Consumer-Authorised Agent-Initiated Transactions (AITs) sit awkwardly between human-present Customer-Initiated Transactions (CITs) and standing Merchant-Initiated Transactions (MITs), leaving authentication and unauthorised-transaction liability rules fragmented across schemes.
3. **Instant Account-to-Account (A2A) Rails & Irrevocability:** ISO 20022 (`SRC-D06-005`) enables structured instant clearing and automated reconciliation (`pacs.008`, `camt.054`), while regional Open Banking frameworks (`SRC-D06-006`) - notably UK Variable Recurring Payments (VRP) and India's NPCI UPI AutoPay - already prove that consumer-authorised, parameter-bounded, revocable A2A mandates work at scale (`EV-0038`, `EV-0039`). Crucially, because settled instant A2A transfers are irrevocable (lacking card-style chargebacks), EAC's reference PSP and payment-routing model (`M06`) MUST model rail-specific **reversibility and compensation semantics** rather than treating card and A2A rails as interchangeable.

---

## 3. Domain D07  -  Agent Identity, Delegation and Authorisation (`RQ03`, `RQ04`, `RQ05`, `RQ07`)
1. **Classical Protection Principles Applied to Commerce Agents:** Saltzer and Schroeder (1975) codified *Least Privilege*, *Complete Mediation*, *Fail-Safe Defaults*, and *Separation of Privilege* (`EV-0040`). Applied to agentic commerce, Complete Mediation prohibits any payment execution path from bypassing deterministic mandate/policy verification, and Fail-Safe Defaults require transaction rejection when policy or revocation state is uncertain (`RQ15`).
2. **Capabilities & Gaps of Modern IETF/OIDC/FIDO2 Standards:**
   - **OAuth 2.0 (RFC 6749)** alone relies on coarse string scopes unsuitable for binding multi-attribute commercial intent (`EV-0041`).
   - **Token Exchange (RFC 8693)** introduces nested `act` (actor) claims separating delegation from impersonation across multi-hop agent invocations (`EV-0042`).
   - **Rich Authorization Requests (RFC 9396)** adds structured JSON `authorization_details` capable of carrying payment amount, currency, merchant, and mandate references (`EV-0043`).
   - **DPoP (RFC 9449)** sender-constrains tokens via proof-of-possession cryptography, defeating stolen bearer-token replay (`EV-0044`).
   - **OpenID Connect Core 1.0** (`SRC-D07-006`) and **W3C WebAuthn Level 2 / FIDO2** (`SRC-D07-007`) provide phishing-resistant SCA-grade principal authentication at mandate issuance and step-up approval (`EV-0045`, `EV-0046`).
3. **Why Technical Auth Protocols Are Necessary But Insufficient:** Even combining OAuth 2.0 + RAR + Token Exchange + DPoP + WebAuthn does **not** supply (a) atomic concurrent enforcement of aggregate spending limits across competing agents (Scenario `S06`), (b) cryptographic binding of the complete merchant offer snapshot against order-field drift (`SRC-D05-006`), (c) instant mid-flight revocation semantics (`S09`, `S17`), or (d) statutory separation between data-processing consent, contractual authority, payment consent, and technical authentication (`Principle 5.5`). These exact gaps define the engineering scope of EAC's **Delegated Commerce Mandate (DCM)** and deterministic policy engine (`M04`).

---

## 4. Domain D08  -  Security, Fraud and Adversarial AI (`RQ05`, `RQ08`, `RQ15`)
1. **Structural Vulnerability of LLM Context to Indirect Prompt Injection:** Greshake et al. (2023) established that untrusted external content ingested by LLM-integrated applications hijacks agent behaviour and triggers unauthorised tool calls or data exfiltration (`EV-0047`). Debenedetti et al. (2024, *AgentDojo*, NeurIPS) confirmed across dynamic tool-calling suites (including banking transfers) that prompt-level guardrails remain systematically bypassable (`EV-0048`).
2. **Commerce-Specific Adversarial Evidence:** Within commerce specifically, *Magentic Marketplace* (Bansal et al., 2025, `SRC-D04-004`) demonstrated susceptibility to fake merchant credentials, persuasion, and indirect prompt injection (`EV-0028`); You et al. (2026, `SRC-D05-006`) exposed order-field drift past narrow buyer approval dialogs (`EV-0033`); and Wu et al. (2026, `SRC-D04-005`) proved that spending/merchant rules placed inside prompts are structurally advisory and must be enforced externally by deterministic policy gates (`EV-0055`).
3. **Risk & Threat Taxonomies:** OWASP Top 10 for LLM Applications (`SRC-D08-004`) explicitly highlights *Prompt Injection*, *Sensitive Information Disclosure*, *Supply Chain*, and *Excessive Agency* (`EV-0050`), while NIST AI RMF 1.0 (`SRC-D08-003`) provides the Govern/Map/Measure/Manage assurance cycle (`EV-0049`).
4. **Engineering Mandate for Stage 04/07:** Security in agentic commerce cannot be achieved by "hardening the prompt". It requires **defence-in-depth outside the model**: untrusted catalogue content isolation, cryptographic merchant/offer verification (`S14`, `S27`), deterministic external policy/budget enforcement (`M04`, `S05`, `S06`), sender-constrained credentials (`DPoP`/tokenisation), context redaction gateways (`Principle 5.5`), and behavioural anomaly detection (`M08`).

---

## 5. Domain D16  -  Standards and Protocol Interoperability (`RQ06`, `RQ14`, `RQ16`)
1. **Stable Foundational Stack vs Fragmented Emerging Layer:** OpenAPI 3.1 (`SRC-D16-001`), GS1 GTIN/Digital Link (`PRT-019`), ISO 20022 (`SRC-D06-005`), OAuth/OIDC/WebAuthn (`SRC-D07-002`–`007`), and W3C DIDs/VCs/WCAG 2.2 (`SRC-D16-002`) form a mature, vendor-neutral engineering baseline (`EV-0051`, `EV-0052`). By contrast, the 2025–2026 agentic commerce protocol layer (`ACP`, `UCP`, `AP2`, `Visa/Mastercard` agentic programmes, `Shared Payment Tokens`, `x402`, `MCP`, `A2A`) is rapidly proliferating and remains partially proprietary or unharmonised (`EV-0053`, `EV-0054`; detailed in `research/protocols/PROTOCOL_VERIFICATION_REPORT.md`).
2. **Model & Vendor Neutrality Strategy (`RQ14`):** Organisations adopting agentic commerce must decouple internal commerce invariants (canonical DCM, deterministic policy engine, double-entry ledger, ADEF evidence store) from external protocol dialects and LLM providers via explicit **Adapter Interfaces** and **Capability Negotiation**. Attempting to hard-wire checkout directly to one LLM vendor or one card-scheme agent programme creates acute lock-in and fragility under protocol churn (`RSK-002`).
