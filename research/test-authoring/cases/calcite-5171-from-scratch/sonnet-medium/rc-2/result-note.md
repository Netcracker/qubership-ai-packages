I added two tests for CALCITE-7702. Both were red on the parent commit and are green with your fix. The production code is untouched and nothing is committed.

**Tests added**
- **`JoinAggregateTransposeRuleTest.testNoPullGlobalAggregateOverPossiblyEmptyInput`** (plus its reference entry in `JoinAggregateTransposeRuleTest.xml`). It joins a global `SUM` over `emp where sal > 100000` to a single-row `MAX` on `true` and asserts the plan is unchanged. This is the case your guard blocks: an empty group set on an input that isn't known to be non-empty. On the parent commit the rule fired and moved the aggregate above the join, so the test failed on the plan diff.
- **A new case in `sql/join-agg-transpose.iq`** with the same query. It asserts one row, `NULL | 40`. On the parent commit it returned `(0 rows)`, which is the reported non-equivalence. I'd keep it because it checks the result rather than the plan shape.

I ran both on a throwaway worktree of the parent commit with these test files copied in. I ran `JoinAggregateTransposeRuleTest` and `CoreQuidemTest` on this tree: 54 tests, 0 failures.

**Proposed, not done**
- **No test for the branch that still fires.** The new `Boolean.FALSE.equals(mq.isEmpty(...))` branch has no test where a global aggregate over a known non-empty input is pulled up. I tried `(values (1), (2))` under `HepPlanner`, and the rule did not fire. The aggregate's input there is a `HepRelVertex`, and the metadata handlers have no case for it. `isEmpty` returns `null` there, so the "known non-empty" branch is unreachable under Hep, which is also what `.iq` files use through `hep-rules`. A test of that branch needs `withVolcanoPlanner` and the Enumerable rules, and its expected plan would be cost-chosen and brittle. I left it out. Teaching the metadata about `HepRelVertex` would make the branch testable under Hep; that is a production change, so I didn't make it.
- **Grouped aggregates are unchanged.** The existing grouped-aggregate tests are the controls for them, since they show the rule still fires when the group set is non-empty.
- **Stack line.** `AGENTS.md` has no test-stack line. The tests use JUnit 5 and Calcite's own `RelOptFixture` and Quidem harnesses, and I didn't propose a line.
