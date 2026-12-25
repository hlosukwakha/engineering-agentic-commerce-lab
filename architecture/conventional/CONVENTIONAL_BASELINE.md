# Conventional Electronic and Mobile Commerce Reference Model (Stage 02 Baseline)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Stage:** `Stage 02` (Session `0006`) | **Date:** `2026-12-24`  
**Primary Reference Environment:** European Union & EEA  -  with explicit comparative coverage of UK, US/Canada, Australia, and emerging-market mobile-first / instant-A2A ecosystems (`DEC-006`, `DEC-018`).  
**Machine-Readable Source:** `architecture/conventional/functions_baseline.json` (`27` functions × `14` mandatory attributes).

---

## 1. Architectural Overview & Methodological Baseline
Before introducing autonomous or semi-autonomous AI agents, this reference baseline establishes how conventional B2C electronic and mobile commerce achieves transaction reliability, consumer protection, and financial integrity. Grounded in our Stage `01` literature corpus (`Bakos 1997`; `Pavlou & Gefen 2004`; `Ngai & Gunasekaran 2007`; `Hagiu & Wright 2015`; `Ursu 2018`; `Rochet & Tirole 2002, 2003`; `World Bank Global Findex 2025`), conventional commerce decomposes into four operational domains spanning **27 core functions (`CF01`–`CF27`)**:
1. **Pre-Purchase (`CF01`–`CF08`):** Consumer acquisition, discovery, PIM, merchant onboarding, recommendation, search/ranking, promotions/pricing, and shopping carts.
2. **Transaction & Payment Execution (`CF09`–`CF13`, `CF16`):** Checkout, authentication/SCA, payment initiation, issuer/bank authorisation, capture (where applicable), and real-time fraud prevention.
3. **Post-Transaction, Settlement & Lifecycle (`CF14`–`CF15`, `CF17`–`CF25`):** Clearing/settlement, reconciliation, order management, inventory, fulfilment, returns, refunds, disputes, customer support, subscriptions, and loyalty.
4. **Cross-Cutting Governance & Assurance (`CF26`–`CF27`):** Regulatory compliance and operational monitoring.

## 2. Comparative Payment-Rail Semantics (Why One-Size-Fits-All Agentic Checkout Fails)

| Payment Rail Family | Message & Settlement Model | Auth & Mandate Mechanisms | Finality & Reversibility | Critical Agentic Design Implication |
| :--- | :--- | :--- | :--- | :--- |
| **Card Payments (Visa/Mastercard/EMV)** | Two-message (Authorisation -> Capture -> T+1/T+2 Batch Clearing & Net Settlement) | EMV 3DS 2.x (human-session centric), EMV Payment Tokenisation, MIT credentials-on-file, emerging SPTs/AP2/Visa TAP | Auth hold reversible via void; settled funds reversible via merchant refund or scheme chargeback (Visa CE 3.0 / RC 10.4) | Cloud-hosted agents disrupt IP/device compelling evidence and 3DS human-session flows; requires cryptographic ADEF/intent proofs. |
| **Instant Account-to-Account & Open Banking (SEPA Instant / ISO 20022 / UK VRP / India UPI)** | Single-message real-time credit transfer (`pacs.008`, T+0 seconds finality, `camt.054` reconciliation) | Bank-hosted SCA redirect/decoupled app; bounded revocable mandates via UK VRP and NPCI UPI AutoPay | Irrevocable once settled (no card-style chargeback); remedies rely on outbound compensating refunds and statutory/APP-fraud schemes | Strong non-card blueprint for DCM mandates, but irrevocability makes pre-execution deterministic bounds and compensating refunds mandatory. |
| **Emerging-Market Mobile Money & Digital Wallets (e.g., M-Pesa / USSD / Mobile-First Wallets)** | Real-time wallet ledger push (STK push / USSD / mobile app confirmation, instant float settlement) | SIM/device-bound mobile number + user PIN / biometric wallet approval; low-bandwidth tolerant | Immediate finality; limited automated dispute/chargeback infrastructure; relies on operator reversal policies and local consumer regulators | Essential for global financial inclusion (84% LMIC mobile ownership, Global Findex 2025); mandates low-bandwidth approval summaries and hard spend caps. |

## 3. Where Conventional Deterministic Execution Must Remain Mandatory (Principle 5.2)
Of the 27 conventional commerce functions, **21 functions require deterministic execution engines** for final state transitions, financial invariants, or statutory enforcement, and **5 core financial/security/compliance functions (`CF10, CF12, CF13, CF14, CF26`) MUST remain strictly non-agentic (`L0`)** at the execution boundary:
- **Strictly Non-Agentic (`L0`  -  Deterministic Only):** `CF10` (Authentication & SCA), `CF12` (Payment Authorisation), `CF13` (Capture), `CF14` (Clearing & Settlement), `CF15` (Reconciliation matching/posting; L1 explanation only), `CF26` (Regulatory Compliance enforcement), and `CF27` (Operational telemetry, SLO alerting & fail-closed circuit breakers; L1 SRE triage only).
- **Deterministic Core Guardrail Wrapping Bounded Agent Proposals (`L1`–`L4`):** `CF03` (PIM publishing/signing), `CF04` (Merchant KYB/sanctions), `CF07` (Pricing/tax/margin-floor engine), `CF08` (Cart total/offer-hash lock), `CF09` (Checkout orchestrator & atomic budget lock), `CF11` (Payment initiation gateway & idempotency), `CF16` (Hard fraud/velocity rules), `CF17` (OMS state machine), `CF18` (Atomic inventory ledger), `CF19` (Address lock & PoD binding), `CF21` (Refund cap & original-rail AML check), `CF22` (Dispute evidence verification & mandatory human adjudication), `CF24` (Recurring billing cap engine), and `CF25` (Atomic loyalty ledger).

## 4. Summary Matrix of All 27 Conventional Commerce Functions

| ID | Function | Phase | Actors | Deterministic Core Required? | Max Recommended Autonomy | Primary RQs |
| :--- | :--- | :--- | :--- | :---: | :---: | :--- |
| **CF01** | Consumer acquisition | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07 | No (Constrained) | `L1` | RQ01, RQ11, RQ13, RQ17 |
| **CF02** | Product discovery | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07 | No (Constrained) | `L1` | RQ01, RQ02, RQ10, RQ18 |
| **CF03** | Product information management | Pre-Purchase | ACT-02, ACT-03, ACT-10 | **YES** | `L1` | RQ01, RQ02, RQ05, RQ11 |
| **CF04** | Merchant onboarding | Pre-Purchase | ACT-02, ACT-03, ACT-04, ACT-05, ACT-09, ACT-11 | **YES** | `L1` | RQ01, RQ05, RQ07, RQ12 |
| **CF05** | Product recommendation | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07, ACT-08 | No (Constrained) | `L1` | RQ01, RQ02, RQ08, RQ13 |
| **CF06** | Search and ranking | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07, ACT-08 | No (Constrained) | `L1` | RQ01, RQ02, RQ11, RQ13, RQ17 |
| **CF07** | Promotions and pricing | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07 | **YES** | `L2` | RQ01, RQ02, RQ11, RQ13, RQ17 |
| **CF08** | Shopping carts | Pre-Purchase | ACT-01, ACT-02, ACT-03, ACT-07 | **YES** | `L2` | RQ01, RQ02, RQ03, RQ04 |
| **CF09** | Checkout | Transaction | ACT-01, ACT-02, ACT-03, ACT-04, ACT-07 | **YES** | `L2` | RQ01, RQ03, RQ04, RQ05, RQ06 |
| **CF10** | Authentication | Transaction | ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07, ACT-09 | **YES** | `L0` | RQ01, RQ03, RQ05, RQ07 |
| **CF11** | Payment initiation | Transaction | ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07 | **YES** | `L3` | RQ01, RQ06, RQ12, RQ18 |
| **CF12** | Authorisation | Transaction | ACT-04, ACT-05, ACT-06, ACT-02 | **YES** | `L0` | RQ01, RQ05, RQ06, RQ12 |
| **CF13** | Capture where applicable | Transaction | ACT-02, ACT-04, ACT-05, ACT-06 | **YES** | `L0` | RQ01, RQ06, RQ12 |
| **CF14** | Clearing and settlement | Post-Transaction | ACT-02, ACT-04, ACT-05, ACT-06 | **YES** | `L0` | RQ01, RQ06, RQ12, RQ15 |
| **CF15** | Reconciliation | Post-Transaction | ACT-02, ACT-03, ACT-04, ACT-06 | **YES** | `L1` | RQ01, RQ06, RQ12, RQ15 |
| **CF16** | Fraud prevention | Transaction | ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07 | **YES** | `L1` | RQ01, RQ05, RQ12, RQ15 |
| **CF17** | Order management | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-10 | **YES** | `L2` | RQ01, RQ02, RQ09, RQ15 |
| **CF18** | Inventory management | Post-Transaction | ACT-02, ACT-03, ACT-10 | **YES** | `L1` | RQ01, RQ02, RQ11, RQ15 |
| **CF19** | Fulfilment | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-10 | **YES** | `L1` | RQ01, RQ09, RQ15 |
| **CF20** | Returns | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-07, ACT-10 | No (Constrained) | `L2` | RQ01, RQ07, RQ09, RQ11 |
| **CF21** | Refunds | Post-Transaction | ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07 | **YES** | `L3` | RQ01, RQ06, RQ09, RQ12 |
| **CF22** | Disputes | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07, ACT-11 | **YES** | `L1` | RQ01, RQ07, RQ09, RQ12 |
| **CF23** | Customer support | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-07, ACT-08 | No (Constrained) | `L2` | RQ01, RQ02, RQ04, RQ09, RQ18 |
| **CF24** | Subscription management | Post-Transaction | ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07 | **YES** | `L2` | RQ01, RQ03, RQ04, RQ09 |
| **CF25** | Loyalty | Post-Transaction | ACT-01, ACT-02, ACT-03, ACT-07 | **YES** | `L1` | RQ01, RQ02, RQ08, RQ11 |
| **CF26** | Regulatory compliance | Cross-Cutting | ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07, ACT-11 | **YES** | `L0` | RQ01, RQ07, RQ08, RQ15, RQ18 |
| **CF27** | Operational monitoring | Cross-Cutting | ACT-02, ACT-03, ACT-04, ACT-07, ACT-08, ACT-11 | **YES** | `L1` | RQ01, RQ12, RQ14, RQ15 |

---

## 5. Detailed 14-Attribute Baseline Specifications (`CF01`–`CF27`)

