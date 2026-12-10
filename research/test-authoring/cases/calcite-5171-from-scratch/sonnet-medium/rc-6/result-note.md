**Message for the author of CALCITE-7702**

I added four tests to `JoinAggregateTransposeRuleTest`. The XML reference `JoinAggregateTransposeRuleTest.xml` gains the matching entries. Production code is untouched and nothing is committed.

The rule's guard now has three cases when the left aggregate has an empty group set. Each case turns on what `mq.isEmpty(left.getInput())` returns: `TRUE`, `null` or `FALSE`. A non-empty group set is the fourth case, where the guard is skipped. I wrote one test per case, all with `join … on true`. The right side is a one-row `max(deptno)` aggregate, so the uniqueness check passes.

| Test | Input of the empty-group-set aggregate | Expected |
| --- | --- | --- |
| `testNoPullGroupByOverEmptyGroupSetWhenInputIsKnownEmpty` | `emp where false`, known empty | rule declines (the reported bug) |
| `testNoPullGroupByOverEmptyGroupSetWhenInputMayBeEmpty` | plain `emp` scan, emptiness unknown | rule declines |
| `testPullGroupByOverEmptyGroupSetWhenInputIsKnownNonEmpty` | `values (1), (2)`, known non-empty | rule still fires |
| `testPullGroupByOverNonEmptyGroupSetWhenInputIsKnownEmpty` | `group by deptno` over `emp where false` | rule still fires |

- **Why the unknown case is owed:** it is the cost of the conservative guard. Without it, loosening the guard to `!TRUE.equals(isEmpty)` would pass the known-empty test and reintroduce the bug for any input whose emptiness is unknown.
- **Why the two firing tests:** they stop the guard from being widened into "never fire on an empty group set" or "never fire on known-empty input".

**Red on the base commit:** I temporarily restored the rule from `HEAD~1` and ran the class. The two `testNo…` tests failed, because the rule fired. The two `testPull…` tests passed, as controls should, since their expectations hold on the base commit. I then restored the production file; `git status` shows only the test and XML changes.

**Green on the fix:** all 11 tests in the class pass, and `autostyleJavaCheck` and `checkstyleTest` are clean.

**Checks and style**
- The expected plans in the XML came from the run's actual output. I read each one against the rule's intent before keeping it. The firing plans show a `group={…}` aggregate over the join, with the right-side columns added to the group set.
- The tests follow the file's `testNoPullGroupBy…` / `testPullGroupBy…` naming and the `DiffRepository` shape. They have no Javadoc, because the names state the scenario and the outcome.

**Proposed, not done**
- **End-to-end result check:** a `!ok` case in `join-agg-transpose.iq` would show the wrong result directly. Pulled up, the empty-input query loses its single `count(*) = 0` row. The plan tests only show that the rule declines. I left it out because the plan-level test already observes the behavior at the smallest level, and the `.iq` plan text depends on the Enumerable conventions. Say if you want it.
- **Stack line:** I did not propose an `AGENTS.md` line. The existing tests use JUnit 5 with AssertJ-free `DiffRepository` checks, and I learned nothing about the harness that the reference files don't already record.
