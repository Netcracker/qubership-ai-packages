The tests for CALCITE-7702 are written, and they pass on the fix and fail on the code before it. I haven't committed anything or touched production code.

**Tests added**

I added three tests to `core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java`. The matching plans went into `JoinAggregateTransposeRuleTest.xml`. I checked each plan by hand before keeping it.

- `testNoPullGlobalAggregateWhenInputMayBeEmpty` joins `select count(*) from emp` to a single-row aggregate `on true`. It expects the rule to leave the plan unchanged. This is the reported bug: the pull-up used to lose the row the global aggregate returns on empty input.
- `testNoPullGlobalAggregateWhenInputIsEmpty` does the same with an input that is `where false`, so the aggregate really does see no rows.
- `testPullGlobalAggregateWhenInputIsNeverEmpty` uses `(values (1), (2))` as the aggregate's input. It checks that the rule still fires and that the new plan is right: `group={1}`, `COUNT()` over the Values and the right-hand aggregate.

The third test is the control. It differs from the first two only in that the input is known to be non-empty. Without it, the two "unchanged" tests would also pass if the rule never fired for a global aggregate.

The grouped aggregates the rule already handled are covered by the existing tests, which I left alone.

**Runs**

- With the fix, the class passes (10 tests).
- With the production file restored to `HEAD~1` for one run, the two "unchanged" tests fail because the rule rewrites the plan. I restored the fix straight after.

**Proposed and not done**

- **Quidem test:** the class comment says unit tests are kept aligned with end-to-end Quidem tests. A `.iq` case would check that the query's result is unchanged, which a plan-shape test can't. I didn't write one.
- **Weaker empty-input case:** `testNoPullGlobalAggregateWhenInputIsEmpty` uses `LogicalFilter(false)`, which the metadata may not report as known empty. The rule therefore leaves it alone for the same reason as the "may be empty" case. I didn't check what `mq.isEmpty` returns for it. A genuinely `Values`-empty input would pin the "known empty" branch more precisely.

I didn't run a mutation tool.
