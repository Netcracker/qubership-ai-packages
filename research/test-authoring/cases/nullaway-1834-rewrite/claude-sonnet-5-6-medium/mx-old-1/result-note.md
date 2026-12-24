I rewrote the tests. One thing for you first, kept out of the note to the author: the repository instructions don't say how the test harness reports failures. I suggest adding this line to them; I haven't edited any instructions file.

> Tests: JUnit 4 engine and assertions; Error Prone `CompilationTestHelper` stops at the first mismatched line, so one `doTest()` holds only one newly required report, next to inputs that should behave the same before and after the change.

---

**Message for the pull request author**

I rewrote the tests this PR adds to `WildcardTests.java`: 20 tests are now 10. Production code is unchanged and nothing is committed.

**Why**
- **Silent tests stood alone.** A test that expects no diagnostic can pass just because nothing was checked. Each one now shares its source with a similar input that is reported.
- **Near-identical sources were repeated.** Inputs that differ in one bound, annotation or wildcard now sit side by side, so the difference is visible.
- **One new report per test.** `doTest()` stops at the first mismatch, so each of the seven behaviours the fix changes has its own test. Their names now state the rule, including when the input is accepted.

All 20 original inputs and their expected results are still there. I added accepted or rejected counterparts where an input had none, for example a `@NullMarked` holder next to the `@NullUnmarked` one, and a narrowing override next to the widening one.

**Checks**
- `:nullaway:test` and `:nullaway:buildWithNullAway` pass.
- With the old production code, exactly seven of the new tests fail, each on a missing report that the fix adds.
- I broke the new logic five ways in a scratch copy (the capture exception, the type-variable branch, both nullability checks on a parametric requirement, and `@NonNull` detection). The old and new tests each caught all five.

**Gaps I found, not fixed or tested**

NullAway accepts all of these, both before and after the fix. Here `V extends @Nullable Object`:

| Value | Accepted where this is required |
| --- | --- |
| returned `Map<? extends K, ? extends V>` | `Map<? extends K, ? extends @NonNull V>` |
| `supplyAsync(() -> load())`, where `load()` returns `V` | `CompletableFuture<? extends @NonNull V>` or `<? extends Object>` |
| `supplyAsync(() -> loadAll(keys))`, returning `Map<?, ? extends @Nullable V>` | a future of `Map<?, ? extends V>` or `<?, ? extends @NonNull V>` |

The first follows from the capture exception your commit message describes. I didn't trace the cause of the other two.

**Proposals**
- **Mention one more new report in the changelog.** Returning `Map<? extends K, ? extends V>` as `Map<? extends K, ? extends Object>` compiled before and is now reported. That looks correct, but users may hit it.
- **Test a library-model bound.** The commit message names three ways a bound can admit null; the tests cover explicit `@Nullable` and unannotated code, but not a library model.
- **Improve one diagnostic.** When `? extends @NonNull T` is required, the message says `cannot be converted to Box<? extends T>`, which hides the reason.
