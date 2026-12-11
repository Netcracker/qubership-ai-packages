## 1. Comments consistent with the code and with each other

**Substantive.** “Pull-up adds group keys and may lose that row. Require the input to be known non-empty.” The first sentence assumes the right input has columns. The second reads as a requirement for every aggregate, although the guard applies only to empty group sets. A maintainer could apply the check to grouped aggregates or overlook the zero-column case. Scope both sentences explicitly, as required by `english-developer-style` §4. Suggested wording: “An aggregate with an empty group set returns one row on empty input. Adding right-side columns to the group set can lose that row. For an empty group set, require metadata to prove that the aggregate input is non-empty.” The three new test Javadocs match their fixtures. [JoinAggregateTransposeRule.java](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:109)

## 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| Proven-empty input blocks pull-up and preserves the global aggregate’s row | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` checks the plan. `CoreQuidemTest.test`, case `sql/join-agg-transpose.iq`, expects `(0, 10)`. |
| Unknown input cardinality blocks pull-up | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` checks the plan over `EMP`. |
| Proven-non-empty input permits an otherwise eligible pull-up | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` expects the aggregate above the join for a one-row `VALUES` input. |

The PR title, description, and commit subject account for the guard and its fixtures in the supplied range. Item 7 identifies where the metadata guarantee fails. The PR target and merge base were unspecified, so the comparison covers `ae7e2e0..HEAD`. [Planner tests](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:168) · [SQL result check](core/src/test/resources/sql/join-agg-transpose.iq:78)

## 3. Boundaries, partitions, and the negative control

**Substantive.** Pull-up must preserve the result and row type. The new tests cross the zero-to-one-row boundary for the aggregate input and cover unknown emptiness. The singleton is the negative control, and existing grouped tests cover pull-up without a non-emptiness proof. Add the remaining grouped boundary from `test-authoring` §4. Use a one-key aggregate over `WHERE FALSE` joined to a unique right input, and assert that pull-up still occurs and produces zero rows. The existing tests would miss a guard that also rejects grouped aggregates when metadata proves their input empty. [JoinAggregateTransposeRuleTest.java](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:70)

## 3a. Level, placement, and the environment

**Substantive.** The new planner tests sit beside the existing rule tests, but their `SCOTT` fixture uses an HSQLDB-backed clone. The rule and its three metadata outcomes can be exercised without a database. Add planner-level coverage through `RelOptFixture.relFn` using empty `Values`, singleton `Values`, and a filter whose predicate is unknown during planning. Keep the Quidem test for the SQL result. This gives the regression an isolated check under `test-authoring` §§3 and 9. [Rule fixture](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:45) · [SCOTT setup](testkit/src/main/java/org/apache/calcite/test/CalciteAssert.java:886)

## 4. Names by content, not by position

None. The new method and XML case names identify the input and expected rule behavior.

## 5. The failure report

None. The planner fixture reports expected and actual plans, and Quidem reports a diff of the expected and actual output. [Planner assertions](testkit/src/main/java/org/apache/calcite/test/RelOptFixture.java:411) · [Quidem comparison](testkit/src/main/java/org/apache/calcite/test/QuidemTest.java:355)

## 6. What the writer says it verified

Neither a failing run on the base commit nor a mutation verdict is recorded in the commit or supplied PR text. The review was static.

## 7. Siblings of the change

- **Substantive.** Under Volcano, `RelMdMinRowCount` treats a `RelSubset` member’s literal `FETCH 1` as a lower bound. A sort over zero rows can therefore pass the new guard as non-empty. With global `COUNT(*)` on the left and a one-row, one-column right input, the original join returns one row and the rewrite returns zero. Correct the subset lower bound and add a Volcano regression, or record this open case under `test-authoring` §4. [RelMdMinRowCount.java](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:177)
- **Substantive.** An empty right input with zero columns passes uniqueness on the empty key and adds no grouping columns. With global `COUNT(*)` over a singleton on the left, the original join returns zero rows. The rewritten global aggregate returns one row with count `0`. Reject this shape unless the right input is proven non-empty, or record it as an open defect. Add a relational test using zero-column `LogicalValues`. [JoinAggregateTransposeRule.java](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:154)
- **Substantive.** The allowed non-empty case can change the output type. Global `SUM` over a non-nullable `VALUES` column has a nullable result. Adding a right-side grouping column makes `RelBuilder` infer `NOT NULL`, and the final projection restores column order without restoring the original type. `HepRuleCall.transformTo` rejects that mismatch. Preserve the original row type and add a `SUM` case, or record this open case under `test-authoring` §4. [Rule projection](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:196) · [SUM type inference](core/src/main/java/org/apache/calcite/sql/type/ReturnTypes.java:1556) · [Hep type check](core/src/main/java/org/apache/calcite/plan/hep/HepRuleCall.java:55)

The two other direct callers of `RelMetadataQuery.isEmpty` are `RelMdUtil.isRelDefinitelyEmpty` and `isRelDefinitelyNotEmpty`. Their callers handle pruning, subqueries, or aggregate simplification outside this join pull-up. The rule’s class and `CoreRules` summaries still describe the transformation accurately. [RelMdUtil.java](core/src/main/java/org/apache/calcite/rel/metadata/RelMdUtil.java:214)

## 8. Cases added at one site

None. `comment-drift.py --history` reported no qualifying member. The range contains one commit.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Guard comment overstates when keys are added and when non-emptiness is required | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| Missing grouped control with proven-empty input | Substantive | `JoinAggregateTransposeRuleTest.java:70` | 3 |
| Planner regression depends on HSQLDB | Substantive | `JoinAggregateTransposeRuleTest.java:45` | 3a |
| Volcano can treat `FETCH 1` as proof of non-emptiness | Substantive | `RelMdMinRowCount.java:177` | 7 |
| Empty zero-column right input can create a row | Substantive | `JoinAggregateTransposeRule.java:154` | 7 |
| Pull-up can change `SUM` result nullability | Substantive | `JoinAggregateTransposeRule.java:196` | 7 |

The supplied skill directory lacked `javadoc-authoring`, so I checked the Javadocs against the code and the available skills. No files were changed, and no build or tests were run.