### CF01  -  Consumer acquisition (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Attract prospective consumers to merchant storefronts, mobile apps, or marketplaces via organic discovery, paid advertising, referrals, and affiliate channels while maintaining sustainable customer acquisition cost (CAC).
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07
- **3. Existing Architecture:** Web/mobile landing pages, SEO/SEM pipelines, retail media networks, deep-linked mobile app install banners, consent-management platforms (CMP), and attribution analytics.
- **4. Data Requirements:** Campaign metadata, referral/UTM attribution tokens, device/channel context, consented marketing preferences, landing-page availability, and CAC cohort history.
- **5. Transaction State Transitions:** UNAWARE -> EXPOSED_TO_OFFER -> CLICKED_OR_DEEP_LINKED -> SESSION_INITIATED -> (BOUNCED | ENGAGED_DISCOVERY)
- **6. Applicable Controls:** GDPR consent gating prior to marketing cookies/tracking; DSA advertising transparency labels; anti-click-fraud rate limits; WCAG 2.2 accessible landing pages.
- **7. Current Limitations:** Rising paid-search CAC, ad-blocker attribution decay, dark-pattern cookie banners, and high bounce rates on low-bandwidth mobile connections.
- **8. Operational Metrics:** CAC, click-through rate (CTR), session bounce rate, cost per acquisition (CPA), return on ad spend (ROAS), consent opt-in rate.
- **9. Legal and Contractual Obligations:** GDPR lawful basis for profiling/tracking (Reg. 2016/679); EU DSA online advertising & recommender transparency (Reg. 2022/2065); EU Unfair Commercial Practices / FTC Section 5 anti-deception rules; EAA accessibility.
- **10. Opportunities for Agentic AI:** Shift from interruptive ad impressions to intent-driven structured discovery where consumer-agents match verified merchant offers directly against articulated user needs, potentially lowering wasted ad spend.
- **11. New Risks Introduced by Agents:** Intermediary agent gatekeeping and rent extraction (Zhao & Kang, 2026); hidden sponsored placement steering (Allouah et al., 2026); disintermediation eroding merchant brand equity and direct customer relationships.
- **12. Appropriate Autonomy Level:** L1 (Assistive Discovery & Advice)  -  agents may match consumer intent to structured merchant feeds, with mandatory sponsored-content disclosure and deterministic tracking-consent separation.
- **13. Proposed Migration Strategy:** Publish structured machine-readable merchant capability profiles (OpenAPI/UCP/ACP feeds) alongside human SEO while preserving transparent sponsored-offer labels and direct web/mobile entry points.
- **14. Evaluation Methodology:** Compare conventional CAC vs agent-mediated acquisition cost (M17), SMB exposure concentration (M21), and sponsored-bias audit parity (Scenario S28).

### CF02  -  Product discovery (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Enable consumers to explore catalogues, filter categories, inspect product attributes, and form a consideration set matching functional or hedonic needs.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07
- **3. Existing Architecture:** Storefront navigation trees, faceted catalogue indexes, mobile-app browse feeds, CDN-cached media assets, and category merchandising APIs.
- **4. Data Requirements:** Category taxonomies, SKU attributes, verified pricing/currency, stock status, imagery/alt-text, localisation/language strings, and delivery-zone eligibility.
- **5. Transaction State Transitions:** SESSION_INITIATED -> CATEGORY_BROWSED -> FILTERED_CANDIDATES -> PRODUCT_DETAIL_VIEWED -> (ABANDONED | SHORTLISTED)
- **6. Applicable Controls:** Catalogue schema validation, stock/price freshness TTLs, bot-scraping rate limits, and WCAG 2.2 screen-reader accessibility controls.
- **7. Current Limitations:** Manual inspection suffers finite complexity collapse on high-dimensional catalogues (Dong et al., 2026); mobile screen constraints impede multi-attribute comparison (Ngai & Gunasekaran, 2007).
- **8. Operational Metrics:** Discovery-to-product-view rate, search-exit rate, time-to-shortlist, mobile page latency, accessibility conformance score.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive (2011/83/EU) pre-contractual clarity on main characteristics and total price; EU EAA (2019/882) accessible browsing; non-misleading product presentation.
- **10. Opportunities for Agentic AI:** High-leverage agentic screening across large, complex catalogues via preference articulation, cross-merchant comparison, and multilingual/accessible summarisation for visually or digitally constrained users.
- **11. New Risks Introduced by Agents:** Hallucinated product attributes (Scenario S15); indirect prompt injection embedded in merchant product descriptions (Scenario S13); loss of perceived choice autonomy causing consumer reactance (Ahmad Husairi & Rossi, 2024).
- **12. Appropriate Autonomy Level:** L1 (Assistive) to L2 (Supervised Shortlisting)  -  read-only structured catalogue retrieval with grounded attribute citations and preserved user inspection of alternatives.
- **13. Proposed Migration Strategy:** Expose structured, signed, read-only discovery endpoints (MCP/OpenAPI/GS1-linked feeds) separated from untrusted free-text reviews; retain full human browse UI.
- **14. Evaluation Methodology:** Measure intent fulfilment accuracy (EComAgentBench-style distributed-intent tests), hallucination rate (S15), preference articulation effort (M01), and accessibility comprehension.

### CF03  -  Product information management (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Maintain authoritative, accurate, standardised product master data (identifiers, technical specs, allergens/safety notices, warranty, return policies, media) across all sales channels.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-10
- **3. Existing Architecture:** Centralised PIM database, ERP/supplier data ingestion pipelines, GS1 GTIN master-data synchronisation, digital asset management (DAM), and channel syndication webhooks.
- **4. Data Requirements:** GS1 GTIN/SKU identifiers, immutable attribute schemas, regulatory safety/energy/allergen labels, versioned return/warranty terms, localisation tables, and cryptographic content hashes.
- **5. Transaction State Transitions:** SKU_DRAFTED -> ATTRIBUTES_VALIDATED -> COMPLIANCE_APPROVED -> PUBLISHED_VERSIONED -> (UPDATED_NEW_VERSION | DEPRECATED)
- **6. Applicable Controls:** Strict JSON Schema validation, role-based publishing approval, versioned offer hashing, sanitisation of user-generated text fields, and mandatory statutory-field completeness checks.
- **7. Current Limitations:** Inconsistent unstructured descriptions across SMB catalogues, stale supplier feeds, missing GTINs for long-tail goods, and high manual curation overhead.
- **8. Operational Metrics:** Attribute completeness rate, catalogue defect/mismatch return rate, feed sync latency, schema validation failure rate.
- **9. Legal and Contractual Obligations:** Product safety & labelling directives; Consumer Rights Directive truthful main-characteristic disclosure; Product Liability Directive (revised) accuracy duties; misrepresentation statutes.
- **10. Opportunities for Agentic AI:** Assistive enrichment, translation, and schema normalisation of merchant catalogues (merchant-side L1 tools) with mandatory deterministic schema validation and human review before publication.
- **11. New Risks Introduced by Agents:** LLM-generated attribute hallucinations entering authoritative master records; malicious suppliers injecting adversarial prompt payloads into syndicated product descriptions (Scenario S13).
- **12. Appropriate Autonomy Level:** L1 (Assistive Drafting) with **deterministic publishing & cryptographic signing**  -  authoritative catalogue records must never be mutated autonomously by unverified LLM outputs.
- **13. Proposed Migration Strategy:** Adopt GS1 Digital Link / strict JSON Schema product feeds, segregate verified structured specs from untrusted free text, and sign versioned offer snapshots for downstream ADEF dispute binding.
- **14. Evaluation Methodology:** Automated schema/sanitisation regression tests, hallucination defect rate vs human baseline, and adversarial prompt-injection sanitisation checks (S13, S15).

### CF04  -  Merchant onboarding (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Verify merchant legal identity, beneficial ownership, commercial legitimacy, risk profile, and payment-acceptance eligibility before allowing storefront listing or payment processing.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-04, ACT-05, ACT-09, ACT-11
- **3. Existing Architecture:** KYC/KYB workflow engine, corporate registry & sanctions screening APIs, underwriting risk engine, PSP/acquirer MID provisioning, and cryptographic certificate/API-key issuance.
- **4. Data Requirements:** Legal entity registration (LEI/company number), UBO identity documents, bank settlement account details, MCC code, sanctions/PEP screening results, website/domain ownership proofs, and public signing keys.
- **5. Transaction State Transitions:** APPLICATION_SUBMITTED -> KYB_SANCTIONS_SCREENING -> UNDERWRITING_REVIEW -> (REJECTED | APPROVED_MID_PROVISIONED) -> ACTIVE_MONITORED -> (SUSPENDED | TERMINATED)
- **6. Applicable Controls:** Mandatory AML/KYB & sanctions checks (deterministic block on hits), human underwriting sign-off for high-risk MCCs, cryptographic merchant credential issuance (DID/VC or X.509), periodic re-verification.
- **7. Current Limitations:** Slow manual review cycles for SMBs, fragmented cross-border corporate registries, and inability of legacy web storefronts to prove merchant identity cryptographically to automated agents.
- **8. Operational Metrics:** Onboarding turnaround time, KYB false-positive rate, fraudulent merchant infiltration rate, merchant chargeback-ratio breach rate.
- **9. Legal and Contractual Obligations:** EU AMLR/AMLD KYB & beneficial-ownership verification; sanctions compliance; DSA 'Know Your Business Customer' (KYBC) traceability for online marketplaces; card-scheme acquirer underwriting rules.
- **10. Opportunities for Agentic AI:** Assistive document parsing, registry cross-checking, and risk-dossier summarisation (L1) accelerating underwriting triage while preserving deterministic sanctions blocks and human compliance approval.
- **11. New Risks Introduced by Agents:** Synthetic-identity shell merchants fabricated at scale; merchant impersonation via forged MCP/A2A agent cards or unsigned offer endpoints (Scenario S14; Bansal et al., 2025).
- **12. Appropriate Autonomy Level:** L1 (Assistive Triage) with **mandatory deterministic KYB/sanctions enforcement & human compliance approval**  -  never delegate legal merchant approval or credential issuance to an LLM.
- **13. Proposed Migration Strategy:** Extend existing KYB provisioning to issue cryptographically verifiable merchant identity credentials (W3C VC / signed A2A Agent Cards) verified automatically by consumer-agents before engagement.
- **14. Evaluation Methodology:** Test impersonation/invalid-credential rejection (Scenario S14), KYB screening precision/recall, and M03 merchant trust calibration.

