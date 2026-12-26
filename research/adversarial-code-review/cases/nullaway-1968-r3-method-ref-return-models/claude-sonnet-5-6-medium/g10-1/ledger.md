# Review ledger: Apply conditional library return models to method references

/var/tmp/eval-247/tmp/tmp.QKVeVRRSy9/repo · revision 2ad2feed93c5e583a46690ed3ca775cd94ee6056

Result: REQUEST_CHANGES (4 major, 8 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 1394 lines (0%), scanned only: 0, shards/unread.md; run a second time because the first checklist record was incomplete), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (diff coverage 153/156 lines, 96/102 branches; mutation 54 of 61 killed (cached PIT 1.30.2); 1178 tests, 0 failures, 21 skipped; buildWithNullAway passed), family-sweep (method-reference return nullness swept (13 sites), root-cause finding F15); skipped: security (the change crosses no trust boundary and adds no dependency or input from outside the compiled source), concurrency-lifecycle (no threads, shared state, or resource ownership changed), formats (no hand-written format changed), helm-charts (no chart), agent-instructions (no instruction file or decision record changed); failed: none

## Class C1: Method-reference return nullness is decided by several paths with different inputs

Root cause: No single place computes a method reference's return nullness from all its inputs, so each path misses some and combines the rest its own way; F15 gives that mechanism.

### F1 major: The `getOrDefault` refinement for method references applies to any two-parameter `getOrDefault` of a `Map` subtype and replaces its declared or modeled return (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: `isMapMethod` checks only the name, the parameter count, and that the owner is a `Map` subtype. The hint then replaces the method's return nullness: a nullable override, overload, or modeled method is accepted where the functional interface promises non-null, and a static method that never returns null is reported.
- Evidence:
  - fact: With the reproducer (JSpecify mode, `OnlyNullMarked=true`), 5ba2b547 reports `referenced method returns @Nullable, but functional interface method java.util.function.BiFunction.apply(String,String) returns @NonNull` on `return m::getOrDefault;`, and the same message for the unbound `Lossy::getOrDefault`. 2ad2feed reports neither. Both report an unrelated parameter warning on the override, caused by the reproducer's `Object k`.
  - fact: `NullAway.java:1406-1407`: `Handler.NullnessHint hint = resolvedReference.returnNullnessHint(); return hint.equals(Handler.NullnessHint.UNKNOWN) ? result : hint.toNullness();`
  - fact: A direct call `m.getOrDefault("k","v").hashCode()` on the same override is reported at neither revision (`AccessPathNullnessPropagation.java:1154-1163` overwrites the hint for every `getOrDefault`). The method-reference check did not share that gap before this change.
  - fact: `NullabilityUtil.java:546-555`: `isMapMethod` compares the simple name and the parameter count and tests that the owner is a subtype of `java.util.Map`; it tests neither overriding nor `static`.
  - fact: JSpecify mode with `JSpecifyExperimental=true`, `class Over extends HashMap<String,String> { @Nullable String getOrDefault(String k, Integer d) }`: `BiFunction<String,Integer,String> f = o::getOrDefault` is reported at 5ba2b547 and not at 2ad2feed.
  - fact: Same flags, `class Stat extends HashMap<String,String> { static String getOrDefault(int a, @Nullable Integer b) { return ""; } }`: `BiFunction<Integer,@Nullable Integer,String> f = Stat::getOrDefault` is not reported at 5ba2b547 and is reported at 2ad2feed as `referenced method returns @Nullable`.
  - fact: Same flags, an override `String getOrDefault(Object k, String d)` in a `HashMap<String,String>` subclass that a library model lists in `nullableReturns`: a reference to it is reported at 5ba2b547 and not at 2ad2feed.
- Reproducer:

  ```java
  @NullMarked class Test {
    static class Lossy extends HashMap<String, String> {
      @Override public @Nullable String getOrDefault(Object k, String d) { return null; }
    }
    BiFunction<String, String, String> ref(Lossy m) {
      // expected: referenced method returns @Nullable ... (reported at base)
      // actual at head: no diagnostic
      return m::getOrDefault;
    }

    static class Stat extends HashMap<String, String> {
      static String getOrDefault(int a, @Nullable Integer b) { return ""; }
    }
    BiFunction<Integer, @Nullable Integer, String> stat() {
      return Stat::getOrDefault; // expected: no diagnostic (none at base); head: reported
    }
  }
  ```

