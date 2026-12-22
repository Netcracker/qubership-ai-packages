Done: I added tests and the fix passes them, but the rule can still give a wrong plan when the aggregate's input is a `TABLESAMPLE` (details below).

**Message for the PR author**

I added tests for CALCITE-7702. There are no production changes and nothing is committed.

**Plan tests** (`JoinAggregateTransposeRuleTest`, plus reference plans in the `.xml`). Each joins a `count(*)` with no `GROUP BY` to a one-row `VALUES` on `true`:

| Test | Aggregate input | Expected | Without the fix |
| --- | --- | --- | --- |
| `testNoPullGlobalAggregateOverPossiblyEmptyInput` | table scan (emptiness unknown) | plan unchanged | fails |
| `testNoPullGlobalAggregateOverEmptyInput` | `where false` (known empty) | plan unchanged | fails |
| `testPullGlobalAggregateOverNonEmptyInput` | two-row `VALUES` (known non-empty) | rule still fires | passes |

The third test stops the fix from being widened to block every aggregate without `GROUP BY`. The existing tests already cover aggregates with `GROUP BY`.

**Query test** (`join-agg-transpose.iq`): a count over a filter that matches no rows must return one row containing `0`. Without the fix it returns no rows. The plan tests can't show that wrong result.

**Checks**
- With the fix, `JoinAggregateTransposeRuleTest`, `CoreQuidemTest` and `CoreQuidemTest2` pass, as do `autostyleCheck` and `checkstyleTest` for `core`. I did not run the rest of the test suite.
- I broke the new condition four ways in a scratch copy, and at least one test failed each time: allowing unknown emptiness, allowing any known emptiness, never pulling up an aggregate without `GROUP BY`, and requiring non-empty input for grouped aggregates too.

**Still wrong, not fixed and not covered by a committed test**
- **`TABLESAMPLE`:** the rule still fires for `count(*)` over `(values (10), (20))` sampled with `bernoulli(1)`. I confirmed this with a temporary test in the scratch copy. The sample can return no rows, and then the rewritten plan loses the `0` row.
  - The likely cause is that `RelMdMinRowCount` passes the input's minimum row count through `Sample`, so `isEmpty` answers "not empty". Returning 0 there looks like the fix; I suggest a separate ticket.
- **`LIMIT` under the Volcano planner (from reading the code, not run):** `RelMdMinRowCount.getMinRowCount(RelSubset)` returns a `Sort`'s literal `fetch` as the *minimum* row count. `LIMIT 5` over an empty table could then count as non-empty and let the rule fire. It is worth checking in the same ticket.
