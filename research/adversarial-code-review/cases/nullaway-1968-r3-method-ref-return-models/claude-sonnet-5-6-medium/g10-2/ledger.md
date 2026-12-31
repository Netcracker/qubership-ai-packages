# Review ledger: Apply conditional library return models to method references

 · revision 2ad2feed93c5e583a46690ed3ca775cd94ee6056

Result: REQUEST_CHANGES (4 major, 8 minor, 5 nit)
Axes run: intent-scope (group-2, profile medium), problem-fit (group-2, profile medium), correctness (single, profile medium; not read: 0 of 445 lines, scanned only: 0, shards/unread.md), compatibility (single, profile medium), result-fidelity (group-2, profile medium), telemetry (group-2, profile medium; not read: 445 of 445 lines by unread.py because the coverage entry names a directory (the reviewer reports scanning all of it), not in the read-gap pass, shards/unread.md), performance (group-2, profile medium; not read: 85 of 445 lines (19%), scanned only: 0, under the 200-line minimum of profile medium, shards/unread.md), architecture (group-1, profile medium), simplicity (group-2, profile medium; not read: 445 of 445 lines by unread.py because the coverage entry names a directory (the reviewer reports reading all added ranges), not in the read-gap pass, shards/unread.md), least-surprise (group-2, profile medium), change-reach (group-1, profile medium), tests (single, profile medium; not read: 0 of 1394 lines, shards/unread.md), comments (group-1, profile medium), vocabulary (group-2, profile medium), naive-reader (group-1, profile medium), docs-pages (group-2, profile medium), change-description (group-1, profile medium), measurements (diff coverage 153/156 lines, 96/102 branches; diff mutation 54/61 killed with PIT 1.30.2 (pinned 1.30.0 not cached); buildWithNullAway passed), family-sweep (method-reference result nullness (fam1) swept, root cause F16); skipped: concurrency-lifecycle (no thread, lock, shared state or resource ownership changed), security (no trust boundary, input handling, secret or dependency changed), reliability (no timeout, retry, limit, replaced mechanism or resume promise changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: none

## Class C1: Each site that decides a method reference's result works out the input nullness itself

Root cause: The nullness of the inputs a functional interface method supplies to a method reference is not computed in one place, so each rule that reads it (library models, `getOrDefault`, the mode gate, inference) decides it differently (F16).

### F1 major: A modeled or `getOrDefault` method reference still produces a false `@Nullable` result when its input type is a type variable inferred in the same call and that variable has a `@Nullable` upper bound. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3943-3948` · Confidence: high

- Problem: While `T` is being inferred, the functional-interface parameter type is `T` itself, so the hint is `UNKNOWN` even where the arguments make `T` non-null. The declared or modeled `@Nullable` return of `cast`, `orElse` or `getOrDefault` then makes the result variable nullable, and NullAway reports a dereference of a value that cannot be null. The equivalent lambda is accepted, although the commit message promises to match it.
- Evidence:
  - fact: `GenericsChecks.getTypeNullnessHint` returns `UNKNOWN` for any `Type.TypeVar` without `@NonNull` whose upper bound is nullable, whether or not that variable is being inferred.
  - fact: In JSpecify mode at 2ad2feed, `map(l, String.class::cast).get(0).hashCode()`, `apply("x", String.class::cast).hashCode()` and `apply("x", o::orElse).hashCode()` are reported; `map(l, x -> String.class.cast(x)).get(0).hashCode()` is not. All three reference cases are also reported at 5ba2b547.
  - fact: `Test.<String, String>apply("x", String.class::cast).hashCode()` is accepted at 2ad2feed and reported at 5ba2b547, so only the inferred form is left out.
  - fact: Commit 6a501ec: "This allows stream pipelines such as input.map(String.class::cast) to preserve non-null element types when the input elements are non-null, matching the equivalent lambda."
  - fact: In JSpecify mode at 2ad2feed, with `A`, `B`, `R extends @Nullable Object`, `app2("o", "d", m::getOrDefault).hashCode()` on a `Map<String, String>` is reported (also at 5ba2b547) and `app2("o", "d", (k, d) -> m.getOrDefault(k, d)).hashCode()` is not. With explicit type arguments the reference is reported at 5ba2b547 and accepted at 2ad2feed. The default input's hint comes from `getTypeNullnessHint` (`GenericsChecks.java:1945`).
- Reproducer:

  ```java
  static <T extends @Nullable Object, R extends @Nullable Object> List<R> map(
      List<T> t, Function<? super T, ? extends R> f) { ... }

  void test(List<String> l) {
    // current: dereferenced expression ... is @Nullable; expected: no diagnostic
    map(l, String.class::cast).get(0).hashCode();
    // no diagnostic today
    map(l, x -> String.class.cast(x)).get(0).hashCode();
  }
  ```

- Proposed solution: The fix belongs with F16: an input type that is still being inferred has to make the result's nullness follow the solved nullness of that variable. If F16 is deferred, narrow the commit messages and the `LibraryModels.nullImpliesNullParameters` doc comment to say that a `LibraryModels` or `getOrDefault` reference whose input type is inferred in the same call is not refined, and track that case in a new issue.
- Retest: Either, in JSpecify mode with type variables `extends @Nullable Object`, `map(List<String>, String.class::cast).get(0).hashCode()`, `apply("x", optionalOfString::orElse).hashCode()` and `app2("o", "d", m::getOrDefault).hashCode()` give no diagnostic while the same calls with a `@Nullable String` input are still reported; or the commit message and the `LibraryModels` doc comment say that such references are not refined when the input type is inferred in the same call, `getOrDefault` included, and an issue tracks it.

### F2 major, pre-existing: Outside JSpecify mode, `map::getOrDefault` with a `@Nullable` default is accepted where a non-null result is required, while the direct call and the lambda are reported. (correctness, least-surprise, architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: A null default flows out through a non-null return with no diagnostic. The call-site rule applies in both modes, and so do the library-model refinements this change adds for method references.
- Evidence:
  - fact: `GenericsChecks.java:1908`: `if (config.isJSpecifyMode() && NullabilityUtil.isMapMethod(referencedMethod, state, "getOrDefault", 2))`.
  - fact: `AccessPathNullnessPropagation` applies its `getOrDefault` rule with no mode guard; its comment says "Outside JSpecify mode map values are assumed non-null, so only the default matters."
  - fact: Without JSpecify mode, `(k, d) -> m.getOrDefault(k, d)` is reported and `m::getOrDefault` and `Map::getOrDefault` are not, at both 5ba2b547 and 2ad2feed.
  - fact: Running the rule in both modes, using only the parameter's declaration annotation outside JSpecify mode, makes both references reported.
- Reproducer:

  ```java
  // without JSpecify mode
  interface F { String get(String k, @Nullable String d); }
  F lambda(Map<String, String> m) { return (k, d) -> m.getOrDefault(k, d); } // reported
  F ref(Map<String, String> m) { return m::getOrDefault; } // current: accepted; expected: reported
  ```

- Proposed solution: Fixed by the shared input computation of F16, run in both modes; outside JSpecify mode map values stay assumed non-null (an unavailable value type must not turn the result `UNKNOWN`). If F16 is deferred, this is deferred with it. References that pass today with a `@Nullable` default will start to be reported.
- Retest: Outside JSpecify mode, `m::getOrDefault` and `Map::getOrDefault` assigned to a functional interface with a `@Nullable` default parameter and a non-null return are both reported.
- Disposition: extend_scope
- Follow-up: not filed

### F16 major: Several sites that decide whether a method reference's result can be null work out the nullness of the functional interface's inputs on their own and get it wrong. (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1847-1851` · Confidence: high

- Problem: The library-model hint, the `getOrDefault` hint, and the contract handler each read declaration annotations and types themselves, and none sees what the parameter check learns from handlers. Mode gating and unresolved type variables are also decided per site, so a fix to one path leaves the others.
- Evidence:
  - fact: Model-declared `@Nullable` functional interface parameters are ignored at `LibraryModelsHandler.java:257`, `GenericsChecks.java:1943`, and `ContractHandler.java:206`; in each case the reference is accepted and the lambda reported (run at 2ad2feed).
  - fact: The `getOrDefault` hint runs only in JSpecify mode (`GenericsChecks.java:1908`), and an input type variable still being inferred gives `UNKNOWN` (`GenericsChecks.java:3936`).
  - fact: `StreamNullabilityPropagator.java:576` marks a reference non-null from a fact about another object.
- Reproducer:

  ```java
  // library models: explicitlyNullableParameters = {ModeledFn.get(String): 0, ModeledGod.get(String,String): 1}
  ModeledFn a() { return String.class::cast; }                   // current: accepted; expected: reported
  ModeledGod b(Map<String, String> m) { return m::getOrDefault; } // current: accepted; expected: reported
  ```

- Proposed solution: Have `GenericsChecks.resolveMemberReference` compute, once, the nullness of every input the functional interface method supplies (nullable, non-null, or unresolved) from the declaration annotation, `handler.onOverrideMethodInvocationParametersNullability` on that method, and, in JSpecify mode, the substituted type, and carry it on `ResolvedMethodReference`. The library-model hook, the `getOrDefault` rule, and the contract handler read it instead of recomputing it. The `getOrDefault` rule then runs in both modes, treating map values as non-null outside JSpecify mode.
  
  Computing the inputs once does not settle an input whose type variable is still being inferred: there the result's nullness has to follow the variable's solved nullness, which `processMethodRefTypeRelations` would have to express to the solver. The contract and stream handler defects are older than this change and can go to a follow-up; the stream handler needs its own check that the filter's fact is rooted at the filter's parameter.
  
  Sites, under `nullaway/src/main/java/com/uber/nullaway/`:
  - `generics/GenericsChecks.java:1847` `resolveMemberReference` (mode gate and combination)
  - `generics/GenericsChecks.java:1934` `getMapGetOrDefaultReturnNullnessHint`
  - `generics/GenericsChecks.java:3676` `getMapValueNullnessHint`
  - `generics/GenericsChecks.java:3936` `getTypeNullnessHint`
  - `generics/GenericsUtils.java:499` `processMethodRefTypeRelations` (applies the hint during inference)
  - `handlers/LibraryModelsHandler.java:236` `onMethodReferenceReturnNullnessHint`
  - `handlers/CompositeHandler.java:109` hint merge
  - `NullAway.java:1384` `getOverridingMethodReturnNullness`
  - `NullAway.java:1326` `checkOverriding` (combines it with computed nullness)
  - `handlers/contract/ContractHandler.java:139` `onMatchMethodReference`
  - `handlers/StreamNullabilityPropagator.java:552` `onMatchMethodReference`
- Retest: With a model making a functional interface parameter nullable, a modeled reference and `getOrDefault` give the same diagnostic as the equivalent lambda, in JSpecify mode; a contract reference does too, or an issue tracks it.

### F17 major: A modeled method reference is accepted even when a library model makes the functional interface parameter that feeds it `@Nullable`. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:257-260` · Confidence: high

- Problem: This needs a custom `LibraryModels` provider that lists a functional interface parameter in `explicitlyNullableParameters`. The hint then returns `FORCE_NONNULL` and a null result passes a non-null return. The equivalent lambda is reported. Before this change, `String.class::cast`, `o::orElse` and `Objects::toString` were reported in JSpecify mode, and `o::orElse` outside it too.
- Evidence:
  - fact: `LibraryModelsHandler.java:257-258` checks `Nullness.paramHasNullableAnnotation(functionalInterfaceMethod, ...)` only. `NullAway.checkParamOverriding` and lambda checking take the same parameter's nullness from `handler.onOverrideMethodInvocationParametersNullability`, which applies `explicitlyNullableParameters`.
  - fact: Run as a `CompilationTestHelper` test with `TestLibraryModels.explicitlyNullableParameters()` extended by a model marking parameter 0 of `ModeledFn.get(String)`: at 2ad2feed `String.class::cast` and `o::orElse` are accepted and `x -> String.class.cast(x)` and `x -> o.orElse(x)` are reported. At 5ba2b547, JSpecify mode reports both references; without JSpecify mode it reports `o::orElse`.
- Reproducer:

  ```java
  // library model: explicitlyNullableParameters = {ModeledFn.get(java.lang.String): 0}
  @NullMarked interface ModeledFn { String get(String s); }

  ModeledFn lam() { return x -> String.class.cast(x); } // reported
  ModeledFn ref() { return String.class::cast; }        // current: accepted; expected: reported
  ```

- Proposed solution: Covered by the shared input computation of F16. If F16 is deferred, the change has to drop the `FORCE_NONNULL` answer that depends on these inputs, since this is a new false negative.
- Retest: With a model making `ModeledFn.get`'s parameter nullable, `String.class::cast` and `optionalOfString::orElse` assigned to `ModeledFn` are reported, with and without JSpecify mode. Neighbor: the same for `Objects::toString` against a two-parameter interface whose second parameter is modeled nullable.

### F18 major: `map::getOrDefault` is accepted even when a library model makes the functional interface's default parameter `@Nullable`. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1942-1950` · Confidence: high

- Problem: This needs a custom `LibraryModels` provider that lists the functional interface's default parameter in `explicitlyNullableParameters`, in JSpecify mode. The default hint returns `FORCE_NONNULL` and a null default flows out of a non-null return. The lambda is reported, and the reference was reported before this change.
- Evidence:
  - fact: `GenericsChecks.java:1942-1950` uses `Nullness.paramHasNullableAnnotation` and `getTypeNullnessHint`; neither consults `handler.onOverrideMethodInvocationParametersNullability` for the functional interface method.
  - fact: Run as a `CompilationTestHelper` test with `TestLibraryModels.explicitlyNullableParameters()` extended by a model marking parameter 1 of `ModeledGod.get(String,String)`: in JSpecify mode `m::getOrDefault` on a `Map<String,String>` is accepted at 2ad2feed and reported at 5ba2b547; `(k, d) -> m.getOrDefault(k, d)` is reported at both.
  - fact: The unbound `Map::getOrDefault` against a three-parameter interface with parameter 2 modeled nullable is likewise reported at 5ba2b547 and accepted at 2ad2feed, in JSpecify mode.
- Reproducer:

  ```java
  // library model: explicitlyNullableParameters = {ModeledGod.get(java.lang.String,java.lang.String): 1}
  @NullMarked interface ModeledGod { String get(String k, String d); }

  ModeledGod lam(Map<String,String> m) { return (k, d) -> m.getOrDefault(k, d); } // reported
  ModeledGod ref(Map<String,String> m) { return m::getOrDefault; } // current: accepted; expected: reported
  ```

- Proposed solution: Covered by the shared input computation of F16. If F16 is deferred, the change has to drop the `FORCE_NONNULL` answer of the `getOrDefault` rule, since this is a new false negative.
- Retest: In JSpecify mode, `m::getOrDefault` assigned to an interface whose default parameter is modeled nullable is reported. Neighbor: the unbound `Map::getOrDefault` against a three-parameter interface whose third parameter is modeled nullable.

### F11 nit: The rule that combines parameter nullness into a return hint is written twice, in `getMapGetOrDefaultReturnNullnessHint` and in `LibraryModelsHandler`. (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1942-1957` · Confidence: high

- Problem: Both read a functional-interface parameter (declaration `@Nullable`, else `getTypeNullnessHint`) and then combine with the same precedence: any nullable gives nullable, else any unknown gives unknown, else non-null. A change to one has to be repeated in the other.
- Evidence:
  - fact: `getMapGetOrDefaultReturnNullnessHint` and `LibraryModelsHandler.onMethodReferenceReturnNullnessHint` repeat the `paramHasNullableAnnotation` then `getTypeNullnessHint` sequence and the any-nullable, else any-unknown, else non-null combination. Only the handler skips the type check outside JSpecify mode.
- Proposed solution: The shared input computation of F16 removes this copy; if F16 is deferred, defer this with it.
- Retest: The declaration-annotation and type-hint sequence and the three-way combination exist in one place each.

## Findings without a class

### F3 minor: The commit message that stands as the description does not say that some method references which passed before are now reported, or that `map::getOrDefault` false positives are removed. (change-description)

no line · Confidence: high

- Problem: Its "Nullable input types continue to produce nullable results" reads as no change, but a user upgrading with NullAway at error severity can get a new build failure that nothing announces.
- Evidence:
  - fact: Outside JSpecify mode, `return String.class::cast;` into `interface NP { String apply(@Nullable Object value); }` is not reported at 5ba2b547 and is reported at 2ad2feed.
  - fact: In JSpecify mode, `return m::getOrDefault;` as a `BiFunction<String, String, String>` over a `Map<String, String>` is reported at 5ba2b547 and not at 2ad2feed; commit 6a501ec does not mention `getOrDefault`.
- Reproducer:

  ```java
  // not JSpecify mode
  interface NP { String apply(@Nullable Object value); }
  NP cast() { return String.class::cast; } // base: no report; head: referenced method returns @Nullable
  ```

- Proposed solution: In the squash description, state both outcomes: method references whose determining parameter is `@Nullable` are now reported, outside JSpecify mode too; and in JSpecify mode, `Map.getOrDefault` references with non-null values and default are no longer reported.
- Retest: The description names both the new reports on method references, including outside JSpecify mode, and the removed `getOrDefault` reference reports.

### F4 minor: The return diagnostic for a modeled method reference does not say that a `@Nullable` argument is what makes the result nullable. (telemetry)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1406-1407` · Confidence: medium

- Problem: The result nullness of `Optional::orElse`, `Objects::toString`, `String.class::cast` or `getOrDefault` references now depends on the functional-interface parameters, but the message only says `referenced method returns @Nullable`. The reader cannot tell that a non-null input resolves it.
- Evidence:
  - fact: For `o::orElse` against `interface G { String get(@Nullable String d); }`, 2ad2feed reports `referenced method returns @Nullable, but functional interface method com.uber.Test.G.get(@Nullable String) returns @NonNull`, the same text as 5ba2b547, where the result did not depend on the argument.
  - fact: The hint applied by `getOverridingMethodReturnNullness` does not reach the message built in `NullAway.java`.
- Reproducer:

  ```java
  interface G { String get(@Nullable String d); }
  G g(Optional<String> o) {
    return o::orElse; // message names neither the argument nor the fix
  }
  ```

- Proposed solution: Where the nullable result comes from a `@Nullable` input, name it, for example for `o::orElse`: `referenced method returns @Nullable, but functional interface method com.uber.Test.G.get(@Nullable String) returns @NonNull (java.util.Optional.orElse can return null here because it receives a @Nullable argument)`.
- Retest: The diagnostic for `o::orElse` against a `@Nullable` parameter, and for `m::getOrDefault` with a `@Nullable` default or `@Nullable` map values, names that input as the cause.

### F5 minor: The public `ResolvedMethodReference` record does not say what its components mean or when `qualifierType` is null. (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:8-18` · Confidence: high

- Problem: A reader of this type alone cannot tell that `qualifierType` is always null outside JSpecify mode and for static referenced methods, what `isUnbound` changes about parameter alignment, or that `returnNullnessHint` is `UNKNOWN` for varargs references.
- Evidence:
  - fact: `ResolvedMethodReference.java:8-11` reads in full: "Resolved method-reference types and return-nullness hint. In JSpecify mode the types preserve nullness from the ground target type; otherwise the method types are the declared types."
  - fact: `GenericsChecks.resolveMemberReference` sets `qualifierType` only under `config.isJSpecifyMode() && !referencedMethod.isStatic()`, and computes the hint only when neither method is varargs.
- Proposed solution: Document each component with `@param`, including the cases in which `qualifierType` is null and `returnNullnessHint` is `UNKNOWN`.
- Retest: The record's doc comment states, for each component, what it holds, and says that `qualifierType` is null outside JSpecify mode and for static referenced methods.

### F6 minor: "Otherwise, parameters are treated as non-null, except that a type variable..." reads as if the type-variable exception also applied outside JSpecify mode; it does not. (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:225-229` · Confidence: high

- Problem: "Otherwise" follows a sentence about JSpecify mode, so it reads as "outside JSpecify mode". There the loop skips all type inspection and returns `FORCE_NONNULL` even for a type variable with a nullable upper bound.
- Evidence:
  - fact: `LibraryModelsHandler.java` loop: `if (!config.isJSpecifyMode()) { continue; }` comes before the call to `GenericsChecks.getTypeNullnessHint`, the only place that yields `UNKNOWN` for a type variable.
- Suggestion:

  ```java
     * <p>A determining parameter with a declaration-level {@code @Nullable} annotation produces
     * {@code HINT_NULLABLE}. Outside JSpecify mode, every other parameter is treated as non-null. In
     * JSpecify mode, a nullable substituted parameter type also produces {@code HINT_NULLABLE}, using
     * effective upper bounds for wildcards and captured wildcards when wildcard support is enabled. A
     * type variable with a nullable upper bound leaves its nullness unresolved unless its use is
     * explicitly {@code @NonNull}; other parameter types are treated as non-null.
  ```

- Retest: The comment says, without relying on "Otherwise", that outside JSpecify mode only declaration annotations on the functional interface parameters are consulted.

### F7 minor: `getTypeNullnessHint` says wildcards use their effective upper bound, but that happens only when wildcard handling is enabled, which is not the default. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3925-3927` · Confidence: high

- Problem: With wildcard handling off the upper bound is not consulted and the method can return `FORCE_NONNULL`. The method is now public and has a caller in another package.
- Evidence:
  - fact: `getTypeNullnessForRead` guards its only use of `effectiveWildcardUpperBound` with `config.handleWildcardGenerics() && GenericsUtils.asWildcard(type) != null`.
  - fact: `ErrorProneCLIFlagsConfig`: `HandleWildcardGenerics` defaults to `jspecifyExperimental`.
- Suggestion:

  ```java
     * Determines whether a substituted input type guarantees a non-null value. When wildcard support
     * is enabled, wildcards and captured wildcards use the nullness of their effective upper bound.
     * An unsubstituted type variable with a nullable upper bound leaves its nullness unresolved unless
     * its use is explicitly non-null.
  ```

- Retest: The doc comment states that the upper-bound rule applies only with wildcard handling enabled.

### F8 minor: The `nullImpliesNullParameters` contract says the model applies to method references without saying that raw targets and varargs references are excluded. (comments)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:112-116` · Confidence: high

- Problem: This is the public contract library-model authors read. A reference with a raw functional interface type, or with a varargs referenced or interface method, gets no refinement and can still be reported with non-null arguments or go unreported with nullable ones.
- Evidence:
  - fact: `GenericsChecks.resolveMemberReference` returns null for `targetType.isRaw()` and skips the hint when `referencedMethod.isVarArgs() || functionalInterfaceMethod.isVarArgs()`.
  - fact: `GenericMethodLambdaOrMethodRefArgTests.classCastMethodRefWithRawTarget` and `classCastMethodRefWithVarargsFunctionalInterface` expect the unrefined report.
- Proposed solution: Name the excluded reference forms here or link `Handler#onMethodReferenceReturnNullnessHint`, which lists them.
- Retest: The `LibraryModels` doc comment states or links the excluded method-reference forms.

### F9 minor: No test covers a method reference to a model with two or more determining parameters, so returning FORCE_NONNULL after checking only the first one passes the whole suite. (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:251-272` · Confidence: high

- Problem: The changed Javadoc of `nullImpliesNullParameters` promises a non-null return only when all listed arguments are non-null. A regression there would silently treat a custom model's reference as non-null although a later listed argument is nullable.
- Evidence:
  - fact: Every built-in NULL_IMPLIES_NULL_PARAMETERS entry lists one index (`LibraryModelsHandler.java`: `Class.cast` 0, `Optional.orElse` 0, `Closer.register` 0, `Objects.toString` 1), and `TestLibraryModels.nullImpliesNullParameters()` returns an empty multimap.
  - fact: With a `return` of the final hint added at the end of the loop body in `onMethodReferenceReturnNullnessHint`, so that only the first index is checked, all 1178 tests of `./gradlew :nullaway:test --rerun` still pass.
- Reproducer:

  ```java
  // model: nullImpliesNull parameters 0 and 1 of static Object pick(Object a, Object b)
  // expected: diagnostic (second determining argument is nullable)
  BiFunction<Object, @Nullable Object, Object> f = Models::pick;
  // expected: no diagnostic
  BiFunction<Object, Object, Object> g = Models::pick;
  ```

- Proposed solution: Add a test model that lists two parameters (in `test-library-models`), and reference that method with a functional interface whose first determining parameter is non-null and whose second is nullable, expecting the return diagnostic, beside one where both are non-null.
- Retest: A test with a two-index model passes at the head and fails when the hint is decided from the first index alone.

### F10 minor: The `diff-coverage: ignore` marker calls the `return null` in `getMapValueType` invalid, but a direct `getOrDefault` call on a raw `Map` subclass reaches it and no test does. (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:54-56` · Confidence: high

- Problem: The branch is reachable from valid Java and decides the result for raw receivers, so a change to it (or to the null handling of its caller) would go unnoticed.
- Evidence:
  - fact: With the `return null` replaced by a throw, compiling `m.getOrDefault("k", "f").hashCode();` on a `RawSub m` (`static class RawSub extends HashMap {}`) in JSpecify mode throws it from `getMapValueType`, with `mapType` = `java.util.Map`.
  - fact: The coverage report lists line 56 as not executed, and the PIT mutant on line 55 (`mapType.getTypeArguments().size() != 2` replaced with false) survived.
- Reproducer:

  ```java
  static class RawSub extends HashMap {}
  void read(RawSub m) {
    m.getOrDefault("k", "f").hashCode(); // no diagnostic expected; no test today
  }
  ```

- Proposed solution: Add a raw-subclass receiver case (direct read, and `m::getOrDefault`) and drop the marker.
- Retest: A test with a raw `Map` subclass receiver executes the raw-type return of `getMapValueType`.

### F12 nit: `getOverridingMethodReturnNullness` adds another copy of the inferred-or-javac functional-interface type lookup in `NullAway`; extract a helper. (simplicity)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1392-1396` · Confidence: high

- Evidence:
  - fact: The `getInferredPolyExpressionType(...)` then `ASTHelpers.getType(...)` fallback appears at `NullAway.java:853`, `1333`, `1393` and `1438`; 5ba2b547 has three of them.
- Retest: The fallback from the inferred type to javac's type for method references and lambdas appears once in `NullAway`.

### F13 nit: No caller reads the `functionalInterfaceMethod` component of `ResolvedMethodReference`; remove it. (simplicity)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:15` · Confidence: high

- Evidence:
  - fact: A search of `nullaway/src/main` for `ResolvedMethodReference` and `.functionalInterfaceMethod()` finds users of `methodType`, `qualifierType`, `functionalInterfaceMethodType`, `isUnbound`, and `returnNullnessHint` only.
- Retest: The record has no unread component.

### F14 nit: The fallback comment credits every skip to the shared resolver, but outside JSpecify mode this call site now skips it itself. (comments)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:875-876` · Confidence: high

- Problem: The resolver now handles non-JSpecify mode, so a maintainer could drop the `config.isJSpecifyMode()` guard or misread which cases reach the fallback.
- Evidence:
  - fact: `NullAway.java`: `if (config.isJSpecifyMode() && functionalInterfaceType != null)` guards the resolver call; the fallback comment names only "raw functional-interface targets and constructor references".
- Suggestion:

  ```java
          // Preserve the existing behavior for cases that do not use the shared resolver, such as
          // non-JSpecify mode, raw functional-interface targets, and constructor references.
  ```

- Retest: The comment lists non-JSpecify mode as a case that takes the fallback.

## Held until the code is settled

### F15 nit: The squash body would carry the "Add regression coverage" and "Validation" paragraphs, which repeat what the diff and CI show. (change-description)

no line · Confidence: high

- Problem: With squash merging these become permanent history; the `ClassTree` check with temporary tests also refers to something no reader can open.
- Evidence:
  - fact: Commit 6a501ec ends with "Add regression coverage for stream mapping..." and "Validation: GenericMethodLambdaOrMethodRefArgTests and :nullaway:buildWithNullAway pass. Also verified ... with temporary tests."
- Proposed solution: Drop both paragraphs from the squash description.
- Retest: The description has no list of added tests and no passing-run report.

## Older than this change

### F19 major, pre-existing: A `!null -> !null` method reference is accepted even when a library model makes the functional interface parameter that feeds it `@Nullable`. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:206-208` (outside the diff) · Confidence: high

- Problem: With a custom `LibraryModels` provider that makes a functional interface parameter `@Nullable`, `funcInterfaceParamIsNonNull` still answers true from the declaration annotation and type, the computed nullness becomes non-null, and the `@Nullable` return of the referenced method is not reported.
- Evidence:
  - fact: `ContractHandler.java:206-218` never consults `handler.onOverrideMethodInvocationParametersNullability` for `funcInterfaceMethod`.
  - fact: Run as a `CompilationTestHelper` test with `TestLibraryModels.explicitlyNullableParameters()` extended by a model marking parameter 0 of `ModeledFn.get(String)`: `Test::id`, with `@Contract("!null -> !null")`, is accepted and `x -> Test.id(x)` is reported, at 2ad2feed and at 5ba2b547.
  - fact: A two-argument `@Contract("!null, !null -> !null")` reference with only the second parameter modeled nullable is also accepted while the lambda is reported, in both modes, at 5ba2b547 and 2ad2feed.
- Reproducer:

  ```java
  // library model: explicitlyNullableParameters = {ModeledFn.get(java.lang.String): 0}
  @Contract("!null -> !null") static @Nullable String id(@Nullable String s) { return s; }
  ModeledFn lam() { return x -> Test.id(x); } // reported
  ModeledFn ref() { return Test::id; }        // current: accepted; expected: reported
  ```

- Proposed solution: Answer false where a handler makes that functional interface parameter nullable.
- Retest: `Test::id` assigned to an interface whose parameter is modeled nullable is reported, with and without JSpecify mode. Neighbor: a two-argument `!null, !null -> !null` reference where only the second parameter is modeled nullable.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: An unbound method reference after `filter` is treated as non-null when the filter checked a same-named getter on a different object or type. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/StreamNullabilityPropagator.java:576-597` (outside the diff) · Confidence: high

- Problem: The handler matches the filter's non-null facts to the referenced method by simple name only, whatever variable the fact is about, so a `map` that returns null is not reported. Shown outside JSpecify mode, with the stream library's package in `AnnotatedPackages`.
- Evidence:
  - fact: `StreamNullabilityPropagator.java:573-597` takes any access path with one element, compares only the element's simple name and parameter count, and calls `setComputedNullness(tree, Nullness.NONNULL)`; the path's root and the method's owner are not compared.
  - fact: Outside JSpecify mode with `AnnotatedPackages=com.uber,io.reactivex`, `s.filter(x -> other.getName() != null).map(Item::getName)` and the same with `o.getName()` of an unrelated class are accepted; `.map(y -> y.getName())` is reported. Same at 5ba2b547 and 2ad2feed.
- Reproducer:

  ```java
  void m(Observable<Item> s, Item other) {
    s.filter(x -> other.getName() != null).map(Item::getName);      // current: accepted; expected: reported
    s.filter(x -> other.getName() != null).map(y -> y.getName());   // reported
  }
  ```

- Proposed solution: Apply the filter's fact only when its access path is rooted at the filter's parameter and names the referenced method or one it overrides.
- Retest: Outside JSpecify mode, both shapes (another variable of the same type; a variable of an unrelated type with a same-named getter) are reported for `map(Item::getName)`, and `filter(x -> x.getName() != null).map(Item::getName)` stays accepted.
- Disposition: follow_up
- Follow-up: not filed
