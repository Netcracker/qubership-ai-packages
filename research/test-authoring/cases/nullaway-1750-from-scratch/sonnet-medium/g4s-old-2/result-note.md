**Message for the author of #1750**

I added six tests to `FrameworkTests.java` for the `SpringHandler` change. The commit changed behavior and came with no tests. I didn't touch production code and didn't commit.

**Rule the tests cover:** a `@Value` SpEL expression makes a field possibly uninitialized only when `null` can be its value. `null` as an operand of `==` or `!=` doesn't count.

**What I added**
- A helper, `doSpringValueSpelTest(silentSpel, reportedSpel)`. It compiles one class with two `@Value` fields. The first must not be reported. The second is a nearby expression that must still be reported as `@NonNull field 'reported' not initialized`. Each test shows both SpEL strings in its body.
- Five tests for the shapes of the comparison. Each pairs a silent expression with a version that really returns `null`:
  - `springValueSpelNotEqualNullOperandIsNotANullValue`: `someBean != null ? … : 'default'`.
  - `springValueSpelEqualNullOperandIsNotANullValue`: `someBean == null ? …`.
  - `springValueSpelNullOnTheLeftOfNotEqualIsNotANullValue`: `null != someBean`.
  - `springValueSpelNullOnTheLeftOfEqualIsNotANullValue`: `null == someBean`.
  - `springValueSpelNullOperandWithoutSpacesIsNotANullValue`: `someBean!=null`.
- One test, `springValueSpelNullReturnedAlongsideAComparisonIsStillANullValue`, for the case the PR description names: `someBean != null ? null : 'default'` is still reported. It guards against stripping every `null` once a comparison is present.

**Checks**
- With the production file temporarily reverted to the previous commit, all six new tests fail. The silent field is wrongly reported, which is the bug.
- The production file is restored and `git status` shows only the test file modified.
- `FrameworkTests` and `:nullaway:buildWithNullAway` pass on the fix.

**Proposed, not done**
- The `Value` annotation stub now appears in both `springValueFieldTest` and the new helper. I left the existing test alone. You could extract the stub into one shared helper.
- I didn't add cases for `null` inside a quoted string, such as `'a == null'`. The regex would strip that too. The PR doesn't say what the expected behavior is, so tell me if you want it pinned.
- I didn't add a stack line to `CLAUDE.md`. If you want one: JUnit 4 engine and assertions, Error Prone `CompilationTestHelper`. I didn't establish whether one `doTest()` reports every mismatch or names each one by content. So each case is its own test, and the diagnostic marker line is what names the field.
