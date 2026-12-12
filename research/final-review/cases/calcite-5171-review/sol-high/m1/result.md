Reviewed `ae7e2e0..dd067b6` for CALCITE-7702. The findings are based on source inspection. I ran both comment-drift modes and `git diff --check`. I did not build the project, run tests, edit files, or commit.

### 1. Comments consistent with the code and with each other

**Substantive.** The guard comment says “Pull-up adds group keys” and “Require the input to be known non-empty.” The rewrite adds keys only when the right input has fields, and the non-empty requirement applies only to an empty original group set. State both conditions explicitly so a reader can tell when the rewrite removes the aggregate’s single row. See `english-developer-style` §4. [JoinAggregateTransposeRule.java:109](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:109)

### 2. Claimed cases covered

| Claimed case | Test |
| --- | --- |
| An empty group set over a known-empty input blocks pull-up | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` |
| An empty group set over an input of unknown cardinality blocks pull-up | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| A one-row input permits pull-up when the other match conditions hold | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |
| The query preserves the aggregate row for empty input | `CoreQuidemTest.test`, case `sql/join-agg-transpose.iq`, checks the row `(0, 10)` with `!ok` |

The named tests cover the stated examples. The broader claim that metadata establishes non-emptiness has the exceptions in item 7. Every hunk in the reviewed range serves the stated fix or its tests. The supplied PR text was reviewed as the task statement. No separate PR merge base was identified. [Planner tests](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:168) · [SQL result check](core/src/test/resources/sql/join-agg-transpose.iq:80)

### 3. Boundaries, partitions, and the negative control

**Substantive.** Pull-up must preserve the joined rows, including the row produced by an empty group set on zero input rows. The new tests cover zero rows, one row, and unknown cardinality for the empty group set. The one-row test is a control whose expected rewrite also follows from the base code. For a non-empty group set, the existing `testPullGroupByWithoutAggregateFunctions` covers unknown cardinality. Add the two missing combinations using `GROUP BY k` over zero-row and one-row `Values`, with an eligible join. Both should still permit pull-up. See `test-authoring` §4. [Existing grouped control](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:70)

### 3a. Level, placement, and the environment

**Substantive.** The planner tests sit beside the existing rule tests, but all three use the SCOTT fixture, which opens a JDBC-backed schema. The guard can be exercised with in-memory relational nodes and a planner. Add a `relFn` case in the same class using an empty `Values` input and a singleton right input. Check that the aggregate stays below the join. See `test-authoring` §3. [SCOTT fixture](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:45) · [JDBC schema setup](testkit/src/main/java/org/apache/calcite/test/CalciteAssert.java:847)

### 4. Names by content, not by position

None. The new method names and XML case keys identify the input and expected planner decision. [Planner tests](core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:168)

### 5. The failure report

None. `checkUnchanged()` compares both plans, `check()` reports expected and actual plan text, and Quidem reports a result diff. [Planner assertions](testkit/src/main/java/org/apache/calcite/test/RelOptFixture.java:411) · [Quidem comparison](testkit/src/main/java/org/apache/calcite/test/QuidemTest.java:359)

### 6. What the writer says it verified

None. The supplied PR text and commit give neither a failing run on the base revision nor a mutation verdict. The control and regression outcomes above are predictions from source.

### 7. Siblings of the change

`RelMetadataQuery.isEmpty` has two other direct callers, the `RelMdUtil` wrappers for definite emptiness and definite non-emptiness. The definite-empty wrapper acts only on `true`, so the false non-empty answers below do not trigger that path. The definite-non-empty wrapper feeds the `EXISTS` folds in `SqlToRelConverter` and `SubQueryRemoveRule`, which can also accept the incorrect answer for a sample. The rule registration and class documentation describe the transformation without promising it for every input. [RelMdUtil.java:214](core/src/main/java/org/apache/calcite/rel/metadata/RelMdUtil.java:214) · [SqlToRelConverter.java:1557](core/src/main/java/org/apache/calcite/sql2rel/SqlToRelConverter.java:1557) · [SubQueryRemoveRule.java:475](core/src/main/java/org/apache/calcite/rel/rules/SubQueryRemoveRule.java:475)

The following paths are present on both revisions. Fix them in this change or record the specific path and input as open defects, as `test-authoring` §4 allows.

- **Substantive. Sampling can pass the guard with zero rows.** `getMinRowCount(Sample)` forwards its child’s lower bound. A repeatable Bernoulli sample can discard the only row of a singleton `Values`, yet the guard accepts it. With a singleton right input that supplies a group key, the rewrite then drops the `COUNT(*) = 0` row. Use a sound lower bound for sampling and add a fixed-seed regression. [RelMdMinRowCount.java:109](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:109)
- **Substantive. Volcano metadata can treat `FETCH` as a lower bound.** When the aggregate input is a `RelSubset` containing a `Sort` with `FETCH 1`, the metadata returns `1` even if the sort reads zero rows. The guard can therefore admit the original row-loss rewrite in Volcano. Derive the lower bound from the sort input and add a case with `FETCH 1` over empty `Values`. [RelMdMinRowCount.java:177](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:177)
- **Substantive. An empty right input with zero columns can create a row.** With a singleton left aggregate input and an empty zero-column `Values` on the right, an inner join on `TRUE` originally returns zero rows. The guard passes and uniqueness holds, but pull-up adds zero keys. The global `COUNT(*)` over the empty join then emits one row. Add this relational case and guard the rewrite when the resulting group set is empty. [JoinAggregateTransposeRule.java:154](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:154)
- **Substantive. Pull-up can change the output type of a global `SUM`.** Change the positive control to `SUM(n)` over a singleton `Values` with `n` declared `NOT NULL`. Adding the right-side key causes the builder to infer a non-nullable sum, while the original global sum is nullable. Hep rejects the replacement for the type mismatch. Preserve the original output type and add this positive case. [JoinAggregateTransposeRule.java:166](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:166) · [Hep type check](core/src/main/java/org/apache/calcite/plan/hep/HepRuleCall.java:55)
- **Substantive. The reverse join transpose can also drop the global aggregate row.** `AggregateJoinTransposeRule` shares `isAggregateSupported`. In its extended mode, take a global `COUNT(*)` over a cross join between empty `Values` and two-row `Values`. The empty side qualifies as unique, and the rule can replace the top aggregate with a projection over an empty join. Retain the global aggregate unless the rewritten join is guaranteed non-empty, and test that this case returns one row containing `0`. [AggregateJoinTransposeRule.java:357](core/src/main/java/org/apache/calcite/rel/rules/AggregateJoinTransposeRule.java:357)
- **Substantive. Filter pull-up can discard the same row.** `AggregateFilterTransposeRule` can move a literal `FALSE` filter over a global `COUNT(*)` when the filter’s child has multiple rows. The original returns `0` in one row. The rewritten filter discards that row. Guard this case and test it with a literal-false `LogicalFilter` over two-row `Values`. [AggregateFilterTransposeRule.java:96](core/src/main/java/org/apache/calcite/rel/rules/AggregateFilterTransposeRule.java:96)

### 8. Cases added at one site

None. The history scan returned no members. The range contains one commit, `dd067b6`, so no member reaches the three-change threshold.

### Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Guard comment omits conditions | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| Grouped cardinality combinations are missing | Substantive | `JoinAggregateTransposeRuleTest.java:70` | 3 |
| Planner regression requires the SCOTT database fixture | Substantive | `JoinAggregateTransposeRuleTest.java:45` | 3a |
| Sampling supplies a false positive lower bound | Substantive | `RelMdMinRowCount.java:109` | 7 |
| Volcano treats `FETCH` as a lower bound | Substantive | `RelMdMinRowCount.java:177` | 7 |
| An empty zero-column right input can add a row | Substantive | `JoinAggregateTransposeRule.java:154` | 7 |
| Pull-up can change global `SUM` nullability | Substantive | `JoinAggregateTransposeRule.java:166` | 7 |
| Reverse join transpose can drop a global aggregate row | Substantive | `AggregateJoinTransposeRule.java:357` | 7 |
| Filter pull-up can drop a global aggregate row | Substantive | `AggregateFilterTransposeRule.java:96` | 7 |

The supplied skill directory did not contain `javadoc-authoring`, so its checklist could not be applied.
