# Final review of CALCITE-7702

Reviewed `ae7e2e042c326b9e37b85ee7f3df608cd9a6ee8f..dd067b6f9292eb828c5bb1c6d9c134872d3ffae9`.

## 1. Comments consistent with the code and with each other

**Substantive.** “Require the input to be known non-empty” reads as a condition on every match. The first branch of the condition permits an aggregate with group keys regardless of the input's emptiness. “Pull-up adds group keys” also omits the zero-column right input, where the group set stays empty. State the scope directly, for example, “When pull-up adds keys to an empty group set, it can discard the row a global aggregate returns on empty input. For an empty group set, require metadata to prove the aggregate input is non-empty.” The current wording can lead a maintainer to require non-emptiness for ordinary grouped aggregates. The comment supplies a reason specific to this transformation beyond the contract of `RelMetadataQuery.isEmpty`. `JoinAggregateTransposeRule.java:109`, `JoinAggregateTransposeRule.java:155`, `RelMetadataQuery.java:319`. See `english-developer-style` §4.

The drift scan identified the changed `matches` body and the three new test Javadocs. The test comments agree with their fixture plans, and the base uses the same terminology for group sets and pull-up.

## 2. Claimed cases covered

| Claim | Test and evidence |
| --- | --- |
| A global aggregate produces one row on empty input, and adding join-side group keys can lose it. | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` expects the false-filter plan to stay unchanged. The `COUNT(*)` case in `join-agg-transpose.iq:78` expects the single row `(0, 10)` with the rule enabled. |
| An empty-group aggregate stays below the join when metadata cannot prove non-emptiness. | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` uses an EMP scan whose row-count bounds give unknown emptiness. |
| A provably non-empty aggregate input can still be transposed. | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` uses one literal row. Its expected plan moves the aggregate above the join and adds a group key. |

The Java cases are at `JoinAggregateTransposeRuleTest.java:168`, `:179`, and `:190`. The sampled-input finding in item 7 qualifies the proof claim. The commit subject, supplied PR text, and test-class comment account for the guard and its regression coverage. The supplied range is the reviewed change. A target-branch merge base was not identified separately.

## 3. Boundaries, partitions, and the negative control

The transpose must preserve the results of the join and aggregate. The tests cover the zero-to-one input row boundary and all three metadata outcomes for an empty group set. The singleton `VALUES` case is a source-supported control expected to make the same rewrite on the base. `testPullGroupByFromLeftWithSimpleAggregation` covers a non-empty group set with unknown input emptiness. The three cases that expose defects in the remaining paths are in item 7.

**Substantive.** The decision table has no eligible non-empty group set over an input proven empty or proven non-empty. Add cases with one group key over empty `LogicalValues` and over two literal rows with the same key, joined to a singleton right input. Verify that both plans remain eligible for the rewrite, with zero groups for the empty input. The existing grouped control exercises only unknown emptiness and leaves a regression specific to a definitive metadata result undetected. `JoinAggregateTransposeRule.java:112`, `JoinAggregateTransposeRuleTest.java:81`, `:168`. See `test-authoring` §4.

## 3a. Level, placement, and the environment

None. The three new Java tests use the existing in-process HepPlanner fixture, and the Quidem test checks the returned SQL row through the SCOTT connection and the existing rule program in `join-agg-transpose.iq:20`.

## 4. Names by content, not by position

None. The three method names and the Quidem scenario comment identify the aggregation outcome and input condition by content.

## 5. The failure report

None. `RelOptFixture.java:381` and `:413` compare plan text through the diff repository or the Hamcrest equality matcher, and the Quidem test compares the result table. The Java runner identifies each case by method name.

## 6. What the writer says it verified

None. The supplied PR text and commit message give no base-commit failure or mutation verdict. The control and regression expectations above are from source inspection.

## 7. Siblings of the change

- **Substantive.** A partial Bernoulli sample of a singleton can produce zero rows, but `RelMdMinRowCount.getMinRowCount(Sample)` reports the input's minimum of one. `RelMetadataQuery.isEmpty` treats that bound as proof and the new guard admits the same row-losing rewrite. For example, put `COUNT(*)` over a 50% Bernoulli sample of a singleton, then join it to a one-column singleton on `TRUE`. The original emits `(0, k)` when the sample rejects its row. The pulled-up aggregate emits zero rows. Correct the sample's lower bound and add a planner regression using a partial sample over a singleton. The same proof can also incorrectly fold `EXISTS` to true at `SubQueryRemoveRule.java:480` and `SqlToRelConverter.java:1561`. `RelMdMinRowCount.java:109`, `RelMetadataQuery.java:326`, `JoinAggregateTransposeRule.java:113`. See `test-authoring` §4.
- **Substantive.** With singleton input to a global `COUNT(*)` and an empty, zero-column `LogicalValues` on the right, the original inner join returns zero rows. The guard passes because the left aggregate's input is non-empty and `Values` reports uniqueness when it contains fewer than two rows. The right input contributes no group keys, so the rewritten global aggregate emits a row containing zero. Add a relational test with `LogicalValues.createEmpty` and a zero-field row type. Require the right input to be provably non-empty when the rewritten group set would remain empty, or record the specific remaining case as an open defect. `JoinAggregateTransposeRule.java:112`, `:155`, `RelMdColumnUniqueness.java:437`, `LogicalValues.java:124`. See `test-authoring` §4.
- **Substantive.** The allowed empty-group path can also fail when adding join-side keys changes the aggregate result type. A global `SUM` over a non-null literal has a nullable result type. The grouped `SUM` over that same argument and a one-column singleton on the right is inferred as non-null. The final projection restores field order, and HepPlanner rejects the different row type. Preserve the original output type and add a `SUM` case beside the positive `COUNT(*)` case, or record the remaining defect with that input. `JoinAggregateTransposeRule.java:166`, `:196`, `RelBuilder.java:4807`, `ReturnTypes.java:1556`, `HepRuleCall.java:55`. See `test-authoring` §4.
- **Substantive.** The reverse transpose shares the aggregate support helper and can also lose the sole row of an empty-group aggregate. In `AGGREGATE_JOIN_TRANSPOSE_EXTENDED`, take a global `COUNT(*)` above `EMP JOIN` an empty `LogicalValues` on `TRUE`. The right side is unique, the left generates a subtotal, and the rule can convert the final `SUM0` to a projection. The join remains empty, causing that projection to lose the row containing zero. Preserve the top global aggregate when the rewritten join can be empty, or record this input as an open defect. `AggregateJoinTransposeRule.java:240`, `:357`, `SqlSplittableAggFunction.java:123`, `:337`. See `test-authoring` §4.

The two pre-existing direct `RelMetadataQuery.isEmpty` callers are the definite-empty and definite-non-empty helpers in `RelMdUtil.java:214` and `:220`. The definite-empty callers in `PruneEmptyRules`, `SubQueryRemoveRule`, and `RelBuilder` do not use a positive lower bound to authorize this rewrite. The existing join-commute test reaches the same changed rule. The class and `CoreRules` summaries describe the transformation without promising unconditional eligibility.

## 8. Cases added at one site

None. The history scan found no qualifying member. The range contains one commit, with one new decision in `JoinAggregateTransposeRule.matches`.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Guard comment leaves the scope of the non-emptiness requirement implicit | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| Grouped cases omit inputs with definitive emptiness metadata | Substantive | `JoinAggregateTransposeRuleTest.java:81` | 3 |
| Sampling can falsely prove non-emptiness | Substantive | `RelMdMinRowCount.java:109` | 7 |
| Empty zero-column right input can introduce a row | Substantive | `JoinAggregateTransposeRule.java:155` | 7 |
| Pull-up can change global SUM nullability and fail planning | Substantive | `JoinAggregateTransposeRule.java:166` | 7 |
| Reverse transpose can lose the zero-count row | Substantive | `AggregateJoinTransposeRule.java:357` | 7 |

This was a read-only source review. Test execution, writer-supplied red-run evidence, a separate PR merge base, and the Java-specific Javadoc checklist were unavailable.
