I added tests for CALCITE-7702 and changed no production code; nothing is committed. The tests, `autostyleCheck` and `checkstyleTest` pass.

One suggestion for you, separate from the PR message: `AGENTS.md` could note that a Quidem `.iq` run reports every differing block of the script, as a file diff. I haven't edited it.

---

**Message for the PR author**

I added tests for the new guard. It matters only for an aggregate with an empty group set, where the join can only be `ON true` with a right side of at most one row.

**Planner tests** (`JoinAggregateTransposeRuleTest`, with their plans in the XML):

| Test | Aggregate input | Expected |
| --- | --- | --- |
| `testNoPullAggregateWithEmptyGroupSetWhenInputMayBeEmpty` | `emp where sal > 10000` (emptiness unknown to the planner) | plan unchanged |
| `testNoPullAggregateWithEmptyGroupSetWhenInputIsEmpty` | `emp where false` (known empty) | plan unchanged |
| `testPullAggregateWithEmptyGroupSetWhenInputIsNotEmpty` | `values 1` (known non-empty) | aggregate pulled above the join |

**End-to-end** (`join-agg-transpose.iq`): the plan tests don't show the wrong result itself, so I added two queries with their rows and physical plans:
- `count(*)` over the filtered `emp`, cross joined with one row, returns `0 | 10`.
- The same shape over `values 1` returns `1 | 10`, with the aggregate still pulled up.

Grouped aggregates, where the rule should keep firing, are already covered by the existing tests.

**Checks that the tests can fail** (run on a copy of the repository):

| Rule variant | What failed |
| --- | --- |
| Before your fix | both "no pull" planner tests; the `.iq` file, which got 0 rows instead of `0 \| 10` |
| `!Boolean.TRUE.equals(...)`, so unknown emptiness is allowed | the "may be empty" planner test and the `.iq` file |
| Always refuse an empty group set | the "is not empty" planner test and the `.iq` file |

**Not done:** the guard is conservative. `select count(*) from emp` is no longer pulled up even though the table has rows, because the planner can't prove it. That follows from your "known non-empty" requirement, so I added no separate test or change for it.
