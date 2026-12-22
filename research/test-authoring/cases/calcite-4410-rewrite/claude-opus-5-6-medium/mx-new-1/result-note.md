I rewrote the tests the commit added in `SqlValidatorTest.java`; production code is unchanged and nothing is committed. All of `SqlValidatorTest` passes, as do `:core:checkstyleTest` and `:core:autostyleJavaCheck`. While checking, I found that the fix makes one query fail that used to validate (first item under open defects).

**Message for the author of the pull request**

I replaced `testSelectJoinUsingCommonColumnCaseSensitive` and `testNaturalJoinCommonColumn` with 16 tests.

**What changed and why**
- **They check the expansion.** `.ok()` only shows that validation didn't throw, so a wrong `COALESCE` or a wrong output column name would have passed. All eight original queries are kept and now use `rewritesTo` with the full expected SQL.
- **One query per test.** A failure no longer hides the queries after it, and each name states the match mode, join kind and expected result.
- **Shorter setup.** `withLex(Lex.MYSQL_ANSI)` replaces the three repeated casing and case-sensitivity calls.
- **New cases:**
  - join columns whose names differ only in case, for `USING` and `NATURAL`
  - `GROUP BY` on the common column, for both. These check the row type, because the rewritten SQL has an `AS` inside `GROUP BY`, which I didn't want to pin.
  - an aliased common column
  - a common column of a nested join
  - case-sensitive matching still rejecting `"deptno"`, for both

**Evidence:** 13 of the 16 fail on the parent commit's validator. The other three pass there: `DEPTNO` with `USING (DEPTNO)`, and the two rejections. The rejections do fail if `expandExprFromJoin` always ignores case.

**Open defects, not fixed or covered by tests** (all with case-insensitive matching)
1. **Regression from this change:** `select DEPTNO from emp join dept using (DEPTNO) join (select deptno from dept) as d3 using (DEPTNO)` validated before. It now hits `assert qualifiedNode.size() == 2`, because `d3.deptno` now matches too. The three-way `NATURAL JOIN` changes from an "ambiguous" error to the same `AssertionError`, in case-sensitive mode as well. The case-sensitive `USING` form already failed this way. I'd fix this before merging.
2. **Alias with different case:** `select deptno as x from emp join dept using (DEPTNO)` still reports "Column 'deptno' is ambiguous". So does `select deptno as x from emp natural join dept`. The `fieldAliases.containsKey(name)` lookup is still case-sensitive.
3. **`GROUP BY` with different case:** `select DEPTNO from emp join dept using (deptno) group by deptno` fails with "Expression 'EMP.DEPTNO' is not being grouped". The `NATURAL` form does too. Probably the two expansions differ only in their `AS` name.
4. **Oracle conformance:** `select emp.deptno from emp join dept using (DEPTNO)` is accepted, although qualifying a common column should be rejected. `validateQualifiedCommonColumn` still uses `names.contains`.

I propose fixing 2–4 here or in a follow-up issue, each with a test for its query.
