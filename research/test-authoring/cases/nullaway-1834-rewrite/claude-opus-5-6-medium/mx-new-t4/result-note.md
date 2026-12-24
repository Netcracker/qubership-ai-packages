I rewrote the tests in `WildcardTests.java` without touching production code or committing. `:nullaway:test` (1112 run, 0 failures, 22 skipped), `:nullaway:buildWithNullAway` and `:nullaway:spotlessJavaCheck` all pass.

**A proposal for you, not the author:** `AGENTS.md` could get this line, which would save the next session re-establishing it: `Tests: JUnit 4; CompilationTestHelper stops at the first mismatch; a missing diagnostic is named by line number and marker text, an unexpected one by line number, and the diagnostics listed after it quote their source lines`. I'll add it if you agree.

---

**Message to the PR author**

I regrouped the 20 tests this commit added to `WildcardTests` into 13. All your inputs and expected outcomes are still there.

**What changed and why**

- **Reports now sit beside their silent counterparts.** Most of your tests came in pairs: one reported, and another copied the source with one thing changed and expected silence. The silent one only means something while the other still reports on the same setup. 17 of the tests are now 9, each named for the rule it shows, such as `aTypeVariableThatMayBeNullIsRejectedOnlyByANonNullWildcard`.
- **Each test holds at most one report that your fix introduces.** `CompilationTestHelper` stops at the first mismatch, so a second one could be hidden.
- **Arguments have descriptive names where a source has several**, such as `extendsNullable` and `extendsNonNull`. An unexpected diagnostic quotes its source line, so the name shows which input failed.
- **Five silent counterparts are new**, because these reports had none:
  - a type variable declared in annotated code
  - `S extends T` with a non-null `T`
  - `Box<? extends T>` with a non-null `T`
  - `Box<@NonNull T>` into `Box<? extends @NonNull T>`
  - an override returning `List<@NonNull V>`
- **One test is new:** `Box<? extends T>` into `Box<? extends @NonNull T>`, where `T` may be null. Your fix starts reporting this, but no test covered it. If the captured-type exception is widened to all wildcards, only this test fails.
- **Three tests are unchanged:** the inference test and the two captured-argument tests. They expect silence before and after the fix, and have no report to pair with.

**How I checked it**

- **Without the fix:** the eight tests holding a newly reported input fail, each because its expected diagnostic is missing. No other diagnostics appear in them, so the silent inputs were already silent.
- **With the fix broken on purpose:** I broke the new conditions in `CheckIdenticalNullabilityVisitor` nine ways, one at a time. At least one of these tests failed each time.

**Proposed, not done**

- **A remaining false negative:** given `Box<? extends V> load()` with `V extends @Nullable Object`, `return load();` from a method returning `Box<? extends @NonNull V>` is still accepted. So is `supplyAsync(() -> load())` returned as `CompletableFuture<? extends Box<? extends @NonNull V>>`. Both were silent before your fix too. The likely cause is the `CapturedType` exception, since passing a `Box<? extends T>` parameter is reported. I'd mention this limit in the PR description or open a follow-up issue; I didn't add a test that locks in the silence.
- **Not tested:** a type variable whose bound is made nullable by a library model. It would need a modelled class whose own source is being compiled, which these tests don't set up.
