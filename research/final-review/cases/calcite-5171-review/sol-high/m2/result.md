## 1. Comments consistent with the code and with each other

**Substantive.** “Pull-up adds group keys” assumes the right input has columns. With zero right columns, the replacement aggregate keeps its empty group set and can produce a row after an empty join. Revise the comment to say when the rewrite adds keys and which input must be non-empty in each case. The current wording hides the failure in item 7. See `english-developer-style` §4. [JoinAggregateTransposeRule.java](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:109)

The three added test Javadocs agree with their inputs and plan assertions. The drift script found no unchanged member Javadoc above changed code.

## 2. Claimed cases covered

| Claim | Named coverage |
| --- | --- |
| A global aggregate over an empty input stays below the join | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` |
| The original aggregate’s row survives execution | `join-agg-transpose.iq` expects exactly `(0, 10)` |
| The rule declines when emptiness is unknown | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| The rule still transposes when metadata establishes a non-empty input | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |

The two false proofs in item 7 qualify the PR’s claim that metadata establishes non-emptiness. All hunks in the supplied range implement or test the described change. The PR target merge base was unspecified, so I checked the quoted claims against `HEAD` and scoped the hunk review to `ae7e2e042c326b9e37b85ee7f3df608cd9a6ee8f..HEAD`.

## 3. Boundaries, partitions, and the negative control

The rewrite must preserve rows and multiplicity across grouping shape, input emptiness, and eligible join inputs. The tests cover zero left rows, one left row, and an unknown left row count. The one-row test is the base-compatible control by inspection. `testPullGroupByFromLeftWithSimpleAggregation` also checks that a keyed aggregate remains eligible with an unknown input row count.

**Substantive.** The global-aggregate tests all use a right input with at most one row. Add a rejection case with one left input row and two identical right rows under `ON TRUE`. The original yields two `(1, 10)` rows, while a rewrite that treats a non-empty left input as sufficient would yield one `(2, 10)` row. The existing right-side uniqueness test uses a keyed aggregate and would miss that regression. See `test-authoring` §4. [JoinAggregateTransposeRuleTest.java](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:190)

## 3a. Level, placement, and the environment

None. The plan tests use the existing in-process `RelOptFixture`, and the result check uses the existing embedded Scott Quidem fixture. [JoinAggregateTransposeRuleTest.java](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:45)

## 4. Names by content, not by position

None. The Java methods and XML case names identify the input and expected rule decision.

## 5. The failure report

None. `checkUnchanged()` reports both plans through Hamcrest, `check()` compares the expected and actual plans through `DiffRepository`, and Quidem prints the result diff. [RelOptFixture.java](testkit/src/main/java/org/apache/calcite/test/RelOptFixture.java:413) · [QuidemTest.java](testkit/src/main/java/org/apache/calcite/test/QuidemTest.java:359)

## 6. What the writer says it verified

None. The commit and PR text provide no failing run on the base commit or mutation verdict. The findings are from source inspection.

## 7. Siblings of the change

- **Substantive. A sample can be empty despite a positive minimum row count.** `RelMdMinRowCount` forwards the child’s minimum through `Sample`. A 50% Bernoulli sample of one row can discard that row, yet `isEmpty()` reports `false` and the rule can still drop the global aggregate’s result. Correct the lower bound and add a planner regression with a sample over one row. The same false proof reaches the `EXISTS` simplifications in `SubQueryRemoveRule` and `SqlToRelConverter`, which can fold an empty sample to `TRUE`. The other callers of the metadata helper test for definite emptiness, so this false non-empty result cannot trigger their empty-input shortcuts. See `test-authoring` §4. [RelMdMinRowCount.java](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:109)
- **Substantive. Volcano treats `FETCH` as a lower bound.** The `RelSubset` handler returns a literal fetch count as the minimum. A `Sort` with `FETCH 1` over zero rows therefore passes the guard and can still lose the aggregate’s row. Derive a conservative lower bound and add a Volcano regression with that input and a one-row control. See `test-authoring` §4. [RelMdMinRowCount.java](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:177)
- **Substantive. An empty zero-column right input can create a row.** Join `COUNT(*)` over one row to an empty zero-column `LogicalValues` under `ON TRUE`. The right input passes uniqueness, the new group set stays empty, and the rewrite yields `COUNT(*) = 0` where the original join yields zero rows. Require proof that the right input is non-empty for this shape, or decline the rewrite. Add a relational-plan regression. See `test-authoring` §4. [JoinAggregateTransposeRule.java](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:154)
- **Substantive. The reverse transpose can also drop the global aggregate row.** The extended `AggregateJoinTransposeRule`, which shares `isAggregateSupported`, can replace the top aggregate with a projection. For `COUNT(*)` over an `ON TRUE` join of two left rows and zero right rows, one side is unique on the empty key and the projection path can return no rows where the original returns `0`. Keep the top global aggregate when the rewritten join can be empty, or record this input as an open defect. See `test-authoring` §4. [AggregateJoinTransposeRule.java](core/src/main/java/org/apache/calcite/rel/rules/AggregateJoinTransposeRule.java:357)

## 8. Cases added at one site

None. The drift history check returned no candidates. The supplied range contains one commit.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment overstates when pull-up adds group keys | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| Global-aggregate test lacks a duplicate-right input | Substantive | `JoinAggregateTransposeRuleTest.java:190` | 3 |
| Sampling metadata can falsely prove a non-empty input | Substantive | `RelMdMinRowCount.java:109` | 7 |
| Volcano can mistake a fetch cap for a positive minimum | Substantive | `RelMdMinRowCount.java:177` | 7 |
| Empty zero-column right input can create a row | Substantive | `JoinAggregateTransposeRule.java:154` | 7 |
| Reverse transpose can drop the global aggregate row | Substantive | `AggregateJoinTransposeRule.java:357` | 7 |

The supplied skills directory lacks `javadoc-authoring`, so the Javadocs were checked against the final-review form and the source. Runtime verification remains open under the no-build and no-test constraints.
