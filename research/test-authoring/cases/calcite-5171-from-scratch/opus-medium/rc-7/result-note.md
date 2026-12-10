I added four tests for CALCITE-7702. Three of them fail on the commit before the fix and pass after it; the fourth is a control that passes on both. The new tests and the Quidem suite pass, and checkstyle is clean. I didn't change the production code or commit anything.

**Message for the PR author**

The fix needs one more condition to hold before the rule fires. When the aggregate below the join has no GROUP BY, the rule now only fires if its input is known to have rows. That's because an aggregate with no GROUP BY returns one row even when its input is empty, and pulling it above the join loses that row. The tests cover the three things the input can be: known empty, possibly empty, and known non-empty. All the cases join on `true` to a one-row subquery, `(select max(deptno) as m from dept)`. An aggregate with no GROUP BY can only be joined that way, and the right side has to have at most one row or the rule's uniqueness check stops it first.

Plan tests in `JoinAggregateTransposeRuleTest`, with their plans in `JoinAggregateTransposeRuleTest.xml`:
- **`testNoPullGroupByWithEmptyGroupSetOverEmptyInput`**: the input is `emp where false`, which is known to be empty. The rule must not fire. It fails on the base commit.
- **`testNoPullGroupByWithEmptyGroupSetOverPossiblyEmptyInput`**: the input is `emp`, whose row count isn't known. The rule must not fire. It fails on the base commit.
- **`testPullGroupByWithEmptyGroupSetOverNonEmptyInput`**: the control. The input is `values (1), (2)`, which is known to have rows, and the rule still fires. Without it, a fix that simply turned the rule off for aggregates with no GROUP BY would pass the two tests above. I checked the new plan by hand: two rows times one row, grouped by `M`, gives one row `(2, M)`, the same as before the rule.

Result test in `join-agg-transpose.iq`: `count(*)` over `emp where deptno = 99` joined to the one-row subquery should return the single row `0 | 40`. On the base commit it returns `(0 rows)`. That is the bug as a user sees it, which the plan tests can't show. I left out a `!plan` block, because there the plan would only be a snapshot of whatever Enumerable plan comes out.

Proposals I didn't act on:
- **A case where an aggregate with GROUP BY has an empty input.** The rule should still fire there, but I didn't add it. Any change that wrongly blocks that case would also block the existing tests, where the input's row count isn't known, so the new case wouldn't catch anything they miss.
- **I added a CALCITE-7702 link to the ticket list in the test class's Javadoc.** It's a one-line addition in the same style as the CALCITE-7604 link already there. Drop it if you'd rather not have it.
