I rewrote the CALCITE-7051 tests in `SqlValidatorTest.java`; nothing else changed and nothing is committed. `SqlValidatorTest` passes (557 run, 0 failed, 7 skipped), as do `LintTest`, checkstyle and autostyle for `core`. I ran the comparisons below in scratch copies of the repository.

Message for the pull request author:

---

I rewrote the tests this PR adds to `SqlValidatorTest`. The production code is unchanged.

**Why**

- **The tests checked only that validation succeeded.** Every query ended in `.ok()`, so nothing looked at the expansion this PR changes. They still pass if the code produces `COALESCE(EMP.DEPTNO, EMP.DEPTNO)`, or if it always ignores case.
- **One failure hid others.** Each method ran four queries and stopped at the first failure.

**What changed**

- **All eight of your queries are kept, one test each.** Each now uses `rewritesTo` with the full expected SQL. That checks both sides of the `COALESCE`, and that the output column keeps the spelling used in the `SELECT` list.
- **The repeated case-insensitive setup is now one helper**, `ignoringCase(sql)`.
- **I added four cases:**
  - An aliased `USING` column, `deptno as d ... using (deptno)`.
  - A common column of a nested join, which covers the recursion into the left input.
  - `"deptno"` is still rejected under case-sensitive matching, once for `USING` and once for `NATURAL JOIN`.

Nine of the 12 tests fail without your fix, with either `Column ... is ambiguous` or an `AssertionError`. The other three pass both ways: the two rejections, and `DEPTNO` with `using (DEPTNO)`. The rejections fail if matching always ignores case.

**Problems I found but did not fix or test**

1. **An aliased column still fails when its case differs.** With case-insensitive matching, both of these still report `Column 'deptno' is ambiguous`, as they did before the fix:
   - `select deptno as d from emp join dept using (DEPTNO)`
   - `select deptno as d from emp natural join dept`

   The likely cause is `fieldAliases.containsKey(name)` in `expandExprFromJoin`, which is an exact-case lookup. I suggest fixing it in this PR, with these two queries as tests.
2. **The Oracle check on qualified common columns still depends on case.** With `ORACLE_10` and case-insensitive matching, `select EMP.DEPTNO from EMP join DEPT using (deptno)` is accepted, but `using (DEPTNO)` is rejected with `Cannot qualify common column`. `EMP.deptno` with `NATURAL JOIN` is also accepted. `validateQualifiedCommonColumn` compares with `names.contains(...)`. This could be a separate issue.

The fix also changes default, case-sensitive behaviour: `select deptno from emp natural join dept` used to be rejected as ambiguous and now works. The JIRA title mentions only `USING` with `caseSensitive` false, so the PR description should say so.
