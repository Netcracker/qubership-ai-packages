**Message for the author of CALCITE-7702**

I added three tests to `JoinAggregateTransposeRuleTest`. They run on JUnit 5, in the file's existing `RelOptFixture` and DiffRepository style. The reference plans are in `JoinAggregateTransposeRuleTest.xml`. Nothing is committed, and production code is untouched.

**Tests added**
- `testNoPullGlobalAggregateWhenInputMayBeEmpty` joins `sum(sal)` over `emp where sal > 1000` (an empty group set, input not known non-empty) to `(select count(*) from dept)` on `true`. The rule must leave the plan unchanged.
- `testNoPullGlobalAggregateWhenInputIsEmpty` is the same join with `where false`, so the input is known empty. The rule must leave the plan unchanged.
- `testPullGlobalAggregateWhenInputIsNonEmpty` joins `count(*)` over `values (1), (2)` (known non-empty) to the same one-row right side. This case checks that the guard doesn't switch the rule off for global aggregates altogether, and it asserts the pulled-up plan.

`sum(sal)` over `where false` returns one NULL row, and the pulled-up form returns no rows. Without the guard, the two no-pull tests would let the rule rewrite that plan.

**Evidence**
- On the parent commit (`HEAD~1`, checked in a throwaway worktree that I've removed), both no-pull tests fail and the control passes.
- With your fix, all 10 tests in the class pass.

**Proposed, not done**
- **Separate defect with the same shape:** `sum(x)` over `values (1), (2)`, joined the same way, passes your guard and then fails in the rule. The pulled-up plan types `TOTAL` as `INTEGER NOT NULL` where the original is `INTEGER`, and the planner asserts "Cannot add expression of different type to set". I used `count(*)` in the control to avoid it and left it out of scope. It deserves its own ticket.
- **Possible gaps I did not test:**
  - No test of a global aggregate with other aggregate functions beyond `count(*)`.
  - No test of the join-commuted (right-side) path with an empty group set.
  - The grouped-aggregate path is covered by the existing tests.
- **Level:** all three tests are small, with no process boundary involved, so no larger test is owed.

No stack line needs adding to `AGENTS.md`. The file's imports gave me the stack, and the only fact I learned about the harness (how DiffRepository reports a missing reference plan) isn't one the skill asks to record.
