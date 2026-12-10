I rewrote the two tests from CALCITE-7051 as nine single-query tests in `SqlValidatorTest.java`. They pass, along with the rest of `SqlValidatorTest` (554 run, none failing), and `checkstyleTest` and `autostyleJavaCheck` are clean. I didn't touch production code or commit anything.

**What I changed and why**

- **The old tests couldn't catch a wrong expansion.** They called `.ok()` with identifier expansion on, which only checks that validation doesn't throw. They never looked at what the validator expanded the column to. The new tests use `rewritesTo` with the expansion written out as a literal: `COALESCE(EMP.DEPTNO, DEPT.DEPTNO) AS <name as written in the select list>`. The expected alias follows the select item's spelling, which is what the fix produces. I took that value from the validator's actual output and checked it against the fix's intent.
- **I checked the tests against the base commit.** I temporarily restored `SqlValidatorImpl.java` from `HEAD~1`, ran the class, then restored the file.
  - Eight tests failed there, mostly with "Column 'DEPTNO' is ambiguous". The NATURAL JOIN tests failed because that join wasn't expanded at all before the fix. The lower-case USING test failed on the expansion.
  - `usingColumnInUpperCaseMatchesUsingListInUpperCase` passed on the base commit, so it is the unchanged control for the USING rule.
  - `usingColumnInOtherCaseIsNotFoundWhenCaseSensitive` failed there with a different message, so it hasn't been seen failing for the right reason.
- **Four tests became eight, one per input.** `.ok()` and `rewritesTo` stop at the first mismatch, so a failure in the first query would have hidden the rest. Each test now has a name that says the scenario and outcome. I kept all eight original inputs: the four USING case combinations, and the four NATURAL JOIN case and sensitivity combinations.
- **New test for the case-sensitive opposite.** `usingColumnInOtherCaseIsNotFoundWhenCaseSensitive` checks that `select deptno … using (DEPTNO)` is still rejected when matching is case-sensitive. Without it, nothing showed that the fix applies only when `caseSensitive` is false. The error message includes a "did you mean" suffix, so the pattern ends in `.*`.
- **One helper, `caseInsensitive(sql)`.** It holds the three fixture settings that were repeated in every test and takes only the query.
- **Comments.** I dropped the stray "select common columns in NATURAL JOIN" sentence. Each test keeps only the usual Calcite "Test case for CALCITE-7051" link.

**What I didn't do**

- **Alias message.** The output alias takes the select item's spelling, not the catalog's, so a reader might "correct" it to `DEPTNO`. `rewritesTo` takes no message argument, so I couldn't attach the reason to the assertion. If you want it recorded, we'd need a message overload on the fixture.
- **Not covered:** a quoted identifier matched case-insensitively, a multi-way join where the common column sits deeper in the left side, and a LEFT or RIGHT join (the code has a separate branch there). The fix reaches all three; I'd add them as follow-ups if you want them.
- **Test names don't start with `test`.** Neighbouring tests do, but I used scenario-and-outcome names because the report should read as a sentence.
- **`junit5.md`/`junit5-assertions.md`:** the file uses JUnit 5 with Calcite's own fixture, and the repo has no stack line. I don't propose adding one.
