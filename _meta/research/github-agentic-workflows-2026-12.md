---
type: research
status: active
created: 2026-12-16
issue: ariaxhan/kernel-claude#306
---

# GitHub Agentic Workflows (gh aw) vs KERNEL's hand-built bot workflows

## Request

Issue #306: evaluate adopting GitHub Agentic Workflows (GA late Oct 2026) in place of the bespoke `claude.yml`, `maintenance.yml`, `research-scout.yml`, `self-improve.yml`. Done-when: map responsibilities, name migration cost, write a PROCEED/REVISE/RETHINK verdict here before any workflow file is touched, scope a separate contract if PROCEED. No workflow files changed by this doc.

## Sources

- First-party: GitHub changelog "GitHub Agentic Workflows generally available" (dated 2026-10-27 and 2026-10-28 on two URLs; GA date is 10-28 per the issue, treat +-1 day as unresolved): https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available
- First-party docs and FAQ: https://github.github.com/gh-aw/ and https://github.github.com/gh-aw/reference/faq/
- Repo: https://github.com/github/gh-aw
- Local: the four workflow YAMLs read 2026-12-16; issues #293-#296, #263-#265, #273 as cited in #306 (not re-fetched).
- Gap: `llms-full.txt` on the docs site still says "early development"; likely stale text, not relied on.

## What gh aw gives (verified from search summaries of the sources above)

- Markdown spec with YAML frontmatter; `gh aw compile` emits a `.lock.yml` Actions workflow. Frontmatter edits require recompiling.
- Agent job runs read-only by default, in a sandboxed container behind a network firewall.
- Writes (issue, comment, PR, label) happen only through "safe outputs": separate validated jobs with scoped permissions, plus a threat-detection job scanning proposed changes first.
- Engines include Claude Code, so the existing `CLAUDE_CODE_OAUTH_TOKEN` style auth path is plausible but must be confirmed against engine docs before migration.
- GA adds ARC self-hosted runner and Docker-in-Docker support.

## Responsibility map

| Workflow | Today | Fit | Reason |
|---|---|---|---|
| `maintenance.yml` | Agent with broad `contents/pull-requests/issues/actions: write` that only needs to read the repo and file one issue, then a bash step dispatches claude.yml | Strong | Read-only analysis plus one `create-issue` output. Removes write scope from the agent and the dispatch loop's reason to exist is re-checked below. |
| `research-scout.yml` | Same shape, up to 3 issues | Strong | Read-only plus `create-issue` (max 3) maps to safe-outputs limits. |
| `self-improve.yml` weekly-retrospective | Same shape, plus closing/commenting on issues after verification | Good | `create-issue`, `add-comment`, `close-issue` style outputs; closing needs the safe-output to be confirmed available and verified-evidence wording kept in the prompt. |
| `self-improve.yml` learn-from-merge | Agent pushes `learn/pr-N` branch and opens PR | Medium | Fits a create-pull-request safe output (human review kept), but triggers on `pull_request: closed`; confirm gh aw supports that trigger and fork-safety. |
| `claude.yml` | Implementer: needs real `contents: write`, pushes branches, opens PRs, responds to @claude comments, uses claude-code-action tag mode and sticky comments | Weak | Interactive tag-mode behaviour and direct commits to main (the append-system-prompt allows self-repair commits) are not what a read-only+safe-outputs model expresses. Its #293 fix (author_association gate, owner-only dispatch) is already in place and gh aw's role gating would only replicate it. |

## Contract and AgentDB semantics

The three scheduled workflows only read the checkout and use `sqlite3` read access to `agent.db`; none write AgentDB or contracts from CI. So no KERNEL contract/AgentDB-write semantics are lost for them. `claude.yml` is the only one that executes contract-bearing implementation work, and it is the one that should stay.

## Migration cost

- New tooling: `gh aw` CLI extension, run locally or in CI to recompile; `.lock.yml` becomes a generated artifact that needs a drift check (recompile and `git diff --exit-code`) in `tests/run-tests.sh` or `test.yml`, plus review of lock diffs.
- Pin policy: current workflows pin actions by SHA; compiled lock files must preserve that, verify the compiler pins its own actions.
- Runner image: gh aw targets `ubuntu-latest` by default and the repo uses `ubuntu-latest`; no custom image. ARC support is irrelevant here. Not tested in this repo.
- Loss of control: prompts move into Markdown specs; `${{ }}` interpolation (topic input in research-scout) must be re-expressed in the gh aw input syntax.
- Dispatch chain: today issues created by GITHUB_TOKEN do not trigger claude.yml, so each workflow dispatches it by hand (#294-#296 class). Safe-output issue creation is also performed by a Actions job, so the same suppression very likely applies; the dispatch step must be kept or replaced. Unverified; test on a throwaway branch before relying on it. This means the main historical bug class (dispatch wiring) is NOT removed by adoption.
- Risk: gh aw is months old at GA; spec churn and lock regeneration add a new failure source while 3 of KERNEL's workflows were recently fixed and are stable.

## Evidence on the claimed gap

#293 (broad write for any commenter) was a claude.yml bug; it is fixed and the fix lives in the one workflow gh aw fits worst. The three scheduled workflows still hold `contents: write, actions: write, id-token: write` at workflow level though they never need it: that is a real, cheap-to-fix over-grant today, with or without gh aw. #263-#265/#273 were simultaneous failures; the research does not show they came from permission scope, so gh aw is not shown to prevent them.

## Verdict: REVISE

Do not migrate wholesale. The premise (permission scope plus dispatch wiring are removed by gh aw) is half right: permission scope yes, dispatch wiring no.

1. Now, independent of gh aw: drop workflow-level write scopes on `maintenance.yml`, `research-scout.yml`, and the weekly-retrospective job to what they use (`issues: write`, `actions: write` for dispatch, `contents: read`), per job. Separate small contract.
2. Pilot: one tier-2 contract to port `maintenance.yml` only to a gh aw spec on a branch, answering: does Claude engine auth work with the existing secret, does safe-output issue creation trigger `claude` label events, can the lock drift check run in tests. Success gate: those three answered yes with a green run.
3. If the pilot passes, a second contract ports research-scout and weekly-retrospective. Keep `claude.yml` and learn-from-merge hand-written until gh aw supports tag-mode and a merged-PR trigger with parity.
4. Revisit RETHINK only if the pilot shows the dispatch suppression persists AND Claude engine auth needs a new secret.

Assumption: findings come from GitHub's published docs via search summaries, not from running `gh aw` here.
