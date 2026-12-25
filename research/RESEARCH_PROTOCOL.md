# Systematic and Scoping Literature Review Protocol

**Protocol Version:** `1.0.0`  
**Methodological Basis:** PRISMA 2020 (Preferred Reporting Items for Systematic Reviews and Meta-Analyses) and PRISMA-ScR (Extension for Scoping Reviews)  
**Session Initialised:** `0001` (Stage 00) | **Execution Sessions:** `0002`–`0005` (Stage 01)  

---

## 1. Objectives
1. Establish a reproducible, auditable evidence base spanning all 17 research domains required to answer the Central Research Question and `RQ01`–`RQ18`.
2. Distinguish empirically validated execution-level agentic commerce findings from conceptual claims, intention-only chatbot studies, and vendor marketing assertions.
3. Validate proposed original contributions (`ACRA`, `DCM`, `ACMM`, `ADEF`, `MCUM`, `ACSEE`) via formal Literature Gap Validation (`Section 6.5`).

## 2. Databases and Repositories (18 Mandatory Sources)
1. Google Scholar
2. ACM Digital Library
3. IEEE Xplore
4. SpringerLink
5. ScienceDirect
6. Wiley Online Library
7. SSRN
8. arXiv
9. PubMed (human factors, cognitive ergonomics, accessibility)
10. Crossref
11. OpenAlex
12. Semantic Scholar
13. Official Regulatory Repositories (EUR-Lex, UK Legislation, Federal Register/CFPB, MAS, RBI, etc.)
14. Central Bank Publications (ECB, BoE, BIS, Federal Reserve, RBI, MAS, CBK, CBN, SARB)
15. Standards Organisations (ISO, W3C, FIDO Alliance, EMVCo, IETF, GS1, OpenID Foundation)
16. Payment Network Technical Documentation (Visa, Mastercard, SEPA/EPC, Faster Payments, UPI, etc.)
17. Official Commerce Platform Documentation (OpenAI/ACP, Google/AP2/UCP, Shopify, Stripe, Adyen, etc.)
18. Relevant Open-Source Repositories (GitHub protocol specs, benchmarks, reference implementations)

## 3. Research Domains (17 Interconnected Streams)
- **D01:** Traditional electronic and mobile commerce
- **D02:** Consumer behaviour and behavioural economics
- **D03:** Human-computer interaction and human factors
- **D04:** Autonomous agents and multi-agent systems
- **D05:** Agentic AI in commerce
- **D06:** Payment systems and payment orchestration
- **D07:** Agent identity, delegation and authorisation
- **D08:** Security, fraud and adversarial AI
- **D09:** Commercial and consumer protection law
- **D10:** Privacy and data governance
- **D11:** Algorithmic fairness and market competition
- **D12:** Dispute resolution and evidence management
- **D13:** Operational resilience and observability
- **D14:** Agentic commerce economics
- **D15:** Accessibility and financial inclusion
- **D16:** Standards and protocol interoperability
- **D17:** Adoption and organisational transformation

## 4. Core Boolean Query Templates (To Be Refined & Logged per Database in `SEARCH_LOG.csv`)
- **Q-CORE (Agentic Commerce & Delegation):** `("agentic commerce" OR "AI shopping agent" OR ("autonomous agent" AND ("e-commerce" OR "mobile commerce" OR checkout OR payment))) AND (delegat* OR mandate OR authori* OR oversight OR "human control")`
- **Q-PAY (Agentic Payments & Protocols):** `("agentic payment" OR "Agent Payments Protocol" OR "Agentic Commerce Protocol" OR "Universal Commerce Protocol" OR "machine payments" OR x402 OR "delegated payment" OR "tokeni*ation") AND (commerce OR checkout OR settlement OR SCA OR dispute)`
- **Q-SEC (Security & Adversarial Commerce Agents):** `("prompt injection" OR "tool hijacking" OR impersonation OR fraud OR adversarial) AND ("shopping agent" OR "commerce agent" OR "payment agent" OR "LLM agent")`
- **Q-HF (Human Factors, Calibration & Accessibility):** `("trust calibration" OR "automation bias" OR "approval fatigue" OR "perceived control" OR reactance OR accessibility) AND ("shopping assistant" OR "AI agent" OR "e-commerce" OR delegation)`
- **Q-LAW (Law, Attribution, Privacy & Disputes):** `("electronic agent" OR "autonomous agent" OR "AI agent") AND ("contract formation" OR "unauthorised payment" OR liability OR attribution OR chargeback OR dispute OR GDPR OR PSD2 OR PSD3 OR "AI Act")`
- **Q-ECON (Economics, Fairness & Competition):** `("shopping agent" OR "agentic commerce" OR "algorithmic buyer") AND (pricing OR competition OR visibility OR "sponsored" OR fairness OR "market concentration" OR welfare)`