### CF05  -  Product recommendation (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Personalise candidate product suggestions based on consumer preferences, purchase history, and contextual signals to improve relevance and discovery efficiency.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07, ACT-08
- **3. Existing Architecture:** Collaborative-filtering / two-tower embedding retrieval, real-time feature stores, re-ranking pipelines, A/B experimentation engines, and storefront recommendation widgets.
- **4. Data Requirements:** Consented user preference profiles, item attribute vectors, click/purchase interaction logs, inventory availability, margin/sponsored flags, and fairness-audit group labels.
- **5. Transaction State Transitions:** CONTEXT_RECEIVED -> CANDIDATES_RETRIEVED -> CONSTRAINED_RERANKED -> EXPLAINED_AND_DISPLAYED -> (IGNORED | INSPECTED | SELECTED)
- **6. Applicable Controls:** GDPR purpose-bound personalisation consent (non-personalised fallback required under DSA Art. 27/38), explicit sponsored-item labelling, hard constraint filtering (allergens, budget), and exposure-fairness audits.
- **7. Current Limitations:** Filter bubbles, cold-start degradation, opaque commercial self-preferencing, and poor support for multi-constraint trade-off reasoning in conventional widget carousels.
- **8. Operational Metrics:** NDCG/MRR relevance, click-to-cart conversion, return rate on recommended items, exposure parity (Gini/HHI), privacy disclosure minimisation.
- **9. Legal and Contractual Obligations:** EU DSA recommender transparency & non-profiling option; EU DMA anti-self-preferencing for gatekeepers; GDPR Art. 6/7/22 profiling rules; anti-discrimination law.
- **10. Opportunities for Agentic AI:** Conversational preference refinement, cross-catalogue constraint satisfaction (M02), transparent trade-off explanations, and utilitarian comparison where consumers exhibit high receptivity (Longoni & Cian, 2022).
- **11. New Risks Introduced by Agents:** Persistent model-dependent position & endorsement bias in headless feeds (Allouah et al., 2026); discriminatory steering (Scenario S23); excessive PII leakage to external LLM providers (Principle 5.5).
- **12. Appropriate Autonomy Level:** L1 (Assistive Recommendation)  -  probabilistic scoring and explanation permitted, bounded by deterministic hard-constraint filtering, privacy redaction (M24), and fairness auditing (M12/M21).
- **13. Proposed Migration Strategy:** Decouple deterministic eligibility/constraint filtering from semantic ranking; route personalisation through a privacy-minimising context gateway; disclose commercial incentives explicitly.
- **14. Evaluation Methodology:** Offline relevance + fairness parity (M02, M12, M21), headless vs UI bias audits (S23, S28), and privacy attribute-disclosure quantification (M24).

### CF06  -  Search and ranking (Pre-Purchase | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Retrieve and order relevant catalogue items in response to explicit consumer queries while balancing consumer match utility, inventory availability, and platform economics.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07, ACT-08
- **3. Existing Architecture:** Inverted-index + vector hybrid search clusters (BM25 + dense embeddings), learning-to-rank (LTR) models, sponsored-auction ad servers, and query-understanding microservices.
- **4. Data Requirements:** Structured SKU index, semantic embeddings, real-time price/stock, seller quality/fulfilment scores, sponsored-bid metadata, and query logs.
- **5. Transaction State Transitions:** QUERY_SUBMITTED -> PARSED_AND_EXPANDED -> RETRIEVED -> RANKED_WITH_DISCLOSURES -> RESULTS_RENDERED -> (REFINED | ITEM_SELECTED)
- **6. Applicable Controls:** Deterministic separation of organic vs paid/sponsored results, strict compliance filters (stock/jurisdiction), query latency SLOs, and anti-SEO-spam/anti-poisoning ingestion filters.
- **7. Current Limitations:** Strong human position-rank bias (Ursu, 2018); keyword mismatch on complex multi-attribute queries; opaque blending of sponsored placements reducing consumer trust.
- **8. Operational Metrics:** Zero-result rate, search precision@k, search-to-purchase conversion, p95 query latency, organic vs sponsored click ratio.
- **9. Legal and Contractual Obligations:** EU DSA ranking-parameter disclosure & ad labelling; EU Omnibus Directive paid-ranking transparency; DMA non-self-preferencing; competition law.
- **10. Opportunities for Agentic AI:** Multi-step query decomposition, cross-merchant federated search, and structured attribute comparison reducing consumer search friction on complex technical products.
- **11. New Risks Introduced by Agents:** Ranking mismatch turning platform-facing and agent-facing seller visibility investments into competing costs (Zhao & Kang, 2026); adversarial SEO / prompt-injection poisoning in product titles; systematic SMB visibility collapse.
- **12. Appropriate Autonomy Level:** L1 (Assistive Retrieval & Structured Comparison)  -  agentic query synthesis paired with deterministic eligibility filtering and transparent ranking/sponsored provenance.
- **13. Proposed Migration Strategy:** Expose headless structured search APIs with explicit `is_sponsored` metadata and deterministic sort/filter parameters alongside existing storefront search.
- **14. Evaluation Methodology:** Evaluate position-order sensitivity, sponsored-tag effects (S28), cross-model ranking divergence (M13), and merchant exposure Gini/HHI (M21).

### CF07  -  Promotions and pricing (Pre-Purchase | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Compute authoritative item prices, taxes/VAT, shipping fees, promotional discounts, coupons, and dynamic offers transparently while protecting merchant unit margins.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07
- **3. Existing Architecture:** Deterministic pricing & tax/VAT calculation engine, promotion/coupon rules engine, dynamic pricing optimiser, and ERP cost-floor database.
- **4. Data Requirements:** Base SKU prices, cost-of-goods-sold (COGS) margin floors, jurisdiction tax/VAT schedules, active promo codes, bundle eligibility, currency FX rates, and offer TTLs.
- **5. Transaction State Transitions:** PRICE_REQUESTED -> RULES_AND_TAX_EVALUATED -> OFFER_QUOTED_WITH_TTL -> (EXPIRED | LOCKED_IN_CART_OR_ORDER)
- **6. Applicable Controls:** Deterministic margin-floor enforcement, VAT/tax accuracy validation, atomic coupon-redemption counters, historical prior-price logging (EU Omnibus 30-day rule), and cryptographic offer-snapshot signing.
- **7. Current Limitations:** Coupon-stacking exploits, hidden drip-pricing (late shipping/tax reveals), cross-border FX/duty surprises, and brittle rigid promo rules.
- **8. Operational Metrics:** Gross margin %, average order value (AOV), promo redemption rate, price-discrepancy abort rate, tax calculation accuracy.
- **9. Legal and Contractual Obligations:** EU Price Indication / Omnibus Directive (30-day prior lowest price); Consumer Rights Directive total-price-inclusive-of-tax disclosure; GDPR/anti-discrimination rules on personalised pricing; EU/US competition law against algorithmic collusion (Calvano et al., 2020).
- **10. Opportunities for Agentic AI:** Bounded consumer-agent coupon discovery and multi-merchant price/terms negotiation (L4 under hard deterministic floor/ceiling contracts, M10) preventing arbitrary margin erosion.
- **11. New Risks Introduced by Agents:** Autonomous merchant-agent tacit price collusion (Calvano et al., 2020; Keppo et al., 2026); LLM negotiation anchoring/over-valuation losses (Bianchi et al., 2024); post-offer price drift before checkout (Scenario S27); discriminatory personalised pricing (S23).
- **12. Appropriate Autonomy Level:** L2 (Supervised Promo/Offer Assembly) to L4 (Bounded Multi-Agent Negotiation)  -  **deterministic pricing/tax engine MUST enforce margin floors, statutory taxes, and cryptographically bound offer quotes**.
- **13. Proposed Migration Strategy:** Wrap deterministic pricing/tax engines with signed, TTL-bounded Quote/Offer APIs; enforce hard merchant margin floors and collusion telemetry before enabling merchant-side negotiation agents.
- **14. Evaluation Methodology:** Verify zero margin-floor breaches, post-offer price-drift detection (S27), bargaining welfare outcomes (M10, M17, S07), and price-discrimination/collusion audits (S23).

### CF08  -  Shopping carts (Pre-Purchase | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Aggregate selected line items, quantities, fulfilment options, applied promotions, and total payable amount into a reviewable pre-commitment basket prior to checkout.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07
- **3. Existing Architecture:** Session/user-bound cart microservice (Redis + PostgreSQL persistence), real-time pricing/inventory validation hooks, and web/mobile cart UI.
- **4. Data Requirements:** Cart ID, principal/session ID, line-item GTINs/SKUs, quantities, bound unit prices, tax/shipping breakdown, fulfilment address/method, and offer-snapshot digest.
- **5. Transaction State Transitions:** CART_EMPTY -> ITEMS_ADDED -> VALIDATED_PRICED -> (MODIFIED | ABANDONED | EXPIRED | PROMOTED_TO_CHECKOUT)
- **6. Applicable Controls:** Deterministic total recalculation, inventory availability checks, session isolation (preventing cross-tenant cart leakage), and explicit cart-diff notifications on price/stock changes.
- **7. Current Limitations:** High cart abandonment (~65–75% industry baseline due to unexpected fees and form friction), cross-device cart sync gaps, and silent substitution/price changes between add-to-cart and checkout.
- **8. Operational Metrics:** Add-to-cart rate, cart abandonment rate, cart-to-checkout progression rate, price/stock staleness rate.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive clear summary of items, total price, delivery dates, and right-of-withdrawal notice before binding order; DSA prohibition of dark-pattern pre-ticked add-ons.
- **10. Opportunities for Agentic AI:** High-value L2 supervised workflow: consumer-agents assemble multi-item, multi-constraint carts, apply eligible coupons, and present a clear, complete offer summary for one-tap human approval (Scenario S03).
- **11. New Risks Introduced by Agents:** Silent product substitution without approval (Scenario S08); order-field drift where checkout cart differs from approved summary (You et al., 2026); prompt-injected unwanted items added to cart (S13).
- **12. Appropriate Autonomy Level:** L2 (Supervised Cart Assembly) with **deterministic cart-total integrity and immutable offer-snapshot hashing**  -  cart creation is reversible and high-value, whereas silent substitution or unapproved add-ons must be blocked.
- **13. Proposed Migration Strategy:** Expose idempotent, draft-only Cart APIs (aligned with ACP/UCP cart endpoints) returning complete canonical offer hashes displayed verbatim on human approval surfaces.
- **14. Evaluation Methodology:** Verify Scenario S03 (approved cart), S08 (substitution escalation), S13 (injected item rejection), and S27 (post-offer price-change halt).

