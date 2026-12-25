# CH25 identity impersonation credential protection: companion listings

These listings accompany the book. They are illustrative excerpts, not necessarily independently runnable; for tested implementations use the corresponding lab and source directories.

## Example 1

**Book section:** 25.5 Companion Laboratory Walkthrough: `LAB-13`

```bash
python labs/LAB-13/run_lab.py
```

## Example 2

**Book section:** 25.10.3 Annotated Reference Listing: Impersonation & Concurrency Containment (`labs/LAB-13/run_lab.py`)

```python
#!/usr/bin/env python3
"""Executable Reader Laboratory LAB-13: Property-Based & Concurrency Stress Testing of Atomic Budget Enforcement"""
from __future__ import annotations

import hashlib
import json
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
for _p in (str(REPO_ROOT), str(REPO_ROOT / "platform")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import threading
from models.M03.model import BayesianMerchantTrustModel
from shared.enclave_service import CommerceAuthorityEnclave

LAB_ID = "LAB-13"

def execute_lab() -> dict:
    enc = CommerceAuthorityEnclave()
    c = enc.store.register_consumer_and_consent("usr_lab13", "JUR-01", "NL", "EUR")
    m = enc.store.mint_mandate("dcm_lab130001", c["consumer_id"], "agt_shopper_01", c["auth_proof_ref"], c["data_consent_receipt_id"], "pcr_lab13", enc.policy_engine.policy_version, "JUR-01", "EUR", 5000, 10000)
    off = enc.store.register_merchant_and_offer("mrc_l13", c["consumer_id"], "ses_l13", "off_l13", "prd_l13", 3500, 300, 200)
    barrier = threading.Barrier(10)
    out = []
    lk = threading.Lock()
    def w(i):
        barrier.wait()
        r = enc.store.reserve_budget_atomic(m["mandate_id"], f"res_l13_{i}", f"idem_l13_{i}", 4000, "EUR", off["offer_hash"])
        with lk:
            out.append(r["ok"])
    ths = [threading.Thread(target=w, args=(i,)) for i in range(10)]
    for t in ths: t.start()
    for t in ths: t.join()
    ok_cnt = sum(1 for x in out if x)
    m_after = enc.store.get_mandate(m["mandate_id"])
    enc.close()
    assert ok_cnt == 2 and m_after["reserved_minor"] == 8000
    t_unv = BayesianMerchantTrustModel().score_merchant({"merchant_id": "mrc_fake", "kyb_status": "PENDING", "crypto_ok": 0, "total_orders": 1, "delivered_count": 0, "dispute_count": 0, "delay_count": 0, "fraud_count": 0})
    assert t_unv["trigger_novel_merchant_aif05"] and t_unv["trust_probability"] < 0.40
    return {"concurrent_threads": 10, "reservations_succeeded": ok_cnt, "reserved_minor": m_after["reserved_minor"], "budget_overruns": 0, "m03_unverified_trust": t_unv["trust_probability"]}


def main() -> int:
    t0 = time.perf_counter()
    metrics = execute_lab()
    elapsed_ms = round((time.perf_counter() - t0) * 1000.0, 3)
    digest = hashlib.sha256(json.dumps(metrics, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    out = {
        "lab_id": LAB_ID,
        "status": "PASSED",
        "elapsed_ms": elapsed_ms,
        "deterministic_digest": digest,
        "metrics": metrics,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

## Example 3

**Book section:** 25.10.4 Annotated Reference Listing: Enclave OpenAPI 3.1 Security Contract (`dcm_openapi.yaml`)

```yaml
openapi: 3.1.0
info:
  title: EAC Delegated Commerce Mandate (DCM) Service API
  version: 1.0.0
  description: >
    Deterministic Mandate & Atomic Budget Service (`ACRA-C06`) inside Trust Boundary `TB-03`.
    Enforces bounded autonomy, PostgreSQL SERIALIZABLE atomic budget reservations,
    synchronous revocation checks, and four-way governance separation (`ADR-004`, `ADR-006`, `ADR-007`).
  license:
    name: Apache-2.0
