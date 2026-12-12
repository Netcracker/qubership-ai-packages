Reviewed `ae7e2e042c326..dd067b6f9292` for CALCITE-7702. The review used the committed diff, the supplied pull request text, both comment-drift modes, and static source inspection.

### 1. Comments consistent with the code and with each other

`JoinAggregateTransposeRule.java:109` says “Pull-up adds group keys” and “Require the input to be known non-empty.” The rewrite adds keys for right-side fields, and the guard asks for proof of non-emptiness only for an empty left group set. State both conditions in the comment so it describes the rule that follows. The added test Javadocs agree with their fixtures and assertions. See `english-developer-style` §4.

### 2. Claimed cases covered

None. The tests map to the claims as follows.

| Claimed behavior | Test |
| --- | --- |
| Preserve the row from an empty-input global aggregate joined to a matching row | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` checks the planner decision. The Quidem query at `join-agg-transpose.iq:80` expects `(0, 10)`. |
| Skip pull-up when metadata cannot prove the global aggregate input non-empty | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| Allow pull-up when metadata proves the global aggregate input non-empty and the other guards pass | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` |

The supplied title and description fit the reviewed change. The pull request merge base was unspecified, so the comparison uses the supplied review base only.

### 3. Boundaries, partitions, and the negative control

The rewrite must preserve the join’s output rows and values. The decision depends on whether the aggregate has grouping keys and whether its input is known empty, unknown, or known non-empty. The new tests cover all three metadata states for a global aggregate, with one `VALUES` row as the positive control that should also pass on the base. `testPullGroupByFromLeftWithSimpleAggregation` covers a non-empty group set over a scan of unknown minimum cardinality.

`JoinAggregateTransposeRuleTest.java:168` leaves two feasible combinations untested for an otherwise eligible aggregate with grouping keys and a known input cardinality. Add cases over an empty input, such as a false-filtered relation, and a one-row `VALUES` input, each with one grouping key and a singleton right input. Both should still transpose. See `test-authoring` §4.

### 3a. Level, placement, and the environment

None. The new planner cases share the existing `RelOptFixture` and bundled SCOTT data, and `CoreQuidemTest` discovers the existing SQL script through the JUnit test job. The fixture uses an embedded database.

### 4. Names by content, not by position

None. The test names and XML case IDs identify the aggregate input and expected planner decision.

### 5. The failure report

None. `checkUnchanged()` compares the before and after plans, `check()` compares with the stored after plan, and Quidem prints a diff of the expected and actual rows.

### 6. What the writer says it verified

The supplied materials record neither a red run on the base nor a mutation verdict. The expected negative control result and the counterexamples below come from source inspection.

### 7. Siblings of the change

- `JoinAggregateTransposeRule.java:161` still admits a global `COUNT(*)` over one left `VALUES` row joined on `TRUE` to an empty, zero-column `LogicalValues`. The right input is unique on the empty key, and the rewrite adds zero group keys. The original join returns zero rows. The replacement global aggregate returns one row containing `0`. Add a relational test and require the right input to be provably non-empty when pull-up keeps an empty group set, or record this additional case as an open defect.
- `JoinAggregateTransposeRule.java:196` also admits a global `MIN` on a non-null one-row `VALUES` input joined to a one-column singleton. `RelBuilder` re-infers `MIN` as non-null after adding the right grouping key. The reorder projection leaves that type intact, and `HepRuleCall.transformTo` rejects it against the original nullable output. Preserve the original output type and add a test, or record this additional case as an open defect.
- `AggregateJoinTransposeRule.java:355`, the reverse-direction sibling that shares `isAggregateSupported`, can turn `SUM(left.n)` from `NULL` into `0` when a cross join has multiple non-null left values and an empty right relation whose empty-key uniqueness is unproven. The extended rule creates a right global `COUNT(*)` of zero, and `SqlSplittableAggFunction.AbstractSumSplitter` multiplies a non-null left subtotal by zero. Add a relational regression for the extended rule and preserve empty-join semantics, or record the case as an open defect.
- `RelBuilder.java:2723` has a related empty-group case in an indirect caller of `RelMetadataQuery.isEmpty`. With aggregate-input pruning disabled, `GROUP BY ()` without aggregate calls can be flattened over a filtered singleton of unknown emptiness. The filter preserves empty-key uniqueness and the upper bound of one, so `alreadyUnique` can accept it. If the filter rejects the row, the projection loses the row that `GROUP BY ()` would produce. Require proof of non-emptiness for that shortcut and add a test, or record the case as an open defect. See `test-authoring` §4 for these sibling cases.

The two other direct metadata calls are `RelMdUtil.isRelDefinitelyEmpty` and `isRelDefinitelyNotEmpty`. Their `SubQueryRemoveRule` and `SqlToRelConverter` callers fold to constants only when metadata supplies the needed proof, and `PruneEmptyRules` removes a scan only when metadata proves it empty. The zero-argument accessors have 176 `getGroupSet()` and 685 `getInput()` Java matches. I followed accessors into the comparable aggregate rewrites and searched rule registrations and documentation for the old condition. The existing descriptions give a general purpose and grouped examples.

### 8. Cases added at one site

None. Comment-drift history reported no production member above its three-commit threshold. The reviewed range contains one commit.

| Finding | File and line | Item |
| --- | --- | --- |
| Comment overstates when pull-up adds keys and requires non-empty input | `JoinAggregateTransposeRule.java:109` | 1 |
| Grouped aggregate lacks controls for known-empty and one-row inputs | `JoinAggregateTransposeRuleTest.java:168` | 3 |
| Empty, zero-column right input adds a result row | `JoinAggregateTransposeRule.java:161` | 7 |
| Pull-up changes the nullability of a global `MIN` | `JoinAggregateTransposeRule.java:196` | 7 |
| Pushdown can change an empty-join `SUM` from `NULL` to zero | `AggregateJoinTransposeRule.java:355` | 7 |
| Global grouping can lose its row in `RelBuilder` | `RelBuilder.java:2723` | 7 |

The checkout was unchanged. The read-only request excluded builds and test runs, the supplied skills lacked `javadoc-authoring`, and source searches used `git grep` to avoid a semantic-index write.
