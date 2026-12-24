I added tests for CALCITE-7702. They pass with your fix, but I also found two related defects that the fix leaves open. Nothing is committed and production code is unchanged. I ran `JoinAggregateTransposeRuleTest`, `CoreQuidemTest` and the style checks, not the full build.

**Message for the PR author:**

> **Tests added**
>
> The rule under test: pulling an aggregate above a join must not lose the single row that an aggregate without `GROUP BY` returns on empty input. `mq.isEmpty` has three possible answers, so `JoinAggregateTransposeRuleTest` has one test for each. The three queries differ only in the inner `WHERE` clause:
>
> | Test | Aggregate input | Expected | Before the fix |
> |---|---|---|---|
> | `testNoPullGlobalAggregateWhenInputMayBeEmpty` | `where deptno = 99` | plan unchanged | fails |
> | `testNoPullGlobalAggregateWhenInputIsKnownToBeEmpty` | `where false` | plan unchanged | fails |
> | `testPullGlobalAggregateWhenInputIsKnownToBeNonEmpty` | no filter | aggregate pulled up | passes |
>
> The third test keeps the guard from becoming stricter than needed. Aggregates with `GROUP BY` were already covered by the existing tests.
>
> `join-agg-transpose.iq` has two new queries, because the plan tests can't show that the rows are right. The `deptno = 99` query returned 0 rows before the fix and now returns `0, NULL, 40`. The other query checks the rows when the rule does fire.
>
> I also tried four wrong versions of the new condition, and each one fails at least one test in `JoinAggregateTransposeRuleTest`.
>
> **Open defects (not fixed, no tests added)**
>
> 1. **The rule still throws for a global `SUM` over a NOT NULL column when the input is known to be non-empty.** With only this rule in `hep-rules`, this query fails with `AssertionError: Cannot add expression of different type to set` (`INTEGER -> INTEGER NOT NULL`):
>    ```sql
>    select g.s, d.m
>    from (select sum(x) as s from (values (1), (2)) as t (x)) g
>    cross join (select max(deptno) as m from dept) d
>    ```
>    It failed the same way before your change. Adding group keys makes the `SUM` non-nullable, so `onMatch` probably needs to cast back to the join's row type. A simpler option is to never pull up an aggregate without `GROUP BY`.
>
> 2. **Under the Volcano planner, the rule can still fire on an empty input that has a `LIMIT`.** `RelMdMinRowCount.getMinRowCount(RelSubset)` returns the `LIMIT` value as the minimum row count, so `isEmpty` answers `FALSE`. I saw the rule fire for this query:
>    ```sql
>    select g.cnt, d.m
>    from (select count(*) as cnt
>          from (select * from emp where deptno = 99 limit 10)) g
>    cross join (select max(deptno) as m from dept) d
>    ```
>    The result was still correct, because the planner chose the other plan on cost. The non-equivalent plan is still registered, though, so a different cost could select it. The fix belongs in `RelMdMinRowCount`, probably under its own ticket.
>
> I suggest fixing the first defect in this PR, with a `SUM` test next to the third one, and filing the second separately.