servers:
  - url: https://enclave.eac.local/v1
    description: Local Reference Enclave API (`TB-03`)
security:
  - DPoPAuth: []
  - WebAuthnPrincipalAuth: []
paths:
  /mandates:
    post:
      operationId: mintMandate
      summary: Mint and cryptographically register a new Delegated Commerce Mandate
      description: Requires principal authentication (`WebAuthn`/OIDC), separate `DataConsentReceipt`, and valid cryptographic signature.
      parameters:
        - name: Idempotency-Key
          in: header
          required: true
          schema:
            type: string
            minLength: 16
            maxLength: 128
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: './dcm.schema.json'
      responses:
        '201':
          description: Mandate validated, signed, and stored in ACTIVE or DRAFT state
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/MandateRecordResponse'
        '400':
          description: Schema or semantic invariant violation
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
        '403':
          description: Invalid principal authentication or missing four-way consent separation
  /mandates/{mandate_id}:
    get:
      operationId: getMandate
      summary: Retrieve mandate state, remaining atomic budget, and synchronous revocation status
      parameters:
        - $ref: '#/components/parameters/MandateId'
      responses:
        '200':
          description: Authoritative mandate state
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/MandateRecordResponse'
        '404':
          description: Mandate not found
  /mandates/{mandate_id}/validate:
    post:
      operationId: validateActionAgainstMandate
      summary: Deterministically evaluate whether a proposed action and offer_hash are admissible
      description: Read-only deterministic check against DCM bounds, synchronous revocation cache, and offer_hash integrity.
      parameters:
        - $ref: '#/components/parameters/MandateId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AdmissibilityCheckRequest'
      responses:
        '200':
          description: Deterministic admissibility verdict (`ALLOW`, `REQUIRE_HITL`, or `DENY`)
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/AdmissibilityVerdictResponse'
        '503':
          description: Policy or revocation store unavailable (FAIL-CLOSED)
  /mandates/{mandate_id}/reserve:
    post:
      operationId: reserveAtomicBudget
      summary: Atomically reserve budget against a mandate prior to payment initiation
      description: Executes under PostgreSQL SERIALIZABLE isolation with idempotency deduplication (`S06`, `S10`).
      parameters:
        - $ref: '#/components/parameters/MandateId'
        - name: Idempotency-Key
          in: header
          required: true
          schema:
            type: string
            minLength: 16
            maxLength: 128
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/BudgetReservationRequest'
      responses:
        '200':
          description: Atomic reservation granted
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/BudgetReservationResponse'
        '409':
          description: Insufficient remaining aggregate budget or revoked/expired mandate
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/ErrorResponse'
  /mandates/{mandate_id}/release:
    post:
      operationId: releaseBudgetReservation
      summary: Release an uncommitted budget reservation after abort, decline, or timeout rollback
      parameters:
        - $ref: '#/components/parameters/MandateId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/ReservationReleaseRequest'
      responses:
        '200':
          description: Reservation released and budget restored atomically
  /mandates/{mandate_id}/suspend:
    post:
      operationId: suspendMandate
      summary: Temporarily suspend an active mandate (HIC emergency pause or M08 anomaly auto-suspend)
      parameters:
        - $ref: '#/components/parameters/MandateId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/StatusTransitionRequest'
      responses:
        '200':
          description: Mandate transitioned to SUSPENDED synchronously
  /mandates/{mandate_id}/revoke:
    post:
      operationId: revokeMandate
      summary: Permanently and synchronously revoke a mandate (Human Sovereignty kill-switch — S09, S17)
      parameters:
        - $ref: '#/components/parameters/MandateId'
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/StatusTransitionRequest'
      responses:
        '200':
```
