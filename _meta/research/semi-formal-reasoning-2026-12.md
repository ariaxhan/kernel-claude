---
query: Meta semi-formal reasoning structured prompting for code review correctness
date: 2026-12-16
ttl: 180
---

# Semi-formal reasoning for code verdicts (Meta, Dec 2026)

Source: Meta's structured-prompting paper, via VentureBeat and InfoWorld coverage.

Failure mode: a standard-reasoning agent reviewing a Django patch assumed `format()` was the Python
builtin, but a module-level function of the same name shadowed it. Wrong verdict.

Fix: a template of explicit premises, then a traced execution path, then a conclusion derived only
from the trace.

Measured:
- Patch equivalence (curated): 78% to 88%.
- Real patches with test specs, Opus-4.5: 86% to 93% (text-similarity tools: 73%).
- Cost: about 2.8x more execution steps.

KERNEL application (#305): `agents/reviewer.md` phases 04 and 11 and `agents/adversary.md` smoke
phase require premises, trace, conclusion before a verdict. Scoped to those phases and tier 2+ to
bound cost. Related: `verify_sub_computation_only`, the modelmind drag-and-drop claim.
