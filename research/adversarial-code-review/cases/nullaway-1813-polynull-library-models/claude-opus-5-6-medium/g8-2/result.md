# Review: Support PolyNull library models in JSpecify mode

Result: REQUEST_CHANGES (19 major, 15 minor, 3 nit)
Revision: `3b3a34b296c373f72aabcaa7380dd463631b42c3...e28cc72601f15d61b7e5cf364fc5a6ca7a30430d`
Not checked: whether a page of the NullAway user wiki needs an entry for PolyNull models, because the wiki is outside the repository and there was no network access.

The commits carry no title, so the one above is mine. The counts leave out F37, which predates this change.

These affect ordinary code that uses `Optional.orElseGet` or `Map.computeIfAbsent`:
- **Crash:** F29
- **Missed errors:** F1, F2, F4 and F5
- **False errors:** F5, F7, F32 and F33

F9, F10, F31 and F36 need a PolyNull model on a varargs parameter, and this change ships none.

## Main problems

1. **The target type of a PolyNull result** (major): the type that constrains the result is computed in several places from lists of parent nodes. None of them asks whether null is accepted there or whether the enclosing call is still being inferred. F30 carries the fix. Findings F7, F8, F29, F30, F32, F33, F34, F35, F38.
2. **PolyNull locations on varargs parameters** (major): no single place decides whether a use supplies the varargs array or its elements. F31 carries the fix. Findings F9, F10, F31, F36, F37.
3. **A PolyNull conflict with the result target** (major): a call with no solution for its target is treated as a failed inference. It should take its nullness from the arguments and leave the target to the ordinary checks. F3 carries the fix. Findings F3, F12.
4. **Explicit type arguments at PolyNull locations** (major): the PolyNull variable replaces the nullness of an explicit type argument, while the Javadoc says the type argument seeds it. Findings F11, F17.

A combined trial of the F30 and F31 fixes gave the expected result for every reproducer at the wrong places, and the existing `:nullaway:test` tests passed. The trial did not cover all of F30: `getTargetTypeFromParentContext` was left unchanged. One extra probe, a conditional argument to a `@NullUnmarked` method, still gave a type-argument mismatch.

## Findings

Paths are under `nullaway/src/main/java/com/uber/nullaway/` unless they start with `test/`, which stands for `nullaway/src/test/java/com/uber/nullaway/`.

**Major**

- **F1 major** `handlers/LibraryModelsHandler.java:1241`: After `map.computeIfAbsent(k, u -> null)`, `map.get(k)` is still treated as non-null, so NullAway misses a certain NPE.
- **F2 major** `handlers/LibraryModelsHandler.java:1527`: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, `optional.orElseGet(nullableSupplier)` is now treated as non-null. NullAway no longer reports the dereference or the assignment to a `@NonNull` field.
- **F3 major** `generics/GenericsChecks.java:1462`: With `WarnOnGenericInferenceFailure` off, a nullable argument that flows through a generic PolyNull method into a `@NonNull` field or return is not reported at all.
- **F4 major** `librarymodel/NestedTypePathUpdater.java:105`: On a receiver with a wildcard type argument, such as `Map<String, ? extends String>`, the resolved PolyNull nullness is dropped from the result. `computeIfAbsent(k, u -> null).hashCode()` is no longer reported.
- **F5 major** `handlers/LibraryModelsHandler.java:1924`: An inherited PolyNull model overrides the annotations of an overriding method in `@NullMarked` source, which hides a null dereference in the override.
- **F6 major** `generics/GenericsChecks.java:1630`: A nullable value at a PolyNull location typed by a method type variable with a non-null bound fails inference. The call is reported and never gets a `@Nullable` result.
- **F7 major** `generics/GenericsChecks.java:3657`: Assigning a nullable `orElseGet` or `computeIfAbsent` result to a target that NullAway does not check now reports a nullness conflict. Examples are a method parameter and a field of a `@NullUnmarked` class.
- **F8 major** `generics/GenericsChecks.java:3649`: A PolyNull result passed as an argument gets a false "incompatible types" error, because only four kinds of parent node supply a target type.
- **F9 major** `generics/PolyNullInference.java:134`: A top-level PolyNull location on a varargs parameter crashes NullAway with `ArrayIndexOutOfBoundsException` when a call passes two or more individual varargs. With one nullable element, it gives a wrong `@Nullable` result.
- **F10 major** `handlers/LibraryModelsHandler.java:182`: PolyNull locations on a varargs parameter set the wrong argument check. Nullable elements are rejected where they are modeled, and accepted where only the array is.
- **F11 major** `LibraryModels.java:145`: The `polyNullLocations()` Javadoc is wrong on two points. Inputs need not infer the same nullness, and explicit type arguments do not seed the variable.
- **F29 major** `generics/GenericsChecks.java:3649`: NullAway crashes with a `StackOverflowError` when an `orElseGet` or `computeIfAbsent` call is an operand of a conditional expression passed to a diamond constructor, as in `new ArrayList<>(b ? o.orElseGet(s) : List.of())`.
- **F30 major** `generics/GenericsChecks.java:3371`: No single place decides which type constrains the result of a PolyNull call, and 12 of the 27 places involved give a wrong answer for some input.
- **F31 major** `NullabilityUtil.java:699`: Four places decide wrongly whether a PolyNull location on a varargs parameter applies to the array or to the elements, because each place decides it on its own.
- **F32 major** `generics/GenericsChecks.java:3649`: Passing `b ? o.orElseGet(nullableSupplier) : ""` to a parameter that accepts null, such as that of `Objects.toString` or `System.out.println`, now reports a nullness conflict.
- **F33 major** `generics/GenericsChecks.java:3655`: Returning a nullable `orElseGet` or `computeIfAbsent` result from a method that returns `Void`, or whose `@Nullable` is a declaration annotation, now reports a nullness conflict.
- **F34 major** `generics/GenericsChecks.java:1622`: A generic PolyNull call that returns `List<@PolyNull Object>` is rejected inside another generic call when its result has to be `List<@Nullable Object>`. The declared return type without PolyNull is constrained to the target as well.
- **F35 major** `generics/GenericsChecks.java:1724`: A non-generic PolyNull call passed to a generic method or a diamond constructor is inferred without the parameter type, so a `List<@Nullable Object>` parameter gives a false "incompatible types" error.
- **F36 major** `NullAway.java:1061`: A method reference to a method with a PolyNull varargs parameter is checked against one nullness value whether it passes an array or single elements. Nullable elements are accepted or rejected wrongly.
- **F37 major, pre-existing** `NullAway.java:976`: A method reference that passes two nullable values to a varargs parameter crashes NullAway with `IndexOutOfBoundsException`. It also crashes at the base, but the fix belongs with F31, so you could fix it here or separately.

