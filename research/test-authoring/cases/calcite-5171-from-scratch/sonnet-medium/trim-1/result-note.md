I added three tests to `JoinAggregateTransposeRuleTest`, with their reference plans in `JoinAggregateTransposeRuleTest.xml`. I didn't change the production code or commit. The full test class and the `RelOptRulesTest` and Quidem suites pass with your fix.

CALCITE-7702 stops the rule from pulling a `group=[{}]` aggregate above the join unless its input is known non-empty. Pulling it up turns the aggregate into a group-by, which returns no row over an empty input. The scalar aggregate used to return one row. All three tests join on `true` against a one-row scalar aggregate (`min(dname)` over `dept`).

- **`testNoPullEmptyGroupSetAggregateOverEmptyInput`:** the left side is `count(*)` over `emp where false`, so the input is known empty. It must be left unchanged. This is the reported symptom.
- **`testNoPullEmptyGroupSetAggregateOverPossiblyEmptyInput`:** the left side is `count(*)` over plain `emp`, whose emptiness is unknown. It must be left unchanged. Without it, a guard written as `isEmpty != TRUE` would pass the first test. It would still pull up over an input that might be empty.
- **`testPullEmptyGroupSetAggregateOverNonEmptyInput`:** the left side is `count(*)` over `values (1), (2)`, known non-empty. The rule must still fire. This stops the guard from becoming "never pull up a scalar aggregate". I checked the expected plan by hand: two rows joined to one row, grouped on that row's column, give one group with a count of 2.

I ran the tests on the base commit by temporarily reverting your hunk, and restored it afterwards. Both "unchanged" tests failed there: the rule fired and produced `LogicalAggregate(group=[{1}], CNT=[COUNT()])`. With the fix, all three pass. The control passes on both commits, which is its job.

Left untested or not done:
- **End-to-end test:** a case in `sql/join-agg-transpose.iq` would show that the result still has a row (`cnt = 0`). I didn't add one, because the three plan tests already observe the bug at the same level as the neighbouring tests. I can add it if you want a result-level check.
- **Other ways the input can be known non-empty:** the fix accepts any input whose minimum row count is above zero, and I only covered `VALUES`. I didn't add a case for other operators.
- **Stack line:** I'm not proposing one. The existing tests give the stack: JUnit 5, with the repository's plan-comparison fixture, one scenario per test.
