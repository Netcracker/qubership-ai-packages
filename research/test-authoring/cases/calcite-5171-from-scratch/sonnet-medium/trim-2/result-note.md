Review message for the pull request author:

**Tests added** (`JoinAggregateTransposeRuleTest.java` and its reference `JoinAggregateTransposeRuleTest.xml`, beside the unit's existing plan tests):

The fix only lets `JoinAggregateTransposeRule` fire on an empty group set when the input is known non-empty. So the cases split on what is known about that input. Each query is `count(*)` over the input, cross-joined with a one-row `VALUES`. The inputs differ only in what the planner knows about their emptiness.

- `testNoPullGroupByWithEmptyGroupSetOverEmptyInput`: the input is `emp where false`. The rule must leave the plan alone, because the aggregate still returns one row (count 0) and the pulled-up form returns none. This is the reported symptom.
- `testNoPullGroupByWithEmptyGroupSetOverInputOfUnknownEmptiness`: the input is `emp`, where `mq.isEmpty` is null. The rule must not fire. This covers the "require known non-empty" half of the guard, which the first case does not.
- `testPullGroupByWithEmptyGroupSetOverNonEmptyInput`: the input is `values (1), (2)`. The rule must still fire, and the pulled-up plan is checked.

Plan-level tests are the smallest level that sees this. The existing group-set tests already cover the non-empty group set that the guard leaves alone.

**Evidence run:**
- All 10 tests in the class pass with the fix.
- With the production guard temporarily reverted to the base version, the two "does not apply" tests fail and the "still applies" test stays green. I restored the production file, and `git status` shows only the two test files changed.

**Proposed, not done:**
1. **A Quidem result test.** An `.iq` case in `join-agg-transpose.iq` would show the wrong row count end to end (`count(*)` over an empty input, cross-joined with a one-row right side). I held back because the plan tests already pin the rule's behavior, and the end-to-end check mostly repeats it.
2. **A separate defect I hit while writing the control.** With `sum(x)` instead of `count(*)` over `values (1), (2)`, the rule fires and the planner then asserts. After the pull-up, `SUM` becomes `INTEGER NOT NULL` where the original was nullable, so the rewritten plan has a different row type. The guard doesn't cause this. It affects any empty-group-set aggregate with a nullable result over a known non-empty input, and the base code has it too. I used `count(*)` so the control isn't hiding it. This probably needs its own ticket and a test, which I did not add.
3. **No stack line proposed.** The test stack is already clear from the neighboring tests: JUnit 5 engine and assertions, with DiffRepository plan files.
