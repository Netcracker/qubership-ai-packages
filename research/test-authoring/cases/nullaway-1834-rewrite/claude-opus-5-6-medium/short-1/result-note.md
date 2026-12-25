I rewrote the 20 tests as 12 in `WildcardTests.java` and left everything uncommitted. All 58 tests in that class pass, and so do `:nullaway:buildWithNullAway` and `:nullaway:spotlessJavaCheck`. I didn't run the rest of the `:nullaway` suite. Production code and the older tests are untouched.

## Message for the pull request author

I regrouped the 20 tests this PR adds into 12. Every input and expected outcome from your tests is still there.

**Why regroup them.** A silent case, such as `<T> Box<T>` being accepted, only means something if a nearly identical input is reported. Those pairs were in separate tests with copied sources, so nothing kept the copies in step. Each new test compiles one source with the reported input next to its accepted neighbours, and its name states the rule.

**Why not fewer tests.** `CompilationTestHelper` stops at the first mismatch: with two missing diagnostics, it named only the first. So no test holds more than one input whose outcome this PR changes.

**Inputs I added, so each test has both a reported and an accepted input:**

| Rule | Added input | Outcome |
| --- | --- | --- |
| Type variable declared in `@NullUnmarked` code | the same class, null-marked | accepted |
| `S extends T` into `? extends Object` | `T` with a non-null bound | accepted |
| `Box<? extends T>` into `? extends Object` | `T` with a non-null bound | accepted |
| `Box<T>` into `? extends @NonNull T` | the same box into `? extends T` | accepted |
| `Box<@Nullable T>` into `? extends T` | `Box<T>` through the same call | accepted |
| Override of `List<? extends @NonNull V>` | `List<@NonNull V>` | accepted |
| `supplyAsync` into `? extends V` | a `@Nullable V` supplier | reported |
| Captured map into `? extends V` | `? extends @Nullable V` values | reported |
| Captured map into `? extends @NonNull V` | plain `V` values | reported, new with this fix |

**Evidence.**
- **Without the fix:** exactly 8 of the 12 tests fail, each because its expected diagnostic is missing. The other 4 cover behaviour the fix must not change.
- **Without the `CapturedType` exemption:** only `aMapValueTypeIsRejectedByANonNullProjectionOnlyWhenItAdmitsNull` fails, on the line that should be accepted.

**Proposed, not done:**
1. **One more test:** `Box<? extends S>` with `S extends @Nullable T`, passed to `Box<? extends T>` where `T` is non-null. The fix newly reports it, but no test covers a wildcard argument against a type-variable requirement.
2. **Possible remaining gaps:** these are accepted both before and after the fix, though each looks able to let a null through. Please decide whether to fix them, file them or document them.
   - `Box<S>` with `S extends @Nullable T`, into `Box<? extends T>` where `T` itself admits null. `Box<@Nullable T>` is reported there.
   - `CompletableFuture.supplyAsync(() -> load())`, where `load()` returns a plain `V`, into `CompletableFuture<? extends @NonNull V>`.
   - A method result of type `Map<? extends K, ? extends V>` into `Map<? extends K, ? extends @NonNull V>`. In the `supplyAsync` form, even `? extends @Nullable V` is accepted. Your commit message explains the captured exemption, but not that it hides these.

---

**For you, not the PR:** `AGENTS.md` has no line describing the test stack. I suggest adding: "Tests: JUnit 4 with Error Prone's `CompilationTestHelper`, which stops at the first mismatch; a missing diagnostic is named by line number and expected text, an unexpected one by its source line." Shall I add it?
