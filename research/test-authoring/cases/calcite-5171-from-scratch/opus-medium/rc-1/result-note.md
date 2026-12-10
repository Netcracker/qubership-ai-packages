I added four tests for CALCITE-7702 and committed nothing. Three of them fail on the base commit and all pass with the fix. Checkstyle and autostyle pass. Along the way I found a crash on the path the fix newly allows (point 3 below), which I left alone.

### Message for the author

**Tests added**

The rule the bug broke is this: an aggregate with no GROUP BY returns one row even when its input is empty. So the rule may pull it above the join only when that input is known to have at least one row. The cases below cover the three answers the row-count metadata can give for the aggregate's input.

In `JoinAggregateTransposeRuleTest` (plans in `JoinAggregateTransposeRuleTest.xml`), each query joins `on true` to `(select count(*) as cnt from dept)`. That right side has at most one row, so it passes the uniqueness guard and the new check is what decides:

- **`testNoPullAggregateWithoutGroupByWhenInputMayBeEmpty`**: input is `emp where sal > 10000`, which may or may not be empty. The plan must stay unchanged. On the base commit the rule fired.
- **`testNoPullAggregateWithoutGroupByWhenInputIsEmpty`**: input is `emp where false`, known to be empty. The plan must stay unchanged. On the base commit the rule fired.
- **`testPullAggregateWithoutGroupByWhenInputIsNonEmpty`**: input is a two-row `VALUES`, known to have rows. The rule must fire. This one passes on both commits; it fails if the new check turns into "never fire without GROUP BY". I checked the new plan by hand: the count over 2 rows joined to 1 row, grouped by `CNT`, is still 2.

In `sql/join-agg-transpose.iq`, I added one end-to-end query (the "may be empty" case above). It shows the bug as users see it: the correct answer is one row (`0 | 4`), and on the base commit the query returns `(0 rows)`. I checked only the result, not the plan, because the result is what the bug got wrong.

The existing tests already cover aggregates that have a GROUP BY, whose input emptiness doesn't matter.

**Proposed, not done**

1. **The path the fix newly allows crashes when the aggregate uses `SUM`.** My first version of the "known to have rows" test used `sum(sal)` and failed in `onMatch` with:
   ```
   Cannot add expression of different type to set
   TOTAL_SAL: INTEGER -> INTEGER NOT NULL
   ```
   Without GROUP BY, `SUM` is nullable, because it returns null on empty input. Once the rule adds group keys, `RelBuilder.aggregate` infers it as `NOT NULL`. This also crashed before the fix, since the old check let the same query through. `MIN` and `MAX` should hit it too, though I didn't try them. The test uses `COUNT(*)` to avoid it.

   I think this belongs in this PR or a follow-up JIRA: keep the original aggregate call types (for example by casting in the top project), or don't fire when a call's type would change. Once that's fixed, a `SUM` case should be added beside the `COUNT(*)` one.
2. The old comment in `matches` says the join keys must reference group-by columns "to ensure row elimination removes whole groups". With no GROUP BY, that holds only when there are no join keys at all. All of these tests rely on that (`on true`), and the code allows nothing else, so this is just an observation.
