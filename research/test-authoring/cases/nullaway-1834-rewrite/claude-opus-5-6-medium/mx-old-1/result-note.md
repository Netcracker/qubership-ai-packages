I rewrote the commit's 20 tests in `WildcardTests.java` as 14. All 1,113 `:nullaway:test` tests pass, and so do `buildWithNullAway` and the format check. Production code is unchanged and nothing is committed.

The fix also introduces a false positive, which needs a decision before merge. It's the first item under "Not done" below.

**For you, not the PR:** I suggest adding this line to `AGENTS.md`: "Tests: JUnit 4; `CompilationTestHelper` (Error Prone 2.50.0) stops at the first mismatch in a source, and names it by line number plus the expected text or the diagnostics." I confirmed that by breaking two cases in one source on purpose.

---

**Message for the PR author**

I regrouped the tests this PR adds to `WildcardTests`: 20 became 14. Every original input is still there with the same expected outcome.

**What changed and why**
- **Tests that expect no error now sit next to one that does.** Eleven of the original tests expected no diagnostic, and an unrelated setup problem could have kept them passing. Each of those inputs now shares a source with a similar input that must be reported.
- **Each test holds at most one input that the fix newly reports.** `CompilationTestHelper` stops at the first mismatch, so a second one in the same source could be hidden.
- **Names state the rule**, for example `aTypeVariableFailsANonNullWildcardRequirementOnlyWhenItMayBeNull`.
- **I added inputs where a counterpart was missing**, such as non-null bounds, `@NonNull` uses and a null-marked holder. Two of the additions are newly reported by the fix:
  - `Box<? extends T>` passed to `Box<? extends @NonNull T>`
  - a lambda-inferred `Map<? extends K, V>` where the values must be `? extends @NonNull V`

**Evidence:** without the fix, nine of the 14 tests fail, each on the line the fix should report. The other five pass with or without it, and guard behaviour that should not change. I also broke the new logic in four ways, and each one failed at least one of these tests.

**Not done: these need a production change**
1. **The fix adds a false positive.** This compiled cleanly before and is now reported, although the values are explicitly `@NonNull`:
   ```java
   interface Test<K, V extends @Nullable Object> {
     Map<? extends K, @NonNull V> loadAll(Set<? extends K> keys);
     default CompletableFuture<? extends Map<? extends K, ? extends @NonNull V>> f(Set<? extends K> keys) {
       return CompletableFuture.supplyAsync(() -> loadAll(keys));
     }
   }
   ```
   The diagnostic shows the inferred type as `Map<capture of ? extends K, V>`, so the `@NonNull` may be getting lost during inference. I didn't trace it. I'd fix this before merging and add it as a test; otherwise the changelog should mention it.
2. **Some unsafe code is still accepted.** The exception for captured types lets a method returning `Map<? extends K, ? extends V>` have its result returned as `Map<? extends K, ? extends @NonNull V>`, even though `V` may be null. The equivalent `Box` passed as a parameter is reported. This was also accepted before the PR, so it could be a follow-up.

**Not tested:** a type variable whose bound is made nullable by a library model, which the commit message mentions. The null-unmarked test covers the same `upperBoundIsNullable` call, but not the library-model path inside it.
