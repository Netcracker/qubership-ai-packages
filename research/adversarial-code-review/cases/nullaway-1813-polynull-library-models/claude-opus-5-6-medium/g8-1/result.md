# Review: Library models for linked (PolyNull) nullness in method signatures

Result: REQUEST_CHANGES (15 major, 19 minor, 6 nit)
Revision: 3b3a34b296c373f72aabcaa7380dd463631b42c3...e28cc72601f15d61b7e5cf364fc5a6ca7a30430d
Not checked:
- **Line coverage:** I can't say which changed lines the tests execute, because the coverage agent the build pins is not cached for an offline build.
- **Issue #1616:** I couldn't read it, so I didn't check whether the change covers what it asks for.

The full `:nullaway:test` suite passes at the head (1166 tests, 0 failed, 21 skipped), and so does `:nullaway:buildWithNullAway`. A mutation run on the three library-model test classes killed 122 of 165 mutants.

F1, F2, F3, F5, F6, F33 and F35 are regressions from the base on code that uses the built-in `Optional.orElseGet` and `Map.computeIfAbsent` models. F4 also affects the built-in `computeIfAbsent` model: the base rejected the function itself, and now nothing is reported. F7, F8, F9 and F36–F38 affect only custom library models.

## Main problems

1. **PolyNull hides the fixed models without replacing them (major):** the fixed models are removed for every use of a method, but the PolyNull nullness is applied only to invocations whose inputs the solver reads. Findings F2, F6, F34, F38, F39; F34 carries the fix.
2. **A PolyNull call is inferred in isolation from its context (major):** a non-generic PolyNull call runs its own inference, so it misses unsolved lambda parameter types and argument targets. It also reads the target's top-level nullness from the declared type. Findings F5, F12, F35, F40; F5 carries the fix.
3. **A failed PolyNull inference discards what the arguments show (major):** the call falls back to its unmodeled signature, so only the failure message reports the problem, and an option can silence it. Findings F7, F10; F7 carries the fix.
4. **PolyNull locations on varargs parameters (major):** no single place decides whether a location covers the array or the arguments passed in it. Findings F8, F9, F37; F37 carries the fix.

The fix for F1 has to land with those for F7 and F35. Until then, the inference failure is the only error for a null result on a wildcard receiver.

## Findings

Main sources are under `nullaway/src/main/java/com/uber/nullaway/`, and tests under `nullaway/src/test/java/com/uber/nullaway/`.

**Major**

- **F1 major** `librarymodel/NestedTypePathUpdater.java:105`: A null result of `orElseGet` or `computeIfAbsent` is no longer reported when the receiver's type argument is a wildcard, such as `Optional<? extends String>`.
- **F2 major** `handlers/LibraryModelsHandler.java:1823`: A method reference to `Optional.orElseGet` loses its nullable return, so a null result goes unreported, and correct uses get a new parameter error.
- **F3 major** `handlers/LibraryModelsHandler.java:1924`: The inherited `Map.computeIfAbsent` model replaces the signature that an override in `@NullMarked` source declares, so calls to the override get both missed and false errors.
- **F4 major** `handlers/LibraryModelsHandler.java:1241`: After `map.computeIfAbsent(k, f)` with a lambda or method reference that returns null, `map.get(k)` is still treated as non-null, so its dereference is not reported.
- **F5 major** `generics/GenericsChecks.java:3598`: `orElseGet` or `computeIfAbsent` in a lambda passed to a generic method rejects valid code when its fallback returns the lambda's nullable parameter. This is new for `orElseGet`; the base already rejected the `computeIfAbsent` case.
- **F6 major** `handlers/LibraryModelsHandler.java:1527`: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, the null result of `optional.orElseGet(nullableSupplier)` is no longer reported.
- **F7 major** `generics/GenericsChecks.java:1462`: With `WarnOnGenericInferenceFailure` off, a nullable argument to a generic PolyNull method reaches a non-null target without any error. The option is off by default without `JSpecifyExperimental`.
- **F8 major** `generics/PolyNullInference.java:134`: A top-level PolyNull location on a varargs parameter crashes NullAway when a call passes several varargs.
- **F9 major** `handlers/LibraryModelsHandler.java:182`: PolyNull locations on a varargs parameter do not permit nullable arguments, so valid calls report "passing @Nullable parameter".
- **F33 major** `generics/PolyNullInference.java:134`: NullAway crashes on every call of `Properties.computeIfAbsent`, because the inherited `Map` model is applied to a parameter declared `Function<? super Object, ?>`.
- **F34 major** `generics/GenericsChecks.java:3543`: The fixed models are removed at every use of a PolyNull method, but the PolyNull nullness replaces them only at method invocations whose inputs the solver reads. Raw arguments and method references lose errors that the base reported.
- **F35 major** `generics/GenericsChecks.java:3655`: A null `orElseGet` or `computeIfAbsent` result is rejected with an inference failure where the target accepts null without a type-use `@Nullable`, such as a `javax.annotation.Nullable` field or return.
- **F36 major** `generics/PolyNullInference.java:134`: Two PolyNull locations on one parameter or return type, an outer and a nested one, reject valid calls, because inference keeps only the outer location.
- **F37 major** `LibraryModels.java:371`: Each reader of a PolyNull location on a varargs parameter decides on its own whether it means the array or an element, and the answers disagree.
- **F38 major** `NullAway.java:3009`: A PolyNull return does not replace a `@Nullable` declared on the method itself, so the result stays nullable even when every linked input is non-null.

