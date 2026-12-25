# appendix F reproducibility and companion repo guide: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** F.1 Offline Verification Commands

```bash
# 1. Validate repository structure, schemas, DAGs, and cross-references
python scripts/project.py validate

# 2. Execute all 24 reader laboratories (LAB-01..LAB-24)
python labs/run_all_labs.py

# 3. Execute all 30 end-to-end scenarios (S01..S30)
python scenarios/run_all_30_scenarios.py

# 4. Run full automated verification & property-based test suite
python scripts/project.py verify

# 5. Boot optional local Docker Compose stack (PostgreSQL 16, Redis 7, OPA, Enclave API, OTel, Prometheus)
docker compose -f infrastructure/docker-compose.yml up --build
```
