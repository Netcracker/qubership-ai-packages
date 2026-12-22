I've rewritten the tests in `WildcardTests.java`. Nothing is committed and no production code changed. All 1111 `:nullaway:test` tests pass, as do `:nullaway:buildWithNullAway` and the formatting check.

One question for you, separate from the note below: may I add this line to `AGENTS.md`? "`CompilationTestHelper` stops at the first mismatched line, so one source holds one case and its controls; a missing diagnostic is named by its line number and expected text." I confirmed it by breaking two cases in one source: only the first was asserted.

---

**Message for the PR author**

I reorganized the 20 tests this PR adds into 12. No production code changed, and no scenario or expected diagnostic was dropped.

**Why:** most of the 20 repeated the same source with one line different. The tests expecting no error sat apart from the ones expecting it, so nothing tied that silence to the rule. `CompilationTestHelper` stops at the first mismatch, so each source now holds one newly reported input next to the nearest inputs that must stay silent. Each name states the rule.

- **Seven tests cover what the fix changes.** They fail on the parent commit only because the expected diagnostic is missing, and pass with the fix:
  - a type variable whose bound admits null
  - one declared in unannotated code
  - one bounded by another type variable
  - a `? extends T` argument
  - `S extends @Nullable T` into `? extends T`
  - `T` into `? extends @NonNull T`
  - the override return type
- **Two tests cover `@Nullable T` arguments**, which were already reported before the fix. Each now also has an accepted input beside it.
- **Three tests are unchanged**: the inference one and the two captured-argument ones. They pass with and without the fix, but they do guard it. Removing the capture exemption fails the `@NonNull V` one, for example.

**Changes to the inputs:**
- I added accepted inputs where a report had none beside it: a `@NullMarked` holder, a `? extends T` with a non-null `T`, a plain `Box<T>` next to `Box<@Nullable T>`, and an override returning `List<@NonNull V>`.
- In the `S extends T` test, `T` is now declared on the enclosing class instead of the method, so both calls share one method.

I also broke the new logic in five ways, one at a time, and each made at least one of these tests fail.

**Proposed, not done:**

1. **Add a test for `Box<? extends T>` into `Box<? extends @NonNull T>`, where `T` admits null.** The fix newly reports this for a parameter, but no test covers it.
2. **Decide what to do about two cases that are still accepted silently**, both before and after the fix. In both, `T extends @Nullable Object`:
   - `Box<? extends @NonNull T> test() { return load(); }`, where `load()` returns `Box<? extends T>`. The likely cause is the `CapturedType` exemption, which can't tell this from the legitimate `? extends @NonNull V` case.
   - `Box<? extends Object> test(Box<T> b) { return id(b); }`, with a generic `<U extends @Nullable Object> Box<U> id(Box<U> b)`. Returning `b` directly should be reported, but going through `id` hides it. I didn't trace the cause.

   I'd fix these or list them as known limitations in the PR description. I left them out of the tests so the gap isn't recorded as intended behavior.
3. **Improve the diagnostic for `T` into `? extends @NonNull T`.** It reads `Box<T> cannot be converted to Box<? extends T>`, which drops the `@NonNull` that explains the error. The test expects the current text, so it would need updating too.