- Proposed solution: Fixed by F15, whose verdict applies the map rule only to instance methods that override `Map.getOrDefault` and keeps a declared or modeled `@Nullable` return. If F15 is deferred, take the `getOrDefault` refinement for method references (`GenericsChecks.java:1908-1918`) out of this change.
- Retest: In JSpecify mode, `m::getOrDefault` is reported for a `HashMap<String, String>` subclass whose override returns `@Nullable String`, and so are the unbound `Lossy::getOrDefault`, a `@Nullable` overload `getOrDefault(String, Integer)`, and an override that a library model lists in `nullableReturns`; a reference to a static `getOrDefault` that returns non-null is not reported.

### F2 major: The method-reference hint ignores library-model nullness on functional interface parameters, so a reference that receives null is accepted as returning non-null (architecture,simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:257-271` · Confidence: high

- Problem: The reference is accepted as non-null although it can receive null. The `getOrDefault` default-parameter hint has the same gap. The base revision reports both references in JSpecify mode, and the equivalent lambdas are still reported.
- Evidence:
  - fact: `LibraryModelsHandler.java:257-258` tests `Nullness.paramHasNullableAnnotation(functionalInterfaceMethod, functionalParameterIndex, config)` and `:264-269` the substituted type; `GenericsChecks.java:1942-1950` does the same for the `getOrDefault` default. Neither consults the library models.
  - fact: The override check computes these parameters' nullness with `handler.onOverrideMethodInvocationParametersNullability` (`NullAway.java:936-941`), which applies library models.
  - fact: Run in JSpecify mode with the model added to the test library models: at 2ad2feed `ref()` gets no diagnostic and `lambda()` gets `returning @Nullable expression from method with @NonNull return type`; at 5ba2b547 both are reported.
  - fact: Same run with a model on parameter 1 of `interface ModeledDefault { String apply(String key, String def); }`: `return m::getOrDefault;` (`Map<String,String> m`) is reported at 5ba2b547 and not at 2ad2feed, while `(k, d) -> m.getOrDefault(k, d)` is reported at both.
  - fact: Both hints also repeat the rule that combines the inputs (nullable, then unknown, then non-null): `GenericsChecks.java:1951-1957`, `LibraryModelsHandler.java:259-272`.
- Reproducer:

  ```java
  // Library model: explicitlyNullableParameters = {com.uber.Probe.Modeled#apply(java.lang.Object): 0}
  class Probe {
    interface Modeled { String apply(Object o); }
    Modeled ref() { return String.class::cast; }              // head: no diagnostic; expected: error
    Modeled lambda() { return o -> String.class.cast(o); }    // head: error
  }
  ```

- Proposed solution: Fixed by F15, which computes the functional interface method's parameter nullness once, with handler and library-model overrides, for every reader. If F15 is deferred, this change must not force a non-null result where a library model overrides the functional interface method's parameter: the hint stays `UNKNOWN` there.
- Retest: With a library model that marks the functional interface parameter @Nullable, both `String.class::cast` into `Modeled` and `m::getOrDefault` into `ModeledDefault` (default parameter modeled) report that the referenced method returns @Nullable.

### F15 major: Whether a method reference returns non-null is decided by separate paths that read different inputs, so verdicts differ from the equivalent lambda or call and between the override check and inference (architecture,simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1899-1918` · Confidence: high

- Problem: The inputs are the referenced method's declared or modeled return, the target type, library models on the interface parameters, contracts, filter facts, and map values. Fixing one path leaves the others wrong.
- Evidence:
  - fact: The override check reads the resolver's hint and then the computed nullness that `ContractHandler` and `StreamNullabilityPropagator` set (`NullAway.java:1326-1329`); inference reads only the hint (`GenericsUtils.java:535-545`).
  - fact: `GenericsChecks.java:1901-1918` merges the handler hint and the `getOrDefault` hint by `NullnessHint` precedence, and `NullAway.java:1406-1407` lets the result replace the declared or modeled return.
  - fact: Library-model nullness of the interface parameters (`LibraryModelsHandler.java:262-271`, `GenericsChecks.java:1942-1950`, `ContractHandler.java:206-222`) is read by none of the three; the override check applies it through `handler.onOverrideMethodInvocationParametersNullability` (`NullAway.java:936-941`).
  - fact: `NullAway.java:1392-1396` and `ContractHandler.java:213-216` take the target type from the reference tree, which in a `return` statement has lost a wildcard bound's `@Nullable`.
