# Review ledger: Apply conditional library return models to method references

5ba2b547cecb789fbd8371e37205edfdbba9fa03..2ad2feed93c5e583a46690ed3ca775cd94ee6056 · revision 2ad2feed93c5e583a46690ed3ca775cd94ee6056

Result: REQUEST_CHANGES (2 major, 7 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 1394 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 445 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (diff coverage 153/156 lines, 96/102 branches; 54 of 61 mutants killed, with cached PIT 1.30.2 in place of the pinned 1.30.0), family-sweep (return nullness of a method reference, root-cause finding F16); skipped: concurrency-lifecycle (no threads, locks, shared mutable state, or owned resources changed), security (no trust boundary, secret, or dependency changed), reliability (no timeout, retry, limit, or replaced mechanism changed), telemetry (no log record, metric, span, or message text changed), formats (no hand-written format changed), helm-charts (no Helm chart in the change), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: The text of issues #1808 and #1986 and the project wiki could not be read, so whether the change resolves the original report, and whether the wiki's pages on library models still hold, was not checked; The tests ran only on the default JDK and Error Prone version, so behavior on the other supported versions was not checked

## Findings without a class

### F1 major: Outside JSpecify mode, `Lists.transform(objects, String.class::cast)` is now rejected, because the hook reads the functional interface parameter's raw annotation and ignores library models of that parameter (correctness,architecture,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:257-260` · Confidence: high

- Problem: Every `Class::cast` reference passed as a Guava `Function` gets this false positive in the default mode, whatever the element type. The same gap has the opposite effect with `JSpecifyExperimental`: where a library model marks the interface parameter `@Nullable`, the change drops a correct error.
- Evidence:
  - fact: Compiled with `AnnotatedPackages=com.uber`, no JSpecify mode, Guava 33.6.0: the base accepts `Lists.transform`, `Iterables.transform`, `FluentIterable.transform`, and Guava's `Optional.transform` with `String.class::cast`. The head reports each: `referenced method returns @Nullable, but functional interface method com.google.common.base.Function.apply(Object) returns @NonNull`. The lambda is accepted at both.
  - fact: Outside JSpecify mode, `Nullness.isNullableAnnotation` treats Guava's `@ParametricNullness`, which `Function.apply` has on its parameter, as `@Nullable`. `LibraryModelsHandler.java:978` corrects that with a non-null model: `.put(methodRef("com.google.common.base.Function", "apply(F)"), 0)`.
  - fact: `NullAway.checkParamOverriding` applies such models to the interface method through `handler.onOverrideMethodInvocationParametersNullability`. The new hook does not, and neither does the default-parameter check for `getOrDefault` at `GenericsChecks.java:1942-1950`.
  - fact: With a library model that lists parameter 0 of `FI.apply(Object)` in `explicitlyNullableParameters()` and `JSpecifyExperimental=true`, the base reports `FI f = String.class::cast` (`referenced method returns @Nullable`) and the head does not. `map::getOrDefault` for an interface whose default parameter is modeled `@Nullable` loses its error in the same way. The equivalent lambdas are reported at both.
- Reproducer:

  ```java
  // default mode, AnnotatedPackages=com.uber
  static List<String> ref(List<Object> in) {
    // base: no error; head: "referenced method returns @Nullable"; expected: no error
    return Lists.transform(in, String.class::cast);
  }
  static List<String> lambda(List<Object> in) {
    return Lists.transform(in, x -> String.class.cast(x)); // no error, base and head
  }
  ```

- Proposed solution: The decision that goes wrong is whether the interface method may pass null at a determining position. Take it from the effective parameter nullness, after `onOverrideMethodInvocationParametersNullability` has applied the library models, for the hook and for the `getOrDefault` default parameter alike. Skipping annotations of unannotated interface methods is not enough: Guava 33.6.0 counts as annotated code, so the error stays.
- Retest: Outside JSpecify mode, `Lists.transform(in, String.class::cast)` and `FluentIterable.from(in).transform(String.class::cast)` on a `List<Object>` give no diagnostic, and `String.class::cast` for an annotated `String apply(@Nullable Object value)` is still reported. With `JSpecifyExperimental=true` and a library model that marks the interface parameter nullable, `String.class::cast` is reported, and so is `map::getOrDefault` for an interface whose default parameter is modeled nullable.

### F2 major: In JSpecify mode, a reference to any two-parameter `getOrDefault` on a `Map` subtype ignores the return nullness that method declares, so overloads and overrides that never return null are now rejected (compatibility,correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: This happens where the map's value type or the interface's default parameter is `@Nullable`. In the other direction, an overload declared `@Nullable` on a map with non-null values is now accepted as returning non-null.
- Evidence:
  - fact: Compiled the reproducer with `JSpecifyMode=true`: the base accepts `counts` and `neverNull` and reports `mayBeNull`; the head reports `counts` and `neverNull` and accepts `mayBeNull`. The unbound `Counts::getOrDefault` and `NeverNull::getOrDefault` are newly rejected too. `JSpecifyExperimental=true` gives the same results.
  - fact: The lambda `(k, d) -> m.getOrDefault(k, d)` for `counts` is accepted at the head. For `neverNull` the lambda is reported at the base and at the head, so there the change extends an existing false positive of direct calls to references.
  - fact: `NullabilityUtil.isMapMethod` (`NullabilityUtil.java:546-556`) checks the simple name, the parameter count, and that the owner is a subtype of `Map`. A hint other than `UNKNOWN` then replaces the declared return nullness (`NullAway.java:1407`).
  - fact: For `mayBeNull`, the lambda `(k, d) -> m.getOrDefault((int) k, d)` and the call `m.getOrDefault(1, "a").length()` are accepted at the base and the head, because `AccessPathNullnessPropagation.java:1154` uses the same `isMapMethod` test for calls. So the declared `@Nullable` return is the reference here, not the lambda.
- Reproducer:

  ```java
  // JSpecifyMode=true
  @NullMarked
  class C {
    static class Counts extends HashMap<String, @Nullable Integer> {
      int getOrDefault(String key, int fallback) { return fallback; }
    }
    static class NeverNull extends HashMap<String, @Nullable String> {
      @Override
      public String getOrDefault(@Nullable Object key, @Nullable String d) { return "x"; }
    }
    static class MayBeNull extends HashMap<String, String> {
      public @Nullable String getOrDefault(int key, String d) { return null; }
    }
    interface IntLookup { int get(String key, int fallback); }
    interface Lookup { String get(String key, String fallback); }
    interface IndexLookup { String get(int key, String fallback); }

    // current: "referenced method returns @Nullable"; expected: no error, as at the base
    IntLookup counts(Counts m) { return m::getOrDefault; }
    Lookup neverNull(NeverNull m) { return m::getOrDefault; }
    // current: no error; expected: "referenced method returns @Nullable", as at the base
    IndexLookup mayBeNull(MayBeNull m) { return m::getOrDefault; }
  }
  ```

- Proposed solution: The decision that goes wrong is which methods have a return determined by the map's value type and the default. That holds for `Map.getOrDefault(Object, V)` and for methods that override it, and among overrides in annotated code only where the declared return is still the value type variable. For every other method leave the hint `UNKNOWN`, so that the declared return applies. Excluding every annotated override is too much: `V getOrDefault(Object, V)` in a generic map class still depends on the type argument.
- Retest: In JSpecify mode, `counts` and `neverNull` of the reproducer and the unbound `Counts::getOrDefault` give no diagnostic, and `mayBeNull` is reported. Still reported for a non-null return: `map::getOrDefault` on a `Map<String, @Nullable String>`, and a reference to an override `V getOrDefault(Object, V)` in a generic map class instantiated with `@Nullable String`.

### F6 minor: The commit messages do not say that references such as `String.class::cast` that compiled cleanly are now reported when the interface parameter is `@Nullable` and the return is not (change-description)

no line · Confidence: high

- Problem: The commit messages present the change as removing false positives. The new errors are correct, but they reach users of the default mode and of JSpecify mode without `JSpecifyExperimental`, and the squash commit body will be written from this text.
- Evidence:
  - fact: Commit 6a501ec: "Nullable input types continue to produce nullable results." Its examples cover only stream pipelines and generic inference.
  - fact: Compiled the reproducer in the default mode and with `JSpecifyMode=true` alone: the base reports nothing; the head reports `referenced method returns @Nullable`.
- Reproducer:

  ```java
  interface G { String apply(@Nullable Object value); }
  // default mode; base: no error; head: "referenced method returns @Nullable"
  G g() { return String.class::cast; }
  ```

- Proposed solution: Say in the squash body that, in the default mode and in JSpecify mode, a reference to a method with a null-implies-null model is now reported when the interface parameter is `@Nullable` and the return is not, and quote the diagnostic.
- Retest: The description states that `G g() { return String.class::cast; }`, for a `G` with a `@Nullable` parameter and a non-null return, is now reported, and that earlier versions accepted it outside `JSpecifyExperimental`.

### F7 minor: The `getTypeNullnessHint` Javadoc says wildcards use their effective upper bound, but they do so only when `HandleWildcardGenerics` is enabled (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3925-3927` · Confidence: high

- Problem: A caller that trusts the text treats `FORCE_NONNULL` as a guarantee for a wildcard whose bound admits null.
- Evidence:
  - fact: `getTypeNullnessForRead` follows the wildcard bound only under `config.handleWildcardGenerics()`.
  - fact: With `JSpecifyMode=true` alone, the method returns `FORCE_NONNULL` for an uncaptured `? extends @Nullable Object` and `UNKNOWN` for a captured one, since a captured wildcard is a type variable with a nullable bound.
  - fact: The Javadoc of `LibraryModelsHandler.onMethodReferenceReturnNullnessHint` carries the condition: "when wildcard support is enabled".
- Suggestion:

  ```java
     * Determines whether a substituted input type guarantees a non-null value. When wildcard support
     * is enabled, wildcards and captured wildcards use the nullness of their effective upper bound.
     * Otherwise, an uncaptured wildcard is treated as non-null and a captured one like a type
     * variable. An unsubstituted type variable with a nullable upper bound leaves its nullness
     * unresolved unless its use is explicitly non-null.
  ```

- Retest: The Javadoc gives the result for `? extends @Nullable Object` with and without `HandleWildcardGenerics`, and both match the method.

### F8 minor: `ResolvedMethodReference` does not say when `qualifierType` is null (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:8-14` · Confidence: high

- Problem: A reader cannot tell that the value is absent for every static reference, and may take null for a failed resolution.
- Evidence:
  - fact: `GenericsChecks.resolveMemberReference` sets `qualifierType` only under `config.isJSpecifyMode() && !referencedMethod.isStatic()`, and takes it from `getTreeType`, which returns null for raw non-array types.
  - fact: The Javadoc of `resolveMemberReference` names only one case: "Outside JSpecify mode, uses declared method types and leaves the qualifier type unavailable."
- Proposed solution: Add an `@param qualifierType` line that names the cases: null outside JSpecify mode, for a static method, and for a bound reference whose qualifier type is raw.
- Retest: The record's Javadoc states each condition under which `qualifierType` is null, including a static reference in JSpecify mode.

### F9 minor: No test covers a `getOrDefault` receiver whose class extends a raw `Map`, and `diff-coverage: ignore` comments mark that reachable branch as an exception (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:54-56` · Confidence: high

- Problem: If the size check breaks, NullAway crashes on such code and the suite stays green.
- Evidence:
  - fact: The mutation report for the changed lines lists `removed conditional - replaced equality check with false` on `GenericsUtils.java:55` as survived, and the coverage report lists line 56 as not executed.
  - fact: With the check removed, compiling `call` or `reference` of the reproducer crashes the checker with `java.lang.IndexOutOfBoundsException: Index: 1, Size: 0`. At the head, `call` compiles without a diagnostic, and `reference` is reported, as its lambda is, because the interface may pass a null default.
  - fact: `AGENTS.md` reserves the marker for a line that is "intentionally unreachable or not worth testing".
- Reproducer:

  ```java
  // JSpecifyMode=true, JSpecifyExperimental=true
  static class RawSub extends HashMap {}

  void call(RawSub m) {
    m.getOrDefault("a", "b").hashCode(); // no diagnostic
  }
  BiFunction<String, @Nullable String, Object> reference(RawSub m) {
    // BUG: Diagnostic contains: referenced method returns @Nullable
    return m::getOrDefault;
  }
  ```

- Proposed solution: Drop the markers on the size check and the return once the tests cover them.
- Retest: JSpecify-mode tests pass a receiver whose class extends a raw `Map` to a direct `getOrDefault` call and to a `getOrDefault` method reference, and both fail when the `getTypeArguments().size() != 2` check is removed.

### F10 minor: No test references a method whose library model lists more than one determining parameter (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:251-272` · Confidence: high

- Problem: An implementation that looks only at the first listed parameter passes the tests, and would accept a reference that can return null when a user's model lists two parameters.
- Evidence:
  - fact: `LibraryModels.java:102-104`: "The model guarantees a non-null return when all listed arguments are non-null; otherwise the return may be null."
  - fact: With a `break` added after `LibraryModelsHandler.java:270`, the method-reference, library-model, contract, and `Java8Tests` tests of `:nullaway` still pass (134 tests).
  - fact: Each of the four built-in entries of `NULL_IMPLIES_NULL_PARAMETERS` lists one parameter, and `TestLibraryModels.nullImpliesNullParameters()`, which the `:nullaway` tests can use, returns `ImmutableSetMultimap.of()`.
- Reproducer:

  ```java
  // modeled as null-implies-null on parameters 0 and 1:
  //   static @Nullable String pick(@Nullable String a, @Nullable String b)
  BiFunction<String, String, String> bothNonNull() {
    return Lib::pick; // no diagnostic
  }
  BiFunction<@Nullable String, String, String> firstNullable() {
    // BUG: Diagnostic contains: referenced method returns @Nullable
    return Lib::pick;
  }
  BiFunction<String, @Nullable String, String> secondNullable() {
    // BUG: Diagnostic contains: referenced method returns @Nullable
    return Lib::pick;
  }
  ```

- Proposed solution: Add a two-parameter method to `TestLibraryModels.nullImpliesNullParameters()` and reference it as in the reproducer.
- Retest: A test in JSpecify mode references a method modeled on two parameters and fails when only the first listed parameter is examined, and when only the last one is.

### F11 nit: The `onMethodReferenceReturnNullnessHint` Javadoc names only a "declaration-level" `@Nullable`, but a type-use `@Nullable` on the parameter also produces `HINT_NULLABLE` in every mode (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:225-229` · Confidence: high

- Evidence:
  - fact: `Java8Tests.classCastMethodReferenceUsesTypeUseParameterNullness` expects the error for `String apply(@Nullable Object value)` with the JSpecify annotation outside JSpecify mode.
- Suggestion:

  ```java
     * <p>A determining parameter that is itself annotated {@code @Nullable}, by a declaration or a
     * type-use annotation, produces {@code HINT_NULLABLE}. In JSpecify mode, a nullable substituted
     * parameter type does too, using effective upper bounds for wildcards and captured wildcards when
     * wildcard support is enabled. Otherwise, parameters are treated as non-null, except that a type
     * variable with a nullable upper bound leaves its nullness unresolved unless its use is
     * explicitly {@code @NonNull}.
  ```

- Retest: The Javadoc gives `HINT_NULLABLE` for a parameter declared `@org.jspecify.annotations.Nullable Object` outside JSpecify mode.

### F12 nit: In JSpecify mode, `checkOverriding` now resolves the same method reference twice and looks up its functional interface type once more (simplicity)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1392-1402` · Confidence: high

- Evidence:
  - fact: `checkOverriding` calls `getOverridingMethodReturnNullness` at `NullAway.java:1326` and then `checkParamOverriding`, which calls `resolveMemberReference` for the same reference at line 868. The base resolved it once.
  - fact: The lookup with its `ASTHelpers.getType` fallback at lines 1392-1396 repeats lines 853-856 and 1332-1336.
- Proposed solution: Compute the functional interface type and the `ResolvedMethodReference` once in `checkOverriding`, and pass them to the return check, the message, and `checkParamOverriding`.
- Retest: `checkOverriding` causes at most one `resolveMemberReference` call per method reference.

### F13 nit: Nothing reads the `functionalInterfaceMethod` component of `ResolvedMethodReference`; remove it (simplicity)

`nullaway/src/main/java/com/uber/nullaway/ResolvedMethodReference.java:15` · Confidence: high

- Evidence:
  - fact: A search of the repository's Java sources for `functionalInterfaceMethod()` finds no call. The only constructor call is at `GenericsChecks.java:1920`.
- Retest: Every component of `ResolvedMethodReference` has a reader.

## Class C1: The `nullImpliesNullParameters` Javadoc promises more for method references than the hint decides

Root cause: The paragraph on method references states without limits that interface parameter types stand in for the call arguments, while the hint ignores type arguments outside JSpecify mode and leaves type variables with a nullable bound unresolved.

### F3 minor: A modeled method reference is still rejected where its determining input is a type variable with a nullable bound, although the equivalent lambda passes and the `nullImpliesNullParameters` Javadoc promises the model applies (correctness,architecture,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:535-540` · Confidence: high

- Problem: With `JSpecifyExperimental`, this affects every generic method that infers the input type in the same call, such as Guava's `Lists.transform` or `Collectors.toMap`. In JSpecify mode it also affects `o::orElse` returned as `Function<T, T>`. `Stream.map` works because its receiver already fixes the input type.
- Evidence:
  - fact: Compiled at the head with `JSpecifyMode=true` and `JSpecifyExperimental=true`: `transform` in the reproducer, `Lists.transform(in, String.class::cast)`, and `Collectors.toMap(k -> k, String.class::cast)` report an inference failure. `bi("k", "d", map::getOrDefault).length()`, with `bi` generic in both inputs and the result, reports a dereference of a `@Nullable` expression. The lambda forms report nothing.
  - fact: With the same flags, `m::getOrDefault` on a `Map<String, V>`, for `<V extends @Nullable Object>`, returned as an interface `V apply(String k, V d)`, is reported (`referenced method returns @Nullable`), and `(k, d) -> m.getOrDefault(k, d)` is accepted. The base gives the same results.
  - fact: The base reports the same errors, plus a second one on each `Class::cast` reference that the change removes. The change does not make these cases worse.
  - fact: `getTypeNullnessHint` returns `UNKNOWN` for such a type variable (`GenericsChecks.java:3943-3947`). Both consumers then keep the unconditional `@Nullable` return: `GenericsUtils.java:536` in inference and `NullAway.java:1407` in the override check.
  - fact: `LibraryModels.java:112-113` states without a limit: "The model also applies to method references: the parameter types of the functional interface method stand in for the call arguments." Commit 6a501ec claims to honor the models when "inferring generic type arguments", "matching the equivalent lambda".
  - fact: The sentence in `LibraryModels` also omits two exclusions that the `Handler.onMethodReferenceReturnNullnessHint` Javadoc and commit 6a501ec name: raw interface types and varargs methods. With the same flags, `Function f = String.class::cast` with a raw `Function`, and `String.class::cast` for `String apply(Object... o)`, are reported at the base and the head; the lambdas are accepted.
- Reproducer:

  ```java
  // JSpecifyMode=true, JSpecifyExperimental=true
  static <F extends @Nullable Object, R extends @Nullable Object> List<R> transform(
      List<F> in, Function<? super F, ? extends R> f) { throw new RuntimeException(); }

  List<String> ref(List<Object> in) {
    // current: "inference failure: type variable R constrained to be both @NonNull and @Nullable"
    return transform(in, String.class::cast); // expected: no error
  }
  List<String> lambda(List<Object> in) {
    return transform(in, x -> String.class.cast(x)); // no error
  }
  <T extends @Nullable Object> Function<T, T> orElse(Optional<T> o) {
    return o::orElse; // current: "referenced method returns @Nullable"; x -> o.orElse(x) is accepted
  }
  ```

- Proposed solution: Narrow the claim in this change: say in the `nullImpliesNullParameters` Javadoc and in the description that a reference keeps its nullable return while a determining parameter type is a type variable with a nullable bound, including one inferred by the same call. Name raw interface types and varargs methods in that Javadoc as excluded too. The handling of type variables belongs in the follow-up that F16 describes: there, the return has to depend on the input type, so that the constraint solver and the override check decide both together. Dropping the return constraint for `UNKNOWN` is not enough, because a nullable input would then infer a non-null result.
- Retest: Either the Javadoc and the description name the limitation for type variables with a nullable bound, or the handling exists: `transform(in, String.class::cast)`, `bi("k", "d", map::getOrDefault).length()` on a `Map<String, String>`, `m::getOrDefault` on a `Map<String, V>` as `V apply(String, V)`, and `o::orElse` as `Function<T, T>` give no diagnostic, while `transform` on a `List<@Nullable Object>` returned as `List<String>` and `String.class::cast` as `Function<T, String>` are still reported. The `nullImpliesNullParameters` Javadoc also names raw interface types and varargs methods as excluded, unless references to them match the lambda.

### F5 minor: The `nullImpliesNullParameters` Javadoc does not say that generic nullness of the functional interface counts only in JSpecify mode (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:112-116` · Confidence: high

- Problem: A library-model author reads that a nullable type argument makes the reference nullable in every mode. In the default mode such a reference is accepted, and the `input.map(String.class::cast)` example has no element nullness to preserve.
- Evidence:
  - fact: `LibraryModelsHandler.java:261-263` skips the type check when `!config.isJSpecifyMode()`.
  - fact: `Java8Tests.methodReferenceIgnoresGenericNullnessOutsideJSpecifyMode` pins that `F<@Nullable Object, String>` accepts `String.class::cast` in the default mode.
- Proposed solution: State in this paragraph that outside JSpecify mode only an annotation on the interface method's own parameter counts, and that the `input.map(...)` example applies to JSpecify mode.
- Retest: The Javadoc of `nullImpliesNullParameters` lets a reader decide, without the code, whether `F<@Nullable Object, String> f = String.class::cast` is reported in each mode.

## Class C2: `getOrDefault` references do not follow the rule for map values that direct calls use

Root cause: Direct calls take the map value as non-null outside JSpecify mode and for a raw map, so the default decides, while the reference hint is skipped or left unknown in both cases.

### F4 minor, pre-existing: Outside JSpecify mode, `map::getOrDefault` with a `@Nullable` default is accepted as returning non-null, although the lambda is reported (correctness,change-reach,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1908-1918` · Confidence: high

- Problem: The change makes `Class::cast`, `Optional::orElse`, and `Objects::toString` references honor a `@Nullable` interface parameter in this mode, which leaves `getOrDefault` as the exception.
- Evidence:
  - fact: Compiled without JSpecify mode: base and head both accept `m::getOrDefault` and the unbound `Map::getOrDefault` and report both lambdas. The head newly reports `Objects::toString` for `String apply(Object k, @Nullable String d)`.
  - fact: `AccessPathNullnessPropagation.java:1155-1156` states the rule for direct calls: "Outside JSpecify mode map values are assumed non-null, so only the default matters."
- Reproducer:

  ```java
  // default mode
  interface Lookup { String get(String key, @Nullable String defaultValue); }
  Lookup ref(Map<String, String> m) {
    return m::getOrDefault; // current: no error; expected: "referenced method returns @Nullable"
  }
  Lookup lambda(Map<String, String> m) {
    return (k, d) -> m.getOrDefault(k, d); // reported
  }
  ```

- Proposed solution: Compute the `getOrDefault` hint in both modes. Outside JSpecify mode, take the map value as non-null and let the nullness of the interface's default parameter decide.
- Retest: Outside JSpecify mode, `m::getOrDefault` and the unbound `Map::getOrDefault` are reported for an annotated interface with a `@Nullable` default parameter and a non-null return, and accepted where that parameter is non-null.
- Disposition: extend_scope
- Follow-up: not filed

### F18 minor, pre-existing: With `JSpecifyExperimental`, `m::getOrDefault` on a raw `Map` is rejected as returning `@Nullable`, although the direct call and the lambda are accepted (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3676-3681` · Confidence: high

- Evidence:
  - fact: Compiled the reproducer with `JSpecifyMode=true` and `JSpecifyExperimental=true`: the reference is reported as `referenced method returns @Nullable`, and the lambda is accepted. A receiver whose class extends a raw `HashMap` gives the same results, and so does the base for both.
  - fact: For an unavailable value type, this method returns `UNKNOWN`. `getMapValueNullnessAtInvocation` maps that to non-null for a direct call, while `NullAway.java:1407` falls back to the declared `@Nullable` return for a reference.
  - fact: With `getMapValueNullnessHint` returning `FORCE_NONNULL` for an unavailable value type, the raw `Map` and the subclass of a raw `HashMap` are both accepted, both are still reported for a `@Nullable` default, and direct calls do not change.
- Reproducer:

  ```java
  // JSpecifyMode=true, JSpecifyExperimental=true
  interface Bi<P extends @Nullable Object, Q extends @Nullable Object, R extends @Nullable Object> {
    R apply(P p, Q q);
  }
  Bi<String, String, Object> ref(Map m) {
    return m::getOrDefault; // current: "referenced method returns @Nullable"; expected: no error
  }
  Bi<String, String, Object> lambda(Map m) {
    return (k, d) -> m.getOrDefault(k, d); // no error
  }
  ```

- Proposed solution: The decision that goes wrong is the value nullness of a raw map. Treat it as non-null in `getMapValueNullnessHint`, as direct calls already do, so that the default alone decides, and change its Javadoc to match. Keep `UNKNOWN` for a value type that is an unresolved type variable.
- Retest: With `JSpecifyExperimental=true`, `m::getOrDefault` as `Bi<String, String, Object>` gives no diagnostic for a raw `Map` and for a class that extends a raw `HashMap`, and is reported for both as `Bi<String, @Nullable String, Object>`.
- Disposition: extend_scope
- Follow-up: not filed

## Older than this change

### F14 major, pre-existing: In JSpecify mode, `b::get` on a `Box<@Nullable String>` is accepted where the interface returns non-null, because the override check ignores the referenced method's substituted return type (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1400-1407` · Confidence: high

- Problem: Any reference whose return type is a type variable instantiated with a `@Nullable` type loses the error that the lambda gets, so a null reaches code that relies on a non-null result. `getOrDefault` is the only method handled.
- Evidence:
  - fact: Compiled the reproducer with `JSpecifyMode=true`, with and without `JSpecifyExperimental=true`: `() -> b.get()` is reported (`returning @Nullable expression from method with @NonNull return type`), and `b::get` is not. The base gives the same results.
  - fact: Also accepted at the base and the head: `b::get` passed as an argument to `take(Sup<String>)`, the unbound `Box::get` as `Fn<Box<@Nullable String>, String>`, `b::get` where `b`'s type extends `Box<@Nullable String>`, and `C::<@Nullable String>same` for `static <T extends @Nullable Object> T same(T t)`. The lambda of each is reported when its parameter types are explicit.
  - fact: `NullAway.java:1388` starts from `getMethodReturnNullness`, which reads only the declaration's annotation and models. Line 1407 falls back to it although `resolvedReference.methodType()`, resolved four lines above, holds the return type after substitution.
  - fact: Generic inference uses the substituted type: `run(b::get).length()`, for a generic `run` that returns the reference's result, is reported at both revisions.
  - fact: Counting every `@Nullable` on the resolved return type is too much: with that change applied to the fallback, `C::m1` as `Fn<String, String>` is newly reported for a `@Nullable String m1(String)` that a `nonNullReturns` library model corrects. Limited to methods whose declared return type is a type variable, the change reports every reference named here and leaves `m1` accepted.
- Reproducer:

  ```java
  // JSpecifyMode=true
  @NullMarked
  class C {
    interface Box<T extends @Nullable Object> { T get(); }
    interface Sup<R extends @Nullable Object> { R get(); }

    Sup<String> ref(Box<@Nullable String> b) {
      return b::get; // current: no error; expected: "referenced method returns @Nullable"
    }
    Sup<String> lambda(Box<@Nullable String> b) {
      return () -> b.get(); // reported
    }
  }
  ```

- Proposed solution: The decision that goes wrong is the fallback for a reference without a hint. In JSpecify mode, it should also count the return as nullable where the declared return type is a type variable and its substitution is `@Nullable`. The condition on the declared type is needed: without it, the check overrules `nonNullReturns` models.
- Retest: In JSpecify mode, `b::get` on `Box<@Nullable String>` as `Sup<String>` is reported, and so are the unbound `Box::get` as `Fn<Box<@Nullable String>, String>`, `b::get` for a `b` whose type extends `Box<@Nullable String>`, and an explicit `C::<@Nullable String>same`. `b::get` on `Box<String>` as `Sup<String>`, and on `Box<@Nullable String>` as `Sup<@Nullable String>`, give no diagnostic. A `@Nullable String m1(String)` listed in `nonNullReturns()` is still accepted as `Fn<String, String>`.
- Disposition: follow_up
- Follow-up: not filed

### F15 major, pre-existing: A `@Contract("!null -> !null")` reference passed as a Guava `Function` is rejected outside JSpecify mode, because `ContractHandler` ignores library models of the interface parameter (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:206-222` (outside the diff) · Confidence: high

- Problem: The equivalent lambda is accepted. In the other direction, where a library model marks the interface parameter `@Nullable`, the contract is applied although the interface may pass null, and a correct error is lost.
- Evidence:
  - fact: Compiled the reproducer with `AnnotatedPackages=com.uber`, no JSpecify mode, Guava on the class path: `ref` is reported as `referenced method returns @Nullable, but functional interface method com.google.common.base.Function.apply(String) returns @NonNull`. `FluentIterable.from(in).transform(C::trim)` is reported as well; both lambdas are accepted. The base gives the same results.
  - fact: With a library model that lists parameter 0 of `FI.apply(Object)` in `explicitlyNullableParameters()`, a `@Contract("!null -> !null")` reference as `FI` is accepted at the base and the head in all modes; the lambda is reported.
  - fact: The Javadoc of `funcInterfaceParamIsNonNull` says that it "mirrors how `NullAway#checkParamOverriding` computes the nullness of the parameters". That method also applies `handler.onOverrideMethodInvocationParametersNullability`; this one does not.
  - fact: `LibraryModelsHandler.java:257-260`, added by this change, decides the same question with the same omission for library-modeled methods.
- Reproducer:

  ```java
  // default mode, AnnotatedPackages=com.uber
  @Contract("!null -> !null")
  static @Nullable String trim(@Nullable String s) { return s == null ? null : s.trim(); }

  static List<String> ref(List<String> in) {
    // current: "referenced method returns @Nullable"; expected: no error
    return Lists.transform(in, C::trim);
  }
  static List<String> lambda(List<String> in) {
    return Lists.transform(in, s -> trim(s)); // no error
  }
  ```

- Proposed solution: The decision that goes wrong is whether the interface method may pass null at a position. Take it from the effective parameter nullness, after `onOverrideMethodInvocationParametersNullability` has applied the library models, computed in one place that library-modeled references use too.
- Retest: Outside JSpecify mode, `Lists.transform(in, C::trim)` and `FluentIterable.from(in).transform(C::trim)` give no diagnostic. A `!null -> !null` reference is reported for an interface whose parameter is annotated `@Nullable`, and for one whose parameter only a library model marks nullable.
- Disposition: follow_up
- Follow-up: not filed

### F16 major, pre-existing: The override check, generic inference, and the contract handler each compute a method reference's return nullness from different inputs, so a reference and its lambda can get different verdicts (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1899-1919` · Confidence: high

- Problem: Each place reads only some of the inputs: the interface parameter's annotation, its type argument, library models of it, contracts, the declared return, and the substituted return. The result is both false errors and missed ones, and a fix at one place leaves the others wrong.
- Evidence:
  - fact: Verdicts that differ from the lambda at the base and the head: a `@Contract("!null -> !null")` reference in `Lists.transform` (library model of the interface parameter ignored), `b::get` on `Box<@Nullable String>` (substituted return ignored in the override check), and a method with a declaration `@Nullable` passed to a generic method (declaration annotation ignored in inference).
  - fact: The base already computes the answer separately in `NullAway.getMethodReturnNullness`, `GenericsUtils.processMethodRefTypeRelations`, and `ContractHandler`. The new hook gives the first two a shared hint for conditional library models and `getOrDefault` only.
  - fact: `UNKNOWN` stands for no model, for a raw map, and for an unresolved type variable, and each consumer (`NullAway.java:1407`, `GenericsUtils.java:536`) replaces it with its own notion of the declared return.
  - fact: `ContractHandler.java:182` reports its answer through `setComputedNullness`, which only the override check reads. `ContractsTests.java:464-465` already plans part of this: "Pin current behavior until contract and library-model return-nullness handling are unified", with a link to issue #1986.
- Proposed solution: In a follow-up, let `resolveMemberReference` compute the return nullness once, and let the override check and inference use only that result. It needs:
  
  - the effective nullness of each interface parameter: its annotation, its substituted type, then `onOverrideMethodInvocationParametersNullability`;
  - the conditional rules evaluated on it: library models, contracts, and `getOrDefault` only where the method keeps the contract of `Map.getOrDefault`;
  - otherwise, the declared return with its models, where a `nonNullReturns` model wins, combined with a `@Nullable` that a type argument puts on a type-variable return.
  
  The result has to distinguish a return that depends on an unresolved type variable, which inference must tie to the input type, from one that no rule covers.
  
  Sites that are wrong now: `handlers/LibraryModelsHandler.java:235`, `handlers/LibraryModelsHandler.java:582`, `handlers/contract/ContractHandler.java:200`, `generics/GenericsChecks.java:1847`, `generics/GenericsChecks.java:1934`, `generics/GenericsChecks.java:3676`, `generics/GenericsChecks.java:3936`, `generics/GenericsUtils.java:534`, `NullAway.java:1384`. Sites that are right: `NullAway.java:1142`, `NullAway.java:1326`, `handlers/CompositeHandler.java:109`, `handlers/LibraryModelsHandler.java:205`, `handlers/RestrictiveAnnotationHandler.java:147`, `handlers/LombokHandler.java:79`, `handlers/StreamNullabilityPropagator.java:552`, `generics/GenericsChecks.java:1992`, `dataflow/AccessPathNullnessPropagation.java:1196`. All paths are below `nullaway/src/main/java/com/uber/nullaway/`.
  
  This change does not need it: F1, F2, F4, and F18 have local fixes. F14, F15, F17, and the type-variable handling of F3 are what the follow-up corrects.
- Retest: The reference and the lambda with the same explicit parameter types give the same verdict, as a returned value and as an argument of a generic method, for each of these: a `!null -> !null` contract method as a Guava `Function` and in `Stream.map`; `b::get` on `Box<@Nullable String>`; a method with a declaration `@Nullable`; a `@Nullable` method that a `nonNullReturns` model corrects; `o::orElse` as `Function<T, T>` for a `T` with a nullable bound.
- Disposition: follow_up
- Follow-up: not filed

### F17 minor, pre-existing: Generic inference reads a method reference's return nullness from type-use annotations only, so `run(C::decl, "a")` is rejected where `decl` has a declaration `@Nullable`, although the lambda passes (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsUtils.java:534-540` · Confidence: high

- Problem: Inference and the override check then disagree about one reference: inference takes the return as non-null, and the override check reports it as nullable. A method that a `nonNullReturns` library model corrects fails the opposite way: inference keeps its `@Nullable`.
- Evidence:
  - fact: Compiled the reproducer with `JSpecifyMode=true`, with and without `JSpecifyExperimental=true`: `ref` is reported as `referenced method returns @Nullable, but functional interface method Fn.apply(String) returns @NonNull`; `lambda` is accepted. With the JSpecify `@Nullable` on the method, the reference is accepted. The base gives the same results.
  - fact: The unbound reference to an instance method with `@javax.annotation.Nullable` is rejected in the same way, and its lambda is accepted.
  - fact: With a library model that lists a `@Nullable String m1(String)` in `nonNullReturns()`, `run(C::m1, "a").length()` is reported as a dereference of a `@Nullable` expression at the base and the head; the lambda is accepted.
  - fact: `LibraryModelsHandler.onOverrideMethodType` (`LibraryModelsHandler.java:582`) applies `nullableReturns` to the method type and no `nonNullReturns`. The override check asks `getMethodReturnNullness`, which covers declaration annotations and both kinds of model.
- Reproducer:

  ```java
  // JSpecifyMode=true
  @NullMarked
  class C {
    interface Fn<P extends @Nullable Object, R extends @Nullable Object> { R apply(P p); }
    static <P extends @Nullable Object, R extends @Nullable Object> R run(Fn<P, R> f, P p) {
      return f.apply(p);
    }
    static @javax.annotation.Nullable String decl(String s) { return null; }

    // current: "referenced method returns @Nullable"; expected: no error
    @Nullable String ref() { return run(C::decl, "a"); }
    @Nullable String lambda() { return run(x -> C.decl(x), "a"); } // no error
  }
  ```

- Proposed solution: The decision that goes wrong is the return nullness that inference uses where no hint applies. It should be non-null where a `nonNullReturns` model covers the method, and otherwise nullable where the declaration, a `nullableReturns` model, or the substituted return type is nullable. Copying the override check's answer is not enough: it is non-null for `b::get` on a `Box<@Nullable String>`, which inference gets right today.
- Retest: In JSpecify mode, `run(C::decl, "a")` returned as `@Nullable String` gives no diagnostic for a static method and for an unbound instance method annotated `@javax.annotation.Nullable`, and `run(C::decl, "a").length()` is still reported. `run(C::m1, "a").length()` gives no diagnostic where a `nonNullReturns` model covers `m1`.
- Disposition: follow_up
- Follow-up: not filed
