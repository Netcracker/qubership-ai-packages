I rewrote the 20 tests from the last commit as 12, all in `WildcardTests.java`. Production code is unchanged and nothing is committed. All 58 tests in the class pass, along with `buildWithNullAway` and `spotlessJavaCheck`; I didn't run the rest of the `:nullaway:test` suite.

**For you, not the PR:** neither the skill nor `CLAUDE.md` says how `CompilationTestHelper` reports failures, so I tested it. I suggest adding this line to `CLAUDE.md`, if you agree: "Tests: JUnit 4 with Error Prone's `CompilationTestHelper`; `doTest()` stops at the first missing or unexpected diagnostic, naming a missing one by line and expected text and an unexpected one by line, with all diagnostics listed."

The message for the author:

---

I rewrote the tests this PR adds to `WildcardTests`: 20 tests became 12. Every input and expected outcome is kept, and production code is untouched.

**What changed**
- **Reporting and silent inputs now share a source.** Many of the old tests only checked that nothing was reported, which a mistake in the setup could also cause. Now each silent input sits next to a similar one that is reported, with a single exception (last bullet), and the test name states the rule that separates them.
- **There is one newly reported input per test.** `CompilationTestHelper` stops at the first mismatch, so two in one source would hide each other. The fix changes seven of the inputs, and they are in seven separate tests.
- **I added the comparison inputs that were missing:**
  - a type variable declared in annotated code, next to the `@NullUnmarked` one
  - non-null bounds for `S extends T` and for `Box<? extends T>`
  - `Box<@NonNull T>` and a plain `? extends T` requirement, next to the `? extends @NonNull T` case
  - an override returning `List<@NonNull V>`
  - reported `@Nullable V` versions of the inference and capture tests
- **One silent test stands alone.** `aCapturedNonNullTypeVariableUseMeetsTheSameWildcardBoundUnderInference` has no reported counterpart, because the `@Nullable V` version is silent too. A short comment explains what it protects.

**Can they fail?** With the production code from before the fix, exactly the seven tests for newly reported inputs fail, each on its missing diagnostic. The other five guard existing behavior. Removing the captured-type exemption fails the standalone test. Comparing against the bound for `? extends T` requirements, or ignoring use-site annotations, fails four tests each.

**Not done: cases that still go unreported**

These look like the same bug. All three were silent before the fix and still are, so I left them out of the tests:
1. **`Box<S>` with `S extends @Nullable T`, passed to `Box<? extends T>` where `T extends @Nullable Object`.** `Box<@Nullable T>` is reported there, but `S` is not, because `admitsNull(lhsBound)` is true. If `T` is `String`, `S` can still be `@Nullable String`.
2. **`Map<? extends K, ? extends V>` returned by a method, where `Map<? extends K, ? extends @NonNull V>` is required.** The captured-type exemption accepts it. The same mismatch on an uncaptured `Box<? extends T>` parameter is reported.
3. **`CompletableFuture.supplyAsync(() -> load())`, where `load()` returns `V` and `CompletableFuture<? extends @NonNull V>` is required.**

I suggest fixing the first here or opening an issue for it, and recording the other two as known limitations. The commit message covers the reason for the exemption, but not that it lets the second case through.