## 5. Source Quality Classification Hierarchy (13 Tiers)
Every source recorded in `SOURCE_REGISTER.csv` must be assigned exactly one primary tier:
1. `PEER_REVIEWED_ACADEMIC`
2. `SYSTEMATIC_REVIEW_META_ANALYSIS`
3. `ACADEMIC_PREPRINT`
4. `PRIMARY_LEGISLATION`
5. `CASE_LAW_REGULATORY_DECISION`
6. `REGULATORY_GUIDANCE`
7. `FORMAL_STANDARD`
8. `DRAFT_STANDARD`
9. `INDUSTRY_SPECIFICATION`
10. `INDUSTRY_RESEARCH`
11. `VENDOR_DOCUMENTATION`
12. `MARKETING_MATERIAL` *(Never treated as independently established empirical evidence)*
13. `EXPERT_COMMENTARY`

## 6. Inclusion, Exclusion, Deduplication & Screening Procedure
- **Time Window:** Primary focus 2015–2026 for AI/agentic commerce and modern payments; seminal foundational works (e.g., search economics, automation trust, contract law) retained without date cutoff.
- **Languages:** English primary; official non-English legislation/guidance included where authoritative translation or verified primary summary exists.
- **Inclusion Criteria:** (I1) Directly addresses one or more of D01–D17 and RQ01–RQ18; (I2) Reports primary empirical evidence, formal mathematical model, authoritative legal/regulatory text, formal/industry technical specification, or systematic synthesis; (I3) Provides verifiable provenance (author/issuer, date, identifier/URL).
- **Exclusion Criteria:** (E1) Purely promotional marketing without technical specification or empirical data (if tracked for market context, tagged `MARKETING_MATERIAL` and excluded from empirical claims); (E2) Non-commercial agent studies lacking transferable security, delegation, human-factors, or economic relevance; (E3) Duplicate records (deduplicated deterministically via DOI -> normalised title+first-author+year).
- **Two-Stage Screening:** Stage A (Title/Abstract screening  -  liberal inclusion to prevent terminology omissions across fields); Stage B (Full-text eligibility and quality appraisal). All decisions logged in `SCREENING_REGISTER.csv`.
- **Access Limitations:** Where full text is paywalled or unavailable, log `ACCESS_LIMITED` in `SOURCE_REGISTER.csv` and strictly restrict claims to verified accessible abstracts/excerpts.

## 7. Literature Gap Validation Protocol (Section 6.5)
For each proposed contribution (`ACRA`, `DCM`, `ACMM`, `ADEF`, `MCUM`, `ACSEE`), Stage 01 must complete an explicit entry in `LITERATURE_GAP_MATRIX.md` documenting: existing coverage, competing frameworks, methodological limitations, terminology vs genuine gap test, contribution type (`NOVEL`, `INCREMENTAL`, `INTEGRATIVE`, `REPLICATION`, or `EDUCATIONAL`), research methods, measurable outcomes, and threats to validity.

## 8. Seed Corpus Pre-Loaded from Project Notebook (Session 0001)
Five documents already present in the open project notebook have been seeded into `SOURCE_REGISTER.csv` and `references/references.bib` (`SRC-NB-001` to `SRC-NB-005`) as initial scoping inputs. Missing bibliographic metadata (e.g., author/venue for `SRC-NB-002` excerpt) is flagged `PENDING_METADATA_VERIFICATION` for Session 0002.
