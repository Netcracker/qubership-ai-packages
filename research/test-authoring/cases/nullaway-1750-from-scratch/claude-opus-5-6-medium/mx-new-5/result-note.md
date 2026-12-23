I added six tests to `FrameworkTests.java` and left the production code unchanged; nothing is committed. All 1121 tests in `:nullaway:test` pass, and so does `:nullaway:buildWithNullAway`.

**For you, not the PR author:** `AGENTS.md` doesn't say how `CompilationTestHelper` reports failures. I suggest adding this under Testing: "`CompilationTestHelper` stops at the first mismatch. It identifies a missing diagnostic by line number and marker text, and an unexpected one by line number plus a list of all diagnostics." I confirmed this by breaking two cases at once. Shall I add it?

---

**Message for the PR author**

I added the tests for the `SpringHandler` fix to `FrameworkTests`, next to `springValueFieldTest`. They check that a `null` used only as an operand of `==` or `!=` doesn't get the field reported, while a `null` the expression can return still does.

| Test (`springValueWith…IsReportedOnlyForNullBranch`) | Comparison |
| --- | --- |
| `NotEqualsNull` | `someBean != null` (the example in your description) |
| `EqualsNull` | `someBean == null` |
| `NullNotEquals` | `null != someBean` |
| `NullEquals` | `null == someBean` |
| `UnspacedNullComparison` | `someBean!=null` |
| `TwoNullComparisons` | `someBean != null && otherBean != null` |

- **What each test checks:** it compiles two fields with the same comparison. One has only non-null branches and must not be reported; the other has a `null` branch and must be. This also catches a fix that simply stops reporting.
- **Why six tests:** the test helper stops at the first mismatch, so sharing one test would let one failure hide the others.
- **Do they catch the bug:** all six fail on the previous handler, with the false `not initialized` report. I also tried breaking the new code by dropping either operator on either side, requiring spaces, stripping only the first comparison, and never reporting a field that has a comparison. At least one test failed each time.
- **Existing test:** `springValueFieldTest` now gets its `@Value` stub from a helper shared with the new tests. Its cases are unchanged.

**Proposed, not done**

1. **The same false positive remains for SpEL's word operators.** `#{someBean ne null ? someBean.value : 'default'}` and `#{someBean eq null ? 'default' : someBean.value}` are still reported, both before and after this change. `NULL_COMPARISON_PATTERN` could accept `eq` and `ne` as whole words, ignoring case. I didn't add failing tests for this; each operator would need one alongside the fix.
2. **A quoted `'null'` is also still reported**, as in `#{someBean.value != 'null' ? someBean.value : 'default'}`. This is a separate limitation that was there before: the pattern doesn't recognise string literals. The Javadoc of `VALUE_NULL_SPEL_PATTERN` suggests it does, and this PR removed its "may have false positives" note. I'd put that note back, since both cases above are false positives.