**Minor**

- **F10 minor** `generics/GenericsChecks.java:3616`: Assigning or returning a nullable `orElseGet` or `computeIfAbsent` result reports an inference failure instead of the usual assignment error.
- **F11 minor** `generics/PolyNullInference.java:26`: The inference failure message names neither the called method nor what is linked, so a user cannot tell what conflicts.
- **F12 minor** `generics/GenericsChecks.java:3649`: The target type of a non-generic PolyNull call is ignored when the call is itself an argument, so valid calls are rejected.
- **F13 minor** `generics/GenericsChecks.java:1631`: A PolyNull location on a method type variable, as in `<T> List<@PolyNull T> copy(List<@PolyNull T>)`, rejects nullable arguments unless `T` also has a modeled nullable upper bound. The Javadoc does not say so.
- **F14 minor** `handlers/LibraryModelsHandler.java:1536`: A second provider with a PolyNull model for the same method stops every compilation, even when `IgnoreLibraryModelsFor` names that method.
- **F15 minor** `LibraryModels.java:147`: The `polyNullLocations()` Javadoc states two rules that inference does not follow: that all inputs must have the same nullness, and that explicit type arguments seed the inference.
- **F16 minor** `LibraryModels.java:155`: The Javadoc does not say that NullAway fails to start when a receiver location is used or two providers model the same method.
- **F17 minor** `LibraryModels.java:367`: `PolyNullLocation` and `polyNullLocations()` have no example of how a signature maps to locations.
- **F18 minor** `librarymodel/NestedTypePathUpdater.java:141`: The comment on `visitCapturedType` says the backing wildcard is preserved, but the method replaces it, and the reason for doing so was deleted.
- **F19 minor** `librarymodel/NestedTypePathUpdater.java:36`: `addAnnotation` and `replaceType` no longer document that they return the same instance when nothing changes.
- **F20 minor** `generics/GenericsChecks.java:1600`: No test fails when PolyNull is left out of generic inference, although `genericMethodInfersTypeArgumentsAndPolyNullTogether` is named for it.
- **F21 minor** `jspecify/PolyNullLibraryModelsTests.java:344` (test): `genericMethodAcceptsCompatibleExplicitTypeArguments` passes even when PolyNull is not applied to calls with explicit type arguments.
- **F22 minor** `generics/GenericsChecks.java:3642`: Only assignment is tested as a result target; variable, return, conditional and parenthesized targets are not.
- **F23 minor** `generics/PolyNullInference.java:177`: No test covers a failed generic inference that involves a PolyNull call but not its PolyNull variable.
- **F24 minor** `generics/GenericsChecks.java:3592`: PolyNull models on array elements and on the return type alone are accepted but never tested.
- **F25 minor** `handlers/LibraryModelsHandler.java:1581`: `CombinedLibraryModels` removes fixed models at PolyNull locations that `OptimizedLibraryModels` filters again at every lookup.
- **F26 minor** `handlers/CompositeHandler.java:391`: `CompositeHandler` repeats on every lookup the PolyNull validation that `CombinedLibraryModels` already does at load time.
- **F39 minor** `handlers/LibraryModelsHandler.java:182`: An override or lambda that returns its linked parameter is rejected, because the parameter counts as `@Nullable` there but the PolyNull return counts as `@NonNull`.
- **F40 minor** `generics/GenericsChecks.java:1625`: A generic PolyNull method that returns a null result into unannotated code or a `javax.annotation.Nullable` field is rejected, although its return type is not a type variable.

**Nit**

- **F27 nit** `generics/PolyNullInference.java:30`: The comments call the substituted method type an "overlay" without defining it, and do not say that `locations` omits models whose path did not match.
- **F28 nit** `generics/GenericsChecks.java:3197`: `substituteTypeArgsInGenericMethodType` now also applies handler and PolyNull models, but its summary mentions only the substitution.
- **F29 nit** `handlers/LibraryModelsHandler.java:1924`: `OptimizedLibraryModels.polyNullLocations` has no Javadoc, though its lookup order decides which model wins on an override.
- **F30 nit** `generics/PolyNullInference.java:186`: `createInferenceVariable` takes a `group` number that is always 0. Two other added checks never take effect: `parameterIndex < 0` at line 121, and `resolved != null` at `generics/GenericsChecks.java:3612`.
- **F31 nit** `handlers/LibraryModelsHandlerTest.java:101` (test): `rejectsTopLevelOnlyPolyNullModelsPerMethod` stops at the first failing combination and does not say which one failed.
- **F32 nit** `handlers/LibraryModelsHandlerTest.java:60` (test): `polyNullLocationPositionsRepresentReceiverParameterAndReturn` reads back the values it passed to record constructors, and hides the negative-index check of the `Parameter` constructor at its end.

The ledger has the evidence, reproducers, proposed fixes and acceptance checks for each finding. Nothing was published. The checkout is unchanged, and the review's worktrees are removed.

- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.QvyWmuhw1A/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/ledger.md`
- `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.QvyWmuhw1A/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/review.json`
