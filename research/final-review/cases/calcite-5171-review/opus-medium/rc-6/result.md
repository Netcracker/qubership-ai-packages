# Final review: CALCITE-7702, `ae7e2e0..HEAD`

I found no substantive findings, only two taste findings. The fix is correct: an aggregate with an empty group set is pulled up only when `RelMetadataQuery.isEmpty` returns `FALSE` for its input. The tests cover all three metadata answers: known empty, unknown and known non-empty. Existing tests show the rule still fires when the group set is not empty.

**Inputs.** I read the diff (one commit, `dd067b6`, four files), the PR description from the task, and the commit message, which is the title only. There is no previous report. The drift script reported `JoinAggregateTransposeRule.matches(RelOptRuleCall) @91: code-changed, no-comment` and `comment-added` on the three new test methods. Its output had no `code-changed, comment-unchanged` entries. I loaded `test-authoring` and `english-developer-style` from the skills directory.

## Item 1: Comments consistent with the code and with each other

Finding (taste): the class Javadoc of `JoinAggregateTransposeRuleTest.java:36-41` has a "Relevant tickets" list that still names only CALCITE-7604. The three new tests do not link CALCITE-7702 either. A reader looking for the regression tests of CALCITE-7702 will not find them from that list. Request: add a `<li>` for CALCITE-7702 to the list, or add a "Test case for [CALCITE-7702]" link to the Javadoc of `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`.

What I checked with no finding:
- **Code comment at `JoinAggregateTransposeRule.java:109-111`.** It is true of the new condition. "Known non-empty" explains why the code uses `Boolean.FALSE.equals(...)` rather than `!isEmpty`: `null` means unknown (`RelMetadataQuery.java:319-336`).
- **Older comments.** The comment at `:98-100` ("Only handle INNER equijoins with simple aggregates"), the class Javadoc and the `CoreRules.java:670` comment do not contradict the change.
- **Wording.** No added sentence has a shape from the over-compressed table in `english-developer-style` §4.
- **Terms.** "Pull-up" already appears in the code at the base ("group-by pull up" in `JoinAggregateTransposeRule.java:67` and `CoreRules.java:671`). "Group set" and "group keys" are Calcite's own words. The change coins no term.
- **Narration.** No added comment narrates the change.

The doc-comment checklist could not be run because no `javadoc-authoring` copy was provided (see the end of the report).

## Item 2: Claimed cases covered

| Claimed case | Test |
| --- | --- |
| Empty group set on empty input: the original returns one row and the rule must not fire | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`; `join-agg-transpose.iq:78-90` checks the one-row result end to end |
| Applies only when metadata proves the input non-empty: unknown means no pull | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` (an `EMP` scan, where `isEmpty` returns `null`) |
| Applies when the input is proven non-empty | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` (`VALUES (1)`, where the minimum row count is 1); the `planAfter` shows `Aggregate(group={1})` above the join |
| A non-empty group set is unaffected | Existing tests, for example `testPullGroupByFromLeftWithSimpleAggregation`, over an `EMP` scan where `isEmpty` is `null` |

Read the other way, every hunk is the fix, its tests, or its generated XML. The change documents no command.

## Item 3: Boundaries, partitions, and the negative control

- **The rule the bug broke:** the rewritten plan must return the same rows as the original. An aggregate with an empty group set returns exactly one row, even on empty input.
- **Axes:**
  - The group set, empty or not. Non-empty is the control, and the existing tests over an `EMP` scan stay green only because of the `!left.getGroupSet().isEmpty()` disjunct.
  - The `isEmpty` answer for the input, `TRUE`, `null` or `FALSE`. All three have a test.
- **Not axes:**
  - Whether the right side is empty does not change the outcome, because both plans return zero rows.
  - More than one row on the right is already excluded by the `areColumnsUnique` check.
  - Grouping sets that contain `()` are excluded because `isAggregateSupported` requires `Group.SIMPLE` (`AggregateJoinTransposeRule.java:137`).
  - The aggregate-on-the-right path through `JOIN_COMMUTE` runs the same `matches`.
- **Mutation check:** if the check were weakened to `!Boolean.TRUE.equals(...)`, `testNoPull…OnPotentiallyEmptyInput` would fail.
- **Pre-existing state:** none is involved.

Finding: none.

## Item 3a: Level, placement, and the environment

None. The plan tests are small, in-process `RelOptFixture` tests in the existing class, and they share its fixture. The Quidem case sits in the existing `join-agg-transpose.iq`. No test needs an optional service.

Finding (taste): the comment at `join-agg-transpose.iq:78`, "Tests that the rule preserves a row from an aggregate with an empty group set", reads as if the rule fires and keeps the row. In fact the rule declines to fire. Suggested wording: "Tests that the rule does not pull up an aggregate with an empty group set over empty input, so the query still returns its one row."

## Item 4: Names by content, not by position

None. The test names and comments name each case by its content: "empty input", "potentially empty input", "non-empty input".

## Item 5: The failure report

None. The tests use `check()` and `checkUnchanged()` against `DiffRepository`, which prints the expected and actual plans. The Quidem case prints the result rows.

## Item 6: What the writer says it verified

Neither the commit message nor the PR description states a red run on the base commit or a mutation verdict. Judging from the code, the case would be red on the base: `testPull…OnNonEmptyInput` fires with the same right side and the same `ON TRUE` condition. That is inference, not evidence. Request: state the red run of `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` and of the `.iq` case on `ae7e2e0`.

## Item 7: Siblings of the change

None.
- `RelMetadataQuery.isEmpty`: its only caller under `rel/rules` is this rule.
- `isAggregateSupported`: unchanged.
- `AggregateJoinTransposeRule` (the inverse rule, which pushes the aggregate down): it already handles the empty group explicitly (`aggregate.hasEmptyGroup()` at `:292`).
- The other rules in `rel/rules` that match an inner join with an aggregate (`AggregateExpandDistinctAggregatesRule`, `AggregateProjectConstantToDummyJoinRule`, `MaterializedViewAggregateRule`) do not pull an existing aggregate above a join. They do not add group keys to an aggregate with an empty group set.
- The right-side variant goes through `JOIN_COMMUTE` into the same `matches`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The test class's "Relevant tickets" list and the new tests do not link CALCITE-7702 | Taste | `core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:36` | 1 |
| The `.iq` comment says the rule "preserves" the row, but the rule declines to fire | Taste | `core/src/test/resources/sql/join-agg-transpose.iq:78` | 3a |

The doc-comment checklist of `javadoc-authoring` was not run, because no copy of that skill was provided in the skills directory.
