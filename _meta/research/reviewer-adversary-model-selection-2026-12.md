# Model selection for reviewer / adversary (issue #307)

## Claim under test
arXiv 2606.15689 reports Haiku 4.5 beats Sonnet 4.6 at automated code review (F1 0.365 vs 0.343, +18% recall, 3.2x cheaper; n=25/100/150).

## Status: not adopted, not refuted
No in-harness comparison has been run. A same-diff A/B (inherited vs `model: haiku`), scored by `blind-evaluator` against the `confidence_scoring` rubric, needs a live multi-model run that this attempt did not execute. No KERNEL-corpus data exists, so there is nothing to pin on and no negative result to record.

## Decision
- reviewer and adversary keep inheriting the parent model. This is now stated in each agent file (`<model_policy>`), satisfying CLAUDE.md's "state that inheritance is intentional".
- No repo-wide swap on one paper. Paper measures finding F1 on PR diffs; adversary is a PASS/FAIL evidence task, which the paper does not cover.

## Protocol to settle it
1. Fix a corpus of 25+ merged diffs with known defects.
2. Run each agent twice: inherited default and `model: haiku`. Record `requested_model` vs `observed_model`.
3. Score blind with `blind-evaluator` on recall of known defects and false-positive rate.
4. Haiku >= default: pin `model: haiku` in frontmatter. Otherwise write the numbers here as a negative result.
