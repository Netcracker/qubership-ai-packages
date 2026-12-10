**Message for the author of the pull request**

I rewrote the 19 tests this commit added to `WildcardTests` into 5. Production code is untouched and nothing is committed. `WildcardTests` passes, all 51 tests. I did not run `buildWithNullAway`.

**What changed**
- **Grouping:** `CompilationTestHelper` is written as if `doTest()` reports every mismatch and names each marker (the repository's stack line). So cases of one rule now share one source, with each case in its own method. The 19 one-case tests each repeated the `Box` skeleton, and each silent test sat apart from the test that reports. A silent case now sits next to a control that reports.
  - `aTypeVariableArgumentIsRefusedForANonNullWildcardOnlyWhenItsDeclaredBoundAdmitsNull` holds the following (all that follow are in this one source).
    - Reporting: a nullable bound, a parameter bounded by a nullable-bound variable, a `? extends T` argument, and a variable declared in `@NullUnmarked` code.
    - Silent: a non-null bound.
    - The `? extends @Nullable Object` and `?` requirements are called in the same methods, so each silent call has the reporting `takeNonNull(b)` beside it.
  - `aNullnessAnnotationOnATypeVariableUseDecidesForANonNullWildcard` covers `@Nullable T` (reports) and `@NonNull T` (silent).
  - `aTypeVariableArgumentMeetsAWildcardBoundedByATypeVariableUnlessItAdmitsMoreNull` covers the `? extends T` requirement. It includes the `CompletableFuture` inference case and the `? extends @NonNull T` case.
  - `aCapturedTypeArgumentIsComparedAsWrittenAgainstATypeVariableRequirement` covers captured arguments.
  - `anOverrideThatWidensANonNullProjectionInItsReturnTypeIsReported` is unchanged apart from its position.
- **Names:** each name now states a rule instead of one input's outcome. That includes the `UnlessItAdmitsMoreNull` names.
- **Dropped:** no input was dropped except the `Test<K, V>` capture duplicate. The two capture tests share one interface, and the `@NonNull`-annotated `loadAll` became `loadAllNonNull`.
- **New control:** the captured-argument test had only silent cases. I added `widenToNullable`, which returns a `? extends @Nullable V` map as `? extends V` and is reported. Without it the test could pass on a version that stopped checking captured arguments.
- **Red run:** I ran the rewritten file against the previous commit's production code in a temporary worktree, since removed.
  - Three tests fail there: the declared-bound test, the `? extends T` test, and the override test.
  - The use-site-annotation test and the captured-argument test pass there. Each is a control for behavior the change keeps, so they were not red on the base.

**Proposed, not done**
- The `CompletableFuture<? extends T>` inference case and the `asyncLoadAll` capture case are still silent, and I found no reporting control for them. If you know an input where they would be reported, it belongs in the same source.
- The old tests that I replaced also covered `Box<@Nullable String>` style arguments. I left those to the existing tests above them in the file.
