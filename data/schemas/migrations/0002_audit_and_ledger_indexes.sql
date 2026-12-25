-- =============================================================================
-- Migration: 0002_audit_and_ledger_indexes.sql
-- Purpose: Operational, concurrency, reconciliation, and ADEF audit indexes
-- =============================================================================

CREATE INDEX idx_mandates_consumer_status ON commercial_mandates(consumer_id, status);
CREATE INDEX idx_mandates_agent_status ON commercial_mandates(agent_id, status);
CREATE INDEX idx_budget_res_mandate_status ON budget_reservations(mandate_id, status);
CREATE INDEX idx_offers_merchant_hash ON offers(merchant_id, offer_hash);
CREATE INDEX idx_orders_consumer_status ON orders(consumer_id, status);
CREATE INDEX idx_orders_merchant_status ON orders(merchant_id, status);
CREATE INDEX idx_payments_order_status ON payments(order_id, status);
CREATE INDEX idx_ledger_journal ON ledger_entries(journal_id);
CREATE INDEX idx_ledger_payment ON ledger_entries(payment_id);
CREATE INDEX idx_recon_status ON reconciliation_records(reconciliation_status);
CREATE INDEX idx_adef_order ON adef_transaction_evidence(order_id);
CREATE INDEX idx_disputes_type_outcome ON dispute_cases(dispute_type_id, decision_outcome);
CREATE INDEX idx_fraud_order ON fraud_events(order_id, decision);
CREATE INDEX idx_sec_inc_threat ON security_incidents(threat_id, severity);
CREATE INDEX idx_otel_trace ON operational_telemetry(trace_id, component_id);
