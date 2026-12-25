# Model M22 Disposition  -  Consolidated into M04 and M08 (`DEC-017`)

- **Original Provisional Title:** `M22`  -  Agent reputation and provenance scoring
- **Formal Disposition (`DEC-017`, Stage 01 Gate `G01`):** **`CONSOLIDATED_INTO_M04_M08`**
- **Rationale:** Maintaining a separate standalone model `M22` duplicates cryptographic agent identity/revocation checks already enforced deterministically in **`M04` (`ACRA-C05`/`ACRA-C06`)** and session-level behavioural anomaly/incident scoring implemented in **`M08` (`ACRA-C08`)**. Consolidating `M22` eliminates overlapping maintenance overhead while preserving 100% coverage of `RQ05` and `RQ14` across the **23 active models** (`M01`–`M21`, `M23`, `M24`).
- **Traceability:** See `models/M04/MODEL_BRIEF.md`, `models/M08/MODEL_BRIEF.md`, and `governance/DECISION_REGISTER.md` (`DEC-017`).
