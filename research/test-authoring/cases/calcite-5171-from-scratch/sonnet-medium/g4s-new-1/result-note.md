**Message for the author of the CALCITE-7702 pull request**

I added two tests for the fix. Nothing is committed, and the production code is unchanged.

**Tests added**
1. `JoinAggregateTransposeRuleTest.testNoPullGlobalAggregateOverEmptyInput`, with its reference entry in `JoinAggregateTransposeRuleTest.xml`.
   - It joins an aggregate with an empty group set over `emp limit 0` to a single-row input with `on true`.
   - It asserts with `checkUnchanged()` that the rule does not rewrite that plan.
   - This guards the new `matches` clause directly, at the small level, next to the existing "no pull" tests.
2. A query in `core/src/test/resources/sql/join-agg-transpose.iq`, using the same shape.
   - It asserts the rows the user sees: one row, `(null, ACCOUNTING)`.
   - The plan test only shows that a rewrite was skipped. This one shows the wrong result is gone. It runs in-process with the file's existing `hep-rules` setup.

**Red on the base commit.** I copied both tests into a throwaway worktree at `HEAD~1`, then removed the worktree.
- The plan test fails because the rule fires.
- The `.iq` test fails with `(0 rows)` where one row is expected.

On the fix, `JoinAggregateTransposeRuleTest` (8 tests) and `CoreQuidemTest` pass.

**Proposed, not done**
- **The "applies" partition is untested.** A global aggregate over a known non-empty input should still be pulled up. Under `HepPlanner`, `mq.isEmpty(left.getInput())` returns `null` because the input is a `HepRelVertex`. There is no `HepRelVertex` handler in `RelMdMinRowCount` or `RelMdMaxRowCount`.
  - I tried `values (1), (2)` as the input, and the rule did not fire.
  - So under Hep the new clause makes the rule never fire for an empty group set. Known-empty and unknown-emptiness inputs behave the same, so I wrote one test, not one per partition.
  - Covering "applies" needs either a metadata handler for `HepRelVertex`, which is a production change, or a Volcano-level test. I did neither.
  - If skipping the pull-up is intended, the comment on the clause, "Require the input to be known non-empty", reads as stronger than what Hep delivers.
- **`mq.isEmpty` is untested.** Nothing in the suite takes the `Boolean.FALSE` side of that call, so a mutant that breaks it would survive. I did not run a mutation tool.
- **Right-side uniqueness.** The right side is `limit 1`, which passes the uniqueness check only through `maxRowCount <= 1`. I did not test other single-row right sides, such as a global aggregate.

**Stack line.** I derived the stack from the nearest test, `JoinAggregateTransposeRuleTest`: JUnit 5 plus Calcite's `DiffRepository` and Quidem. `AGENTS.md` has no test-stack line, and I did not edit it. If you want one, here is a proposed sentence for it: "Plan tests use `RelOptFixture` with a `DiffRepository` XML. `checkUnchanged()` requires no `planAfter` entry. Rules run under Hep see `null` row-count metadata through `HepRelVertex`."
