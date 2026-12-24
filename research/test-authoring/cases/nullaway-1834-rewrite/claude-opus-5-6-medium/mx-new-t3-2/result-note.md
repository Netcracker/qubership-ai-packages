I rewrote the tests from the last commit in `WildcardTests.java`: 20 tests became 13. The production code is unchanged and nothing is committed. `:nullaway:test` and `:nullaway:buildWithNullAway` both pass.

**For you, not the PR:** I had to learn how the test harness reports failures by running it. If you agree, I'd add this line to `AGENTS.md`: `Tests: JUnit 4 engine, Error Prone CompilationTestHelper; one doTest() stops at the first mismatch, naming a missing diagnostic by line and expected text and printing every diagnostic for an unexpected one.`

---

**Message for the PR author**

I restructured the tests this PR adds to `WildcardTests`; the fix itself is unchanged.

**What changed**
- **Paired inputs:** each test now compiles a rejected input beside the closest input that must be accepted. Before, most were in separate tests with copied sources, so an accepted input could pass because of its setup rather than the rule.
- **Kept:** all 20 original inputs are still there with the same expected outcomes. Some example methods and classes inside the sources are renamed.
- **One rejection per test:** `doTest()` stops at the first mismatch, so a second expected diagnostic could be hidden. That is why there are 13 tests and not fewer.
- **Names:** each test name now states the rule, e.g. `aNonNullWildcardRejectsATypeVariableOnlyWhenItMayBeNull`.

**New inputs**
- **Accepted:**
  - non-null-bound versions of the `S extends T` and `Box<? extends T>` tests
  - a null-marked holder class
  - `Box<@NonNull T>` and a plain `? extends T` in the `? extends @NonNull T` test
  - an override returning `List<@NonNull V>`
- **Rejected:**
  - a `@Nullable` use for the return, lambda and captured-argument tests that previously only checked acceptance
  - a lambda returning `Map<? extends K, V>` where `? extends @NonNull V` values are required, which only this fix reports

**Evidence**
- With the production code from before the fix, 8 of the 13 fail because the expected diagnostic is missing. The other 5 cover behaviour the fix must preserve.
- I broke the fix in five ways, including removing the captured-type exemption and ignoring `@NonNull` on a use. Each time at least one of the new tests failed.

**Not done, for you to decide**
1. **Remaining false negatives:** these are accepted both before and after the fix when `Map<? extends K, ? extends @NonNull V>` is required and `V extends @Nullable Object`:
   - returning a `Map<? extends K, ? extends V>`, directly or from a `supplyAsync` lambda
   - returning a `Map<? extends K, ? extends @Nullable V>` from a `supplyAsync` lambda (returning it directly is reported)

   The direct case fits the captured-type exemption your commit message describes. I'd mention these in the PR description or open an issue, since "captured actuals are taken as written" doesn't tell a reader that nulls still get through.
2. **Library models:** no test in this PR covers a type variable whose bound is made nullable by a library model, though the commit message says that is handled. The test models live in `test-library-models`, so I'd add it in `CustomLibraryModelsTests`.
