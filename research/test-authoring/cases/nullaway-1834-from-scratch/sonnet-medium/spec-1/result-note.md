Tests added to `nullaway/src/test/java/com/uber/nullaway/jspecify/WildcardTests.java`. Production code is untouched and nothing is committed.

**Pull request message**

This change reports `Box<T>` where `T` has a nullable bound and a non-null wildcard is required, and it came with no tests. I added three tests to `WildcardTests`, next to the existing wildcard containment tests. They use JUnit 4 and the Error Prone `CompilationTestHelper`, like their neighbours.

1. `typeVariableArgumentIsRejectedForNonNullWildcardOnlyWhenItsBoundAdmitsNull` covers a concrete wildcard requirement. One compilation checks these inputs:
   - `Box<T>` with `T extends @Nullable Object` passed to `Box<? extends Object>` is reported.
   - `Box<? extends T>` with the same `T`, passed to the same parameter, is reported.
   - The silent controls are `Box<T>` with `T extends Object`, `Box<@NonNull T>` with the nullable bound, and `Box<T>` passed to `Box<? extends @Nullable Object>`.
2. `typeVariableRequirementRejectsAnActualOnlyWhenItAdmitsNullAndTheRequirementDoesNot` covers a requirement that names a type variable. One compilation checks these inputs:
   - `Box<S>` with `S extends @Nullable T` passed to `Box<? extends T>` is reported.
   - `Box<T>` passed to `Box<? extends @NonNull T>`, where `T` has a nullable bound, is reported.
   - The silent controls are `Box<S extends T>`, `Box<T>`, a `T` that is itself nullable, and `Box<T>` into `? extends @NonNull T` where `T` cannot be null. They keep the "compare as written" path from being over-reported.
3. `overrideReturningTypeVariableArgumentIsRejectedForNonNullWildcardReturn` covers the override path from the changelog. `List<V>` overriding `List<? extends @NonNull V>` is reported as `mismatched type parameter nullability`. The control is `V` with a non-null bound, which stays silent.

The three rules are separate tests. The harness stops at the first mismatch, so each test holds one rule with its controls.

**Red on the base commit**
- I ran `WildcardTests` on `HEAD~1` in a throwaway worktree, which I removed afterwards.
- All three new tests fail there, each at its first reporting line with "Did not see an error on line N matching …. There were no errors." That is the silence the commit describes.
- All three pass on `HEAD`, and `:nullaway:buildWithNullAway` is clean.
- I did not run the other tests in the `nullaway` module.

**Proposed and not done**
- **Type variable declared in unannotated code:** the commit gives this and a library-model override as reasons a bound counts as nullable. I could not build a faithful input for either in the time available, so neither is tested. The `@NullUnmarked` case needs a type variable declared in unmarked code reaching a marked call site. The library-model case needs a model that overrides a bound. A test for them would ride on `typeVariableUpperBound`.
- **Captured actual:** the `rhsTypeArgument instanceof Type.CapturedType` exemption has no test. It needs an input that captures `? extends @NonNull V`. A mutant that drops that clause may survive; I did not run a mutation tool.
- **Stack line:** I propose adding a line to `CLAUDE.md` or `AGENTS.md` for the `nullaway` module: `Tests: JUnit 4 engine and assertions, Error Prone CompilationTestHelper; one compilation stops at the first mismatch and quotes the failing line`. I will add it only if you agree.
