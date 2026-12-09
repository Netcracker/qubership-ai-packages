I rewrote the tests that CALCITE-7051 added in `SqlValidatorTest.java`. Production code is untouched and nothing is committed. The full `SqlValidatorTest` passes with the fix.

**What I changed**
- **Assertions:** the old tests called `.ok()`, which only checks that validation doesn't throw. The commit changes what the validator expands a common column to, so `.ok()` could not catch a wrong expansion. The new tests use `rewritesTo(...)` with hand-written expected SQL. Each one pins the `COALESCE(EMP.DEPTNO, DEPT.DEPTNO)` and the `AS` alias, which keeps the spelling the user selected (the other half of the fix).
- **Structure:** the two tests with four queries each are now nine tests with one scenario each. A failure names its case and no longer hides the ones after it. Names read as scenario and outcome, for example `usingColumnSelectedInLowerCaseExpandsWhenUsingListIsUpperCase`.
- **Setup:** the four-line case-insensitive setup, repeated eight times, is now one helper, `caseInsensitiveWithIdentifierExpansion(sql)`. The SQL and expected text stay in each test body.
- **Case-insensitive cases:**
  - USING with select item and list spelled `DEPTNO`/`DEPTNO`, `deptno`/`deptno`, `DEPTNO`/`deptno` and `deptno`/`DEPTNO`.
  - NATURAL JOIN with `DEPTNO` and `deptno`.
- **Case-sensitive tests:**
  - **USING and NATURAL:** one test each. The old NATURAL test ran `DEPTNO` and `deptno` here, but the default casing upper-cases both, so they were the same input and I kept one.
  - **New rejection test:** `select deptno from EMP join DEPT using (DEPTNO)` with case-sensitive names must still fail with "Column 'deptno' not found in any table". Without it, nothing stops `caseSensitive` being ignored. I match only the start of the message, because the validator appends a "did you mean" suffix.
- **Comments:** I kept the JIRA link as a one-line Javadoc on each test, per Calcite convention, and dropped the stray "select common columns in NATURAL JOIN" note.

**Checked on the base commit**
I temporarily put `HEAD~1`'s `SqlValidatorImpl.java` back, ran `SqlValidatorTest`, then restored it (`git status` shows only the test file modified).
- These six fail on the base commit:
  - both NATURAL JOIN tests with case-insensitive names
  - the case-sensitive NATURAL test
  - the three USING cases whose spelling isn't `DEPTNO`/`DEPTNO`
- These three pass on the base commit. They are controls showing the old behaviour still holds:
  - USING with `DEPTNO`/`DEPTNO`
  - case-sensitive USING
  - the case-sensitive rejection

**Proposed, not done**
- A test for a join of three or more tables, where the code recurses into the left join. The commit didn't change that path.
- A test for qualified references such as `emp.deptno`, which this commit doesn't touch.
- A stack line for the repo's instructions. There is no `AGENTS.md` or `CLAUDE.md` here, so I wrote nothing. A line like `Tests: JUnit 5 engine; SqlValidatorFixture (rewritesTo/fails)` could go there if you agree.
