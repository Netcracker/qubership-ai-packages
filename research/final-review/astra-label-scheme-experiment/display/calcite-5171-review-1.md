# CALCITE-7702 final review

Reviewed `ae7e2e04..dd067b6` against the supplied pull request title and description. The review base is the parent of the reviewed commit. The pull request target’s merge base was unspecified, so the pull request checks use the supplied text and the reviewed tree. No earlier report was supplied.

## 1. Comments consistent with the code and with each other

**Substantive.** At `JoinAggregateTransposeRule.java:109`, “Pull-up adds group keys” reads as unconditional, and “Require the input to be known non-empty” can read as a requirement for every aggregate. The rewrite adds one key per right-hand field, which can mean zero keys, and the new requirement applies to an empty original group set. State both conditions explicitly. Otherwise a reader could miss the empty right-hand case in item 7 or apply the non-emptiness restriction to grouped aggregates. The comment’s row-loss explanation belongs at this call site. `RelMetadataQuery.isEmpty` supplies the three metadata answers and has no knowledge of the rewrite. See `english-developer-style` §4.

Drift flagged `matches` without method Javadoc and the three new test Javadocs. The latter describe the inputs and plan expectations shown in the fixtures. The Quidem comment describes the row its SQL case asserts. The class comment, the surrounding match restrictions, and the registry description remain accurate at their stated scope.

## 2. Claimed cases covered

