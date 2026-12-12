Both new tests fail on the base commit and pass on the fix. The production file is restored and nothing is committed.

**Message for the author of CALCITE-7702**

The guard you added in `JoinAggregateTransposeRule.matches` had no test. I added three, all small except the last:

1. `JoinAggregateTransposeRuleTest.testNoPullGroupByWithEmptyGroupSetOverPossiblyEmptyInput`
   - **What it checks:** a `sum(sal)` over `emp where deptno = -1`, with no group keys, joined to `count(*)` over `dept` on `true`. The rule must leave the plan unchanged, because the aggregate still returns its one row on empty input.
   - **Red on the base commit:** the rule fired and pulled the aggregate above the join (`LogicalAggregate(group=[{1}] …)`). It is green after your fix.
   - **Reference file:** `JoinAggregateTransposeRuleTest.xml` has the new entry.
2. `JoinAggregateTransposeRuleTest.testPullGroupByWithEmptyGroupSetOverNonEmptyInput`
   - **What it checks:** the same shape over `values (1), (2)`, whose input is known to be non-empty. The rule must still fire. Without it, the first test would also pass if the guard rejected every empty-group aggregate.
   - **Expected plan:** I checked the new plan by hand and it is equivalent. I used `count(*)` here, not `sum`, because of the problem described under "Proposed, not done".
3. A case in `core/src/test/resources/sql/join-agg-transpose.iq`, which runs the query end to end and checks the result, not just the plan.
   - **What it checks:** the same query as test 1 must return one row, `(null, 4)`.
   - **Red on the base commit:** it returned `(0 rows)`.
   - **Why a medium test:** the bug shows as a lost row, and the plan test can't show that.

I ran `JoinAggregateTransposeRuleTest` (9 tests) and `CoreQuidemTest` (46 tests), and both pass.

**Proposed, not done**
- **Open defect, not fixed.** An empty-group aggregate over known non-empty input can still be pulled up when its result type is nullable. Using `sum(x)` over `values (1), (2)`, the rule fails with `Type mismatch: TOTAL: INTEGER -> INTEGER NOT NULL`. The pulled-up grouped aggregate gives a `NOT NULL` type, so the output type changes. Your guard doesn't cause this. I left it out of the tests and made no production change. It needs a separate ticket. Either the rule should also decline in that case, or the type should be restored.
- **Not covered:** right-side commute. The empty-group case is covered only with the aggregate on the left. The existing right-side test relies on `JOIN_COMMUTE`, and I didn't add an empty-group copy of it.
- **No stack line proposed.** The stack is JUnit 5 with `RelOptFixture` and `DiffRepository`, and `AGENTS.md` doesn't record that. I established no new fact about the harness, so there is nothing to propose.
