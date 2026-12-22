I added the tests in `FrameworkTests.java` and left them uncommitted; production code is unchanged.

One suggestion for you, separate from the PR message: consider adding this to `CLAUDE.md`/`AGENTS.md`: "Tests: Error Prone's `CompilationTestHelper` stops at the first mismatching source line, so one compilation holds one case and its controls." I haven't edited either file.

---

**Message for the PR author**

I added tests for the `SpringHandler` change in `FrameworkTests`. Each one compiles two uninitialized `@Value` fields. The field that only compares with `null` must not be reported. The field whose expression can return `null` must still be reported.

| Test | What it covers |
| --- | --- |
| `…NullRightOfNotEquals…` | `x != null`, the reported case |
| `…NullRightOfEquals…` | `x == null` |
| `…NullLeftOfNotEquals…` | `null != x` |
| `…NullLeftOfEquals…` | `null == x` |
| `…UnspacedNullRightOfComparison…` | `x!=null` |
| `…UnspacedNullLeftOfComparison…` | `null!=x` |
| `…SeveralNullComparisons…` | two comparisons in one expression |

They are separate tests because the compilation helper stops at the first mismatch, so a shared source would hide every case after the first failure.

I also moved the `@Value` stub into `addSpringValueAnnotationStub`, which `springValueFieldTest` now uses too. Its test sources and expected diagnostics are unchanged.

**Results**
- With the fix, `:nullaway:test` and `:nullaway:buildWithNullAway` pass.
- With the parent commit's `SpringHandler`, all 7 new tests fail because the comparison-only field is reported.
- Three deliberate breakages were each caught: using `replaceFirst` instead of `replaceAll`, and requiring a space on either side of the comparison.

**Still broken, not tested or fixed**
SpEL also allows `ne` and `eq` for comparisons. `#{someBean ne null ? someBean.value : 'default'}` and `#{someBean eq null ? 'default' : someBean.value}` are still reported with this fix, which is the same false positive. I confirmed both with temporary tests that I then removed. I suggest extending `NULL_COMPARISON_PATTERN` to cover these operators, with a test for each, here or in a follow-up.
