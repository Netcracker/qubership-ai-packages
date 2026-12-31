# Review: PolyNull support for library models

Result: REQUEST_CHANGES (13 major, 23 minor, 9 nit)
Revision: `3b3a34b296c373f72aabcaa7380dd463631b42c3...e28cc72601f15d61b7e5cf364fc5a6ca7a30430d`

The commit messages give no overall description, so the title above is mine. Per the new Javadoc, the feature is active only in JSpecify mode with JDK models enabled. Several findings also need a custom library model.

Start with these:

- **Crashes:** two ordinary source patterns throw `StackOverflowError` in javac (F6, F42).
- **Lost errors:** dereferences that the base reports can go unreported (F1, F2).
- **Tests:** three central behaviors can be disabled without any new test failing (F8–F10).

The verification pass reran F1–F7 and they reproduced. It did not rerun the code removals behind F8–F10, which come from the tests reviewer. Nothing was checked against the Checker Framework `@PolyNull` or JSpecify specifications, as neither was available offline.

## Main problems

1. **Separate PolyNull inference ignores inference already in progress** (major). It can start from any type query, with no record of which calls are being inferred. F6, F7, F14, F42, F43; F43 carries the fix.
2. **No single place decides how a failed PolyNull inference is reported** (major). The joint and separate solver runs each decide whether, what and where to report. F4, F15, F16, F41; F41 carries the fix.
3. **A top-level `@PolyNull` parameter is made `@Nullable` for every use** (minor). The link to the return value exists only at invocations. F12, F13, F44, F45; F12 carries the fix.

## Findings

### Major

