# Final review: CALCITE-7702 (`ae7e2e0..HEAD`, commit `dd067b6`)

The change adds a guard to `JoinAggregateTransposeRule.matches`. If the aggregate has an empty group set, the rule now fires only when `mq.isEmpty(input)` returns `FALSE`. The change also adds three plan tests in `JoinAggregateTransposeRuleTest` and one Quidem result check in `join-agg-transpose.iq`. I used `ae7e2e0` as the pull request's merge base because the caller gave that range as the change. No merge base was handed over separately. The drift script reported `matches(RelOptRuleCall)` as `code-changed, no-comment` and the three new tests as `comment-added`. `--history` listed no member.

## Item 1: comments consistent with the code and with each other
**None.**
- **The new inline comment (`JoinAggregateTransposeRule.java:109-111`)** is true:
  - `RelMdMinRowCount.getMinRowCount(Aggregate)` returns 1 for an empty group set.
  - `onMatch` adds every right-side column to the new group set.
  - `isEmpty` returns `FALSE` only when the minimum row count is greater than 0.
- **Restated callee contract:** none. The comment gives a reason specific to this call site.
- **Terms:** "pull-up" and "group keys" both come from the code. The class Javadoc says "group-by pull up" and the code uses `relBuilder.groupKey`. Nothing is coined.
- **The other comment in `matches`** ("Only handle INNER equijoins…") is still true.
- **The three new test Javadocs** each describe what their test does. "May be empty" fits the EMP scan: its min row count is 0 and its max is unknown, so `isEmpty` returns `null`.
- **Wording:** no comment narrates the change, and no sentence has to be parsed twice.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| Empty group set, empty input: the rule must not apply (a row would be lost) | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`; the result is checked end to end in `join-agg-transpose.iq` ("preserves a row…", expects 1 row `0 \| 10`) |
| "Applies only when metadata proves… non-empty": the unknown case is rejected | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| The proven non-empty case still applies | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |
| "A regression test covers this case" | Holds |

- **The pull request text** matches the diff. The title and every sentence of the description hold.
- **Reading the claims the other way:** every hunk is either the fix, its tests, or the generated XML. Nothing is unclaimed.
- **Commands:** none are added.

## Item 3: boundaries, partitions, and the negative control
**None.**
- **The rule the bug broke:** pulling up the aggregate must keep the join's row count. An aggregate with an empty group set yields exactly one row, even on empty input.
- **First axis, the group set.** The empty group set is covered by the new tests. The non-empty group set is covered by the existing tests, for example `testPullGroupByWithoutAggregateFunctions` on an EMP scan whose `isEmpty` is `null`. Those tests would fail if the `!getGroupSet().isEmpty()` part of the guard were dropped.
- **Second axis, the three values of `isEmpty`:** `TRUE` (`where false`), `null` (EMP scan) and `FALSE` (`values (1)`) each have a test.
  - The `null` test is the one that fails if the guard is written as `!TRUE.equals(...)`.
  - The `FALSE` test stays green on the base commit, so it is the negative control.
- **Grouping sets** are not an extra axis: `isAggregateSupported` requires `Group.SIMPLE`.
- **Join keys** are not an extra axis either. With an empty group set the left key set must be empty, so only an `on true` join can reach the new guard.

## Item 3a: level, placement, and the environment
**None.** The plan tests are in-process and sit in the existing `JoinAggregateTransposeRuleTest` with its fixture. The result check sits in the existing `join-agg-transpose.iq`. No optional prerequisite is involved.

## Item 4: names by content, not by position
**None.** The test names describe their cases (empty, potentially empty, non-empty input), and no comment refers to a test by its position.

## Item 5: the failure report
**None.** The plan tests use `check` and `checkUnchanged`, which report a plan diff on failure, and the Quidem block compares full result sets. There are no boolean assertions and no indexed case ids.

## Item 6: what the writer says it verified
The commit message has no body, and the pull request text does not say that any test was seen failing on the base commit (`ae7e2e0`). This matters most for:
- the two `checkUnchanged` tests;
- the `.iq` block, which has no `!plan`. It shows only the result, so it proves the fix only if it was red on the base commit. That would show the Hep rules actually reached the aggregate before another step simplified `where false`.

Neither evidence is stated.

## Item 7: siblings of the change
**None.**
- **The rule's own path:** `CoreRules.JOIN_AGGREGATE_TRANSPOSE` is its only instance. Pulling from the right input goes through `JOIN_COMMUTE` and back into the same `matches`.
- **The helper the change relies on:** `mq.isEmpty` is only read here, not changed.
- **Text that states the old behavior:** I searched `site/` and the Markdown files for the rule's name and found none. The `CoreRules` Javadoc at `CoreRules.java:670` lists no preconditions, so it is not made false.
- **Taste:** the test class Javadoc keeps a "Relevant tickets" list (`JoinAggregateTransposeRuleTest.java:35-40`). It names only CALCITE-7604, and none of the new tests links CALCITE-7702.
  - *Request:* add CALCITE-7702 to that list, or put a "Test case for [CALCITE-7702]" link on the regression test, as Calcite's other regression tests do.
  - *What it improves:* someone reading a failure of these tests can find the issue they guard.

## Item 8: cases added at one site
**None.** `--history` listed no member, and `matches` was changed by one commit on the branch, so the branch is too short to show the pattern.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| "Relevant tickets" list and the new tests don't link CALCITE-7702 | Taste | `JoinAggregateTransposeRuleTest.java:35` | 7 |
