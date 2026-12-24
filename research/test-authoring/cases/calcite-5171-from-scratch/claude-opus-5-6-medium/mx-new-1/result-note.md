The CALCITE-7702 fix now has tests, and they pass. They're uncommitted, and I didn't change production code. The message for the PR author:

> I added tests for the rule this fix restores: an aggregate with no `GROUP BY` returns one row even when its input is empty, and pulling it above the join must not lose that row.
>
> **Plan tests** (`JoinAggregateTransposeRuleTest` and its XML), one for each answer `mq.isEmpty` can give for the aggregate's input:
> - `testNoPullAggregateWithoutGroupByWhenInputMayBeEmpty`: the input is a plain `emp` scan, so emptiness is unknown and the plan must stay unchanged. This fails if the guard rejects only inputs known to be empty.
> - `testNoPullAggregateWithoutGroupByWhenInputIsKnownEmpty`: the input is `emp where false`, and the plan must stay unchanged.
> - `testPullAggregateWithoutGroupByWhenInputIsKnownNonEmpty`: the input is a two-row `VALUES`, and the rule must still fire. This fails if the guard rejects every empty group set.
>
> **Result tests** (`join-agg-transpose.iq`), because the plan tests don't show the rows a user gets:
> - A `count(*)` over `emp where deptno = 99`, cross joined with one row, returns `0, 1`.
> - The same query over the two-row `VALUES` returns `2, 1`. The expected plan confirms that the aggregate was pulled up.
>
> **Checks:** on the parent commit, both `NoPull` tests fail because the aggregate is pulled up, and the `deptno = 99` query returns 0 rows instead of 1. The two non-empty cases pass there as well, so the fix keeps that behavior. With the fix, `JoinAggregateTransposeRuleTest` and `CoreQuidemTest` pass, as do `:core:checkstyleTest` and `:core:autostyleCheck`. I did not run the full `core` suite.
>
> Aggregates with a `GROUP BY` skip the new condition and are already covered by the existing tests, so I added none for them. I also added the ticket to the test class's list of relevant tickets.
>
> I have no further changes to propose for this PR.

**For you, not the PR:**
- **Suggested `AGENTS.md` line:** I haven't added this, so tell me if you want it: "Tests: JUnit 5; planner-rule plans in `DiffRepository` XML; query results in Quidem `.iq` files, where one run reports every mismatch in a file as a content diff."
- **Companion skills not used:** the test-authoring skill also asks for `english-developer-style` and `javadoc-authoring`. Neither is available in this session, so I followed the wording of the neighboring tests.
