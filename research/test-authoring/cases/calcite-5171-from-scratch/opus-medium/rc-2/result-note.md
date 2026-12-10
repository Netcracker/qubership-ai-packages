I added four tests for CALCITE-7702: three plan tests and one result check. The three regression checks fail on the base commit and pass with the fix. The production code is unchanged and nothing is committed.

The rule the fix restores: when an aggregate has no `GROUP BY`, it returns one row even if its input is empty. So `JoinAggregateTransposeRule` may move it above the join only when its input is known to be non-empty. The guard depends on `mq.isEmpty(input)`, which can answer FALSE, unknown, or TRUE. I wrote one case for each answer. The other half of the condition (a non-empty `GROUP BY` over a table with unknown emptiness, where the rule fires) is already covered by the existing `testPullGroupBy*` tests.

**Message for the PR author:**

> I added tests for the guard in `JoinAggregateTransposeRule.matches`, all in the files that already test this rule:
>
> - **`JoinAggregateTransposeRuleTest`**: three plan tests. Each one is `count(*)` with no `GROUP BY`, joined `on true` with `(values 1)`. That right side is at most one row, so the uniqueness check passes and only the new guard decides.
>   - `testNoPullGroupByWithoutGroupKeysWhenInputMayBeEmpty`: the input is a scan of `EMP`, so `isEmpty` is unknown. The plan must stay unchanged.
>   - `testNoPullGroupByWithoutGroupKeysWhenInputIsEmpty`: the input is `limit 0`, so `isEmpty` is TRUE. The plan must stay unchanged. This case catches a guard written as `isEmpty != null`, which the unknown case alone would miss.
>   - `testPullGroupByWithoutGroupKeysWhenInputIsNotEmpty`: the input is `(values 1, 2)`, so `isEmpty` is FALSE. The rule still fires, which shows the guard doesn't block the cases it should allow. I checked the new plan by hand: it groups by `N` and returns the same count.
>   - I added the reference plans to `JoinAggregateTransposeRuleTest.xml` and CALCITE-7702 to the class Javadoc's ticket list.
> - **`join-agg-transpose.iq`**: one result check. It runs `count(*) from emp where empno < 0` joined with `(values 1)` and expects one row, `0 | 1`. The plan tests show the rule doesn't fire; this case shows the result is actually right after the full Enumerable pipeline.
>
> **Run on the base commit** (production file reverted, then restored): both `testNoPull…` tests fail, with `LogicalAggregate(group=[{1}])` placed above the join. The `.iq` case fails with `(0 rows)` instead of `(1 row)`. The `testPull…` case passes on both versions, as it should. With the fix, `JoinAggregateTransposeRuleTest` (10 tests) and `CoreQuidemTest` (46 tests) pass, and `checkstyleTest` passes.
>
> **Not done, for you to decide:**
> - The new `.iq` case has no `!plan` block, unlike the two before it. The plan tests already cover whether the rule fires, and pinning the Enumerable plan would break on unrelated planner changes.
> - I didn't test the fix through `JOIN_COMMUTE` (an aggregate on the right side). It goes through the same `matches` method, so it would only repeat these cases.