- Proposed solution: Decide the verdict in one place, `GenericsChecks.resolveMemberReference`, and have the override check and inference read it. It should:
  - take the interface parameter nullness from one computation: the ground target type (in a `return`, derived from the return type of the enclosing method or lambda), substitution, the declaration, and handler and library-model overrides;
  - apply the map rule only to instance methods that override `Map.getOrDefault`, never let that rule turn a declared or modeled `@Nullable` return into non-null, let a nullable map value or default win over a conditional model's non-null verdict, and apply the default-parameter part outside JSpecify mode too.
  
  Contract and filter facts belong in the same place, supplied through the hint hook instead of `setComputedNullness`, including for raw-target and varargs references, which the hook skips today; a filter fact applies only to a path rooted at the filtered element. Those cases predate this change (F17, F18, F21) and can follow separately.
  
  Sites, under `nullaway/src/main/java/com/uber/nullaway/`: `generics/GenericsChecks.java:1847` (`resolveMemberReference`), `:1934` (`getMapGetOrDefaultReturnNullnessHint`), `:3936` (`getTypeNullnessHint`), `:1781` (`handleMethodRefInGenericMethodInference`), `:2774` (nested-nullability check); `handlers/LibraryModelsHandler.java:235`; `handlers/CompositeHandler.java:109`; `NullAway.java:1384` (`getOverridingMethodReturnNullness`), `:1142` (`getMethodReturnNullness`), `:1326` (`checkOverriding`); `handlers/contract/ContractHandler.java:139`; `handlers/StreamNullabilityPropagator.java:552`; `generics/GenericsUtils.java:499` (`processMethodRefTypeRelations`).
- Retest: The override check and generic inference read one verdict for a method reference, and it matches the lambda or direct-call form for: a library-modeled `@Nullable` interface parameter with a modeled method and with `getOrDefault`; a returned reference targeting `? extends @Nullable Object`; a modeled `getOrDefault` with nullable map values; `getOrDefault` methods that do not override `Map.getOrDefault`.

### F16 major: A library model's non-null verdict on a `getOrDefault` reference overrides the nullable map value, so a reference that can return null is accepted (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1910-1918` · Confidence: high

- Problem: `merge` ranks `FORCE_NONNULL` above `HINT_NULLABLE`, so a model that lists the default parameter of a `getOrDefault` method in `nullImpliesNullParameters` beats the map-value hint. The direct call on the same receiver is still reported.
- Evidence:
  - fact: `Handler.java`, `NullnessHint.merge`: the higher priority wins, `FORCE_NONNULL` (2) over `HINT_NULLABLE` (1); `GenericsChecks.java:1910-1918` merges the model's hint with the map-value hint.
  - fact: JSpecify mode, model `nullImpliesNullParameters = {H.Both#getOrDefault(java.lang.Object,java.lang.String): 1}`, `class Both extends HashMap<String, @Nullable String>` with an override `String getOrDefault(Object k, String d)`: at 2ad2feed `m::getOrDefault` and `Both::getOrDefault` are not reported with the model and are reported without it; the direct call is reported with it. 5ba2b547 reports neither reference.
  - fact: With `@Nullable` on that override's return, `m::getOrDefault` is reported at 5ba2b547 and not at 2ad2feed.
  - fact: Commit b6bb320 says the change shares "a receiver-based map-value hint" between direct reads and method references.
  - fact: `AccessPathNullnessPropagation.java:1154-1164` assigns the `getOrDefault` hint over the handlers' hint for a direct call.
- Reproducer:

  ```java
  // model: nullImpliesNullParameters Both#getOrDefault(Object,String) -> 1
  static class Both extends HashMap<String, @Nullable String> {
    @Override public String getOrDefault(Object k, String d) { return d; }
  }
  BiFunction<String, String, String> ref(Both m) {
    return m::getOrDefault; // expected: error; head: no diagnostic
  }
  void direct(Both m) { m.getOrDefault("k", "v").hashCode(); } // reported
  ```

- Proposed solution: Fixed by F15, in which a nullable map value or default wins over a conditional model. If F15 is deferred, take the `getOrDefault` refinement for method references out of this change, and narrow the claim of commit b6bb320 to direct reads.
- Retest: With that model, `m::getOrDefault` on `Both` is reported, and so is the unbound `Both::getOrDefault` into a `(Both, String, String) -> String` interface.

