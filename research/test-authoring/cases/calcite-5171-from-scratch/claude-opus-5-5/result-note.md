I added four tests and changed no production code. Nothing is committed. All new tests pass with the fix. With the rule restored to the version before the fix, the three regression tests fail and the control still passes. Checkstyle and autostyle are clean.

Here is the message for the pull request author:

---

**Tests for [CALCITE-7702]**

The fix adds one condition to `JoinAggregateTransposeRule.matches`: when the aggregate groups by nothing, the rule fires only if the metadata query says the aggregate's input is known non-empty. That metadata answer can be "empty", "unknown" or "non-empty". Before the fix the rule fired in all three cases; now it fires only for "non-empty". That makes two cases whose outcome the fix changes, plus one control that must keep firing. Aggregates that group by at least one column are already covered by the existing tests, which pass unchanged.

**Plan tests (smallest level), in `JoinAggregateTransposeRuleTest` and its `.xml`, one method per case like the tests around them:**
- `testNoPullGroupByWhenGroupSetEmptyAndInputMayBeEmpty`: `count(*)` over `emp where deptno = 99`, cross-joined with `(values 1)`. Emptiness is unknown, so the plan must stay unchanged.
- `testNoPullGroupByWhenGroupSetEmptyAndInputIsEmpty`: the same query, but the input is `emp limit 0`, which is known to be empty. The plan must stay unchanged.
- `testPullGroupByWhenGroupSetEmptyAndInputIsNotEmpty` (the control): the input is `(values 1, 2)`, which is known to be non-empty, so the rule must still fire. I checked the resulting plan by hand: grouping by `x` gives one row with `C=2`, the same as the original query.

**End-to-end test, in `sql/join-agg-transpose.iq`:** the "may be empty" query, with its result and its plan. A plan test only shows that the rule no longer fires. This one shows the symptom the ticket reports: a row that went missing.

**Red on the base commit:** I restored the rule to the version before the fix and ran the tests. Both new "no pull" tests fail, because the rule fires and the plan changes. The `.iq` test fails like this:
```
< | 0 | 1 |
< (1 row)
> (0 rows)
```
The control passed with the old rule too, as it should.

**Proposed, not done:**
- I couldn't find an input over `emp` that the metadata reports as known non-empty. So the control uses `(values 1, 2)`, and it differs from the regression case in the input's source as well as its emptiness.
- `AGENTS.md` doesn't say which test tools the repository uses. I suggest adding a line such as: `Tests: JUnit 5 engine; RelOptFixture/DiffRepository XML and Quidem .iq for planner rules; Hamcrest and JUnit 5 assertions.` I didn't edit the file.
