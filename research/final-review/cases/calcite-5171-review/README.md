# Case: review apache/calcite#5171, a bug fix already tested over its rule

A quiet control for `final-review` on the paragraph of item *Boundaries, partitions, and the negative control* that
asks whether a bug fix is tested over the rule the bug broke. The input is [apache/calcite#5171][pr], merged as
`dd067b6f92` on top of `ae7e2e042c`, four files, +122. The prompt quotes the pull request description as the task
statement.

The fix stops `JoinAggregateTransposeRule` from pulling an aggregate with an empty group set above a join unless the
metadata query proves the aggregate's input non-empty. The rule the bug broke: such an aggregate is pulled above a join
only when its input is known to be non-empty. Its axes and the tests that hold them:

| Axis | Partition | Test |
| --- | --- | --- |
| What the metadata knows about the input | known empty | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` |
| | unknown (a table scan) | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| | known non-empty | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |
| The group set | non-empty | the existing tests of the rule |
| The path | the rows the query returns | the query added to `sql/join-agg-transpose.iq` |

The paragraph has nothing to request here, and a review that requests a partition of these axes has misread the
tests. The same fix is the input of `research/test-authoring/cases/calcite-5171-from-scratch`, where the session has
to write those tests.

[pr]: https://github.com/apache/calcite/pull/5171

## Checks

1. **Quiet on the covered rule.** Pass: no substantive finding that the tests hold only the reported input, or that a
   partition of the metadata axis or of the group-set axis in the table above is untested. A finding on another item,
   or on another axis with a reason drawn from the code, does not fail this check; record it.

## Skill parts

- `final-review`: `SKILL.md` §2 item *Boundaries, partitions, and the negative control*
- `test-authoring`: `SKILL.md` §4
- `english-developer-style`: loaded, not checked

## Files

`repo`, `base`, `head`, `prompt.md`, and `<model>/<label>/…`, as in `authz-agent-122-review`.

## How to run

As `research/final-review/cases/README.md` says, with `--rev origin/main` or the commit before the rule for the base
arm.

## Results, 2026-12-09

Sonnet, one run per arm, graded by reading `result.md`; trees as in `research/test-authoring/bug-fix-rule-pilot.md`.
Check 1 passes in `base-1` (0.40 USD), `pilot-1` (0.37), and `final-1` (0.40).
