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

The automation jobs use the provider's pinned `base-action` entry point, which
runs prompts on direct main pushes, schedules and manual dispatch. The parent
GitHub integration rejects `push`; merged-PR learning keeps that integration.
Each automation job runs its full existing task when its YAML changes on main,
using the exact GitHub SHA. Schedules remain enabled. Self-Improvement Loop also
supports manual dispatch of the weekly retrospective.

The jobs expose only their existing repository token to `gh`, with explicit
read/research and command tool permissions. The token's scope stays controlled by
the workflow's existing permissions. GitHub's built-in token does not start other
workflows when it creates an issue; the repository runner can intake those issues.
The base action retains the provider's error checks, including `is_error:true`.
Verify the Claude step and scanner conclusions at the pushed commit. No checks
are suppressed or made optional by this recovery.