- **F1 major** `nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:104`: A PolyNull result on a wildcard receiver is never made `@Nullable`, so `Optional<? extends String>.orElseGet(() -> null).hashCode()` is no longer reported.
- **F2 major** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527`: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, `Optional.orElseGet` and `Map.computeIfAbsent` lose real dereference errors and gain false `returning @Nullable` errors.
- **F3 major** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924`: An inherited PolyNull model replaces the declared signature of a `@NullMarked` source override, so passing a `null`-returning lambda to a non-null `V` goes unreported.
- **F4 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3279`: With `WarnOnGenericInferenceFailure` off, a failed PolyNull inference on a generic method reports nothing, so a `@Nullable` value reaches a `@NonNull` target.
- **F5 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1630`: A generic PolyNull call's arguments are constrained twice. This rejects valid `null` arguments and `null`-returning lambdas, and makes nested calls take exponential time.
- **F6 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3599`: Reassigning a `var` local from `orElseGet` in a loop crashes javac with `StackOverflowError`.
- **F7 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3601`: A PolyNull call returning an enclosing lambda's inferred `@Nullable` parameter is inferred `@NonNull`. The dereference error disappears and a false lambda-return error replaces it.
- **F8 major** `nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:513`: The whole filter that removes a conflicting nested annotation from an inherited model can be deleted, and every new test still passes.
- **F9 major** `nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:332`: No test fails when PolyNull is ignored for calls with explicit method type arguments.
- **F10 major** `nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:359`: No test fails when joint generic and PolyNull inference is removed, including `genericMethodInfersTypeArgumentsAndPolyNullTogether`.
- **F41 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3692`: Failed inference is reported from two separate catch blocks, so the warning flag, message and blamed code depend on which solver run failed.
- **F42 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2616`: A PolyNull call in a conditional argument of a diamond constructor crashes javac with `StackOverflowError`.
- **F43 major** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3581`: Nothing central controls whether separate PolyNull inference may run during another inference or type query, and several places on that path get it wrong.

### Minor

- **F11 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3678`: A top-level PolyNull model on a varargs parameter crashes NullAway when a call passes two or more varargs.
- **F12 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182`: The hook that relaxes a top-level PolyNull parameter ignores the kind of use, so a pass-through override is rejected.
- **F13 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3519`: A method reference drops the link between a top-level PolyNull parameter and the return, so null goes in and the result is treated as non-null.
- **F14 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3612`: `separatelyInferredPolyNullness` caches results computed with provisional lambda parameter types.
- **F15 minor** `nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26`: The new `inference failure: polymorphic nullness ...` error names neither the method, the `@Nullable` source nor the `@NonNull` use, and replaces messages that did.
- **F16 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3616`: The `polymorphic nullness` error also appears, falsely, when the failure is in an unrelated type variable of a nested call.
- **F17 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1536`: A provider that models `orElseGet` or `computeIfAbsent` with PolyNull stops the build, even with that method in `IgnoreLibraryModelsFor`.
- **F18 minor, medium confidence, question** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527`: Should a third-party provider's PolyNull models require `JSpecifyJDKModels`, when its other models load without it?
- **F19 minor** `nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:148`: The Javadoc says explicit method type arguments seed the inference variables, but the code overwrites their nullness at modeled locations.
- **F20 minor** `nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:147`: "All input occurrences must infer the same nullness" is wrong for non-invariant inputs: mixed inputs are accepted and the result is `@Nullable`.
- **F21 minor** `nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:155`: The Javadocs do not say that a receiver location, a second provider for a method, or a top-level-only model throws.
- **F22 minor** `nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:142`: The `polyNullLocations()` Javadoc gives no example model, so a provider author cannot picture a location or type path.
- **F23 minor** `nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:141`: The rewritten `visitCapturedType` Javadoc drops why the backing wildcard must be updated.
- **F24 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924`: `OptimizedLibraryModels.polyNullLocations(...)` has no Javadoc, which the repository requires.
- **F25 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1122`: The commented-out `orElseGet` entry still cites issue 1616 as pending; delete it.
- **F26 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649`: Among result targets of standalone PolyNull calls, only field assignment is tested.
- **F27 minor, medium confidence** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4068`: No test fails when the new explicit-`@NonNull` check in `getTypeNullnessForRead` is removed.
- **F28 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1550`: No test checks that a skipped library model also disables its PolyNull locations.
- **F29 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1488`: No test covers which message is chosen when an ordinary type variable fails in a PolyNull call, or that a failure is reported once.
- **F30 minor** `nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:144`: No test covers a model with only a nested return location, or a type path ending at a wildcard or captured type.
- **F31 minor** (commit messages): Nothing states what the change does (`WIP`, `more`, `improve`); give the squash commit a title such as `Model PolyNull nullness for Optional.orElseGet and Map.computeIfAbsent`.
- **F32 minor** `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1556`: The build-time removal of fixed models in `CombinedLibraryModels` repeats the lookup-time filtering and can be deleted.
- **F44 minor** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1983`: A method reference passed to a generic method rejects the `null` that the same reference accepts when assigned directly.

### Nit

- **F33 nit** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1633`: Compile time grows exponentially with nested `orElseGet` calls, ending in `StackOverflowError` at 17 levels.
- **F34 nit** `nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:36`: The new Javadocs no longer say the original instance is returned when nothing changes, which callers rely on.
- **F35 nit** `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3267`: The comment "just return the method type at the call site" is stale.
- **F36 nit** `nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java:386`: `CompositeHandler` repeats provider validation for conflicts no handler can produce.
- **F37 nit** `nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:115`: `group` is always 0, and the `parameterIndex < 0` check cannot trigger.
- **F38 nit** `nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:101`: One test loops over three model shapes, and a failure does not say which was accepted.
- **F39 nit** `nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:60`: The test mostly asserts record accessors, and its name hides the negative-index check.
- **F40 nit** `nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:463`: One test checks three separate rules under one name.
- **F45 nit** `nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:200`: The `@Contract` method-reference check assumes the interface never passes `null`, despite the PolyNull relaxation.

---

Nothing was published, and your checkout is unchanged. I removed the review's temporary clone, worktrees and build cache. The ledger has each finding's evidence, reproducer where there is one, proposed fix and acceptance check.

- Ledger: `/var/tmp/eval-247/tmp/tmp.W9GeWxxBbC/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/ledger.md`
- Review data: `/var/tmp/eval-247/tmp/tmp.W9GeWxxBbC/cache/adversarial-code-review/local-repo-e28cc726/round-1-e28cc726/review.json`
