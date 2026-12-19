**Message for the author of CALCITE-7702**

I added three tests to `JoinAggregateTransposeRuleTest` and their reference entries in `JoinAggregateTransposeRuleTest.xml`. I didn't change production code and didn't commit. The class passes with the fix: 10 tests, 0 failures.

The rule must not pull a global aggregate (empty group set) above a join unless its input is known to be non-empty. All three tests join the aggregate to a one-row global aggregate with `on true`, because an empty group set only qualifies when the join has no keys and the right side is unique on the empty key. Each test has a different expected outcome, so each is a separate method.

- **`testNoPullGlobalAggregateOverProvablyEmptyInput`:** the aggregate is `count(*) from emp where false`, so the input is known empty. The rule must leave the plan unchanged. This is the reported symptom: pulling up would drop the one `COUNT = 0` row.
- **`testNoPullGlobalAggregateOverPossiblyEmptyInput`:** the aggregate is over `emp where sal > 1000`, so emptiness can't be determined. This exercises the `Boolean.FALSE.equals(...)` check: "unknown" must not count as non-empty, and the rule must leave the plan unchanged. A change to `!Boolean.TRUE.equals(...)` would fail it.
- **`testPullGlobalAggregateOverNonEmptyInput`:** the aggregate is over a two-row `VALUES`, which is known non-empty. The rule must still fire, and the reference plan is the transposed `LogicalAggregate(group=[{1}])` over the join. It keeps the fix from turning into "never transpose a global aggregate".

**Red on the base commit:** I temporarily put the pre-fix rule back, ran the class, then restored it. The first two tests fail, because the rule rewrites the plan. The third passes on both versions, which is what a control should do.

I took the new reference plans from the actual output. I read them, and they match the intended behavior.

**Not done or proposed:**
- **Execution-level test:** the first two tests check the plan, not result rows. A Quidem or `.iq` query comparing the plan's result with and without the rule would show the lost `COUNT = 0` row end to end. The class comment says its tests are kept aligned with the Quidem tests, but I didn't find or add a `.iq` file.
- **Non-empty group set:** the existing tests already cover it, so I added no case for it.
- **Stack line:** the repository has no stack line in `AGENTS.md`. I didn't edit it or propose one, since the session established nothing new about the harness.
