**Message for the author of #1750**

I added four tests to `FrameworkTests`, beside `springValueFieldTest`. The change touched only `SpringHandler`, so the fix had no coverage. `./gradlew :nullaway:test --tests FrameworkTests` and `:nullaway:buildWithNullAway` both pass. I didn't touch production code and didn't commit.

**Rule tested:** in a `@Value` SpEL expression, `null` as an operand of `==` or `!=` is not a value the expression can produce, so the field is not reported. `null` as a result still is.

**Tests added:**
- `springValueNullIsOnlyAValueWhenNotEqualsNullIsOnTheRight` covers `someBean != null ? … : …`, which is your reported input.
- `springValueNullIsOnlyAValueWhenEqualsNullIsOnTheRight` covers `someBean == null ? … : …`.
- `springValueNullIsOnlyAValueWhenNullIsOnTheLeftOfAComparison` covers `null != someBean`.
- `springValueNullIsOnlyAValueWhenComparisonHasNoSpaces` covers `someBean!=null`.

Each test's source also holds a field with `#{someBean != null ? null : 'default'}`, which must still be reported. That is the check that your regex strips the comparison and not every `null`. It also keeps a test from passing by silencing everything.

I kept the four forms as four tests because Error Prone's `CompilationTestHelper` stops at the first unexpected diagnostic. The report does list every diagnostic with its field name.

**Refactor:** I moved the inline `Value` annotation stub out of `springValueFieldTest` into a private helper, `addSpringValueStub`. The old test calls it and keeps its expectations unchanged.

**Red on the base commit:** I restored the pre-fix `SpringHandler` (`HEAD~1`) and ran the first version of the test. It failed on the `!=` field with "Saw unexpected error on line 5 … @NonNull field 'notEqualsNullOnTheRight' not initialized", which is the false positive from your description. I then put `SpringHandler.java` back. I did not repeat that run after splitting the test into four, but the inputs are the same.

**Proposed, not done:**
- **Other forms** (`#{a?.b == null}`, `null` inside a nested `#{…}`, a string literal containing `== null`): the description doesn't say what should happen for them, so I added no tests. Please say what you intend.
- **`!=` and `==`:** they share one regex branch, so only the right-side `!=` and `==` forms and the left-side `!=` form each got a test. A left-side `null ==` test would be cheap to add if you want it.
- **Changelog:** I didn't add an entry.