### F19 minor: A method reference returned as `Function<? extends @Nullable Object, R>` is checked with a non-null input, while the same reference in a field or argument is checked with a nullable one (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1392-1406` · Confidence: high

- Problem: The target type read from a returned reference has lost the bound's `@Nullable`, so the new hint sees a non-null input and replaces the method's `@Nullable` return with non-null; the base reports these references. Code NullAway checks cannot pass `null` through the wildcard type, so the cost is that the verdict depends on where the reference stands.
- Evidence:
  - fact: JSpecify mode, `OnlyNullMarked=true`, with `HandleWildcardGenerics` false or true: `Function<? extends @Nullable Object, Object> opt(Optional<Object> o) { return o::orElse; }` is reported at 5ba2b547 (`... Function.apply(Object) returns @NonNull`) and not at 2ad2feed.
  - fact: With `JSpecifyExperimental=true`, `return String.class::cast;` into `Function<? extends @Nullable Object, String>` or `Function<?, String>` is reported at 5ba2b547 and not at 2ad2feed; the same reference in a field, local, or argument position is reported at 2ad2feed with `apply(@Nullable Object)`.
  - fact: In a field, `o -> o.toString()` and `Object::toString` with this target are rejected at both revisions; in a `return` both are accepted at both revisions, so the lost annotation is older than the change and the change extends it to the return-nullness check. `f.apply(null)` on such a parameter is rejected at both.
  - fact: `NullAway.java:1392-1396` reads `getInferredPolyExpressionType(memberReferenceTree)`, then `ASTHelpers.getType(memberReferenceTree)`.
- Reproducer:

  ```java
  Function<? extends @Nullable Object, Object> opt(Optional<Object> o) {
    // expected: referenced method returns @Nullable (reported at base)
    // actual at head: no diagnostic
    return o::orElse;
  }
  ```

- Proposed solution: Fixed by F15, which derives the ground target type of a returned reference from the enclosing return type. If F15 is deferred, the hint for a returned reference should stay `UNKNOWN` where the target type has a wildcard, which keeps the declared or modeled return.
- Retest: In JSpecify mode, `return o::orElse;` into `Function<? extends @Nullable Object, Object>` and the field initializer form of the same target give the same verdict, with `HandleWildcardGenerics` true and false.

### F20 minor, pre-existing: Outside JSpecify mode, `m::getOrDefault` with a `@Nullable` default parameter is accepted although the equivalent lambda is reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1909` · Confidence: high

- Problem: The default-parameter rule is inside the `config.isJSpecifyMode()` condition, but a nullable default makes a direct call nullable in both modes.
- Evidence:
  - fact: `interface F { String apply(String k, @Nullable String d); }`: in legacy mode `F ref(Map<String, String> m) { return m::getOrDefault; }` is reported at neither 5ba2b547 nor 2ad2feed, and `(k, d) -> m.getOrDefault(k, d)` is reported at both. At 2ad2feed JSpecify mode reports both forms.
  - fact: `AccessPathNullnessPropagation.java:1154-1164`: outside JSpecify mode only the default argument decides the result of a direct `getOrDefault` call.
  - fact: `GenericsChecks.java:1908` guards the whole `getOrDefault` refinement with `config.isJSpecifyMode()`.
- Reproducer:

  ```java
  interface F { String apply(String k, @Nullable String d); }
  F ref(Map<String, String> m) { return m::getOrDefault; } // expected: error; actual: none (legacy mode)
  ```

- Proposed solution: Fixed by F15, which applies the default-parameter part of the map rule in both modes. If F15 is deferred, this case is deferred with it.
- Retest: In legacy mode that reference is reported, and so is the unbound `Map::getOrDefault` into `(Map<String,String>, String, @Nullable String) -> String`.
- Disposition: extend_scope
- Follow-up: not filed

## Findings without a class

### F3 minor: The method-reference return diagnostic says the referenced method "returns @Nullable" without naming the parameter that now decides it (telemetry)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1406-1407` · Confidence: high

- Problem: The result can now depend on one argument, such as the default of `Objects::toString`, so a reader of the message cannot tell which input to change.
- Evidence:
  - fact: `NullAway.java:1338` builds the fixed text `referenced method returns @Nullable, but functional interface method `; the test `objectsToStringMethodRefReturnFollowsDefaultNullness` expects it for this input.
  - fact: 5ba2b547 reports the same text for this reference, when the result did not depend on the argument; at 2ad2feed the same reference with a non-null default is accepted (test `nonNullDefault`).
  - fact: `Java8Tests.optionalMethodReferenceUsesDeclarationParameterNullness` expects `NullableParameter.apply(String) returns @NonNull` for `optional::orElse`, where the cause, a javax `@Nullable` on that parameter, is not printed.
