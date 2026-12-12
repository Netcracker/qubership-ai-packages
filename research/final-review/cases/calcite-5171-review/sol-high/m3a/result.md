I reviewed `ae7e2e042c326b9e37b85ee7f3df608cd9a6ee8f..HEAD` by source inspection. The change covers the reported `WHERE FALSE` case. Two built-in metadata handlers can still let the rule pull up an aggregate whose input can be empty.

### 1. Comments consistent with the code and with each other

**Substantive.** “Pull-up adds group keys” overstates what `onMatch` does. It adds one key per output column of the right input. A right input with zero columns leaves the group set empty, so the rewritten aggregate can still emit a row on empty input. State that the rewrite adds the right input’s output columns as grouping keys and that adding those keys can drop the row produced by an aggregate with an empty group set. The current wording hides the zero-column case in item 7. This follows `english-developer-style` §4 on keeping the condition with the claim. [JoinAggregateTransposeRule.java:109](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:109)

The drift script identified `matches` and three added test Javadocs. The Javadocs agree with their fixtures.

### 2. Claimed cases covered

| Claim | Named test and assertion |
| --- | --- |
| An aggregate with an empty group set over empty input must retain its row | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` checks that the rule leaves the plan unchanged. The Quidem case `sql/join-agg-transpose.iq` checks the result row `(0, 10)`. |
| The rule declines pull-up when metadata cannot establish that the input contains a row | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` checks that the plan stays unchanged for an `EMP` scan with no positive lower bound. |
| A proven non-empty input still permits pull-up when the other conditions hold | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` checks that pull-up occurs over a one-row `Values`. |

The tests cover the three metadata answers. Item 7 identifies where built-in metadata gives the wrong answer, leaving the PR’s broader claim only partly fulfilled. I used the quoted heading as the PR title and checked it and the description against the reviewed tree. The supplied commit is the review base. The PR target and its merge base were unspecified.

### 3. Boundaries, partitions, and the negative control

None for the three metadata answers. The rule must preserve the query’s rows when moving an aggregate across a join. The changed decision depends on whether the group set is empty and, for an empty group set, whether the input is known empty, unknown, or known non-empty. The new zero-row and one-row fixtures cover the cardinality boundary. The one-row fixture and the existing `testPullGroupByFromLeftWithSimpleAggregation` are the expected passing controls on the base by source inspection. Item 7 covers the additional execution paths under `test-authoring` §4.

### 3a. Level, placement, and the environment

None. The new planner tests exercise the rule through the existing `RelOptFixture` and HEP planner. The Quidem case uses the existing embedded SCOTT setup to assert the SQL result.

### 4. Names by content, not by position

None. The Java methods name the group set, input condition, and expected planner outcome. The Quidem case names the row-preservation behavior.

### 5. The failure report

None. `checkUnchanged()` compares the before and after plans with Hamcrest. `check()` compares the actual plan with the reference through `DiffRepository`. Both comparisons report their operands, and Quidem reports the result diff. [RelOptFixture.java:411](testkit/src/main/java/org/apache/calcite/test/RelOptFixture.java:411)

### 6. What the writer says it verified

The commit and quoted PR text provide neither a red run on the base nor a mutation verdict. The expected regression failure and passing controls above are source-based. I did not build the project or run its tests.

### 7. Siblings of the change

- **Substantive. A positive minimum row count can give a false proof.** `getMinRowCount(Sample)` inherits the input’s minimum, even though a 50% Bernoulli sample of a one-row `Values` can return zero rows. The Volcano `RelSubset` handler also uses a literal `FETCH` as a minimum, so `FETCH 1` over an empty relation can report a minimum of one. `isEmpty` returns `false` as soon as it sees either positive bound. The new guard then permits the same lost-row rewrite. Correct the lower bounds and add a planner regression for each path, as called for by `test-authoring` §4. [RelMdMinRowCount.java:109](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:109) · [RelMdMinRowCount.java:177](core/src/main/java/org/apache/calcite/rel/metadata/RelMdMinRowCount.java:177) · [RelMetadataQuery.java:326](core/src/main/java/org/apache/calcite/rel/metadata/RelMetadataQuery.java:326)
- **Substantive. An empty right input with zero columns can introduce a row.** Cross join `COUNT(*)` over a one-row input with an empty, zero-column `LogicalValues`. The original join produces zero rows. The right input passes uniqueness and contributes no grouping keys, so the rewritten `COUNT(*)` runs over an empty join and emits one row containing `0`. Guard this path and add a relational-plan regression, or record the input and path as an open defect under `test-authoring` §4. [JoinAggregateTransposeRule.java:112](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:112) · [JoinAggregateTransposeRule.java:154](core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:154)
- **Substantive. The reverse transpose can introduce groups.** `AGGREGATE_JOIN_TRANSPOSE_EXTENDED` can push a `COUNT(*)` with no grouping keys onto the empty side of a cross join. For an empty left filter over a two-row `Values`, a right `Values` containing `deptno = 10`, and an original aggregate grouped by right `deptno`, the original returns zero groups. The pushed count emits a row with `0` and creates a group for department 10. Preserve emptiness when pushing the aggregate, or record this as an open defect under `test-authoring` §4. [AggregateJoinTransposeRule.java:240](core/src/main/java/org/apache/calcite/rel/rules/AggregateJoinTransposeRule.java:240) · [AggregateJoinTransposeRule.java:302](core/src/main/java/org/apache/calcite/rel/rules/AggregateJoinTransposeRule.java:302)

`git grep` found two other direct callers of `isEmpty`, both in `RelMdUtil`. The positive proof feeds `SubQueryRemoveRule.rewriteExists` and the `EXISTS` conversion in `SqlToRelConverter`. Both can fold an empty sample to `TRUE` and share the metadata finding. The other wrapper’s callers in `PruneEmptyRules`, `SubQueryRemoveRule`, and `RelBuilder` require a known-empty result, so the false proof of non-emptiness does not trigger those shortcuts. [RelMdUtil.java:214](core/src/main/java/org/apache/calcite/rel/metadata/RelMdUtil.java:214)

### 8. Cases added at one site

None. The drift script’s `--history` run reported no production member changed by three or more commits. The review range contains one commit.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The comment overstates when pull-up adds grouping keys | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| `Sample` and `RelSubset` can falsely establish non-emptiness | Substantive | `RelMdMinRowCount.java:109`, `:177` | 7 |
| An empty zero-column right input can introduce a row | Substantive | `JoinAggregateTransposeRule.java:154` | 7 |
| The reverse transpose can introduce groups | Substantive | `AggregateJoinTransposeRule.java:302` | 7 |

The supplied skills directory lacked `javadoc-authoring`, so I checked the Javadocs against the code using the final-review form and used `git grep` for the sibling search to avoid creating a semantic index.
