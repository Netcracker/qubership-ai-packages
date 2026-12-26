# Review ledger: Apply conditional library return models to method references

local:repo@2ad2feed93c5e583a46690ed3ca775cd94ee6056 · revision 2ad2feed93c5e583a46690ed3ca775cd94ee6056

Result: REQUEST_CHANGES (4 major, 11 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; not read: 0 of 1394 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium; the comments were read after the main diff, so without a fresh reader), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium), family-sweep (FAM1 swept, root-cause finding F2); skipped: security (no trust boundary, secret, or dependency changed), reliability (no timeout, retry, limit, or replaced mechanism), telemetry (no diagnostic text, log, metric, or failure branch changed), concurrency-lifecycle (no thread, lock, or owned resource changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: measurements (diff coverage ran (153/156 lines, 96/102 branches); pitestDiff could not start: org.pitest:pitest-command-line:1.30.0 is not cached for offline use)
Not checked: Whether the tests kill the mutants of the changed lines as commit b6bb320 says ("all 15 mutants were killed"): `:nullaway:pitestDiff` could not start offline, because `org.pitest:pitest-command-line:1.30.0` is not cached; nine conditions were mutated by hand instead

## Class C1: Two places decide whether a functional interface can pass null, and their results are merged

Root cause: The library-model hook and the `getOrDefault` refinement each derive a parameter's nullness from its annotation and type, neither consults the library models that the override check applies, the refinement runs in JSpecify mode only, and `merge` lets a non-null result of one override a nullable result of the other.

### F2 major: The return hint for a method reference ignores library models of the functional interface's parameter: outside JSpecify mode, `Lists.transform(list, String.class::cast)` is a new false positive, and in JSpecify mode a parameter that a model makes nullable now counts as non-null (correctness,result-fidelity,architecture)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:257-260` · Confidence: high

- Problem: Code in the default mode that passes a `Class::cast` reference to a Guava `Function` compiled without a warning before this change. It now gets `referenced method returns @Nullable`, for a list whose elements are non-null. With a model that makes the parameter nullable, the change instead drops a correct diagnostic. The equivalent lambda gets the right result in both cases.
- Evidence:
  - fact: With `AnnotatedPackages=com.uber` and no JSpecify mode, the head reports `referenced method returns @Nullable, but functional interface method com.google.common.base.Function.apply(Object) returns @NonNull` for the reproducer's first method. The base reports nothing, and neither revision reports the lambda. `Iterables.transform`, `FluentIterable.transform`, and a plain `Function<Object, String> f = String.class::cast` behave the same.
  - fact: `NON_NULL_PARAMETERS` holds `methodRef("com.google.common.base.Function", "apply(F)"), 0` (LibraryModelsHandler.java:978). `checkParamOverriding` applies it through `onOverrideMethodInvocationParametersNullability`: `Lists.transform(list, Test::nn)`, where `nn` takes a non-null `Object`, reports nothing.
  - fact: Outside JSpecify mode, `Nullness.isNullableAnnotation` treats Guava's `@ParametricNullness` as `@Nullable` (Nullness.java:180-182), and the hook reads only the annotation, through `paramHasNullableAnnotation`.
  - fact: A trial that asks `onOverrideMethodInvocationParametersNullability` first removes the new errors and keeps the one for an interface with `String apply(@Nullable Object value)`; `Java8Tests` passes with it.
  - fact: If the non-null model also replaces the substituted type in JSpecify mode, `com.google.common.base.Function<@Nullable Object, String> f = String.class::cast` loses the error that the base and the head report.
  - fact: With entries added to `EXPLICITLY_NULLABLE_PARAMETERS` (LibraryModelsHandler.java:923) for parameter 0 of the annotated interface `MF { String apply(Object o); }` and parameter 1 of `MG { String apply(String k, String d); }`, in JSpecify mode, `MF f() { return String.class::cast; }` and `MG g(Map<String, String> m) { return m::getOrDefault; }` are reported at the base and not at the head. Both revisions report the lambdas `x -> String.class.cast(x)` and `(k, d) -> m.getOrDefault(k, d)`. In the default mode, neither revision reports the two references, and both report the lambdas.
  - fact: A trial of the whole proposal, with one method called from the hook and from `getMapGetOrDefaultReturnNullnessHint`, corrects the Guava and the modeled-nullable cases in both modes. `Java8Tests`, `ContractsTests`, `MethodReferenceResolutionTests`, `GenericMethodLambdaOrMethodRefArgTests`, `GenericMethodTests`, `WildcardTests`, `MapNullableValuesTests`, and `GenericsTests` pass with it.
- Reproducer:

  ```java
  // Default (non-JSpecify) mode
  List<String> ref(List<Object> in) {
    return Lists.transform(in, String.class::cast); // current: referenced method returns @Nullable; expected: no diagnostic
  }
  List<String> lambda(List<Object> in) {
    return Lists.transform(in, x -> String.class.cast(x)); // no diagnostic
  }

  // JSpecify mode, with a library model that makes parameter 0 of MF.apply nullable
  interface MF { String apply(Object o); }
  MF modeled() {
    return String.class::cast; // current: no diagnostic; expected: referenced method returns @Nullable
  }
  ```

- Proposed solution: Decide a determining parameter's nullness in one method beside `getTypeNullnessHint` that takes the functional interface method, its substituted type, and the parameter index. As in `checkParamOverriding`, a result of `onOverrideMethodInvocationParametersNullability` takes precedence over the annotation. In JSpecify mode, a modeled non-null parameter must still give a nullable hint where its substituted type is nullable. Exempting `@ParametricNullness` alone would leave other modeled parameters wrong.
  
  Call that method from:
  - this hook (`LibraryModelsHandler.java:257`);
  - `getMapGetOrDefaultReturnNullnessHint` (`GenericsChecks.java:1942`), in both modes (F5). Its result replaces the handlers' hint at `GenericsChecks.java:1911` instead of being merged with it (F22). Outside JSpecify mode, the map value has to count as non-null there, as it does for a direct call.
  
  The method can only be as right as the type it reads, which other findings cover: intersection bounds (F3), an explicit `@NonNull` on a type variable (F23), and the target type of a returned reference (F20). A type variable that is still being inferred needs its own constraint, which a hint cannot express (F1). `ContractHandler.java:200` holds a third copy of the decision, which is older than this change (F21).
- Retest: Outside JSpecify mode, `Lists.transform(List<Object>, String.class::cast)`, `Iterables.transform(Iterable<Object>, String.class::cast)`, and `FluentIterable.transform(String.class::cast)` give no diagnostic, while `String.class::cast` for an interface with `String apply(@Nullable Object value)` still gives one. In JSpecify mode, `com.google.common.base.Function<@Nullable Object, String> f = String.class::cast` still gives one. With a library model that makes the parameter of an annotated interface nullable, `String.class::cast` and, for the default parameter, `map::getOrDefault` give a diagnostic in JSpecify mode.

### F5 minor, pre-existing: In the default mode, `map::getOrDefault` with a `@Nullable` default is accepted, while `String.class::cast`, `Objects::toString`, and the equivalent lambda are reported (least-surprise,tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: A null default is returned through a method that promises a non-null result, with no warning. No test covers the reference in this mode, so its behavior can change unnoticed either way.
- Evidence:
  - fact: With only `-XepOpt:NullAway:AnnotatedPackages=com.uber`, the head reports `cast` and `godLambda`, and does not report `god` or `godUnbound`. The base does not report these two either.
  - fact: GenericsChecks.java:1908: `if (config.isJSpecifyMode() && NullabilityUtil.isMapMethod(referencedMethod, state, "getOrDefault", 2))`. The Javadoc at line 1932 states the restriction and gives no reason.
  - fact: LibraryModelsHandler.java:257-263 checks `paramHasNullableAnnotation` before the JSpecify-mode test, so the other modeled methods use the annotation in both modes.
  - fact: With `config.isJSpecifyMode() &&` removed from line 1908, `god` and `godUnbound` are reported and `godNonNull` is not, and `Java8Tests` still passes. Outside JSpecify mode `qualifierType` is null, so the map-value hint is `UNKNOWN` and only the parameter's annotation can decide the result.
  - fact: `::getOrDefault` occurs in two test files, `GenericMethodLambdaOrMethodRefArgTests` and `MapNullableValuesTests`, and both run in JSpecify mode.
  - fact: Removing the mode condition is not enough where only a library model makes the default parameter nullable: in the default mode the head reports the lambda `(k, d) -> m.getOrDefault(k, d)` for such an interface and not `m::getOrDefault`, and this method reads only the annotation there.
  - fact: If the mode condition goes and the refinement also replaces the handlers' hint, a reference to a modeled `getOrDefault` of a `Map` subclass with a non-null default, accepted at the head in the default mode, is reported, because the map-value hint is `UNKNOWN`. It is accepted again when the map value counts as non-null outside JSpecify mode, as AccessPathNullnessPropagation.java:1155-1156 says for direct calls: "Outside JSpecify mode map values are assumed non-null, so only the default matters."
- Reproducer:

  ```java
  // Options: -XepOpt:NullAway:AnnotatedPackages=com.uber; javax.annotation.Nullable
  interface C { String apply(@Nullable Object v); }
  interface G { String apply(String k, @Nullable String d); }
  interface G3 { String apply(Map<String, String> m, String k, @Nullable String d); }
  interface NonNullDefault { String apply(String k, String d); }
  C cast() { return String.class::cast; }                                         // error
  G godLambda(Map<String, String> m) { return (k, d) -> m.getOrDefault(k, d); }   // error
  G god(Map<String, String> m) { return m::getOrDefault; }                        // current: no error; expected: error
  G3 godUnbound() { return Map::getOrDefault; }                                   // current: no error; expected: error
  NonNullDefault godNonNull(Map<String, String> m) { return m::getOrDefault; }    // no error
  ```

- Proposed solution: F2 asks for the method that decides the default parameter, used here in both modes, with the map value counting as non-null outside JSpecify mode. With it, remove the JSpecify-mode condition from line 1908, adjust the Javadoc at line 1932, and add the cases to `Java8Tests`. If F2 is deferred, this is deferred with it. If the gap is intended, give the reason in the comment and pin the current result with a test.
- Retest: In the default mode, `m::getOrDefault` for `G` and `Map::getOrDefault` for `G3` are reported, both are accepted when the default parameter is not annotated, and a test covers this. Alternatively, a comment gives the reason for the gap, and a default-mode test pins it and fails when the mode condition on the refinement is removed.
- Disposition: extend_scope
- Follow-up: not filed

### F6 minor: The nullness of a functional interface parameter, and the rule that combines several of them, is computed twice (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1941-1957` · Confidence: high

- Problem: Both copies must change together whenever the parameter rule does. Neither consults the library models for the functional interface method's parameters.
- Evidence:
  - fact: GenericsChecks.java:1942-1950 and LibraryModelsHandler.java:257-266 both test Nullness.paramHasNullableAnnotation(functionalInterfaceMethod, index, config) and then call getTypeNullnessHint on the parameter type at the same index.
  - fact: GenericsChecks.java:1951-1957 and LibraryModelsHandler.java:267-272 both combine hints as nullable if any is nullable, otherwise unknown if any is unknown, otherwise non-null.
- Proposed solution: F2 asks for the one method that decides a parameter's nullness; call it from both places, and move the combining rule beside it. If F2 is deferred, this is deferred with it.
- Retest: Only one place in the main sources combines `paramHasNullableAnnotation` with `getTypeNullnessHint` for a functional interface parameter, and the `getOrDefault` and `Class.cast` method-reference tests pass.

### F22 minor: `map::getOrDefault` on a map with nullable values is accepted when a library model also describes `getOrDefault` of that map type, because `merge` lets the model's non-null hint override the nullable map value (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: It needs a custom `nullImpliesNullParameters` entry for `getOrDefault` of a `Map` subtype, in JSpecify mode. The base and the equivalent lambda report the null that the head accepts.
- Evidence:
  - fact: With the model `getOrDefault(java.lang.Object,V)`, index 1, for a class `MyMap<K, V> extends HashMap<K, V>`, `BiFunction<String, String, String> f = m::getOrDefault` on a `MyMap<String, @Nullable String>` gives no diagnostic at the head. The base reports it, and both revisions report the lambda `(k, d) -> m.getOrDefault(k, d)`. A `HashMap<String, @Nullable String>` without a model is reported.
  - fact: The model hook returns `FORCE_NONNULL` because the default parameter is non-null, and `getMapGetOrDefaultReturnNullnessHint` returns `HINT_NULLABLE` because the map value is nullable. `NullnessHint.merge` prefers `FORCE_NONNULL`.
  - fact: The unbound reference `MyMap::getOrDefault`, with a receiver parameter of type `MyMap<String, @Nullable String>`, is reported at the base and not at the head either.
  - fact: For a direct call, AccessPathNullnessPropagation.java:1154-1161 replaces the handlers' hint with the `getOrDefault` result instead of merging the two.
  - fact: Until 5ba2b54, `LibraryModelsHandler` itself held `.put(methodRef("java.util.Map", "getOrDefault(java.lang.Object,V)"), 1)`.
  - inference: A custom model for a `Map` subtype that copies that entry is therefore plausible.
  - fact: A trial that uses the `getOrDefault` hint alone reports both references and accepts them for `MyMap<String, String>`. `MapNullableValuesTests` and `GenericMethodLambdaOrMethodRefArgTests` pass with it.
- Reproducer:

  ```java
  // JSpecify mode, with nullImpliesNullParameters containing
  // methodRef("com.uber.Test.MyMap", "getOrDefault(java.lang.Object,V)") -> 1
  BiFunction<String, String, String> ref(MyMap<String, @Nullable String> m) {
    return m::getOrDefault; // current: no diagnostic; expected: referenced method returns @Nullable
  }
  BiFunction<String, String, String> lambda(MyMap<String, @Nullable String> m) {
    return (k, d) -> m.getOrDefault(k, d); // returning @Nullable expression
  }
  ```

- Proposed solution: For `getOrDefault`, use the result of `getMapGetOrDefaultReturnNullnessHint` instead of merging it with the handlers' hint, as the direct call does. Both inputs have to be non-null for a non-null result, and `merge` treats either one as sufficient. If the refinement also runs outside JSpecify mode (F5), the map value has to count as non-null there; otherwise a modeled `getOrDefault` with a non-null default is reported.
- Retest: With a `nullImpliesNullParameters` model for `getOrDefault` of a `Map` subtype, both the bound reference on a map with `@Nullable` values and the unbound reference `MyMap::getOrDefault` with such a receiver are reported, and both are accepted when the values and the default are non-null.

## Findings without a class

### F1 major: In JSpecify mode, `String.class::cast` is still inferred to return `@Nullable` when the same call infers the function's input type variable, as in `app(value, String.class::cast)`, although the input is non-null and the equivalent lambda is accepted (correctness,result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:533-545` · Confidence: high

- Problem: This is the symptom of #1808 on every generic method that infers the input type from an argument or from its target instead of taking it from the receiver, as `Stream.map` does. It affects all modeled methods: `Class.cast`, `Optional.orElse`, `Objects.toString`, and `Map.getOrDefault`.
- Evidence:
  - fact: In a test using `withJSpecifyModeArgs` and `AnnotatedPackages=com.uber`, the head reports `inference failure: type variable R constrained to be both @NonNull and @Nullable` for `appRef` and `mapRef`, with `HandleWildcardGenerics` on and off. With it on, it also reports `inference failure: type variable U is constrained to be @Nullable, but its upper bound requires it to be @NonNull` for `comparatorRef` and for `Collectors.toMap(String.class::cast, String.class::cast)`. The lambda forms report nothing.
  - fact: The base reports the same inference failures. The change removed only the second diagnostic on those lines, `referenced method returns @Nullable, but functional interface method ...`.
  - fact: `app("x", optional::orElse)`, and the two-parameter equivalents with `map::getOrDefault` and `Objects::toString`, fail at the head the same way, and their lambda forms pass.
  - fact: The first commit message says: "Honor conditional library return-nullness models when checking method references and inferring generic type arguments", "matching the equivalent lambda".
  - inference: During inference the parameter type is still the call's own type variable `T`, so `getTypeNullnessHint` returns `UNKNOWN` for its nullable upper bound (GenericsChecks.java:3943-3947). `processMethodRefTypeRelations` then keeps the modeled `@Nullable` return, which constrains `R` to be nullable whatever `T` is inferred to be. This fits the fact that `mapNN`, the same helper with a plain `T`, is accepted.
  - fact: A trial of the constraint in the proposed solution, for bound `Class::cast` and `Optional::orElse`, removed the false errors above and kept the errors for `@Nullable` inputs. `GenericMethodLambdaOrMethodRefArgTests`, `GenericMethodTests`, and `WildcardTests` passed with it.
- Reproducer:

  ```java
  // JSpecify mode, @NullMarked
  static <T extends @Nullable Object, R extends @Nullable Object> R app(T v, Function<T, R> f) {
    return f.apply(v);
  }
  static <T extends @Nullable Object, R extends @Nullable Object> List<R> map(
      List<T> in, Function<T, R> f) { throw new RuntimeException(); }

  String appRef(Object n) {
    return app(n, String.class::cast); // current: inference failure; expected: no diagnostic
  }
  String appLambda(Object n) {
    return app(n, x -> String.class.cast(x)); // no diagnostic
  }
  List<String> mapRef(List<Object> in) {
    return map(in, String.class::cast); // current: inference failure; expected: no diagnostic
  }
  // With HandleWildcardGenerics=true
  Comparator<Object> comparatorRef() {
    return Comparator.comparing(String.class::cast); // current: inference failure; expected: no diagnostic
  }
  ```

- Proposed solution: Inference turns "not decided yet" into a nullable return. Where a determining parameter's type is a type variable that this call infers, the return should be nullable exactly when that variable is: use the return type without its `@Nullable`, and add the constraint that the parameter type is a subtype of the functional interface's return type. For that, the resolver has to report which determining parameters are undecided, which the merged `UNKNOWN` hint does not. Treating `UNKNOWN` as non-null is not enough, because a nullable argument would then infer a non-null `R`. If this is more than the change should do, limit the commit message and the `nullImpliesNullParameters` Javadoc to input types known before inference, and file an issue for the rest.
- Retest: In JSpecify mode, `app(nonNullObject, String.class::cast)` returned as `String`, `map(List<Object>, String.class::cast)` returned as `List<String>`, `app("x", optional::orElse)` returned as `String`, and, with wildcard handling enabled, `Comparator.comparing(String.class::cast)` returned as `Comparator<Object>` give no diagnostic, while `app(nullableObject, String.class::cast)` returned as `String` and `map(List<@Nullable Object>, String.class::cast).get(0).length()` still give one. Alternatively, the commit message and the `nullImpliesNullParameters` Javadoc limit the claim to input types known before inference, and an issue tracks the rest.

### F3 major: A type variable with an intersection bound whose components are all `@Nullable` is treated as non-null, so `String.class::cast` and `map::getOrDefault` are accepted where they can return null (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3943-3948` · Confidence: high

- Problem: In JSpecify mode the reference gets `FORCE_NONNULL`, which replaces the nullable return type, so the change drops diagnostics the base gave for code that can return null.
- Evidence:
  - fact: The property is whether the type variable can be instantiated with a nullable type. `getTypeNullnessHint` takes it from `GenericsUtils.upperBoundIsNullable`, which checks annotations on the bound itself and recurses only when the bound is another type variable; `getTypeNullnessForRead` checks only the bound's own annotations. Neither looks at the components of an intersection, and everything unrecognized falls through to `return NullnessHint.FORCE_NONNULL`.
  - fact: Run in JSpecify mode at both revisions, for `T extends @Nullable Object & @Nullable Comparable<T>`: `Function<T, String>` from `String.class::cast`, `Stream<? extends T>.map(String.class::cast)` followed by a dereference, and, for `V extends @Nullable Object & @Nullable CharSequence`, `BiFunction<String, @NonNull V, Object>` from `map::getOrDefault` on a `Map<String, V>`. Base: an error each time. Head: none.
  - fact: With the single bound `T extends @Nullable Object`, the head reports all three. The equivalent lambda `v -> String.class.cast(v)` is accepted for both bounds at both revisions, since NullAway reads a bare type variable as non-null.
  - fact: A trial that treats an intersection as nullable when every component is `@Nullable`, in both methods, restores all three errors and keeps `String.class::cast` accepted for `T extends @Nullable Object & Comparable<T>`. `GenericMethodLambdaOrMethodRefArgTests`, `GenericMethodTests`, and `WildcardTests` pass with it.
- Reproducer:

  ```java
  // JSpecify mode, wildcard handling enabled
  <T extends @Nullable Object & @Nullable Comparable<T>> Function<T, String> cast() {
    return String.class::cast; // current: no error; expected: referenced method returns @Nullable
  }
  <T extends @Nullable Object & @Nullable Comparable<T>> void stream(Stream<? extends T> s) {
    s.map(String.class::cast)
        .filter(x -> x.length() > 3); // current: no error; expected: 'x' is @Nullable
  }
  <V extends @Nullable Object & @Nullable CharSequence>
      BiFunction<String, @NonNull V, Object> lookup(Map<String, V> map) {
    return map::getOrDefault; // current: no error; expected: referenced method returns @Nullable
  }
  ```

- Proposed solution: Decide in `GenericsUtils.upperBoundIsNullable` and `getTypeNullnessForRead` whether the whole upper bound admits null: an intersection does when every component does. `getTypeNullnessHint` then returns `UNKNOWN` for these variables, as it does for a single nullable bound. `upperBoundIsNullable` also serves the constraint solver and the override checks, so their answer for such a bound changes from non-null to nullable too.
- Retest: In JSpecify mode, all three references in the reproducer report an error, and so does `<T extends @Nullable Object & @Nullable Comparable<T>, U extends T> Function<U, String> f() { return String.class::cast; }`; with one component not annotated `@Nullable`, `String.class::cast` is accepted.

### F20 major: A returned `String.class::cast` for `Function<? extends @Nullable Object, String>` is no longer reported, while the same reference assigned to a variable or passed as an argument is (correctness,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1392-1396` · Confidence: high

- Problem: In JSpecify mode the change drops a correct diagnostic. With wildcard handling enabled, a null then reaches a dereference with nothing reported, as `crash` shows. A cast, a branch of a conditional expression, and the body of a lambda lose the diagnostic too.
- Evidence:
  - fact: In JSpecify mode, with `HandleWildcardGenerics` on and off, the base reports `returned`, `cast`, and the conditional and lambda-body forms, and the head reports none of them. Both revisions report the local variable and the argument. `BiFunction<Class<String>, ? extends @Nullable Object, String> f() { return Class::cast; }` and, for a `Map<String, Object> m`, `BiFunction<String, ? extends @Nullable Object, Object> g() { return m::getOrDefault; }` behave the same.
  - fact: With wildcard handling enabled, the head reports nothing in `returned` or `crash`; the base reports `returned`. The same code run with plain Java ends in a `NullPointerException` at `length()`. For `Function<? extends Object, String>`, NullAway reports the `compose` lambda instead.
  - fact: The first commit message says: "Nullable input types continue to produce nullable results."
  - fact: `checkTypeParameterNullnessForAssignability` (GenericsChecks.java:1047-1048) and the argument check (line 2790) record the target type with its nullness. `checkTypeParameterNullnessForFunctionReturnType` (line 2285) does not, so the lookup falls back to `ASTHelpers.getType`. The base message for `returned` names `Function.apply(Object)`, and the one for a local variable names `Function.apply(@Nullable Object)`.
  - fact: Only the bound `Object` is affected: a returned `String.class::cast` for `? extends @Nullable CharSequence` or `? extends @Nullable String` is reported at the head.
  - fact: The equivalent lambda has the same gap at both revisions: `x -> String.class.cast(x)` is reported for a local variable and as an argument, not when returned.
  - fact: A trial that records the target type for a returned lambda or method reference restores the diagnostic for the returned forms, parenthesized ones included, and also reports the returned lambda. It does not reach the cast, the conditional branches, or the lambda body. `GenericMethodLambdaOrMethodRefArgTests`, `GenericMethodTests`, `WildcardTests`, and `GenericsTests` pass with it.
- Reproducer:

  ```java
  // JSpecify mode, HandleWildcardGenerics=true, @NullMarked
  void local() {
    Function<? extends @Nullable Object, String> f = String.class::cast; // referenced method returns @Nullable
  }
  static Function<? extends @Nullable Object, String> returned() {
    return String.class::cast; // current: no diagnostic; expected: referenced method returns @Nullable
  }
  static int crash() {
    return returned().compose((Object o) -> null).apply("a").length(); // NullPointerException, not reported
  }
  Object cast() {
    return (Function<? extends @Nullable Object, String>) String.class::cast; // current: no diagnostic; expected: the same
  }
  ```

- Proposed solution: The lookup should not take a missing annotation in javac's ground type as proof of a non-null parameter. Record the target type with its nullness in every position that gives a method reference its target: the return statement, the lambda body, the branches of a conditional expression, and the cast, as the assignment and argument checks already do through `maybeStorePolyExpressionTypeFromTarget`. Where lambdas are recorded as well, returned lambdas such as `x -> String.class.cast(x)` get the diagnostic too.
- Retest: In JSpecify mode with wildcard handling enabled, `String.class::cast` for `Function<? extends @Nullable Object, String>` gives the same diagnostic as a local variable initializer, a returned expression, a cast operand, a branch of a conditional expression, and the body of a `Supplier` lambda, and none in any of them for `Function<? extends Object, String>`. A returned `m::getOrDefault` for `BiFunction<String, ? extends @Nullable Object, Object>` is reported too.

### F4 minor: No commit message says that the default (non-JSpecify) mode now rejects method references it used to accept, such as `String.class::cast` for an interface with a `@Nullable` parameter and a non-null return (change-description,compatibility)

no line · Confidence: high

- Problem: A build that treats NullAway as an error and passes today can fail after the upgrade, also for user library models that define `nullImpliesNullParameters()`. The new error is correct, but the squash commit body, and a release note taken from it, would not warn about it.
- Evidence:
  - fact: With only `-XepOpt:NullAway:AnnotatedPackages=com.uber`, the base reports nothing for either method reference in the reproducer; the head reports `referenced method returns @Nullable, but functional interface method com.uber.Test.C.apply(Object) returns @NonNull`, and the same message for `T2`. The lambda `v -> String.class.cast(v)` is reported at both revisions.
  - fact: Commit 6a501ec says: "Nullable input types continue to produce nullable results." In the default mode, the reference was not treated as nullable before. No commit message mentions a new diagnostic in that mode.
  - fact: `Java8Tests.classCastMethodReferenceUsesDeclarationParameterNullness` pins the new error, so it is intended. `optionalMethodReferenceUsesDeclarationParameterNullness` shows the opposite outcome, also unstated: the base rejects `optional::orElse` for a non-null parameter, and the head accepts it.
- Reproducer:

  ```java
  // Options: -XepOpt:NullAway:AnnotatedPackages=com.uber
  package com.uber;
  import java.util.Objects;
  import javax.annotation.Nullable;
  class Test {
    interface C { String apply(@Nullable Object v); }
    interface T2 { String apply(@Nullable Object o, @Nullable String d); }
    C cast() { return String.class::cast; }   // base: no error; head: error
    T2 ts() { return Objects::toString; }     // base: no error; head: error
  }
  ```

- Proposed solution: Keep the check, and add to the text that becomes the squash commit body, for example: "Outside JSpecify mode too, a reference to a method with a conditional return model, such as `String.class::cast`, is now an error when the functional interface method takes a `@Nullable` determining argument and returns non-null. Conversely, `optional::orElse` is now accepted when that parameter is non-null."
- Retest: The text that becomes the squash commit body names the new default-mode error and the condition for it, or neither reference in the reproducer is reported in the default mode.

### F7 minor: The change adds a fourth copy to NullAway.java of the lookup "inferred type of the method reference, otherwise javac's type" (simplicity)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1392-1399` · Confidence: high

- Evidence:
  - fact: NullAway.java:1392-1396 repeats the lookup at 1332-1336 and 1437-1441, and the one at 853-856, which also covers lambdas. Each calls genericsChecks.getInferredPolyExpressionType and falls back to ASTHelpers.getType.
  - fact: handlers/contract/ContractHandler.java:213-216 holds the same lookup.
- Proposed solution: Extract a helper that returns the inferred type of a lambda or method reference, or javac's type when none was inferred, and call it at the new site and at the existing ones in NullAway.java.
- Retest: getOverridingMethodReturnNullness no longer contains its own fallback from getInferredPolyExpressionType to ASTHelpers.getType, and the module's tests pass.

### F8 minor: The Javadoc of `nullImpliesNullParameters` says the model applies to method references, without the varargs, raw-target, and constructor references it does not apply to (comments)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:112-116` · Confidence: high

- Problem: `LibraryModels` is the interface that external model authors implement. An author who models a varargs method, or whose users have a varargs or raw functional interface, expects a refinement that never happens. The `input.map(String.class::cast)` example also holds only in JSpecify mode, where element nullness is tracked.
- Evidence:
  - fact: `GenericsChecks.java:1900` consults the hook only `if (!referencedMethod.isVarArgs() && !functionalInterfaceMethod.isVarArgs())`, and `resolveMemberReference` returns `null` for raw targets and constructors.
  - fact: `Handler.java:133-135` states these exclusions, but on the internal hook, which `LibraryModels` does not link.
  - fact: At the head, `interface C { String apply(Object... v); } C f() { return String.class::cast; }` still reports `referenced method returns @Nullable` in JSpecify mode.
- Proposed solution: Add one sentence to this paragraph: the model is not applied to references with a raw functional-interface target, to constructor references, or where either method is varargs. Say that the stream example describes JSpecify mode.
- Retest: The Javadoc of `nullImpliesNullParameters` names every kind of method reference for which `returnNullnessHint` stays `UNKNOWN` regardless of the model.

### F9 minor: The Javadoc of `getTypeNullnessHint` says wildcards use their effective upper bound, but with wildcard handling disabled the method returns `FORCE_NONNULL` for a wildcard that is not captured, whatever the bound (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3925-3927` · Confidence: high

- Problem: The summary promises a guarantee of non-nullness, and `FORCE_NONNULL` replaces the declared or modeled nullness of the return. A caller relying on this text treats a nullable wildcard as proven non-null. Wildcard handling is off by default in JSpecify mode.
- Evidence:
  - fact: `GenericsChecks.java:3972` looks at the wildcard bound only under `if (config.handleWildcardGenerics() && GenericsUtils.asWildcard(type) != null)`; otherwise the method reaches `return Nullness.NONNULL`, and `getTypeNullnessHint` ends in `return NullnessHint.FORCE_NONNULL`.
  - fact: A captured wildcard is a `Type.TypeVar` in javac, so with the flag off it takes the type-variable branch at line 3943: `s.map(String.class::cast)` on a `Stream<? extends @Nullable CharSequence>` is still reported.
  - fact: `ErrorProneCLIFlagsConfig.java:312-313` defaults the flag to `jspecifyExperimental`, not to `jspecifyMode`.
  - fact: `MapNullableValuesTests.getOrDefaultCallsAndReferencesWithWildcardHandlingDisabled` pins it: `Map<String, ? super String>` gives no diagnostic with the flag off.
  - fact: `LibraryModelsHandler.java:227` states the condition for the same rule: "when wildcard support is enabled".
  - fact: In JSpecify mode with `HandleWildcardGenerics=false`, `Function<?, String> f = String.class::cast;` and `String.class::cast` passed to a parameter of type `Function<?, String>` are reported at the base and not at the head. So is `Map::getOrDefault` passed with a `Map<String, ? extends V>` where `V extends @Nullable Object`.
- Suggestion:

  ```java
     * Determines whether a substituted input type guarantees a non-null value. When {@link
     * Config#handleWildcardGenerics()} is true, wildcards and captured wildcards use the nullness of
     * their effective upper bound. Otherwise, a wildcard produces a non-null hint whatever its bound,
     * and a captured wildcard is treated like a type variable. An unsubstituted type variable with a
     * nullable upper bound leaves its nullness unresolved unless its use is explicitly non-null.
  ```

- Retest: The Javadoc states what the hint is for a wildcard with a nullable bound, captured or not, when `handleWildcardGenerics()` is false, and it matches the code.

### F10 minor: The `ResolvedMethodReference` Javadoc credits the ground target type with nullness that comes from the qualifier expression, and does not say when `qualifierType` is null (comments)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:8-12` · Confidence: high

- Problem: For a bound reference such as `map::getOrDefault`, a maintainer who follows this text looks for the map's value nullness in the target type, where it is not. The null cases of `qualifierType` matter to every reader of the record.
- Evidence:
  - fact: In `resolveMemberReference`, `qualifierType` is `getTreeType(qualifierExpression, ...)` and only an unbound reference then refines it from the functional interface's receiver parameter; `methodType` is computed from that qualifier by `getMemberReferenceMethodType`.
  - fact: `qualifierType` stays `null` for a static method and outside JSpecify mode (`GenericsChecks.java`, `if (config.isJSpecifyMode() && !referencedMethod.isStatic())`).
- Suggestion:

  ```java
  /**
   * Resolved types of a method reference and the hint for its return nullness.
   *
   * <p>In JSpecify mode, {@code functionalInterfaceMethodType} preserves nullness from the ground
   * target type, and {@code methodType} preserves nullness from the qualifier. For an unbound
   * reference, the type arguments of the qualifier come from the functional interface method's
   * receiver parameter. Outside JSpecify mode, both method types are the declared types.
   *
   * <p>{@code qualifierType} is {@code null} outside JSpecify mode, for a reference to a static
   * method, and for a bound reference whose qualifier type is unavailable, such as a raw type.
   */
  public record ResolvedMethodReference(
  ```

- Retest: The Javadoc names the source of nullness for bound and unbound references separately, and every case in which `qualifierType` is null.

### F11 minor: The Javadoc of `LibraryModelsHandler.onMethodReferenceReturnNullnessHint` applies the exception for nullable-bounded type variables to every mode, but outside JSpecify mode such a parameter counts as non-null (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:225-229` · Confidence: high

- Evidence:
  - fact: The loop runs `if (!config.isJSpecifyMode()) { continue; }` before it computes `parameterHint`, so outside JSpecify mode a type variable never makes the result `UNKNOWN`.
  - fact: `Java8Tests.methodReferenceIgnoresGenericNullnessOutsideJSpecifyMode` accepts `optional::orElse` for `NullableBoundF<T, T>` with `T extends @Nullable Object`.
- Suggestion:

  ```java
     * <p>A determining parameter with a declaration-level {@code @Nullable} annotation produces
     * {@code HINT_NULLABLE}. Outside JSpecify mode, every other parameter is treated as non-null. In
     * JSpecify mode, a nullable substituted parameter type produces {@code HINT_NULLABLE} too, using
     * effective upper bounds for wildcards and captured wildcards when wildcard support is enabled. A
     * type variable with a nullable upper bound leaves its nullness unresolved unless its use is
     * explicitly {@code @NonNull}, and any other type is treated as non-null.
  ```

- Retest: The Javadoc says that outside JSpecify mode only declaration-level annotations on the parameter matter.

### F12 minor: No test covers a `nullImpliesNullParameters` model with more than one parameter index, so the loop that combines the parameters can be wrong unnoticed (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:251-272` · Confidence: high

- Problem: The Javadoc says that `FORCE_NONNULL` requires all determining inputs to be non-null. If the loop stopped at the first index, a method reference with a non-null first argument and a nullable second one would be accepted as non-null for any custom library model that lists two indexes.
- Evidence:
  - fact: With line 270 replaced by `return parameterHint;`, so that only the first index counts in JSpecify mode, `GenericMethodLambdaOrMethodRefArgTests` and `Java8Tests` still pass (`./gradlew :nullaway:test --tests <class>`).
  - fact: `LibraryModelsHandler.java:1137-1143` lists one index per method (`Class.cast`, `Optional.orElse`, `Closer.register`, `Objects.toString`), and `TestLibraryModels.nullImpliesNullParameters()` returns `ImmutableSetMultimap.of()`.
  - fact: `LibraryModels.java:102-104`: "The model guarantees a non-null return when all listed arguments are non-null; otherwise the return may be null."
- Reproducer:

  ```java
  // Model: either(Object, Object) -> indexes 0 and 1
  BiFunction<Object, Object, Object> bothNonNull() {
    return Lib::either; // expected: no error
  }
  BiFunction<Object, @Nullable Object, Object> secondNullable() {
    // expected: referenced method returns @Nullable
    return Lib::either;
  }
  ```

- Proposed solution: Add a two-index model to the test library models and check a method reference with only the second argument nullable, beside one with both arguments non-null.
- Retest: A test with a model that lists two indexes fails when `onMethodReferenceReturnNullnessHint` considers only the first index, and also when it considers only the last one.

### F13 minor: The raw-`Map` guard in `getMapValueType` is excluded from coverage, although a class that extends a raw `Map` reaches it and NullAway crashes without it (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:54-57` · Confidence: high

- Problem: The existing `rawMap(Map map)` test does not reach the guard, so no test would catch its removal, which turns valid user code into an Error Prone crash.
- Evidence:
  - fact: The coverage report of the full `:nullaway:test` run lists line 55 as "1 of 2 branches covered" and line 56 as "not executed".
  - fact: With the `size() != 2` condition disabled, the reproducer fails with "An unhandled exception was thrown by the Error Prone static analysis plugin", BugPattern `NullAway`. It passes at the reviewed head.
- Reproducer:

  ```java
  static class RawValues extends HashMap {}
  void f(RawValues map) {
    map.getOrDefault("k", "d").hashCode(); // expected: no error and no crash
  }
  ```

- Proposed solution: Test the case and remove the `diff-coverage: ignore` comments from lines 55 and 56.
- Retest: A test calls `getOrDefault` on a class that extends a raw `HashMap`, and it fails when the type-argument count check in `getMapValueType` is removed.

### F14 minor: No code reads the `functionalInterfaceMethod` component of `ResolvedMethodReference`; remove it (simplicity)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:12-18` · Confidence: high

- Evidence:
  - fact: `grep -rn "functionalInterfaceMethod()" nullaway/src` finds no match. The only construction, GenericsChecks.java:1920-1926, passes the value.
  - fact: The change adds the component: the record at the base has only methodType and qualifierType.
- Retest: ResolvedMethodReference has no component whose accessor is never called.

### F23 minor, pre-existing: `getTypeNullnessForRead` looks past an explicit `@NonNull` on a type variable under a wildcard, so map values of type `? extends @NonNull V` count as nullable (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3969-3988` · Confidence: high

- Problem: With wildcard handling enabled, `Map::getOrDefault` and guarded `get` calls on such a map get a false diagnostic when `V` has a nullable bound.
- Evidence:
  - fact: In JSpecify mode with `HandleWildcardGenerics=true`, the base and the head report both methods of the reproducer. The same holds for `Map<String, ? extends U>` with `U extends @NonNull V`.
  - fact: For `? extends @NonNull V`, the effective upper bound is `@NonNull V`. The method checks it for `@Nullable` only, then continues to the bound of `V`, `@Nullable Object`, and returns `NULLABLE`.
  - fact: The base has the same steps in its `getTypeNullnessForRead`. This change passes its result to method references through `getTypeNullnessHint`.
  - fact: `getTypeNullnessHint` (line 3944) and `upperBoundIsNullable` (GenericsUtils.java:383) both let an explicit `@NonNull` win. With `Map<String, @NonNull V>`, the head accepts the reference.
  - fact: A trial that returns `NONNULL` for a type variable annotated `@NonNull` before following any bound removes the four false diagnostics and keeps the ones for `Map<String, ? extends V>`. `MapNullableValuesTests`, `WildcardTests`, and `GenericMethodTests` pass with it.
- Reproducer:

  ```java
  // JSpecify mode, HandleWildcardGenerics=true
  interface Lookup<M, D extends @Nullable Object> { Object apply(M m, String k, D d); }
  static <W extends @Nullable Object> void use(Map<String, W> m, Lookup<Map<String, W>, W> f) {}

  <V extends @Nullable Object> void ref(Map<String, ? extends @NonNull V> m) {
    use(m, Map::getOrDefault); // current: referenced method returns @Nullable; expected: no diagnostic
  }
  <V extends @Nullable Object> void read(Map<String, ? extends @NonNull V> m) {
    if (m.containsKey("k")) {
      m.get("k").hashCode(); // current: dereferenced expression is @Nullable; expected: no diagnostic
    }
  }
  ```

- Proposed solution: Return `NONNULL` for a type variable whose use is explicitly `@NonNull` before following its upper bound.
- Retest: With wildcard handling enabled and `V extends @Nullable Object`, the reproducer gives no diagnostic for `Map<String, ? extends @NonNull V>` or for `Map<String, ? extends U>` with `U extends @NonNull V`, and still gives both for `Map<String, ? extends V>`.
- Disposition: extend_scope
- Follow-up: not filed

### F15 nit: The `targetType` parameter of `getFunctionalInterfaceMethodType` is described as coming "from javac attribution", but the caller passes the type NullAway computes with `groundTargetType` (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1965-1966` · Confidence: high

- Evidence:
  - fact: The only call passes `GenericsUtils.groundTargetType(targetType, state, config, handler)`.
  - fact: `groundTargetType` returns its input unchanged when wildcard handling is disabled, so the argument can still hold wildcards.
- Suggestion:

  ```java
     * @param targetType the method reference's target type, already converted by {@link
     *     GenericsUtils#groundTargetType}
  ```

- Retest: The `@param targetType` text tells a caller which conversion to apply before the call.

### F16 nit: "Unresolved type variables" does not say which type variables produce UNKNOWN (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3933-3936` · Confidence: medium

- Problem: Only an unsubstituted type variable with a nullable upper bound and no @NonNull on its use gives UNKNOWN; a type variable with a non-null bound gives FORCE_NONNULL. The nearby code already uses "unsubstituted" for such variables.
- Evidence:
  - fact: GenericsChecks.java:3943-3948 returns UNKNOWN only when upperBoundIsNullable(...) holds and the use has no non-null annotation, and FORCE_NONNULL otherwise.
  - fact: The same method's description says "unsubstituted type variable" (line 3926), as does getTypeNullnessForRead (lines 3953 and 3960).
  - fact: "Unresolved type variable" also appears at GenericsChecks.java:3666 and 3673. GenericsUtils.java:613 already uses "unresolved class type variables" for variables still to be instantiated from the receiver.
- Proposed solution: Say "unsubstituted type variables with a nullable upper bound" here, and use the same term in the comments at lines 3666 and 3673.
- Retest: The comments on getTypeNullnessHint, getMapValueNullnessHint, and getMapValueNullnessAtInvocation state that UNKNOWN is for a type variable with a nullable upper bound, and use one term for it.

### F17 nit: `HintExclusionChecker` throws at the first wrong hook call, so one broken exclusion hides the others (tests)

`nullaway/src/test/java/com/uber/nullaway/generics/MethodReferenceResolutionTests.java:77-80` · Confidence: high

- Problem: The source holds four independent exclusions, and the exception ends the compilation, so a failure names only the first one that broke.
- Evidence:
  - fact: With both `isVarArgs()` checks in `resolveMemberReference` disabled, each test reports only `Test::varargs`; `varargsTarget` is broken too and is not mentioned.
  - fact: With the checker changed to report a diagnostic and a supported `Test::fixed` line added, both tests pass at the reviewed head, and the same two-condition mutation lists both `Test::varargs` and the `VarargsFunction` target under "All errors".
- Reproducer:

  ```java
  // BUG: Diagnostic contains: hint hook called
  Function<Object, Object> fixedMethod = Test::fixed;
  Supplier<Test> constructor = Test::new;
  Function raw = Test::fixed;
  Function<Object, Object> varargsMethod = Test::varargs;
  VarargsFunction varargsTarget = Test::fixed;
  ```

- Proposed solution: Record the hook call and report it with `buildDescription(tree)` instead of throwing. A supported reference with a `// BUG: Diagnostic contains:` marker then also shows that the checker sees a call.
- Retest: With both `isVarArgs()` checks in `resolveMemberReference` disabled, the failure names both varargs lines.

### F18 nit: `checkGetOrDefaultWildcardValues` chooses the expected diagnostics with `handleWildcards ? … : ""`, so neither test shows what it expects (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/MapNullableValuesTests.java:57-66` · Confidence: high

- Problem: A reader has to apply two `replace` calls mentally to learn that the test with wildcard handling disabled expects no errors.
- Evidence:
  - fact: The source holds `// CALL_DIAGNOSTIC` and `// REFERENCE_DIAGNOSTIC`, and lines 58-65 replace them with a `// BUG:` marker or an empty string, depending on the flag.
- Proposed solution: Give each test its own source with literal markers, and keep only the compiler arguments in the helper.
- Retest: Each of the two tests shows its expected diagnostics, or their absence, as literals, and no condition selects them.

### F19 nit: `classCastMethodRefWithNonNullArgument` names one of its cases: it also tests nullable arguments, unbound references, and lambdas (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java:951` · Confidence: high

- Problem: When a nullable case fails, the report points at the wrong scenario. The other new `classCastMethodRefWith…` tests name an input but no outcome.
- Evidence:
  - fact: The source includes `invalidFunction()`, which returns `Function<@Nullable Object, String>`, and `invalidUnboundFunction()`, both with an expected error.
  - fact: `classCastMethodRefWithRawTarget`, `classCastMethodRefWithVarargsFunctionalInterface`, and `classCastMethodRefWithUnresolvedArgumentNullness` do not say whether an error is expected. `objectsToStringMethodRefReturnFollowsDefaultNullness` in the same file does state its rule.
- Proposed solution: Name the rule, for example `classCastMethodRefReturnFollowsArgumentNullness`, and add the outcome to the others, for example `classCastMethodRefWithRawTargetReturnsNullable`.
- Retest: The name covers every case in the source, and the names of the raw-target, varargs, and unresolved-argument tests state the outcome.

## Older than this change

### F21 major, pre-existing: A `@Contract("!null -> !null")` method reference is accepted for a type variable that can be null, and rejected for Guava's `Function`, whose parameter is modeled non-null (correctness,architecture)

`nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:200-223` (outside the diff) · Confidence: high

- Problem: In JSpecify mode a null passes through the reference and is dereferenced with no diagnostic. The library-model path in this change reports the same input (`String.class::cast` for `Function<T, String>`), so two references with the same contract get opposite answers.
- Evidence:
  - fact: In JSpecify mode, `call` and `crash` in the reproducer give no diagnostic at the base or at the head, with `HandleWildcardGenerics` on and off. `<T extends @Nullable Object> Function<T, String> f() { return String.class::cast; }` is reported at both.
  - fact: ContractHandler.java:206-222 reads `paramHasNullableAnnotation` and `getGenericMethodParameterNullness`. The latter checks only the annotations on the substituted type, so it returns `NONNULL` for an unannotated `T extends @Nullable Object`; the hook of this change returns `UNKNOWN` for it through `getTypeNullnessHint`.
  - fact: In the default mode, `com.google.common.base.Function<Object, String> f() { return Test::id; }` and `Lists.transform(list, Test::id)` report `referenced method returns @Nullable` at the base and at the head, although `NON_NULL_PARAMETERS` makes that parameter non-null (LibraryModelsHandler.java:978). The lambda `x -> Test.id(x)` is accepted.
  - fact: With a library model added that makes the parameter of an annotated interface nullable, `Test::id` is accepted for that interface at the head, and the lambda `x -> Test.id(x)` is reported.
  - fact: This change does not touch `ContractHandler`. The new Javadoc of `nullImpliesNullParameters` limits its claim: "The equivalence to {@code @Contract} does not currently extend to method references: contracts have more limited support for unbound references and generic inference", with a link to issue #1986. It names neither of these inputs.
  - fact: A trial in which this method asks one shared parameter-nullness method, which consults the models and then `getTypeNullnessHint`, and accepts only `FORCE_NONNULL`, gives the expected result for every input above. With F3 fixed as well, it also reports `T extends @Nullable Object & @Nullable Comparable<T>`, which is accepted at both revisions. `ContractsTests`, `Java8Tests`, `GenericMethodLambdaOrMethodRefArgTests`, `GenericMethodTests`, `WildcardTests`, and `MapNullableValuesTests` pass with it.
- Reproducer:

  ```java
  // JSpecify mode, @NullMarked
  @Contract("!null -> !null")
  static @Nullable String id(@Nullable Object s) { return s == null ? null : s.toString(); }
  static <T extends @Nullable Object> String call(T t) {
    Function<T, String> f = Test::id; // current: no diagnostic; expected: referenced method returns @Nullable
    return f.apply(t);
  }
  static int crash() { return call(null).length(); } // NullPointerException at run time

  // Default (non-JSpecify) mode
  com.google.common.base.Function<Object, String> guava() {
    return Test::id; // current: referenced method returns @Nullable; expected: no diagnostic
  }
  ```

- Proposed solution: Let `funcInterfaceParamIsNonNull` return true only when the parameter is known non-null, as decided by the method that F2 asks for: library models of the functional interface method first, then the annotation, then the substituted type. An undecided type variable is then not a guarantee.
- Retest: In JSpecify mode, a `@Contract("!null -> !null")` method reference is reported for `Function<T, String>` with `T extends @Nullable Object`, and accepted for `Function<@NonNull T, String>` and `Function<Object, String>`. In the default mode it is accepted for `com.google.common.base.Function<Object, String>`, also as an argument of `Lists.transform`, and still reported for an interface with `String apply(@Nullable Object value)`.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue #1808 was not available offline, so whether "Fixes #1808" covers every case the issue names was judged only from the commit messages and tests.
