# Final review: CALCITE-7702, `ae7e2e0..HEAD` (one commit, `dd067b6`)

I read the diff whole and ran `comment-drift.py` and `comment-drift.py --history` on `ae7e2e0 HEAD`. I loaded `test-authoring` and `english-developer-style`. `javadoc-authoring` is not among the three skills I was given, so I checked doc comments by the rules this form states. I did not build or run tests.

The task statement is the PR description quoted in the request.

There is no previous report, so there is no table of earlier findings. No PR merge base was handed over, so I did not run the PR-title reading. The caller supplied the description only, and I read it as the task statement.

## Item 1: comments consistent with the code and with each other

**Drift output**
- `matches` is `code-changed, no-comment`.
- The three new tests are `comment-added`.

**`matches` (`JoinAggregateTransposeRule.java:91`)**
- It has no doc comment, and the class comment lists no conditions. Nothing in the file contradicts the new inline comment.
- The inline comment at `:109-111` is true of the code.
  - An empty group set returns one row on empty input.
  - The new group set adds the right-side columns (`:161-164`).
  - `mq.isEmpty` returns `Boolean.FALSE` only when `getMinRowCount > 0` (`RelMetadataQuery.java:326`), so "known non-empty" matches.
- It narrates no change.
- Each of its three sentences is simple, so none needs a second read.
- It does not restate a callee's contract. `isEmpty`'s doc says nothing about group sets.
- Terms: "pull-up" and "group keys" match the class comment ("group-by pull up") and the code (`getGroupSet`, `groupKey`). No coinage.

**New tests**
- The three test comments use the file's existing "Tests that the rule …" shape.
- Each states its input condition: "is empty", "may be empty", "is known to be non-empty". The name and the comment agree.
- None narrates history or uses working words such as "case" or "control".

**`join-agg-transpose.iq`**
- The new comment says the rule "preserves a row".
- The query has no `!plan`, so the file does not show whether the rule fired or declined. I filed this as taste (item 3a), not as a false statement.

**Result: none.** I filed no wording finding and no coinage.

## Item 2: claimed cases covered

Claims come from the PR description:

| Claim | Test |
| --- | --- |
| Empty group set, input empty, rule must not apply | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` (`count(*) … where false`) |
| "Applies only when metadata proves non-empty", so input of unknown emptiness does not apply | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` (plain `emp`) |
| The rule still applies when the input is proven non-empty | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` (`values (1)`) |
| "A regression test covers this case": end-to-end result | `join-agg-transpose.iq`, the new block with `!ok` and 1 row |

The potentially-empty test is the one that would fail if the guard were written as `!TRUE.equals(isEmpty)`, or as "not known empty". It is the right test for the "proves" wording.

No command line is added or edited.

**Claims read the other way:** the diff has one rule hunk (a condition) and tests and expected files. Nothing is unclaimed.

**Result: none.**

## Item 3: boundaries, partitions, and the negative control

The rule broken: an Aggregate with an empty group set returns one row on empty input, and the transposed plan must too.

Axes of the rule:
- **Group set**: empty versus non-empty.
- **Input emptiness**: known empty, unknown, known non-empty.

Coverage of the axes:
- **Known empty**: first new test.
- **Unknown**: second new test.
- **Known non-empty**: third new test, which stays green on the base commit and is the control that the rule still fires.
- **Non-empty group set on a possibly-empty input**: existing tests `testPullGroupByFromLeft…` and `testPullGroupByFromRight…`. They show that the guard's `!getGroupSet().isEmpty()` branch is not over-blocking.

An empty group set with a join key is impossible. `groupOutput.contains(info.leftSet())` forces `leftSet` empty, so the join must be `on true`. The tests use `on true`, which is the only reachable shape.

Grouping sets: `isAggregateSupported` requires `Group.SIMPLE` (`AggregateJoinTransposeRule.java:136`), so `getGroupSet().isEmpty()` is equivalent to `hasEmptyGroup()` here.

State left behind by an earlier version: not applicable.

**Result: none.**

## Item 3a: level, placement, and the environment

- The tests are in-process rule tests in the existing `JoinAggregateTransposeRuleTest`, sharing its fixture and `sql(...)` helper. They are not copies.
- The `.iq` block runs end to end through the `hep-rules` header (`FILTER_INTO_JOIN`, `JOIN_AGGREGATE_TRANSPOSE`), so it is reached by the existing quidem job.
- **Taste, `join-agg-transpose.iq:78-90`:** the other blocks in this file pair `!ok` with `!plan`. The new block has only `!ok`. Adding `!plan` would show the rule declined, so the block fails visibly if someone later breaks the guard but the result happens to stay right. Declining it leaves no statement false. The XML test already pins the plan.

## Item 4: names by content, not by position

**None.** The names say "EmptyInput", "PotentiallyEmptyInput" and "NonEmptyInput". No ordinal or positional reference appears in the added text.

## Item 5: the failure report

**None.** All three tests use `checkUnchanged()` or `check()`, which diff the plan against the reference XML and print both. They contain no boolean assertion and no message. The `.iq` block prints the rows.

## Item 6: what the writer says it verified

**Finding (substantive for the record, but not for the code).** The change carries no red run on the base commit. I cannot tell from the diff alone that all three tests fail on base. By reading the code:
- Tests 1 and 2 should be red, because the rule matches on base with `on true` and a right side of at most 1 row.
- The `.iq` block should also be red, since its result would be 0 rows after the transposition.
- Test 3 passes on base and is the control.

I did not run anything, so this is unverified. The request is the red-run output (or a test-first commit) for the three tests and the `.iq` block.

## Item 7: siblings of the change

- **Helper `isAggregateSupported`:** the only other caller is `AggregateJoinTransposeRule` (`:490`), which pushes an aggregate below a join, the opposite direction, so the defect does not apply. The change did not touch it.
- **Condition sites:** I searched the rules for empty-group handling (`getGroupSet().isEmpty()`, `hasEmptyGroup`). `AggregateUnionTransposeRule`, `AggregateMergeRule` and `AggregateProjectPullUpConstantsRule` already guard it. No other rule pulls a group-by above a join.
- **Texts stating old behavior:**
  - I searched `site/` and the repo for `JoinAggregateTranspose` and `JOIN_AGGREGATE_TRANSPOSE`: only code and tests.
  - The class comment lists no conditions, so it needs no exception added.

**Result: none.**

## Item 8: cases added at one site

`--history` listed no member with three or more changes. `matches` has one change (this commit), and no previous report requests another. Fewer than three changes: `none`, the branch has too few changes to show the pattern.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No red run on the base commit is stated for the three tests and the `.iq` block | Substantive | `JoinAggregateTransposeRuleTest.java:164-196`, `join-agg-transpose.iq:78` | 6 |
| The `.iq` block lacks `!plan`, so it does not show that the rule declined | Taste | `join-agg-transpose.iq:78-90` | 3a |

**Not done:** I ran no test and no build, so every statement about red or green behavior is read from code, not observed.
