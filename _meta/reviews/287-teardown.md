# Tear Down: retrospective infrastructure

Tier: 2. Verdict: PROCEED with caveats.

Compared a documentation-only exemption, a generic hook framework, and a small
stdlib service. Choose the service: the exemption leaves error-time closure absent;
the framework expands the bounded task. Scope: seed ledgers, service, startup
preflight, repeat-detector path, test runner, contributor commit hook and firing tests.

Big 5: validate missing and malformed ledgers; lock append-only state; preserve
unresolved failures across green reruns; reject empty closure reasons; avoid shell
execution of supplied evidence. No credentials or network are involved.

Acceptance: deliberately remove a ledger, observe refusal, record the observed
failure and verify list/check, then close with a lesson. Execute retrospective
startup with present and absent scaffold. Verify repeat-detector in a temporary
project. Run the repo suite and obtain independent review.

The bundled AgentDB recall returned `No DB`; system agentdb is unavailable.
Local shadow comparison is ineligible: the required nexus-office checkout and
runner state are outside the authorized filesystem. No pre-existing isolated
acceptance command covers this missing service; firing tests are added here.
