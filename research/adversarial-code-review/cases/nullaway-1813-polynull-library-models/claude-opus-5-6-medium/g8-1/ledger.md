# Review ledger: Library models for linked (PolyNull) nullness in method signatures

git range 3b3a34b296c3..e28cc72601f1 · revision e28cc72601f15d61b7e5cf364fc5a6ca7a30430d

Result: REQUEST_CHANGES (15 major, 19 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 1374 added lines, scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; not read: 0 of 2186 added lines, scanned only: 0, shards/unread.md; mutation reports used, no line coverage), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 1374 added lines, scanned only: 0, shards/unread.md), performance (group-2, profile medium; not read: 0 of 1374 added lines, scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 1374 added lines, scanned only: 0, shards/unread.md), family-sweep (three sweeps, profile medium: P1 (root cause F34), P2 (F5) with P3 (F7), P4 (F37); no family over the cap); skipped: problem-fit (the commit messages claim no measured user benefit, and the request the change answers is not readable here), concurrency-lifecycle (no threads, locks, or resource ownership touched), security (no trust boundary, secret, or dependency touched), reliability (no timeout, retry, limit, or resumption touched), formats (no hand-written format touched), helm-charts (no chart touched), agent-instructions (no agent instruction or decision record touched); failed: measurements (line coverage gave no data: the JaCoCo 0.8.16-SNAPSHOT agent the build pins is not cached for --offline. The full :nullaway:test suite (1166 tests, 0 failed, 21 skipped) and :nullaway:buildWithNullAway pass; mutation ran on three test classes: 165 mutants, 122 killed, 38 survived, 5 not reached)
Not checked: Which changed lines the tests execute: the coverage agent the build pins is not cached for an offline build; the full test suite and a mutation run on the three library-model test classes did run; Whether the change covers what issue #1616 asks for: the issue was not readable here

## Class C1: A PolyNull call is inferred in isolation from its context

Root cause: F5: a non-generic PolyNull invocation runs its own inference instead of taking part in that of the enclosing call, so it misses unsolved lambda parameter types and argument targets, and the top-level nullness of a target is read from its declared type instead of being left to the ordinary checks.

### F5 major: `orElseGet` or `computeIfAbsent` in a lambda passed to a generic method rejects valid code when its fallback returns the lambda's nullable parameter (correctness, architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3598-3615` · Confidence: high

- Problem: While the outer call is being inferred, the lambda parameter still has the unsolved type `T`, and the separate PolyNull inference treats it as non-null. For `orElseGet` this error is new.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the head reports `returning @Nullable expression from method with @NonNull return type` at both calls of the reproducer. The base accepts the `orElseGet` call and rejects the `computeIfAbsent` call. `app(n, x -> x)` is accepted at both.
  - fact: `GenericsChecks.java:3612` caches the provisional answer when `resolved != null && !calledFromDataflow`, without the `lambdaParameterTypesForInference.isEmpty()` check of `okToCacheInferenceResult` (line 1101). With that check added, the head still reports both calls.
  - inference: The outer inference takes the non-null result through `getTreeType` (`GenericsChecks.java:1724`), so its result variable is solved as non-null whatever is cached.
  - fact: `isCallNeedingInference` (`GenericsChecks.java:2208`) is true only for a generic method without explicit type arguments and for a diamond constructor, so a non-generic PolyNull call, such as both built-in models, enters the outer inference as an expression with a finished type.
  - fact: The error can also be the wrong one: for `app(n, x -> s.orElseGet(() -> x).length())` the head reports the inner lambda, the base the dereference.
  - fact: Through a local, `takeNullable(app(n, x -> { String y = s.orElseGet(() -> x); return y; }))` is rejected only at the head. The same lambda with `String y = x; return y;` is rejected at both, so this form may stay rejected after the fix.
- Reproducer:

  ```java
  static <T extends @Nullable Object, R extends @Nullable Object> R app(T t, Function<T, R> f) {
    return f.apply(t);
  }
  static void takeNullable(@Nullable Object o) {}

  void test(Optional<String> s, Map<String, String> m, @Nullable String n) {
    // current: returning @Nullable expression from method with @NonNull return type
    // expected: no error
    takeNullable(app(n, x -> s.orElseGet(() -> x)));
    // current: the same error; expected: no error
    takeNullable(app(n, x -> m.computeIfAbsent("k", k -> x)));
  }
  ```

