# Final review of `ae7e2e0..HEAD` (CALCITE-7702)

**Scope.** The change is one guard in `JoinAggregateTransposeRule.matches`, three tests in `JoinAggregateTransposeRuleTest` with their XML reference plans, and one Quidem case in `join-agg-transpose.iq`.

**What I did not do.** I ran only the drift script and `git`; I built nothing and ran no tests. `javadoc-authoring` was not among the three skills handed over. I applied `test-authoring` and `english-developer-style` to the comments and tests, and checked the doc-comment rules by hand.

**Checks I made against the code.**
- **Reachability.** The guard can only matter when the join condition is empty-keyed, such as `on true`. `groupOutput` is empty, so `info.leftSet()` must be empty, and `areColumnsUnique(right, {})` then means the right side has at most one row.
- **Equivalence.** With a non-empty input, the original has 1 row × ≤1 right row. The pulled-up plan has one group per right row. They match.
- **Grouping sets.** `isAggregateSupported` already requires `Group.SIMPLE`. A ROLLUP with an empty grouping set therefore cannot reach the guard.
- **`isEmpty` semantics.** `RelMetadataQuery.isEmpty` returns `FALSE` only when the minimum row count is above 0. It returns `TRUE` or `null` otherwise, so `Boolean.FALSE.equals(...)` treats an unknown input as a reason to bail out. That matches the PR description.

## Item 1: comments consistent with the code and with each other

**Drift output.**
- `matches(RelOptRuleCall) @91`: `code-changed, no-comment`. It is an override with no doc comment. The added inline comment is the only comment to check.
- Three test methods: `comment-added`.
- No member is tagged `code-changed, comment-unchanged`.

**Inline comment at `JoinAggregateTransposeRule.java:109-111`.**
- Every sentence is true of the code. The one row on empty input holds for a SIMPLE aggregate with an empty group set. The guard requires `isEmpty(...) == FALSE`.
- There is no narration (`now`, `no longer`) and no callee restatement. `mq.isEmpty` documents only its return values, not this rule's reason.
- The class comment and the neighbouring comments ("Only handle INNER equijoins…", "The right side must be unique…") do not conflict. The class comment says nothing about empty groups, and that is not a contradiction.

**Test Javadocs.** Each first sentence stands alone and says what the test establishes. They carry no change narration. "Pull-up" and "pull" already appear in the base class comment ("group-by pull up transformation") and in test names. No coined terms.

**Wording.** No sentence needs a second parse.

**Findings: none substantive.** One taste finding is in the index.

## Item 2: claimed cases covered

| Claim | Test |
| --- | --- |
| Empty group set, input empty, so no pull and the one row is kept | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput`. End to end, the `join-agg-transpose.iq` case "preserves a row" (`EMP_COUNT=0, DEPTNO=10`, 1 row). |
| Empty group set, input unknown, so no pull ("applies only when metadata proves non-empty") | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` (`emp` scan, no row-count information). |
| Empty group set, input provably non-empty, so the rule still applies | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` (`VALUES (1)`), with `planAfter` in the XML. |
| "A regression test covers this case" | The first and second rows above. |

- **Command lines the change tells anyone to run:** none.
- **Hunks beyond the claim:** none. The XML and `.iq` hunks belong to the tests.

**Findings: none.**

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke.** An inner join's pull-up must preserve the row count of an empty-group aggregate.

**Axes.**
- Input emptiness has three values: known empty, unknown, known non-empty. All three have a test.
- Non-empty group set is the control. The existing pull-up tests group by `deptno` or `job` over `emp`, which may be empty, and they are green on the base commit.
- Execution path: the planner test and the `.iq` result test both cover the empty case. The control arm of the `.iq` file is the existing `deptno` cases.

**Not tested, with no finding.**
- A non-empty input proved by something other than `VALUES`, such as a table with a minimum row count. The guard reads only the `isEmpty` result, so the partitions are covered.
- Pre-existing state: nothing is persisted.

**Findings: none.**

## Item 3a: level, placement, and the environment

- The planner tests run in one process and sit beside the existing tests in the same class, sharing `fixture()`.
- The `.iq` file is the end-to-end layer, in the file that already exercises this rule via `!set hep-rules`.
- Nothing is optional or skipped.

**Findings: none.**

## Item 4: names by content, not by position

- The test names are `…EmptyInput`, `…PotentiallyEmptyInput`, `…NonEmptyInput`.
- The `.iq` comment is "Tests that the rule preserves a row from an aggregate with an empty group set".
- There are no ordinals and no positional references.

**Findings: none.**

## Item 5: the failure report

- `checkUnchanged()` and `check()` compare the whole plan against the XML reference and print the diff.
- There are no boolean assertions and no parameterized ids.

**Findings: none.**

## Item 6: what the writer says it verified

Neither the PR description nor the commit carries a red run on `ae7e2e0` or a mutation verdict. I did not run the suite to supply one.

By reading, the two `NoPull…` tests and the `.iq` case should fail on the base. `on true` reaches the rule, and `testPullAggregate…OnNonEmptyInput` shows the right side is unique on the empty key. This is a reading, not evidence. The writer should state the red run.

## Item 7: siblings of the change

- **`isAggregateSupported`.** It has two call sites. One is the changed `matches`. The other, `AggregateJoinTransposeRule.java:490`, is the opposite transformation, which pushes an aggregate below a join. It is a different rule, not the same defect, and it is out of scope for this task.
- **Other `isEmpty` guards.** I did not read the other rules that move an aggregate across a join. The change's own condition, an empty group set in a pull-up, is specific to this rule.
- **Added set member:** none.

**Findings: none.**

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The inline comment says pull-up "may lose that row" without saying why. After pull-up the group set is non-empty, so an empty input yields no rows. Naming that would make "known non-empty" self-evident. Either wording is correct; the writer may decline this. | Taste | `JoinAggregateTransposeRule.java:110` | 1 |
| No red run on the base commit or mutation verdict is stated for the new tests. | Substantive | PR description / commit | 6 |

**Check not done.** I did not run the tests or the drift script's counterpart on the base, so Item 6 stays a reading. `javadoc-authoring` was unavailable, so the doc-comment checklist was applied by hand from `english-developer-style` and `test-authoring`.
