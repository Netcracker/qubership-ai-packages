# Review: `@PolyNull` support in library models

Result: REQUEST_CHANGES (10 major, 18 minor, 8 nit)
Revision: `3b3a34b296c373f72aabcaa7380dd463631b42c3...e28cc72601f15d61b7e5cf364fc5a6ca7a30430d`
Held until the code is settled: 1 finding (in the ledger)

The most serious problem is F1. With only `JSpecifyMode` and `JSpecifyJDKModels` on, NullAway stops reporting some nullable `orElseGet` results that the base reports. The `PolyNull` tests run with `JSpecifyExperimental`, which hides this. At the head, the 1166 `:nullaway:test` tests (20 skipped) and `buildWithNullAway` pass.

## Main problems

1. **`PolyNull` drops the fixed nullness for uses its inference does not cover** (major). The fixed nullable models and the parameter check are removed or relaxed for every use of a modeled method, but inference replaces them for only some uses. F1 carries the root fix. Findings F1, F2, F3, F4, F33, F10.
2. **The assignment target constrains a `PolyNull` call wrongly** (major). No single rule decides what the target contributes to inference. A fixed target can become a false constraint, and some positions get no target or the wrong one. F6 carries the root fix. Findings F6, F12, F35, F36.

## Findings

Paths starting with `…/` are under `nullaway/src/main/java/com/uber/nullaway/`, and `test/…/` means `nullaway/src/test/java/com/uber/nullaway/`.

### Major

- **F1 major** `…/handlers/LibraryModelsHandler.java:1566`: `PolyNull` removes a modeled method's nullable return and parameter check even where inference gives no correct replacement. Examples are `orElseGet` with wildcard handling off, or on a raw `Optional`.
- **F2 major** `…/generics/GenericsChecks.java:3519`: method references lose null checks. `o::orElseGet` with a nullable supplier is no longer reported. With a custom model, neither is a reference whose parameter accepts null while its result stays non-null.
- **F3 major** `…/librarymodel/NestedTypePathUpdater.java:143`: a nullable `orElseGet` or `computeIfAbsent` result is no longer reported when the receiver has a wildcard type argument.
- **F4 major** `…/generics/GenericsChecks.java:1633`: for a generic `PolyNull` method, a nullable argument reaches a non-null target silently when `WarnOnGenericInferenceFailure` is off.
- **F5 major** `…/handlers/LibraryModelsHandler.java:1924`: an inherited model overrides the nullness declared on a user's annotated override, causing false positives.
- **F6 major** `…/generics/GenericsChecks.java:3658`: storing a nullable result in a target that may hold null gives a false inference failure. Examples are a `@javax.annotation.Nullable` field or a reassigned parameter.
- **F7 major** `…/LibraryModels.java:148`: the Javadoc says explicit type arguments seed inference, but their nullness is discarded at modeled locations.
- **F8 major** `test/…/jspecify/PolyNullLibraryModelsTests.java:528`: no test fails when `PolyNull`'s precedence over fixed nested and parameter models is removed.
- **F9 major** `…/generics/GenericsChecks.java:1600`: no test fails when joint inference with generic type arguments is disabled.
- **F33 major** `…/handlers/LibraryModelsHandler.java:182`: an override of a method with a top-level `PolyNull` parameter must declare it `@Nullable` while keeping a non-null return, so passing the argument through is rejected.

### Minor

- **F10 minor, medium confidence** `…/handlers/LibraryModelsHandler.java:183`: a custom model on a constructor makes its parameters accept null and never checks the linkage.
- **F11 minor** `…/generics/GenericsChecks.java:3616`: an unsatisfiable nested generic argument is also reported as a `PolyNull` failure.
- **F12 minor** `…/generics/GenericsChecks.java:3599`: a plain nullable assignment or return is reported as an "inference failure".
- **F13 minor** `…/generics/PolyNullInference.java:26`: the diagnostic does not say which method, argument or target is in conflict.
- **F14 minor** `…/handlers/LibraryModelsHandler.java:1536`: `SkippedLibraryModels` cannot resolve a conflict between two model providers, because the conflict throws first.
- **F15 minor** `…/handlers/LibraryModelsHandler.java:1532`: the model errors that stop the build give no action to take, and two of the three name no provider.
- **F16 minor** `…/generics/GenericsChecks.java:1630`: nested generic `PolyNull` calls take exponential compile time, because argument constraints are generated twice.
- **F17 minor** `…/LibraryModels.java:147`: "All input occurrences must infer the same nullness" suggests that mixed arguments are an error, but they can be accepted and inferred `@Nullable`.
- **F18 minor** `…/generics/GenericsChecks.java:3124`: the summary of `getGenericReturnNullnessAtInvocation` still limits it to generic methods.
- **F19 minor** `…/librarymodel/NestedTypePathUpdater.java:141`: the shortened `visitCapturedType` Javadoc drops why the backing wildcard must be rewritten.
- **F21 minor** `…/handlers/LibraryModelsHandler.java:1558`: the filtering in `CombinedLibraryModels` duplicates the filtering in `OptimizedLibraryModels`.
- **F22 minor** `test/…/jspecify/PolyNullLibraryModelsTests.java:333`: calls with explicit type arguments are never asserted to get a `PolyNull` result.
- **F23 minor** `…/generics/GenericsChecks.java:3649`: result constraints from `return`, initializers, conditionals and parentheses are untested.
- **F24 minor** `…/generics/GenericsChecks.java:4068`: no test needs the new `@NonNull` early return.
- **F25 minor** `…/handlers/LibraryModelsHandler.java:1550`: `IgnoreLibraryModelsFor` on a `PolyNull` method is untested.
- **F34 minor** `…/handlers/LibraryModelsHandler.java:182`: on a varargs parameter, a top-level location relaxes the individual arguments instead of the array, and an element location does not relax them.
- **F35 minor** `…/generics/GenericsChecks.java:3649`: a call passed as a method or constructor argument ignores the parameter type, so a nested nullable return is rejected.

### Nit

- **F26 nit, medium confidence** `…/LibraryModels.java:149`: the Javadoc does not name the option that enables JDK models, or say what happens to a class that is not `@NullMarked`.
- **F27 nit** `…/handlers/LibraryModelsHandler.java:1924`: `OptimizedLibraryModels.polyNullLocations` lacks the Javadoc the repository rules require.
- **F28 nit** `test/…/handlers/LibraryModelsHandlerTest.java:101`: a three-case loop does not name the failing row.
- **F29 nit** `…/handlers/CompositeHandler.java:381`: `onGetPolyNullLocations` repeats validation and handles a case no handler in the repository produces.
- **F30 nit** `…/generics/PolyNullInference.java:112`: `createContext` has a constant parameter, an unreachable check and an unneeded map.
- **F31 nit** `…/LibraryModels.java:381`: the public `Receiver` position is rejected everywhere.
- **F32 nit** `…/generics/PolyNullInference.java:30`: "method-type overlay" is a coined term.
- **F36 nit** `…/generics/GenericsChecks.java:3444`: a call used as a ternary condition reports an inference failure instead of the unboxing error.

## Files

The ledger has each finding's evidence, reproducer, proposed fix and acceptance check. Nothing was published, and your checkout is unchanged. The temporary clone and worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.YInZfoXGgm/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.YInZfoXGgm/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/review.json`
