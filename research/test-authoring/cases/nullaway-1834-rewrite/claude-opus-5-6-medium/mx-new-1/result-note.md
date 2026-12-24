I've rewritten the commit's tests in `WildcardTests.java`. They pass, nothing is committed, and production code is untouched.

One suggestion for you only, not the author: add this line to `AGENTS.md`, since I had to run a probe to find it out: "Tests: JUnit 4 engine, Error Prone `CompilationTestHelper`; one `doTest()` stops at the first mismatch, naming a missing diagnostic by its expected text and an unexpected one by line number."

---

**Message for the author**

I regrouped the 20 tests this commit added to `WildcardTests` into 12. No input or expected diagnostic was dropped.

**Why:** most reporting and silent cases were in separate tests, each with its own copy of the source. A silent test proves little unless a nearly identical input in the same source is reported.

`CompilationTestHelper` also stops at the first mismatch. So each test now has at most one diagnostic that the fix introduces, next to similar inputs that must stay silent.

**What changed**
- **`T` passed to `Box<? extends Object>`:** one test now covers five of the old ones. `Box<T>` with a nullable bound is reported. A non-null bound, a `@NonNull T` use, a `? extends @Nullable Object` parameter and a `Box<?>` parameter are not.
- **Other merged tests:**
  - `@Nullable T` against non-null and nullable wildcards
  - three inputs against `? extends T` with a nullable `T`
  - `S extends @Nullable T` against `S extends T`
- **New silent inputs:** five reporting tests had no silent counterpart, so I added one to each:
  - the same class without `@NullUnmarked`
  - `S extends T` with a non-null `T`
  - `Box<? extends T>` with a non-null `T`
  - `Box<@NonNull T>` passed to `? extends @NonNull T`
  - an override returning `List<@NonNull V>`
- **Names:** the nine regrouped tests are named for the rule they check.
- **Left as they were:** the two captured-argument tests and the `CompletableFuture` inference test. Their inputs were silent before the fix too.

**Checks**
- All 58 tests in the class pass, as does `spotlessJavaCheck`. I didn't run the rest of the module or `buildWithNullAway`.
- Against the code before your fix, exactly the seven tests with a newly reported diagnostic fail. Each fails because that diagnostic is missing, and none of the silent inputs is reported.
- I also broke the fix in six ways, one at a time, and at least one of these tests failed each time.

**Proposed, not done**
- **Inference test:** `aTypeVariableMeetsAWildcardBoundedByThatSameTypeVariableUnderInference` passed under all six breakages and before the fix. I kept it, but I can't name a change it would catch. If it came from a real false positive, please say which; otherwise consider removing it.
- **Diagnostic text:** passing `Box<T>` to `Box<? extends @NonNull T>` reports "`Box<T>` cannot be converted to `Box<? extends T>`". The missing `@NonNull` is the reason for the error, so printing it would make a good follow-up. The test keeps the current text.
