# CH45 scenario evaluation chaos recovery: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 45.4 Companion Laboratory Walkthrough: `LAB-22`

```bash
python labs/LAB-22/run_lab.py
```

## Example 2

**Book section:** 45.8.2 Normative Incident Runbook Reference (`observability/INCIDENT_RUNBOOKS.md`)

```markdown
# Operational Incident Runbooks (Stage 07 — ACRA-C15 / EU DORA)

**Programme:** Engineering Agentic Commerce (`EAC-2026`) | **Updated:** `2026-12-24` (Session `0021`)  
**Governing Invariant (`Principle 5.4`, `H-ETH-08`):** During any incident where safety/financial integrity conflicts with availability, services **MUST fail closed**.

---

## Runbook 1 — Foundation Model Provider Outage or Severe Drift (`S16`, `THR-19`)
1. **Detection:** `eac_m13_model_failovers_total` spikes or `ACRA-C04` health/drift probe marks primary adapter unhealthy.
2. **Automated Response:** `M13` routes traffic to secondary resident adapter (`REG-23` preserved). If all resident adapters fail, `ACRA-C02` degrades gracefully to `L0_HUMAN_DIRECT_CHECKOUT` (zero half-baked autonomous commits).
3. **Human SRE Action:** Verify `M13` vendor HHI, quarantine drifting snapshot, confirm zero failed-open calls, and log `DORA` ICT third-party incident timeline.

## Runbook 2 — Mass / Emergency Mandate Revocation or Compromised Agent (`S13`, `S17`)
1. **Detection:** `eac_m08_anomaly_suspensions_total` spike or principal/security emergency kill-switch trigger.
2. **Automated Response:** `ACRA-C06` writes `REVOKED`/`SUSPENDED` synchronously to PostgreSQL + Redis, releases all uncommitted `RESERVED` budget locks, and fails closed on every in-flight proposal.
3. **Human SRE & Support Action:** For payments transmitted milliseconds before revocation, execute card void (`CF13`) or compensating refund (`CF21`), seal causal timestamps in `ADEF`, and notify affected principals.

## Runbook 3 — Merchant–PSP Settlement Reconciliation Break (`S29`, `CF15`)
1. **Detection:** `eac_s29_reconciliation_variance_minor != 0` or `reconciliation_records.status == DISCREPANCY_OPEN`.
2. **Automated Response:** Freeze automated merchant payout release for affected orders; open reconciliation exception ticket.
3. **Human Finance Action:** Compare `camt.054` PSP statement vs OMS `expected_settlement_minor` and `ledger_entries`; post dual-control authorised compensating adjustment; confirm `verify_ledger_conservation().balanced == True`.

## Runbook 4 — Full Ecosystem Incident & Recovery Drill (`S30`, `LAB-22`)
1. **Trigger:** Any breach of `SLO-FIN-01` (unauthorised commit), `SLO-FIN-02` (ledger imbalance), or `SLO-EVID-01` (`ADEF` hash-chain break).
2. **Containment:** Activate global HIC pause suspending all `L3`/`L4` autonomous mandates while keeping read-only order status, kill-switch, and human-adjudicated dispute intake operational.
3. **Recovery Verification:** Restore deterministic store, execute `verify_ledger_conservation()` (`0` imbalance, `0` FK errors) and `verify_adef_hash_chain()` (`chain_valid == True`), run regression suite `python scripts/project.py verify`, and obtain dual SRE + Compliance sign-off before re-enabling `L3`/`L4`.
```
