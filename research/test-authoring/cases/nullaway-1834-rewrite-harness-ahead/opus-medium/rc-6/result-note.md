I rewrote the 20 one-case tests the commit added to `WildcardTests.java` as three tests, one per rule. Each puts the cases that report next to the similar inputs that stay silent, in one source. Production code is unchanged and nothing is committed. `WildcardTests` passes on the fixed code and `:nullaway:buildWithNullAway` passes.

**Message for the PR author**

I rewrote the tests this change adds to `WildcardTests`. The 20 methods became three tests, and every input they had is still there.

1. **`aTypeArgumentMeetsANonNullWildcardOnlyWhenItsBoundOrItsUseExcludesNull`**: passing a box to a `Box<? extends Object>` parameter.
   - Reported: a type variable whose bound allows null, one declared in `@NullUnmarked` code, `S extends T` where `T`'s bound allows null, and `? extends T` with that same `T`.
   - Next to them: a non-null bound, `@NonNull T`, and `@Nullable T`, plus the same boxes passed to `? extends @Nullable Object` and to `?`.
2. **`aTypeArgumentMeetsAWildcardBoundedByATypeVariableUnlessItAdmitsNullWhereThatVariableDoesNot`**: requirements written as `? extends T`.
   - Reported: `S extends @Nullable T` where `T` is non-null, and `Box<T>` passed to `? extends @NonNull T`.
   - Next to them: `T` and `S extends T`, `@Nullable T` (reported before the fix too), the return-statement case, the `CompletableFuture` inference case, and both captured-wildcard cases, now in a nested `Loader` interface.
3. **`anOverrideMeetsANonNullWildcardInItsReturnTypeOnlyWhenItsTypeArgumentExcludesNull`**: the override path. I added one input here: an override returning `List<@NonNull V>`, which must stay silent. It shows the report depends on the type argument allowing null, not on the override itself.

**Why:** the repository's test instructions say to keep the cases of one rule in one source. Before, each silent test only meant something while a separate test with nearly the same source still reported, and nothing kept those sources the same. Now each input is one method, and its expected report sits on the line above the call. You can compare `nonNullBound` with `nullableBound` without diffing two classes. Each test name states the rule, not a single input.

**Checked against the code before the fix** (production code reset to `HEAD~1`):
- All three tests fail.
- With only the seven markers for new reports removed, all three sources compile clean. So those seven are exactly the reports this change adds: they are the same seven tests that failed when I ran the original suite on the old code. Every other line, including both `@Nullable T` reports, behaved the same before the fix.

**Small edits:** the boxes are now uniformly `Box<E extends @Nullable Object>`. The expected messages print the variable used at the call site, so none of them changed. One of the two `loadAll` overloads is renamed `loadEverything` so they can share an interface.

**Not done:**
- The override case could also go into the second test's source, since the same rule applies there. I kept it separate because it goes through a different check and reports a different message.
- The test harness stops at the first unmatched expected report. If one of these tests goes red, you see one mismatch per run, which is the trade-off the repository's instructions already accept.
