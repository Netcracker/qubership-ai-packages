**Tests added for #1834: the Box<T> into Box<? extends Object> fix**

I added 8 tests to `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java`, next to the other wildcard tests. They use the file's JUnit 4 and `CompilationTestHelper` shape. The commit added none. `WildcardTests` passes on the fix (54 tests). I did not run `:nullaway:buildWithNullAway`.

I also ran the class with the two production files put back to `HEAD~1`, then restored them. Five of the eight fail there, each on the missing report. Nothing is committed.

**Fail on the base commit (5)**
- `typeVariableActualWhoseBoundAdmitsNullIsRefusedByNonNullWildcard` covers the reported symptom. `Box<T>` and `Box<? extends T>` with `T extends @Nullable Object` are refused by `Box<? extends Object>`. Controls: a nullable wildcard requirement, and a `T extends Object` bound.
- `typeVariableActualInUnmarkedCodeIsRefusedByNonNullWildcard` covers a `T` declared in `@NullUnmarked` code, which the old code also missed. Control: a `T` declared in `@NullMarked` code.
- `subtypeWhoseBoundAdmitsNullIsRefusedByTypeVariableWildcardOnlyWhenThatVariableCannotBeNull` covers `S extends @Nullable T` against `? extends T`. Control: `T extends @Nullable Object`.
- `nonNullBoundedTypeVariableWildcardRefusesTypeVariableThatMayBeNull` covers `Box<T>` against `? extends @NonNull T`. Control: a non-null `T`.
- `overrideReturningNullableBoundTypeArgumentIsRefusedWhereNonNullWildcardIsRequired` covers the override case from the changelog, which reports `mismatched type parameter nullability`. Control: an override with a non-null `V`.

**Pass on the base commit (3)**
These are not regression tests. They pin what the commit says it keeps.
- `typeVariableWildcardContainsItsTypeVariableAndSubtypesButNotANullableUse` checks that `Box<T>`, `Box<S extends T>` and `Box<? extends T>` stay assignable to `? extends T`, and that `Box<@Nullable T>` is still refused. The commit message calls out this exact trap.
- `typeVariableActualWithOwnNullnessIsComparedAsWritten` checks that a `@Nullable T` or `@NonNull T` use is judged as written, not by its declared bound.
- `capturedActualIsComparedAsWrittenAgainstTypeVariableWildcard` checks that a captured actual against `? extends @NonNull V` stays silent.

Each test puts its reporting case and its silent controls in one source, as the neighbouring tests do. The harness stops at the first missing diagnostic, so cases of different rules are separate tests.

**Proposed, not done**
- **Library-model branch:** `typeVariableUpperBound` also treats a bound as nullable when a library model overrides it. No test reaches that branch, and a model-driven case would need a handler fixture. I left it out. If it matters, it belongs in the library-model tests.
- **Reachability of `admitsNull`:** the commit message says `admitsNull` agrees with `isNullableAnnotated(typeVariableUpperBound(...))`. No test pins that agreement. A mutation run scoped to `CheckIdenticalNullabilityVisitor.extendsBoundContains` and `admitsNull` would show whether any mutant survives.
- **Stack line:** I'm not proposing one. `CompilationTestHelper` stops at the first missing diagnostic and names the line number and text, and `DiagnosticTestHelper.assertHasDiagnosticOnAllMatchingLines` is the source for that. Existing tests already assume this behaviour.