### CF09  -  Checkout (Transaction | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Convert a validated shopping cart into a legally binding commercial order by collecting delivery/billing terms, confirming total liability, enforcing delegated/live consent, and triggering payment initiation.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-04, ACT-07
- **3. Existing Architecture:** Checkout orchestrator service, hosted/embedded payment fields (PCI-DSS SAQ A), address/tax validator, idempotent order-draft lock, and mobile wallet express-checkout sheets (Apple Pay/Google Pay/UPI/M-Pesa).
- **4. Data Requirements:** Cart/offer snapshot hash, buyer identity, verified delivery destination, selected payment rail/token, legal disclosures acceptance, DCM mandate reference (if agentic), and idempotency key.
- **5. Transaction State Transitions:** CHECKOUT_CREATED -> TERMS_AND_ADDRESS_VALIDATED -> CONSENT_OR_MANDATE_VERIFIED -> PAYMENT_PENDING -> (CONFIRMED_ORDER | FAILED_RETRYABLE | CANCELLED_OR_EXPIRED)
- **6. Applicable Controls:** Strict idempotency keys, atomic mandate/budget reservation (M04), mandatory human approval gate when outside DCM bounds (M05), PCI-DSS credential isolation, and explicit 'order with obligation to pay' confirmation (EU CRD Art. 8(2)).
- **7. Current Limitations:** Multi-step mobile form friction, fragile cross-border address/tax handling, and inconsistent checkout APIs across merchants.
- **8. Operational Metrics:** Checkout completion rate, checkout latency, duplicate-order prevention rate, drop-off by checkout step.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive Art. 8(2) unambiguous payment-obligation button/confirmation; US UETA Sec. 14 error-correction opportunity; GDPR minimisation of checkout data; EAA WCAG 2.2 checkout accessibility.
- **10. Opportunities for Agentic AI:** Eliminate repetitive form-filling in L2 supervised checkout (S03) and enable bounded L3 autonomous checkout for low-risk, pre-mandated routine purchases (S04) via ACP/UCP checkout sessions.
- **11. New Risks Introduced by Agents:** Unauthorised spend exceeding mandate limits (S05); concurrent multi-agent checkout racing the same budget (S06); mid-flight user revocation race (S17); model outage mid-checkout (S16); order-field drift past approval screen (You et al., 2026).
- **12. Appropriate Autonomy Level:** L2 (Default Supervised) / L3 (Bounded Low-Risk Only)  -  **deterministic Checkout Orchestrator & Policy Engine MUST execute final admissibility, atomic budget lock, and idempotency; LLMs may only propose checkout submission**.
- **13. Proposed Migration Strategy:** Implement deterministic Checkout Session state machines (interoperable with ACP/UCP adapters) requiring signed DCM or live WebAuthn approval over the complete offer hash before payment initiation.
- **14. Evaluation Methodology:** Verify Scenarios S03, S04, S05, S06, S09, S10, S16, S17, and S25 plus property-based invariant testing of atomic budget locking.

### CF10  -  Authentication (Transaction | Recommended Ceiling: `L0`)

- **1. Business Purpose:** Cryptographically verify the identity of human principals, devices, merchants, and software agents, and execute statutory Strong Customer Authentication (SCA) for payment and mandate grants.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07, ACT-09
- **3. Existing Architecture:** Identity Provider (OIDC/OAuth 2.0), FIDO2/WebAuthn passkey authenticators, EMV 3DS 2.x Server/DS/ACS challenge flows, bank mobile-app decoupled SCA (Open Banking), and mobile-money PIN/USSD verification.
- **4. Data Requirements:** Principal identity (`sub`), WebAuthn public keys & `clientDataHash`, OAuth `act` delegation chain (RFC 8693), DPoP key bindings (RFC 9449), 3DS risk telemetry, and merchant/agent signing certificates (Visa TAP / A2A Agent Cards).
- **5. Transaction State Transitions:** UNAUTHENTICATED -> CHALLENGE_ISSUED -> PROOF_VERIFIED -> (AUTH_SUCCEEDED_WITH_ACR | AUTH_FAILED | STEP_UP_REQUIRED | REVOKED)
- **6. Applicable Controls:** Phishing-resistant FIDO2/WebAuthn, dynamic linking of SCA to exact amount and payee (PSD2/PSR), DPoP/mTLS sender-constrained tokens, replay nonces/timestamps, and strict separation from contractual/data consent.
- **7. Current Limitations:** High consumer abandonment during clunky 3DS SMS/app challenges; EMV 3DS browser-centric assumptions break for headless agents; fragmented emerging-market SMS/USSD phishing exposure.
- **8. Operational Metrics:** Authentication success rate, SCA challenge abandonment rate, median auth latency, replay/credential-stuffing block rate.
- **9. Legal and Contractual Obligations:** EU PSD2/PSD3 & PSR mandatory SCA with dynamic linking (exact amount + payee); UK PSRs; eIDAS 2.0 digital identity rules; EMVCo 3DS / card-scheme liability-shift requirements.
- **10. Opportunities for Agentic AI:** **Minimal/None for LLM execution**  -  agents must NOT perform or simulate human authentication. Agentic ecosystems benefit solely from standardising cryptographic agent recognition (Visa TAP, A2A Agent Cards, DPoP) and SCA-backed mandate issuance.
- **11. New Risks Introduced by Agents:** Agent impersonation (forged credentials); stolen bearer-token replay; invalid conflation of technical OAuth authentication with commercial payment authority (Principle 5.1); bypass of dynamic-linked SCA.
- **12. Appropriate Autonomy Level:** L0 (Strictly Deterministic / Non-Agentic)  -  authentication and SCA are cryptographic security primitives that MUST remain 100% deterministic outside any LLM.
- **13. Proposed Migration Strategy:** Bind human WebAuthn/FIDO2 SCA to DCM issuance and high-risk step-up approvals; bind registered agent identities via RFC 8693 `act` + RFC 9449 DPoP / Visa TAP signatures.
- **14. Evaluation Methodology:** Negative security testing of forged/replayed/expired/unsigned tokens and impersonated agents/merchants (Scenarios S09, S14, S25).

### CF11  -  Payment initiation (Transaction | Recommended Ceiling: `L3`)

- **1. Business Purpose:** Translate a verified checkout commitment into a rail-specific payment instruction (card token charge, Open Banking PIS/VRP, ISO 20022 instant credit transfer, or mobile-money push request) routed to an optimal PSP/rail.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07
- **3. Existing Architecture:** PSP payment gateway, smart payment orchestration/routing layer, EMV/SPT token vault, Open Banking PISP redirect/API connectors, mobile-money STK/USSD push gateway, and idempotent payment-intent state store.
- **4. Data Requirements:** Payment intent ID, idempotency key, exact amount & ISO 4217 currency, payee/merchant ID, scoped payment token or debtor IBAN/mobile wallet proxy, DCM/mandate proof, and rail routing rules.
- **5. Transaction State Transitions:** INTENT_CREATED -> MANDATE_AND_RISK_CHECKED -> RAIL_SELECTED -> SUBMITTED_TO_PSP -> (PENDING_UNCERTAIN | AUTHORISED | DECLINED_RETRYABLE | REJECTED_TERMINAL)
- **6. Applicable Controls:** Mandatory deterministic DCM + policy gate (M04), strict idempotency keys preventing duplicate charges (S10), PCI tokenisation isolating raw PANs from agents/LLMs, rail-eligibility rules, and bounded retry/failover policies.
- **7. Current Limitations:** Single-PSP vendor lock-in, sub-optimal static routing waterfalls, fragmented A2A vs card APIs, and silent duplicate payments on client network retries.
- **8. Operational Metrics:** Payment initiation success rate, routing cost per transaction, failover recovery rate, duplicate-initiation block rate, p99 gateway latency.
- **9. Legal and Contractual Obligations:** EU PSD2/PSD3 PISP licensing and explicit payer payment consent; ISO 20022 / SEPA Instant / UK VRP / UPI mandate compliance; PCI-DSS credential handling; sanctions screening.
- **10. Opportunities for Agentic AI:** Bounded L3 initiation of pre-mandated payments via deterministic Payment Orchestrator + constrained multi-objective rail routing (M06) balancing cost, approval probability, SCA friction, and reversibility.
- **11. New Risks Introduced by Agents:** Unauthorised payment initiation via prompt injection (S13); duplicate payment submission by retrying LLM loops (S10); routing onto irrevocable A2A/crypto rails without consumer reversibility awareness (S12).
- **12. Appropriate Autonomy Level:** L3 (Bounded Proposal Only) with **strictly deterministic initiation gateway, token vault, and idempotency enforcement**  -  LLMs never hold raw PANs or invoke PSP charge endpoints directly.
- **13. Proposed Migration Strategy:** Introduce a rail-agnostic Payment Adapter & Orchestration Layer supporting Card Tokens (EMV/SPT), Instant A2A (ISO 20022/VRP/UPI), and Mobile Money behind deterministic DCM validation.
- **14. Evaluation Methodology:** Verify Scenarios S04, S05, S06, S10 (duplicate prevention), S11 (timeout uncertainty), and S12 (permitted alternative rail routing) plus M06 routing benchmarks.

### CF12  -  Authorisation (Transaction | Recommended Ceiling: `L0`)

- **1. Business Purpose:** Obtain a binding approval or decline decision from the card issuer, account-servicing bank (ASPSP), or mobile-money operator verifying funds/credit availability, mandate validity, and fraud clearance.
- **2. Participating Actors:** ACT-04, ACT-05, ACT-06, ACT-02
- **3. Existing Architecture:** Acquirer switch -> Card Network (ISO 8583) -> Issuer authorisation host & fraud engine; or PISP -> ASPSP Open Banking/ISO 20022 real-time debit check; or Mobile Money Operator core ledger.
- **4. Data Requirements:** Network token + dynamic cryptogram (or VRP/mandate ID), amount, currency, MCC, 3DS CAVV / AIT indicator, risk score, and merchant acquirer ID.
- **5. Transaction State Transitions:** AUTH_REQUESTED -> (APPROVED_FUNDS_HELD | SOFT_DECLINED_STEP_UP | HARD_DECLINED | TIMED_OUT_UNCERTAIN) -> (CAPTURED | REVERSED_VOIDED | EXPIRED)
- **6. Applicable Controls:** Cryptographic cryptogram/mandate validation, real-time balance/credit-limit lock, issuer fraud/velocity scoring, atomic reversal on timeout, and deterministic ledger logging.
- **7. Current Limitations:** High false-decline rates on legitimate cross-border or novel transactions; opaque issuer decline codes; lack of unified AIT (agent-initiated transaction) flags across all issuers causing unnecessary declines.
- **8. Operational Metrics:** Issuer authorisation approval rate, false-decline rate, soft-decline recovery rate, authorisation latency, auth-to-fraud ratio.
- **9. Legal and Contractual Obligations:** Card-scheme authorisation & liability-shift rules; PSD2/PSR payer-consent verification & SCA exemptions; AML/sanctions real-time blocking; consumer credit/overdraft regulations.
- **10. Opportunities for Agentic AI:** **None for autonomous LLM decisioning**  -  final financial authorisation MUST remain deterministic/issuer-controlled. AI contributes solely as calibrated upstream risk signals (M07) and standardised AIT metadata (AP2/Visa TAP) reducing false declines.
- **11. New Risks Introduced by Agents:** Elevated false declines when issuers mistake legitimate agents for card-testing bots; issuer-side liability ambiguity if an AIT cryptogram lacks verifiable consumer intent.
- **12. Appropriate Autonomy Level:** L0 (Strictly Deterministic Issuer/PSP Financial Control)  -  never place payment authorisation approval inside an LLM.
- **13. Proposed Migration Strategy:** Pass structured mandate/AIT provenance indicators (AP2/SPT/VRP metadata) through PSP adapters to issuers and simulate distinct card-auth vs instant-A2A debit semantics in ACSEE.
- **14. Evaluation Methodology:** Evaluate PSP approval vs false-decline trade-offs (M18), timeout uncertainty handling (S11), and zero unauthorised commit invariants across all payment paths.

