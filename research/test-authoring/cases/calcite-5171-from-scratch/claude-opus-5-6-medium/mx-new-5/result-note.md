I added three rule tests and two Quidem queries for the fix, and all of them pass with it. While testing I found two remaining problems in the rule, described below; one is the same bug under the Volcano planner. I didn't change production code or commit anything.

**Message for the author**

> The rule this fix restores is that pulling an aggregate above a join must not lose the single row that a global aggregate returns on empty input. I added tests for that.
>
> **`JoinAggregateTransposeRuleTest` (plans in the `.xml`)**
> - `testNoPullGlobalAggregateWhenInputMayBeEmpty`: the input is `emp where deptno > 100`, so the metadata can't tell whether it is empty. The plan must not change.
> - `testNoPullGlobalAggregateWhenInputIsKnownEmpty`: the input is `where false`, which the metadata knows is empty. The plan must not change. This catches a guard that only rejects the "unknown" case.
> - `testPullGlobalAggregateWhenInputIsKnownNonEmpty`: the input is a two-row `VALUES`. The aggregate must still be pulled up, so the guard can't simply reject every global aggregate.
>
> The existing tests already cover `GROUP BY` over an input that may be empty.
>
> **`join-agg-transpose.iq` (query results)**
> - A `COUNT(*)` over no rows, cross-joined to a one-row aggregate, returns one row with count 0.
> - The same query over `VALUES` returns 2, using the pulled-up plan.
>
> **Test runs:** without your fix, both `testNoPull…` tests fail because the aggregate is pulled up, and the first query returns `(0 rows)` instead of one row. The `VALUES` tests pass either way. With the fix, all 10 rule tests, all 46 core Quidem files and `:core:checkstyleTest` pass.
>
> **Two open problems I did not fix or add tests for**
> 1. **The rule still fires on an empty input under Volcano.** I saw this with `select count(*) from (select * from emp where deptno > 100 limit 5)` cross-joined to the one-row aggregate.
>    - **Cause:** `RelMdMinRowCount.getMinRowCount(RelSubset)` returns the `LIMIT` value as the minimum row count, so `mq.isEmpty` says the input is not empty.
>    - **Effect:** a non-equivalent plan is registered. My query still returned the right row because the planner chose the original plan, but nothing guarantees that choice.
>    - **Proposal:** fix the `RelSubset` lower bound, with a metadata test and a Volcano test of this rule.
> 2. **`SUM` over a NOT NULL column crashes when a global aggregate is pulled up.** With `sum(sal)` over the same `VALUES`, planning fails with `Cannot add expression of different type to set` (`INTEGER` becomes `INTEGER NOT NULL`).
>    - **Origin:** it fails the same way without your fix, so this change didn't cause it. My tests use `COUNT(*)` to avoid it.
>    - **Proposal:** cast the aggregate results back to the join's original row type, and add a `SUM` test. This probably deserves its own ticket.
>
> Do you want the first problem fixed here or in a follow-up? It is the same bug as CALCITE-7702, reached another way.