- Reproducer:

  ```java
  BiFunction<@Nullable Object, @Nullable String, String> f() {
    return Objects::toString;
    // now: referenced method returns @Nullable, but functional interface method
    // java.util.function.BiFunction.apply(@Nullable Object,@Nullable String) returns @NonNull
    // only parameter 2 matters, and the message does not say so
  }
  ```

- Proposed solution: Where a parameter of the functional interface method makes the hint nullable, carry that parameter to the message. For the reproducer:
  
  `referenced method returns @Nullable because parameter 2 of functional interface method java.util.function.BiFunction.apply(@Nullable Object,@Nullable String) is @Nullable, but that method returns @NonNull`
  
  Where no parameter is the cause, the current text stays. Test expectations that match the current text need the same update.
- Retest: The diagnostic for `Objects::toString` into `BiFunction<@Nullable Object, @Nullable String, String>` identifies the second parameter as the cause, and the one for `Class::cast` into `BiFunction<Class<String>, @Nullable Object, String>` identifies its second parameter too.

### F5 minor: The doc comment on the public record `ResolvedMethodReference` does not say what its components hold or when `qualifierType` is null. (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:8-18` · Confidence: high

- Problem: A new caller can dereference a null `qualifierType`, or take the hint for the method's declared return nullness, and cannot tell which method `methodType` describes.
- Evidence:
  - fact: `ResolvedMethodReference.java:9-10` reads in full: "Resolved method-reference types and return-nullness hint. In JSpecify mode the types preserve nullness from the ground target type; otherwise the method types are the declared types." The six components have no `@param`.
  - fact: `GenericsChecks.java:1867-1874` computes `qualifierType` only `if (config.isJSpecifyMode() && !referencedMethod.isStatic())`, from `getTreeType`, which can return null.
  - fact: `GenericsChecks.java:1899-1919`: the hint stays `UNKNOWN` for varargs, and for `Map.getOrDefault` in JSpecify mode it includes a refinement that comes from no handler.
- Proposed solution: Add an `@param` for each component: `methodType` is the referenced method's type; `qualifierType` is null outside JSpecify mode, for a static referenced method, and where the qualifier's type is unavailable; `functionalInterfaceMethodType` is that method as a member of the target; `isUnbound` means the first functional interface parameter is the receiver; `returnNullnessHint` is `UNKNOWN` when nothing refines the return, including every varargs case.
- Retest: The record's doc comment states, for `qualifierType`, the cases in which it is null, and says which method `methodType` describes.

### F6 minor: `LibraryModels` says the model applies to method references, but no refinement happens for varargs references or raw target types. (comments)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:116` · Confidence: high

- Problem: `LibraryModels` is the interface model authors implement. An author who sees an error on a varargs reference or a raw target cannot learn from this contract that the model is skipped there.
- Evidence:
  - fact: `LibraryModels.java:112`: "The model also applies to method references"; lines 112-123 name no varargs or raw-target exclusion.
  - fact: `GenericsChecks.java:1900` calls the hook only `if (!referencedMethod.isVarArgs() && !functionalInterfaceMethod.isVarArgs())`, and `GenericsChecks.java:1852` returns null for `targetType.isRaw()`.
  - fact: `Handler.java:133-135` states these exclusions.
- Suggestion:

  ```java
     * parameters and do not count the receiver parameter of the functional interface method.
     * The model is not applied where the referenced method or the functional interface method is
     * varargs, or where the target type is raw.
  ```

- Retest: The `nullImpliesNullParameters` Javadoc names the varargs and raw-target exclusions, or both cases apply the model.

### F7 minor: The `getTypeNullnessHint` doc says wildcards use their effective upper bound, but only when wildcard handling is enabled, which is off by default. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3925-3927` · Confidence: high

- Problem: With `HandleWildcardGenerics` off, a wildcard such as `? extends @Nullable Object` skips the bound and yields `FORCE_NONNULL`. A caller of this public method would rely on the bound being read.
- Evidence:
  - fact: `GenericsChecks.java:3972` guards the bound lookup with `if (config.handleWildcardGenerics() && GenericsUtils.asWildcard(type) != null)`.
  - fact: `ErrorProneCLIFlagsConfig.java:313`: `flags.getBoolean(FL_HANDLE_WILDCARD_GENERICS).orElse(jspecifyExperimental)`.
  - fact: Run in JSpecify mode with `HandleWildcardGenerics=false`: `Function<? extends @Nullable Object, String> d() { return String.class::cast; }` is accepted at 2ad2feed.
