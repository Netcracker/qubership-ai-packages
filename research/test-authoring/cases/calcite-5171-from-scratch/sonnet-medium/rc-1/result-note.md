I added three plan tests to `JoinAggregateTransposeRuleTest` and regenerated the matching `JoinAggregateTransposeRuleTest.xml`. They pass on HEAD, and the two "does not apply" tests fail on the parent of 679808f. I did not change production code or commit.

**Rule and axes.** The bug: an aggregate with an empty group set returns one row on empty input, and pulling it above the join loses that row. The rule must now fire only when the aggregate input is provably non-empty. The inputs that decide this are the group set and `mq.isEmpty(input)`, which is TRUE, FALSE or null.

I used `join … on true` against a single-row aggregate. That is the only way an empty-group-set aggregate gets past the existing key checks and the uniqueness check.

**Tests added** (all through `RelOptFixture` with `CoreRules.JOIN_AGGREGATE_TRANSPOSE`, in the file's existing shape):
- `testNoPullGlobalAggregateOverEmptyInput`: `count(*)` over `emp where false`, so `isEmpty` is TRUE. The plan must stay unchanged. This is the reported wrong-plan case.
- `testNoPullGlobalAggregateOverInputOfUnknownEmptiness`: `count(*)` over `emp`, so `isEmpty` is null. The plan must stay unchanged. It would catch a "not TRUE" check written in place of "is FALSE".
- `testPullGlobalAggregateOverNonEmptyInput`: `count(*)` over `values (1)`, so `isEmpty` is FALSE. The rule must still fire. It keeps the new guard from turning the rule off for every empty-group-set aggregate.

The existing tests already cover the non-empty group set partition with an input that may be empty, so I added nothing there.

**Red run on base.** I temporarily restored the old `JoinAggregateTransposeRule.java` from the parent commit and ran the class: the two "does not apply" tests fail, and the "fires on non-empty input" test passes, as a control should. I then restored the file with `git checkout HEAD --`, and `git status` shows only the test `.java` and `.xml` modified.

**Proposed, not done:**
- A Quidem `.iq` test that runs the query and checks the returned row. The test class says it aims to keep unit and Quidem tests aligned, and these tests only compare plans. I did not add one.
- I did not look for other rules with the same flaw, such as other aggregate pull-up rules that may lose the empty-input row.
- I'm proposing no stack line for the repository's instructions file. The existing tests give the stack: JUnit 5 with the DiffRepository plan comparison.
