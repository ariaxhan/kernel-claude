# Cost observability

Decision for [#281](https://github.com/ariaxhan/kernel-claude/issues/281): **both**.
Recommend INSTALL for real-time visibility through
[Burnline](https://github.com/Tongas/burnline); BUILD the small AgentDB ledger
specified in [#94](https://github.com/ariaxhan/kernel-claude/issues/94).

Burnline already consumes Claude Code's `cost.total_cost_usd` statusLine field,
persists session/project/month totals, and shows budget pacing. Rebuilding that
would duplicate its UI and accounting. Its README distinguishes actual API spend
from subscription API-equivalent cost. Follow its installation instructions;
KERNEL does not install it or replace an existing status line automatically.
Reviewed upstream README at `91f2ccb5a816c828a6f0b16e874c4f68822b81ec`.

Only KERNEL knows run, agent, and lane identity. Its ledger records cumulative
provider-reported USD and optional tokens at `agentdb write-end`, without polling
or maintaining another model pricing table. It does not claim token counts imply
an invoice. Keep API-equivalent and actual-billing sources distinguishable.

## Recording and reading

Run the checkout's `orchestration/agentdb/agentdb` for development, or the installed
`agentdb` after updating the plugin. Existing databases migrate on first cost use.
The write-end `cost` field accepts one observation or a list for distinct agents.
Copy values from the provider's completed result or captured statusLine payload;
include its durable receipt locator in `source`. Never invent missing amounts.

```bash
agentdb write-end '{"did":"lane completed","cost":{"session_id":"provider-session-id","agent_id":"surgeon","scope":"agent","run_id":"forge-run-id","lane_id":"implementation","source":"provider-result.json:total_cost_usd (API-equivalent)","cost_usd":1.25,"tokens_in":20,"tokens_out":5,"max_budget_usd":10}}'
agentdb cost --days 7 --json
agentdb metrics 7
```

The example amount is illustrative. Use `null` for unavailable USD or tokens.
`scope: "session"` describes a provider total that already includes children;
`scope: "agent"` describes one agent. Session totals supersede their child rows
in the combined cost; the separate agent/lane breakdown is not additive.
Repeated observations replace the same `(session_id, agent_id, scope)` snapshot.
Use a distinct provider session or agent ID for each independently billed run.
`max_budget_usd` marks an exceeded budget when reading a snapshot; it does not
stop a provider call. Reports use the snapshot's recording time window.

There is no SessionEnd cost feed in the current hook configuration. Claude Code
hooks do not receive the statusLine cost field. A workflow that owns a completed
provider result must pass that result's accounting into write-end. Codex and
Gemini callers use the same explicit boundary when their provider exposes USD;
otherwise record unknown cost and available token counts.

`agentdb cost` reports the ledger; `agentdb metrics` (the command run by
`/kernel:metrics` and `$kernel:metrics`) includes recorded cost and coverage.
These are checkpoint observations, not a live meter or a hard spending gate.
The pre-flight `max_budget_usd` contract requirement still applies.

## Verification receipt

The acceptance run replays an existing real completed Claude session through
write-end, rather than launching a paid session solely to generate a number:

- [Maintenance run 47462636794, job 145491644631](https://github.com/ariaxhan/kernel-claude/actions/runs/47462636794/job/145491644631).
- Session `5691eb62-359e-4aba-ae37-6536fb2b2812`, result `success`, `is_error: false`.
- Provider `total_cost_usd`: `0.8056129999999999`; tokens unavailable in that result.
- Fresh log fetched during this attempt; SHA-256
  `600fd27f302c8e63316173e0e4721daff478459911b7c0561f11ee544b19a983`.

This is a historical provider accounting observation recorded now, not this
implementation session's cost or proof of invoice billing. Replaying the same
session/agent observation updates it without adding its cumulative cost twice.

Running the metrics skill's command against the actual project database produced:

```text
## Cost
  Provider-reported cost: $0.805613 | Unknown cost rows: 0 | Snapshots: 1
```

Database backup before the acceptance write: `/tmp/kernel-281-agentdb-before.sqlite`.
The additive table leaves existing data intact. To roll back only cost accounting,
back up the database, drop `cost_tracking`, and remove the `018_cost_tracking`
entry from `_migrations`; reverting code alone preserves the recorded observations.
Regression command: `python3 tests/test_agentdb_cost.py`, also wired into
`bash tests/run-tests.sh agentdb`.
Local-model shadow enqueued before product edits: `3f8a94fd9c33152df736`.

Validation: full repository suite **46 passed, 0 failed**; independent CLI review
APPROVE; deterministic review **0 findings** after complexity simplification.
Security scanner executables were unavailable and are not claimed as checked.
The private local-model comparison remained queued at final inspection and was
left ungraded; no local-model output was applied.
