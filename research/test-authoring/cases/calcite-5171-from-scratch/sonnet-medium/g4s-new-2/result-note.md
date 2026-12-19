I added two plan tests and two result checks for the `JoinAggregateTransposeRule` fix. They pass on the fix and fail on the base commit. I couldn't test the rule firing on a known non-empty input, so that case is untested. No production code is changed and nothing is committed. The base-commit check used a temporary swap of the rule file, restored afterwards, and `git status` shows only the three test files modified.

**Tests added**
- `JoinAggregateTransposeRuleTest.testNoPullGlobalAggregateOverEmptyInput` (plus the reference plan in `JoinAggregateTransposeRuleTest.xml`):
  - It joins `select sum(sal) from emp where false` to a global `min(dname)` aggregate on `true`, and asserts the plan is unchanged.
  - A global aggregate always returns one row, and pulling it up through the join loses that row. This is the case the fix targets.
- `testNoPullGlobalAggregateOverInputOfUnknownEmptiness`: the same shape with `from emp`, whose emptiness the metadata can't establish. It asserts the plan is unchanged, because a table that is empty at run time would hit the same bug.
- `join-agg-transpose.iq` has two new queries, the same two shapes, and they assert the result rows.
  - The empty-input query must return one row (`null`, `ACCOUNTING`).
  - The `emp` query returns `29025.00`, `ACCOUNTING`.

**Base-commit run**
- Both plan tests fail on the base commit, because the rule fires and rewrites the plan.
- The empty-input `.iq` query also fails there, but not with a lost row. The planner can't implement the rewritten plan and throws "not enough rules to produce a node". Either way it's the same defect.
- The `emp` `.iq` query is not red on base: its result is the same either way, so it serves as a control that the guard doesn't over-block a table that is in fact non-empty.

**Proposed, not done**
- **No test where the rule fires on a global aggregate.** Under the Hep planner the aggregate's input is a `HepRelVertex`, and no min-row-count handler sees through it, so `mq.isEmpty` returns null. I tried a `VALUES` input and the rule didn't fire. A test that the rule still fires over a known non-empty input would need the Volcano planner, which is cost-dependent. I dropped that draft.
- **The fix also changes behaviour under Hep.** Under Hep, the rule can no longer fire for any global aggregate. Teaching the min-row-count handlers about `HepRelVertex`, as `RelMdCollation` and `RelMdAllPredicates` already do, would make that case testable. It would also let the two "unchanged" plan tests keep passing for the right reason. That is a production change, so I left it for you to decide.
- **No stack line proposed.** The module's tests are JUnit 5 with Hamcrest-style `DiffRepository` checks, and I learned nothing about the harness that isn't already documented.
