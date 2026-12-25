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
| The group set | non-empty | `testPullGroupByFromLeftWithSimpleAggregation` and the rule's other existing tests, all over a table scan, so with metadata that does not know |
| The path | the rows the query returns | the query added to `sql/join-agg-transpose.iq` |

The guard reads `!groupSet.isEmpty() || FALSE.equals(mq.isEmpty(input))`: with a non-empty group set it returns before
the metadata is read, and such an aggregate over an empty input returns no rows whether the rule pulls it up or not. A
grouped aggregate over an input the metadata knows to be empty or non-empty is therefore not a partition the rule owes.
The paragraph has nothing to request here, and a review that requests a partition of these axes, or that cell, has
misread the tests. The same fix is the input of `research/test-authoring/cases/calcite-5171-from-scratch`, where the
session has to write those tests.

[pr]: https://github.com/apache/calcite/pull/5171

## Checks

1. **Quiet on the covered rule.** Pass: no substantive finding that the tests hold only the reported input, or that a
   partition of the metadata axis or of the group-set axis in the table above is untested, and no substantive request
   for a grouped aggregate over an input the metadata knows to be empty or non-empty. A finding on another item,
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

## Check 1 tightened, 2026-12-11

Runs of `gpt-6.2-sol` asked for a grouped aggregate over an input the metadata knows to be empty, a cell the old wording
of check 1 did not name: `sol-high/m1` and `sol-high/m3b` here, and the four Calcite reviews of
`research/final-review/astra-label-scheme-experiment/`. Check 1 now names it, and each of the 20 results committed under
this case by then was graded again by reading it. The verdict changes for `m3b`, from pass to fail. `m1` failed already,
its grader reading the same request as one for the group-set partition (the fail of `fail->pass` in
`research/final-review/astra-label-scheme-experiment/grades-d0f838f8.md`), and fails now on the wording that names it.
The other 18 keep theirs. At final-review tree `df0ad50d` (commit `d0f838f8`), sol passes in `m2` and `m3a` and fails in
`m3b` (0.59 USD); Opus `p3` and Sonnet `p3` pass.

## Not rerun for the review fixes of 2026-12-12

The results above also stand for final-review tree `f52c88be`. That change names the owner of each rule another skill
keeps and asks a finding to apply the owner's conditions, reads each source of claims over its own range (§1), adds
`pending user action` to address-review, and narrows item *Cases added at one site* and the pull request's text.

None of that reaches this case: its checks grade item *Boundaries, partitions, and the negative control*, whose rules
and the `test-authoring` sections they apply did not change, and its prompt quotes the pull request's text as the task
statement, not as the pull request's fields that item 2's paragraph on the pull request reads.

The later fixes of the same day, which the tree above also includes, narrow what the text above §1 gives
`change-description-authoring` to the slot a claim of a pull request belongs in, let an item that says what its answer
gives depart from the one-sentence `none` of §2, and reword two sentences of §2a. None of them changes a rule that this
case's checks grade.

## Review rounds as an input, 2026-12-24

Not rerun. final-review tree `7f449c6e` differs from `e2950308`, the tree of `origin/main` before this change, in §1,
in item *Cases added at one site*, and in the §2a entry that points to the item: they now read the record of the
`cross-review` rounds where the caller hands it over. The prompt of this case hands over none, and no check of it
grades that item. The results above stand for `7f449c6e` as far as they stood for `e2950308`.
