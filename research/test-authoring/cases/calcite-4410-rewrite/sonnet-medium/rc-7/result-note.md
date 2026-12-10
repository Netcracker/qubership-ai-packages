Message for the author of the pull request:

---

**What I changed in the tests (`SqlValidatorTest.java`)**

- **Assertions.** The old tests called `.ok()`, which only checks that the query validates. They didn't check what the fix changed, which is how the common column gets expanded. Reverting the fix would have failed none of the lower-case USING cases. Every case now uses `rewritesTo(...)` with a hand-written expected rewrite, for example `COALESCE(EMP.DEPTNO, DEPT.DEPTNO) AS deptno`.
- **Structure.** Each query now has its own test, with a name that says the scenario. Before, four queries shared each method. `rewritesTo` stops at the first mismatch and doesn't say which query failed, so a failure in one query would have hidden the rest.
- **Names.** The old names were `testSelectJoinUsingCommonColumnCaseSensitive` (the tests actually run case-insensitive) and `testNaturalJoinCommonColumn`. The new ones are `testJoinUsingCommonColumnSelectedIn{Upper,Lower}CaseAndNamedIn{Upper,Lower}Case` and `testNaturalJoinCommonColumnSelectedIn{Upper,Lower}Case`. I also added `testNaturalJoinCommonColumnIsExpandedWhenCaseSensitive`.
- **Helper.** The four fixture settings repeated 8 times (`withCaseSensitive(false)` and so on) moved into `caseInsensitiveWithExpansion(sql)`. The query and the expected rewrite stay in each test body.
- **Inputs kept.** I kept all 8 original inputs and the case-sensitive natural join, which is now `testNaturalJoinCommonColumnIsExpandedWhenCaseSensitive`. I dropped only the case-sensitive `select deptno from emp natural join dept` query. It is the same partition as the case-sensitive upper-case one, since unquoted names are folded to upper case.
- **Comment.** The garbled comment on the natural-join test is gone. The names carry the scenario, so only the JIRA link remains.

**Evidence**

- With the fix, all 7 tests pass.
- I temporarily restored the pre-fix `SqlValidatorImpl` and re-ran them. Six tests fail on the old code and the production file is restored. The failures are the lower-case or mixed-case USING queries, both case-insensitive natural-join queries, and the case-sensitive natural join, which the old code never expanded at all. They fail on the rewrite text, not on a missing symbol.
- `testJoinUsingCommonColumnSelectedAndNamedInUpperCase` passes on the old code too. It is the control: it shows the other cases fail because of the case mismatch and not because of the setup.

**Proposed, not done**

- **Qualifier casing.** With `emp`/`dept` written in lower case, the rewrite is ``COALESCE(`EMP`.`DEPTNO`, ...)`` over ``FROM ... AS `emp` ``. The qualifier doesn't match the alias it refers to. It only works because names match case-insensitively, and I pinned the output as it is. If that is unintended, it is a separate production bug.
- **Other join types and more tables.** There are no cases for outer joins, a USING column with the table alias written in a different case, or a three-way join. The second branch of `expandExprFromJoin`, which recurses into a left-deep join, is untested for case-insensitive matching.
- **Stack line.** I'm not proposing one for the repository's instructions. The harness facts I needed (`rewritesTo` stops at the first mismatch and doesn't name the query) came from reading `SqlValidatorFixture.java:410-420`, and I didn't run a two-case break to confirm them.

I did not commit.
