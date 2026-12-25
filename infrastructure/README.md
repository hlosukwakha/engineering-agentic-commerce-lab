# Local Reference Infrastructure (Stage 07  -  ADR-002 & DEC-008)

Updated: `2026-12-24` (Session `0019`)

## Design Principle (Section 14.5)
Follows the **simplest viable local reference stack**:
- **PostgreSQL 16** (initialised directly from `data/schemas/canonical_ddl.sql`)
- **Redis 7** (synchronous revocation cache & idempotency)
- **Open Policy Agent (OPA)** serving `policies/commerce_policy.rego`
- **OpenTelemetry Collector + Prometheus** (`ADR-010`)
- **EAC TB-03 Enclave API** (`platform/shared/app.py`)

Distributed streaming brokers (`Kafka`/`Redpanda`) and `Kubernetes` are intentionally excluded from the default local stack (`ADR-002`).

## Running Locally
```bash
docker compose -f infrastructure/docker-compose.yml up --build
```

## Zero-Docker Offline CI Execution
All automated enclave tests (`tests/test_session_0019.py`) execute deterministically in-process against SQLite + `canonical_ddl.sql` + `DeterministicPolicyEngine` without requiring a running Docker daemon.