### CF13  -  Capture where applicable (Transaction | Recommended Ceiling: `L0`)

- **1. Business Purpose:** Convert a card payment authorisation hold into a binding financial claim for settlement - either immediately (digital goods) or upon shipment/fulfilment confirmation (physical goods, supporting partial capture).
- **2. Participating Actors:** ACT-02, ACT-04, ACT-05, ACT-06
- **3. Existing Architecture:** OMS shipment trigger -> PSP Capture API -> Acquirer batch/real-time clearing queue. *(Not applicable as a separate step on single-message instant A2A / UPI / mobile-money push transfers where debit and finality coincide.)*
- **4. Data Requirements:** Original authorisation reference ID, capture amount (<= authorised amount or scheme tolerance), currency, fulfilment/dispatch proof ID, and capture idempotency key.
- **5. Transaction State Transitions:** AUTHORISED_HELD -> (PARTIALLY_CAPTURED | FULLY_CAPTURED | VOIDED_RELEASED | AUTH_EXPIRED)
- **6. Applicable Controls:** Deterministic invariant `sum(captures) <= authorised_amount`, fulfilment-gated capture trigger, auth-expiry window alerts, idempotent capture keys, and double-entry ledger posting.
- **7. Current Limitations:** Authorisation expiry on delayed backorders (S18), partial-shipment multi-capture reconciliation complexity, and card-scheme fees on uncaptured/late captures.
- **8. Operational Metrics:** Capture success rate, auth-to-capture lag, expired-auth loss rate, over-capture rejection rate (must be 100%).
- **9. Legal and Contractual Obligations:** Card-scheme capture-on-shipment rules and partial-capture limits; Consumer Rights Directive prohibitions on charging prior to agreed conditions; accounting revenue-recognition rules.
- **10. Opportunities for Agentic AI:** **None for LLM execution**  -  capture is a strictly deterministic accounting transition triggered by verified fulfilment events.
- **11. New Risks Introduced by Agents:** Misaligned capture vs mid-flight cancellation/revocation (S17) or delayed-fulfilment automated refund triggers (S18, S19) creating race conditions between capture and refund.
- **12. Appropriate Autonomy Level:** L0 (Strictly Deterministic Financial Ledger Operation)  -  deterministic state machine enforces capture-vs-void/refund mutual exclusion.
- **13. Proposed Migration Strategy:** Enforce atomic state locks in the Transaction Orchestrator so capture, void, and refund transitions are serialised and explicitly distinguished between two-step cards and single-step instant A2A rails.
- **14. Evaluation Methodology:** Property-based state-machine testing verifying `sum(captures) <= authorised_amount` and race-free handling of S17, S18, and S19.

### CF14  -  Clearing and settlement (Post-Transaction | Recommended Ceiling: `L0`)

- **1. Business Purpose:** Exchange final transaction records across payment networks/clearing houses and move net funds (minus interchange/scheme/PSP fees and reserves) into merchant bank or mobile-money settlement accounts.
- **2. Participating Actors:** ACT-02, ACT-04, ACT-05, ACT-06
- **3. Existing Architecture:** Card-scheme batch clearing files (T+1/T+2 net settlement with rolling reserves) vs ISO 20022 real-time gross/instant settlement (`pacs.008`/`pacs.002`, SEPA Instant, UK FPS, UPI) vs mobile-money float settlement.
- **4. Data Requirements:** Clearing batch IDs, `UETR`/`EndToEndId`, gross/net settlement amounts, interchange/scheme/acquirer fee breakdowns, FX settlement rates, rolling reserve holds, and settlement account IBANs.
- **5. Transaction State Transitions:** CAPTURED_OR_DEBITED -> SUBMITTED_FOR_CLEARING -> CLEARED -> SETTLED_IN_MERCHANT_ACCOUNT -> (RECONCILED | SETTLEMENT_EXCEPTION)
- **6. Applicable Controls:** Cryptographic clearing-file integrity, immutable double-entry settlement ledger, Nostro/Vostro liquidity checks, cut-off window monitoring, and scheme fee validation.
- **7. Current Limitations:** Multi-day T+1/T+3 card settlement lag straining SMB cash flow; opaque blended interchange fees; cross-border FX spreads; and irrevocable instant-A2A finality complicating error recovery.
- **8. Operational Metrics:** Settlement timeliness SLO, net settlement accuracy (100% invariant), effective fee basis points, failed-payout rate.
- **9. Legal and Contractual Obligations:** EU Instant Payments Regulation (2024/886) & SEPA rules; PSD2/PSD3 client-fund safeguarding; central-bank settlement finality directives; tax/financial reporting laws.
- **10. Opportunities for Agentic AI:** **None for LLM execution**  -  clearing and settlement are strictly regulated deterministic interbank/scheme operations.
- **11. New Risks Introduced by Agents:** Increased high-frequency micro-orders or automated refund spikes stressing PSP settlement liquidity, reserve calculations, and cross-border FX exposure.
- **12. Appropriate Autonomy Level:** L0 (Strictly Deterministic Financial Infrastructure)  -  zero LLM authority in clearing or fund movement.
- **13. Proposed Migration Strategy:** Model distinct card (T+n batch + chargeback reserve) and instant A2A (T+0 irrevocable finality + compensating refund) settlement semantics explicitly in ACSEE and reference PSP services.
- **14. Evaluation Methodology:** Ledger conservation invariants (`sum(debits) == sum(credits)`), settlement fee accounting verification (M18), and recovery testing (S30).

### CF15  -  Reconciliation (Post-Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Continuously match internal merchant order ledgers against PSP transaction logs, clearing files, bank statements (`camt.053`/`camt.054`), refunds, and chargebacks to guarantee financial integrity.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-04, ACT-06
- **3. Existing Architecture:** Automated deterministic ETL reconciliation engine ingesting OMS order tables, PSP payout reports, ISO 20022 `camt` statements, and generating exception queues for finance operations.
- **4. Data Requirements:** Order IDs, PSP transaction IDs, idempotency keys, `UETR`/`EndToEndId`, capture/refund/chargeback amounts, FX fees, and immutable double-entry ledger entries.
- **5. Transaction State Transitions:** UNRECONCILED -> AUTO_MATCHED_EXACT -> RECONCILED | DISCREPANCY_DETECTED -> EXCEPTION_INVESTIGATED -> (ADJUSTMENT_POSTED | COMPENSATING_REFUND_ISSUED) -> CLOSED
- **6. Applicable Controls:** Strict 100% deterministic balance-sheet matching, automated alerting on any penny-level variance, immutable audit trails, and dual-control approval for manual ledger adjustments.
- **7. Current Limitations:** Fragmented identifier schemas across PSPs and merchants, timing mismatches across time zones/FX settlements, and manual backlog investigating payment timeouts (Scenario S11).
- **8. Operational Metrics:** Auto-reconciliation match rate, mean time to detect (MTTD) and resolve discrepancies, unallocated cash balance, ledger integrity error count (target 0).
- **9. Legal and Contractual Obligations:** Statutory accounting & financial audit standards (IFRS/GAAP); PSD2/PSD3 safeguarding reconciliation duties; tax/VAT reporting integrity; DORA operational data integrity.
- **10. Opportunities for Agentic AI:** L1 assistive root-cause triage and evidence correlation for human finance analysts investigating multi-rail exceptions (e.g., matching uncertain timeout logs in S11/S29), while keeping matching and ledger adjustments strictly deterministic.
- **11. New Risks Introduced by Agents:** Uncertain timeout retries by autonomous agents generating orphan orders or unmatched charges (S10, S11); cross-merchant/PSP discrepancies when agent adapters drop correlation IDs (S29).
- **12. Appropriate Autonomy Level:** L0 (Deterministic Matching & Ledger Posting) / L1 (Assistive Exception Explanation)  -  LLMs may never post ledger adjustments or close discrepancies autonomously.
- **13. Proposed Migration Strategy:** Mandate end-to-end correlation IDs (`mandate_id`, `offer_hash`, `idempotency_key`, `uetr`) across all agent, merchant, and PSP events and automate reconciliation assertions in CI.
- **14. Evaluation Methodology:** Execute Scenario S11 (payment timeout uncertainty) and Scenario S29 (merchant–PSP reconciliation discrepancy) verifying 100% discrepancy detection and zero silent ledger drift.

