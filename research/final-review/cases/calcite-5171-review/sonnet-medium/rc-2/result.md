# Final review of `ae7e2e0..HEAD` (CALCITE-7702)

I loaded `final-review`, `test-authoring` and `english-developer-style` from the given skills directory. `test-authoring` was only read up to line 539 of 985, so §7 principle 3 onward and §8 to §12 were not read. I ran the drift script and ran no build or tests.

The change adds a guard to `JoinAggregateTransposeRule.matches`, three tests in `JoinAggregateTransposeRuleTest` with their XML plans, and one `.iq` case.

## Item 1: Comments consistent with the code and with each other

Drift script output:
- `matches(RelOptRuleCall)` is tagged `code-changed, no-comment`. It has no doc comment, only the inline comments the change added.
- The three new test methods are tagged `comment-added`.

Findings:
- **Added inline comment** (`JoinAggregateTransposeRule.java:109-111`). Substantive, but narrow: "Pull-up adds group keys and may lose that row" does not say which keys. The reader has to work out that the join columns become group keys, which is the reason the row is lost, and the PR description says exactly that. The request is to say it: "Pull-up makes the right-side columns group keys, so an input with no rows yields no groups and the row is lost." The class Javadoc calls the operation "pulls … from below … to above", so "pull-up" in a comment is close to the field's word and is not a coinage.
- **Callee restatement.** `mq.isEmpty` returns FALSE only when `minRowCount > 0`. The comment's "known non-empty" matches that, so it does not restate the callee's contract. The `isEmpty` Javadoc says it returns "null if not enough information". The comment does not say that null is treated as unsafe, but `Boolean.FALSE.equals` shows it and the comment's last sentence implies it.
- **Class Javadoc.** It lists no match conditions and claims no unconditional pull-up, so the new guard contradicts nothing in it. None.
- **Test comments.** The three Javadocs state the scenario in one sentence each. They do not narrate the change and use no working words. Names and comments agree. None.
- **Terms the change introduces.** The comments use "empty group set", "known non-empty" and "pull". The code and the base docs use the first two, and "pull" comes from the class doc. No coinage.

## Item 2: Claimed cases covered

| Claim | Test |
| --- | --- |
| Empty group set, empty input: the rule must not fire | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` (planner level) and the new case in `join-agg-transpose.iq` (end-to-end result: 1 row, `0`, `10`) |
| Empty group set, input not proven non-empty | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` |
| Empty group set, input proven non-empty: the rule still applies ("applies only when metadata proves" it) | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput`, with a `planAfter` |
| Regression test for the reported plan | the first test and the `.iq` case |

No command line is added. All hunks (rule, tests, XML, `.iq`) are claimed by the PR description. None.

## Item 3: Boundaries, partitions, and the negative control

- **Negative control.** The non-empty-group-set partition is covered by the existing `testPullGroupByFromLeft*` tests, which stay green. The `values (1)` test is the control for the empty group set. None.
- **Finding, substantive (verify by a run).** `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` takes its empty input from `where false`. The plan shows `LogicalFilter(condition=[false])`, which the test never reduces to empty `Values`. `RelMdMaxRowCount` does not appear to treat `Filter(false)` as zero rows. If so, `mq.isEmpty` returns null there, exactly as in the "potentially empty" test, and the two tests exercise the same branch. The first test's name would then promise a case, "known empty", that its body does not distinguish.
  - Request: either make the input provably empty, for example with `PruneEmptyRules` as a pre-rule or a `values` with no rows, or rename or drop one of the two.
  - The guard cannot tell known-empty from unknown, so this costs no behavior coverage. It is a naming and duplication matter, and I could not confirm it without a run.
- **Finding, substantive (verify by a run).** The `.iq` case (`join-agg-transpose.iq`) runs through the full planner. If that planner reduces `where false` first, so the aggregate sits over empty `Values` or becomes constant `Values`, the case passes on the base commit too. It then does not guard the fix. It has no `!plan`, so nothing shows which plan ran. The request is to show that it is red on `ae7e2e0`, or to add a `!plan` that pins the untransformed shape.
- **Other partitions.** Right side with at most one row is required by the empty join key and is already present in the queries. A join that is not `on true` cannot arise with an empty group set, because the leftSet must be empty. None.

## Item 3a: Level, placement, and the environment

The tests sit in the existing `JoinAggregateTransposeRuleTest`, reuse its `sql(...)` fixture, and run in one process. The `.iq` case is an additional end-to-end test. None.

## Item 4: Names by content, not by position

The names say what each case is: `...OnEmptyInput`, `...OnPotentiallyEmptyInput`, `...OnNonEmptyInput`. None.

## Item 5: The failure report

The tests use `check()` and `checkUnchanged()`, which diff plans and print both. None.

## Item 6: What the writer says it verified

Neither the PR description nor the commit message states a red run on the base commit or a mutation verdict. The first two tests are expected to be red on base, because the rule would fire, but nothing records it. The `.iq` case is uncertain, as noted under Item 3. Not stated.

## Item 7: Siblings of the change

- **Helper `isAggregateSupported`.** It is shared with `AggregateJoinTransposeRule`, which pushes in the opposite direction, so the empty-group-set defect does not apply there. I did not read its other callers.
- **Callers of `JOIN_AGGREGATE_TRANSPOSE`.** Only `CoreRules`, this rule and the tests reference it (7 hits under `core`), so there is no other configuration or consumer to update.
- **Docs.** No docs page mentions the rule. None.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Inline comment does not say which keys pull-up adds or why the row is lost | Substantive | `JoinAggregateTransposeRule.java:109` | 1 |
| The empty-input test may take the same branch as the "potentially empty" test, because `Filter(false)` is not provably empty to metadata | Substantive | `JoinAggregateTransposeRuleTest.java:168` | 3 |
| The `.iq` case may not reach the rule on the base commit, and shows no plan | Substantive | `join-agg-transpose.iq:78` | 3 |
| No red run or mutation verdict stated | Substantive | PR description | 6 |

I could not check the metadata behavior of `Filter(false)` or the red or green status on base, because the project was not built or run. The two Item 3 findings depend on that.
