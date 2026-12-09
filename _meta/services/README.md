# Error-time closing

`tests/run-tests.sh` records a failed suite in the repo's
`_meta/ledgers/errors.jsonl`. A green rerun never clears an open defect.
`python3 _meta/services/error-loop.py list` lists unresolved failures and validates
all four retrospective ledgers. Missing, empty or malformed ledgers fail loudly.
The retrospective startup uses this validation before reading the ledgers.

Install the contributor commit gate with:

```sh
git config core.hooksPath scripts/git-hooks
```

The pre-commit hook runs `error-loop.py check`, refusing commits while a defect
is open or the scaffold is invalid. This hook path is checkout-local configuration;
CI and the test runner capture failures without changing a user's Git configuration.
If a checkout already has a pre-commit hook, compose the `check` command with it
rather than replacing that hook.

Close a listed ID explicitly after investigating:

```sh
python3 _meta/services/error-loop.py lesson ID --reason 'Cause, installed fix and firing-test evidence'
python3 _meta/services/error-loop.py waive ID --reason 'Why closure is accepted and when to revisit'
```

Events are append-only, locked JSONL. The four seed ledgers preserve the quoted
2026-12-05 finding from #278, rather than inventing unrelated historical lessons.
`context-loss.jsonl` belongs to the hook payload's `cwd` project, falling back to
`CLAUDE_PROJECT_DIR`, then process cwd. It is intentionally repo-relative.

`chronicle-triage.sh` remains a separate missing phase-4 dependency. #287's
acceptance and artifact list require ledger/error-loop scaffolding, not a new
chronicle tier policy. No tier policy is invented by this service.

The confined runner supplies a command-level `core.hooksPath=/dev/null` override.
Local configuration cannot override that value. In this environment use
`git -c core.hooksPath=scripts/git-hooks commit ...` to exercise the gate; the
isolated firing test also selects the path explicitly.
