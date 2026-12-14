I added three rule tests for CALCITE-7702, and nothing is committed. The class passes with the fix: 10 of 10, and checkstyle and autostyle are clean. The tests are in `JoinAggregateTransposeRuleTest` with their plans in `JoinAggregateTransposeRuleTest.xml`. I didn't touch the production code, apart from swapping the old rule in briefly for the red run and restoring it.

**Tests added**

Each test joins a `count(*)` aggregate with an empty `GROUP BY` to a one-row `limit 1` subquery on `true`. The join condition is `true` because it is the only equi-join shape in which an empty group set reaches the new guard. All three go through the Hep fixture that the neighboring tests use.

- **`testNoPullGlobalAggregateOverEmptyInput`:** the aggregate's input is `limit 0`, so `isEmpty` is `TRUE`. The plan must stay unchanged, because the original query returns one row (`c = 0`) and the pulled-up form returns none.
- **`testNoPullGlobalAggregateOverInputThatMayBeEmpty`:** the input is a plain `emp` scan, so `isEmpty` is `null`. The plan must stay unchanged. This pins the "known non-empty" wording of the guard, which blocks unknown emptiness as well as proven emptiness.
- **`testPullGlobalAggregateOverInputKnownToBeNonEmpty`:** the input is `values (1), (2)`, so `isEmpty` is `FALSE`. The rule must still fire. This is the control showing the guard doesn't turn the rule off for every empty group set. The expected `planAfter` is in the XML.

The non-empty group set partition is already covered by the existing tests, so I added nothing for it.

**Checked by running**

- **Red on the base commit:** with the pre-fix rule swapped in, the first two tests fail because the rule fires. With the fix they pass.
- **The control:** the third test passes on both versions, which is correct, since its outcome doesn't depend on the fix.
- **The reference XML:** I wrote it from the actual output after reading each plan. The one pulled-up plan checks out by hand. It groups by `m` and counts to 2 over the cross join of 2 rows and 1 row, which equals the original single row.

**Proposed, not done**

- **Value-level check:** a result-level test would be the stronger evidence, because these plan tests only show the rule is blocked or allowed. `join-agg-transpose.iq` could run the empty-input query and assert a single row with `c = 0`. I didn't add it because `testNoPullGlobalAggregateOverEmptyInput` already shows the rewrite is blocked. If you want it, the sensible place is that file's existing `hep-rules` section.
- **Comments:** I added no javadoc, since each test name states the scenario and outcome. The neighbors do carry short javadoc, so add some if you prefer that look.
