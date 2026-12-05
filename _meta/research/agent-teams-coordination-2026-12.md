---
type: research
status: active
created: 2026-12-04
issue: ariaxhan/kernel-claude#276
---

# Agent Teams vs AgentDB-contract coordination: failure-mode map

## Request

Actual request (issue #276 title, verbatim): "Research: does native Agent Teams messaging reduce KERNEL's #1 coordination-failure class?" Done-when items, verbatim: "`_meta/research/` doc exists comparing AgentDB-contract coordination vs native Agent Teams messaging against KERNEL's own actual logged coordination-failure patterns (not generic feature comparison)"; "Doc states a clear PROCEED/REVISE/RETHINK-style recommendation with the evidence behind it"; "No production code changed by this issue".

Interpretation: score Agent Teams against the specific coordination failures KERNEL has logged, at 2-4 lanes, and give a tearitapart-shaped verdict. Assumption: the issue's "spawn deep-diver" is a suggested mechanism; evidence was gathered inline (local DBs plus one first-party doc fetch), since the corpus was small.

## Sources (first-party unless marked)

- S1 `_meta/research/comprehensive-benchmark-2026-04.md` "Failure Taxonomy (H093 benchmark)": Coordination 14 learnings, 95 hits, 52.5% impact share.
- S2 `_meta/research/coordination-failure-research-2026-04.md`: named top failures "worktree scope creep, parallel bug duplication, agent false claims".
- S3 `_meta/agentdb/agent.db`, `context` table, read 2026-12-04: 24 verdicts; `content like '%coordination%'` = 0. Fails are reviewer/validator/scanner code findings.
- S4 global AgentDB (`agentdb recall ... --global`, 2026-12-04): LRN-057 7-way conflicts on 10 files (agents independently fixed the same Unit 0 content); Urban Atlas 2026-07-11 "34 branches/42 worktrees/949 commits/zero integrations"; lane ran `git stash` on a shared tree; subagent committed despite no-commit contract (urban-atlas 0ba9e19); recon subagent falsely claimed merged work was "stranded" (matra, 7ddba5f).
- S5 `_meta/reports/adversary-agentdb-migration-drift.md`: coordination scope check PASS.
- S6 code.claude.com/docs/en/agent-teams, fetched 2026-12-04 (vendor docs, first-party for the product).
- Not read this attempt: the alexop.dev, fastero.com and arxiv sources the issue cites. Issue claims about them are unverified here.

## Observation: what KERNEL has actually logged

- Formal AgentDB verdicts never recorded a coordination FAIL (S3). The adversary's coordination phase has not produced a logged failure in this repo's DB.
- The coordination evidence lives in learnings (S1, S4), not verdicts. Five distinct classes:

| # | Failure (source) | Root cause |
|---|---|---|
| F1 | Parallel bug duplication, 7-way conflicts (S4 LRN-057) | lanes forked from a dirty tree; each saw the same gap |
| F2 | Branch explosion, zero merges (S4 Urban Atlas) | no merge authority, worktree-per-agent reflex |
| F3 | Shared-tree destruction, `git stash` (S4) | lane ignorant of other writers on the tree |
| F4 | Contract breach, commit despite no-commit (S4) | repo auto-commit hook, not agent intent |
| F5 | False completion/existence claims (S2, S4 matra) | summary trusted without file read |

## Map: would Agent Teams have caught it?

Agent Teams mechanics per S6: shared task list with file-locked *claiming*, per-agent JSON mailbox, `TaskCreated`/`TaskCompleted`/`TeammateIdle` hooks. S6 also says: "Two teammates editing the same file leads to overwrites" (no edit locking), and "In non-interactive mode with the `-p` flag, including Agent SDK sessions, Claude doesn't spawn teammates".

| # | Plausibly prevented? | Why |
|---|---|---|
| F1 | Partial | a teammate could broadcast "fixing Unit 0" before editing. Only if prompted to; nothing forces it. Root cause (dirty fork) untouched. |
| F2 | No | teams do not merge; branch/worktree policy is orthogonal. |
| F3 | Weak | a message could warn, but S6 confirms no file-level protection. |
| F4 | No | hook-driven commit happens below the messaging layer. |
| F5 | Partial | `TaskCompleted` hook (exit 2) can gate completion on a check. KERNEL already gets this with the adversary claim-read; a hook is the I0.15-correct form either way. |

Inference: of five logged classes, zero are fully prevented; three are root-caused in tree/branch hygiene that messaging does not touch.

## Fit and cost at 2-4 lanes

- Runtime fit (S6): KERNEL lanes run headless (runner, `codex exec`, `claude -p`); teams do not spawn there. Claude-only; Codex/Gemini lanes cannot join. Experimental: no resume of in-process teammates, task status lag, one team per session.
- Side effect (S6): when enabled, any *named* subagent becomes a teammate. Enabling ambiently would silently change ordinary KERNEL delegation.
- Token cost (S6): "Token costs scale linearly"; teammate cache defaults to 5 minutes. S2 (DeepMind) puts coordination overhead at 58-515% and saturation at 3-4 agents. At 2-4 file-disjoint lanes, mailbox traffic buys little.
- Cheaper existing primitive (S6): named subagents can already `SendMessage` each other without teams.

## Verdict: REVISE

Do not adopt Agent Teams in KERNEL now. The premise is partly right (coordination is the dominant class, S1) but the target is wrong: KERNEL's logged failures are tree/branch/claim hygiene, not missing inter-lane chatter, and the primitive cannot run in KERNEL's headless, cross-harness lanes.

Revised direction (ranked, none in scope here):
1. Pre-dispatch overlap gate: refuse to fork lanes from a dirty tree; analyzer pass listing shared files to serialize (addresses F1, F2; already a reinforced pattern in S4).
2. Lane prompts carry "never git stash/reset/clean" and verified commit-suppression (F3, F4).
3. Claim-read stays in adversary; consider a completion hook (F5).
4. Revisit Agent Teams only when (a) it leaves experimental status and supports headless spawn, and (b) a logged coordination FAIL shows a lane would have changed course on a peer message.

Evidence that would flip this to PROCEED: a recorded verdict where two concurrent interactive Claude lanes duplicated work that an announcement message would have avoided, with dirty-tree forking ruled out.

No follow-up issue filed: verdict is not PROCEED.
