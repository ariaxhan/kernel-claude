# Review checklist

Canonical methodology: [review skill](skills/review/SKILL.md).
Security context: [AI code anti-patterns](_meta/research/ai-code-anti-patterns.md).

Read the PR's intent, acceptance criteria, and diff. Check the Big 5 first:

- [ ] **Input validation:** validate endpoint inputs and upload size, type, and extension; parameterize queries.
- [ ] **Edge cases:** cover null, empty, boundary, Unicode, concurrency, and timeout behavior.
- [ ] **Error handling:** no swallowed exceptions; log context, keep user messages generic, surface background failures.
- [ ] **Duplication:** reuse existing logic; consolidate repeated validation, queries, and error handling.
- [ ] **Complexity:** run the configured verify gate; check declared budgets and regressions with an appropriate parser. Mark skipped checks NOT CHECKED.

Security anti-patterns: hardcoded secrets, concatenated SQL, unescaped output/raw HTML injection, exposed auth tokens, missing rate limits, and unchecked uploads. Prefer framework escaping; sanitize deliberately injected HTML; use httpOnly cookies for auth tokens.

Report only findings above **80% confidence**; refute false alarms first. Include file:line, evidence, observable failure, and a concrete fix. State coverage limits.

- **APPROVE:** no finding meets the skill's blocking bar; nonblocking comments may remain.
- **REQUEST CHANGES:** a finding meets that bar, including evidence and an acceptance-profile violation.
- **COMMENT:** a read was requested without a decision; findings are nonblocking.
