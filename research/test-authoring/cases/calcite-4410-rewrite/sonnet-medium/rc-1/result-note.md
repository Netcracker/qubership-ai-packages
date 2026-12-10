I rewrote the two tests from CALCITE-7051 in `SqlValidatorTest.java`, and nothing is committed or staged. Production code is untouched. The whole `SqlValidatorTest` class passes (553 run, 0 failed, 7 skipped), and checkstyle and autostyle are clean.

**What I changed**
- **Assertions:** The old tests only called `.ok()`, which passes whenever the query validates. A wrong expansion, such as the wrong alias casing or no expansion at all, would still pass. They now use `rewritesTo(...)` with the expected SQL written out as a literal. Each expected string is the `COALESCE` over both sides' columns, aliased with the casing written in the select list. I worked that out from the fix's intent, and the actual output then matched it.
- **One case per test:** Each case was a separate query inside one method, and `rewritesTo` stops at the first mismatch, so one failure hid the rest. The queries are now rows of a `@ParameterizedTest`, and each row has its own readable name, for example "USING in lower case, select list in upper case".
- **Case-insensitive test:** `testCommonColumnIsExpandedWhenNamesMatchIgnoringCase` has six rows. Four cover the upper/lower combinations of the select list against `USING`. Two cover `NATURAL JOIN` in upper and lower case.
- **Case-sensitive test:** `testNaturalJoinCommonColumnIsExpandedWhenCaseSensitive` has two rows, upper and lower case. It stays separate because it runs with different settings.
- **Names and style:** The names say what is expected, and no assertion is repeated. The Javadoc keeps the JIRA link. The file had no parameterized tests before, so this adds the JUnit params imports. This JUnit version has no `argumentSet`, so I used `named(...)` instead.
- **Red on the base commit:** I ran the new tests against `HEAD~1` in a separate worktree, since removed. 7 of the 8 cases fail there and all 8 pass on the fix. The one that already passed is `USING (DEPTNO)` with `DEPTNO` selected, which is the same-case control.
- **Behavior change:** On the base commit the `NATURAL JOIN` rows fail even with case-sensitive matching, because natural joins were not expanded before this commit. That is the behavior the commit moved, so asserting the expansion is intended.

**Proposed, not done**
- **Ordinary `USING` with a non-key column:** I added no row for a join with a non-common column in the select list. It isn't affected by this fix, but a control showing it stays unexpanded would round out the set.
- **Three-way left-deep joins:** The code recurses into `join.getLeft()`, and no test covers it with case-insensitive matching. I'd add one if you want that path pinned.
- **Stack line in `CLAUDE.md` or `AGENTS.md`:** I haven't written one. The facts I found are that `rewritesTo` stops at the first mismatch and compares the whole SQL string, and that `SqlValidatorTest` has no existing parameterized tests. If you'd like them recorded as a one-line stack note, say so.
