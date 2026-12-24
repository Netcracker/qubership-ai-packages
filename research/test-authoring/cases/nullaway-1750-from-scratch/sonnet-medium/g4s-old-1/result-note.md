I added four tests to `nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java`, next to `springValueFieldTest`. I ran the class on the fix, and all of it passes (74 tests).

I also ran the class with the production file temporarily reverted to `HEAD~1`, then restored it. Three of the four tests failed, each on the unexpected report for the comparison-only field. The mixed test passes on both versions, since it guards behavior the fix had to keep. The production code is untouched and nothing is committed.

**Tests added** (the three comparison tests each put a silent field and a reporting field in one compilation):
- `springValueNotEqualNullComparisonIsNotReportedUnlessNullIsReturned` has `#{bean != null ? bean.value : 'default'}` silent, and `#{bean != null ? null : 'default'}` still reported.
- `springValueEqualNullComparisonIsNotReportedUnlessNullIsReturned` does the same with `== null`.
- `springValueNullOnTheLeftOfComparisonIsNotReportedUnlessNullIsReturned` does the same with `null != bean`. The regex has a separate alternative for this form, so it needed its own case.
- `springValueNullBothComparedAndReturnedIsReported` uses `#{bean == null ? null : bean.value}`. It checks that stripping the comparison does not also strip a `null` that can be the value.

The reporting field in each comparison test is a control. It shows that the silence comes from the rule, not from the setup. Each form is its own test because the Error Prone helper stops at the first mismatch, so one source holding several silent cases could hide a later one. I also added a small private helper, `springValueHelper()`, for the `@Value` stub. I left the existing test's inline stub alone.

**Proposed, not done:**
- **Spacing and nesting:** I did not test `!=null` with no space, or `null` inside a nested `#{}`. Both go through the same regexes, and the spec doesn't settle the nested form.
- **Stack line:** I did not add a stack line to `CLAUDE.md`. If you want one: "Tests: JUnit 4 engine, JUnit 4 assertions; Error Prone `CompilationTestHelper` reports the first mismatch only." I did not confirm that behavior with a run that breaks two cases. I took it from the helper's assertion at `DiagnosticTestHelper.java:289`.