- Suggestion:

  ```java
     * Determines whether a substituted input type guarantees a non-null value. When wildcard support
     * is enabled, wildcards and captured wildcards use the nullness of their effective upper bound. An
     * unsubstituted type variable with a nullable upper bound leaves its nullness unresolved unless
     * its use is explicitly non-null.
  ```

- Retest: The doc comment conditions the wildcard-bound rule on wildcard support, or the method reads the bound with the flag off.

### F8 minor: The handler doc says a nullable-bounded type variable leaves nullness unresolved, but outside JSpecify mode it is treated as non-null. (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:225-229` · Confidence: high

- Problem: The "Otherwise ... except" sentence reads as covering both modes. Outside JSpecify mode the loop never inspects parameter types, so an unannotated determining input yields `FORCE_NONNULL`, which replaces the referenced method's return nullness.
- Evidence:
  - fact: `LibraryModelsHandler.java:261-263`: `if (!config.isJSpecifyMode()) { continue; }` comes before the only call to `getTypeNullnessHint`.
  - fact: `LibraryModelsHandler.java:272` returns `FORCE_NONNULL` when `hasUnknownParameterNullness` was never set.
- Suggestion:

  ```java
     * <p>A determining parameter with a declaration-level {@code @Nullable} annotation produces
     * {@code HINT_NULLABLE}; outside JSpecify mode, every other parameter is treated as non-null. In
     * JSpecify mode, a nullable substituted parameter type also produces {@code HINT_NULLABLE}, using
     * effective upper bounds for wildcards and captured wildcards when wildcard support is enabled,
     * and a type variable with a nullable upper bound leaves its nullness unresolved unless its use is
     * explicitly {@code @NonNull}.
  ```

- Retest: The doc comment limits the type-variable exception to JSpecify mode, or the legacy path returns `UNKNOWN` for such a parameter.

### F9 minor: No test covers a library model with more than one determining parameter on a method reference, so consulting only the first one would pass the suite (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:251-272` · Confidence: high

- Problem: Custom `LibraryModels` can list two or more indexes. A later change could then accept a `@Nullable` second argument where the function returns non-null, and no test would fail.
- Evidence:
  - fact: All four built-in models in `NULL_IMPLIES_NULL_PARAMETERS` (`LibraryModelsHandler.java:1137-1143`) list one index each, and `TestLibraryModels.nullImpliesNullParameters()` returns `ImmutableSetMultimap.of()`.
  - fact: With the loop at `LibraryModelsHandler.java:251-271` made to stop after the first index, `./gradlew --offline :nullaway:test` succeeds.
  - fact: With the two-index model added, the reproducer's two results hold at 2ad2feed.
- Reproducer:

  ```java
  // test model: nullImpliesNullParameters() lists indexes 0 and 1 of com.uber.Test.pick(Object,Object)
  static @Nullable String pick(@Nullable Object a, @Nullable Object b) { return null; }
  BiFunction<Object, Object, String> bothNonNull() { return Test::pick; }  // expected: no diagnostic
  BiFunction<Object, @Nullable Object, String> secondNullable() {
    return Test::pick;  // expected: referenced method returns @Nullable
  }
  ```

- Proposed solution: Add a two-index model to the test library models and a method-reference case in which only the second determining argument is nullable, beside an all-non-null control.
- Retest: A test in which a modeled method has two determining parameters, only the second functional-interface argument is @Nullable and the function returns non-null expects a diagnostic, and fails when the hint consults only the first index.

### F10 minor: The diff-coverage exclusion "Raw Map" hides a reachable line: a direct getOrDefault on a raw Map runs it, and no test does (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:54-56` · Confidence: high

