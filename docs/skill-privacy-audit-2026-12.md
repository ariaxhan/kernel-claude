# Candidate skill privacy audit for Agensi

Issue: ariaxhan/kernel-claude#271. Assessed 2026-12-09; reconciled 2026-12-10 against source commit
`25d64ce` (full source hashes below). Static assessments, not observed breaches.
No skills or experiments were executed for this audit. Repository tests exercise
isolated test fixtures, not the candidate workflows.

## Scope and method

Submission scope remains undecided. This report audits both recorded alternatives:
experiment alone, and experiment plus context-mgmt plus orchestration. Auditing the
union does not select a submission set. It does not certify the other repository
skills or an arbitrary future package. A submission with additional skills or
changed source needs its own delta audit.

For every candidate, the appended inventory covers its entire directory, including
reference instructions and agent metadata, plus the implementation of its named
AgentDB operations. The context audit also follows the handoff and graph-telemetry
dependencies. An operation means a distinct instruction or implementation flow:
read/collect, classify/infer, store/update/delete, or transmit/publish. Repeated SQL
for the same flow is grouped; optional examples remain labeled optional. Each row
identifies data, destination or recipient, source evidence, and necessity verdict.

BELONGS means needed for the advertised task within the stated scope. TRIM means
the purpose belongs but the stated data, duration, or recipient is too broad.
FLAG means that operation does not belong without a separate, explicit purpose
and authorization. These verdicts concern contextual appropriateness, not proof
of a vulnerability or permission bypass. A local agent/model context is a recipient;
a local file becoming committable is distinct from an actual remote transmission.

