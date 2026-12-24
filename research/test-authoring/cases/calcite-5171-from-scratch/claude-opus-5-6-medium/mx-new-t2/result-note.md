I added four test cases for CALCITE-7702 and found a separate crash in the same rule that needs a decision from you. Production code is unchanged and nothing is committed.

## Tests added

**Plan tests in `JoinAggregateTransposeRuleTest`** (reference XML updated). They use `count(*)` with no `GROUP BY`, cross-joined to a single row, and differ only in the aggregate's input:

| Test | Aggregate input | Expected | Before the fix |
|---|---|---|---|
| `testNoPullEmptyGroupSetWhenInputMayBeEmpty` | `emp` | plan unchanged | fails: the aggregate is pulled up |
| `testNoPullEmptyGroupSetWhenInputIsKnownToBeEmpty` | `emp limit 0` | plan unchanged | fails: the aggregate is pulled up |
| `testPullEmptyGroupSetWhenInputIsKnownToBeNonEmpty` | a two-row `VALUES` | aggregate pulled up | passes |

The third test stops the guard from becoming too strict. It fails if the guard is reduced to `!left.getGroupSet().isEmpty()`. Aggregates with group keys are already covered by the existing tests.

**Query result in `join-agg-transpose.iq`.** This counts `emp where deptno = 99`, which matches no rows, with the rule enabled. It must return one row, `0, 1`; before the fix it returned no rows. The plan tests can't show the lost row itself. I left out `!plan` because the plan tests already cover it.

With the fix, `JoinAggregateTransposeRuleTest` and `CoreQuidemTest` pass, as do checkstyle for the test sources and autostyle. I did not run the rest of the `core` suite. I also added the ticket to the test class's "Relevant tickets" list.

## Proposed, not done

**The rule still crashes on some aggregates without group keys.** This query fails with the rule enabled, both before and after your fix:

```sql
select g.s, d.x
from (select sum(v) as s from (values (10), (20)) as t (v)) g
cross join (values (1)) as d (x)
```

```
AssertionError: Cannot add expression of different type to set
S: INTEGER -> INTEGER NOT NULL
```

- **Cause:** `SUM` over a `NOT NULL` column is nullable without group keys. Once the pull-up adds keys, it becomes `NOT NULL`, so the row type changes. From the type rules I'd expect `MIN` and `MAX` to do the same, but I didn't run them.
- **Your guard still lets it through:** the input is known to be non-empty, so the rule fires.
- **Possible fixes:** cast the aggregate results back to the original join's field types in the final project, or never pull up an aggregate without group keys. The second is simpler, but it would reverse `testPullEmptyGroupSetWhenInputIsKnownToBeNonEmpty`.

I'd handle this in this PR or a follow-up ticket, with the query above as its regression test. I left that test out because it would fail today.