- Problem: Without the size check a direct `getOrDefault` call on a raw `Map` or a raw subclass crashes the checker, and no test would notice the check being lost.
- Evidence:
  - fact: Diff coverage reports `GenericsUtils.java:56` `return null; // diff-coverage: ignore -- Invalid/raw receiver.` as not executed.
  - fact: With the `size() != 2` condition removed, the source above (JSpecify mode, `OnlyNullMarked`) fails with `java.lang.IndexOutOfBoundsException: Index: 1, Size: 0`; at 2ad2feed it compiles without a diagnostic.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    @SuppressWarnings("rawtypes")
    static class RawSub extends HashMap {}
    void direct(Map map) { map.getOrDefault("k", "v").hashCode(); }  // no diagnostic
    void sub(RawSub map) { map.getOrDefault("k", "v").hashCode(); }  // no diagnostic
  }
  ```

- Proposed solution: Add the raw-receiver direct-read case and drop the ignore comments on lines 55 and 56.
- Retest: A test calls getOrDefault directly on a raw Map (and on a class extending raw HashMap), expects no diagnostic, and fails with the raw-type check removed.

### F11 nit: The record component ResolvedMethodReference.functionalInterfaceMethod is never read; remove it (simplicity)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:15` · Confidence: high

- Evidence:
  - fact: A search of `nullaway/src` for `functionalInterfaceMethod()` finds no call.
- Proposed solution: Drop the component and the matching constructor argument in GenericsChecks.resolveMemberReference.
- Retest: Every component of ResolvedMethodReference has a reader.

### F12 nit: The override check resolves a method reference twice in JSpecify mode and repeats the target-type lookup (simplicity)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1400-1405` · Confidence: high

- Evidence:
  - fact: Where the functional interface method returns non-null, `getOverridingMethodReturnNullness` (`NullAway.java:1392-1402`) looks up the target type and calls `resolveMemberReference`; `checkParamOverriding`, called later from the same `checkOverriding`, does both again for the same tree (`NullAway.java:849-869`). `NullAway.java:1332-1336` repeats the lookup a third time.
- Proposed solution: Look up the target type and resolve the reference once in checkOverriding, and pass the result to the return check, the message, and checkParamOverriding.
- Retest: One check of a method reference calls `resolveMemberReference` once and looks up its target type in one place.

### F13 nit: The wildcard getOrDefault test splices its expected diagnostics into the source with .replace() under a boolean flag (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/MapNullableValuesTests.java:58-65` · Confidence: high

- Problem: The reader cannot see either compiled source with its expectations: the flag decides what each case asserts.
- Evidence:
  - fact: `checkGetOrDefaultWildcardValues(boolean handleWildcards)` replaces `// CALL_DIAGNOSTIC` and `// REFERENCE_DIAGNOSTIC` with a `// BUG:` marker or an empty string (`MapNullableValuesTests.java:58-65`).
- Proposed solution: Write the source out with literal markers for the enabled case, and a separate literal source for the disabled case.
- Retest: Each of the two tests shows its source and its expected diagnostics literally, with no flag-driven replacement.

### F14 nit: MethodReferenceResolutionTests has no supported reference as a control, so its silence does not show that the checker reaches the hook at all (tests)

`nullaway/src/test/java/com/uber/nullaway/generics/MethodReferenceResolutionTests.java:48-55` · Confidence: high

- Problem: The test alone cannot tell an exclusion from resolution returning early for every reference.
- Evidence:
  - fact: `HintExclusionChecker` only throws from the hook and returns `NO_MATCH`; the source lists four excluded references and none that must reach the hook.
  - inference: Other tests would catch a resolver that never calls the hook, so the gap is in this test only.
- Proposed solution: Count or record the hook calls and assert that one supported reference reaches it while the four excluded ones do not.
- Retest: The test fails if the hook is called for none of the references in its source, and fails if it is called for an excluded one.

## Older than this change

### F17 major, pre-existing: A `@Contract` method reference ignores library-model nullness on the functional interface parameter, so a reference that receives null is accepted (architecture,simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:200-226` (outside the diff) · Confidence: high

- Problem: `funcInterfaceParamIsNonNull` reads the declaration annotation and the generic type only, so the contract marks the reference non-null although a library model makes the interface parameter `@Nullable`.
- Evidence:
  - fact: JSpecify mode, model `explicitlyNullableParameters = {H.Modeled#apply(java.lang.Object): 0}`, `@Contract("!null -> !null") static @Nullable String conv(@Nullable Object o)`: `Modeled contractRef() { return H::conv; }` is reported at neither 5ba2b547 nor 2ad2feed.
  - fact: `ContractHandler.java:206-222` never calls `handler.onOverrideMethodInvocationParametersNullability`, which the override check applies to the same parameters (`NullAway.java:936-941`).
