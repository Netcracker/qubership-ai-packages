## Item 1 — Comments consistent with the code and with each other

- **Scope the explanation of the new guard.** “Pull-up adds group keys” at `JoinAggregateTransposeRule.java:110` assumes that the right input has columns. The rule keeps the group set empty when the right input has zero columns. “Require the input to be known non-empty” also leaves the reader to recover the empty-group-set condition from the code. State that right-input columns become grouping keys and can cause the empty-input row to disappear. State explicitly that the metadata requirement applies to aggregates with empty group sets. This addresses the truth condition and imperative wording in `english-developer-style` §4.

The three added test Javadocs describe their respective assertions. The inline comment gives a reason specific to this call site beyond the contract of `RelMetadataQuery.isEmpty`. The terms are established in Calcite.

## Item 2 — Claimed cases covered

| Claimed case | Test |
| --- | --- |
| Empty aggregate input and empty group set. Keep the aggregate below the join. | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` |
| Empty aggregate input and empty group set. Preserve the one result row, `(0, 10)`, through the join. | `join-agg-transpose.iq:78`, “Tests that the rule preserves a row from an aggregate with an empty group set” |
| Empty group set and unknown input emptiness. Keep the aggregate below the join. | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| Empty group set and input proven non-empty. Retain the eligible pull-up. | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` uses one-row `VALUES` and checks the rewritten `COUNT(*)` plan. |

No additional behavior hunk surfaced in the specified review range. The title and description were supplied as the task statement. The PR target merge base was unspecified, so the PR-specific check compared the claims with the reviewed tree.

## Item 3 — Boundaries, partitions, and the negative control

The rule must preserve both rows and output types when it moves a simple aggregate across an eligible inner join. The relevant axes are the presence of grouping keys, what metadata knows about the left aggregate input, whether a matching right row exists, whether the right input contributes grouping columns, and whether the aggregate’s return type depends on the presence of an empty grouping set. The three new methods exercise empty, unknown, and non-empty metadata for the global `COUNT(*)` case. The single-row `VALUES` case and the existing grouped-aggregate transpose cases provide controls expected to pass on the base by inspection.

- **Cover the empty-input case with grouping keys.** At `JoinAggregateTransposeRuleTest.java:168` the new empty-input test has no grouping keys. Add a case with `WHERE FALSE GROUP BY emp.deptno` on the left and a unique right-side equijoin on `deptno`. Check that transposition still applies and the result stays empty. This exercises the grouping-key boundary when metadata proves the left input empty (`test-authoring` §4).
- **Cover a right input that contributes grouping columns but produces no rows.** At `JoinAggregateTransposeRuleTest.java:190` the new positive control joins a one-row aggregate input to a right input with a matching department. Add a known non-empty aggregate input joined on `TRUE` to an empty, one-column `LogicalValues`. Check that the rule can transpose and that the join returns zero rows. This covers the zero-row boundary on the right (`test-authoring` §4). Item 7 covers the separate zero-column path and return-type cases.

## Item 3a — Level, placement, and the environment

None. The three planner checks use the existing in-process SCOTT fixture beside the other rule tests, and the Quidem query adds a result check in the existing script.

## Item 4 — Names by content, not by position

None. The new Java and XML case names identify the group set and input condition, and the Quidem comment names the behavior checked.

## Item 5 — The failure report

None. `RelOptFixture.java:419` compares the actual and expected plans via Hamcrest, `DiffRepository.java:522` compares snapshot strings via JUnit, and the Quidem case compares the query output with its expected result.

## Item 6 — What the writer says it verified

The supplied description and commit do not record a red run on the base or a mutation verdict.

## Item 7 — Siblings of the change

- **A global `COUNT(*)` can produce an extra row with an empty zero-column right input.** In `JoinAggregateTransposeRule.java:112` and `:154`, use an aggregate over one row on the left and an empty zero-column `LogicalValues` on the right, joined on `TRUE`. Metadata proves the left input non-empty and reports empty-key uniqueness for the right `Values` (`RelMdColumnUniqueness.java:437`). The original join returns zero rows. The rule adds zero grouping keys, so the rewritten global aggregate over the empty join returns one row with count zero. Before commit, require proof that the right input is non-empty when a global aggregate stays global, or document the path and input as an open defect. Add a planner regression using a zero-field row type (`test-authoring` §4).
- **The eligible global `SUM` path can fail on a return-type mismatch.** At `JoinAggregateTransposeRule.java:166` and `:196`, a global `SUM(n)` over non-null integer values `(1), (2)`, joined on `TRUE` to one row with a column, passes the new guard. The original `SUM` is nullable. `RelBuilder.java:4807` re-infers the call after the rule adds the right-side grouping key, so `ReturnTypes.java:1556` yields a non-nullable result, which the final projection passes through. `HepRuleCall.java:58` rejects the replacement because its row type differs. Preserve the original join output type in the final projection and add an isolated planner test for this input, or record the pre-existing failure as an open defect (`test-authoring` §4).
- **The shared helper also admits an empty-join case in `AGGREGATE_JOIN_TRANSPOSE_EXTENDED`.** In `AggregateJoinTransposeRule.java:278` and `:357`, consider global `SUM(left.n)` over a cross join of left `VALUES (1), (2)` and right two-row `VALUES` with a literal-false `LogicalFilter`. Both inputs are non-unique on the empty key for the rule’s metadata check. The original join is empty and the global sum is `NULL`. The rule produces one subtotal row per side, combines the left sum with the right count of zero by multiplication (`SqlSplittableAggFunction.java:260` and `:288`), and replaces the top aggregate with a projection that yields zero. Fix the empty-join case or record the rule and input as an open defect, with an isolated regression for either repair (`test-authoring` §4).

The other direct callers of `RelMetadataQuery.isEmpty` are `RelMdUtil.isRelDefinitelyEmpty` and `isRelDefinitelyNotEmpty` (`RelMdUtil.java:214` and `:220`). Each handles unknown metadata explicitly and performs no transposition. The shared `isAggregateSupported` predicate is also used at `AggregateJoinTransposeRule.java:490`. Its default configuration excludes aggregate functions and retains the original grouping set above the join when no valid replacement projection exists. `AggregateRemoveRule.java:77` has a separate helper of the same name that expressly excludes global aggregates. The searches found 176 Java lines containing `getGroupSet(` and 685 containing `getInput()`. I reviewed the consumers whose grouping keys and aggregate input can move across an inner join. The default `CoreRules` registration and the existing join-commute test both route through the changed `matches` method.

## Item 8 — Cases added at one site

None. The drift history lists no production member changed by three or more commits, and the review range contains one commit.

| Finding | File and line | Item |
| --- | --- | --- |
| Guard comment leaves its scope implicit | `JoinAggregateTransposeRule.java:109` | 1 |
| Empty input with grouping keys lacks a control | `JoinAggregateTransposeRuleTest.java:168` | 3 |
| Empty one-column right input lacks a boundary test | `JoinAggregateTransposeRuleTest.java:190` | 3 |
| Empty zero-column right input can create a row | `JoinAggregateTransposeRule.java:154` | 7 |
| Global `SUM` can change the join output type | `JoinAggregateTransposeRule.java:166` | 7 |
| Pushing global `SUM` down can turn `NULL` into zero | `AggregateJoinTransposeRule.java:278` | 7 |

The prescribed `javadoc-authoring` checklist was unavailable in the checkout’s skill directory, and the review was static under the restriction on builds and tests.