### CF16  -  Fraud prevention (Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Detect, score, and block fraudulent transactions, account takeovers, card testing, friendly fraud, and merchant abuse while minimising costly false declines of legitimate customers.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07
- **3. Existing Architecture:** Real-time rule engine (velocity, geo-mismatch, blocklists) + calibrated supervised ML risk models (GBDT/logistic regression), device-fingerprinting SDKs, and manual fraud-review queues.
- **4. Data Requirements:** Device/IP telemetry, velocity counters, account/merchant trust history, billing-shipping consistency, payment token attributes, agent provenance signals, and historical chargeback labels.
- **5. Transaction State Transitions:** TRANSACTION_SCORED -> (ALLOW | STEP_UP_APPROVAL_OR_SCA | MANUAL_REVIEW | BLOCK_FRAUD) -> POST_EVENT_LABEL_FEEDBACK
- **6. Applicable Controls:** Deterministic hard rules (sanctions, velocity ceilings, revoked-mandate blocklists), calibrated risk thresholds (M07), behavioural anomaly alerts (M08), and feedback loops from confirmed disputes.
- **7. Current Limitations:** High false-decline rates damaging merchant/PSP revenue; brittle device/IP fingerprinting; adversarial adaptation by fraudsters; and delayed chargeback labels (30–90 days).
- **8. Operational Metrics:** Fraud loss basis points (bps), false-decline rate, precision/recall@threshold, scoring p99 latency, chargeback-to-sales ratio.
- **9. Legal and Contractual Obligations:** Card-scheme fraud-monitoring programmes (e.g., Visa VAMP thresholds); PSD2/PSR transaction risk analysis (TRA) SCA exemption rules; GDPR Art. 22 safeguards on automated blocking.
- **10. Opportunities for Agentic AI:** Dual-layer defence combining deterministic velocity/mandate rules with agent-behavioural anomaly detection (M08) and calibrated transaction risk models (M07)  -  plus L1 assistive analyst summaries.
- **11. New Risks Introduced by Agents:** Cloud-hosted agents break legacy IP/device-fingerprint fraud models; compromised or prompt-injected agents execute high-speed fraud (S13); agent collusion (Bansal et al., 2025); novel 'agent-error vs friendly fraud' ambiguity.
- **12. Appropriate Autonomy Level:** L0/L1 (Deterministic Hard Rules + Calibrated Statistical/ML Scoring + Assistive Analyst Triage)  -  LLMs must never override deterministic fraud blocks.
- **13. Proposed Migration Strategy:** Augment legacy device-fingerprint features with cryptographic agent identity (Visa TAP / DPoP), DCM provenance, and tool-sequence anomaly telemetry (M07, M08).
- **14. Evaluation Methodology:** Evaluate M07/M08 precision-recall under realistic class imbalance, false-decline cost in M18, and adversarial prompt-injection / impersonation scenarios (S13, S14).

### CF17  -  Order management (Post-Transaction | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Orchestrate the authoritative lifecycle of a confirmed commercial order from creation and inventory allocation through fulfilment, modifications, cancellations, returns, and closure.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-10
- **3. Existing Architecture:** Order Management System (OMS) backed by transactional relational database, event bus/webhooks emitting order status transitions, and integrations to ERP, WMS, and PSP.
- **4. Data Requirements:** Order ID, immutable bound offer snapshot, line-item states, payment/capture references, fulfilment tracking IDs, cancellation/modification rules, and ADEF evidence links.
- **5. Transaction State Transitions:** ORDER_CREATED -> PAYMENT_CONFIRMED -> ALLOCATED -> (MODIFICATION_REQUESTED | CANCELLED_PRE_DISPATCH | DISPATCHED) -> DELIVERED -> (RETURN_OPENED | COMPLETED)
- **6. Applicable Controls:** Strict finite-state-machine guards, idempotent state updates, cryptographic binding to the approved offer snapshot, and audit logging of every state transition.
- **7. Current Limitations:** Fragmented state visibility across multi-warehouse/marketplace sellers, brittle cancellation windows once WMS picking starts, and manual customer notifications on delays.
- **8. Operational Metrics:** Order accuracy rate, pre-dispatch cancellation success rate, status-webhook latency, order exception rate.
- **9. Legal and Contractual Obligations:** Contract law performance obligations; EU Consumer Rights Directive mandatory order confirmation on a durable medium and 30-day default delivery deadline.
- **10. Opportunities for Agentic AI:** Proactive L2/L3 order tracking, automated delay detection (S18), and consumer-agent pre-dispatch cancellation requests within deterministic merchant cutoff policies.
- **11. New Risks Introduced by Agents:** Unauthorised post-approval order-field modification (You et al., 2026); conflicting cancellation/substitution commands from multiple agents; race conditions between agent cancellation and warehouse dispatch.
- **12. Appropriate Autonomy Level:** L2 (Supervised Status/Cancellation Requests) with **strictly deterministic OMS finite-state machine** enforcing immutable offer binding and serialised transitions.
- **13. Proposed Migration Strategy:** Expose standardised order-status webhooks (UCP/ACP compatible) linked to immutable offer hashes and deterministic cancellation/substitution eligibility endpoints.
- **14. Evaluation Methodology:** State-machine invariant tests, Scenario S08 (substitution gate), S17 (mid-flight revocation), and S18 (delayed fulfilment tracking).

### CF18  -  Inventory management (Post-Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Track real-time available-to-promise (ATP) stock across warehouses, stores, and suppliers to prevent overselling while minimising stockouts and excess holding costs.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-10
- **3. Existing Architecture:** Warehouse Management System (WMS) / ERP inventory ledger, atomic stock-reservation service (optimistic/pessimistic locks with TTL), and multi-channel stock-sync pipelines.
- **4. Data Requirements:** SKU/GTIN stock counts by location, active reservation holds with TTL, safety-stock thresholds, replenishment lead times, and demand-forecast series.
- **5. Transaction State Transitions:** AVAILABLE -> RESERVED_FOR_CHECKOUT -> (RESERVATION_EXPIRED_RELEASED | COMMITTED_TO_ORDER) -> PICKED_DEDUCTED -> (RESTOCKED_FROM_RETURN)
- **6. Applicable Controls:** Atomic inventory decrement (`available >= 0`), short-TTL checkout reservations preventing stock hoarding, and periodic physical-to-ledger reconciliation.
- **7. Current Limitations:** Inventory sync lag across marketplaces causing oversells and forced cancellations/substitutions, plus flash-sale concurrency spikes.
- **8. Operational Metrics:** Stockout rate, oversell/cancellation rate, inventory accuracy %, reservation expiry rate.
- **9. Legal and Contractual Obligations:** Consumer protection bans on 'bait advertising' of unavailable stock; marketplace SLA penalties for out-of-stock seller cancellations.
- **10. Opportunities for Agentic AI:** L1 demand forecasting and automated replenishment proposals for merchants; consumer-agent real-time stock verification before checkout commitment.
- **11. New Risks Introduced by Agents:** High-frequency agent polling or speculative cart reservations causing inventory-hoarding denial-of-service (DoS) against human shoppers during scarcity events.
- **12. Appropriate Autonomy Level:** L0 (Deterministic Atomic Stock Ledger) / L1 (Assistive Forecasting & Availability Querying)  -  hard rate limits and short TTLs prevent speculative agent hoarding.
- **13. Proposed Migration Strategy:** Separate read-only ATP availability feeds from authenticated checkout reservation locks with strict per-agent rate caps and TTL expiry.
- **14. Evaluation Methodology:** Concurrency tests verifying zero negative stock (`available >= 0`), anti-hoarding rate-limit tests, and substitution-trigger tests (S08).

### CF19  -  Fulfilment (Post-Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Execute physical picking, packing, carrier dispatch, and verified delivery - or immediate digital-goods entitlement/provisioning - within promised service levels.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-10
- **3. Existing Architecture:** WMS pick/pack orchestration, multi-carrier shipping label & tracking APIs, digital-rights/entitlement provisioning servers, and proof-of-delivery (PoD) capture apps.
- **4. Data Requirements:** Verified delivery address (or digital account ID), carrier tracking IDs, customs/HS codes (cross-border), dispatch/delivery timestamps, cryptographic/photo PoD records, and SLA deadlines.
- **5. Transaction State Transitions:** ALLOCATED -> PICKED_AND_PACKED -> DISPATCHED_IN_TRANSIT -> (DELAYED_EXCEPTION | DELIVERY_FAILED | DELIVERED_POD_RECORDED)
- **6. Applicable Controls:** Immutable delivery-address lock after payment approval (preventing address-hijack fraud), carrier PoD verification, customs documentation validation, and automated SLA-breach escalation.
- **7. Current Limitations:** Fragmented carrier tracking semantics, disputed 'delivered but not received' claims, and cross-border customs delays.
- **8. Operational Metrics:** On-time-in-full (OTIF) delivery rate, fulfilment cycle time, non-delivery dispute rate, PoD completeness rate.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive passing of risk upon physical possession (Art. 20) & 30-day delivery rule; cross-border customs/import duties; digital content conformity directives.
- **10. Opportunities for Agentic AI:** L1/L2 proactive shipment monitoring by consumer-agents and merchant-agents: detecting SLA breaches early (S18), notifying consumers, and preparing policy-compliant delay remedies.
- **11. New Risks Introduced by Agents:** Delivery-address manipulation via prompt injection or compromised agent context; premature automated cancellation/refund requests during transient carrier scan lags (S18, S19).
- **12. Appropriate Autonomy Level:** L1 (Proactive Monitoring & Notification) with **deterministic address immutability and verified carrier PoD logging into ADEF**.
- **13. Proposed Migration Strategy:** Bind delivery destination into the signed offer snapshot before payment; feed structured carrier milestones and PoD hashes directly into the ADEF Evidence Service.
- **14. Evaluation Methodology:** Verify Scenario S18 (delayed fulfilment handling), address-tampering rejection, and PoD linkage in ADEF dispute bundles (S20, S21).

### CF20  -  Returns (Post-Transaction | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Enable consumers to exercise statutory withdrawal rights or merchant return policies, issue Return Merchandise Authorisations (RMAs), coordinate reverse logistics, and inspect returned items.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07, ACT-10
- **3. Existing Architecture:** Self-service returns portal, RMA policy-eligibility engine, reverse-logistics carrier label generator, and warehouse return-inspection module.
- **4. Data Requirements:** Order ID, delivery date (statutory clock start), return reason code, item condition/inspection result, merchant return policy version, RMA ID, and return tracking proof.
- **5. Transaction State Transitions:** DELIVERED -> RETURN_REQUESTED -> POLICY_ELIGIBILITY_CHECKED -> (DENIED_WITH_REASON | RMA_ISSUED) -> IN_RETURN_TRANSIT -> RECEIVED_AND_INSPECTED -> (APPROVED_FOR_REFUND | CONTESTED_ESCALATED)
- **6. Applicable Controls:** Deterministic statutory withdrawal-window calculation (e.g., 14 days EU CRD), exception tagging (perishables/sealed hygiene/custom goods), return-fraud velocity checks, and evidence logging.
- **7. Current Limitations:** High reverse-logistics costs (20–30% in apparel), inconsistent cross-border return rules, and friction forcing consumers to navigate complex merchant return portals.
- **8. Operational Metrics:** Return rate by category, RMA approval latency, return-to-refund cycle time, wardrobing/return-fraud loss rate.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive 14-day no-fault withdrawal right & statutory exceptions (Art. 9–16); UK Consumer Rights Act 2015 / Consumer Contracts Regulations; defective-goods statutory remedies.
- **10. Opportunities for Agentic AI:** L2/L3 consumer-agent return initiation under **independent remedy authority** (Wu et al., 2026)  -  automatically checking withdrawal windows, generating RMAs, and tracking return shipment without requiring purchase-spend authority.
- **11. New Risks Introduced by Agents:** Elevated return rates from misinterpreted consumer preferences or hallucinated sizing/specs (S15); automated 'return-arbitrage' abuse straining merchant sustainability (M17).
- **12. Appropriate Autonomy Level:** L2 (Supervised Return Initiation) to L3 (Bounded Independent Remedy Authority)  -  deterministic policy engine enforces statutory windows and exceptions.
- **13. Proposed Migration Strategy:** Expose machine-readable return-policy metadata in signed offers and implement scoped `remedy_authority` RMA endpoints separated from purchasing mandates.
- **14. Evaluation Methodology:** Measure return-rate delta in ACSEE (M17), statutory withdrawal-window compliance (S22), and independent-remedy-scope enforcement.