| Claim | Named coverage |
| --- | --- |
| A global aggregate on empty input produces a row that the rewrite would lose when it adds a grouping key | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` checks that the plan retains the aggregate below the join. The empty-input query in `CoreQuidemTest.test("sql/join-agg-transpose.iq")` expects the row `(0, 10)` at `join-agg-transpose.iq:80`. |
| The rule declines a global aggregate when metadata cannot establish non-emptiness | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` uses an EMP scan with a zero lower bound and no finite upper bound. |
| The rule still pulls a global aggregate when metadata establishes non-emptiness and the other conditions hold | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` uses one literal input row and expects the aggregate above the join with the right-hand field as its grouping key. |

The commit subject and the CALCITE-7604 class comment describe the defect and the rule covered by these fixtures and the existing grouped tests. The reviewed diff adds the guard and its tests. The two metadata paths in item 7 still produce the pull request’s reported symptom.

## 3. Boundaries, partitions, and the negative control

The rewrite must preserve the join’s result, including the row a global aggregate produces on empty input. The relevant axes are the original group set, whether the aggregate input can be empty, and whether the right input supplies a row and grouping fields. The three new planner cases cover the global aggregate with metadata answers of empty, unknown, and non-empty. The one-row literal is the positive control for the new guard. By inspection, the base can transpose that same plan.

**Substantive.** The grouped side of the decision table at `JoinAggregateTransposeRule.java:112` lacks cases with zero and one proven input row. `testPullGroupByFromLeftWithSimpleAggregation` covers grouped input with unknown emptiness. Add two planner cases using a grouped aggregate keyed on a column of a typed empty `Values` and of a singleton `Values`, respectively, with a right side unique on the join key. Both should still transpose. This would catch an accidental rejection of a proven-empty grouped input or an inversion of the guard that rejects grouped input when metadata establishes it is non-empty. See `test-authoring` §4. The separate plan shapes that still produce wrong results are in item 7.

## 3a. Level, placement, and the environment

None. The three cases share the existing in-process `RelOptFixture` and SCOTT catalog in `JoinAggregateTransposeRuleTest.java:45`. The Quidem case exercises the result through the embedded JDBC path. `CoreQuidemTest.java:59` discovers the script with the other SQL fixtures.

## 4. Names by content, not by position

None. The new JUnit method names and matching XML labels identify the group set, input state, and expected rule behavior. The Quidem case is identifiable by its script and SQL.

## 5. The failure report

None. `RelOptFixture.java:419` compares both plans in the unchanged cases. The changed case compares the expected and actual plan using `DiffRepository.java:522`, which labels the failed comparison. The Quidem case carries the expected row in the script.

## 6. What the writer says it verified

The commit and supplied pull request text give neither a red-on-base run nor a mutation verdict. The expected base failure is traceable through the rewrite and the SQL expectation. The review was static, so runtime results remain unverified. See `test-authoring` §1.

## 7. Siblings of the change

**Substantive.** A Bernoulli `Sample` over a singleton `Values` can lose its only row, but `RelMdMinRowCount.java:109` forwards the child’s lower bound of one. `RelMetadataQuery.java:326` turns that into `false` for `isEmpty`, so the new guard admits the rewrite. With a singleton right input that has one field, a sample that returns no rows should yield one joined row with `COUNT(*) = 0`. The pulled-up aggregate instead yields zero rows. Correct the sample lower bound and add a planner case over a singleton sample, or record this remaining path as an open defect. The existing `testRowCountSample` samples EMP, whose lower bound is already zero.

**Substantive.** In Volcano, the aggregate input can be a `RelSubset`. At `RelMdMinRowCount.java:177`, a `Sort` in that subset with a literal `FETCH 1` is treated as proof of one row even if it sorts an empty input. A global `COUNT(*)` over that subset joined to a singleton with one field can still lose the original count row. The direct `Sort` handler at line 113 computes a lower bound from its input. Make the subset proof sound, and exercise the empty input under `FETCH 1` in Volcano, or record this remaining path as an open defect. See `test-authoring` §4 for both metadata paths.

**Substantive.** The same rewrite can add a row with an empty, zero-column right input. `JoinAggregateTransposeRule.java:155` adds no grouping fields in that shape. An empty zero-column `LogicalValues` satisfies uniqueness on the empty key at `RelMdColumnUniqueness.java:437`. With a global `COUNT(*)` over a singleton left input, the original join returns zero rows and the rewrite returns one row containing zero. Add a relational test for this shape and prevent the rewrite unless the zero-column right input is known to have one row, or record the case as a separate open defect. This path exists on the base too.

`git grep` found two other direct calls to `mq.isEmpty`, both in `RelMdUtil.java:214`. Its non-empty wrapper drives constant-true EXISTS rewrites at `SubQueryRemoveRule.java:480` and `SqlToRelConverter.java:1561`. They can also accept an unsound positive bound, so a metadata-level repair covers them. The empty wrapper’s callers in `PruneEmptyRules`, `SubQueryRemoveRule`, and `RelBuilder` act on proven emptiness. The examples above exercise the opposite metadata answer. The shared `isAggregateSupported` predicate also serves `AggregateJoinTransposeRule.java:490`, which matches an aggregate already above a join. The commuted path in `testPullGroupByFromRightWithSimpleAggregation` invokes the same guarded rule. The rule registry and existing test descriptions contain no guarantee that a global aggregate always transposes. Of 158 `.getGroupSet(` hits in core production code, I read the rule’s callers and the rule sites that explicitly test for an empty group set.

## 8. Cases added at one site

None. The drift history report listed no member with three changes. The reviewed range contains one commit.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Bernoulli sampling can falsely establish non-emptiness | Substantive | `RelMdMinRowCount.java:109` | 7 |
| A Volcano subset can report a fetch limit as a lower bound | Substantive | `RelMdMinRowCount.java:177` | 7 |
| A zero-column empty right input can gain a count row | Substantive | `JoinAggregateTransposeRule.java:155` | 7 |
| Grouped aggregates lack tests with proven-empty and proven-non-empty inputs | Substantive | `JoinAggregateTransposeRule.java:112` | 3 |
| The guard comment overstates when the rewrite adds keys | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |

Both drift checks ran. The local skills directory did not contain `javadoc-authoring`, so the test Javadocs were checked against the review form and `test-authoring` §7.
