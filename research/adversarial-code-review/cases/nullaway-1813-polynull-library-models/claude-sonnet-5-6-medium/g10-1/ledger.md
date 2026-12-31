# Review ledger: local:repo@e28cc72601f15d61b7e5cf364fc5a6ca7a30430d

local:repo@e28cc72601f15d61b7e5cf364fc5a6ca7a30430d · revision e28cc72601f15d61b7e5cf364fc5a6ca7a30430d

Result: REQUEST_CHANGES (10 major, 18 minor, 8 nit)
Axes run: intent-scope (group-2, profile medium), correctness (single, profile medium, plus read-gap shard gap-1; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium, plus read-gap shard gap-2; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (cribro diff coverage and mutation on :nullaway), family-sweep (f1 (uses where PolyNull nullness takes effect), root cause F1; f2 (target nullness in inference), root cause F6); skipped: problem-fit (no description claims a benefit to users and no feature request is linked), concurrency-lifecycle (no threads, locks, shared state across threads, shutdown, or resource ownership changed), security (no trust boundary, secret, or dependency changed), formats (no hand-written configuration format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed); failed: none

## Class C1: PolyNull drops the fixed nullness for uses its inference does not cover

Root cause: The fixed nullable models and the parameter check are removed or relaxed per method, for every use, while inference computes and applies a replacement only for some uses (F1).

### F1 major: PolyNull drops a modeled method's fixed nullable return and parameter check for every use, so uses with no correct inferred result, such as `orElseGet` with wildcard handling off or on a raw `Optional`, no longer report nulls. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1566-1569` · Confidence: high

- Problem: With only `JSpecifyMode` and `JSpecifyJDKModels` (`HandleWildcardGenerics` is off unless `JSpecifyExperimental` is set), a null dereference or a null stored in a `@NonNull` field passes silently. With the experimental options on, `var x = o.orElseGet(s); x.hashCode();` on a raw `Optional o` and raw `Supplier s` is silent too. The base reports all of these. Models are removed and parameters relaxed per method, at model load and at lookup, while the replacement nullness exists only for the uses where inference runs and can see the bounds it needs.
- Evidence:
  - fact: With `-XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true`, the base reports the field assignment, the dereference, the lambda case and the `var` case. The head reports only `returning @Nullable expression` on the `() -> null` lambda body, and nothing for the other three. Run as a NullAway compilation test with `./gradlew :nullaway:test`.
  - fact: Adding `-XepOpt:NullAway:HandleWildcardGenerics=true` at the head restores diagnostics on all four. `WarnOnGenericInferenceFailure=true` does not.
  - fact: At the head, keeping the fixed nullable return models (no `removePolyNullReturnModels` on `nullableReturns`, no `hasPolyNullReturn` check) restores the base diagnostics in this setup.
  - inference: With wildcard handling off, the solver apparently ignores the `Supplier<? extends T>` bound where the PolyNull variable sits, infers non-null, and the fixed `@Nullable` return that would have covered this is gone.
  - fact: Removal and relaxation take no account of the use: LibraryModelsHandler.java:186, 1585, 1602, 1617, 1823, 1841, 1872 and 1894 depend on the method only. Application is per use: GenericsChecks.java:3514 applies PolyNull to method invocations only, 3278 skips it after a failed generic inference, and 1983 and 2863 (method references, overrides) never apply it.
  - fact: `void d(Optional o, Supplier s) { var x = o.orElseGet(s); x.hashCode(); }` reports `dereferenced expression 'x' is @Nullable` at base 3b3a34b2 and nothing at head (NullAway compilation test, JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true).
  - inference: `nullImpliesNullParameters` (LibraryModelsHandler.java:1872-1885) returns nothing whenever the method has a PolyNull return, so a custom model's conditional return is also lost for invocations where inference gives no result. Read, not run.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  String field = "";
  void t(Optional<String> o, Supplier<@Nullable String> s) {
    field = o.orElseGet(s);    // base: error; head: none
    o.orElseGet(s).hashCode(); // base: error; head: none
    var x = o.orElseGet(s);
    x.hashCode();              // base: error; head: none
  }

  // with JSpecifyExperimental=true as well, raw types:
  void d(Optional o, Supplier s) {
    var x = o.orElseGet(s);
    x.hashCode();              // base: error; head: none
  }
  ```

- Proposed solution: Compute the modeled method type for a given use (invocation, constructor call, method reference, override) in one place in GenericsChecks. A use either has the resolved PolyNull nullness at every modeled location, or keeps the fixed models and ordinary parameter checks. A use also counts as unresolved where inference cannot see the bound that carries the variable (wildcard handling off, raw receiver), since it then succeeds with a wrong non-null answer. Every consumer takes parameter and return nullness from that place, and model loading and lookup stop removing or relaxing anything by method alone. An inherited model also must not override an annotated override's declared nullness (F5).
  
  Sites, under nullaway/src/main/java/com/uber/nullaway/. Wrong today: handlers/LibraryModelsHandler.java:186 (parameter relaxation), :1602 (removePolyNullParameterModels), :1617 (removePolyNullReturnModels), :1823 (hasNullableReturn/hasNonNullReturn), :1841 (parameterModelsWithoutPolyNull), :1872 (nullImpliesNullParameters), :1924 (polyNullLocations, inherited lookup); NullAway.java:881 (method-reference parameter check), :936 (override parameter check), :2260 (argument check); generics/GenericsChecks.java:1983 (method references), :3278 (skip after failed inference), :3514 (invocations only), :3550 (applyPolyNullModel); librarymodel/NestedTypePathUpdater.java:158 (captured types).
  
  Right today, but consumers of the same answer: handlers/LibraryModelsHandler.java:520, :538, :1527, :1585, :1894; handlers/CompositeHandler.java:382; NullAway.java:3014; dataflow/CoreNullnessStoreInitializer.java:156; dataflow/AccessPathNullnessPropagation.java:1321; generics/GenericsChecks.java:207, :1345, :1546, :1600, :2863, :3165.
- Retest: With only JSpecifyMode and JSpecifyJDKModels, each of the three statements is reported; so is `return o.orElseGet(s);` from a method with a non-null return type. With the experimental options on, the raw-receiver `var x = o.orElseGet(s); x.hashCode();` is reported. A method with both a PolyNull return and a null-implies-null-return model still has its nullable result reported where inference gives no result.

### F2 major: Method references to PolyNull-modeled methods lose null checks: `o::orElseGet` with a nullable supplier, and a reference whose PolyNull parameter accepts null while its result stays non-null, are no longer reported. (change-reach,intent-scope)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3519-3522` · Confidence: high

- Problem: Both are regressions that the base reports: a null reaches callers of the functional interface, whose result is typed non-null. The first affects the built-in `Optional.orElseGet` model. The second needs a custom model with a top-level PolyNull parameter.
- Evidence:
  - fact: Base: `Function<Supplier<@Nullable String>, String> f = o::orElseGet;` reports `referenced method returns @Nullable, but functional interface method ... returns @NonNull`, with and without `JSpecifyExperimental`. Head: no diagnostic. Run as a NullAway compilation test.
  - fact: `applyPolyNullModel` is called only where the tree is a `MethodInvocationTree`.
  - fact: A `map::computeIfAbsent` reference with a nullable-returning mapping function is reported by neither base nor head.
  - fact: NullAway.java:881 takes the referenced method's parameter nullness from the handler, and LibraryModelsHandler.java:186-187 sets NULLABLE for every top-level PolyNull parameter.
  - fact: Run with JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true and the test library models: `b` of the reproducer, `base::generic` assigned to `BiFunction<Supplier<Object>, @Nullable Object, Object>`, and passing `PolyNullMethods::genericFirst` as an argument of the first type get no diagnostic at head. At base, with the same library classes marked @NullMarked, each reports `parameter ... of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable`.
- Reproducer:

  ```java
  // with JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true and the test library models
  void a(Optional<String> o, Supplier<@Nullable String> sup) {
    Function<Supplier<@Nullable String>, String> f = o::orElseGet; // base: error; head: none
    f.apply(sup).hashCode();
  }
  void b() {
    BiFunction<@Nullable Object, Supplier<Object>, Object> g =
        PolyNullMethods::genericFirst;                              // base: error; head: none
    g.apply(null, () -> new Object()).hashCode();
  }
  ```

- Proposed solution: Fixed by the change F1 asks, which treats a method reference as a use that either gets the PolyNull nullness on both its parameters and its return or keeps the fixed models and ordinary checks. If F1 is deferred, this is deferred with it.
- Retest: Each assignment in the reproducer is reported, also when the reference (`o::orElseGet`, `PolyNullMethods::genericFirst`, or `base::generic`) is passed as a method argument of that functional type.

### F3 major: A nullable result of `orElseGet`/`computeIfAbsent` is no longer reported when the receiver has a wildcard type argument. (correctness)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:143-178` · Confidence: high

- Problem: With `Optional<?>`, `Optional<? extends String>`, or `Map<String, ? extends String>`, a lambda returning null is accepted and dereferencing the result gives no diagnostic. The base reports these, so the change introduces a missed NullPointerException on the two built-in models.
- Evidence:
  - fact: At the head none of the reproducer's statements gets any diagnostic; at base 3b3a34b2 each gets one (`dereferenced expression ... is @Nullable`, or for `computeIfAbsent` `returning @Nullable expression` on the lambda); run as a NullAway compilation test (JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true) with `./gradlew :nullaway:test --tests <probe>`.
  - inference: The inferred qualifier reaches a captured return type through `visitCapturedType`, which annotates only the backing wildcard's bound, while the read of the capture's nullness (`getTypeNullnessForRead`) does not see it.
  - fact: Re-run by the verifier: head reports none of the four statements, base reports all four.
- Reproducer:

  ```java
  // JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true; @NullMarked code
  void t(Optional<?> o, Optional<? extends String> p, Map<String, ? extends String> m) {
    o.orElseGet(() -> null).hashCode();          // expected: diagnostic; head: none
    p.orElseGet(() -> null).hashCode();          // expected: diagnostic; head: none
    m.computeIfAbsent("a", k -> null).hashCode(); // expected: diagnostic; head: none
  }
  ```

- Proposed solution: Apply the resolved PolyNull qualifier so that reading a captured type at a modeled location observes it, both for the return type and for the functional interface's bound.
- Retest: Each statement of the reproducer, and `var x = o.orElseGet(() -> null); x.hashCode();`, gets a diagnostic.

### F4 major: For a generic PolyNull method, a nullable argument flowing into a non-null target is silently accepted when `WarnOnGenericInferenceFailure` is off. (result-fidelity,correctness,reliability)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1633-1645` · Confidence: high

- Problem: The flag is off by default without `JSpecifyExperimental`. Joint inference then fails without a report, the model is not applied, and the argument check no longer catches the null because the model forces that parameter to `@Nullable`. Non-generic PolyNull calls report their conflict whatever the flag says, so the two paths disagree.
- Evidence:
  - fact: Run at head with -XepOpt:NullAway:JSpecifyMode=true and -XepOpt:NullAway:JSpecifyJDKModels=true: `field = PolyNullMethods.genericFirst(n, s);`, `field = PolyNullMethods.genericObject(n, s);` and `field = PolyNullMethods.genericFirst(n, () -> field);` produce no diagnostics. With WarnOnGenericInferenceFailure=true the first is reported.
  - fact: GenericsChecks.java:1463 reports a joint inference failure only `if (config.warnOnGenericInferenceFailure() && ...)`; substituteTypeArgsInGenericMethodType then returns the method type without applyPolyNullModel when `genericInferenceFailed`; LibraryModelsHandler.java sets top-level PolyNull parameters to NULLABLE in the argument-nullness override.
  - fact: The first call of generateArgumentConstraintsForCall (GenericsChecks.java:1631) still constrains the declared `T` with the nullable argument at a location the PolyNull model covers.
  - inference: The failure comes from that constraint on `T`: removing only the PolyNull result constraint (PolyNullInference.addResultConstraints) left the genericFirst case silent in a run.
  - fact: `runInferenceForCall` reports only `if (config.warnOnGenericInferenceFailure() && ...)`, while `reportPolyNullInferenceFailure` has no such check (GenericsChecks.java).
  - fact: Re-run by the verifier with `JSpecifyExperimental=true` and `WarnOnGenericInferenceFailure=false`: `genericFirst(n, s)` and `genericObject(n, s)` into a field report nothing.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  Object field = new Object();
  void test(@Nullable Object n, Supplier<Object> s) {
    field = PolyNullMethods.genericFirst(n, s); // head: none; expected: an error
  }
  ```

- Proposed solution: Fixed by the change F1 asks, which keeps the parameter check where inference gives no result. A conflict should also be treated the same way on the generic and non-generic paths. If F1 is deferred, this is deferred with it.
- Retest: With the warning flag off, `field = PolyNullMethods.genericFirst(n, s)` with `@Nullable Object n` reports an error; so do the same call returned from a non-null method and the same through `genericObject`.

### F33 major: Overriding a method with a top-level PolyNull parameter is rejected: the override must declare that parameter `@Nullable` while its return must stay non-null. (change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: An override that keeps the library's declared signature now fails, and an override that returns the linked argument has no accepted signature. This needs a custom model with a top-level PolyNull parameter; the two built-in models have none.
- Evidence:
  - fact: Run at head: overriding `PolyNullOverrides.Base.top` or `.generic` with the declared signature reports `parameter linked is @NonNull, but parameter in superclass method ... is @Nullable`. At base, with the same classes marked @NullMarked, both report nothing.
  - fact: Run at head with `@Nullable Object linked` returned from `top`: return type `Object` reports `returning @Nullable expression from method with @NonNull return type`; `@Nullable Object` reports `method returns @Nullable, but superclass method ... returns @NonNull`.
  - fact: NullAway.java:936 applies the handler's parameter relaxation to the overridden method; the override's return check applies no PolyNull nullness.
- Reproducer:

  ```java
  // with JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true and the test library models;
  // PolyNullOverrides.Base.top has a PolyNull model linking `linked` and the return
  class Sub extends PolyNullOverrides.Base {
    @Override
    public Object top(Object linked, Object allowed, @Nullable Object required,
        Supplier<? extends Object> nested) { // head: error on `linked`; expected: none
      return linked;
    }
  }
  ```

- Proposed solution: Fixed by the change F1 asks, under which an override, having no inferred result, is checked against the fixed models and the declared signature. If F1 is deferred, this is deferred with it.
- Retest: The override in the reproducer compiles without diagnostics, and so does the same kind of override of the generic method `Base.generic`.

### F10 minor: A custom PolyNull model on a constructor makes its top-level parameters accept null and then never checks the linkage. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:183-189` · Confidence: medium

- Problem: PolyNull inference runs only for `MethodInvocationTree`, but the parameter relaxation applies to any modeled `MethodRef`, constructors included, and model validation does not reject them. `new Foo(nullValue, ...)` is then accepted even where the other linked inputs are non-null.
- Evidence:
  - inference: `getInvokedMethodTypeAtCall` and `substituteTypeArgsInGenericMethodType` call `applyPolyNullModel` only for `MethodInvocationTree`, while NullAway.java:2235-2237 also checks arguments of `NewClassTree` against this handler's result. Not run.
- Proposed solution: Reject constructor PolyNull models at load, as receiver locations are rejected, or run inference for constructor calls; F1's rule (relax the parameter check only where inference applies a result) covers it. If F1 is deferred, this is deferred with it.
- Retest: A test library model with a constructor PolyNull location is rejected at load, or a nullable argument with non-null linked inputs is reported.

## Class C2: A PolyNull call's assignment target constrains the solver wrongly

Root cause: What a target contributes to PolyNull inference is not decided by one rule: a fixed target's javac top-level nullness becomes a solver constraint, and some positions get no target or the wrong one (F6).

### F6 major: A nullable PolyNull result stored in a target that may hold null, such as a `@javax.annotation.Nullable` field or a reassigned parameter, is rejected with a false inference failure. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3658-3662` · Confidence: high

- Problem: The solver takes the target's top-level nullness from the javac type, which carries no declaration annotations, ignores `Void` returns and unannotated code, and is skipped only for local and resource variables although dataflow also tracks parameters, catch parameters and pattern bindings. Correct code, including `p = o.orElseGet(() -> null)` for a parameter `p`, fails with `polymorphic nullness constrained to both @NonNull and @Nullable`, whether or not `WarnOnGenericInferenceFailure` is set.
- Evidence:
  - fact: At the head all three statements in the reproducer report `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`; at base the field assignment and the return report nothing; run as a NullAway compilation test (JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true) with `./gradlew :nullaway:test --tests <probe>`.
  - inference: The target type comes from `getDirectCallContextForInference`, e.g. `methodSymbol.getReturnType()`, which holds type annotations only.
  - fact: Re-run by the verifier: the head reports all three; the base reports nothing on the first two, and on the third a `returning @Nullable expression` error on the lambda.
  - fact: Both paths constrain the PolyNull variable through `addResultConstraints` (GenericsChecks.java:1626 and 3658). `isAssignmentToLocalVariable` (GenericsChecks.java:1062-1065) accepts only LOCAL_VARIABLE and RESOURCE_VARIABLE.
  - fact: Run at head: assigning to a method parameter, a catch parameter, an `instanceof` binding, and `p = mm.computeIfAbsent("a", k -> null)` each report the inference failure; the same assignment to an initialized local reports nothing. At base the `orElseGet` assignments to a parameter and catch parameter report nothing, and a binding reports only the later dereference.
  - fact: Run at head: `df = PolyNullMethods.genericObject(n, () -> n)` with a `@javax.annotation.Nullable` field (joint path), and `return o.orElseGet(() -> null)` from a `Void` method after `if (q != null) q.hashCode();`, report the inference failure.
  - fact: Run at head with the top level constrained only when the target is a type variable: the field, parameter, catch, binding, `Void` and `genericObject` cases report no inference failure, `p.hashCode()` and `id(genericObject(n, () -> n)).hashCode()` still report the dereference, `genericFirst` into a declaration-annotated field still fails on `T`, and 4 of 19 PolyNullLibraryModelsTests fail because they expect the inference failure.
  - fact: Skipping the top level unconditionally is wrong: in `id(genericObject(n, () -> n))` the nullness then no longer reaches `id`'s type variable, and the error moves to the argument of `id` (run).
- Reproducer:

  ```java
  // JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true; each line: expected no inference failure
  @javax.annotation.Nullable String f;
  void t(Optional<String> o) {
    f = o.orElseGet(() -> null);    // head: inference failure
  }
  @javax.annotation.Nullable String r(Optional<String> o) {
    return o.orElseGet(() -> null); // head: inference failure
  }
  void p(String q, Optional<String> o) {
    q = o.orElseGet(() -> null);    // base: none; head: inference failure
  }
  ```

- Proposed solution: Let `PolyNullInference.addResultConstraints` alone decide what a target contributes: its top level only where the target is an inference variable of the same solver session, and its nested type arguments always. A fixed target's top-level nullness is then left to the ordinary assignment, return and argument checks, which know declaration annotations, `Void`, unannotated code and flow. Keep `addPolyNullResultConstraintsFromDirectAssignmentContext`: it is the only source of nested target nullness on the separate path. That path also needs a target for a call in argument position (F35) and none for a ternary condition (F36). Adding method and constructor invocations to its parent filter is not enough: receivers then recurse until the stack overflows.
  
  The separate constraint at GenericsChecks.java:1624 also reads declaration-annotated targets as non-null. It does so for plain generic methods too, so a generic PolyNull method that returns its own type variable into such a target keeps failing until that older behavior is changed.
  
  Sites under nullaway/src/main/java/com/uber/nullaway/generics/. Wrong today: GenericsChecks.java:1062-1065, :1624, :1626, :2571-2580, :3444-3454, :3649-3654, :3658-3662; PolyNullInference.java:165-175. Right today: GenericsChecks.java:1015-1052, :1235-1256, :1661-1830, :2227-2265, :2409-2534, :2588-2627, :2645-2651, :2688-2790, :3226-3228, :3386-3443, :3455-3486.
  
  Four tests in PolyNullLibraryModelsTests expect the inference failure and need the ordinary message instead.
- Retest: No inference failure for a nullable PolyNull result stored in a `@javax.annotation.Nullable` field (through `orElseGet` and through the generic `PolyNullMethods.genericObject`), returned from a `@javax.annotation.Nullable` method, assigned to a parameter or pattern binding, or returned from a `Void` method after an earlier dereference check; a following `p.hashCode()` still reports the dereference, and so does `id(genericObject(n, () -> n)).hashCode()`.

### F12 minor: Assigning or returning a nullable PolyNull result is reported as an 'inference failure' instead of the ordinary nullable-assignment or return error (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3599-3600` · Confidence: high

- Problem: The user's code has a plain nullable-to-non-null assignment, but the message names no expression, argument or remedy. The same value returned from a lambda gets the ordinary message. The separate path also ignores WarnOnGenericInferenceFailure, and on the joint path a second, misleading error appears on the lambda argument.
- Evidence:
  - fact: `field = o.orElseGet(s);` with `Supplier<@Nullable String> s` renders only `[NullAway] inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`, also with WarnOnGenericInferenceFailure=false. `Supplier<String> a = () -> o.orElseGet(s);` renders `returning @Nullable expression from method with @NonNull return type`.
  - fact: `field = PolyNullMethods.genericObject(nullable, () -> nullable);` renders the inference failure plus `returning @Nullable expression from method with @NonNull return type` on `() -> nullable`.
  - fact: With PolyNullInference.addResultConstraints disabled, 4 of the 19 PolyNullLibraryModelsTests fail only because the line now reports `assigning @Nullable expression to @NonNull field`; the other 15 pass.
  - fact: Verifier: with `addPolyNullResultConstraintsFromDirectAssignmentContext` returning early, the head reports `assigning @Nullable expression to @NonNull field` for `field = o.orElseGet(s);`.
- Reproducer:

  ```java
  field = o.orElseGet(s); // s is Supplier<@Nullable String>
  // head: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
  // expected: assigning @Nullable expression to @NonNull field
  ```

- Proposed solution: Fixed by the change F6 asks: without the target constraint, `field = o.orElseGet(s);` gets the ordinary assignment error. If F6 is deferred, this is deferred with it.
- Retest: `field = o.orElseGet(s);` and `field = map.computeIfAbsent("k", u -> null);` each report one `assigning @Nullable expression to @NonNull field`; the same in a `return` reports the ordinary return error.

### F35 minor: A PolyNull call passed as a method or constructor argument ignores the parameter type, so a nested PolyNull return is inferred non-null and rejected. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3654` · Confidence: high

- Problem: This affects a library model with PolyNull inside the return type, on a call that is not jointly inferred, when the arguments leave the nullness open. The same expression assigned to a field or returned is accepted. No built-in JDK model has a nested return location; custom models can.
- Evidence:
  - fact: The filter at GenericsChecks.java:3649-3654 returns early unless the parent is an assignment, variable, return or conditional.
  - fact: Run at head: the method-argument and `new C(...)` forms report `incompatible types: List<Object> cannot be converted to List<@Nullable Object>`; assigning the same call to a `List<@Nullable Object>` field reports nothing.
  - fact: Run at head: adding method invocation and constructor parents to that filter makes 10 of 19 PolyNullLibraryModelsTests fail with StackOverflowError.
  - inference: The recursion comes from a call used as a receiver, whose context computation calls back into the same inference.
- Reproducer:

  ```java
  // with JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true and the test library models;
  // PolyNullOverrides.Base.nested has a PolyNull model on the list type arguments
  static void take(List<@Nullable Object> l) {}
  void m(PolyNullOverrides.Base b) {
    take(b.nested(new ArrayList<>(), List.of())); // expected: nothing; head: incompatible types
  }
  ```

- Proposed solution: Fixed by the change F6 asks, which gives the separate path the parameter type for a call in argument position. If F6 is deferred, this is deferred with it.
- Retest: The reproducer and the constructor-argument form report nothing, and PolyNullLibraryModelsTests still passes without a crash.

### F36 nit: A PolyNull call used as the condition of a ternary takes the ternary's target type and reports an inference failure instead of the unboxing error. (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3444-3454` (outside the diff) · Confidence: high

- Problem: The condition does not flow to the target. The code is wrong either way, but the message names a nullness conflict that does not exist and not the unboxed null.
- Evidence:
  - fact: The conditional branch (GenericsChecks.java:3444-3454) returns the conditional's target for any operand, the condition included.
  - fact: `sf = o.orElseGet(() -> null) ? "a" : "b";` with `String sf` and `Optional<Boolean> o` reports only the inference failure at the head, and `unboxing of a @Nullable expression` at the base.
  - fact: Re-run: head reports only the inference failure for the assignment and the `return` form; base reports `unboxing of a @Nullable expression`, and so does head with the top level constrained only for type-variable targets.
- Reproducer:

  ```java
  String sf = "";
  void m(Optional<Boolean> o) {
    sf = o.orElseGet(() -> null) ? "a" : "b"; // expected: unboxing error; head: inference failure
  }
  ```

- Proposed solution: Fixed by the change F6 asks, under which a fixed target no longer constrains the condition's top level. If F6 is deferred, this is deferred with it.
- Retest: The reproducer reports the unboxing error and no inference failure; the same with a `return` of the ternary.

## Findings without a class

### F5 major: An inherited PolyNull model overrides the nullness declared on an annotated override, which gives false positives in user code (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Problem: A @NullMarked subclass of HashMap whose computeIfAbsent accepts a function that may return null and always returns non-null gets 'dereferenced expression is @Nullable' at its call sites. Fixed return and parameter models do not override annotated overriding methods.
- Evidence:
  - fact: polyNullLocations calls lookupHandlingOverrides with `allowInheritedModelLookup= true` for annotated and unannotated methods alike.
  - fact: LibraryModelsHandler.java:245-247 states the existing rule: 'A model of a method's return nullness matches the exact signature when the method is annotated: the overriding method carries its own annotations, and an inherited model must not override them (issue #445).'
  - fact: Run at head: the reproducer reports both `dereferenced expression ... is @Nullable` errors.
  - fact: Re-run by the verifier: the base reports nothing for the reproducer.
- Reproducer:

  ```java
  // JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true; @NullMarked code
  static class DefaultingMap extends HashMap<String, String> {
    @Override
    public String computeIfAbsent(
        String k, Function<? super String, ? extends @Nullable String> f) {
      String r = f.apply(k);
      return r != null ? r : "";
    }
  }
  void test(DefaultingMap m) {
    m.computeIfAbsent("k", u -> null).hashCode(); // actual: error; expected: none
    var v = m.computeIfAbsent("k", u -> null);
    v.hashCode(); // actual: error; expected: none
  }
  ```

- Proposed solution: A source-annotated override keeps the nullness it declares, as it does for fixed return models (issue #445), while JDK overrides such as `HashMap.computeIfAbsent` still get the PolyNull model.
- Retest: The reproducer compiles with no diagnostic, and so does the same override declared one subclass deeper; mapComputeIfAbsentModelAppliesToOverride (HashMap) still passes.

### F7 major: The Javadoc says explicit method type arguments seed the PolyNull inference variables, but their nullness is discarded at modeled locations (comments,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:148-149` · Confidence: high

- Problem: A model author or caller relies on explicit type arguments constraining the call. genericFirst<String, String> with a nullable argument is accepted and its result is @Nullable, although the explicit arguments say non-null.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:134-141: createContext replaces the substituted type at each modeled location with the fresh variable (NestedTypePathUpdater.replaceType) and adds no constraint from the replaced type.
  - fact: Run: `PolyNullMethods.<String, String>genericFirst(n, () -> n);` with @Nullable n reports nothing, and `.hashCode()` on that call reports "is @Nullable".
  - fact: The Javadoc says: 'Explicit method type arguments seed the corresponding inference variables after substitution.'
  - fact: PolyNullInference.createContext calls NestedTypePathUpdater.replaceType on the substituted type, which discards the explicit argument's nullness.
  - fact: Run at head: `PolyNullMethods.<@Nullable String, String>genericFirst(s, () -> s).hashCode();` and `PolyNullMethods.<String, String>genericFirst(n, () -> n);` with `@Nullable String n` both report nothing.
- Reproducer:

  ```java
  // JSpecifyMode, JSpecifyExperimental, OnlyNullMarked=true with the repository's test library models
  void a(@Nullable String n, String s) {
    PolyNullMethods.<String, String>genericFirst(n, () -> n);            // no diagnostic
    PolyNullMethods.<String, String>genericFirst(n, () -> n).hashCode(); // "is @Nullable"
    PolyNullMethods.<@Nullable String, String>genericFirst(s, () -> s).hashCode(); // no diagnostic
  }
  ```

- Proposed solution: If the inferred PolyNull nullness is meant to override explicit type arguments at modeled locations, say that in place of the "seed" sentence; otherwise add the explicit argument's nullness as a constraint.
- Retest: The documented effect of an explicit type argument at a PolyNull location matches what the three calls report, and the same for a nested location, `<String, String>genericFromSuppliers(nullableSupplier, nullableSupplier)`.

### F8 major: No test fails when the precedence of PolyNull locations over fixed nested and parameter models is removed, so `inheritedNestedPolyNullPreservesOtherFixedModels` does not check that the conflicting nested models yield (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:528-537` · Confidence: high

- Problem: The commit "Apply PolyNull model precedence by location on overrides" claims this filtering. The test only makes calls, where PolyNull substitution overwrites the fixed annotation at the same location, so it passes with or without the filter. The nested filter is observable where no substitution runs, such as override checking, and a regression there would go unnoticed.
- Evidence:
  - fact: With the nested filter disabled both in `CombinedLibraryModels` (LibraryModelsHandler.java:1585) and in `nestedAnnotationsForMethods` (:1908), `./gradlew :nullaway:test` ran 1167 tests and the only failure was the override test below, added as a probe. With it, a new diagnostic appears: "Method returns List<Object>, but overridden method returns @Nullable List<@Nullable Object>", and parameter `a` is compared against `List<@Nullable Object>`.
  - fact: With parameter-model filtering disabled at build time (:1607) and lookup time (:1854), `./gradlew :nullaway:test` passes.
  - fact: Mutation report: the mutants that keep every fixed model survive at :1585, :1607, :1854 (both) and :1908.
  - inference: The parameter filter may be unobservable, since `onOverrideMethodInvocationParametersNullness` sets a top-level PolyNull parameter to @Nullable after the fixed models anyway. If so it is redundant code rather than a missing test.
  - inference: The retest's `NonNullOverride.nested` override was not run; by reading, no test at the head observes it either.
  - fact: Verifier: with the nested filter disabled at both sites, all `jspecify` and `handlers` tests pass.
- Reproducer:

  ```java
  // NullableOverride is PolyNullOverrides.NullableOverride from test-java-lib, with the repository's test library models
  @NullMarked class Test extends NullableOverride {
    // head: one diagnostic, on parameter b (its model is unrelated to PolyNull and stays).
    // filter removed: also reports the return type and parameter a.
    @Override public List<Object> nested(List<Object> a, List<Object> b) { return a; }
  }
  ```

- Proposed solution: Add a case that observes the fixed model without PolyNull substitution (an override of a modeled method, or a method reference to it). For the parameter filter, add a case that fails without it, or remove the filter.
- Retest: A test exists that passes at the fix and fails when fixed nested models at PolyNull locations are no longer removed; also check the same through an override of `NonNullOverride.nested`, whose return is `@Nullable List<Object>`.

### F9 major: No test fails when joint inference of PolyNull with generic type arguments is disabled (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1600-1605` · Confidence: high

- Problem: `genericMethodInfersTypeArgumentsAndPolyNullTogether` and the other generic cases still pass, because the separate fallback inference in `applyPolyNullModel` produces the same results for every tested input. The joint path, its `InferenceSuccess` storage and its failure message are therefore unprotected.
- Evidence:
  - fact: With `if (!polyNullLocations.isEmpty())` in `generateConstraintsForCall` replaced by an always-false condition, so that no joint PolyNull context is created, all `com.uber.nullaway.jspecify.*` and `com.uber.nullaway.handlers.*` tests pass.
  - fact: Mutation report, all tests: the mutant that never enters the `callTree instanceof MethodInvocationTree` block at GenericsChecks.java:1600 survived, as did the one that always infers separately at :3548.
  - fact: Verifier: reproduced, the `jspecify` and `handlers` tests pass with no joint context.
- Proposed solution: Add a case whose result differs between joint and separate inference, for example one where a type argument depends on the PolyNull variable (nested generic calls or a `var`/lambda argument). If no such input exists, remove the joint path.
- Retest: A test fails when `generateConstraintsForCall` creates no PolyNull context, including when the generic PolyNull call is an argument of another generic call; or the joint path is removed and the generic PolyNull tests pass.

### F11 minor: An unsatisfiable nested generic argument is also reported as a PolyNull inference failure. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3616-3619` · Confidence: high

- Problem: Any `UnsatisfiableConstraintsException` from the solver run is blamed on PolyNull, including one on a nested call's own type variable. The user gets a second, wrong diagnostic on `computeIfAbsent` that mentions polymorphic nullness.
- Evidence:
  - fact: At the head `m.computeIfAbsent(id(k), x -> "v")` with `@Nullable String k` reports `polymorphic nullness constrained to both...` in addition to the `type variable E` failure and the `passing @Nullable parameter` error that base already reports.
  - fact: The separate path ignores `e.getTypeVariable()`, unlike `inferenceFailureMessage`, which checks `containsInferenceVariable`.
  - fact: Re-run by the verifier: head reports three diagnostics, base the two without the PolyNull one.
- Reproducer:

  ```java
  static <E extends @Nullable Object> E id(E e) { return e; }
  void t(Map<String, String> m, @Nullable String k) {
    // head adds a PolyNull inference failure on computeIfAbsent
    m.computeIfAbsent(id(k), x -> "v").hashCode();
  }
  ```

- Proposed solution: Report the PolyNull message only when the failing variable is the PolyNull one; leave a nested call's failure to its own inference.
- Retest: The reproducer reports no message about polymorphic nullness, with the nested call also wrapped as `id(id(k))`.

### F13 minor: The diagnostic "polymorphic nullness constrained to both @NonNull and @Nullable" does not tell a NullAway user which method, argument, or target is in conflict (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26-28` · Confidence: high

- Problem: Users never see the library model, so "polymorphic nullness" names nothing in their code. For field = optional.orElseGet(nullableSupplier) the actual problem is that a possibly-null result is stored in a @NonNull field.
- Evidence:
  - fact: Run: the whole message rendered for `field = o.orElseGet(sup);` (sup is Supplier<@Nullable String>) is "[NullAway] inference failure: polymorphic nullness constrained to both @NonNull and @Nullable", with the caret on the call.
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:27-28 is a constant with no substitution; it is used by GenericsChecks.inferenceFailureMessage and reportPolyNullInferenceFailure.
- Proposed solution: Name the invoked method and say what to change. For `field = o.orElseGet(sup);`:
  `inference failure: Optional.orElseGet shares one nullness between its argument and result, and this call needs it to be both @NonNull and @Nullable; pass a non-null function or allow a @Nullable result`
- Retest: The message for a conflicting PolyNull call names the invoked method, says that the nullness of parts of its signature is linked, and says what to change.

### F14 minor: SkippedLibraryModels cannot work around two providers that model PolyNull for the same method: the conflict throws before the skip check (reliability)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1536-1554` · Confidence: high

- Problem: With JSpecify JDK models on, a third-party provider that also models a method such as `Optional.orElseGet` makes NullAway fail to initialize, and the option that skips library models does not help.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1536-1549 throws "Multiple PolyNull library model providers for ..."; shouldSkipModel(method) is consulted only at line 1550.
  - fact: DefaultLibraryModels now provides PolyNull locations for Optional.orElseGet and Map.computeIfAbsent.
  - fact: Read by the verifier: `polyNullModelOwners.putIfAbsent` and its throw precede `if (!shouldSkipModel(method))`.
- Reproducer:

  ```java
  // two providers model example.Container.get; config skips "example.Container.get"
  new CombinedLibraryModels(ImmutableList.of(first, second), config); // throws; expected: model skipped
  ```

- Proposed solution: Skip excluded methods before the duplicate-provider check, so that `-XepOpt:NullAway:IgnoreLibraryModelsFor` resolves the conflict.
- Retest: Two providers for one method, with that method listed in the skip option, construct CombinedLibraryModels without throwing.

### F15 minor: The PolyNull model errors that stop the build do not say what to change, and two of the three do not name the provider at fault. (telemetry)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1532-1552` · Confidence: high

- Problem: Someone with several LibraryModels jars cannot tell which one to fix, or how.
- Evidence:
  - fact: The receiver and top-level-only messages are built from `method` only, although `libraryModels.getClass()` is in scope. The duplicate-provider message names both providers but gives no action.
  - fact: For example: `PolyNull models must include at least one nested location for MethodRef{enclosingClass='example.Container', fullMethodSig='identity(java.lang.Object)'}`.
- Proposed solution: Name the provider and the way out in all three, for example:
  `com.example.MyModels declares a PolyNull receiver location for MethodRef{enclosingClass='example.Container', fullMethodSig='identity(java.lang.Object)'}, which is not supported; remove that location`
  `com.example.MyModels declares only top-level PolyNull locations for MethodRef{enclosingClass='example.Container', fullMethodSig='identity(java.lang.Object)'}; add a location with a non-empty type path, or use nullImpliesNullParameters() instead`
  `Multiple PolyNull library model providers for MethodRef{enclosingClass='example.Container', fullMethodSig='identity(java.lang.Object)'}: com.example.A and com.example.B; remove the PolyNull model for this method from one of them`
- Retest: Each of the three errors names the provider class or classes and an action that clears it.

### F16 minor: Argument constraints are generated twice per PolyNull generic call, so nested calls take exponential time (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1630-1645` · Confidence: high

- Problem: Each level traverses its arguments twice and each traversal recurses into nested calls, so the work is 2^depth. It takes a custom model on a generic method and deep nesting; the built-in models are on non-generic methods.
- Evidence:
  - fact: Run at head, `String r = genericFirst(genericFirst(... s ..., () -> s), () -> s);` with PolyNullMethods.genericFirst: depth 8 0.9 s, 10 2.8 s, 12 11.7 s, 14 69 s, 16 341 s.
  - fact: The same depth 14 with an unmodeled generic method of the same signature takes 2.1 s.
  - fact: With the first traversal skipped when the second runs (a measurement only, not a proposed fix), depth 14 takes 5.4 s.
  - fact: Re-run by the verifier: depth 8 0.7 s, 12 5.2 s, 14 28 s.
- Proposed solution: Visit each argument expression once per call, adding both sets of constraints in that visit, or reuse the nested call's constraints on the second visit.
- Retest: Compiling a 16-deep nesting of a PolyNull-modeled generic call takes time comparable to the unmodeled method; the same nesting through lambda bodies (`() -> genericFirst(...)`) does too.

### F17 minor: "All input occurrences must infer the same nullness" reads as if mixing a non-null and a nullable argument were an error, but at top-level locations the call is accepted and inferred @Nullable (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:147-148` · Confidence: high

- Problem: A model author cannot tell from the Javadoc which calls are rejected and which only get a @Nullable result: inputs are subtype constraints on one shared variable, so only invariant (nested) occurrences such as List<@PolyNull Object> must match.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:164-170 and GenericsChecks constrain arguments by subtyping against one variable; GenericsChecks.java:3569-3571 says the constraints "select the most specific qualifier that makes every argument and the invocation result compatible".
  - fact: Run: PolyNullMethods.genericFirst(s, () -> null) with non-null s reports no inference failure, and dereferencing its result reports "is @Nullable".
- Reproducer:

  ```java
  // genericFirst(T, Supplier<? extends U>) modeled: param 0, param 1 type argument, return
  PolyNullMethods.genericFirst(nonNull, () -> null);            // accepted
  PolyNullMethods.genericFirst(nonNull, () -> null).hashCode(); // "... is @Nullable"
  ```

- Proposed solution: State the rule in both cases with one example each: top-level inputs of differing nullness infer @Nullable; type arguments at nested invariant locations must agree.
- Retest: The Javadoc says what happens for a non-null argument together with a nullable one at a top-level location and at a nested location.

### F18 minor: The summary of getGenericReturnNullnessAtInvocation still limits it to generic methods, but it now also resolves PolyNull-modeled non-generic methods (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3124-3127` · Confidence: high

- Problem: A maintainer may restore a generic-only guard at a call site, which would drop the model for static or non-generic modeled methods.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3169-3173 proceeds when hasPolyNullModel is true even if the return type is not a type variable.
  - fact: The summary at nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3125-3126 is unchanged: "Computes the nullness of the return of a generic method at an invocation, in the context of the declared type of its receiver argument."
- Proposed solution: Say it computes the return nullness of an invocation whose return depends on type arguments or a PolyNull model, and drop "only in the context of the declared type of its receiver".
- Retest: The summary covers a non-generic method with a PolyNull model.

### F19 minor: The shortened visitCapturedType Javadoc drops why adding an annotation must rewrite the backing wildcard instead of annotating the capture (comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:141-143` · Confidence: high

- Problem: The new REPLACE_TYPE branch returns the replacement for the capture directly, so a maintainer could simplify ADD_ANNOTATION the same way. Effective-bound computations unwrap the backing wildcard and would not see that annotation.
- Evidence:
  - fact: Removed text: "A direct annotation on the capture is insufficient because effective-bound computations unwrap the backing wildcard, so updates must be reflected there."
  - fact: No remaining comment in nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:141-182 states that constraint.
- Proposed solution: Restore the removed sentence: a direct annotation on the capture is insufficient because effective-bound computations unwrap the backing wildcard.
- Retest: The comment on visitCapturedType says why the wildcard, not the capture, carries an added annotation.

### F21 minor: The PolyNull filtering in CombinedLibraryModels duplicates the lookup-time filtering in OptimizedLibraryModels and can be removed (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1558-1569` · Confidence: high

- Problem: Two places implement the precedence rule. Lookup-time filtering already covers exact and inherited locations.
- Evidence:
  - fact: OptimizedLibraryModels filters in explicitlyNullableParameters, nonNullParameters, hasNullableReturn, hasNonNullReturn, nullImpliesNullParameters and nestedAnnotationsForMethods, through lookupHandlingOverrides, which checks the method itself first.
  - fact: With removePolyNullParameterModels, removePolyNullReturnModels and the nested-annotation filter in the CombinedLibraryModels constructor removed, the PolyNull*, JSpecifyLibraryModelsTests, LibraryModelsHandlerTest and CustomLibraryModelsTests tests pass.
- Proposed solution: Remove the two remove* helpers and the nested-annotation filter from the constructor.
- Retest: Only one place filters fixed models against PolyNull locations, and the inherited* tests still pass.

### F22 minor: Calls with explicit type arguments are never asserted to get a PolyNull result: the only test of them expects no diagnostics (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:333-355` · Confidence: high

- Problem: `LibraryModels.polyNullLocations` promises that explicit method type arguments seed the inference variables. `genericMethodAcceptsCompatibleExplicitTypeArguments` discards every result, so it cannot see PolyNull not being applied to such calls, neither a nullable result nor a conflict.
- Evidence:
  - fact: With `|| !explicitTypeArgs.isEmpty()` added to the early return at GenericsChecks.java:3279, which skips `applyPolyNullModel` for every call with explicit type arguments, `./gradlew :nullaway:test` passes.
  - fact: At the head, a probe confirms the behavior the test omits: the call below is reported as `dereferenced expression ... is @Nullable`, and assigning it to a non-null field reports the PolyNull inference failure.
  - fact: Verifier: reproduced, the `jspecify` and `handlers` tests pass with PolyNull skipped for calls with explicit type arguments.
- Reproducer:

  ```java
  void f(String n, @Nullable String x) {
    // BUG: Diagnostic contains: is @Nullable
    PolyNullMethods.<@Nullable String, String>genericFirst(x, () -> n).hashCode();
  }
  ```

- Retest: A test with explicit type arguments asserts a diagnostic that disappears when PolyNull is not applied to such calls, plus a conflicting case against a non-null field.

### F23 minor: PolyNull result constraints from a `return`, a variable initializer, a conditional expression or parentheses have no test; only field assignment is covered (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3654` · Confidence: high

- Problem: `addPolyNullResultConstraintsFromDirectAssignmentContext` documents all these targets. Any of them can stop constraining the result without a test failing.
- Evidence:
  - fact: With the condition reduced to `!(parent instanceof AssignmentTree)`, `./gradlew :nullaway:test` passes.
  - fact: Coverage: lines 3643-3647 (the parenthesized walk) are not executed. Mutation report: three mutants of the parent-kind condition at :3649 survived.
  - fact: At the head, probes of `return o.orElseGet(s);`, `return (o.orElseGet(s));` and `r = b ? o.orElseGet(s) : "";` with `Supplier<@Nullable String> s` report `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`; no test pins any of them.
- Reproducer:

  ```java
  String f(Optional<String> o, Supplier<@Nullable String> s) {
    // BUG: Diagnostic contains: polymorphic nullness constrained to both
    return (o.orElseGet(s));
  }
  ```

- Proposed solution: Add a case with a nullable supplier for each target kind the method lists, including the parenthesized one, unless the method is removed (F6).
- Retest: Tests for return, parenthesized and conditional targets with a nullable supplier each fail when the handling of that target is broken.

### F24 minor: The new `@NonNull` early return in `getTypeNullnessForRead` has no test that needs it (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4068-4073` · Confidence: high

- Problem: The comment claims it keeps a call-specific `@NonNull` on a captured return type whose upper bound is nullable. No test builds that input, so the branch can be removed or broken unnoticed.
- Evidence:
  - fact: Mutation report, all tests: the mutant that never takes the branch at GenericsChecks.java:4071 survived. Replacing the condition with `false` also leaves the `jspecify` and `handlers` tests passing.
- Proposed solution: Add the capture case the comment describes, or drop the branch if no input reaches it.
- Retest: A test fails when the `hasNonNullAnnotation` early return is removed, or the branch is removed.

### F25 minor: No test covers `IgnoreLibraryModelsFor` on a method with a PolyNull model (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1550-1552` · Confidence: high

- Problem: `rejectsTopLevelOnlyPolyNullModelsEvenWhenSkipped` covers only validation of a skipped model. If skipping stopped dropping the locations, users of the option would keep getting PolyNull diagnostics and no test would fail.
- Evidence:
  - fact: Mutation report: the mutant that always adds the locations at LibraryModelsHandler.java:1550 survived.
  - fact: At the head, a probe of the call below with the option set reports nothing, which is the behavior to pin.
- Reproducer:

  ```java
  // -XepOpt:NullAway:IgnoreLibraryModelsFor=java.util.Optional.orElseGet
  void f(Optional<String> o, Supplier<@Nullable String> s) {
    o.orElseGet(s).hashCode(); // expected: no diagnostic
  }
  ```

- Retest: A test runs a PolyNull-modeled call with the method skipped and fails if the locations are still applied.

### F34 minor: A top-level PolyNull location on a varargs parameter relaxes the individual arguments instead of the array, and an element location does not relax them. (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: With a custom model on a varargs parameter, a correct call is reported and an incorrect one is accepted.
- Evidence:
  - fact: Run at head with two test models added for the run: the three calls give the results in the reproducer.
  - fact: LibraryModelsHandler.java:185-187 calls setParameterNullness for empty paths only, which for the varargs slot describes individual arguments; the fixed models at lines 157-159 use setVarargsArrayNullness for the array.
- Reproducer:

  ```java
  // custom models on m(List<Object> a, Object... rest): PolyNull on a's type argument, the return, and `rest`
  // List<@Nullable Object> l; @Nullable Object n; Object @Nullable [] arr
  //
  // location rest[ARRAY_ELEMENT]:
  m(l, n);   // head: "passing @Nullable parameter 'n'"; expected: none
  // location rest, empty path (the array itself):
  m(l, n);   // head: none; expected: error
  m(l, arr); // head: "passing @Nullable parameter 'arr'"; expected: none
  ```

- Proposed solution: For the varargs parameter, map an empty path to the array nullness and an ARRAY_ELEMENT path to the individual-argument nullness, as the fixed models do; or reject such locations when models are loaded.
- Retest: With a `List<@Nullable Object>` first argument, the element model accepts `m(l, n)` with a nullable `n`, and the array model reports it and accepts a nullable array; or both kinds of location on a varargs parameter are rejected when models are loaded.

### F26 nit: The polyNullLocations Javadoc does not say which option enables "JSpecify JDK models" or what happens to a model whose class is not @NullMarked (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:149-151` · Confidence: medium

- Problem: A third-party model author whose model has no effect cannot tell which precondition is missing.
- Evidence:
  - fact: ErrorProneCLIFlagsConfig.java:91 and 337-338 define the flag and its default.
  - inference: For an unannotated method NullAway.java:3006-3008 returns before consulting the PolyNull model, so a modeled return has no effect there.
- Proposed solution: Name -XepOpt:NullAway:JSpecifyJDKModels (on by default under JSpecifyExperimental), and say what NullAway does with the model when the class is not @NullMarked instead of "is expected to be".
- Retest: The Javadoc names the flag and states the behavior for an unmarked enclosing class.

### F27 nit: The non-trivial lookup OptimizedLibraryModels.polyNullLocations has no Javadoc, which the repository rules require (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924` · Confidence: high

- Evidence:
  - fact: CLAUDE.md: "Whenever you add a non-trivial method, add Javadoc, even if it's a private method."
  - fact: nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931 does an inherited-model lookup and has no doc comment.
- Proposed solution: State that it returns the locations of the method or of the overridden method it inherits a model from.
- Retest: The method has a Javadoc that mentions inherited models.

### F28 nit: `rejectsTopLevelOnlyPolyNullModelsPerMethod` runs three cases in one loop that stops at the first failure and does not name the failing row (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:101-121` · Confidence: high

- Problem: A failure reports only that nothing was thrown, without saying whether the parameter-only, return-only or combined model was accepted, and hides the remaining rows.
- Evidence:
  - fact: The loop body calls `assertThrows(IllegalArgumentException.class, ...)` with no message.
- Proposed solution: Pass each case's `locations` as the `assertThrows` message, or parameterize the cases.
- Retest: Each of the three location sets fails under a name or message that identifies it.

### F29 nit: CompositeHandler.onGetPolyNullLocations repeats validation and handles multiple owners that no handler in the repository can produce (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java:381-412` · Confidence: high

- Problem: The extra checks add code to maintain for a situation that only mocked handlers produce.
- Evidence:
  - fact: The only production override of Handler.onGetPolyNullLocations is LibraryModelsHandler; CombinedLibraryModels already rejects receiver locations, top-level-only models and duplicate providers.
  - fact: The method runs for every queried invocation and is exercised for these errors only by mocked handlers in LibraryModelsHandlerTest.
- Proposed solution: Return the first non-empty result, and drop the three throws and their mocked tests.
- Retest: CompositeHandler holds no PolyNull validation, and provider-level rejections are still tested.

### F30 nit: PolyNullInference.createContext carries a constant `group` parameter, an unreachable negative-index check and a pre-grouping map that its two traversals do not need (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:112-127` · Confidence: high

- Evidence:
  - fact: createInferenceVariable has one caller, which passes `0` as `group`.
  - fact: The `Parameter` record constructor throws on a negative index, so `parameterIndex < 0` cannot be true.
  - fact: createContext and applyToMethodType walk parameters and return the same way and differ only in what they do at a location (replaceType vs addAnnotation).
- Proposed solution: Drop `group` and the negative check, and share one per-position traversal between createContext and applyToMethodType.
- Retest: `group` is gone and one traversal applies locations for both operations.

### F31 nit: The public `PolyNullLocation.Receiver` position is rejected everywhere it could be used (intent-scope)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:381-382` · Confidence: high

- Problem: Model authors get public API whose only behavior is an exception.
- Evidence:
  - fact: CombinedLibraryModels and CompositeHandler throw 'PolyNull receiver locations are not yet supported' for any Receiver location; inference never reads one.
- Proposed solution: Add `Receiver` with the change that supports it, or keep it if a follow-up that needs the shape is planned.
- Retest: Either Receiver is absent from the public API or a model using it affects inference.

### F32 nit: 'Method-type overlay' is a coined term for the copy of the method type with the PolyNull variable substituted (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:30` · Confidence: high

- Evidence:
  - fact: 'overlay' is used at PolyNullInference.java:30, :36, :41 and :104 and defined nowhere; the record component is already named `inferenceMethodType`.
- Proposed solution: Say 'method type with the PolyNull variable substituted' or 'inference method type'.
- Retest: No comment uses 'overlay'.

## Held until the code is settled

### F20 minor: No commit message states the user-visible change: `Optional.orElseGet` and `Map.computeIfAbsent` results now follow the function's nullness, and can produce a new inference-failure diagnostic. (change-description)

no line · Confidence: high

- Problem: The squash-merge body is the only record of the change. A user who upgrades with JSpecify JDK models on and sees different warnings on these calls finds nothing in git log.
- Evidence:
  - fact: nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java adds POLY_NULL_LOCATIONS for java.util.Optional.orElseGet and java.util.Map.computeIfAbsent, replacing the commented-out orElseGet model for issue #1616.
  - fact: None of the 28 commit messages names orElseGet, computeIfAbsent, or the diagnostic; the nearest are "handle orElse" and "Apply PolyNull model precedence by location on overrides".
  - fact: At the base, `Optional.orElseGet` with JDK models on was reported as `@Nullable` for any supplier; at the head it depends on the supplier.
- Proposed solution: Have the pull request description lead with PolyNull support in library models and list the two JDK models, the flag they need, and the new diagnostic text.
- Retest: The description or squash message names both JDK methods, the flag, and the new diagnostic.
