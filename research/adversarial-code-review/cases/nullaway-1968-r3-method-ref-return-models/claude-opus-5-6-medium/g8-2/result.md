# Review: Apply conditional library return models to method references

Result: REQUEST_CHANGES (4 major, 11 minor, 5 nit)
Revision: `5ba2b547cecb789fbd8371e37205edfdbba9fa03...2ad2feed93c5e583a46690ed3ca775cd94ee6056`
Not checked: whether the tests kill the mutants of the changed lines, as commit b6bb320 says ("all 15 mutants were killed"). `:nullaway:pitestDiff` could not start offline because `org.pitest:pitest-command-line:1.30.0` is not cached. Nine conditions were mutated by hand instead.

At the head, `:nullaway:test` passes (1178 tests, 0 failures, 21 skipped), and so does `:nullaway:buildWithNullAway`. Diff coverage is 153 of 156 lines and 96 of 102 branches. All the major findings were reproduced by running code at both the base and the head.

## Main problems

1. **Two places decide whether a functional interface can pass null, and their results are merged (major).** The library-model hook and the `getOrDefault` refinement each work out a parameter's nullness, and neither consults the library models that the override check applies. `merge` then lets a non-null result from one override a nullable result from the other. Findings F2, F5, F6, F22; F2 carries the shared fix.

## Findings

Paths are under `nullaway/src/main/java/com/uber/nullaway/`, or under `nullaway/src/test/java/com/uber/nullaway/` for tests.

- **F1 major** `generics/GenericsUtils.java:533`: In JSpecify mode, `String.class::cast` is still inferred to return `@Nullable` when the same call infers the function's input type. Examples are `app(value, String.class::cast)` and `Comparator.comparing(String.class::cast)`. The input is non-null and the equivalent lambda is accepted. The base fails too, but the commit message claims to match the lambda.
- **F2 major** `handlers/LibraryModelsHandler.java:257`: The return hint ignores library models of the functional interface's parameter.
  - Outside JSpecify mode, `Lists.transform(list, String.class::cast)` is a new false positive.
  - In JSpecify mode, a parameter that a model makes nullable now counts as non-null, which drops a correct diagnostic.
- **F3 major** `generics/GenericsChecks.java:3943`: A type variable with an intersection bound whose components are all `@Nullable` is treated as non-null. `String.class::cast` and `map::getOrDefault` are then accepted where they can return null. The base reported them.
- **F20 major** `NullAway.java:1392`: In JSpecify mode, a returned `String.class::cast` for `Function<? extends @Nullable Object, String>` is no longer reported, although it is when assigned or passed as an argument. With wildcard handling on, a null can reach a dereference unreported.
- **F4 minor** (commit messages): No commit message says that the default (non-JSpecify) mode now rejects method references it used to accept. An example is `String.class::cast` for an interface with a `@Nullable` parameter and a non-null return.
- **F5 minor, pre-existing** `generics/GenericsChecks.java:1908`: In the default mode, `map::getOrDefault` with a `@Nullable` default is accepted, while `String.class::cast`, `Objects::toString`, and the equivalent lambda are reported.
- **F6 minor** `generics/GenericsChecks.java:1941`: The nullness of a functional interface parameter, and the rule that combines several of them, is computed twice.
- **F7 minor** `NullAway.java:1392`: The change adds a fourth copy to `NullAway.java` of the lookup "inferred type of the method reference, otherwise javac's type".
- **F8 minor** `LibraryModels.java:112`: The Javadoc of `nullImpliesNullParameters` says the model applies to method references, but omits the exceptions: varargs, raw-target, and constructor references.
- **F9 minor** `generics/GenericsChecks.java:3925`: The Javadoc of `getTypeNullnessHint` says wildcards use their effective upper bound. With wildcard handling disabled, the method returns `FORCE_NONNULL` for an uncaptured wildcard, whatever its bound.
- **F10 minor** `ResolvedMethodReference.java:8`: The Javadoc credits the ground target type with nullness that comes from the qualifier expression, and does not say when `qualifierType` is null.
- **F11 minor** `handlers/LibraryModelsHandler.java:225`: The Javadoc of `onMethodReferenceReturnNullnessHint` applies the exception for nullable-bounded type variables to every mode. Outside JSpecify mode, such a parameter counts as non-null.
- **F12 minor** `handlers/LibraryModelsHandler.java:251`: No test covers a `nullImpliesNullParameters` model with more than one parameter index, so the loop that combines them can be wrong unnoticed.
- **F13 minor** `generics/GenericsUtils.java:54`: The raw-`Map` guard in `getMapValueType` is excluded from coverage, although a class that extends a raw `Map` reaches it. NullAway crashes without the guard.
- **F14 minor** `ResolvedMethodReference.java:12`: No code reads the `functionalInterfaceMethod` component; remove it.
- **F22 minor** `generics/GenericsChecks.java:1908`: `map::getOrDefault` on a map with nullable values is accepted when a custom library model also describes `getOrDefault` of that map type.
- **F23 minor, pre-existing** `generics/GenericsChecks.java:3969`: `getTypeNullnessForRead` looks past an explicit `@NonNull` on a type variable under a wildcard, so map values of type `? extends @NonNull V` count as nullable.
- **F15 nit** `generics/GenericsChecks.java:1965`: The `targetType` parameter is described as coming "from javac attribution", but the caller passes the type NullAway computes with `groundTargetType`.
- **F16 nit, medium confidence** `generics/GenericsChecks.java:3933`: "Unresolved type variables" does not say which type variables produce `UNKNOWN`.
- **F17 nit** `generics/MethodReferenceResolutionTests.java:77` (test): `HintExclusionChecker` throws at the first wrong hook call, so one broken exclusion hides the others.
- **F18 nit** `jspecify/MapNullableValuesTests.java:57` (test): `checkGetOrDefaultWildcardValues` chooses the expected diagnostics with a condition, so neither test shows what it expects.
- **F19 nit** `jspecify/GenericMethodLambdaOrMethodRefArgTests.java:951` (test): `classCastMethodRefWithNonNullArgument` names only one of its cases. It also tests nullable arguments, unbound references, and lambdas.

F5 and F23 are older than this change, but the code it edits already reaches them. The author can fix them here or file separate issues.

## Older than this change

- **F21 major, pre-existing** `handlers/contract/ContractHandler.java:200`: A `@Contract("!null -> !null")` method reference is accepted for a type variable that can be null, and rejected for Guava's `Function`, whose parameter is modeled as non-null. Follow-up issue: not filed.

This was a review of a local range, so there is no tracker to file F21 in.

## Needed to complete the review

- Does #1808 name cases beyond those in the commit messages and tests? Its text was not available offline. If it does, "Fixes #1808" may claim more than the change delivers, which bears most on F1.

The ledger has the evidence, reproducers, proposed fixes, and acceptance checks for each finding. Nothing was published, your checkout is unchanged, and the review's worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.EZfdU25j8w/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/review.json`
- `/var/tmp/eval-247/tmp/tmp.EZfdU25j8w/cache/adversarial-code-review/local-repo-2ad2feed/round-1-2ad2feed/ledger.md`
