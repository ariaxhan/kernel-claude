-- Provider-reported cumulative snapshots, not price estimates. NULL means unknown.
CREATE TABLE IF NOT EXISTS cost_tracking (
 session_id TEXT NOT NULL,
 agent_id TEXT NOT NULL,
 scope TEXT NOT NULL CHECK(scope IN ('session','agent')),
 run_id TEXT,
 lane_id TEXT,
 source TEXT NOT NULL,
 cost_usd REAL CHECK(cost_usd >= 0),
 tokens_in INTEGER CHECK(tokens_in >= 0),
 tokens_out INTEGER CHECK(tokens_out >= 0),
 max_budget_usd REAL CHECK(max_budget_usd >= 0),
 updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%fZ','now')),
 PRIMARY KEY(session_id,agent_id,scope)
);
CREATE INDEX IF NOT EXISTS idx_cost_tracking_run ON cost_tracking(run_id);
INSERT OR IGNORE INTO _migrations(name) VALUES ('018_cost_tracking');
