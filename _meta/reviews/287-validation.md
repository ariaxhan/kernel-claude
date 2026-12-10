# Validation: #287

- `python3.12 -m unittest discover -s tests -p test_error_loop.py`: four passed.
- Independent reviewer reran the same four tests successfully.
- `tests/run-tests.sh error_loop`: one suite passed, zero failed.
- `python3.12 -m py_compile` for the service, repeat detector and firing tests: passed.
- `bash -n tests/run-tests.sh scripts/git-hooks/pre-commit`: passed.
- `git diff --check`: passed.

The firing tests remove a required ledger and execute retrospective startup,
then remove the service and execute startup again. Both missing-scaffold states
refuse loudly; present scaffold succeeds. A deliberately broken copied test-runner
gate records an open defect automatically. A real isolated Git commit is refused
until a waiver closes that defect. A separate test closes with a lesson, and a
repeat-detector test verifies the payload project's repo-relative ledger.

The first full `tests/run-tests.sh` execution returned 25 passed, 22 failed.
macOS mktemp tried the denied host temp directory, causing setup failures.
The failed suite automatically appeared in `error-loop.py list` as
`tests/run-tests.sh all` with evidence `22 failing tests; see test output`.
A second full run uses a temporary, uncommitted mktemp adapter pointing into this
checkout. Its result is recorded below after terminal completion.

The early full runs began before the explicit Git hook override fix. Their
error-loop test failure was corrected and verified by the final focused suite.
The sandbox injects command-level `core.hooksPath=/dev/null`; tests and the final
commit explicitly select `scripts/git-hooks`. No hook bypass is used.

AgentDB recall initially returned `No DB`. The attempted gotcha write later
failed with `no such table: learnings`; this receipt preserves the hook-override
finding instead. The local-model shadow operation was not available inside the
confined lane. No authenticated external operations were attempted.

Second full run terminal result: **42 passed, 5 failed**. The failing checks were:

- Error-loop firing test from the early version before the explicit hook-path fix;
  the corrected focused test and runner suite subsequently passed.
- Session startup: sandbox denied the system Perl shared library.
- AgentDB recall excludes archived rows: expected live lesson was absent.
- AgentDB recall hides human-only learnings: expected visible lesson was absent.
- Governance generation: system Python rejected `Path.stat(follow_symlinks=False)`.

No AgentDB, session-start, or governance implementation was changed in this task.
These full-suite failures are disclosed, not represented as green verification.
The real checkout's pre-commit command was run with the captured failure open:
it printed the defect and returned 1. An explicit scope waiver then closed that
event, retaining the failure and the reason in `errors.jsonl`. Trusted runner
verification should rerun the full suite in its supported host environment.

The final AgentDB `write-end` attempt also failed with
`agentdb cost: no such table: _migrations`; this report is the retained receipt.
