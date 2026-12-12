# Final review: CALCITE-7702, `ae7e2e0..dd067b6`

I found no correctness defect in the fix itself. The gate in `JoinAggregateTransposeRule.matches` is sound, and the three new unit tests cover the three possible outcomes of the emptiness check. There are two substantive findings: none of the new tests cites CALCITE-7702, and the change does not say whether the new tests were seen failing on the base commit. There are also two taste findings.

**Inputs used:** the diff; the pull request description above as the task statement; the commit message, which has a title and no body; the Javadoc of the test class and of each test; and the drift-script output. The drift script tagged `matches(RelOptRuleCall)` `code-changed, no-comment` and the three new tests `comment-added`. No earlier report exists. I loaded `test-authoring` and `english-developer-style`. No `javadoc-authoring` copy was provided, so I applied that skill's three standing failures from the final-review text alone.

## Item 1: comments consistent with the code and with each other

**Finding 1.1 (substantive): no test links the issue it fixes.**
- **Where:** `core/src/test/java/org/apache/calcite/test/JoinAggregateTransposeRuleTest.java:36-41` (the class Javadoc), `:164-195` (the new tests) and `core/src/test/resources/sql/join-agg-transpose.iq:78`.
- **What is wrong:** the class Javadoc keeps a list headed "Relevant tickets", and that list still names only CALCITE-7604. None of the three new test comments and none of the Quidem comments mention CALCITE-7702 or the defect.
- **What a reader gets wrong:** someone reading `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` cannot tell it is a regression test, or which wrong result it guards against: the original returns one row and the rewritten plan returns none. They could read it as a feature limit and remove it.
- **Request:**
  - Add CALCITE-7702 to the "Relevant tickets" list.
  - Give the regression test a comment in the Calcite form: `Test case for <a href="https://issues.apache.org/jira/browse/CALCITE-7702">[CALCITE-7702] …</a>`, plus one sentence on the lost row.
  - Name `[CALCITE-7702]` in the `.iq` comment too.

**Finding 1.2 (taste): the inline comment hedges a loss that is certain.**
- **Where:** `core/src/main/java/org/apache/calcite/rel/rules/JoinAggregateTransposeRule.java:110`, the sentence "Pull-up adds group keys and may lose that row."
- **Why:** when the input is empty, the new join is empty too. The new aggregate then groups by the right side's columns and returns no rows, so the row is always lost, not "may be" lost. `english-developer-style` §4, *Keep a truth condition in the sentence it limits*, says `may` names no case. The sentence also does not say which keys are added.
- **Preferred wording:** "After pull-up, the right side's columns become group keys, so on empty input the new aggregate returns no rows."

**Finding 1.3 (taste): the Quidem comment reads as if the rule fires.**
- **Where:** `join-agg-transpose.iq:78`, "Tests that the rule preserves a row from an aggregate with an empty group set".
- **Why:** after the fix the rule does not fire on this query. The plan keeps the row because the rule bails out.
- **Preferred wording:** "Tests that the rule does not fire on an aggregate with an empty group set over empty input, so the query still returns one row."

**Other checks, no findings:**
- The other comments in `matches` and `onMatch` are still true. These are the INNER/equijoin note, the group-by-columns note, the uniqueness note, and the remapping comments.
- The three test comments each state their outcome in the first sentence. They agree with their names and with each other.
- The inline comment does not restate what `RelMetadataQuery.isEmpty` already documents (`RelMetadataQuery.java:319-333`).
- No comment narrates the change.
- There are no coined terms. "Pull up" comes from the class Javadoc and `CoreRules.java:671`. "Group keys" matches `relBuilder.groupKey`.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| Empty group set over empty input: the rule must not fire | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`; result checked end to end in `join-agg-transpose.iq:78-90` (one row, `0 \| 10`) |
| Empty group set, emptiness not proven by metadata: the rule must not fire | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| Empty group set, metadata proves the input non-empty: the rule still fires | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` (over `VALUES`) |
| "A regression test covers this case" | The three tests above and the Quidem case |

Read the other way, every hunk belongs to the claimed change: the guard, its tests and the reference XML. No version or dependency changes.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke:** moving the aggregate above the join must return the same rows.

**Axes:** whether the group set is empty, and what metadata says about the input (known empty, unknown, known non-empty).

| Group set | Input known empty | Emptiness unknown | Input known non-empty |
| --- | --- | --- | --- |
| Empty | `…OnEmptyInput` | `…OnPotentiallyEmptyInput` | `…OnNonEmptyInput` |
| Non-empty | — | existing tests over `emp`, e.g. `testPullGroupByWithoutAggregateFunctions` | — |

- **Negative controls:**
  - `…OnNonEmptyInput` fails if the guard is tightened to "never fire on an empty group set".
  - The existing tests with a non-empty group set over `emp` fail if the `!left.getGroupSet().isEmpty() ||` short-circuit is dropped, because metadata returns `null` for `emp`.
- **Mutation check:** `…OnPotentiallyEmptyInput` fails if `Boolean.FALSE.equals(...)` is weakened to `!Boolean.TRUE.equals(...)`.
- **Boundaries:** grouping sets cannot reach this path, because `isAggregateSupported` requires `Group.SIMPLE` (`AggregateJoinTransposeRule.java:137`).
- **Earlier state:** the change reads no persisted state, so there is none to start from.

Result: **none**.

## Item 3a: level, placement, and the environment

**None.** The unit tests are in-process planner tests on the existing `RelOptFixture`, placed next to the class's other tests. The Quidem case sits in the existing `join-agg-transpose.iq` and needs no external service.

## Item 4: names by content, not by position

**None.** Test names and XML case names describe their content. No comment refers to a position or an ordinal.

## Item 5: the failure report

**None.** All checks go through `check()` / `checkUnchanged()`, which print the plan diff against `JoinAggregateTransposeRuleTest.xml`. There are no boolean assertions and no indexed parameterized cases.

## Item 6: what the writer says it verified

**Finding 6.1 (substantive).** Neither the commit message nor the pull request description says the new tests were seen failing on the base commit, or gives a mutation verdict.

- From the diff, `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` and the Quidem case would fail on `dd067b6^`, because the rule fires there. That is inference, not the writer's evidence.
- **Request:** state the red run of these two tests on the base commit.

## Item 7: siblings of the change

**None.**
- `isAggregateSupported` has one other caller, `AggregateJoinTransposeRule.java:490`. That rule pushes the aggregate below the join and already handles an empty group through `hasEmptyGroup()` (`:292`), so this defect does not apply to it.
- An aggregate on the right side reaches this rule only through `JOIN_COMMUTE`, so it passes through the same `matches` gate.
- No other rule pulls an `Aggregate` above a `Join`. The other `isAggregateSupported` methods (`AggregateMergeRule`, `AggregateRemoveRule`) are unrelated private helpers.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Regression tests and the class's "Relevant tickets" list do not cite CALCITE-7702 or the defect | Substantive | `JoinAggregateTransposeRuleTest.java:36-41`, `:164`; `join-agg-transpose.iq:78` | 1 |
| "may lose that row" hedges a loss that is certain on empty input, and does not say which keys are added | Taste | `JoinAggregateTransposeRule.java:110` | 1 |
| The Quidem comment says "the rule preserves a row", but the rule does not fire there | Taste | `join-agg-transpose.iq:78` | 1 |
| No red run on the base commit or mutation verdict is stated | Substantive | commit `dd067b6` message, pull request description | 6 |

The `javadoc-authoring` checklist was not run in full, because no copy was provided under the given skills directory.
