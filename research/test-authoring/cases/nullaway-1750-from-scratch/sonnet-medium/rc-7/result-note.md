Pull request message:

---

I added five tests to `FrameworkTests`, beside `springValueFieldTest`. I didn't touch production code and didn't commit.

**Added**

Each of the first four tests puts one `@Value` field whose SpEL compares against `null` next to a control field that returns `null`. The case must stay silent. The control must still report `@NonNull field ... not initialized`.

- `springValueNullOnTheRightOfNotEqualsIsNotANullValue` covers `someBean != null ? ... : ...`, the reported input.
- `springValueNullOnTheRightOfEqualsIsNotANullValue` covers `== null`.
- `springValueNullOnTheLeftOfNotEqualsIsNotANullValue` covers `null != someBean`.
- `springValueNullOnTheLeftOfEqualsIsNotANullValue` covers `null == someBean`.
- `springValueNullIsStillAValueWhenTheSameExpressionAlsoComparesToNull` covers `someBean == null ? null : someBean.value`. It guards the stripping step against hiding a real `null` result.

The four comparison forms are the ones the rule and the new `NULL_COMPARISON_PATTERN` name. They are separate tests because `CompilationTestHelper.doTest()` stops at the first mismatch and names it only by line number ("Saw unexpected error on line 5"). Two cases in one source would hide each other.

I also added a small helper, `addSpringValueAnnotationStub`. `springValueFieldTest` now calls it too, so the `@Value` stub isn't copied into every test. Its expectations are unchanged.

**Evidence**
- On the fixed code, `FrameworkTests` passes.
- With `SpringHandler` reverted to the previous commit, the four comparison tests fail with the false positive (`@NonNull field ... not initialized` on the compared field). The fifth test passes there. It protects the fix rather than reproducing the bug, so it was never red.

**Proposed, not done**
- I didn't run `:nullaway:buildWithNullAway`.
- I didn't add tests for `!=null` without spaces or for other SpEL forms such as `?:` or `T(...)`. The pattern allows optional whitespace, but nothing in the spec defines it, so I left it untested.
- I didn't add a stack line to `CLAUDE.md`. The repo has no stack line, and the facts I learned about this harness (JUnit 4, `CompilationTestHelper` stops at the first mismatch, names it by line) could go in one. Say if you want me to write it.

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
