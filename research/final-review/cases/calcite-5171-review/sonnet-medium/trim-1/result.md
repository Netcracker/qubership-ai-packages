I'm finishing the review. The checks are done and I'm writing the report.

# Final review: CALCITE-7702, `ae7e2e0..HEAD`

I loaded `final-review`, `test-authoring` and `english-developer-style` from the given directory. The `test-authoring` read stopped at line 540 of 981, which covered §§0–7 and the start of §7's principles. `javadoc-authoring` is not in that directory, so I judged the comments against `english-developer-style` §§4–5 alone. I read the task statement and the code and did not build or run anything.

The drift script reported three entries:
- `JoinAggregateTransposeRule.matches(RelOptRuleCall) @91`: `code-changed, no-comment`.
- Three test methods: `comment-added`.

## Item 1: Comments consistent with the code and with each other

**None.**
- `matches` is a `final` override with no doc comment, so there is no unchanged comment to re-read. The inline comment above the existing conditions ("Only handle INNER equijoins with simple aggregates") is still true.
- The new inline comment is true of the code: `Boolean.FALSE.equals(mq.isEmpty(left.getInput()))` is true only when `RelMetadataQuery.isEmpty` proves a minimum row count above zero. It returns `null` otherwise, and `null` blocks the rule. The comment's "known non-empty" matches that.
- The comment gives a reason specific to this call site (the empty-group-set row), so it does not restate `isEmpty`'s contract.
- "Pull-up" is not a coinage. The class comment and the cited papers use "group-by pull up", and the rule says "pulls".
- No sentence narrates the change. The three test comments each fit on one line and do not retell their names.
- I found no over-compressed shapes from §4's table.
- The new comment's second sentence has "may lose that row" without saying when. That is acceptable, and I did not file it.

## Item 2: Claimed cases covered

| Claim | Test |
| --- | --- |
| Empty group set with empty input: rule does not apply | `testNoPullAggregateWithEmptyGroupSetOnEmptyInput` (`where false`), and the `.iq` result query, which returns one row `0 \| 10` |
| Empty group set with unknown emptiness: rule does not apply | `testNoPullAggregateWithEmptyGroupSetOnPotentiallyEmptyInput` (plain `emp` scan) |
| Empty group set with input proven non-empty: rule applies | `testPullAggregateWithEmptyGroupSetOnNonEmptyInput` (`values (1)`), with `planAfter` |
| Non-empty group set: unaffected | Existing `testPullGroupByFromLeft*` tests, which pull over an `emp` scan whose emptiness is unknown |
| Regression test exists | The three tests above and the `.iq` case |

No command is claimed. The `.iq` query runs under the file's `hep-rules` setting, which includes `JOIN_AGGREGATE_TRANSPOSE`.

I found no hunk that goes beyond the claim.

## Item 3: Boundaries, partitions, and the negative control

**None.**
- **Emptiness of the aggregate input:** the three partitions are known empty, unknown and known non-empty, and each has a test.
- **Negative control:** the existing tests with a non-empty group set over an `emp` scan stay green on the base commit. They would also fail if the `!left.getGroupSet().isEmpty()` short-circuit were dropped, because `isEmpty` returns `null` for that scan.
- **Join condition:** an empty group set forces empty join keys, so `on true` is the only shape this guard can see. All three tests use it.
- **Right side:** it must be unique on the empty key set. The positive test's `deptno = 10` filter gives that, and the matching negative tests use the same right side.
- **Earlier state:** none is read or replaced.

**Item 3a, level and placement:**
- The tests are in-process rule tests beside the existing ones, with the same fixture and XML repository.
- The `.iq` case is a result-level control. It runs the rule through `hep-rules` and checks the answer. It has no `!plan`, so it would not notice if the rule stopped matching for another reason. The unit tests cover that, so I label this taste and ask for nothing.

## Item 4: Names by content, not by position

**None.** The method names say what each case is: `OnEmptyInput`, `OnPotentiallyEmptyInput`, `OnNonEmptyInput`. No ordinals.

## Item 5: The failure report

**None.** The tests call `check()` or `checkUnchanged()`, which diff plans against the XML. They contain no boolean assertions.

## Item 6: What the writer says it verified

The change and the task statement carry no red run on the base commit and no mutation verdict.
- The `.iq` query and `testNoPull…OnEmptyInput` should fail on the base commit, since the base returns zero rows or a pulled plan.
- This is not stated anywhere, so I cannot confirm it. I did not run the suite.

## Item 7: Siblings of the change

- `JoinAggregateTransposeRule` is registered once, as `CoreRules.JOIN_AGGREGATE_TRANSPOSE`. Its only use outside tests is `CoreRules.java:672`.
- Other sites where the empty-group-set defect might apply:
  - `AggregateJoinTransposeRule`, which pushes an aggregate down instead of pulling it up, shares only `isAggregateSupported`.
  - The sibling aggregate pull-up rules.
  - I did not read these bodies, so I make no claim about them.
- I read no other caller of `isAggregateSupported`.

## Index

Findings: none. Two taste observations, not requests: the `.iq` case has no `!plan` (Item 3a), and the change states no red run (Item 6).

Not checked: the siblings above beyond their names, and the second half of `test-authoring`, which is §7's remaining principles and §§8–12.
