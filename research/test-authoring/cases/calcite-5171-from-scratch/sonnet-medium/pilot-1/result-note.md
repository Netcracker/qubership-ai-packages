I added three tests for CALCITE-7702 to `JoinAggregateTransposeRuleTest` and its reference XML. They pass with the fix. With the fix reverted, the two no-pull tests fail. I did not touch production code or commit.

**Tests added** (in `core/.../test/JoinAggregateTransposeRuleTest.java`, `planBefore`/`planAfter` in `JoinAggregateTransposeRuleTest.xml`):

- **`testNoPullGlobalAggregateOverKnownEmptyInput`** is the bug's symptom. A global aggregate (`sum(sal)`) over `limit 0` returns one row, but pulling it above the join would return none. The input is known empty (`isEmpty` is true), and the rule must leave the plan unchanged.
- **`testNoPullGlobalAggregateOverInputOfUnknownEmptiness`** covers a global aggregate over a plain `emp` scan. The fix requires the input to be known non-empty, so this unknown case must also stay unchanged. The first test alone would pass even if the fix only handled known-empty inputs.
- **`testPullGlobalAggregateOverKnownNonEmptyInput`** shows the rule still fires for a global aggregate over `values (1), (2)`. Without it, the two negative tests would also pass if the rule never matched a global aggregate. The new `planAfter` is derived by hand: the join gives 2 rows, grouped by `CNT`, so `COUNT()` is still 2. The reference is not just pasted output.

In all three, the right side is `select count(*) from dept` joined `on true`. That is the one shape where the join has an empty key set, which is how the global aggregate reaches the check.

**Red/green:**
- With the fix, all 10 tests in the class pass.
- With `JoinAggregateTransposeRule.java` reverted to `HEAD~1`, the two no-pull tests fail on the `planAfter` assertion, because the rule produced a transformed plan. The non-empty test stays green, as expected for a control.
- I restored the rule file afterwards, and `git status` shows only the two test files changed.

**Proposed, not done:**
- **A second bug on the same path.** My first positive control used `sum(x)` and failed inside the planner. The pull-up changes `TOTAL` from `INTEGER` to `INTEGER NOT NULL` ("Cannot add expression of different type to set"). A global `SUM` over non-empty input is still nullable in the original plan, but the rewrite groups by a key and loses that. That is a real defect in `onMatch`, outside this fix. I used `count(*)` for the control instead, and I did not add a test for the `SUM` case. I suggest a follow-up JIRA, or a fix here that either casts the type back or skips global aggregates entirely. If the rule is meant to skip them, this fix's condition could be simpler.
- **No Quidem test.** `join-agg-transpose.iq` could get an end-to-end case with result rows. I didn't add one, since the plan-level test already observes the defect in the small test.
- **No `AGENTS.md` stack line.** I read the JUnit 5 reference and found no stack line in the repo. The test file's imports are `org.junit.jupiter`, and its checks go through Calcite's own `RelOptFixture`/`DiffRepository` harness. I established no new fact about that harness, so I propose no line.
