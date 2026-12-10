I added the tests the fix owed. With the fix they all pass, and checkstyle and autostyle are clean. On the base commit the two "no pull" tests and the `.iq` case fail with the bug's own symptom, and the control passes. The production code is unchanged and nothing is committed. To get the red run I swapped in the pre-fix rule for one build and then restored it.

**Message for the author of the PR**

The fix comes down to one rule: when the aggregate has no GROUP BY, the rule may pull it above the join only if its input is known to be non-empty. `mq.isEmpty` can answer TRUE, unknown (null) or FALSE, so there is one test for each answer.

In `JoinAggregateTransposeRuleTest` (plans in `JoinAggregateTransposeRuleTest.xml`):
- **`testNoPullAggregateWithoutGroupByOverEmptyInput`**: `count(*) … where false` joined `on true` with a one-row side, so the input is known to be empty. This is the reported case. The plan should stay unchanged. On the base commit the rule fired.
- **`testNoPullAggregateWithoutGroupByOverInputOfUnknownSize`**: the same query over a plain `emp` scan, where the metadata can't tell whether the table is empty. The fix also changed this outcome: the plan stays unchanged. This test was red on the base commit too.
- **`testPullAggregateWithoutGroupByOverNonEmptyInput`**: `count(*)` over `values (1), (2)`, which is known to be non-empty. The rule still fires here. I checked the `planAfter` by hand: it gives the same `COUNT` of 2. This test passes on the base commit too, and it fails if the new condition blocks every aggregate without GROUP BY.

Inputs with a GROUP BY were already covered by the existing pull tests.

In `sql/join-agg-transpose.iq`, I added the reported query run end to end. It should return one row, `0 | SALES`, and on the base commit it returned `(0 rows)`. A plan test can only show that the rule didn't fire; this case shows the result is right. I left out a `!plan` block because the unit test already pins the plan.

**An open defect I found and did not fix.** The rule still fires on known non-empty input, and there it crashes when the aggregate is `SUM` (and probably any aggregate whose type depends on having a GROUP BY):

```sql
select g.total_sal, d.dname
from (select sum(sal) as total_sal from (values (1000), (2000)) as t(sal)) g
join (select max(dname) as dname from dept) d on true
```

The planner throws `AssertionError: Cannot add expression of different type to set`. Without GROUP BY, `SUM` returns `INTEGER` (nullable); after the pull-up adds a group key it returns `INTEGER NOT NULL`. This fix didn't cause it: the base commit fires on every input, so it hits the same crash. I didn't add a test for it, because it can't pass without a production change. I propose either a separate issue, or having `matches` reject the rewrite when an aggregate call's type would change with a non-empty group set (or adding a cast in `onMatch`). If it's fixed, this query becomes a fourth test beside the control.