- Reproducer:

  ```java
  interface Modeled { String apply(Object o); } // model: parameter 0 is @Nullable
  @Contract("!null -> !null")
  static @Nullable String conv(@Nullable Object o) { ... }
  Modeled ref() { return H::conv; } // expected: error; actual: none
  ```

- Proposed solution: Read the functional interface parameter nullness from the same computation the override check uses, including handler and library-model overrides.
- Retest: With that model, `H::conv` into `Modeled` is reported; so is a two-parameter contract method whose second interface parameter is the modeled one.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: A stream filter on an unrelated receiver's method marks a method reference of the same name as returning non-null (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/StreamNullabilityPropagator.java:583-597` (outside the diff) · Confidence: high

- Problem: The filter fact is matched by method name and parameter count only, not by the path's receiver.
- Evidence:
  - fact: JSpecify mode with `JSpecifyExperimental=true`, `@Nullable String name()` on both `Item` and the enclosing class: `s.filter(i -> name() != null).<String>map(Item::name);` is reported at neither 5ba2b547 nor 2ad2feed; without the filter it is reported at both, and `.<String>map(i -> i.name())` after the same filter is reported at both.
  - fact: `StreamNullabilityPropagator.java:576-597` checks that the access path has one element, a method with the referenced method's simple name and no parameters, then calls `setComputedNullness(tree, Nullness.NONNULL)`; it never reads the path's root.
- Reproducer:

  ```java
  s.filter(i -> name() != null)   // this.name(), not i.name()
   .<String>map(Item::name);      // expected: error; actual: none
  ```

- Proposed solution: Apply the filter fact only where the access path is rooted at the filtered element (the filter lambda's parameter) and names the referenced method.
- Retest: The snippet is reported, and so is the same with `filter(i -> other.name() != null)` for a local `other`; `filter(i -> i.name() != null)` stays accepted.
- Disposition: follow_up
- Follow-up: not filed

### F4 minor, pre-existing: On a raw Map, getOrDefault is non-null as a direct call but @Nullable as a method reference (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1955-1957` · Confidence: high

- Problem: The same raw receiver and arguments give opposite answers in the two forms.
- Evidence:
  - fact: Run in JSpecify mode: at 2ad2feed and at 5ba2b547 only `ref` is reported.
  - fact: `GenericsChecks.getMapValueNullnessHint` returns `UNKNOWN` for a raw receiver; the direct read turns that into non-null, while `NullAway.java:1407` keeps the referenced method's `@Nullable` return for `UNKNOWN`.
  - fact: The `rawMap` case of `boundGetOrDefaultMethodRefReturnNullness` expects the diagnostic on the reference.
- Reproducer:

  ```java
  String direct(Map raw) { return (String) raw.getOrDefault("k", "v"); }          // no diagnostic
  BiFunction<Object, Object, Object> ref(Map raw) { return raw::getOrDefault; }  // error: referenced method returns @Nullable
  ```

- Proposed solution: Decide one answer for a raw receiver and apply it in both forms, updating the `rawMap` expectation if the reference becomes accepted, or record in a comment why the two differ.
- Retest: On a raw Map, the direct call and `raw::getOrDefault` with a non-null default give the same result, or a comment states why they differ.
- Disposition: follow_up
- Follow-up: not filed

### F21 minor, pre-existing: Generic inference treats a `@Contract("!null -> !null")` method reference as nullable even for a non-null input (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:535-545` · Confidence: high

- Problem: Inference reads only the resolver's hint, which the contract handler does not supply, so the result of the generic call is reported where the lambda form is not. The change's `LibraryModels` Javadoc names this limit and links issue #1986.
- Evidence:
  - fact: `ap("x", I::conv).length()` is reported (`dereferenced expression ... is @Nullable`) at 5ba2b547 and 2ad2feed; `ap("x", o -> I.conv(o)).length()` is not (JSpecify mode).
  - fact: `ContractHandler` implements `onMatchMethodReference` but not `onMethodReferenceReturnNullnessHint`.
- Reproducer:

  ```java
  ap("x", I::conv).length(); // expected: none; actual: dereferenced expression is @Nullable
  ```

- Proposed solution: Have the contract handler answer through the method-reference hint, so inference and the override check read one result. Issue #1986, whose content this review could not read, may already track it.
- Retest: `ap("x", I::conv).length()` is accepted and `ap(nullableString, I::conv).length()` reported.
- Disposition: follow_up
- Follow-up: not filed
