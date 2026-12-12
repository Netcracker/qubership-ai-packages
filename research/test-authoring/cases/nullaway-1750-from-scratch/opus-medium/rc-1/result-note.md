I added four regression tests to `FrameworkTests` for the SpEL `null`-comparison fix. On the base commit's `SpringHandler` all four fail with the reported false positive, and on the fix they pass. `FrameworkTests` and `./gradlew :nullaway:buildWithNullAway` both pass. Nothing is committed and the production code is unchanged.

**One stack line to consider** (for you, not for the PR): neither the skill's references nor `CLAUDE.md` describe Error Prone's `CompilationTestHelper`. I ran it on 2.50 with five cases broken at once. It reported only the first mismatch, by line number ("Saw unexpected error on line 5"), followed by a list of every diagnostic. That is why each case below is a separate test. If you agree, I'd add a line like this to `CLAUDE.md`: `Tests: JUnit 4 engine and assertions; Error Prone CompilationTestHelper reports only the first mismatched line, by line number, then lists all diagnostics`.

---

**Message for the PR author**

I added tests for #1750 in `nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java`.

The rule the fix sets is: an `@Value` field skips the initialization check unless its SpEL can evaluate to `null`, and a `null` that is only an operand of `==` or `!=` doesn't count. Each test checks one part of that rule. Each one compiles a field that only compares with `null`, which must not be reported, next to a field that differs in one place, where `null` is also a result and must still be reported.

| Test | What it covers |
| --- | --- |
| `springValueNullAsRightOperandOfNotEqualsIsNotAResult` | the expression from the issue, `someBean != null ? … : 'default'` |
| `springValueNullAsRightOperandOfEqualsIsNotAResult` | the `==` operator |
| `springValueNullAsLeftOperandOfNotEqualsIsNotAResult` | `null` on the left of the operator |
| `springValueNullComparisonWithoutSpacesIsNotAResult` | `someBean!=null?…` with no spaces |

- **Red before the fix:** all four fail on the base commit's `SpringHandler` and pass with your change. The field that only compares is reported there, while the field that can be `null` is reported in both versions.
- **Why four tests and not one source:** Error Prone's test helper (2.50) stops at the first mismatched line and names it only by line number. If the cases shared one compilation, the first failure would hide the others.
- **Helpers:** I moved the `@Value` annotation stub into `addSpringValueAnnotationStub`, which `springValueFieldTest` now uses too; that test's expectations are unchanged. The new `checkOnlyTheNullResultIsReported` takes the two SpEL strings.

**Not done, for you to decide:**
- **`eq` and `ne` are not handled.** SpEL's word forms of `==` and `!=` hit the same false positive: `#{someBean ne null ? someBean.value : 'default'}` is still reported, because `NULL_COMPARISON_PATTERN` only matches `[!=]=`. I didn't add a test for it because the fix doesn't cover it.
- **Other comparisons and string literals:** `null` compared with `<`/`>`, and the text `'null'` inside `#{…}`, still trigger a report. The latter was there before this change.
- **Javadoc:** the change deleted the sentence "This is a heuristic match and may have false positives" from `VALUE_NULL_SPEL_PATTERN`'s Javadoc. The match is still a heuristic with false positives (the cases above), so I'd restore that sentence.
