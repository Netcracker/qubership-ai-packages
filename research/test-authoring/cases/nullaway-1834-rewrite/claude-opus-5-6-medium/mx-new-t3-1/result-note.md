I rewrote the 20 tests from the last commit as 14, all in `WildcardTests.java`. Nothing is committed and production code is untouched. `:nullaway:test`, `:nullaway:buildWithNullAway` and `:nullaway:spotlessJavaCheck` pass.

**For you, not the PR author:** the skill suggests recording test-harness facts in `AGENTS.md`. With your agreement I'd add: "`CompilationTestHelper` (Error Prone 2.50.0) stops at the first mismatch. It names a missing diagnostic by line and expected text, and an unexpected one by line, followed by all diagnostics."

---

**Message for the PR author**

I rewrote the tests this PR adds to `WildcardTests.java`: 20 tests became 14. Every input and expected outcome is still there.

**Why**
- Most of the 20 were one input per test, each with its own copy of the source. A test expecting no report passes just as well if the check never runs, and nothing tied it to the matching test that does report.
- Now an input that must be reported sits in the same source as close variants that must not be. For example, `Box<T>` passed to `Box<? extends Object>` is next to the same call with a non-null bound, with `@NonNull T`, and with a nullable or unbounded wildcard.
- Each test name states the condition that decides the outcome.
- `CompilationTestHelper` stops at the first mismatch, so each test has only one expected report and one failure can't hide another.

**What I added**
- **Missing counterparts:** examples are a null-marked class beside the `@NullUnmarked` one, `S extends T` with a non-null `T`, and an override returning `List<@NonNull V>`. The same-variable return, inference and bare-capture inputs were silent-only and now each have a reported counterpart.
- **One new reported case:** `S extends T`, where `T` is a nullable type variable of the enclosing class, passed to `Box<? extends Object>`.

**How I checked them**
- With the production code from before the fix, 8 tests fail: your 7 reported cases and the new one. Each fails only because the expected diagnostic is missing.
- I broke four conditions in `CheckIdenticalNullabilityVisitor`, one at a time: the captured-type exemption, the `admitsNull(lhsBound)` test, the use-site annotation check, and the type-variable requirement branch. Each made at least one of these tests fail.

**Left as it was**
- `aCapturedTypeArgumentMeetsANullnessAnnotatedTypeVariableRequirement` has no reported counterpart. NullAway is silent there even when `loadAll` returns `? extends @Nullable V`, both before and after this PR. The test does fail if the captured-type exemption is removed.

**Proposed, not done**
1. **Possible missed report:** in that same setup, a captured `? extends @Nullable V` is accepted where `? extends @NonNull V` is required. It predates this PR, so I'd open a separate issue.
2. **Untested path:** the commit message says a library model can make a bound admit null, but none of these tests cover that. I'd add one using a model from `test-library-models`.
3. **Confusing diagnostic:** passing `Box<T>` to `Box<? extends @NonNull T>` prints "`Box<T>` cannot be converted to `Box<? extends T>`". Dropping `@NonNull` hides the reason for the error. I kept the current text in the test; the fix belongs in production code.
