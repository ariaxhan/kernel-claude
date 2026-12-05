# Code Mode scout pilot, 2026-12-04

Issue: ariaxhan/kernel-claude#275. Interpretation: evaluate an interactive read-only
opt-in, without changing installed settings or making a universal speed claim.

## Setup

- Source files copied unchanged from repository commit `7c910da` into
  `/tmp/kernel-code-mode-275`; no clone, branch, or repository hooks in the fixture.
- Both measured sessions: native Claude Code **2.1.337**, macOS, observed
  `claude-sonnet-5-5`, medium effort, auto permission mode, existing subscription.
  The first launch auto-updated 2.1.332 before either measured task; discarded its
  startup-only session. Both measured banners showed 2.1.337.
- Launch: `claude --setting-sources '' --strict-mcp-config --no-chrome` in the fixture,
  using the existing runner `personal-claude` credential through `runner.accounts.env`.
  Ordinary used `CLAUDE_CODE_EXPERIMENTAL_CODE_MODE=0`; Code used `=1` and its
  startup banner confirmed activation. No permission bypass flag.
- Identical prompt, below. Native API usage read from local JSONL transcripts;
  no `/context` estimates used for the numbers. System/tool schemas differ by mode,
  so subtract each session's initial input rather than comparing final totals alone.

```text
Read-only scout sweep of these five files: governance/kernel.md.tmpl, hooks/scripts/session-start.sh, docs/daily-use.md, tests/run-tests.sh, hooks/hooks.json. Read each file in full using file tools, batching independent reads where possible. Find references to session-start, PreToolUse, and batching. Return only one compact table of file, matching line numbers, and role; no edits, shell, subagents, or web.
```

## Actual measurements

Total input per request = `input_tokens + cache_creation_input_tokens + cache_read_input_tokens`.
Deduplicate streamed assistant records by message ID; exclude synthetic inner-tool
records with zero usage. Last input minus first input measures **post-tool input-context
growth**, including assistant tool requests and protocol, not isolated result tokens.

| Metric | Ordinary | Code Mode |
|---|---:|---:|
| Initial request input tokens | 36,195 | 21,683 |
| Final answer request input tokens | 76,544 | 37,856 |
| Post-tool input growth | **40,349** | **16,173** |
| Distinct API requests | 2 | 4 |
| Cumulative request input tokens, including caches | 112,739 | 133,042 |

Observed context-growth reduction: `(40349 - 16173) / 40349 = 59.9%`.
Cumulative API input was **18.0% higher** in Code Mode. This is a retained-context
win, not a demonstrated total-token, cost, latency, or round-trip win.

Ordinary batched five Read calls in one model turn. Code batched the same five reads
in one REPL script, then attempted two extra scripts: its `.file.content` assumption
was wrong and its filtered output was empty. It recovered from the earlier returned
text. Do not copy that failed property access as an API example.

Independent review checked exact case-insensitive `session-start|PreToolUse|batch`
fixture hits against Code's final answer: governance lines 48, 51, 53, 54, 236, 354,
403; session-start line 335; daily-use none; tests lines 34, 39, 235, 461, 700;
hooks.json lines 9, 16. All covered. Ordinary also returned broader semantic matches.
The long test-runner Read was truncated in both modes, so this is not proof of a
complete full-file audit. Code's large first script result also went through output
limiting; savings cannot be attributed solely to intentional JavaScript filtering.

## Decision and limits

Permit a bounded interactive read-heavy trial, retaining manual batching elsewhere.
One pair, a copied fixture, no KERNEL plugin loaded, differing upstream prompts,
output limiting, and recovery overhead prevent generalizing the percentage.
Repeat on the actual workload and check answer completeness and cumulative input.
Do not automatically enable Code Mode or claim hook compatibility from these runs.

[Anthropic's current documentation](https://code.claude.com/docs/en/code-mode)
provides the supported surfaces and hook failure behavior. The issue's unconditional
safety-equivalence claim was not established by this read-only pilot. Daily-use
instructions retain per-call rules/hooks and require fail-closed verification before
protected work. No safety hook or installed configuration changed.

## Reproducible usage receipt

Local session IDs and transcript hashes identify the original evidence without
publishing private ambient prompts. Ordered request usage, copied directly from
native records:

```json
[
  {
    "mode": "ordinary",
    "session_id": "a09a7979-5075-4895-9d12-13bf72e100aa",
    "transcript_sha256": "c9cfdabdaffe79f6b31c750eecf663ff318a04a980b6feeb5ac2b8b9102b3f1a",
    "requests": [
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 7893,
        "cache_read_input_tokens": 28300,
        "output_tokens": 368
      },
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 40349,
        "cache_read_input_tokens": 36193,
        "output_tokens": 1806
      }
    ]
  },
  {
    "mode": "code",
    "session_id": "0e4c99e7-cd2d-43f0-a83a-27a6ee72195b",
    "transcript_sha256": "da6bec8f88926d71d397a51dc25cd5b7a9631425d60aeb7496d4e3665bfac8bc",
    "requests": [
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 5653,
        "cache_read_input_tokens": 16028,
        "output_tokens": 245
      },
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 14546,
        "cache_read_input_tokens": 21681,
        "output_tokens": 227
      },
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 1045,
        "cache_read_input_tokens": 36227,
        "output_tokens": 192
      },
      {
        "input_tokens": 2,
        "cache_creation_input_tokens": 582,
        "cache_read_input_tokens": 37272,
        "output_tokens": 912
      }
    ]
  }
]
```

Fixture SHA-256 values:

```text
c615ad759c412904999b2834a23ef5dc0dff27439952ecb2c0c1b05e48e41eef  docs/daily-use.md
fd3a4b7a7e911d3c07c7e1714967a324e656eb4ff72ca0d05666dd9493be4f6f  governance/kernel.md.tmpl
53a01e55c0b42116a9e48045d021ace7a76aa19adbc5c6875e64327155717ead  hooks/hooks.json
c7aace3fd25208e540dd43c495642fd2d3ba32491db7cf34095e73b291056185  hooks/scripts/session-start.sh
eed5c39cc53471332211ad15d9d4ac45f1f0fbf89dc02e3f12651f65ea3703cf  tests/run-tests.sh
```

## Repository validation

- Independent reviewer: APPROVE; checked native usage, hashes, exact fixture hits,
  and final documentation/generated guidance.
- `python3 scripts/generate-governance.py --check`: governance current.
- `GIT_CONFIG_COUNT=1 GIT_CONFIG_KEY_0=commit.gpgsign GIT_CONFIG_VALUE_0=false bash tests/run-tests.sh </dev/null`: **45 passed, 0 failed**.
  Initial run inherited global SSH signing into temporary Git fixtures and failed
  two worktree checks with `invalid reference: HEAD`. The command-scoped fixture
  override fixes that environment issue without changing hooks or product code.
