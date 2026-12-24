The rewrite is in `WildcardTests.java`, uncommitted, and production code is unchanged. The full `:nullaway:test` run (1111 tests), `:nullaway:buildWithNullAway`, and `WildcardTests` on the oldest supported Error Prone all pass.

If you agree, I'd add this line to `AGENTS.md`: "Tests: JUnit 4 with Error Prone's `CompilationTestHelper`; at 2.50.0, one `doTest()` stops at the first mismatch, naming a missing diagnostic by its expected text and an unexpected one by line number."

Message for the pull request author:

---

I rewrote the 20 tests this PR added to `WildcardTests` as 12. Every original call and its expected outcome is still there, and so is the production code as you wrote it.

**What changed**
- **Reports now sit next to the nearest accepted code.** Most tests were near-copies of one source, so you had to compare two methods to see why one reported and the other didn't. A silent test could also pass just because its setup was wrong. Now `Box<T>` with a nullable bound is rejected in the same source where the non-null bound, the `@NonNull T` use, the nullable wildcard and `Box<?>` are accepted.
- **Each of the seven newly reported cases has its own test.** `CompilationTestHelper` 2.50.0 stops at the first mismatch, so two in one source would hide each other. All seven fail without your fix, with "Did not see an error on line …".
- **Five reports gained an accepted counterpart they lacked:**
  - a type variable declared in null-marked code
  - `S extends T` with a non-null `T`
  - `Box<? extends T>` with a non-null `T`
  - `Box<@NonNull T>` passed to `Box<? extends @NonNull T>`
  - an override returning `List<@NonNull V>`
- **Names state the rule, and arguments say what they are** (`takeNonNull(nullableBound)`), because the failure output quotes that line.
- **Three silent tests stay separate**: the inference test and the two captured-type tests. I added a one-line comment to the captured `@NonNull V` test, since its source doesn't show what could go wrong.

I also broke the new visitor code on purpose in several ways, and each break failed at least one of these tests. The inference test is the weakest: it failed only when I made the comparison always reject, not for any subtler break.

**Proposed, not done**
1. **A missed report remains.** With `T extends @Nullable Object`, passing the result of a method returning `Box<? extends T>` to a `Box<? extends @NonNull T>` parameter is accepted, both before and after this PR. The captured-type exemption in `extendsBoundContains` skips the null check there. I added no test for it; I suggest fixing it or recording it as a known limitation.
2. **One message is misleading.** Passing `Box<T>` where `Box<? extends @NonNull T>` is required prints "`Box<T>` cannot be converted to `Box<? extends T>`", without the `@NonNull` that explains the error. The test expects the current text, so it would need updating if you fix this.
3. **A newer Error Prone test helper may allow merging more cases.** 2.53.0 and later appear to report every mismatch at once. I only inspected the class files, and the oldest-version run would still stop at the first.
