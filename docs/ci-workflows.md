# Automation workflow ownership and authentication

Owner: Nexus Office chat for Self-Improvement Loop, Research Scout and Maintenance
(ariaxhan/kernel-claude#273).

All three use `CLAUDE_CODE_OAUTH_TOKEN`. The failures before model usage
(`is_error:true`, zero cost, empty `modelUsage`) shared the old repository secret,
last updated 2026-03-23. On 2026-12-04 the runner's existing personal
`claude-setup-token` passed an authenticated Claude canary and replaced that secret.
The normal `claude auth status` checks the login, not this separate setup-token.

The personal runner reads the setup-token from macOS Keychain service
`claude-setup-token`, account `personal` (see nexus-office `runner/accounts.py`).
Use that existing credential path for rotation. Never print the value, put it in
command arguments or commit it. Pass it to `gh secret set CLAUDE_CODE_OAUTH_TOKEN
-R ariaxhan/kernel-claude` through stdin. If the setup-token itself fails, renew
through `claude setup-token` before replacing the repository secret.

Each workflow runs its full existing task when its YAML changes on main.
Schedules remain enabled; merged-PR learning retains its original condition.
Self-Improvement Loop also supports manual dispatch of the weekly retrospective.
Verify the job conclusions at the pushed commit, including the Claude execution
step. A skipped event-specific job does not verify that job's alternate path.
No checks are suppressed or made optional by this recovery.
