# Issue 284 dispatch and implementation verification

Verified on 2026-12-11 against ariaxhan/kernel-claude.

## Reconciliation

Prior attempts treated closed parent issues and an existing PR as reasons to skip
the explicitly required dispatches. That left the first acceptance item unmet.
No checkpoint manifest exists in this checkout or in the previous attempt's
artifacts. The previous agent.log records no edits or dispatches.

The trigger fix is on main at
[`623fa82`](https://github.com/ariaxhan/kernel-claude/commit/623fa822a7410ece8485f2baf35a88ac74a4c4ec),
and issue #283 is closed. The workflow has the required string input `issue`.

## Direct dispatches

Executed `gh workflow run claude.yml --repo ariaxhan/kernel-claude -f issue=N`
once for each required issue. Consumed all four watch commands to terminal exit
and independently read run and job conclusions through GitHub. Each run's log
contains `prompt: Implement issue #N in ariaxhan/kernel-claude` with the matching
number. All ran at main SHA `b5d5d864795d0bf4b1b8a798e4d07057d9ef0a2d`.

| Issue | Run | Run conclusion | claude job conclusion |
| --- | --- | --- | --- |
| 274 | [48763175010](https://github.com/ariaxhan/kernel-claude/actions/runs/48763175010) | success | success |
| 278 | [48763180050](https://github.com/ariaxhan/kernel-claude/actions/runs/48763180050) | success | success |
| 279 | [48763186319](https://github.com/ariaxhan/kernel-claude/actions/runs/48763186319) | success | success |
| 280 | [48763192124](https://github.com/ariaxhan/kernel-claude/actions/runs/48763192124) | success | success |

The action reported 3, 4, 8, and 3 permission denials respectively. These green
runs establish non-skipped dispatch execution, not new implementation. The
implementation evidence below is independently checked existing work. No new
issues, duplicate implementation PRs, issue comments, or issue closures were
created by this attempt.

## Real implementation evidence

- **274:** Parent closed as split, not as implemented. Its successors #289 and
  #290 are closed. Inspected main commit
  [`2fb077a`](https://github.com/ariaxhan/kernel-claude/commit/2fb077acb625b59f8afe0cc833009db142d32292):
  governance XML corrections, skill registrations, dreamer tool declaration,
  migration renumbering, and removal of claims about removed safety hooks.
- **278:** Parent closed as split. All three successors, #286, #287, and #288,
  are closed. Inspected main commits
  [`1ea1849`](https://github.com/ariaxhan/kernel-claude/commit/1ea1849e09934e6e131f235e3e41afa7dc40a0c0)
  (both schema labels corrected to v1),
  [`b754920`](https://github.com/ariaxhan/kernel-claude/commit/b754920b041a92c1aeb5e14c9b3403647874cf86)
  (ledgers, error-loop service and tests), and
  [`0351486`](https://github.com/ariaxhan/kernel-claude/commit/0351486594c4d622c4e67caab4f91777d2477b3a)
  (direct automation commit issue references). Confirmed current retrospective
  skill declarations use kernel.retrospective-result/v1.
- **279:** Closed as implemented in
  [`85bb99b`](https://github.com/ariaxhan/kernel-claude/commit/85bb99b00a969271da8954ccc60469f2f26f1f2d).
  Current context-mgmt skill uses 60% of the live /autocompact window rather
  than the model maximum.
- **280:** Open with real implementation in
  [PR #291](https://github.com/ariaxhan/kernel-claude/pull/291), still open and
  unmerged at verification. Read its REVIEW.md patch through GitHub's PR files
  API: 20 added lines include the Big 5, security anti-patterns, greater than
  80% confidence threshold, and review verdicts. Implementation commit is
  `6e174f650508a39920350f2038c8aec15f938305`. This meets this task's
  "progressing with real implementation attempts" alternative; it does not
  claim #280's native pickup verification or full acceptance is complete.

## Validation and limits

- `tests/run-tests.sh`: exit 0, **49 passed, 0 failed**, run this attempt.
- Local-model shadow comparison ineligible: this is an authenticated GitHub
  dispatch and verification task, with network effects and no existing isolated
  credential-free failing acceptance test. No local trial was enqueued.
- AgentDB initially reported `No DB`; learning later failed with
  `no such table: learnings`. No tracked AgentDB snapshot was edited. This
  receipt preserves the resume finding: check dispatch inputs and implementation
  diffs separately; a closed parent alone does not satisfy a dispatch contract.
- No production code or workflow changes were needed. This receipt is the only
  owned repository change. The trusted runner owns publication and task closure.
