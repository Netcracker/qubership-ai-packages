I added three tests to `FrameworkTests.java`. `FrameworkTests` passes with the fix, including the existing `springValueFieldTest`. I did not run `buildWithNullAway`. Production code is untouched and nothing is committed.

**Tests added**

All three sit beside `springValueFieldTest`. Each one has a `@Value` field whose SpEL expression mentions `null` only as an operand of a comparison, which must not be flagged. Each also has a control field that can really return `null`, which must still be flagged.

- `springValueSpelNullOnlyAfterNotEqualsIsNotAPossiblyNullValue` covers `someBean != null ? … : 'default'`. Its control is `someBean != null ? null : 'default'`, the example from the PR.
- `springValueSpelNullOnlyAfterEqualsIsNotAPossiblyNullValue` covers `someBean == null ? 'default' : …`. Its control returns `null` in the then-branch.
- `springValueSpelNullOnlyBeforeNotEqualsIsNotAPossiblyNullValue` covers `null != someBean ? … : 'default'`. Its control returns `null` in the else-branch.

**Why three separate tests**

The Error Prone `CompilationTestHelper` stops at the first mismatch, saying "Saw unexpected error on line N", and names it only by line. Putting every case in one source would let the first failure hide the others. Each comparison form gets its own test, with its own control.

**Red on the base commit**

I temporarily restored `SpringHandler.java` from `HEAD~1` and ran `FrameworkTests`. All three new tests failed with `Saw unexpected error on line 5`, the silent field being flagged, which is the reported false positive. Then I restored the file, and `git status` shows only the test file modified.

**Refactor of `springValueFieldTest`**

I moved its inline `@Value` stub into a new helper, `addSpringValueStub`, so the new tests share it. The test's expectations are unchanged.

**Proposed, not done**

- **`null ==` form:** `null == x` takes the same regex branch as `null != x`, so I left it out. `!=null` with no whitespace is also left out, because `\s*` matches zero characters.
- **Stack line:** I did not edit `CLAUDE.md`. If you want one, it would read: "Tests: JUnit 4 engine; Error Prone `CompilationTestHelper` stops at the first mismatch and names it by line." Say if you want it added.
