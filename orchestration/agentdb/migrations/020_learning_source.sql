-- Migration 020: learnings.source provenance (nullable, additive).
-- Values: internal | issue:<url> | pr:<url> | web:<url>. NULL = pre-migration row,
-- recalled exactly as before. `agentdb learn --source` defaults to 'internal'.
-- Recall shows a [source: ...] suffix for any non-internal source. Display only:
-- no trust scoring, no blocking. Column is added idempotently (PRAGMA-gated) by
-- cmd_preflight and `agentdb learn`, like 008/009; schema.sql covers fresh DBs.
INSERT OR IGNORE INTO _migrations (name) VALUES ('020_learning_source');
