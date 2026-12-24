I rewrote the CALCITE-7051 tests in `SqlValidatorTest.java`; production code is untouched and nothing is committed. All of `SqlValidatorTest` and `LintTest` pass, as do checkstyle and autostyle on the test sources.

The style and Javadoc skills that `test-authoring` asks to load weren't available here, so I followed the file's own conventions for wording.

Message for the author:

---

**I rewrote the CALCITE-7051 tests; two cases still look wrong in the fix.**

**What changed in the tests**

- **They now assert the result.** The old tests ended in `.ok()`, which only checks that validation doesn't throw. They now compare the full rewritten SQL, including the `COALESCE` operands and the output column name.
- **Each query is its own case.** They are now rows of parameterized tests, so one failure no longer hides the queries after it. All eight original queries are kept.
- **`withLex(Lex.MYSQL_ANSI)`** replaces the repeated casing calls, with the same settings.
- **New cases for the same rule:**
  - an aliased common column
  - join inputs that declare the column in different case
  - a common column from the first join of a chain
  - `GROUP BY` on a common column
  - an exact-case `USING` query with case-sensitive matching
- **New check for case-sensitive matching.** `select "deptno"` must still fail with "not found" for both `USING` and `NATURAL`. The old tests still passed when I made the expansion always ignore case; these two fail.

Without your fix, 15 of the 19 cases fail, with "Column … is ambiguous" or an `AssertionError`. The other four also pass there: exact-case `USING` in each mode, and the two "not found" checks.

**Problems in the fix (not covered by a test, production code unchanged)**

1. **Three-way `NATURAL JOIN` now crashes.** With assertions enabled, `select DEPTNO from emp natural join dept natural join dept as d2` throws an `AssertionError` from `assert qualifiedNode.size() == 2`. Before the fix it reported an ambiguous column. The equivalent `USING` chain already crashed before the fix. From reading the code, with assertions off the third table's column would be left out of the `COALESCE`.
2. **An alias with different case still fails.** With case-insensitive matching, `select deptno as d from emp join dept using (DEPTNO)` still reports "Column 'deptno' is ambiguous". So does `select deptno as d from emp natural join dept`. The likely cause is `fieldAliases.containsKey(name)`, which is always case-sensitive.

I suggest fixing the first in this PR, since the change turns a normal error into a crash. The second is the reported bug on another path, so it fits here too. Each fix should add its query as a row in `commonColumnsInAnyCase`.

**Outside this PR:** an unqualified common column in `WHERE` or `ORDER BY` is still ambiguous, even in exact case, both before and after the fix.
