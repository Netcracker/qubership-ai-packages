I rewrote the two tests that CALCITE-7051 added to `SqlValidatorTest.java`. Production code is untouched and nothing is committed. `SqlValidatorTest` passes in full (554 tests), and `autostyleJavaCheck` and `checkstyleTest` are clean.

**What I changed**
- **The old tests only checked that validation succeeded.** They called `.ok()`, which doesn't look at what the validator produced. The fix changes the expansion itself: a `COALESCE` over both sides, with an alias taken from the select item's spelling. A wrong alias or a wrong expansion would still have passed. Each case now asserts the full rewritten SQL with `rewritesTo(...)` and a literal expected string.
- **One test per query.** Each test was four unrelated queries. `ok()` stops at the first failure, so the other three were hidden when one failed, and the test name said nothing about which input broke. There are now 9 tests, named for the select item's spelling and the `USING` spelling.
- **Shared setup.** The five-line chain of `withCaseSensitive`, `withValidatorIdentifierExpansion`, `withQuotedCasing` and `withUnquotedCasing` was pasted into every query. It is now one helper, `insensitiveWithExpansion(sql)`, and the query stays whole in each test.
- **Inputs kept.** All eight original queries are still covered. I added one control: a case-sensitive `USING` join where `select deptno` against `using (DEPTNO)` must still fail with "Column 'deptno' not found in any table". It shows the new matching happens only when case-insensitive.

**Red on the base commit**
I temporarily restored `SqlValidatorImpl.java` from `HEAD~1`, ran the suite, and put it back. 7 of the 9 tests fail there, each with an actual rewrite that differs from the literal, and all pass on the fix.
- The two that pass on the base are the controls: `DEPTNO` against `using (DEPTNO)`, and the case-sensitive failure.
- The case-sensitive `NATURAL JOIN` tests also fail on the base. Before the fix, a `NATURAL` common column was never expanded to a `COALESCE`, so this commit changes behavior there for every casing, not only for case-insensitive matching. The commit message and the JIRA description don't mention that.

**Proposed, not done**
- No test covers a three-way left-deep join, which exercises the recursive call in `expandExprFromJoin`.
- No test covers a case-insensitive `NATURAL` join where the two sides spell the column differently, as in the existing `testNaturalJoinCaseSensitive`. The new tests don't cover it either.