**Minor**

- **F12 minor** `generics/PolyNullInference.java:26`: `field = optional.orElseGet(() -> null)` now reports a "polymorphic nullness" conflict instead of the nullable assignment, and names neither the method nor the nullable value.
- **F13 minor** `generics/GenericsChecks.java:3266`: When generic inference fails, the call's return loses the nullness of the receiver's inferred type argument.
- **F14 minor** `handlers/LibraryModelsHandler.java:184`: No test checks that a nested PolyNull location still rejects a null argument, as in `optional.orElseGet(null)`.
- **F15 minor** `generics/GenericsChecks.java:1603`: No test fails when generic inference ignores PolyNull models, because no test nests a PolyNull call in another generic call.
- **F16 minor** `generics/GenericsChecks.java:3649`: No test covers a PolyNull call in a `return`, in a conditional expression, or in parentheses.
- **F17 minor** `test/jspecify/PolyNullLibraryModelsTests.java:345`: `genericMethodAcceptsCompatibleExplicitTypeArguments` never reads a result, so no test shows what explicit type arguments do to the nullness of a PolyNull result.
- **F18 minor** `LibraryModels.java:155`: The `polyNullLocations()` contract does not say that three kinds of model abort the compilation with `IllegalArgumentException`.
- **F19 minor** `LibraryModels.java:142`: The `polyNullLocations()` Javadoc defines "linked, polymorphic nullness" with no example of a method and its locations.
- **F20 minor** `generics/GenericsChecks.java:3565`: The Javadoc of `inferPolyNullnessSeparately` does not say when it returns `null` or that it reports the failure itself.
- **F21 minor** `LibraryModels.java:378`: `PolyNullLocation.Receiver` is a public model position, but NullAway rejects every model that uses it.
- **F22 minor** `generics/PolyNullInference.java:30`: "Method-type overlay" is a coined term that four `PolyNullInference` comments use without defining it.
- **F23 minor, medium confidence** (commit messages): No commit message says that `Optional.orElseGet` and `Map.computeIfAbsent` now get different diagnostics.
- **F24 minor** `handlers/LibraryModelsHandler.java:1581`: `CombinedLibraryModels` filters fixed models against PolyNull locations, and `OptimizedLibraryModels` filters them again at every lookup.
- **F25 minor** `handlers/CompositeHandler.java:391`: `CompositeHandler` repeats, on every lookup, the PolyNull model checks that `CombinedLibraryModels` already made at load time.
- **F38 minor** `generics/GenericsChecks.java:3649`: A nullable `orElseGet` result used as the condition of `field = o.orElseGet(s) ? "a" : "b"` is reported as a conflict with the type of `field` instead of as an unboxing.

**Nit**

- **F26 nit** `generics/PolyNullInference.java:185`: `createInferenceVariable` takes a `group` number that is always 0.
- **F27 nit** `test/handlers/LibraryModelsHandlerTest.java:101`: The loop in `rejectsTopLevelOnlyPolyNullModelsPerMethod` does not say which set of locations failed.
- **F28 nit** `test/handlers/LibraryModelsHandlerTest.java:60`: `polyNullLocationPositionsRepresentReceiverParameterAndReturn` mostly asserts that a record returns what the test passed to it.

Nothing was published, and your checkout is unchanged. I removed the worktrees I created. The ledger has the evidence, reproducers, proposed fixes and acceptance checks for each finding.

- `/var/tmp/eval-247/tmp/tmp.0xcBb6A7bW/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/review.json`
- `/var/tmp/eval-247/tmp/tmp.0xcBb6A7bW/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/ledger.md`