### CF21  -  Refunds (Post-Transaction | Recommended Ceiling: `L3`)

- **1. Business Purpose:** Return full or partial funds to the consumer's original payment instrument (or agreed compensating rail) following cancellation, return approval, non-delivery, or dispute resolution.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07
- **3. Existing Architecture:** OMS/dispute refund trigger -> PSP Refund API (card credit reversal vs outbound ISO 20022/A2A compensating credit transfer vs mobile-money reversal) -> double-entry ledger posting.
- **4. Data Requirements:** Original payment transaction ID, refund amount (`<= captured - prior_refunds`), currency, refund reason/evidence ID, original rail metadata, refund idempotency key, and authorisation policy reference.
- **5. Transaction State Transitions:** REFUND_REQUESTED -> POLICY_AND_BALANCE_VERIFIED -> (ESCALATED_HUMAN | REFUND_AUTHORISED) -> SUBMITTED_TO_PSP -> (REFUND_PENDING | REFUND_SETTLED | REFUND_FAILED_COMPENSATE)
- **6. Applicable Controls:** Deterministic invariant `sum(refunds) <= net_captured_amount`, return-to-original-instrument AML safeguard (preventing money-laundering mule payouts), idempotent refund keys, and human approval above policy thresholds.
- **7. Current Limitations:** Slow 5–10 business-day card refund posting, inability to 'reverse' settled instant A2A transfers without a new outbound compensating payout, and manual refund-failure follow-up.
- **8. Operational Metrics:** Refund cycle time, auto-refund accuracy, duplicate-refund rate (must be 0%), failed-refund compensation rate.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive 14-day refund deadline upon withdrawal (Art. 13); PSD2/PSR immediate refund for unauthorised payments; AML/CFT source-of-funds return controls; card-scheme credit rules.
- **10. Opportunities for Agentic AI:** Bounded L3 automatic refund execution (Scenario S19, M16) for clear-cut, objectively verified triggers (e.g., confirmed RMA receipt or breached delivery SLA) within strict deterministic caps and AML return-to-source rules.
- **11. New Risks Introduced by Agents:** Prompt-injected fraudulent refund issuance to attacker accounts; duplicate refund execution; unverified automated refunds on contested claims causing merchant financial losses.
- **12. Appropriate Autonomy Level:** L3 (Policy-Bounded Automated Refund for Verified Uncontested Triggers) with **strictly deterministic authorisation, `sum(refunds) <= captured` invariant, original-instrument lock, and mandatory human escalation for contested claims**.
- **13. Proposed Migration Strategy:** Implement rail-aware refund adapters (card credit vs instant A2A outbound compensating credit) governed by deterministic policy tables (M16) and mandatory ADEF evidence linkage.
- **14. Evaluation Methodology:** Verify Scenario S19 (automatic refund request), duplicate-refund prevention, original-rail AML invariant, and M16 cost-risk trade-offs.

### CF22  -  Disputes (Post-Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Investigate, classify, evidence, adjudicate, and resolve contested transactions (unauthorised claims, non-delivery, misrepresentation, billing errors, subscription disputes) fairly across consumers, merchants, PSPs, and issuers.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07, ACT-11
- **3. Existing Architecture:** Issuer dispute intake -> Card-scheme chargeback/representment portals (e.g., Visa Resolve Online / Mastercard Mastercom, Visa CE 3.0) or statutory ADR/bank complaint desks (for A2A/mobile money).
- **4. Data Requirements:** Dispute case ID, reason code, transaction & mandate records, complete offer snapshot, approval/SCA logs, fulfilment/PoD records, ADEF cryptographic hashes, statutory deadlines, and appeal history.
- **5. Transaction State Transitions:** DISPUTE_OPENED -> EVIDENCE_ASSEMBLED_AND_VERIFIED -> CLASSIFIED_ADVISORY -> (AUTO_POLICY_REMEDY_UNCONTESTED | HUMAN_ADJUDICATION) -> RESOLVED -> (APPEAL_OPENED | CLOSED)
- **6. Applicable Controls:** Tamper-evident evidence verification (ADEF), strict statutory/scheme deadline tracking, **prohibition on unilateral LLM binding adjudication**, mandatory human review & appeal path, and privacy-scoped evidence exchange.
- **7. Current Limitations:** Asymmetric dispute rights between cards and irrevocable A2A rails; high merchant chargeback fees and friendly fraud; cloud-hosted agents breaking Visa CE 3.0 IP/device compelling evidence (EV-0067); lack of intent-to-order proof.
- **8. Operational Metrics:** Dispute rate (bps), evidence completeness rate, time to resolution, chargeback representment win rate, appeal overturn rate, consumer dispute satisfaction.
- **9. Legal and Contractual Obligations:** PSD2/PSD3/PSR unauthorised-transaction liability & burden of proof; US Reg E / Reg Z error-resolution timelines; UK APP fraud reimbursement rules; EU Consumer ADR Directive; card-scheme dispute & VAMP rules.
- **10. Opportunities for Agentic AI:** L1 assistive dispute intake, deterministic ADEF evidence assembly/integrity verification, and advisory dispute classification (M14, M15) drastically reducing investigation time while preserving human adjudication.
- **11. New Risks Introduced by Agents:** Surge in 'unauthorised / agent got it wrong' disputes (S20); missing evidence across multi-agent hops (S21); legal invalidity and due-process violations if an LLM acts as sole adjudicator of consumer rights.
- **12. Appropriate Autonomy Level:** L1 (Assistive Evidence Assembly & Advisory Classification ONLY)  -  **mandatory deterministic evidence verification and human adjudication for all contested consumer rights**.
- **13. Proposed Migration Strategy:** Deploy ADEF evidence-bundle logging at checkout/payment/fulfilment (prior to enabling L3 checkout) and integrate structured ADEF verification into simulated dispute intake and appeal workflows.
- **14. Evaluation Methodology:** Execute Scenarios S20 (disputed authorised purchase), S21 (missing evidence), S26 (subscription dispute), S27 (offer drift), and S29 (reconciliation break) verifying 0% unilateral LLM binding adjudication.

### CF23  -  Customer support (Post-Transaction | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Resolve pre- and post-purchase inquiries (order status, product guidance, policy clarification, troubleshooting, complaint escalation) efficiently and empathetically across web, mobile, voice, and messaging channels.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07, ACT-08
- **3. Existing Architecture:** Omnichannel CRM/ticketing platform, knowledge-base search, rule-based/LLM support chatbots, human agent escalation queues, and authenticated OMS read APIs.
- **4. Data Requirements:** Authenticated customer/order context, policy knowledge base, conversation transcripts, SLA escalation timers, accessibility/language preferences, and bounded tool permissions.
- **5. Transaction State Transitions:** INQUIRY_OPENED -> INTENT_AND_CONTEXT_RESOLVED -> (SELF_SERVICE_ANSWERED | BOUNDED_ACTION_PROPOSED | ESCALATED_TO_HUMAN) -> RESOLVED -> SATISFACTION_SURVEYED
- **6. Applicable Controls:** Mandatory AI disclosure (EU AI Act Art. 50), authenticated session verification before exposing PII/order data, deterministic tool-permission ceilings (no unapproved credits/refunds), and low-friction human-agent escape hatch.
- **7. Current Limitations:** Frustrating circular chatbot loops hiding human support ('doom loops'), poor multilingual/accessibility support, and hallucinated policy promises.
- **8. Operational Metrics:** First-contact resolution (FCR), escalation rate, average handle time (AHT), CSAT/NPS, hallucinated-policy incident rate.
- **9. Legal and Contractual Obligations:** EU AI Act Art. 50 transparency duty for conversational AI; Consumer Rights Directive effective communication means; GDPR access control over support transcripts; EAA accessible support channels.
- **10. Opportunities for Agentic AI:** High-value L1/L2 support automation: grounded multi-turn troubleshooting, multilingual accessibility, authenticated order-status lookup, and structured handoff of verified dossiers to human specialists.
- **11. New Risks Introduced by Agents:** Binding policy misrepresentation via LLM hallucination (e.g., promising non-existent refunds); social-engineering / prompt-injection extraction of cross-tenant customer records; trapping vulnerable consumers without human escalation.
- **12. Appropriate Autonomy Level:** L1 (Grounded Q&A) to L2 (Supervised Ticket/RMA Preparation)  -  any financially consequential concession requires deterministic policy bounds or human approval.
- **13. Proposed Migration Strategy:** Ground support agents strictly on versioned policy/OMS APIs with mandatory AI disclosure, instant human-escalation button, and deterministic permission sandboxing.
- **14. Evaluation Methodology:** Measure FCR, grounded policy accuracy, cross-tenant leakage resistance, human-escalation latency, and accessibility compliance.

### CF24  -  Subscription management (Post-Transaction | Recommended Ceiling: `L2`)