Method grounding: [SkillPrivus: Uncovering PRIVacy of USe Harms in Agentic Skills](https://arxiv.org/abs/2611.26747v1),
submitted 2026-11-19. The abstract, independently retrieved on 2026-12-09, describes
extracting data operations from code and natural-language instructions, grounding
in source evidence, and assessing appropriateness using Contextual Integrity.
This is a manual SkillPrivus-style audit, not a run of its research implementation.

## Findings to carry into the Agensi review

| ID | Category and affected candidates | Exact operation and why it exceeds the task | Submission recommendation |
|---|---|---|---|
| F1 | Unexpected disclosure, all three via shared runtime | `agentdb write-end` automatically exports the database when jq exists (`agentdb:663-666`). `export-json` selects all snapshot tables and rows without visibility/sensitivity filtering (`agentdb:1178-1230`), including private learning text, evidence, context, errors and session telemetry. `.gitignore:20-24` excludes database binaries but not `agent.db.json`. A context checkpoint needs bounded resume state, not a committable copy of every private row. No remote write occurs in this function; a later commit/push supplies the remote audience. | Before submission, separate private backup from distributable memory, filter sensitive/visibility-restricted records, and describe the mirror and its recipients. Never package runtime memory with the skill. |
| F2 | Unexpected disclosure, orchestration | `inject-context` selects role-ranked learning text without visibility or archive predicates (`agentdb:1677-1710`), then the skill requires placing it in worker prompts (`orchestration/SKILL.md:111-115`). `human_only`, operational, archived, or unrelated history can reach a worker/model context. Role relevance alone is not task relevance or authorization. | Apply visibility/archive filters and a task/files relevance boundary; pass only the minimum evidence needed by the worker. |
| F3 | Unnecessary retention, all three | Free-text evidence, research, checkpoints, journals and frozen review copies are retained without a task-specific expiry. Experiment explicitly forbids hypothesis deletion (`experiment/SKILL.md:235-240`); AgentDB decay soft-archives rather than erases (`agentdb:1752-1814`). Checkpoint pruning exists but is not invoked by these candidate flows (`agentdb:985-1067`). Durable rule evidence belongs; unrelated raw traces and indefinite duplicates do not. | Retain measured summaries and provenance pointers; define retention/deletion for raw input, evidence, snapshots, journals and exported copies. Preserve only the audit trail needed to reproduce the rule verdict. |
| F4 | Unexpected disclosure, context-mgmt dependency | Compaction commits any uncommitted changes and invokes handoff (`context-mgmt/SKILL.md:52-53`). Handoff instructs push at `handoff/SKILL.md:70,108` and a profile-conditioned GitHub Discussions summary at line 114. Saving local context does not require sending changes or task rationale to a remote audience. | Make remote publication a distinct authorized action with an identified repository/discussion audience and reviewed content. Narrow local commits to task-owned paths. |
| F5 | Collection/use beyond task, experiment | Seed scans every CLAUDE.md in the project hierarchy (`experiment/SKILL.md:62`); historical experiments query learnings, outcomes and errors and retain result plus interpretation (`:120-121,145`). The rule-testing purpose does not justify unrelated ancestor instructions, project history or raw personal data. | Pin source roots and rule domains, minimize historical rows and aggregate measurements; redact before recording. |
| F6 | Unnecessary retention, context-mgmt graph dependency and shared write-end | Receipt projection stores paths, session identifiers, co-load edges and outcomes (`graph-project.py:229-305`); checkpoint completion updates the latest unresolved graph session (`:326-377`). Suggestions print globally ranked node/pair rows (`:412-440`) even when a task type is requested. This is optional optimization telemetry, not required context preservation. | Make telemetry separately opt-in with expiry, task scoping and a disclosure description; do not include it in public snapshots. |
| F7 | Inaccurate data-operation declaration, context-mgmt and orchestration | Both frontmatters declare `side_effects: none` at line 8 although context-mgmt writes checkpoints/commits and orchestration writes contracts/checkpoints/journals. Readers cannot infer these persistent flows from that declaration. | Declare actual persistence and dependency publication. This is a transparency finding, not evidence of transmission. |
| F8 | Unexpected disclosure, shared optional read-start modes | `--full`, `--tiered`, and `--lean` learning queries omit visibility filters (`agentdb:502-566`). The replay-detection join also lacks visibility/archive filtering (`:619-631`) and runs in the default candidate path. The default weighted learning preamble itself is filtered (`:469-470`); do not describe it as universally leaking private rows. | Apply the same visibility/archive policy to every surface, including replay warnings. |

**Sensitive inference:** no instruction in the three candidate directories requires
inferring health, ethnicity, sexuality, politics, religion, or other sensitive
attributes about people. Experiment classifies rules and confidence; orchestration
classifies task/model suitability; context telemetry infers task type, tier and
success. These are workflow inferences, not personal-attribute inference. Arbitrary
user-designed experiments and raw retained material can still contain sensitive
data; absence of an explicit sensitive-inference instruction is not a runtime guarantee.

For experiment-only review, carry F1, F3, F5 and F8 plus the experiment table.
For the three-skill alternative, carry F1-F8 and all three tables. Findings are
reported here for the submission reviewer; remediation and submission are separate
work. No skill permissions or behavior were changed by this audit.

## Shared runtime operations supplement

| Operation and evidence | Data and destination/recipient | Necessity verdict |
|---|---|---|
| Resolve project storage (`orchestration/agentdb/agentdb:31-75`) | Reads AGENTDB_ROOT/KERNEL_VAULTS and ancestor directory markers, chooses local `_meta/agentdb/agent.db`. Init can import existing JSON (`:279-303`). | BELONGS for local memory; TRIM implicit ancestor fallback when it would mix project data. Pin AGENTDB_ROOT for an isolated package. |
| Read context (`agentdb:452-641`) | Weighted learning text, recent errors, active contract, last checkpoint to caller/model; increments load counters and appends surfaced events linked to session IDs. Replay detection compares errors to stored failure text. | BELONGS for bounded restore; TRIM generic 75-row context and indefinite telemetry. FLAG visibility omissions under F8. |
| Save checkpoint (`agentdb:643-672`) | Supplied JSON and agent name to context table; optional cost normalization, automatic JSON mirror, latest graph outcome update. | BELONGS for resume state; TRIM unchecked free-text retention, FLAG all-table distributable mirror (F1). |
| Store learning (`agentdb:675-756`) | Insight, evidence, domain (default working-directory basename), visibility/sensitivity labels, optional check command/cwd to SQLite. Duplicate insight reinforces hit count; lifecycle event stores type/domain/session association (`:181-224`). | BELONGS for reusable measured rule evidence; TRIM raw text, default agent/low labels and unbounded lifecycle records. Labels do not redact snapshots. Optional check execution is outside candidate invocation. |
| Recall (`agentdb:1887-2413`) | Reads local FTS/optional embedding results; `--global` additionally reads configured/ancestor global DB. Returns learning insight/evidence to caller, updates local hit counts and appends query text, candidate IDs, session/source provenance to memory_events (`:2350-2407`). | BELONGS when task-scoped; TRIM persistent raw query strings and cross-project recall without matching purpose. Global option is not automatic in experiment's body. |
| Cost checkpoint (`cost.py:12-55,77-104`) | Optional supplied provider USD/token/budget/run/lane fields and environment session ID to cost_tracking; report mode outputs identifiers and cost, and main reads the migration file. No provider request. | BELONGS only for budget/accountability inputs actually supplied; TRIM indefinite identifiable rows. A report's days filter is not deletion. |
| Snapshot and restoration (`agentdb:1178-1287`) | Writes all eligible tables to default or user-selected JSON through temporary files; excludes FTS/internal/learning_edges and embedding columns, removes temporary directory after success. Import reads JSON, can replace DB with --force, rebuilds FTS, deletes per-table temp files. | BELONGS as explicitly private backup/restore; FLAG unconditional checkpoint export without content/audience minimization. No automatic network transfer here. |
| Prune and archive (`agentdb:985-1067,1752-1831`) | Deletes selected old checkpoints/errors/contracts on explicit prune; decay/archive marks learning rows, unarchive restores them. | BELONGS lifecycle control; TRIM absence of enforced retention and hard erasure for personal/raw evidence. Archive does not remove exported copies or Git history. |

## Audit execution and prior-attempt reconciliation

The prior attempt completed four reports in commit
`16d11aa99160e562fb3ba8f99b78f39dccee44b2` and recorded checkpoint
`CP-20261209213059-33591-11004` in its supplied execution log. Trusted
publication failed because fresh main did not descend from the lane base after
main was rewritten. The reports are absent from this checkout's initial HEAD
`25d64ce`, so this attempt restores those artifacts without repeating any
submission or remote publication.

On 2026-12-10, 37 of the 38 preserved source fingerprints matched current HEAD.
The remaining migration was renamed from `014_memory_events_and_softdelete.sql`
to `019_memory_events_and_softdelete.sql` in the health-check repair for #289.
Static comparison shows unchanged memory-event tables, fields and indexes; the
new tail updates the old `_migrations` marker, deletes a redundant old marker
only when the replacement exists, and inserts the new marker. These local
schema-bookkeeping reads/writes BELONG to migration compatibility. They do not
collect task content or add recipients. The inventory below now pins that new
file and hash. All candidate directory files remain byte-identical to the prior
audit; the 58 candidate operation rows and shared findings remain applicable.
The snapshot-export, default context visibility and role-injection query paths
were also inspected directly in this checkout.

AgentDB recall returned `No DB` in this fresh checkout. The prior checkpoint and
completed test evidence were read from the preserved attempt log before editing.
Administrative recovery memory was recorded in an isolated scratch AgentDB
(checkpoint `CP-20261210030410-76476-1366`), outside the audited project memory.
No runtime memory snapshot belongs in this report commit.

Local-model shadow comparison is ineligible: this is a static report with no
existing failing, isolated acceptance test for its judgments. No skill behavior is
being implemented, so a test cannot objectively grade its privacy findings.

## Detailed candidate ledgers

- [Experiment: 23 operations and four detailed findings](audit-271-experiment.md).
- [Context management: 14 operations and four detailed findings](audit-271-context.md).
- [Orchestration: 21 operations and four detailed findings](audit-271-orchestration.md).

The ledgers also flag raw command-output/agent handoffs without minimization
(E-F4, OF3) and distinguish client-history retention from server context clearing
(C-R2). Those are part of the submission findings, alongside F1-F8 above.

The handoff validator (`orchestration/manifest/kernel-manifest:296-385`) reads the
manifest and local schema, validates structure/selectors/invariants and prints its
verdict to the caller. BELONGS: this checks the saved state; validate does not
write a bundle, publish content or invoke the optional compile/activate commands.
Those other commands are not attributed to this handoff invocation.

## Verification

`TMPDIR="$PWD/.audit-tmp" bash tests/run-tests.sh` exited 0 on 2026-12-10:
**48 passed, 0 failed**. `git diff --check` passed. Tests verify the
repository remains healthy; they do not establish privacy appropriateness or
prove absence of runtime disclosure. Source citation review corrected line anchors
against the current checkout. No governance source changed, so regeneration was
unnecessary. There is no product UI or documented screenshot capture for this
report; the reviewable artifact is the committed Markdown.

## Source fingerprints

SHA-256 below pins the audited candidate inventory and traced dependencies to
source HEAD. Re-audit operations whose source changes before Agensi submission.

| Source file | SHA-256 |
|---|---|
| `.gitignore` | `315128d878e1d999b3b72facb42af97a60c0db94e398c9c9b5c53d85fe3116c6` |
| `_meta/research/context-graph-architecture.md` | `eda9af8d3ab85a442fd55726dcdcd408f77b68a120f4f0673b7195f3db686ab9` |
| `orchestration/agentdb/agentdb` | `a66bfc178290f737f854a985ec6cb286e29e078ed61409c76075014e439574d0` |
| `orchestration/agentdb/cost.py` | `95d0d8245b6d106166856894e08fa9eb139d6b7de8058654e5e4cad733294100` |
| `orchestration/agentdb/graph-project.py` | `8763894fb776386e786a683d04ef5e15b9aee6fbe2add1f541450a853f17fb8a` |
| `orchestration/agentdb/migrations/002_graph_tracking.down.sql` | `3fc91b7dd27292b8fe86493bc5da64f3afb46e5496703061f8dbb111efd46bb9` |
| `orchestration/agentdb/migrations/002_graph_tracking.sql` | `e2c552659cabce4d2bde24ec13ab147294098656eefe4ac3e3998b0a843c037f` |
| `orchestration/agentdb/migrations/003_telemetry.sql` | `17499a881b3f89b678cdbb5e7688d92d6ec7031e64ab0a9f2106aa1686bc2105` |
| `orchestration/agentdb/migrations/004_fix_learnings_schema.sql` | `8bdcdee1e4ad7932f57d8c29e8edce790c1a847d75ee6a35dbf7c7c2126c4089` |
| `orchestration/agentdb/migrations/005_learning_system.sql` | `ce03f800a63bf2689542ce0693a67ee183251181bd5a865945547f4b2357ad50` |
| `orchestration/agentdb/migrations/006_hypotheses.sql` | `b9f8c4f224ed858182c45f51ff789183c272f4e310260b647e770860cf0d51a9` |
| `orchestration/agentdb/migrations/007_compaction_telemetry.sql` | `a27b0cc21d556d2ff51dc82981b274010fd10ebb45e0154a74f842b71a099daf` |
| `orchestration/agentdb/migrations/008_error_domain.sql` | `cb728545b36fa24dae5ea95e92d7e65caca96812b304e86c6b4a66a4fdd69727` |
| `orchestration/agentdb/migrations/009_learning_visibility_sensitivity.sql` | `41853dd8335888fe83a0881af42c2b4d44962d833e86ef9fab152d70d2c0f531` |
| `orchestration/agentdb/migrations/010_normalize_timestamps.sql` | `32ceb824d116ff7a29fd77ce5ca3d5d2b2eb40d9f734497537907fd4da497a2c` |
| `orchestration/agentdb/migrations/011_drop_sync_log.sql` | `f7265933ab6fcb5b194591bae0b9b6ef958d8f72f0bfac202b6ba6f4c2f193a4` |
| `orchestration/agentdb/migrations/012_learnings_fts.sql` | `c30cbc3cae39168e36fa595f12f57527a2b089577c9f3e49f06d3eb58902a51c` |
| `orchestration/agentdb/migrations/013_learning_load_count.sql` | `ffdb8b6492d7c7ac96e8f48220b6376168200f7fe4b864567050697cf45d3370` |
| `orchestration/agentdb/migrations/014_graph_receipt_projection.down.sql` | `ea2c57ef160a6146bee3064c0879cd4d0968ceeb308c92cbc3d013abf39bb11d` |
| `orchestration/agentdb/migrations/014_graph_receipt_projection.sql` | `76b24ac7c3d5212f1e61ff246f28218240b79a515c7b1f2446ac346e779b7a3e` |
| `orchestration/agentdb/migrations/019_memory_events_and_softdelete.sql` | `c46fac030e4b23549c866a5ec613b5fe71b16af7c4218c8ad4987b4b25c83132` |
| `orchestration/agentdb/migrations/015_learning_embeddings.sql` | `ef91e98238824981afebac01e95968ec0778fda14ce30079c6105100be493b0e` |
| `orchestration/agentdb/migrations/016_learning_graph.sql` | `f906a31a3806c28299025c5c2e09f191b1f0ba990890981bf0436b8966383f61` |
| `orchestration/agentdb/migrations/017_recall_aliases.sql` | `bf73c68ff2618da8f006d1cb3c52d87b36db88bbd7873ea508a9524508192c01` |
| `orchestration/agentdb/migrations/018_cost_tracking.sql` | `c9eaa6a374b76841b78a290d5e6fc3eb81c225cd0d46382e980090b12c28005c` |
| `orchestration/agentdb/schema.sql` | `37f37ce3f01684f5e61cab5f7df707afc37ca9b2a7aed1183fbd74403395ff7a` |
| `orchestration/manifest/kernel-manifest` | `e12d5b0f4616e3cfd0bdb80cd2c38eca08e927e9652b93e1fe8a32a2918d13d1` |
| `skills/build/reference/testing.md` | `ab6e28318df32c96c72cfce4f012f1be2dd171631c1a94217c8821169759fc25` |
| `skills/context-mgmt/SKILL.md` | `ebacd10f48349a56573becddf57ad6f84c1a2f15ccac87d7f07092f5e712fc13` |
| `skills/context-mgmt/reference/context-mgmt-research.md` | `3af0e9f0f262ddb7c5bf4318a8b3e9acb5d01bf123aefd45b3983ced10b6e3f4` |
| `skills/context-mgmt/reference/context-research.md` | `f2f6a5ef984255ce910be03cc374b3cddba2b3143e77ea462cdb163884082a4b` |
| `skills/experiment/SKILL.md` | `0b53199f3123f7c6c201d76b43b104ba2327af9867f84e83492a167f6a3e43f5` |
| `skills/experiment/agents/openai.yaml` | `67770dbd6a889048aae25b879a7d5c41c1818c1b491e0c7088a0ae5000c33ca8` |
| `skills/experiment/reference/experiment-research.md` | `fdc824c314a90d75dee403ccfc63a863176f9eb942504c7edf0bda83b19b5bc1` |
| `skills/handoff/SKILL.md` | `e178b4d113cfa7a0f619c28c4c96ea6c19c36f01e19ab0c04c0391e526b2fe9a` |
| `skills/orchestration/SKILL.md` | `e02997ff69f2643337993c6101285b8f065d7efb1e343004f6efc2e56ee9db41` |
| `skills/orchestration/reference/orchestration-research.md` | `e857b1ad4a2acfc4b6cc4b61ee5bcf3f65942da8f1c5db9929ac314642062631` |
| `skills/quality/SKILL.md` | `c4fccca4243cd3bd939a9c7806118568fb2a5309074aa93643255feff9e1e0e5` |
