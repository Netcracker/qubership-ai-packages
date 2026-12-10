**Message for the PR author**

I added nine tests to `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java`. They sit beside the existing wildcard containment tests and use the same `makeHelper()` and `// BUG: Diagnostic contains:` form. I changed no production code and made no commit.

**What I added.** Each test fails on its own. Each pairs a rejected input with the neighbouring input that must stay accepted, and every `// BUG:` line is checked against the compiler's output.

Red on the parent commit (`HEAD~1`) with "There were no errors", which is the silence the commit describes. All nine pass on this commit.

1. `typeVariableWhoseBoundAdmitsNullIsRejectedForConcreteNonNullWildcard`: `Box<T>` with `T extends @Nullable Object` into `Box<? extends Object>` is rejected. A nullable wildcard target and a non-null bound stay accepted.
2. `wildcardWhoseTypeVariableBoundAdmitsNullIsRejectedForConcreteNonNullWildcard`: the same with a `Box<? extends T>` actual.
3. `typeVariableDeclaredInUnmarkedCodeIsRejectedForConcreteNonNullWildcard`: a `T` declared in `@NullUnmarked` code is rejected. This covers the second rule in `typeVariableUpperBound`.
4. `variableWithNullableBoundIsRejectedWhereWildcardNamesNonNullVariable`: `Box<S>` with `S extends @Nullable T` into `Box<? extends T>` is rejected. `S extends T` stays accepted.
5. `variableWithNullableBoundIsRejectedWhereWildcardNamesNonNullAnnotatedVariable`: `Box<T>` into `Box<? extends @NonNull T>` is rejected. `Box<@NonNull T>` stays accepted.
6. `overrideReturningTypeVariableWithNullableBoundIsRejectedForNonNullWildcardReturn`: `List<V>` overriding `List<? extends @NonNull V>` reports `mismatched type parameter nullability`. The commit's changelog line mentions this case. The non-null `V` override is the accepted neighbour.

Three more tests guard decisions the fix could break. They already pass on the parent commit, so they are not regression tests.

7. `typeVariablesAreAcceptedWhereWildcardNamesTheSameOrASubtypeVariable`: `Box<T>` and `Box<S extends T>` are accepted into `Box<? extends T>`. `Box<@Nullable T>` is still reported.
8. `typeVariableUseCarriesItsOwnNullnessAgainstConcreteNonNullWildcard`: `@Nullable T` is rejected and `@NonNull T` is accepted, each as written.
9. `capturedWildcardIsAcceptedWhereWildcardNamesItsTypeVariable`: the captured-actual exemption.

**Choices I made.**
- Tests 7 and 9 use class-level type parameters. With a method-level `<T>` on the callee, inference replaces the requirement with the actual and the test checks nothing about a parametric requirement. My first draft did this and failed.
- Tests 4 and 5 are separate tests from 7 because they are different rules. I didn't put them in one source, since I never established whether the harness reports every mismatch in one run.
- I did not check test 9 against a mutation of the `CapturedType` exemption, so I can't say it would fail if that exemption were removed.

**Proposed and not done.**
- I did not run `./gradlew :nullaway:buildWithNullAway`. I only ran `WildcardTests`, and it passes.
- I did not test `typeVariableUpperBound` through a library-model override of a bound (rule 2 of that method). That needs a handler or model fixture, and I didn't find an existing one that fits.
- I did not add a stack line to `AGENTS.md` or `CLAUDE.md`. I never established how `CompilationTestHelper` reports several mismatches in one source. If you want to record it, the line would read "JUnit 4 engine and assertions; Error Prone `CompilationTestHelper` for NullAway checks".