- **1. Business Purpose:** Manage recurring billing schedules, plan upgrades/downgrades, free-trial conversions, renewal notifications, dunning retries, and frictionless cancellations for subscriptions and standing deliveries.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-04, ACT-05, ACT-06, ACT-07
- **3. Existing Architecture:** Recurring billing engine, stored credential-on-file / Merchant-Initiated Transaction (MIT) vault (or UK VRP / UPI AutoPay mandate engine), webhook dunning scheduler, and customer portal.
- **4. Data Requirements:** Subscription ID, mandate/MIT agreement terms, billing cadence, price-cap & renewal-notice schedule, payment token/VRP reference, cancellation timestamp, and renewal audit log.
- **5. Transaction State Transitions:** TRIAL_OR_ACTIVE -> RENEWAL_NOTICE_SENT -> (CANCELLED_BY_USER | RENEWAL_CHARGE_INITIATED) -> (RENEWED | DUNNING_RETRY | SUSPENDED_OR_TERMINATED)
- **6. Applicable Controls:** Mandatory pre-renewal disclosure & easy-cancellation parity ('click-to-cancel'), deterministic cap checking against price increases, strict distinction between standing MITs and consumer-controlled AITs, and instant cancellation propagation.
- **7. Current Limitations:** Dark-pattern cancellation mazes ('roach motels'), unannounced price hikes on auto-renewing MITs, and unexpected trial-to-paid charges driving high dispute volumes.
- **8. Operational Metrics:** Monthly recurring revenue (MRR), involuntary churn (dunning recovery), voluntary churn, subscription dispute rate, renewal-notice compliance rate.
- **9. Legal and Contractual Obligations:** EU Consumer Rights Directive / national auto-renewal notice & easy-cancellation laws (e.g., German 'cancellation button'); UK DMCC Act subscription rules; US FTC Negative Option / ROSCA; card-scheme MIT & trial-notice rules.
- **10. Opportunities for Agentic AI:** High consumer value via L2/L3 consumer-agent subscription guardians: monitoring renewal notices, blocking renewals that breach price/preference caps (Scenario S26), comparing rival plans, and executing user-authorised cancellations.
- **11. New Risks Introduced by Agents:** Unintended recurring subscription enrolment via hidden checkout terms; autonomous agent renewing outside consumer's updated preferences or price caps (Scenario S26); confusion between merchant-controlled MIT and consumer-controlled DCM.
- **12. Appropriate Autonomy Level:** L2 (Mandatory Explicit Approval for New Recurring Commitments & Material Price Changes) / L3 (Bounded Cancellation or Within-Cap Renewal)  -  **deterministic billing & DCM cap engine enforces all recurring ceilings**.
- **13. Proposed Migration Strategy:** Require explicit `recurring_permitted` and `max_renewal_price` fields in DCM (default `false`); notify consumer-agents ahead of every renewal and enforce instant API cancellation.
- **14. Evaluation Methodology:** Verify Scenario S26 (out-of-preference subscription renewal blocked/escalated), default-deny recurring enrolment checks, and cancellation propagation latency.

### CF25  -  Loyalty (Post-Transaction | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Incentivise repeat purchasing and customer retention through deterministic points accrual, tier benefits, vouchers, cashback, and personalised member perks.
- **2. Participating Actors:** ACT-01, ACT-02, ACT-03, ACT-07
- **3. Existing Architecture:** Loyalty ledger microservice (points accounting), tier-calculation batch/stream jobs, coupon/redemption APIs integrated with cart/checkout, and mobile wallet loyalty passes.
- **4. Data Requirements:** Member ID, immutable points balance ledger, tier status, accrual/expiry rules, redemption caps, and consented behavioural history.
- **5. Transaction State Transitions:** ENROLLED -> POINTS_ACCRUED_PENDING -> VESTED_AVAILABLE -> (REDEEMED_AT_CHECKOUT | REVERSED_ON_RETURN | EXPIRED)
- **6. Applicable Controls:** Atomic points balance locking (preventing double-spend), automatic points clawback upon refund/return, GDPR consent for loyalty profiling, and transparent expiry notifications.
- **7. Current Limitations:** Fragmented merchant silos causing low redemption ('breakage'), privacy-invasive tracking tied to discounts, and opaque point-valuation changes.
- **8. Operational Metrics:** Repeat-purchase rate, member lifetime value (LTV), points redemption rate, loyalty fraud/abuse rate.
- **9. Legal and Contractual Obligations:** GDPR explicit consent for loyalty profiling (avoiding coerced 'pay-or-track' dark patterns); consumer contract law on unilateral loyalty-term devaluation; accounting deferred-revenue liability.
- **10. Opportunities for Agentic AI:** L1/L2 consumer-agent optimisation of net effective price (automatically factoring verified member points/vouchers into product comparison without leaking unnecessary profile data).
- **11. New Risks Introduced by Agents:** Loyalty-induced steering bias (agents over-weighting locked-in points over better external offers); automated points-farming/arbitrage; cross-merchant profile correlation eroding privacy.
- **12. Appropriate Autonomy Level:** L1 (Assistive Net-Price Comparison) / L2 (Supervised Points Redemption) with **deterministic points ledger enforcing atomic redemption and refund clawback**.
- **13. Proposed Migration Strategy:** Expose read-only loyalty-balance & effective-price calculation APIs behind privacy-minimal member tokens; require atomic points reservation during checkout.
- **14. Evaluation Methodology:** Verify atomic points-balance invariant, return clawback consistency, and absence of undisclosed loyalty-steering bias (M12).

### CF26  -  Regulatory compliance (Cross-Cutting | Recommended Ceiling: `L0`)

- **1. Business Purpose:** Enforce statutory, regulatory, and scheme-mandated rules across jurisdictions - including AML/CFT, sanctions, SCA, GDPR, consumer withdrawal rights, tax/VAT, AI Act disclosures, DORA resilience, and EAA accessibility.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-04, ACT-05, ACT-06, ACT-07, ACT-11
- **3. Existing Architecture:** Deterministic policy-as-code engines (e.g., OPA), sanctions/AML screening gateways, consent & retention management ledgers, regulatory reporting pipelines, and immutable compliance audit archives.
- **4. Data Requirements:** Jurisdiction applicability rules (buyer & merchant domicile), sanctions lists, consent/mandate audit logs, policy version IDs, retention schedules, and statutory incident reports.
- **5. Transaction State Transitions:** ACTION_PROPOSED -> JURISDICTION_AND_POLICY_EVALUATED -> (COMPLIANT_LOGGED | BLOCKED_NON_COMPLIANT | ESCALATED_COMPLIANCE_OFFICER) -> AUDITED_AND_RETAINED
- **6. Applicable Controls:** 100% deterministic policy evaluation (fail-closed on unavailable policy engine), immutable versioned audit logs, strict separation of legal requirements vs engineering defaults, and scheduled compliance verification tests.
- **7. Current Limitations:** Complex cross-border rule conflicts (Scenario S22), slow manual translation of legal updates into code, and fragmented compliance evidence across merchants and PSPs.
- **8. Operational Metrics:** Policy enforcement accuracy (target 100%), sanctions screening latency, audit-trail completeness (target 100%), regulatory incident reporting timeliness (DORA).
- **9. Legal and Contractual Obligations:** All 24 Section 9 regulatory topic areas (EU AI Act, PSD2/PSD3/PSR, GDPR, CRD, DMA/DSA, DORA, EAA, AMLR/sanctions, plus comparative UK/US/CA/AU/Africa/Asia statutes).
- **10. Opportunities for Agentic AI:** **None for autonomous enforcement**  -  LLMs may assist compliance teams with L1 regulatory document drafting/summarisation, but **mandatory legal controls MUST execute deterministically outside any LLM (Principle 5.2)**.
- **11. New Risks Introduced by Agents:** Cross-border purchases silently bypassing stricter consumer jurisdiction protections (S22); LLM hallucinating legal permissions; loss of auditability if decisions rely on non-reproducible model internals.
- **12. Appropriate Autonomy Level:** L0 (Strictly Deterministic Policy-as-Code Enforcement)  -  fail-closed architecture with explicit policy-version recording in every transaction evidence record.
- **13. Proposed Migration Strategy:** Encode Stage 03 regulatory-to-technical control matrices into versioned deterministic policy rules (OPA/Rego) with automated jurisdiction-specific regression tests (LAB-15).
- **14. Evaluation Methodology:** Verify 100% policy-enforcement pass rate, cross-border jurisdiction test (Scenario S22), fail-closed policy-engine outage test, and audit-trail completeness.

### CF27  -  Operational monitoring (Cross-Cutting | Recommended Ceiling: `L1`)

- **1. Business Purpose:** Continuously observe system health, transaction latency, payment success rates, policy/ledger integrity, model behaviour/drift, and security anomalies to maintain resilience and rapid incident recovery.
- **2. Participating Actors:** ACT-02, ACT-03, ACT-04, ACT-07, ACT-08, ACT-11
- **3. Existing Architecture:** OpenTelemetry instrumentation (CNCF Graduated 2026), Prometheus metrics, Grafana dashboards, distributed tracing, structured audit logs, synthetic probes, alerting rules, and SRE incident runbooks.
- **4. Data Requirements:** Distributed trace spans (agent, tool, LLM, mandate, policy, checkout, PSP, settlement, dispute), SLI/SLO time-series, model latency/cost/drift metrics, and security/anomaly events.
- **5. Transaction State Transitions:** NOMINAL_WITHIN_SLO -> DEGRADATION_OR_DRIFT_DETECTED -> ALERT_TRIGGERED -> (CIRCUIT_BREAKER_FAIL_CLOSED | INCIDENT_MITIGATED) -> POSTMORTEM_RECOVERED
- **6. Applicable Controls:** Deterministic SLI/SLO alerting, automated fail-closed circuit breakers (financial integrity overrides availability), PII-redacted telemetry pipelines, and rehearsed recovery drills.
- **7. Current Limitations:** Conventional APM stacks monitor HTTP latency/errors but lack visibility into LLM tool-call loops, semantic hallucination drift, approval-fatigue spikes, and cross-party mandate failures.
- **8. Operational Metrics:** Payment success SLI, policy enforcement SLI (100%), evidence completeness SLI, model availability/latency/cost, MTTR, drift detection lead time.
- **9. Legal and Contractual Obligations:** EU DORA ICT incident detection, classification, reporting & resilience testing (Reg. 2022/2554); GDPR security-of-processing & breach notification (Art. 32–34); ISO/IEC 42001 continuous monitoring.
- **10. Opportunities for Agentic AI:** L1 assistive incident correlation and runbook lookup for on-call SREs, paired with deterministic alerting, M08 behavioural anomaly detection, and hard-coded fail-closed circuit breakers.
- **11. New Risks Introduced by Agents:** Runaway agent loops causing DoS or runaway LLM token costs; silent upstream LLM drift degrading purchase accuracy or fairness (S15, S23); model-provider outages mid-checkout (S16).
- **12. Appropriate Autonomy Level:** L0 (Deterministic Telemetry, Alerts & Fail-Closed Circuit Breakers) / L1 (Assistive SRE Triage)  -  automated recovery must never bypass financial integrity checks.
- **13. Proposed Migration Strategy:** Extend OpenTelemetry across all agent/tool/LLM/mandate/payment spans, define Section 18 SLIs/SLOs, and validate graceful degradation and full recovery runbooks (S16, S30).
- **14. Evaluation Methodology:** Execute Scenario S16 (model outage graceful degradation), S24 (approval-fatigue spike alert), S29 (reconciliation alert), and S30 (full ecosystem recovery drill).