- Proposed solution: A call with a PolyNull model should take part in inference as generic calls and diamond constructors do, decided in `isCallNeedingInference`:
  
  - Nested in such a call, it adds its PolyNull variable and constraints to that call's solver.
  - As the outermost call, it takes its target from `getCallAndContextForInference`, but only the target's nested type arguments: the ordinary checks compare the top level.
  - Its answer is cached under the condition of `okToCacheInferenceResult`. Guarding the cache alone does not remove the error.
  
  A separate inference then remains at most for explicit type arguments.
  
  Sites, in `GenericsChecks.java` unless named otherwise:
  
  - wrong: `3598-3615` (solves alone and caches a provisional answer), `3649-3654` (reads the target for four kinds of parent only), `3655-3663` and `1625-1628` (read the target's nullness from its type), `1675-1732` (a nested non-generic call enters as a finished type), `2695` (asks without a path, so the cached answer omits the target);
  - right: `1631-1646` and `3667-3690` (argument constraints), `1346-1360` and `3265-3288` (apply the inferred value), `PolyNullInference.java:92` (an unconstrained variable resolves to non-null).
- Retest: With a @Nullable `n`, `takeNullable(app(n, x -> s.orElseGet(() -> x)))` and the block-bodied `takeNullable(app(n, x -> { return s.orElseGet(() -> x); }))` report no error, and `app(n, x -> s.orElseGet(() -> x)).length()` reports a dereference of a @Nullable expression.

### F35 major: A null `orElseGet` or `computeIfAbsent` result is rejected with an inference failure where the target accepts null without a type-use `@Nullable`, such as a `javax.annotation.Nullable` field or return (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3655-3663` · Confidence: high

- Problem: For `orElseGet` these errors are new. Fields of `@NullUnmarked` code fail in the same way, and so does a conditional expression passed to an unannotated or library-modeled parameter. The ordinary check permits null in all of them.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the head reports the inference failure at the three marked lines of the reproducer; the base reports none of them. `Objects.toString` and `String.valueOf` fail in the same way as `println`. `WarnOnGenericInferenceFailure=false` does not silence the error.
  - fact: `GenericsChecks.java:3658-3662` passes the declared type of the target to the solver, which takes a missing annotation for non-null. `NullAway.matchAssignment` instead returns early for an unannotated symbol and asks `Nullness.hasNullableAnnotation` and `handler.onOverrideFieldNullability`.
  - fact: After the failure the result can count as non-null: with the `field` of the reproducer and a `Supplier<@Nullable String> s`, `field = o.orElseGet(s); field.length();` reports the dereference at the base and not at the head.
  - fact: For a `@NullUnmarked` field the error depends on the statement order: `s.length(); Unm.ob = o.orElseGet(() -> null);` fails, and with the two statements swapped it passes. `GenericsChecks.java:2695` asks for the method type without a path, so unless dataflow ran first, the nullness is resolved without the target and cached.
  - fact: With the target's top-level nullness left out of the solver, all these lines pass and `field.length()` is reported, while non-null fields, arrays, primitives, and parameters get their ordinary errors back. One error is lost: `nonNullField = o.orElseGet(() -> null)` for an `Optional<? extends String> o`.
- Reproducer:

  ```java
  @javax.annotation.Nullable String field;

  @javax.annotation.Nullable String find(Optional<String> o) {
    // current: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected: no error
    return o.orElseGet(() -> null);
  }

  void test(Optional<String> o, boolean b) {
    field = o.orElseGet(() -> null); // current: the same error; expected: no error
    System.out.println(b ? o.orElseGet(() -> null) : "x"); // current: the same error; expected: no error
    System.out.println(o.orElseGet(() -> null)); // no error
  }
  ```

- Proposed solution: The fix of F5 covers this, provided the outermost call takes only the nested type arguments of its target: the ordinary checks already compare the result with the target. If that fix is deferred, take the target's top-level nullness out of the constraints in this method, as for a local variable. Recognizing declaration annotations here would still miss unannotated code and library models. Either way the fix of F1 has to land with it, since the inference failure is now the only error for a null result on a wildcard receiver.
- Retest: The three failing lines of the reproducer report no error, nor do `return map.computeIfAbsent("k", k -> null)` from a method annotated with `javax.annotation.Nullable` and an assignment of `o.orElseGet(() -> null)` to a field of a `@NullUnmarked` class that follows a dereference in the same method. After `field = o.orElseGet(s)` with a `Supplier<@Nullable String> s`, `field.length()` reports a dereference, and the same assignment to a non-null field still reports an error.

### F12 minor: The target type of a non-generic PolyNull call is ignored when the call is itself an argument, so valid calls are rejected (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3654` · Confidence: high

- Problem: It affects models with a nested return location, such as `List<@PolyNull Object> nested(List<@PolyNull Object>, ...)`, which no built-in model has. Assigning the call to a variable first avoids the error.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true with the test model of `PolyNullOverrides.Base.nested`: the results are in the reproducer. `new Holder(b.nested(new ArrayList<>(), u))` fails like `take`.
  - fact: An unmodeled generic method `static <T extends @Nullable Object> List<T> gen(List<T> a, List<Object> u)` is accepted in the same positions.
  - fact: The check accepts four kinds of parent: assignment, variable, return, and conditional expression. `getDirectCallContextForInference`, called right after it, already computes a target for method and constructor arguments.
  - fact: A PolyNull call nested in another one fails too: `List<@Nullable Object> l = b.nested(b.nested(new ArrayList<>(), u), u)` reports two errors, and `gen(gen(new ArrayList<>(), u), u)` none.
- Reproducer:

  ```java
  static <T extends @Nullable Object> List<T> gen(List<T> a, List<Object> u) { return a; }
  static void take(List<@Nullable Object> l) {}

  void test(PolyNullOverrides.Base b, List<Object> u) {
    List<@Nullable Object> x = b.nested(new ArrayList<>(), u); // no error
    take(b.nested(new ArrayList<>(), u));
    // current: incompatible types: List<Object> cannot be converted to List<@Nullable Object>
    // expected: no error
    take(gen(b.nested(new ArrayList<>(), u), u));
    // current: inference failure: type variable T constrained to be both @NonNull and @Nullable
    // expected: no error
  }
  ```

- Proposed solution: The fix of F5 covers this, since a PolyNull call that takes part in inference gets the target of its context wherever it stands. If that fix is deferred, this finding is deferred with it.
- Retest: With the test model, `take(b.nested(new ArrayList<>(), u))`, `new Holder(b.nested(new ArrayList<>(), u))`, `take(gen(b.nested(new ArrayList<>(), u), u))` and `List<@Nullable Object> l = b.nested(b.nested(new ArrayList<>(), u), u)` report no error, where `take` and `Holder` accept a `List<@Nullable Object>`.

### F40 minor: A generic PolyNull method that returns a null result into unannotated code or a `javax.annotation.Nullable` field is rejected, although its return type is not a type variable (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1625-1628` · Confidence: high

- Problem: This affects custom library models only. Unlike a non-generic PolyNull call, the generic one also fails as a direct argument.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true with the test model of `PolyNullMethods.genericObject`: the results are in the reproducer. The non-generic `Unm.accept(o.orElseGet(() -> n))` is accepted.
  - fact: An unmodeled `static <T extends @Nullable Object> T id(T t)` fails in the same positions at the base, because its result constrains `T`. The return type of `genericObject` is `Object`, so here only the added PolyNull constraint fails.
  - fact: With the top-level target nullness left out for every call, all lines pass, but `PolyNullMethods.genericObject(nn, () -> PolyNullMethods.genericObject(n, () -> nn)).hashCode()` reports the inner lambda instead of the dereference: the inner call no longer passes its nullness to the outer one.
- Reproducer:

  ```java
  @javax.annotation.Nullable Object field;

  @NullUnmarked
  static class Unm {
    static void accept(Object o) {}
  }

  void test(@Nullable Object n, Object nn) {
    // current: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected: no error
    field = PolyNullMethods.genericObject(n, () -> nn);
    Unm.accept(PolyNullMethods.genericObject(n, () -> nn)); // current: the same error; expected: no error
  }
  ```

- Proposed solution: The fix of F5 covers this if only the outermost call drops the top-level nullness of its target. A nested call has to keep it, since its target is a parameter of the enclosing call and still under inference. If that fix is deferred, this finding is deferred with it.
- Retest: Both lines of the reproducer report no error, nor does `Unm.accept(b ? PolyNullMethods.genericObject(n, () -> nn) : nn)`. `PolyNullMethods.genericObject(nn, () -> PolyNullMethods.genericObject(n, () -> nn)).hashCode()` still reports a dereference, and assigning the call to a non-null field still reports an error.

## Class C2: A failed PolyNull inference discards what the arguments show

Root cause: F7: when a result target makes inference fail, the call falls back to its unmodeled signature instead of the nullness its arguments give, so only the failure message, which an option can silence, reports the problem.

### F7 major: With `WarnOnGenericInferenceFailure` off, a nullable argument to a generic PolyNull method reaches a non-null target without any error (correctness, result-fidelity, architecture, telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1462-1465` · Confidence: high

- Problem: The option is off by default without `JSpecifyExperimental`. The model lifts the ordinary check of a top-level PolyNull argument and leaves the decision to the solver, but the option silences the solver, and the call falls back to its unmodeled, non-null return. No built-in model has a top-level PolyNull parameter, so this affects custom library models.
- Evidence:
  - fact: Compiled with JSpecifyExperimental=true and WarnOnGenericInferenceFailure=false, and with only JSpecifyMode, JSpecifyJDKModels, and HandleWildcardGenerics on: the head reports nothing for either line of the reproducer. With the option on it reports an inference failure for both.
  - fact: `LibraryModelsHandler.java:182-183`: "The ordinary top-level argument check must allow that argument through to the solver."
  - fact: The option does not silence other calls: with it off, `field = id(n)` for an unmodeled generic `id` still reports `passing @Nullable parameter 'n' where @NonNull is required`, and the non-generic `field = base.top(n, "a", "b", () -> "c")` still reports the PolyNull failure (`GenericsChecks.java:3617` does not read the option).
  - fact: Reporting regardless of the option only where the failing variable is the PolyNull one still leaves the `genericFirst` line silent, because its failure names `T`.
  - fact: For non-generic calls, solving again without the result target turns the failure into the ordinary assignment or return error; generic calls need the same step in `runInferenceForCall`. On a wildcard receiver, `field = o.orElseGet(() -> null)` then reports nothing.
  - fact: After a reported failure the ordinary checks can see a non-null result as well: with a `javax.annotation.Nullable` field `f` and a `Supplier<@Nullable String> s`, `f = o.orElseGet(s); f.length();` reports the dereference at the base and not at the head.
- Reproducer:

  ```java
  // -XepOpt:NullAway:WarnOnGenericInferenceFailure=false
  private Object field = new Object();

  void test(Object nonNull, @Nullable Object n) {
    // current: no error; expected: an error, since the result is null when n is null
    field = PolyNullMethods.genericObject(n, () -> nonNull);
    // current: no error; expected: an error
    field = PolyNullMethods.genericFirst(n, () -> nonNull);
  }
  ```

- Proposed solution: When inference fails for a call with a PolyNull model, generic or not, infer the nullness again from the arguments alone and apply it, so that the ordinary checks report the result. Where the arguments conflict with each other, report the failure whatever the option says.
  
  This has to come with the fix for F1: until the inferred nullness survives on a wildcard receiver, dropping the failure loses the only error there. Reporting every failure of a call with a PolyNull model regardless of the option would also close this gap, but not F10.
  
  Sites, in `GenericsChecks.java` unless named otherwise:
  
  - wrong: `1461-1479` (reports only with the option on), `1342-1360` and `3269-3280` (a failed call loses its PolyNull result), `3616-3619` (reports a conflict with the target as a PolyNull failure), `3558-3560` (falls back to the unmodeled type);
  - right: `1484-1499` (chooses the message by the failing variable), `3693-3707` (reports once per call), `LibraryModelsHandler.java:182-189` (lifts the argument check, which is right once every failure has an outcome).
- Retest: With WarnOnGenericInferenceFailure=false, both lines of the reproducer report an error, and so does a generic PolyNull call whose arguments conflict with each other, such as `<T> @PolyNull Object inv(@PolyNull Object o, List<@PolyNull Object> l, T t)` called with a nullable `o` and a `List<Object>`. With the option on or off, `field = o.orElseGet(() -> null)` for an `Optional<? extends String> o` and a non-null `field` reports an error too.

### F10 minor: Assigning or returning a nullable `orElseGet` or `computeIfAbsent` result reports an inference failure instead of the usual assignment error (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3616-3619` · Confidence: high

- Problem: The arguments are consistent and only the target is non-null. The message now speaks of "polymorphic nullness", which nothing in the user's code mentions, and a user who configured `CastToNonNullMethod` no longer gets the `castToNonNull` fix suggested.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the results are in the reproducer. A `return` changes in the same way, from `returning @Nullable expression from method with @NonNull return type`. The message replaces the array-write error (`a[0] = o.orElseGet(() -> null)`) and the unboxing error of an `int` field or return as well.
  - fact: The wording depends on where the call stands. At the head, a call passed directly to a non-null parameter or used in a switch branch still gives the ordinary message, while `need(b ? o.orElseGet(() -> n) : "x")` gives the inference failure.
  - fact: `ErrorBuilder.java:355`: ordinary message types such as `ASSIGN_FIELD_NULLABLE` and `RETURN_NULLABLE` get the `castToNonNull` fix; `GENERIC_INFERENCE_FAILURE` does not.
- Reproducer:

  ```java
  String field = "";

  void test(Optional<String> o, Supplier<@Nullable String> s) {
    field = o.orElseGet(s);
    // before: assigning @Nullable expression to @NonNull field
    // now:    inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected: the message from before
  }
  ```

- Proposed solution: The fix of F7 covers this: once the nullness comes from the arguments alone, the ordinary assignment and return checks report. If that fix is deferred, this finding is deferred with it.
- Retest: For a `Supplier<@Nullable String> s`, `field = o.orElseGet(s)` reports "assigning @Nullable expression to @NonNull field" and `return o.orElseGet(s)` reports "returning @Nullable expression from method with @NonNull return type"; `field = map.computeIfAbsent("k", k -> null)` reports the assignment message too.

## Class C3: PolyNull locations on varargs parameters

Root cause: F37: no single place decides whether a PolyNull location on a varargs parameter covers the array or the arguments passed in it.

### F8 major: A top-level PolyNull location on a varargs parameter crashes NullAway when a call passes several varargs (correctness, change-reach)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:134-142` · Confidence: high

- Evidence:
  - fact: The call in the reproducer fails with `java.lang.ArrayIndexOutOfBoundsException: Index 2 out of bounds for length 2` at `InvocationArguments.forEach(InvocationArguments.java:91)`. `top(l, o, o, o)` crashes in the same way; `top(l)` and `top(l, o)` do not.
  - fact: Generic methods crash as well: `gtop(l, o, o)` for `static <T> Object gtop(List<T> l, Object... xs)` with the same locations fails through `GenericsChecks.generateConstraintsForCall` (`GenericsChecks.java:1636`).
  - fact: A single argument does not crash but is checked as if it were the array: for `stop(Supplier<? extends Object> s, Object... xs)` with a top-level location on `xs`, a fixed model that allows null elements, and a nullable `n`, `stop(so, n).hashCode()` is reported as a @Nullable dereference.
  - fact: `createContext` replaces the array type with the inference variable, and `InvocationArguments` treats a call as varargs only where `paramTypesArr[paramTypesArr.length - 1] instanceof Type.ArrayType`.
  - fact: Fixed models support a varargs index: `onOverrideMethodInvocationParametersNullability` maps it to `setVarargsArrayNullness`.
- Reproducer:

  ```java
  // library: static Object top(List<Object> l, Object... xs)
  // PolyNull locations: Parameter(0) [TYPE_ARGUMENT 0], Parameter(1) [], Return []
  void test(List<Object> l, Object o) {
    Lib.top(l, o, o);
    // current: ArrayIndexOutOfBoundsException inside NullAway; expected: no error
  }
  ```

- Proposed solution: The fix of F37 covers this: a call that passes varargs individually gets no constraint from an array location, in the separate and in the joint inference. If that fix is deferred, reject a model with a PolyNull location on a varargs parameter when it is loaded, as receiver locations are, and say so in the Javadoc.
- Retest: With the model in the reproducer, `top(l, o, o)` and `top(l, o, o, o)` are checked without an exception, and so is a generic method of the same shape. `stop(so, n)`, as in the evidence, does not take its nullness from the element `n`. Rejecting the model at load time with a message that names the method is accepted too.

### F9 major: PolyNull locations on a varargs parameter do not permit nullable arguments: valid calls report "passing @Nullable parameter" (correctness, change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: A PolyNull model of a varargs method such as `firstOf(@PolyNull Object...)` has no effect for the nullable arguments it is written for.
- Evidence:
  - fact: The head infers the result of the reproducer's call as @Nullable and still reports the argument. With a top-level location on the varargs parameter, `top(l, (Object[]) null)` reports the same error.
  - fact: For a varargs index, the fixed-model loops above this one call `setVarargsArrayNullness`, and the nested-annotation code below maps an `ARRAY_ELEMENT` path to the individual arguments. This loop does neither.
  - fact: Method references are affected as well: `Function<@Nullable Object, @Nullable Object> f = Lib::firstOf` is rejected because of the parameter.
- Reproducer:

  ```java
  // library: static Object firstOf(Object... xs)
  // PolyNull locations: Parameter(0) [ARRAY_ELEMENT], Return []
  void test(Object o, @Nullable Object n) {
    Lib.firstOf(o, n);
    // current: passing @Nullable parameter 'n' where @NonNull is required; expected: no error
  }
  ```

- Proposed solution: The fix of F37 covers this. Writing the two varargs slots in this loop alone accepts these calls, but then rejects valid overrides and lambdas. If that fix is deferred, reject such models at load time.
- Retest: With an `ARRAY_ELEMENT` location, `firstOf(o, n)` and `firstOf(n)` report no error and `firstOf(o, n).hashCode()` reports only the dereference. With a top-level location on the varargs parameter of `stop(Supplier<? extends Object> s, Object... xs)`, `stop(so, noa)` for an `Object @Nullable []` argument has no parameter error. Rejecting such models at load time is accepted too.

### F37 major: Each reader of a PolyNull location on a varargs parameter decides on its own whether it means the array or an element, and the answers disagree (architecture)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:371-376` · Confidence: high

- Problem: The empty path means the array and `ARRAY_ELEMENT` means each argument, but which of them an argument takes depends on how the call passes it. Models of varargs methods therefore crash NullAway, reject valid calls, and accept null elements that the model does not allow.
- Evidence:
  - fact: With JSpecifyMode and JSpecifyExperimental on and the model of the reproducer, the head gives the results shown there. The first two are the wrong way round: the nullable array is rejected and the null element is accepted.
  - fact: `MethodParameterNullness` has one slot for the elements and one for the array. `Handler.java:210-213` documents them, but `NullAway.java:929-980` (override check) and `CoreNullnessStoreInitializer.java:155-181` (lambda parameters) read the element slot as the nullness of the array.
  - fact: A change to `LibraryModelsHandler` alone, which writes the array slot for a top-level location and the element slot for `ARRAY_ELEMENT`, fixes the calls but breaks those two readers: an override `e(@Nullable Object... xs)` of a method modeled at `ARRAY_ELEMENT` is then rejected with "parameter xs is @NonNull", and a lambda `xs -> xs.length` reports a dereference of `xs`. The missing-@Nullable error on an override of a method modeled at the array disappears.
- Reproducer:

  ```java
  // library: static Object stop(Supplier<? extends Object> s, Object... xs)
  // PolyNull locations: Parameter(0) [TYPE_ARGUMENT 0, WILDCARD_BOUND 0], Parameter(1) [], Return []
  void test(Supplier<Object> so, Object o, @Nullable Object n, Object @Nullable [] noa) {
    Lib.stop(so, noa);
    // current: passing @Nullable parameter 'noa' where @NonNull is required; expected: no error
    Lib.stop(so, n);
    // current: no error; expected: passing @Nullable parameter 'n' where @NonNull is required
    Lib.stop(so, o, o);
    // current: ArrayIndexOutOfBoundsException inside NullAway; expected: no error
  }
  ```

- Proposed solution: Decide it in one place, from the declared method and the call: for example, a method next to `PolyNullLocation` that returns which part of a varargs parameter a location covers. Constraint generation, the argument check, the override check, and the lambda-parameter check then ask it, and the last two read the array slot for a varargs parameter. A call that passes elements individually gets no constraint from an array location.
  
  If varargs are not meant to be supported yet, reject such models at load time, as receiver locations are, and say so in the Javadoc.
  
  - wrong: `PolyNullInference.java:134-142` (replaces the array type), `InvocationArguments.java:66-69` (recognizes varargs by the array type that was replaced), `LibraryModelsHandler.java:184-189` (writes the element slot for an array location, and nothing for an element location);
  - right today only because the array location is written to the element slot: `NullAway.java:929-980` (override check), `CoreNullnessStoreInitializer.java:155-181` (lambda parameters);
  - right: `PolyNullInference.java:56-64`, `GenericsChecks.java:4004-4012`.
- Retest: With the model of the reproducer, its three calls give the expected results. For `e(Object... xs)` modeled at `ARRAY_ELEMENT`, `e(o, n)` and an override `e(@Nullable Object... xs)` report no error. For a functional interface method modeled the same way, the lambda `xs -> xs.length` reports no error. An override that declares a non-null array for a parameter modeled at the array is still an error. Rejecting such models at load time is accepted too.

## Class C4: PolyNull hides the fixed models without replacing them

Root cause: F34: the fixed models are removed at the lookup for every use of a method, while the PolyNull nullness is applied only to invocations whose inputs the solver reads.

### F2 major: A method reference to `Optional.orElseGet` loses its nullable return, so a null result goes unreported, and correct uses get a new parameter error (correctness, result-fidelity, change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1823-1826` · Confidence: high

- Problem: The fixed nullable models are removed for every use of the method, but the PolyNull model that replaces them is applied only to method invocations.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true at both revisions, with the results in the reproducer. Returning `o::orElseGet` from a method and assigning `Optional::orElseGet` to a `BiFunction` lose the error too, and `l.stream().map(o::orElseGet)` for a `List<Supplier<@Nullable String>> l` gets the new one.
  - fact: `GenericsChecks.java:3518-3521` calls `applyPolyNullModel` only where `tree instanceof MethodInvocationTree`. The method-reference path ends in `handler.onOverrideMethodType(overridingMethod, result, state, null)`, which no longer sees the filtered models.
  - fact: The base also rejects `Function<Supplier<String>, String> h = o::orElseGet`, which is safe and which the head accepts.
  - fact: A method that has only a PolyNull model is affected too. For `@PolyNull Object top(@PolyNull Object a, List<@PolyNull Object> l)`, `BiFunction<@Nullable Object, List<Object>, Object> f = base::top` is accepted, although `f.apply(null, l)` returns null: `LibraryModelsHandler.java:182-189` makes the parameter nullable for the reference, and nothing makes the return nullable.
- Reproducer:

  ```java
  static void call(Function<Supplier<@Nullable String>, @Nullable String> f) {}

  void test(Optional<String> o) {
    Function<Supplier<@Nullable String>, String> g = o::orElseGet;
    // before: referenced method returns @Nullable, but functional interface method ... returns @NonNull
    // now: no error; expected: the same error as before
    g.apply(() -> null).length(); // NullPointerException if o is empty

    call(o::orElseGet);
    // before: no error; expected: no error
    // now: parameter type of referenced method is Supplier<? extends String>, but parameter in
    //      functional interface method has type Supplier<@Nullable String>, ...
  }
  ```

- Proposed solution: The fix of F34 covers this: method references keep the fixed models, and a top-level PolyNull parameter is not made nullable for them, until they infer the link from the functional interface's parameter types. The error on the safe `Function<Supplier<String>, String>` case comes back until then. If that fix is deferred, take the built-in `orElseGet` model out of this change.
- Retest: With `Optional<String> o`: assigning `o::orElseGet` to a `Function<Supplier<@Nullable String>, String>` and `Optional::orElseGet` to a `BiFunction<Optional<String>, Supplier<@Nullable String>, String>` are errors. Passing `o::orElseGet` to a parameter of type `Function<Supplier<@Nullable String>, @Nullable String>` is not. For the `top` model in the evidence, `BiFunction<@Nullable Object, List<Object>, Object> f = base::top` is an error.

### F6 major: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, the null result of `optional.orElseGet(nullableSupplier)` is no longer reported (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527-1529` · Confidence: high

- Problem: This is the configuration of a user who sets `JSpecifyMode` and `JSpecifyJDKModels` without `JSpecifyExperimental`. The constraint solver then skips wildcards, and the inputs of both built-in PolyNull models are inside wildcards. An input that was skipped counts as non-null, while the fixed nullable return has been removed.
- Evidence:
  - fact: Compiled with the options in the reproducer and OnlyNullMarked=true: the base reports both lines and a dereference of a local holding the result, the head none of them. The head also rejects the lambda in `o.orElseGet(() -> null)`, which the base accepts. Adding `-XepOpt:NullAway:HandleWildcardGenerics=true` makes the head report all of them.
  - fact: `ErrorProneCLIFlagsConfig.java` reads `HandleWildcardGenerics` independently of `JSpecifyJDKModels`; it defaults to the value of `JSpecifyExperimental`, which is false.
  - fact: `PolyNullInference.resolveContext` maps a variable without a solution to `NONNULL`.
  - fact: With the condition changed to `config.isJSpecifyJDKModels() && config.handleWildcardGenerics()`, all six results above match the base again.
  - fact: A raw argument is skipped as well, with `HandleWildcardGenerics` on: `o.orElseGet(rawSupplier).length()` is an error at the base and not at the head. The condition above does not cover it.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  String field = "";

  void test(Optional<String> o, Supplier<@Nullable String> s) {
    o.orElseGet(s).length();
    // before: dereferenced expression 'o.orElseGet(s)' is @Nullable; now: no error
    field = o.orElseGet(s);
    // before: assigning @Nullable expression to @NonNull field; now: no error
  }
  ```

- Proposed solution: The fix of F34 covers this: an input that the solver skipped no longer counts as non-null. If that fix is deferred, load the PolyNull models only when `handleWildcardGenerics()` is also on, and name that condition in the Javadoc of `polyNullLocations()`; the raw argument then still loses its error. `jspecifyJdkModelsConfig()` in `LibraryModelsHandlerTest` has to enable the option as well.
- Retest: With JSpecifyMode=true, JSpecifyJDKModels=true, and HandleWildcardGenerics unset, dereferencing `o.orElseGet(s)` for a `Supplier<@Nullable String> s`, assigning it to a non-null field, and dereferencing a local initialized with it are each reported. With HandleWildcardGenerics on, dereferencing `o.orElseGet(rawSupplier)` is reported too.

### F34 major: The fixed models are removed at every use of a PolyNull method, but the PolyNull nullness replaces them only at method invocations whose inputs the solver reads (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3543-3562` · Confidence: high

- Problem: Every other use silently falls back to the declared, usually non-null, type. This loses errors for method references, for raw arguments, and with `HandleWildcardGenerics` off, and it rejects valid constructor calls.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the base reports both statements of the reproducer, the head neither. Raw arguments and method references fail with `HandleWildcardGenerics` on, so requiring that option for the models does not cover them.
  - fact: For a constructor `Lib(@PolyNull Object a, Supplier<? extends @PolyNull Object> s)`, `new Lib(nullable, () -> null)` reports `returning @Nullable expression from method with @NonNull return type`: `GenericsChecks.java:3519` applies the model only to a `MethodInvocationTree`.
  - fact: `LibraryModelsHandler.java:1818-1826` hides a fixed return model whenever a PolyNull return exists. `GenericsChecks.java:3592-3594` leaves the method type unchanged when no input location matched, and `PolyNullInference.resolveContext` maps a variable without a solution to `NONNULL`.
- Reproducer:

  ```java
  @SuppressWarnings("rawtypes")
  void test(Optional<String> o, Supplier raw) {
    o.orElseGet(raw).length();
    // before: dereferenced expression 'o.orElseGet(raw)' is @Nullable; now: no error

    Function<Supplier<@Nullable String>, String> g = o::orElseGet;
    // before: referenced method returns @Nullable, but functional interface method ... returns @NonNull
    // now: no error
  }
  ```

- Proposed solution: `GenericsChecks.applyPolyNullModel` should own the decision:
  
  - The handler keeps returning the fixed models. This method replaces them at the modeled locations only once inference has resolved the nullness without skipping a modeled input; otherwise the fixed or declared nullness stays.
  - Where the model covers the return, the readers of a call's return nullness take it from that method type. Constructor calls go through the same method.
  - Method references keep the fixed models until they infer the link themselves.
  - Checks of overrides and lambdas have no call to infer from, so they treat a linked top-level parameter and a linked return both as `@Nullable`.
  
  Which model an override inherits is a separate question (F3).
  
  Sites that are wrong: `LibraryModelsHandler.java:182`, `:1527`, `:1557`, `:1818`, `:1823`, `:1841`, `:1894`, `:1924` (F3); `GenericsChecks.java:1983`, `:3519`, `:3592`; `NullAway.java:1374`, `:3009`; `AccessPathNullnessPropagation.java:1255`.
  
  Sites that are right: `LibraryModelsHandler.java:1872`; `CompositeHandler.java:382`; `GenericsChecks.java:207`, `:1345`, `:1546`, `:1602`, `:2863`, `:3165`, `:3277`; `NullAway.java:936`.
- Retest: With `Optional<String> o`: `o.orElseGet(rawSupplier).length()` and assigning that call to a non-null field are errors, and so is `Function<Supplier<@Nullable String>, String> g = o::orElseGet`. For a constructor `Lib(@PolyNull Object a, Supplier<? extends @PolyNull Object> s)`, `new Lib(nullable, () -> null)` is not an error. `o.orElseGet(() -> "a").length()` stays without an error.

### F38 major: A PolyNull return does not replace a `@Nullable` declared on the method itself, so the result stays nullable even when every linked input is non-null (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:3009-3016` · Confidence: high

- Problem: A `@NullMarked` library, which these models expect, already declares such a method `@Nullable`, so the model has no effect on it: every dereference of a non-null result is a false error.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true and the model in the reproducer: the call and a local initialized with it are both reported as @Nullable. A method with the same signature and a `nonNullReturns()` model is not reported.
  - fact: `NullAway.java:3009` returns true for a declared `@Nullable` before `hasPolyNullModel` is read. `AccessPathNullnessPropagation.java:1255` makes the same decision in dataflow, so both have to change.
  - fact: At a nested location the PolyNull model does replace the declared annotation: `List<Object> r = Lib.declNested(nonNullList)` is accepted for a method declared `List<@Nullable Object> declNested(List<@Nullable Object>)`.
- Reproducer:

  ```java
  // library, @NullMarked: static @Nullable Object decl(Supplier<? extends @Nullable Object> s)
  // PolyNull locations: Parameter(0) [TYPE_ARGUMENT 0, WILDCARD_BOUND 0], Return []
  void test() {
    Lib.decl(() -> "a").hashCode();
    // current: dereferenced expression 'Lib.decl(() -> "a")' is @Nullable
    // expected: no error
  }
  ```

- Proposed solution: The fix of F34 covers this: where the model covers the top-level return, both places read the resolved method type before the declared annotation. If that fix is deferred, the Javadoc of `polyNullLocations()` has to say that a declared `@Nullable` return wins.
- Retest: With the model in the reproducer, `Lib.decl(() -> "a").hashCode()` and a dereference of a local initialized with `Lib.decl(() -> "a")` report nothing, and `Lib.decl(() -> null).hashCode()` is an error.

### F39 minor: An override or lambda that returns its linked parameter is rejected: a top-level PolyNull parameter counts as `@Nullable` there, but the PolyNull return counts as `@NonNull` (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: For a library method such as `@PolyNull Object top(@PolyNull Object a, List<@PolyNull Object> l)`, a subclass in `@NullMarked` code has to declare `a` as `@Nullable` and then may not return it. The built-in models have no top-level PolyNull parameter, so only provided models are affected.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true and PolyNull models for `top` and for a functional interface method of the same shape: both cases of the reproducer are errors. Declaring the parameter without `@Nullable` is an error too (`parameter a is @NonNull, but parameter in superclass method ... is @Nullable`).
  - fact: With `explicitlyNullableParameters()` and `nullableReturns()` models for the same methods in place of the PolyNull ones, both cases are accepted.
  - fact: The handler method changed here is also called for the overridden method (`NullAway.java:936`) and for the parameters of a lambda (`CoreNullnessStoreInitializer.java:156`), while `overriddenMethodReturnsNonNull` and the check of a lambda's returned expression do not read the PolyNull model.
- Reproducer:

  ```java
  // library, @NullMarked: class Base { Object top(Object a, List<Object> l) }
  //                       interface FI { Object ap(Object a, List<Object> l); }
  // PolyNull locations of both: Parameter(0) [], Parameter(1) [TYPE_ARGUMENT 0], Return []
  static class Sub extends Lib.Base {
    @Override
    public @Nullable Object top(@Nullable Object a, List<Object> l) { return a; }
    // current: method returns @Nullable, but superclass method ... returns @NonNull
    // expected: no error
  }

  Lib.FI f = (a, l) -> a;
  // current: returning @Nullable expression from method with @NonNull return type
  // expected: no error
  ```

- Proposed solution: The fix of F34 covers this, since it treats both ends of the link as `@Nullable` where there is no call to infer from. If that fix is deferred, this finding is deferred with it.
- Retest: With the models in the reproducer, both `Sub.top` and the lambda `(a, l) -> a` compile without an error, and an override that declares `a` without `@Nullable` is still an error.

## Findings without a class

### F1 major: A null result of `orElseGet` or `computeIfAbsent` is no longer reported when the receiver's type argument is a wildcard, such as `Optional<? extends String>` (result-fidelity, tests)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:105-110` · Confidence: high

- Problem: The substituted return type is then the wildcard itself, and the inferred `@Nullable` is never put on it. Code that throws a `NullPointerException` compiles without a warning, and no test calls either method on such a receiver.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the base reports both lines of the reproducer and the head neither. `Optional<?>`, a `var` local holding the result, and passing the result to a non-null parameter lose the error in the same way.
  - fact: `NestedTypePathUpdater.java:109`: `return updateKind == UpdateKind.ADD_ANNOTATION ? t : updateLeaf(t);`. The comment above it relies on "the dedicated top-level parameter/return model", which `LibraryModelsHandler.java:1823-1826` now turns off wherever a PolyNull return exists.
  - fact: The nullable result is inferred and then lost: `field = o.orElseGet(() -> null)` with a non-null `field` is still reported as an inference failure at the head.
  - fact: A captured type argument is not affected: `s.findFirst().orElseGet(() -> null).length()` for `Stream<? extends String> s` is reported at both revisions.
- Reproducer:

  ```java
  void test(Optional<? extends String> o, Map<String, ? extends List<String>> m) {
    o.orElseGet(() -> null).length();
    // before: dereferenced expression 'o.orElseGet(() -> null)' is @Nullable
    // now: no error; expected: the same error as before

    m.computeIfAbsent("k", k -> null).size();
    // before: returning @Nullable expression from method with @NonNull return type
    // now: no error; expected: the dereferenced result is @Nullable
  }
  ```

- Proposed solution: Applying the resolved nullness to a return type that is a wildcard has to change what a read of that type yields. Either capture the receiver type before it is substituted into the method type, or put the annotation on the wildcard's effective upper bound, as `visitCapturedType` does. Add tests for the receivers in the reproducer and for `Optional<?>`.
- Retest: With `Optional<? extends String> o` and `Optional<?> q`, `o.orElseGet(() -> null).length()` and `q.orElseGet(() -> null).hashCode()` report a @Nullable dereference; so do `computeIfAbsent("k", k -> null).size()` on `Map<String, ? extends List<String>>` and the result read through a `var` local. A test covers a wildcard receiver for each of the two methods.

### F3 major: The inherited `Map.computeIfAbsent` model replaces the signature that an override in `@NullMarked` source declares, so calls to the override get both missed and false errors (correctness, result-fidelity, architecture)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Problem: The body of the override is still checked against its own annotations, so a function that returns null can cause a `NullPointerException` that is reported neither in the body nor at the call.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true at both revisions, with the results in the reproducer. A method reference to a @Nullable method and a `Function<String, @Nullable String>` variable passed to `Strict.computeIfAbsent` are also errors only at the base.
  - fact: `LibraryModelsHandler.java:1927` passes `/* allowInheritedModelLookup= */ true` for every method.
  - fact: The same file states the opposite rule for fixed return models (`LibraryModelsHandler.java:245-247`): "the overriding method carries its own annotations, and an inherited model must not override them (issue #445)".
- Reproducer:

  ```java
  static class Strict extends HashMap<String, String> {
    @Override
    public String computeIfAbsent(String k, Function<? super String, ? extends String> f) {
      return f.apply(k).trim();
    }
  }

  static class Defaulting extends HashMap<String, String> {
    @Override
    public String computeIfAbsent(
        String k, Function<? super String, ? extends @Nullable String> f) {
      String r = f.apply(k);
      return r == null ? "default" : r;
    }
  }

  void test(Strict s, Defaulting d) {
    s.computeIfAbsent("k", k -> null); // throws NullPointerException
    // before: returning @Nullable expression from method with @NonNull return type
    // now: no error; expected: an error
    d.computeIfAbsent("k", k -> null).length();
    // before: no error; expected: no error
    // now: dereferenced expression 'd.computeIfAbsent("k", k -> null)' is @Nullable
  }
  ```

- Proposed solution: An override declared in annotated source should be checked by its own signature. The inherited model should cover only overrides without nullness annotations of their own, such as `HashMap.computeIfAbsent`. Library classes that are null-marked only through a model have to keep inheriting it, so "is the method annotated" alone may not separate the two.
- Retest: On `@NullMarked` source subclasses of `HashMap<String, String>`: `strict.computeIfAbsent("k", k -> null)` and the same call with a method reference to a @Nullable method are errors, and `defaulting.computeIfAbsent("k", k -> null).length()` is not. `mapComputeIfAbsentModelAppliesToOverride` still passes.

### F4 major: After `map.computeIfAbsent(k, f)` with a lambda or method reference that returns null, `map.get(k)` is still treated as non-null, so its dereference is not reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1241-1254` · Confidence: high

- Problem: The model now accepts such functions, but dataflow still records the map entry as non-null after the call. If the function returns null, no entry is stored and `map.get(k)` returns null. Before the change NullAway rejected the function itself, so this code now compiles without any error.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the head reports nothing for the reproducer. The base reports the lambda (`returning @Nullable expression from method with @NonNull return type`) and the method reference (`referenced method returns @Nullable, but functional interface method ... returns @NonNull`).
  - fact: `AccessPathNullnessPropagation.java:1190`: `// TODO: For now, Function<K, V> implies a @NonNull V.` Line 1209 then runs `bothUpdates.set(getAccessPath, NONNULL);` unless the javac type of the function argument has a @Nullable second type argument.
  - fact: With a variable declared `Function<String, @Nullable String>`, both revisions do report the dereference of `m.get("k")`.
- Reproducer:

  ```java
  static @Nullable String nullableMapping(String s) { return null; }

  void test(Map<String, String> m, Map<String, String> m2) {
    m.computeIfAbsent("k", k -> null);
    // current: no error; expected: dereferenced expression 'm.get("k")' is @Nullable
    m.get("k").length();

    m2.computeIfAbsent("k", Test::nullableMapping);
    // current: no error; expected: the same error
    m2.get("k").length();
  }
  ```

- Proposed solution: Where a PolyNull model applies to the call, dataflow should set the `get(k)` access path from the resolved nullness of the call's result, not from the annotations on the javac type of the function argument.
- Retest: `m.computeIfAbsent("k", k -> null); m.get("k").length();` and the same with a method reference to a @Nullable method each report an error, while `m.computeIfAbsent("k", k -> "a"); m.get("k").length();` reports none.

### F33 major: NullAway crashes on every call of `Properties.computeIfAbsent`, because the inherited `Map` model is applied to a parameter declared `Function<? super Object, ?>` (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:134-137` · Confidence: high

- Problem: The compilation fails with an unhandled exception, whatever function is passed. The same happens for any compiled class that overrides `computeIfAbsent` with an unbounded wildcard in this position.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true: the head throws for a lambda, a method reference, and a `Function<Object, Object>` variable; the base compiles all three without an error. The head also throws with only JSpecifyMode=true and JSpecifyJDKModels=true.
  - fact: Stack trace: `com.google.common.base.VerifyException: unbounded wildcard has no corresponding formal type variable`, at `NestedTypePathUpdater.visitWildcardType(NestedTypePathUpdater.java:122)`, from `PolyNullInference.createContext(PolyNullInference.java:137)`.
  - fact: `Properties` in the JDK declares `computeIfAbsent(Object key, Function<? super Object, ?> mappingFunction)`. The `Map` model names the path type argument 1, then the wildcard bound, and is looked up for `Properties` through the inherited lookup in `OptimizedLibraryModels.polyNullLocations` (`LibraryModelsHandler.java:1924-1931`). For a wildcard read from a class file, `Type.WildcardType.bound` can be null; an override of the same shape in the source being compiled does not crash.
  - fact: `HashMap`, `LinkedHashMap`, `TreeMap`, `Hashtable`, `WeakHashMap`, `EnumMap`, `ConcurrentHashMap`, `ConcurrentMap`, and `ConcurrentSkipListMap` do not crash.
  - fact: With `NestedTypePathUpdater.visitClassType` taking the missing type variable from the type parameters of the class (`t.tsym.type.getTypeArguments().get(argIndex)`), the crash is gone for `Properties` and for a compiled override of the same shape.
- Reproducer:

  ```java
  void test(Properties p) {
    p.computeIfAbsent("k", k -> "v");
    // before: no error; expected: no error
    // now: An unhandled exception was thrown by the Error Prone static analysis plugin.
  }
  ```

- Proposed solution: An unbounded wildcard with no recorded type variable should use the type parameter of the class it is an argument of. `visitClassType` knows both the class and the argument index. `visitCapturedType` already handles a missing type variable; `visitWildcardType` does not.
- Retest: `properties.computeIfAbsent("k", k -> "v")` compiles without an error or an exception, and so does the same call on a class from a compiled library that overrides `computeIfAbsent(String, Function<? super String, ?>)`.

### F36 major: Two PolyNull locations on one parameter or return type, an outer and a nested one, reject valid calls: inference keeps only the outer location (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:134-142` · Confidence: high

- Problem: For a parameter such as `@PolyNull List<@PolyNull Object>`, a nullable type argument is not seen by inference, so the linked nullness becomes non-null and the argument is then rejected. The return type has the same problem. The model loads without a complaint.
- Evidence:
  - fact: With JSpecifyMode and JSpecifyExperimental on, the head reports all three calls of the reproducer. `Supplier<? extends Object>` with the outer and the nested location fails in the same way, and so does an array passed to `both(Object... xs)` modeled at the array and at its elements.
  - fact: `PolyNullInference.java:137` replaces the type at each location in turn. Replacing the outer location puts the inference variable in place of the whole type; the nested location is then either overwritten or no longer found. The return type is handled the same way at lines 146-156.
  - fact: `applyToMethodType` adds annotations and replaces nothing, so it does apply both locations once the nullness is known.
  - fact: The Javadoc of `polyNullLocations()` promises inference variables "at the modeled input locations", and nothing rejects or excludes nested pairs.
- Reproducer:

  ```java
  // library: static Object olist(List<Object> l)
  //   PolyNull locations: Parameter(0) [], Parameter(0) [TYPE_ARGUMENT 0], Return []
  // library: static List<Object> rl(List<Object> l)
  //   PolyNull locations: Parameter(0) [TYPE_ARGUMENT 0], Return [], Return [TYPE_ARGUMENT 0]
  // library: static Object both(Object... xs)
  //   PolyNull locations: Parameter(0) [], Parameter(0) [ARRAY_ELEMENT], Return []
  void test(List<@Nullable Object> ln, @Nullable Object[] na) {
    Lib.olist(ln);
    // current: List<@Nullable Object> cannot be converted to List<Object>; expected: no error
    Lib.both(na);
    // current: @Nullable Object [] cannot be converted to Object []; expected: no error
    @Nullable List<@Nullable Object> x = Lib.rl(new ArrayList<>());
    // current: List<Object> cannot be converted to @Nullable List<@Nullable Object>; expected: no error
  }
  ```

- Proposed solution: Do not replace a type that has to keep its structure for another location. For example, build one method type per location, each with the same inference variable at that location only, and generate the constraints for each of them. Another order of replacement does not help, since the outer replacement always drops the nested one.
- Retest: With the models of the reproducer, its three calls report no error, and `olist(ln).hashCode()` and `both(na).hashCode()` report only the dereference. A `Supplier<? extends Object>` parameter modeled at the top level and at its wildcard bound accepts a `Supplier<@Nullable Object>`. A model with such a pair being rejected at load time is accepted too.

### F11 minor: The PolyNull inference failure message names neither the called method nor what is linked, so a user cannot tell what conflicts (naive-reader, telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26-28` · Confidence: high

- Problem: The link comes from a library model that the source does not show, and "polymorphic nullness" is a term that no annotation or document the user sees mentions.
- Evidence:
  - fact: For `PolyNullMethods.first(nonNullList, nullableList)` the head reports `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`.
  - fact: The messages next to it name their subject, as in `inference failure: type variable %s constrained to be both @NonNull and @Nullable` (`GenericsChecks.java:1496-1498`).
- Proposed solution: Name the invoked method and the library model, in words that fit arguments that disagree as well as a result target that rejects null. For the call above: `inference failure: the library model for 'first' requires the same nullness at several places in its signature, but this call requires both @NonNull and @Nullable there`. The tests that expect the current text change with it.
- Retest: The errors for `PolyNullMethods.first(List<Object>, List<@Nullable Object>)` and for a generic PolyNull call each name the called method and can be understood without the term "polymorphic nullness".
- Introduced by: 35508b97919215352f95461fc528657d145fab75

### F13 minor: A PolyNull location on a method type variable, as in `<T> List<@PolyNull T> copy(List<@PolyNull T>)`, rejects nullable arguments unless `T` also has a modeled nullable upper bound, which the Javadoc does not say (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1631-1645` · Confidence: high

- Problem: A model author who follows the `polyNullLocations()` Javadoc gets false errors on the calls the model is meant to allow.
- Evidence:
  - fact: With only the two PolyNull locations modeled, the head reports the reproducer. With a `methodTypeVariablesWithNullableUpperBounds` entry for `T` it reports nothing.
  - fact: The arguments are constrained against the original method type as well as the PolyNull one, so `T` itself has to be nullable.
  - fact: The test models add such an entry for every type variable of the generic `PolyNullMethods` methods.
- Reproducer:

  ```java
  // library: static <T> List<T> copy(List<T> l)
  // PolyNull locations: Parameter(0) [TYPE_ARGUMENT 0], Return [TYPE_ARGUMENT 0]
  void test(List<@Nullable Object> b) {
    List<@Nullable Object> r = Lib.copy(b);
    // current: inference failure: type variable T is constrained to be @Nullable, but its upper
    //          bound requires it to be @NonNull (and two "incompatible types" errors)
    // expected: no error
  }
  ```

- Proposed solution: State the requirement in the Javadoc of `polyNullLocations()`: a method type variable at a PolyNull location also needs an entry in `methodTypeVariablesWithNullableUpperBounds()`. If the entry should not be needed, the original signature must not constrain a type variable at the modeled locations.
- Retest: Either the Javadoc names the entry a method type variable needs, or, with only the PolyNull locations modeled, `List<@Nullable Object> r = Lib.copy(b);` and `List<@Nullable Object> r = Lib.copy(new ArrayList<>());` report no error.

### F14 minor: A second provider with a PolyNull model for the same method stops every compilation, even when `IgnoreLibraryModelsFor` names that method (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1536-1545` · Confidence: high

- Problem: Every other kind of library model is merged across providers. Each PolyNull model NullAway adds later will break users who already model that method, and they cannot work around it with an option.
- Evidence:
  - fact: With a provider that returns exactly the built-in locations for `Optional.orElseGet`, compiling `class Hi {}` fails with `Failed to initialize com.uber.nullaway.NullAway`, caused by `Multiple PolyNull library model providers for ...`. The result is the same with `-XepOpt:NullAway:IgnoreLibraryModelsFor=java.util.Optional.orElseGet`.
  - fact: `shouldSkipModel(method)` is consulted only at `LibraryModelsHandler.java:1550`, after the exception.
  - fact: With ignored methods left out of the second-provider check, that compilation succeeds and all 35 PolyNull and library-model tests pass, `rejectsTopLevelOnlyPolyNullModelsEvenWhenSkipped` included.
- Proposed solution: Leave ignored methods out of the second-provider check, and accept a second provider whose locations are identical. The option drops the model of every provider, so a user's own different model still cannot replace a built-in one; if it should, prefer the external provider instead of throwing.
- Retest: A provider that repeats the built-in `orElseGet` locations compiles, and so does one with different locations when `IgnoreLibraryModelsFor=java.util.Optional.orElseGet` is set; the same holds for `Map.computeIfAbsent`.

### F15 minor: The `polyNullLocations()` Javadoc states two rules that inference does not follow: that all inputs must have the same nullness, and that explicit type arguments seed the inference (comments, intent-scope)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:147-149` · Confidence: high

- Problem: This Javadoc is the only contract a model author has.
- Evidence:
  - fact: Compiled with JSpecifyMode=true, JSpecifyExperimental=true, OnlyNullMarked=true, with the results in the reproducer. `genericMethodInfersTypeArgumentsAndPolyNullTogether` also expects `genericFirst(nonNull, () -> nullable)` to be accepted.
  - fact: Only inputs in invariant positions have to agree: `customLibraryModelRejectsIncompatibleInvariantArguments` expects a failure for `first(List<Object>, List<@Nullable Object>)`.
  - fact: `PolyNullInference.createContext` replaces the substituted type at every modeled location with the shared variable, so the nullness of the explicit type argument is dropped there.
- Reproducer:

  ```java
  void test(String nonNull, @Nullable String nullable) {
    // Javadoc: rejected, the inputs differ. Actual: accepted, and the result is @Nullable
    PolyNullMethods.genericFirst(nonNull, () -> nullable);
    // Javadoc: seeded as @Nullable, so a dereference error. Actual: no error
    PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull).hashCode();
    // Javadoc: seeded as @NonNull, so an error. Actual: no error
    PolyNullMethods.<String, String>genericFirst(nullable, () -> nullable);
  }
  ```

- Suggestion:

  ```java
     * references. One nullness is inferred for all modeled locations of a call: {@code @Nullable}
     * where an input or the type the result is assigned to requires it, and {@code @NonNull}
     * otherwise. A call for which no single nullness fits is rejected. Explicit method type arguments
     * do not affect the nullness at a modeled location. This model is used only in JSpecify mode,
     * when JSpecify JDK
  ```

- Retest: The Javadoc gives the right result for `genericFirst(nonNull, () -> nullable)`, for `first(List<Object>, List<@Nullable Object>)`, and for `<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull)`, whether that is the current result or a changed one.

### F16 minor: The `polyNullLocations()` Javadoc does not say that NullAway fails to start when a receiver location is used or two providers model the same method (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:155-163` · Confidence: high

- Problem: A reader of "can be represented but are not yet supported" expects the location to be ignored, and nothing hints that a method NullAway already models, such as `Optional.orElseGet`, cannot be modeled again.
- Evidence:
  - fact: `CombinedLibraryModels` throws `IllegalArgumentException` for both (`LibraryModelsHandler.java:1532-1545`) while NullAway is being initialized, whether or not the code calls the method.
- Proposed solution: State together which inputs are rejected with an `IllegalArgumentException`: a receiver location, a method with only top-level locations, and a method that another provider already models, NullAway's built-in models included, as far as that stays rejected after F14.
- Retest: From the Javadoc alone, a reader can tell what happens when a provider returns a receiver location, and when it models a method NullAway already has a PolyNull model for.

### F17 minor: `PolyNullLocation` and `polyNullLocations()` have no example of how a signature maps to locations (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:367-376` · Confidence: high

- Problem: A model author has to work out that one method takes several map entries, that a wildcard bound is a path step of its own, and that a top-level return has an empty path.
- Evidence:
  - fact: `Optional.orElseGet(Supplier<? extends T>)` needs two locations: `Parameter(0)` with the path `TYPE_ARGUMENT 0, WILDCARD_BOUND 0`, and `Return()` with an empty path (`LibraryModelsHandler.java:1229-1240`).
- Proposed solution: Show that model as the example: the signature `@PolyNull T orElseGet(Supplier<? extends @PolyNull T>)` and its two locations.
- Retest: The public Javadoc shows one method signature and the full set of locations that models it, including a nested path.

### F18 minor: The comment on `visitCapturedType` says the backing wildcard is preserved, but the method replaces it, and the reason for doing so was deleted (comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:141` · Confidence: high

- Problem: Without the reason, a maintainer can simplify the method to annotate the capture itself, and wildcard-bound checks would then miss the annotation.
- Evidence:
  - fact: The method builds `updatedWildcard` and returns `replaceCapturedTypeWildcard(t, updatedWildcard)`.
  - fact: The removed comment read: "A direct annotation on the capture is insufficient because effective-bound computations unwrap the backing wildcard, so updates must be reflected there."
- Suggestion:

  ```java
    /**
     * Updates the backing wildcard of a captured type, or returns the replacement type where a
     * replacement path ends at the capture.
     *
     * <p>A direct annotation on the capture is insufficient because effective-bound computations
     * unwrap the backing wildcard, so updates must be reflected there.
     */
  ```

- Retest: The comment says that an added annotation goes to the backing wildcard, and why annotating the captured type itself is not enough.
- Introduced by: 96f8f5ea8adf4ddfdd6e8b17f092b2035a153c58

### F19 minor: `addAnnotation` and `replaceType` no longer document that they return the same instance when nothing changes (comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:36-46` · Confidence: high

- Problem: Callers compare the result with the input by reference, so a refactoring that returns an equal copy would mark a location as applied when it was not.
- Evidence:
  - fact: The removed class comment said the visitor returns "the original type if no change was made".
  - fact: `PolyNullInference.createContext` tests `replaced != updated` to decide whether to record a location, and `applyToMethodType` tests `updatedParameterType != parameterType`.
  - fact: At a wildcard the two methods differ: `addAnnotation` returns it unchanged and `replaceType` replaces it (line 109).
- Proposed solution: Say, on both methods or once on the class, that `type` itself is returned where the path does not match, and for `addAnnotation` also where it ends at a wildcard, as far as that stays so after F1.
- Retest: The Javadoc of the class or of both methods states the identity of the result when nothing changes.
- Introduced by: 96f8f5ea8adf4ddfdd6e8b17f092b2035a153c58

### F20 minor: No test fails when PolyNull is left out of generic inference, although `genericMethodInfersTypeArgumentsAndPolyNullTogether` is named for it (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1600-1617` · Confidence: high

- Problem: The existing generic tests give the same errors when PolyNull is inferred by the separate, later path. The difference shows only when a PolyNull call is an argument of another generic call, and no test has one.
- Evidence:
  - fact: With line 1603 changed to `if (false && !polyNullLocations.isEmpty())`, all 35 tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `LibraryModelsHandlerTest` pass.
  - fact: With that change, the second call of the reproducer reports `passing @Nullable parameter 'PolyNullMethods.genericFirst(nonNull, () -> nullable)' where @NonNull is required` instead of the dereference.
- Reproducer:

  ```java
  static <X extends @Nullable Object> X id(X x) { return x; }

  void test(String nonNull, @Nullable String nullable) {
    id(PolyNullMethods.genericFirst(nonNull, () -> nonNull)).hashCode();
    // BUG: Diagnostic contains: dereferenced expression 'id(PolyNullMethods.genericFirst(nonNull, () -> nullable))' is @Nullable
    id(PolyNullMethods.genericFirst(nonNull, () -> nullable)).hashCode();
  }
  ```

- Proposed solution: Add the reproducer as a test.
- Retest: A test with a PolyNull call as an argument of a generic method passes at the head and fails when no PolyNull context is created in `generateConstraintsForCall`.

### F21 minor: `genericMethodAcceptsCompatibleExplicitTypeArguments` passes even when PolyNull is not applied to calls with explicit type arguments (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:344-352` · Confidence: high

- Problem: The test only expects silence and never uses a result, so the nullness inferred for such calls is unchecked, although the class Javadoc lists "inferred and explicit method type arguments".
- Evidence:
  - fact: With `applyPolyNullModel` skipped where `explicitTypeArgs` is not empty, all 35 tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `LibraryModelsHandlerTest` pass.
  - fact: With that change the first call of the reproducer is reported and the second is not, the reverse of the head.
- Reproducer:

  ```java
  // Expected and current: no error
  PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull).hashCode();
  // BUG: Diagnostic contains: dereferenced expression
  PolyNullMethods.<String, String>genericFirst(nullable, () -> nonNull).hashCode();
  ```

- Proposed solution: Dereference the results, and add a call that must be reported.
- Retest: A test with explicit type arguments asserts the nullness of the result for a non-null and for a nullable input, and fails when the PolyNull model is not applied to such calls.

### F22 minor: Only assignment is tested as a result target of a PolyNull call; variable, return, conditional, and parenthesized targets are not (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3642-3654` · Confidence: high

- Problem: Dropping one of them makes NullAway reject valid code, and no test notices.
- Evidence:
  - fact: With the condition reduced to `if (!(parent instanceof AssignmentTree))`, all 35 tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `LibraryModelsHandlerTest` pass. The reproducer then reports `incompatible types: List<Object> cannot be converted to List<@Nullable Object>`; a variable initializer and a conditional branch fail in the same way.
  - fact: The mutation run reports line 3642 (`while (parent instanceof ParenthesizedTree)`) as survived and line 3644 as not reached.
- Reproducer:

  ```java
  // Expected and current: no error
  List<@Nullable Object> result(PolyNullOverrides.Base base, List<Object> unrelated) {
    return base.nested(new ArrayList<>(), unrelated);
  }
  ```

- Proposed solution: Test each context with a call whose arguments leave the nullness open, as in the reproducer, so that the target decides and the expected result does not depend on the failure message.
- Retest: Tests cover a variable initializer, a `return`, a conditional branch, and a parenthesized right-hand side, and each fails when its context is removed from the method.

### F23 minor: No test covers a failed generic inference that involves a PolyNull call but not its PolyNull variable (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:177-183` · Confidence: high

- Problem: If the check matched every variable, an ordinary conflict on a type variable would be reported as a PolyNull conflict.
- Evidence:
  - fact: With `containsInferenceVariable` always returning true, all tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, `LibraryModelsHandlerTest`, and `JSpecifyJDKModelsTest` pass, and the reproducer reports `polymorphic nullness constrained to both @NonNull and @Nullable`.
- Reproducer:

  ```java
  static <Y extends @Nullable Object> Y pick(List<Y> a, List<Y> b) { throw new RuntimeException(); }

  void test(List<String> nonNull, List<@Nullable String> nullable) {
    // BUG: Diagnostic contains: type variable Y constrained to be both @NonNull and @Nullable
    PolyNullMethods.genericFirst(pick(nonNull, nullable), () -> "x");
  }
  ```

- Proposed solution: Add the reproducer as a test.
- Retest: A test asserts that a conflict on an ordinary type variable inside a PolyNull call names that type variable.

### F24 minor: PolyNull models on array elements and on the return type alone are accepted but never tested (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3592-3594` · Confidence: high

- Problem: `PolyNullLocation` accepts any type path, and this branch exists only for a model without parameter locations.
- Evidence:
  - fact: Every location in `TestLibraryModels.createPolyNullLocations` is top-level or uses `TYPE_ARGUMENT` and `WILDCARD_BOUND`, and every modeled method has a parameter location.
  - fact: With this branch disabled, and separately with replacement at `ARRAY_ELEMENT` disabled, all tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, `LibraryModelsHandlerTest`, and `JSpecifyJDKModelsTest` pass.
  - fact: For a model of `static List<@PolyNull Object> ret()`, `List<@Nullable Object> x = Lib.ret();` is an error at the head and accepted with this branch disabled.
- Proposed solution: Add one test model with an array-element location and one with only a return location.
- Retest: A test uses a PolyNull model with an `ARRAY_ELEMENT` path and one with only a return location, and each fails when the corresponding handling is removed.

### F25 minor: `CombinedLibraryModels` removes fixed models at PolyNull locations that `OptimizedLibraryModels` filters again at every lookup (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1581-1597` · Confidence: high

- Problem: The lookup filter covers both exact and inherited PolyNull locations, so the filter at construction changes no result, and the precedence rule has to be kept in step in two places.
- Evidence:
  - fact: `hasNonNullReturn`, `hasNullableReturn`, `parameterModelsWithoutPolyNull`, and `nestedAnnotationsForMethods` in `OptimizedLibraryModels` filter by `polyNullLocations(symbol, types)`, which looks up the method itself first and then the overridden ones.
  - fact: With the construction-time filters disabled, all tests of `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, `LibraryModelsHandlerTest`, and `JSpecifyJDKModelsTest` pass.
- Proposed solution: With the fix of F34 neither filter is needed. Without it, delete `removePolyNullParameterModels`, `removePolyNullReturnModels`, and the filter loop over `nestedAnnotationsBuilder`; the lookup-time filter then stays, since inherited models need it.
- Retest: The rule that a PolyNull location overrides a fixed model is applied in one place, and the inherited-precedence tests in `PolyNullLibraryModelsTests` pass.

### F26 minor: `CompositeHandler` repeats on every lookup the PolyNull validation that `CombinedLibraryModels` already does at load time (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java:391-407` · Confidence: high

- Problem: Only one handler provides locations, so these branches are reached only by the mock handlers in the tests.
- Evidence:
  - fact: `LibraryModelsHandler.java:1532-1549` makes the same three checks when the models are loaded.
  - fact: `LibraryModelsHandler` is the only class in `nullaway/src/main` besides `CompositeHandler` that overrides `onGetPolyNullLocations`.
- Proposed solution: Return the first non-empty result, and drop the checks and their three mock-based tests.
- Retest: The receiver and nested-location rules are checked by one piece of code, and invalid library models are still rejected at load time.

### F27 nit: The comments in `PolyNullInference` call the substituted method type an "overlay" without defining it, and do not say that `locations` omits models whose path did not match (naive-reader, vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:30-34` · Confidence: high

- Problem: A reader who takes `locations` for the full model misreads `hasInputLocations()`, which decides whether inference runs at all.
- Evidence:
  - fact: Lines 30, 36, 41, and 104 use "overlay"; the word occurs nowhere else in the Java sources, and the field is named `inferenceMethodType`.
  - fact: `createContext` adds a location to `appliedLocations` only where `replaceType` returned a different type.
- Proposed solution: Say that `inferenceMethodType` is the method type with `inferenceVariable` substituted at each location, and that `locations` holds only the modeled locations found in that type. Use `inferenceMethodType` in place of "overlay" at lines 36, 41, and 104 too.
- Retest: The record comment says what `inferenceMethodType` contains and which modeled locations are missing from `locations`, and no comment in the class uses "overlay".

### F28 nit: `substituteTypeArgsInGenericMethodType` now also applies handler and PolyNull models, but its summary mentions only the substitution (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3197-3199` · Confidence: high

- Problem: The `@return` line says library models are applied, but after a failed inference the PolyNull model is not.
- Evidence:
  - fact: The method calls `handler.onOverrideMethodType` and then `applyPolyNullModel`, except where `genericInferenceFailed` is true (`GenericsChecks.java:3277-3288`).
- Proposed solution: State the whole result in the summary, and the inference-failure case on `@return`.
- Retest: The comment says that library models are applied and what happens to the PolyNull model after a failed inference.

### F29 nit: `OptimizedLibraryModels.polyNullLocations` has no Javadoc, though its lookup order decides which model wins on an override (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Evidence:
  - fact: `AGENTS.md`: "Whenever you add a non-trivial method, add Javadoc, even if it's a private method."
  - fact: `lookupHandlingOverrides` returns a single symbol: a model on the method itself wins over one on an overridden method, and the two are not merged.
- Proposed solution: Say that the model of the method itself is returned if there is one, otherwise that of an overridden method, and that the two are not combined.
- Retest: The method has a Javadoc that states which model is returned for an override that has its own.
- Introduced by: 0cb24791190f8d6d44f3486a774561b5a62f7179

### F30 nit: `createInferenceVariable` takes a `group` number that is always 0, and two other checks the change adds never take effect (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:186-190` · Confidence: high

- Evidence:
  - fact: `PolyNullInference.java:114-115` is the only call and passes 0.
  - fact: `PolyNullInference.java:121` tests `parameterIndex < 0`, but the constructor of `Parameter` rejects a negative index.
  - fact: `GenericsChecks.java:3612` tests `resolved != null`, but `PolyNullInference.resolveContext` always returns `NULLABLE` or `NONNULL`.
- Proposed solution: Drop the parameter, name the variable `$PolyNull`, and remove the two checks.
- Retest: `createInferenceVariable` has no parameter with a constant argument, and neither the negative-index check nor the null check on the result of `resolveContext` remains.
- Introduced by: 35508b97919215352f95461fc528657d145fab75

### F31 nit: `rejectsTopLevelOnlyPolyNullModelsPerMethod` stops at the first failing combination and does not say which one failed (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:101-120` · Confidence: high

- Evidence:
  - fact: The loop runs over `ImmutableSet.of(parameter)`, `ImmutableSet.of(result)`, and `ImmutableSet.of(parameter, result)`; the `assertThrows` in it has no message.
- Proposed solution: Give each set its own test through one shared helper, named for the locations it models.
- Retest: With rejection disabled for two of the three sets, the report names both.

### F32 nit: `polyNullLocationPositionsRepresentReceiverParameterAndReturn` reads back the values it passed to record constructors, and hides the negative-index check at its end (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:60-70` · Confidence: high

- Problem: Only a broken Java record would fail the first three assertions. The last one checks the only behavior these records add, and the test name does not mention it.
- Evidence:
  - fact: `PolyNullLocation` declares no constructor or accessor of its own; only `Parameter` validates its argument.
- Proposed solution: Keep the negative-index assertion as a test of its own, such as `negativeParameterIndexIsRejected`, and drop the read-back assertions.
- Retest: A test whose name states that a negative parameter index is rejected exists, and no test only reads back record components.
