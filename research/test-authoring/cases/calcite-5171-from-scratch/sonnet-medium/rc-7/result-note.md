I added tests for CALCITE-7702 and left them uncommitted, with the production code unchanged. Both `JoinAggregateTransposeRuleTest` (10 tests) and `CoreQuidemTest` (46 files) pass on the fix.

**What I added**

In `JoinAggregateTransposeRuleTest.java`, with reference plans in `JoinAggregateTransposeRuleTest.xml`:
- `testNoPullGroupByWithEmptyGroupSetOverPossiblyEmptyInput`: `count(*)` over `emp where empno < 0`, joined on `true` to a one-row aggregate. The rule must not fire, because the aggregate still returns one row and the pulled-up group by would lose it. This is the reported symptom, and it fails on the base commit because the rule fired there.
- `testNoPullGroupByWithEmptyGroupSetOverEmptyInput`: the same shape over `emp where false`, where the input is known to be empty. The rule must not fire. Nothing in the repository tests the `Boolean.FALSE.equals(mq.isEmpty(...))` side of the guard, which this case is meant to exercise.
- `testPullGroupByWithEmptyGroupSetOverNonEmptyInput`: `count(*)` over `values (1), (2)`, which is known non-empty. The rule must still fire. This is the guard's other side, so a fix that disabled the rule for every empty group set would fail here.

In `join-agg-transpose.iq`, the same symptom run end to end with the hep rules: it must return `0 | 40`. On the base commit it returned `(0 rows)`, so the plan tests only show a different plan while this one shows the lost row.

**Why these cases**
- **Rule the bug broke:** a rule that moves an aggregate must keep the aggregate's row on empty input.
- **Partitions:** the input is possibly empty, known empty, or known non-empty. Non-empty group sets were already covered by the existing tests. A non-empty group set over a possibly-empty input is the only case the fix leaves alone.
- **Layout:** each case is its own test, and the empty-input case and its control are separate tests because each is a separate planner run.

**Checks**
- On the base commit, the `Boolean.FALSE.equals(mq.isEmpty(...))` side of the guard is not exercised, so the other two plan tests would not have caught a regression there by themselves.
- I recorded the plans by hand-reviewing them. I derived the `0 | 40` result from the specification, not from the code's output.
- The base-commit runs used a temporary git worktree, now removed.

**Proposed, not done**
- I found no `mq.isEmpty` metadata test for the case where the input is a filter that is not constant-folded. The new tests only rely on it indirectly.
- I did not add a stack line to `AGENTS.md`. The existing neighboring tests already show JUnit 5 with `DiffRepository` XML, so there was nothing new to record.
