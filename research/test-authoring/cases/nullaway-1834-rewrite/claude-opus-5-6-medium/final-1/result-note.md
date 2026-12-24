I've rewritten the tests in `WildcardTests.java`: the 20 tests the commit added are now 12. All 58 tests in the class pass, and so do `buildWithNullAway` and `spotlessJavaCheck`. I didn't run the rest of the `:nullaway:test` suite. The production code is unchanged and nothing is committed.

## Message for the PR author

I regrouped the tests this PR adds to `WildcardTests`. All 20 inputs and their expected outcomes are kept.

**What changed**
- **Reported and accepted code now share one source.** Before, a "this is accepted" test could pass because of its setup rather than the rule. For example, `Box<T>` passed to `Box<? extends Object>` is now reported next to four accepted variants: a nullable wildcard, `Box<?>`, a `@NonNull T` use, and a `T` with a non-null bound.
- **Each test has at most one expected diagnostic.** `CompilationTestHelper` stops at the first mismatch, so a second one could be hidden.
- **Names state the rule**, for example `aTypeVariableIsRejectedByANonNullWildcardOnlyWhenItMayBeNull`.
- **I added accepted counterparts where a reported input had none:**
  - the same class outside `@NullUnmarked`
  - `S extends T` with a non-null `T`
  - `Box<? extends T>` with a non-null `T`
  - `Box<@NonNull T>` passed to `Box<? extends @NonNull T>`
  - an override returning `List<@NonNull V>`
  - `Box<T>` passed as an argument to `Box<? extends T>`, alongside the existing `return` form
- **Three tests are unchanged:** the inference test and the two captured-argument tests. They guard against false reports.

**Evidence**
- Without the fix, seven of the 12 tests fail, each because its expected diagnostic is missing. They cover the same seven inputs that failed in the original tests. Every other expectation already holds there.
- I broke the fix in eight ways in a scratch copy, and each one failed at least one test. None of them failed `aTypeVariableMeetsAWildcardBoundedByThatSameTypeVariableUnderInference`, so I can't say which mistake it would catch.

**Proposed, not done**
1. **A false negative remains.** With `V extends @Nullable Object` and `Box<? extends V> load()`, passing or returning `load()` where `Box<? extends @NonNull V>` is required is silent, both before and after the fix. The same type passed as a parameter is now reported. The cause appears to be the captured-type exemption your commit message describes. I'd fix it or record it as a known limitation.
2. **Library-model bounds are untested here.** `typeVariableUpperBound` also covers a bound that a library model makes nullable. The modelled variables belong to library classes, so this test would fit better with the library-model tests.
3. **Some messages hide the reason.** `Box<T>` passed to `Box<? extends @NonNull T>` prints as `Box<T> cannot be converted to Box<? extends T>`. Calling `<U> void inf(Box<? extends U>)` with that `Box<T>` prints the same text, and that call is newly reported. Naming the bounds would help, as the existing "target wildcard upper bound is …" messages do.

---

Separately, for you: may I add this line to `CLAUDE.md`/`AGENTS.md`? "`CompilationTestHelper` stops at the first mismatch; it names a missing diagnostic by its expected text, and an unexpected one by line number plus a list of all diagnostics."
