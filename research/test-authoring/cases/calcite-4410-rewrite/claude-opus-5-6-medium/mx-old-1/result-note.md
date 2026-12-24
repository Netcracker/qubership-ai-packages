I rewrote the CALCITE-7051 tests in `SqlValidatorTest.java`; nothing is committed and the production code is unchanged. `SqlValidatorTest` passes (559 run, 0 failed, 7 skipped), and so do Checkstyle and Autostyle on the test sources. I ran only that test class, not the full build.

Message for the pull request author:

---

I rewrote the tests this change adds to `SqlValidatorTest`. The fix itself is untouched.

**What was wrong with the old tests**
- They only called `.ok()`, so a wrong expansion or a wrong output column name would have passed. For example, naming the output column after the `USING` spelling instead of the `SELECT` spelling still validates.
- Each test chained four queries, so the first failure hid the rest.

**What changed**
- **`testUnqualifiedCommonColumnExpandsToCoalesce`** is parameterized and replaces both tests. All eight of your queries are kept, and each now checks the full rewritten SQL.
    - `Lex.MYSQL_ANSI` replaces the three case-insensitive settings, and `Lex.ORACLE` replaces the case-sensitive default. The values are the same.
    - I added four queries:
        - an aliased column in a `NATURAL JOIN`
        - tables that spell the column differently
        - a three-way `USING` join
        - a three-way `NATURAL` join
- **`testGroupByMatchesCommonColumnCaseInsensitively`** is new, because your fix also corrects `GROUP BY`. It checks the row type only: the rewritten SQL contains `GROUP BY COALESCE(…) AS …`, which looks invalid and which I didn't want to lock in. That output was there before your change.
- **`testCommonColumnInOtherCaseIsNotFoundWhenCaseSensitive`** is new. It checks that `"deptno"` still doesn't match `DEPTNO` when matching is case-sensitive.

**How I checked them**
- Without your fix, 12 of the 14 cases fail: 11 with `Column … is ambiguous`, and `select deptno … using (deptno)` with an `AssertionError`.
- The other two pass either way: `select DEPTNO … using (DEPTNO)` and the case-sensitive test.
- The case-sensitive test is the only one in the class that fails if the new code always ignores case.

**Still broken with case-insensitive matching (not fixed, no tests added)**
1. **Aliased columns:** `select deptno as d from emp join dept using (DEPTNO)` still fails with `Column 'deptno' is ambiguous`, and so does `select deptno as d from emp natural join dept`. The likely cause is `fieldAliases.containsKey(name)` in `expandExprFromJoin`, which is an exact-case lookup. I suggest fixing this here, with those two queries as extra rows.
2. **Qualified columns under Oracle conformance:** `select emp.deptno from emp join dept using (DEPTNO)` is accepted, but should fail with `Cannot qualify common column`. `validateQualifiedCommonColumn` compares names by exact case. This could be a follow-up.

**Broken whatever the case, and older than this change**
- An unqualified common column in `WHERE` is reported as ambiguous.
- So is one selected from a `NATURAL JOIN` that is then joined with `ON`.

Both probably belong in separate issues.
