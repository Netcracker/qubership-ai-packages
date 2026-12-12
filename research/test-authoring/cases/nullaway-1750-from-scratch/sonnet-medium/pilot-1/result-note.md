I added one test to `nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java` for the `SpringHandler` fix, and made one small refactor in that file. It passes with the fix. With `SpringHandler.java` temporarily reverted to the parent commit, it fails on the false positive: all four comparison-only fields get the "not initialized" warning. I restored the production file, so only the test file is changed. Nothing is committed.

**Message for the author:**

The fix changed which `@Value` SpEL expressions make `SpringHandler` report an uninitialized field, but it added no tests. I added:

- **`aSpelNullIsReportedOnlyWhenItCanBeTheValueOfTheExpression`** sits beside `springValueFieldTest`. It uses one compilation and has two kinds of fields:
  - **Silent fields:** `null` is only a comparison operand, on either side of `==` or `!=`. These are the cases the fix targets.
  - **Reporting fields:** `null` can be the expression's value, in the true branch, in the false branch, or beside a comparison that also uses `null`. These stop the silent fields from passing merely because the whole check is off.
- **A refactor:** I moved the `@Value` annotation stub out of `springValueFieldTest` into a private `addSpringValueStub` helper, so the new test shares it instead of copying it. The existing test's sources and expectations are unchanged.

I picked the cases from the specification: `null` as a comparison operand versus `null` as a possible value, and each side of the operator. I did not read them off the regex branches.

I did not run `:nullaway:buildWithNullAway`.

**Proposed and not done:**

- **Spacing and `Value` stub variants:** I did not add `!=null` without spaces, `null` inside a string literal in a comparison, or the `${...:#{null}}` form combined with comparisons. The first two follow from the regex rather than from the specification, and the existing `${missing:#{null}}` case already covers the third.
- **Stack line:** I did not propose one for `AGENTS.md`. I did not check whether `CompilationTestHelper` reports every mismatch or names each case by content. The fields share one compilation, so a failure may name only the first mismatch.
