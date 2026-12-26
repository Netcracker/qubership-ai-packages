# Review ledger: PolyNull support for library models

 · revision e28cc72601f15d61b7e5cf364fc5a6ca7a30430d

Result: REQUEST_CHANGES (13 major, 23 minor, 9 nit)
Axes run: correctness (single, profile medium; read-gap pass run; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 2186 lines (0%), scanned only: 0, shards/unread.md), change-reach (single, profile medium), change-description (group-1, profile medium), comments (group-1, run again single for a missing skill, profile medium), naive-reader (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 1374 lines (0%), scanned only: 410 (30%), shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not in the read-gap pass; not read: 0 of 1374 lines (0%), scanned only: 410 (30%), shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; read-gap pass run; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not in the read-gap pass; not read: 410 of 1374 lines (30%, test fixtures), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not in the read-gap pass; not read: 410 of 1374 lines (30%, test fixtures), scanned only: 964 (70%), shards/unread.md), measurements (coverage and mutation ran (cribro, :nullaway:test)), family-sweep (fam1 (root cause F41), fam2 (root cause F43), fam3 (merged into F12)); skipped: problem-fit (the commit messages claim no user benefit and link no feature request), security (no trust boundary, secret, dependency or external input handling changes), formats (no hand-written configuration format changes), helm-charts (no chart), agent-instructions (no instruction file or decision record changes); failed: none

## Class C2: The report of a failed PolyNull inference has no single owner

Root cause: The joint and the separate solver runs each decide whether, what, and where to report a failure (F41 carries the fix).

### F4 major: With `WarnOnGenericInferenceFailure` off, a failed PolyNull inference on a generic method reports nothing, so a `@Nullable` value reaches a `@NonNull` target (correctness,reliability,least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3279-3280` · Confidence: high

- Problem: The flag is off by default when `JSpecifyJDKModels=true` is set without `JSpecifyExperimental`. When joint inference fails, the PolyNull model is not applied and the fixed models at its locations are already filtered out, so the result reads as non-null. It affects custom models on generic methods. A non-generic PolyNull call with the same conflict is reported whatever the flag says.
- Evidence:
  - fact: Run in a test extending NullAwayTestsBase with `-XepOpt:NullAway:OnlyNullMarked=true` through `./gradlew :nullaway:test --tests <probe>`, the JSpecify experimental flags and `WarnOnGenericInferenceFailure=false`: the line above produces no diagnostic. With the flag on it reports `inference failure: type variable T constrained to be both @NonNull and @Nullable`.
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3279`: `return invocationTree == null || genericInferenceFailed ? modeledMethodType : applyPolyNullModel(`; `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1463` reports the joint failure only `if (config.warnOnGenericInferenceFailure()`.
  - fact: `ErrorProneCLIFlagsConfig.java:319-320`: `flags.getBoolean(FL_WARN_ON_GENERIC_INFERENCE_FAILURE).orElse(jspecifyExperimental)`.
  - fact: With the flag off, `field = PolyNullMethods.genericObject(n, s)` also reports nothing, while the non-generic `field = o.orElseGet(s)` with `Supplier<@Nullable String> s` still reports the PolyNull inference failure.
  - fact: With the flag off, `f = PolyNullMethods.genericObject(n, () -> n)` reports only `returning @Nullable expression` on the lambda, not the assignment.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  // -XepOpt:NullAway:HandleWildcardGenerics=true -XepOpt:NullAway:WarnOnGenericInferenceFailure=false
  Object field = new Object();
  void test(@Nullable Object n) {
    // current: no diagnostic; expected: an error
    field = PolyNullMethods.genericFirst(n, () -> "x");
  }
  ```

- Proposed solution: Fixed by the single report decision in F41, point (2). If F41 is deferred, this is deferred with it.
- Retest: With the warning flag off, `field = PolyNullMethods.genericFirst(n, () -> "x")` with `@Nullable Object n` must produce a diagnostic, and so must `return PolyNullMethods.genericFirst(n, () -> "x");` in a method returning non-null `Object`.

### F41 major: What NullAway reports for a failed PolyNull inference is decided in two separate catch blocks, so the warning flag, the text, and the blamed code depend on which solver run failed (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3692-3707` · Confidence: high

- Problem: A user gets a different result for the same PolyNull conflict depending on whether the method is generic, has explicit type arguments, or is nested in another call. The conflict can be silent, reported under the name of an ordinary type variable, or placed on an outer call, and a failure that is not a PolyNull conflict can be reported as one. Correcting one catch block leaves the other as it is.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1463-1464` reports only `if (config.warnOnGenericInferenceFailure() && ...)` and chooses the text with `inferenceFailureMessage`; `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3616-3617` calls `reportPolyNullInferenceFailure` for any `UnsatisfiableConstraintsException`, with no flag check and no check of the failing variable.
  - fact: Probe at head, `./gradlew :nullaway:test --tests <probe>` with the JSpecify experimental flags and `OnlyNullMarked=true`: with `WarnOnGenericInferenceFailure=false`, `field = genericObject(n, () -> "x")` and `field = genericFirst(n, () -> "x")` give no diagnostic, while `field = o.orElseGet(s)` gives `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`.
  - fact: Same probe, flag on: `genericFirst(n, () -> "x")` gives `inference failure: type variable T constrained to be both @NonNull and @Nullable`; `genericObject` with the same arguments gives the polymorphic-nullness text.
  - fact: Same probe, flag on: for `field = id(\n genericObject(n, () -> "x"));` the polymorphic-nullness warning has its caret on `id(`.
  - fact: Same probe, flag off: `field = o.orElseGet(() -> pick(x, y))` gives the polymorphic-nullness warning and an incompatible-types warning, and nothing about `pick`'s type variable `V`.
  - fact: Re-run for this review at head: with the flag off, `genericObject(n, () -> "x")` is silent, `o.orElseGet(s)` is reported, and `o.orElseGet(() -> pick(x, y))` gives only the PolyNull and incompatible-types warnings; with the flag on, `genericFirst` blames `T` and the `id(...)` case is reported on `id(`.
- Reproducer:

  ```java
  // Object field; @Nullable Object n; Optional<String> o; Supplier<@Nullable String> s
  field = PolyNullMethods.genericObject(n, () -> "x"); // flag off: no diagnostic
  field = o.orElseGet(s);                              // flag off: reported
  field = PolyNullMethods.genericFirst(n, () -> "x");  // flag on: blames type variable T
  field = id(                                          // flag on: PolyNull error points here,
      PolyNullMethods.genericObject(n, () -> "x"));    // not at the PolyNull call
  // static <V> V pick(List<V> a, List<V> b); List<String> x; List<@Nullable String> y
  field = o.orElseGet(() -> pick(x, y));               // flag off: only a PolyNull error, though the conflict is in pick
  // expected: each PolyNull conflict is reported the same way at its own call; pick's conflict is never called PolyNull
  ```

- Proposed solution: Decide the report for both solver runs in one method that receives the solver exception, the PolyNull contexts of the run, and the invocations. It should decide, in this order: (1) whether the unsatisfiable constraints come from a modeled PolyNull location, without relying only on which variable the solver names, because the declared signature is constrained before the PolyNull one; a failure elsewhere keeps its ordinary report and gets no PolyNull report; (2) one policy for `WarnOnGenericInferenceFailure` on both runs, under which a PolyNull conflict is never silent, either reported or followed by a `@Nullable` result; (3) a message and a position that identify the PolyNull invocation and not an enclosing one; (4) once per invocation. For (3), where the result conflicts with its target the user should see the ordinary text, such as `assigning @Nullable expression to @NonNull field`; where the arguments conflict: `inference failure: the arguments of PolyNullMethods.first() must agree on nullness, but one requires @Nullable and another requires @NonNull; pass arguments whose nullness annotations match`. Places involved: nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26-28 (message constant); nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1461-1482 (joint catch block: flag, once-per-call check, report position), :1484-1499 (inferenceFailureMessage), :1341-1365 (inferCallType, result after a failure), :3267-3281 (substituteTypeArgsInGenericMethodType, result after a failure), :3616-3618 (separate catch block), :3693-3707 (reportPolyNullInferenceFailure). Already right, to keep so: nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3558-3560 and the once-per-call set; nullaway/src/main/java/com/uber/nullaway/ErrorBuilder.java:231-235 (@SuppressWarnings); nullaway/src/main/java/com/uber/nullaway/ErrorProneCLIFlagsConfig.java:319-320 (flag default).
- Retest: With `WarnOnGenericInferenceFailure` on and off, the same top-level conflict through a generic PolyNull method, a non-generic one, and one nested in `id(...)` is never silent, is worded consistently, and is placed on the PolyNull call. `o.orElseGet(() -> pick(x, y))` and the same with `pick` nested one call deeper give no PolyNull message with either flag value.

### F15 minor: The new `inference failure: polymorphic nullness ...` error names neither the method, the `@Nullable` source, nor the `@NonNull` use, and replaces messages that did (naive-reader,telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26-28` · Confidence: high

- Problem: For `return o.orElseGet(() -> null);` a user sees only compiler-internal terms and nothing about what to change. The same call passed as a method argument also gets the ordinary `passing @Nullable parameter` message, so the wording depends on the syntax around the call.
- Evidence:
  - fact: Run at head (JSpecifyExperimental): `field = o.orElseGet(s);` and `return o.orElseGet(s);` with `Supplier<@Nullable String> s` report `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`; `take(o.orElseGet(s));` reports `passing @Nullable parameter 'o.orElseGet(s)' where @NonNull is required`.
  - fact: GenericsChecks.java:3649 adds the result constraint only for assignment, variable, return and conditional parents, so only those turn an incompatible target into an inference failure.
  - fact: At base, the return, field assignment and array store of an `orElseGet` result report `returning @Nullable expression ...`, `assigning @Nullable expression to @NonNull field` and `Writing @Nullable expression into array with @NonNull contents.`; at head each reports the polymorphic-nullness text.
  - fact: The message names no method, and for `field = id(\n genericObject(n, () -> "x"));` the caret is on `id(` (the description is built on the outermost call), so it points at the wrong call.
  - fact: Not every PolyNull conflict uses this constant: `field = PolyNullMethods.genericFirst(n, () -> "x");` reports `type variable T constrained to be both @NonNull and @Nullable`.
- Reproducer:

  ```java
  Supplier<@Nullable String> s = ...;
  field = optional.orElseGet(s);
  // current: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
  // expected: assigning @Nullable expression to @NonNull field
  ```

- Proposed solution: Fixed by the single report decision in F41. Where the result conflicts with its target it should give the ordinary diagnostic: `assigning @Nullable expression to @NonNull field`, `returning @Nullable expression from method with @NonNull return type`, or `Writing @Nullable expression into array with @NonNull contents.` Where the arguments conflict, as in `PolyNullMethods.first(nonNullList, nullableList)`: `inference failure: the arguments of PolyNullMethods.first() must agree on nullness, but one requires @Nullable and another requires @NonNull; pass arguments whose nullness annotations match`. If F41 is deferred, this is deferred with it.
- Retest: Assigning, returning and array-storing `optional.orElseGet(nullableSupplier)` into a non-null target each give a diagnostic that names the nullable value and the non-null target, with no mention of inference variables or polymorphic nullness.

### F16 minor: The `polymorphic nullness` error is also reported when the failure is in an unrelated type variable of a nested call, as a second and false diagnostic (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3616-3618` · Confidence: high

- Problem: The separate solver run reports the fixed PolyNull message for any `UnsatisfiableConstraintsException`, whichever variable failed. The user is told the PolyNull method is at fault when the conflict is in the nested call, which already has its own correct error.
- Evidence:
  - fact: GenericsChecks.java:3616-3617 calls `reportPolyNullInferenceFailure` without looking at `e.getTypeVariable()`, unlike `inferenceFailureMessage` (checks `containsInferenceVariable`).
  - fact: Run at head: the reproducer reports `inference failure: type variable V is constrained to be @Nullable, but its upper bound requires it to be @NonNull`, then also `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable` at `orElseGet`, plus an incompatible-types error.
  - fact: With `WarnOnGenericInferenceFailure=false`, `field = o.orElseGet(() -> pick(x, y));` reports the PolyNull message and an incompatible-types warning, and nothing about `pick`'s type variable, so the false text is the only inference report.
- Reproducer:

  ```java
  static <V> V id(List<V> a, List<V> b) { return a.get(0); }
  void a(Optional<String> o, List<String> x, List<@Nullable String> y) {
    field = o.orElseGet(() -> id(x, y)); // also reports: polymorphic nullness constrained to both ...
  }
  ```

- Proposed solution: Fixed by the single report decision in F41, point (1). If F41 is deferred, this is deferred with it.
- Retest: The reproducer reports the failure on `V` and no diagnostic mentioning polymorphic nullness; the same with the nested generic call one level deeper.

## Class C3: Separate PolyNull inference ignores inference already in progress

Root cause: It starts from any type query, with no record of the calls being inferred and no view of the enclosing solver (F43 carries the fix).

### F6 major: Reassigning a `var` local from `orElseGet` in a loop crashes javac with `StackOverflowError` (reliability)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3599-3600` · Confidence: high

- Problem: The whole compilation fails with an internal compiler crash on ordinary code that compiled with a diagnostic before this change. Separate PolyNull inference has no re-entrancy guard: asking for the call's assignment context asks for the `var` type, which types the initializer call, which starts the same inference again.
- Evidence:
  - fact: Run at head with JSpecifyExperimental: the reproducer gives `ErrorProne suffered an internal crash ... java.lang.StackOverflowError`. At base 3b3a34b2 the same source gives `dereferenced expression 'v' is @Nullable` and no crash.
  - fact: The stack repeats `addPolyNullResultConstraintsFromDirectAssignmentContext` (3656) -> `getDirectCallContextForInference` -> `getTargetTypeForAssignmentContext` -> `getInferredVarLocalType` -> `getTreeType` -> `getInvokedMethodTypeAtCall` -> `applyPolyNullModel` -> `inferPolyNullnessSeparately`.
  - fact: `nestedNullabilityRepairInProgress` guards the generic path against re-entry; `inferPolyNullnessSeparately` has no equivalent and caches only after solving.
  - fact: Re-run for this review: `StackOverflowError` at head, `dereferenced expression 'v' is @Nullable` and no crash at base.
  - inference: The `computeIfAbsent` variant named for retest was not run; it takes the same path.
  - fact: `getTargetTypeForAssignmentContext` already returns no target for the `var` declaration itself (GenericsChecks.java:2647), so the cycle does not come from asking for that target.
- Reproducer:

  ```java
  void a(Optional<String> o, boolean b) {
    o.toString();
    var v = o.orElseGet(() -> "a");
    while (b) { var w = v; v = o.orElseGet(() -> w); }
    v.hashCode();
  }
  // current: StackOverflowError; expected: compiles (no crash)
  ```

- Proposed solution: Fixed by F43: an in-progress mark on the invocation makes re-entry return the unmodeled type. If F43 is deferred, this is deferred with it.
- Retest: The reproducer compiles without a crash; so does the variant with `String s = "a"; s.hashCode();` in place of `o.toString();`, and the same shape with `Map.computeIfAbsent`.

### F7 major: A PolyNull call that returns an enclosing lambda's inferred `@Nullable` parameter is inferred `@NonNull`, so the dereference error disappears and a false lambda-return error replaces it (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3601-3609` · Confidence: high

- Problem: This happens when the call sits in a lambda passed to a generic method, such as `ap(n, x -> o.orElseGet(() -> x))`. The result of `ap` is then treated as non-null although it can be null.
- Evidence:
  - fact: At head with JSpecifyExperimental, the reproducer reports only `returning @Nullable expression from method with @NonNull return type` at `() -> x`. At base it reports `dereferenced expression 'ap(n, x -> o.orElseGet(() -> x))' is @Nullable`. Head gives the same single error with the call wrapped in `id(...)` or assigned to a `var` inside the lambda (not run at base).
  - fact: Instrumenting the put at GenericsChecks.java:3613 shows `o.orElseGet(()->x)` inferred `Non-null` while `lambdaParameterTypesForInference` is non-empty.
  - fact: Replacing the condition at line 3612 with `okToCacheInferenceResult(calledFromDataflow)` does not change the diagnostics, so the cache is not the only cause.
  - inference: The separate PolyNull inference runs while the outer generic inference has not yet given `x` its nullness, and its `@NonNull` answer is what the outer inference and the lambda check then use.
  - inference: A `computeIfAbsent` call returning the outer parameter (not run) is expected to behave the same, since it takes the same separate inference path.
  - fact: Re-run for this review: base reports the dereference of `ap(...)`; head reports only the lambda-return error.
- Reproducer:

  ```java
  static <A extends @Nullable Object, B extends @Nullable Object> B ap(A a, Function<A, B> f) { return f.apply(a); }
  void j(@Nullable String n, Optional<String> o) {
    ap(n, x -> o.orElseGet(() -> x)).hashCode();
    // expected: dereference of ap(...) is @Nullable
    // actual: only "returning @Nullable expression" at () -> x
  }
  ```

- Proposed solution: Fixed by F43, point (1): the nested call joins the outer solver. If F43 is deferred, this is deferred with it.
- Retest: The reproducer reports the dereference and nothing else, also when the lambda is `x -> id(o.orElseGet(() -> x))` and when it uses `m.computeIfAbsent("k", k -> x)`.

### F42 major: A PolyNull call in a conditional argument of a diamond constructor crashes javac with `StackOverflowError` (reliability)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2616-2618` (outside the diff) · Confidence: high

- Problem: Straight-line code such as `new Box<>(b ? o.orElseGet(() -> "a") : "x")` aborts the whole compilation, with no `var` or loop involved, and it compiles at the base. While the diamond call is being inferred, separate PolyNull inference asks for the conditional's target type, which types the diamond call again before its result is cached.
- Evidence:
  - fact: Run at head with JSpecifyExperimental: the reproducer, the declared-variable variant, and the `computeIfAbsent` variant each give `java.lang.StackOverflowError`. At base 3b3a34b2 the reproducer and the `computeIfAbsent` variant compile cleanly, and the declared-variable variant reports an inference failure and a nullable argument without crashing.
  - fact: The stack repeats `inferPolyNullnessSeparately` (GenericsChecks.java:3599) -> `addPolyNullResultConstraintsFromDirectAssignmentContext` (3656) -> `getTargetTypeForConditionalExpression` (2543) -> `getTargetTypeFromParentContext` (2617, `getTreeType(parentConstructorCall, ...)`) -> `inferCallType` -> `runInferenceForCall` -> `generateConstraintsForPseudoAssignment` -> `getTreeType` -> `inferPolyNullnessSeparately`.
  - fact: Skipping the constructor branch at GenericsChecks.java:2616 when `isCallNeedingInference(parentConstructorCall)` makes all three variants compile with no diagnostic.
- Reproducer:

  ```java
  static class Box<T extends @Nullable Object> { Box(T t) {} }

  void t(Optional<String> o, boolean b) {
    new Box<>(b ? o.orElseGet(() -> "a") : "x");
  }
  // current: StackOverflowError; expected: compiles
  ```

- Proposed solution: Do not ask for the type of a parent constructor call that itself needs inference: like the method-invocation branch just above, report no target type, since the parent's inference supplies it.
- Retest: The reproducer compiles without a crash and without a diagnostic; so do `Box<String> x = new Box<>(...)` with the same argument and the variant with `m.computeIfAbsent("k", k -> k)` on a `Map<String, String> m`.

### F43 major: Whether separate PolyNull inference may run while an enclosing inference or type query is in progress is left to each of the places on that path, several of which get it wrong (reliability)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3581-3584` · Confidence: high

- Problem: Separate inference is entered from any type query, including queries made while the same call, its parent, or an enclosing lambda is still being inferred. The results are compiler crashes on two different shapes of code, and a `@NonNull` answer computed from provisional lambda parameter types that hides a dereference and is cached.
- Evidence:
  - fact: Run at head: the diamond-conditional input crashes with `StackOverflowError` through GenericsChecks.java:2617, and compiles at base.
  - fact: `inferPolyNullnessSeparately` (GenericsChecks.java:3573-3618) has no in-progress marker and caches with `resolved != null && !calledFromDataflow`, while the other inference caches use `okToCacheInferenceResult` (1100-1102).
  - fact: `getInferredVarLocalType` types the initializer on `pathWithLeaf(state.getPath(), initializer)` (1134), so the initializer's parent is whatever node the query came from.
  - fact: `getTargetTypeForAssignmentContext` already returns no target for a `var` declaration (GenericsChecks.java:2647).
  - inference: The `var` initializer path at GenericsChecks.java:1134 is part of the reassignment cycle by reading; no separate failing input was found, and the proposed mechanism was not prototyped.
- Proposed solution: Let one place, the entry for PolyNull inference, know the inference state: (1) while an enclosing solver is generating constraints, a non-generic PolyNull call joins that solver as a nested generic call does, instead of being solved alone by `getTreeType` (GenericsChecks.java:1724); (2) an invocation already being inferred is recorded, and re-entry returns the unmodeled type without asking for a target type again (3573-3600); (3) a result is cached only when `okToCacheInferenceResult` allows it (3612). Independently, a type query must not build a context that does not exist: the parent-constructor branch must not infer a parent that needs inference (2616-2618, as the method branch at 2600-2606 already does), and the initializer of a `var` local must not be typed on a path made from the use site (1134). Sites already right that the mechanism has to keep so: 1596-1614 (joint inference of generic PolyNull calls), 1424 and 1249 (cache gates), 1773-1826 (scoping of provisional parameter types), 2600-2606, 2647, 3247-3260.
- Retest: `new Box<>(b ? o.orElseGet(() -> "a") : "x")` and the `var` reassignment loop with `orElseGet` both compile without a crash; `ap(n, x -> o.orElseGet(() -> x)).hashCode()` with a `@Nullable String n` reports the dereference and no lambda-return error; nothing is cached while lambda parameter types are provisional.

### F14 minor: `separatelyInferredPolyNullness` caches results computed with provisional lambda parameter types (concurrency-lifecycle)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3612-3614` · Confidence: high

- Problem: The other inference caches skip the put while `lambdaParameterTypesForInference` is non-empty. This one only checks `calledFromDataflow`, so a provisional `@NonNull` outlives the inference that produced it until the compilation unit ends.
- Evidence:
  - fact: `okToCacheInferenceResult` returns `!calledFromDataflow && lambdaParameterTypesForInference.isEmpty()` (GenericsChecks.java, near line 1100).
  - fact: For `ap(n, x -> o.orElseGet(() -> x))`, a print before the put shows `Non-null` cached for `o.orElseGet(()->x)` while `lambdaParameterTypesForInference` is non-empty.
- Suggestion:

  ```java
        if (okToCacheInferenceResult(calledFromDataflow)) {
          separatelyInferredPolyNullness.put(invocationTree, resolved);
        }
  ```

- Retest: No entry is added to the cache while `lambdaParameterTypesForInference` is non-empty.

## Findings without a class

### F1 major: A PolyNull result on a wildcard receiver is never made `@Nullable`, so `Optional<? extends String>.orElseGet(() -> null).hashCode()` is no longer reported (correctness,comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:104-110` · Confidence: high

- Problem: It holds when the receiver's type argument is a wildcard (`Optional<?>`, `Optional<? extends X>`, `Map<K, ? extends V>`) and the inferred PolyNull nullness is `@Nullable`. Dereferences, `var` locals, and arguments then take the result as non-null, so real null dereferences that the base revision reports are lost.
- Evidence:
  - fact: Run in a test extending NullAwayTestsBase (JSpecify experimental flags, `OnlyNullMarked=true`, `./gradlew :nullaway:test --tests <probe>`). Head: no diagnostic for `o.orElseGet(() -> null).hashCode()` on `Optional<?>` or `Optional<? extends String>`, for `var v = o.orElseGet(() -> null); v.hashCode();`, or for `take(o.orElseGet(() -> null))` with a non-null parameter. Base 3b3a34b2 reports the dereference or the `passing @Nullable parameter` error in each.
  - fact: `librarymodel/NestedTypePathUpdater.java:109`: `return updateKind == UpdateKind.ADD_ANNOTATION ? t : updateLeaf(t);`, under a comment that says to `rely on the dedicated top-level parameter/return model`. `generics/PolyNullInference.java` `applyToType` calls `addAnnotation` with the empty return path.
  - inference: On a wildcard receiver the member type's return is the wildcard itself, so the annotation is dropped, and the PolyNull model has removed the fixed nullable-return model that the comment relies on. The read then uses the wildcard's non-null upper bound.
  - fact: With `applyToType` changed to call `TypeSubstitutionUtils.typeWithAnnot` directly for an empty `typePath`, the lost diagnostics for `orElseGet` and for `map.computeIfAbsent("k", x -> null).hashCode()` on `Map<String, ? extends String>` are reported (the `take(...)` case was not rerun), and `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `WildcardTests` pass.
  - fact: Re-run for this review: `o.orElseGet(() -> null).hashCode()` on `Optional<?>` and `Optional<? extends String>`, and `take(o.orElseGet(() -> null))`, are silent at head and reported at base 3b3a34b2.
  - fact: `librarymodel/NestedTypePathUpdater.java:106-108` says to leave the wildcard unchanged and `rely on the dedicated top-level parameter/return model`.
- Reproducer:

  ```java
  @NullMarked
  class Test {
    void m(Optional<? extends String> o) {
      // head: no diagnostic; expected (and base): dereferenced expression is @Nullable
      o.orElseGet(() -> null).hashCode();
    }
  }
  ```

- Proposed solution: The resolved PolyNull qualifier must reach the result type even where the substituted top-level type is a wildcard, for example by annotating the top level directly in `PolyNullInference.applyToType` for an empty type path. The comment in `visitWildcardType` needs the same correction: it covers only annotation additions, although the next line replaces the wildcard for `REPLACE_TYPE`, and a PolyNull return has no fixed top-level model left to rely on.
- Retest: `o.orElseGet(() -> null).hashCode()` is reported for `Optional<? extends String> o` and for `Optional<?> o`, and `take(o.orElseGet(() -> null))` with a non-null parameter is reported.

### F2 major: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, `Optional.orElseGet` and `Map.computeIfAbsent` lose real dereference errors and gain false `returning @Nullable` errors (compatibility)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527` · Confidence: high

- Problem: The two flags are independent, and only `JSpecifyExperimental` turns both on. The PolyNull models are enabled by `JSpecifyJDKModels` alone, but every JDK model sits under a wildcard path (`Function<? super K, ? extends V>`, `Supplier<? extends T>`), so without wildcard checking the arguments do not constrain the result, which becomes `@NonNull`. Users of this configuration silently miss NPEs that the base revision reports.
- Evidence:
  - fact: `if (config.isJSpecifyJDKModels()) {` at LibraryModelsHandler.java:1527 is the only gate on the PolyNull models; `handleWildcardGenerics()` is not consulted.
  - fact: Ran the same source at base and head with JSpecifyMode=true, JSpecifyJDKModels=true, OnlyNullMarked=true. Base reports the four dereferences in the reproducer. Head reports none of them, and reports `returning @Nullable expression from method with @NonNull return type` on the `x -> null` and `() -> null` lambdas.
  - fact: Adding `-XepOpt:NullAway:HandleWildcardGenerics=true` at head restores all four dereference errors.
  - fact: Re-run for this review at both revisions with the same result. With the provider loop at `LibraryModelsHandler.java:1527` also gated on `config.handleWildcardGenerics()`, all four dereferences are reported again and no lambda error appears.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  void a(Map<String, @Nullable String> m, Function<String, @Nullable String> fn) {
    m.computeIfAbsent("k", fn).hashCode();      // base: error; head: nothing
  }
  void b(Map<String, @Nullable String> m) {
    m.computeIfAbsent("k", x -> null).hashCode(); // base: dereference error; head: "returning @Nullable" on the lambda
  }
  void c(Optional<String> o, Supplier<@Nullable String> s) {
    o.orElseGet(s).hashCode();                   // base: error; head: nothing
  }
  void d(Optional<String> o) {
    o.orElseGet(() -> null).hashCode();          // base: dereference error; head: "returning @Nullable" on the lambda
  }
  ```

- Proposed solution: Apply PolyNull models only when `handleWildcardGenerics()` is also on (and say so in the `polyNullLocations()` Javadoc), or make PolyNull inference process the wildcard bounds regardless of that flag.
- Retest: With only JSpecifyMode and JSpecifyJDKModels set, all four calls report the dereference, no lambda reports `returning @Nullable`, and the same holds for `HashMap<String, @Nullable String>`.

### F3 major: An inherited PolyNull model replaces the declared signature of a `@NullMarked` source override, so passing a `null`-returning lambda to a non-null `V` goes unreported (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Problem: It affects user code such as a `@NullMarked` subclass of `HashMap` that overrides `computeIfAbsent` with non-null `V`. The override body is checked as receiving a non-null result from the function, but callers may pass one that returns null. The base revision reports the lambda.
- Evidence:
  - fact: Run in a test extending NullAwayTestsBase with `-XepOpt:NullAway:OnlyNullMarked=true` through `./gradlew :nullaway:test --tests <probe>` and the JSpecify experimental flags: no diagnostic. Adding `-XepOpt:NullAway:JSpecifyJDKModels=false` reports `returning @Nullable expression from method with @NonNull return type` on the lambda.
  - fact: `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1927`: `symbol, types, polyNullLocations, /* allowInheritedModelLookup= */ true);`, while `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:222` passes `!isAnnotated` for return models.
  - fact: Re-run for this review: silent at head; base 3b3a34b2 reports `returning @Nullable expression from method with @NonNull return type` on `u -> null`.
  - fact: The same reaches top-level parameters: with `@SuppressWarnings("NullAway")` on a subclass override of `PolyNullOverrides.Base.top` that declares `linked` non-null, `sub.top(null, ...)` reports nothing.
- Reproducer:

  ```java
  static class M extends HashMap<String, String> {
    @Override
    public String computeIfAbsent(String k, Function<? super String, ? extends String> f) { return "x"; }
  }
  void test(M m) {
    // current: no error
    // expected: returning @Nullable expression from method with @NonNull return type
    m.computeIfAbsent("a", u -> null);
  }
  ```

- Proposed solution: An override declared in `@NullMarked` source must keep its declared types at calls, while unannotated overrides such as `HashMap` still inherit the model. Gating on `!isAnnotated` alone, as return models do, would also stop inheritance into `PolyNullOverrides.NullableOverride` and `NonNullOverride`, which the test models mark `@NullMarked` and the inherited-model tests rely on.
- Retest: The call above must report the lambda's null return with JDK models on; the same through a further subclass of `M` that does not override the method must report it too, and `mapComputeIfAbsentModelAppliesToOverride` (`HashMap`) must still pass. `sub.top(null, ...)` on such a suppressed override of `Base.top` with a non-null `linked` is reported.

### F5 major: A generic PolyNull call's arguments are constrained twice, which rejects valid `null` arguments and `null`-returning lambdas at PolyNull locations and makes nested calls take exponential time (correctness,performance,comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1630-1645` · Confidence: high

- Problem: The first pass, against the declared method type, still ties the modeled arguments to the method's type variable: with a non-null upper bound and inferred type arguments the user gets a false `returning @Nullable expression` error. Each pass also recurses into nested calls, so the work at least doubles per level. Both need a generic method with a PolyNull model, which today only a custom library model provides.
- Evidence:
  - fact: Run in a test extending NullAwayTestsBase with `-XepOpt:NullAway:OnlyNullMarked=true` through `./gradlew :nullaway:test --tests <probe>` and the JSpecify experimental flags: the line above produces both errors. `Object o = b.<String>generic(() -> null, "");` on the `NullableOverride` subclass produces no PolyNull error when run with the same flags.
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1631` generates argument constraints against `methodType` (the unmodified `Supplier<? extends T>`), and `:1636` adds a second set against `polyNullContext.inferenceMethodType()`; the first is not removed for modeled positions.
  - fact: Compiling nested `PolyNullMethods.genericFirst` calls at depth 12 took 26 s in this review's run (58 s in an earlier one; an unmodeled generic method of the same shape took 1.4 s at depth 14).
  - fact: With the first pass skipped when `polyNullContext.hasInputLocations()`, depth 12 took 0.4 s and `b.generic(() -> null, "")` reported nothing; `PolyNullLibraryModelsTests` passed with that change.
  - fact: A top-level parameter is hit too: for a modeled `<T> Object gen(T x, List<Object> sink)` (PolyNull on `x`, the list element, and the return), `Object o = gen(null, nullableList);` reports `type variable T is constrained to be @Nullable` and `incompatible types: List<@Nullable Object> cannot be converted to List<Object>`; skipping the first pass removes both.
- Reproducer:

  ```java
  // PolyNullOverrides.Base: <T> Object generic(Supplier<? extends T> nested, Object linked)
  // PolyNull locations: supplier result, `linked`, return
  void test(Base b) {
    // current: "inference failure: type variable T is constrained to be @Nullable, ..."
    //          and "returning @Nullable expression from method with @NonNull return type"
    // expected: no error
    Object o = b.generic(() -> null, "");
  }
  ```

- Proposed solution: Constrain each argument once: where the PolyNull method type has input locations, generate argument constraints against `polyNullContext.inferenceMethodType()` only. If both passes have to stay for a reason, a comment has to say what each one constrains, and the two results above must still be fixed.
- Retest: `Object o = b.generic(() -> null, "");` and the same call with a block lambda `() -> { return null; }` produce no diagnostic, `b.generic(() -> null, "").hashCode()` reports only the dereference, and a depth-14 nesting of a generic PolyNull method compiles in time comparable to the unmodeled method. `Object o = C.gen(null, nullableList);` for such a `gen` reports nothing.

### F8 major: No test checks that an inherited PolyNull model removes a conflicting nested annotation: the whole filter can be deleted and every new test still passes (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:513-529` · Confidence: high

- Problem: The comment in `inheritedNestedPolyNullPreservesOtherFixedModels` says the nested input and output models yield to inherited PolyNull. At call sites the PolyNull substitution overwrites those annotations anyway, so the test cannot see the filter. A user class that overrides the modeled method can see it.
- Evidence:
  - fact: With the body of `nestedAnnotationsForMethods` changed to return `result` unfiltered (`LibraryModelsHandler.java:1892-1920`), `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes.
  - fact: PIT: `1908: survived: removed conditional - replaced equality check with true, in nestedAnnotationsForMethods`; both mutants on line 1902 also survived.
  - fact: The override below has no diagnostic at the head. With the filter removed it reports `Method returns List<Object>, but overridden method returns @Nullable List<@Nullable Object>, which has mismatched type parameter nullability`.
- Reproducer:

  ```java
  class U extends PolyNullOverrides.NullableOverride {
    @Override
    public List<Object> nested(
        List<Object> linked, // head: no diagnostic on this override
        List<@Nullable Object> unrelated) {
      return linked;
    }
  }
  ```

- Proposed solution: Add a test that overrides `PolyNullOverrides.NullableOverride.nested` (and the `NonNullOverride` one if its outcome differs) in user code and asserts the override check's result.
- Retest: A test must exist that passes at the head (or with the intended override result) and fails when the inherited nested-annotation filter is removed.

### F9 major: No test fails when PolyNull is ignored for calls with explicit method type arguments (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:332-355` · Confidence: high

- Problem: `LibraryModels.polyNullLocations` describes how explicit type arguments interact with the model. The only test with explicit method type arguments expects no diagnostic and discards every result, so it passes when the model is not applied to such calls at all.
- Evidence:
  - fact: With `|| !explicitTypeArgs.isEmpty()` added to the early-return condition at `GenericsChecks.java:3279`, so that `applyPolyNullModel` is skipped for explicit type arguments, `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes.
  - fact: At the head, `PolyNullMethods.<String, String>genericFirst(nonNull, () -> nullable).hashCode()` reports `dereferenced expression ... is @Nullable`; no test has this or any other explicit-type-argument call that expects a diagnostic.
  - fact: The `...WithExplicit{Supplier,Function}TypeArgument` tests use variables with declared type arguments on non-generic methods, not explicit method type arguments.
- Reproducer:

  ```java
  // in a test with @Nullable String nullable, String nonNull
  // BUG: Diagnostic contains: dereferenced expression
  PolyNullMethods.<String, String>genericFirst(nonNull, () -> nullable).hashCode();
  PolyNullMethods.<String, String>genericFirst(nonNull, () -> nonNull).hashCode();
  ```

- Proposed solution: Assert results of explicit-type-argument calls: at least one whose result must be reported as `@Nullable` beside one that must not, and one incompatible combination if the contract rejects any.
- Retest: A test must fail when the PolyNull model is skipped for calls that have explicit method type arguments.

### F10 major: No test fails when joint generic and PolyNull inference is removed, including `genericMethodInfersTypeArgumentsAndPolyNullTogether` (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:359-381` · Confidence: high

- Problem: Every case in the test is also satisfied by the separate fallback inference. The joint path gives a different result when a generic PolyNull call is an argument to a non-null parameter, which no test covers.
- Evidence:
  - fact: With the PolyNull context creation disabled in `generateConstraintsForCall` (`if (false)` at `GenericsChecks.java:1603`), `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes. PIT also reports survivors at lines 1431, 1434, 1600, 1603 and 3548.
  - fact: For `take(PolyNullMethods.genericObject(nullable, () -> nullable))` the head reports `inference failure: polymorphic nullness constrained to both @NonNull and @Nullable`; with the context disabled it reports `passing @Nullable parameter ... where @NonNull is required`.
  - fact: The head also reports a second warning on that line, `returning @Nullable expression from method with @NonNull return type`, which the new test will have to account for or the code to fix.
- Reproducer:

  ```java
  static void take(Object o) {}
  void f(@Nullable Object nullable) {
    // head: "inference failure: polymorphic nullness ..." (plus a second "returning @Nullable expression" warning)
    take(PolyNullMethods.genericObject(nullable, () -> nullable));
  }
  ```

- Proposed solution: Add a case that only joint inference gets right, such as a generic PolyNull call passed to a non-null parameter.
- Retest: A test must fail when PolyNull variables are no longer added to the generic call's constraint solver.

### F11 minor: A PolyNull model with a top-level location on a varargs parameter crashes NullAway on a call that passes two or more varargs (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3678-3692` · Confidence: high

- Problem: It needs a custom library model, which passes the provider validation as long as some other location is nested. `createContext` replaces the `T...` array type with the PolyNull variable, `InvocationArguments` then no longer sees a varargs method, and it reads past the parameter types.
- Evidence:
  - fact: Run with a test model on `static Object va(List<Object> list, Object... rest)`, locations `Parameter(0)` type argument 0 and `Parameter(1)` with an empty path: `va(l, "a", "b")` throws `java.lang.ArrayIndexOutOfBoundsException: Index 2 out of bounds for length 2` at `InvocationArguments.forEach(InvocationArguments.java:91)` from `inferPolyNullnessSeparately`. `va(l, "a")` and `va(l, arr)` report nothing.
  - fact: `InvocationArguments.java` treats a method as varargs only when the last parameter type of the passed method type is a `Type.ArrayType`.
  - inference: From `InvocationArguments.java`: once the `T...` parameter is replaced by a type variable, `isVarArgs` is false and `forEach` indexes past the parameter types.
- Reproducer:

  ```java
  // model: va(List<Object>, Object...): Parameter(0) TYPE_ARGUMENT 0; Parameter(1) empty path
  PolyNullMethods.va(list, "a", "b"); // head: checker crashes; expected: no crash
  ```

- Proposed solution: Either reject a top-level location on a varargs parameter when models are loaded, with a message naming the method, or keep the array shape in the inference method type.
- Retest: With such a model, a call passing two or more varargs either compiles without a crash or the provider is rejected at startup with a message naming the method.

### F17 minor: A provider that models `orElseGet` or `computeIfAbsent` with PolyNull stops the build, even with that method in `IgnoreLibraryModelsFor` (least-surprise,reliability)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1536-1552` · Confidence: high

- Problem: `DefaultLibraryModels` already models both, and every other model category merges a provider's entries with the built-in ones. The duplicate-owner check runs before the skip check, so the user can only remove the provider or turn off all JSpecify JDK models.
- Evidence:
  - fact: `putIfAbsent(method, libraryModels)` and the `IllegalArgumentException` at lines 1536-1545 come before `if (!shouldSkipModel(method))` at line 1550.
  - fact: `DefaultLibraryModels` is always one of the providers (line 659) and models `Optional.orElseGet` and `Map.computeIfAbsent`.
  - inference: A provider that lists either method throws when `JSpecifyJDKModels` is on.
- Proposed solution: Apply `shouldSkipModel` before the owner check, and let identical location sets from two providers merge (or give external providers precedence over the built-in ones).
- Retest: A provider with the same locations as the built-in `Optional.orElseGet` model loads without an exception; a different set loads when the method is listed in IgnoreLibraryModelsFor or is otherwise given a documented precedence.

### F18 minor: Should a third-party provider's PolyNull models require `JSpecifyJDKModels`, when its other models load without it? (question) (architecture)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527-1529` · Confidence: medium

- Problem: A flag about NullAway's bundled JDK models decides whether a user's own `polyNullLocations()` applies, and a provider author gets no message. The Javadoc and `polyNullModelsRequireJSpecifyJdkModels` show the requirement is deliberate but not why.
- Evidence:
  - fact: LibraryModelsHandler.java:1527 gates `libraryModels.polyNullLocations()` of every provider on `config.isJSpecifyJDKModels()`; `nestedAnnotationsForMethods()` of the same providers (1517-1526) is not gated.
  - fact: The bundled JDK models are already selected by the same flag at line 665.
  - fact: LibraryModels.java:149-150 documents the requirement.
- Proposed solution: Gate only the bundled PolyNull models on the JDK flag and apply provider models in JSpecify mode, or keep the gate and state the reason.
- Retest: Answered by the reason provider models depend on the JDK flag, or by a provider's PolyNull model taking effect with JSpecifyMode on and JSpecifyJDKModels off.

### F19 minor: The `polyNullLocations()` Javadoc says explicit method type arguments seed the PolyNull inference variables, but the code overwrites their nullness at modeled locations (comments,vocabulary)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:148-149` · Confidence: high

- Problem: A model author or user would expect `<@Nullable String, ...>` to make a PolyNull return `@Nullable`. The inferred PolyNull nullness comes from the arguments and result target only, so the return is `@NonNull` for non-null arguments.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:136-137` replaces the whole type at a modeled location with a fresh variable (`NestedTypePathUpdater.replaceType(updated, location.typePath(), inferenceVariable)`), with no constraint from the type that was there.
  - fact: A temporary test calling `PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull).hashCode();` with a `@NonNull String nonNull` reported no diagnostic (`./gradlew :nullaway:test --tests <that test>` passed).
  - fact: `createContext` replaces each modeled position with a fresh `$PolyNull$0` variable; re-run for this review, `PolyNullMethods.<@Nullable String, String>genericFirst(nn, () -> nn).hashCode()` with non-null `nn` is silent.
- Reproducer:

  ```java
  // nonNull is a @NonNull String
  PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull)
      .hashCode(); // Javadoc implies a dereference error; actual: no diagnostic
  ```

- Suggestion:

  ```java
     * every modeled location, where it overrides the nullness of any explicit method type argument.
     * This model is used only in JSpecify mode, when JSpecify JDK
  ```

- Retest: The Javadoc's statement about explicit type arguments matches the result of `PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull).hashCode()`: either it says they are overridden at modeled locations and no diagnostic is reported, or it says they seed inference and a dereference diagnostic is reported.

### F20 minor: "All input occurrences must infer the same nullness" is wrong for inputs that are not invariant: mixed inputs are accepted and the result is `@Nullable`. (comments)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:147-148` · Confidence: high

- Problem: A model author would expect `genericFirst(nonNull, () -> nullable)` to be an inference failure. Only invariant positions, such as two `List<...>` type arguments, force the inputs to agree.
- Evidence:
  - fact: `nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java` (`genericMethodInfersTypeArgumentsAndPolyNullTogether`) expects `PolyNullMethods.genericFirst(nonNull, () -> nullable).hashCode()` to report a `@Nullable` dereference, not an inference failure.
  - fact: `customLibraryModelRejectsIncompatibleInvariantArguments` in the same file expects an inference failure only for `List<Object>` with `List<@Nullable Object>`.
  - fact: Re-run for this review: `PolyNullMethods.genericFirst(nn, () -> n).hashCode()` with mixed inputs reports only the dereference.
- Proposed solution: Describe one shared nullness variable constrained by all inputs under the ordinary subtyping rules.
- Retest: The Javadoc allows `genericFirst(nonNull, () -> nullable)` (no inference failure, `@Nullable` result) and still explains why `first(List<Object>, List<@Nullable Object>)` fails.

### F21 minor: The `polyNullLocations()` and `onGetPolyNullLocations` Javadocs do not say that a receiver location, a second provider for a method, or a top-level-only model throws (comments,naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:155-159` · Confidence: high

- Problem: "not yet supported by inference" and "must include" read as limitations or advice, while breaking either, or modeling a method another provider already models, throws `IllegalArgumentException` and stops the build.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java` throws `"Multiple PolyNull library model providers for "` and `"PolyNull receiver locations are not yet supported for "`; `nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java` throws `"Multiple handlers provide PolyNull locations for "`.
  - fact: `nullaway/src/main/java/com/uber/nullaway/handlers/Handler.java:512-515` states only the nested-location requirement.
  - fact: LibraryModelsHandler.java:1531-1549 throws for a Receiver location, a second provider for the same method, and a model with only empty type paths.
  - fact: LibraryModels.java:155-159 mentions no exception and nothing about two providers.
- Proposed solution: State in both Javadocs that each of the three is rejected with an exception.
- Retest: Both Javadocs say which of these conditions are rejected with an exception, as the code then behaves.

### F22 minor: The `polyNullLocations()` Javadoc gives no example of a model, so a provider author cannot picture a location or a type path (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:142-163` · Confidence: high

- Problem: The reader has to learn what `PolyNull` means, what `typePath` entries select, and how a `Return` and a `Parameter` location are linked, before writing a provider. This is new public API.
- Evidence:
  - fact: LibraryModels.java:143-161 uses "linked, polymorphic nullness", "modeled input locations" and "non-empty type path" with no example; `PolyNullLocation` (lines 367-374) has none either.
- Proposed solution: Add one worked example, such as `Optional.orElseGet(Supplier<? extends T>)`: `Parameter(0)` with path `TYPE_ARGUMENT 0, WILDCARD_BOUND`, and `Return()` with an empty path, and what a call with a nullable supplier then gives.
- Retest: The Javadoc shows at least one method with its locations and the resulting nullness at a call.

### F23 minor: The rewritten `visitCapturedType` Javadoc drops why the backing wildcard must be updated, a constraint that still applies. (comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:141-143` · Confidence: high

- Problem: A maintainer could simplify the method to annotate the captured type directly (`updateLeaf(t)`). Effective-bound computations unwrap the backing wildcard, so the added annotation would be ignored.
- Evidence:
  - fact: The base version (`AddAnnotationToNestedTypeVisitor.visitCapturedType`) said: "A direct annotation on the capture is insufficient because effective-bound computations unwrap the backing wildcard, so updates must be reflected there."
  - fact: The method at the head still updates `t.wildcard` and rebuilds the capture with `replaceCapturedTypeWildcard`; no other comment in the file gives the reason.
- Proposed solution: Keep the sentence about effective-bound computations unwrapping the backing wildcard, next to the new note on replacement.
- Retest: The method's comment states why an annotation on the capture alone is insufficient.

### F24 minor: `OptimizedLibraryModels.polyNullLocations(Symbol.MethodSymbol, Types)` has no Javadoc, which the repository requires for non-trivial methods, and it resolves inherited models. (comments)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Evidence:
  - fact: The method looks up the model on `symbol` or an overridden method (`allowInheritedModelLookup= true`) and returns that method's locations; no comment precedes it.
  - fact: AGENTS.md at the base: "Whenever you add a non-trivial method, add Javadoc, even if it's a private method."
- Retest: The method has a Javadoc stating that locations are inherited from overridden methods.

### F25 minor: The commented-out `Optional.orElseGet` nullable-return entry still points to issue 1616 as pending, although this change models `orElseGet` with PolyNull; delete it (change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1122-1125` (outside the diff) · Confidence: high

- Problem: A reader of the nullable-returns list would take orElseGet as still unsupported. The change removed the other commented-out orElseGet block for the same issue, in the nested-annotation models, and left this one.
- Evidence:
  - fact: LibraryModelsHandler.java:1122-1125: `// https://github.com/uber/NullAway/issues/1616` followed by `// .add(methodRef("java.util.Optional", "orElseGet(...)"))`, commented out.
  - fact: POLY_NULL_LOCATIONS in the same file now models `java.util.Optional` `orElseGet` at the parameter and the return.
- Retest: No commented-out orElseGet entry referring to issue 1616 remains in the fixed library-model lists.

### F26 minor: Only field assignment is tested among the result targets of standalone PolyNull calls; return, conditional-expression, and parenthesized targets have no test (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3652` · Confidence: high

- Problem: The Javadoc of `addPolyNullResultConstraintsFromDirectAssignmentContext` names assignment, variable initialization, method return, and conditional-expression targets. Dropping the last three leaves the new tests green, and the parenthesis-skipping loop never runs.
- Evidence:
  - fact: With the `VariableTree`, `ReturnTree` and `ConditionalExpressionTree` alternatives removed from this condition, `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes.
  - fact: Coverage: lines 3643-3647 (the `ParenthesizedTree` loop) are not executed. PIT: three `replaced equality check with true` mutants on line 3649 survived.
  - fact: At the head the calls below report `inference failure: polymorphic nullness ...`; with the alternatives removed, the return reports `returning @Nullable expression` and the conditional `assigning @Nullable expression to @NonNull field`.
- Reproducer:

  ```java
  String field = "";
  String ret(Optional<String> o, Supplier<@Nullable String> s) {
    // BUG: Diagnostic contains: polymorphic nullness
    return o.orElseGet(s);
  }
  void f(boolean b, Optional<String> o, Supplier<@Nullable String> s) {
    // BUG: Diagnostic contains: polymorphic nullness
    field = b ? o.orElseGet(s) : "";
    // BUG: Diagnostic contains: polymorphic nullness
    field = (o.orElseGet(s));
  }
  ```

- Proposed solution: Add cases for a `return`, a conditional expression, and a parenthesized call. For variable initialization, add one whose outcome depends on the branch, or drop the branch if none exists.
- Retest: Tests must exist for return, conditional and parenthesized targets that fail when the corresponding branch is removed.

### F27 minor: No test fails when the new explicit-`@NonNull` check in `getTypeNullnessForRead` is removed (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4068-4073` · Confidence: medium

- Problem: The comment claims a specific behavior (a captured return type inferred `@NonNull` despite a nullable upper bound). Nothing asserts it, so a later change can lose it unnoticed.
- Evidence:
  - fact: PIT, all `:nullaway` tests: `4071: survived: removed conditional - replaced equality check with false, in getTypeNullnessForRead`.
  - fact: With the branch disabled, `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes.
- Proposed solution: Add a test with that captured return type, or remove the check if no input reaches it.
- Retest: A test must exist that fails when this branch is removed, or the branch must be gone.

### F28 minor: No test checks that a skipped library model also disables its PolyNull locations (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1550-1552` · Confidence: high

- Problem: `rejectsTopLevelOnlyPolyNullModelsEvenWhenSkipped` checks only validation. A regression that ignores the skip setting for PolyNull models would pass.
- Evidence:
  - fact: With `if (!shouldSkipModel(method))` replaced by `if (true)`, `./gradlew --offline :nullaway:test --tests '*.PolyNullLibraryModelsTests' --tests '*.JSpecifyLibraryModelsTests' --tests '*.LibraryModelsHandlerTest'` passes.
  - fact: PIT: `1550: survived: removed conditional - replaced equality check with true`; coverage: 1 of 2 branches.
- Proposed solution: Add a case that skips a modeled method and asserts that PolyNull no longer applies.
- Retest: A test with a skipped PolyNull model must fail when the skip check is removed.

### F29 minor: No test covers the message chosen when an ordinary type variable fails in a call that also has a PolyNull model, or that a failed PolyNull call is reported once (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1488-1490` · Confidence: high

- Problem: A wrong selection would label a type-variable failure as a polymorphic-nullness failure, and a broken de-duplication would repeat the diagnostic.
- Evidence:
  - fact: PIT: `PolyNullInference.java:182: survived: replaced boolean return with true, in a lambda in containsInferenceVariable`.
  - fact: PIT: `GenericsChecks.java:3695: survived: removed conditional - replaced equality check with false, in reportPolyNullInferenceFailure`.
- Proposed solution: Add a failing type-variable case on a PolyNull-modeled generic method. Assert the single report in a way that counts diagnostics.
- Retest: Tests must fail when every failure in a PolyNull call gets the PolyNull message, and when the de-duplication is removed.

### F30 minor: No test covers a PolyNull model with only a nested return location, or a type path ending at a wildcard or captured type (tests)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:144-146` · Confidence: high

- Problem: These are accepted model shapes that run separate code: a return-only model skips inference, and a path ending at a wildcard or capture takes the `REPLACE_TYPE` leaf.
- Evidence:
  - fact: Coverage: `NestedTypePathUpdater.java:145` and `GenericsChecks.java:3593` are not executed.
  - fact: PIT: both mutants on `NestedTypePathUpdater.java:109` survived.
- Proposed solution: Add one model and call for each shape, asserting the intended result.
- Retest: Tests must execute and assert the results for a return-only nested model and for a path ending at a wildcard and at a capture.

### F32 minor: The build-time removal of fixed models in `CombinedLibraryModels` repeats what `OptimizedLibraryModels` already filters at lookup, and can be deleted (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1556-1569` · Confidence: high

- Problem: The lookup-time filtering covers exact and inherited PolyNull models, so the two helpers and the nested-annotation loop (about 50 lines) have no effect on results, and the precedence rule has two copies to keep in step.
- Evidence:
  - fact: `OptimizedLibraryModels` filters in `hasNonNullReturn`, `hasNullableReturn`, `parameterModelsWithoutPolyNull`, `nestedAnnotationsForMethods` and `nullImpliesNullParameters`; `lookupHandlingOverrides` returns the exact symbol first.
  - fact: With `removePolyNullParameterModels`, `removePolyNullReturnModels` and the filtering loop removed (5 insertions, 53 deletions), `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests` and `LibraryModelsHandlerTest` pass.
- Proposed solution: Keep the lookup-time filtering only.
- Retest: The precedence of PolyNull over fixed models is implemented in one place (the `removePolyNull*` helpers and the build-time nested filtering are gone, or lookup-time filtering is), with the PolyNull and library-model tests passing.

### F33 nit: Compile time grows exponentially with nested `orElseGet` calls, ending in `StackOverflowError` at 17 levels (reliability)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1633-1646` · Confidence: high

- Problem: Seventeen levels is unlikely in hand-written code, but the cost multiplies well before that.
- Evidence:
  - fact: Run at head: nested `o.orElseGet(() -> ...)` of depth 16 took 2.8 s, depth 17 took 30 s and crashed; at base depth 17 took 0.15 s. Re-run for this review: depth 12 took 0.9 s and depth 15 took 4.3 s.
  - fact: Skipping the duplicate argument pass for generic calls leaves these times unchanged: `orElseGet` is inferred on the separate path.
- Proposed solution: Infer each nested call once per outer inference.
- Retest: Depth 20 compiles in time comparable to base.

### F34 nit: The new `addAnnotation` and `replaceType` Javadocs no longer say that the original instance is returned when nothing changes, which callers test by reference. (comments)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:36-47` · Confidence: high

- Problem: A maintainer could rebuild the type on a path that does not match; `PolyNullInference.createContext` would then record the location as applied, and `applyToMethodType` would report a change.
- Evidence:
  - fact: The removed `apply` Javadoc's class comment promised "or the original type if no change was made".
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:138` tests `if (replaced != updated)`; line 63 does `changed |= updatedParameterType != parameterType`.
- Proposed solution: State on both public methods that they return `type` itself when `typePath` does not lead to a change.
- Retest: Both public methods document the same-instance result for an unmatched path.

### F35 nit: The unchanged comment "just return the method type at the call site" is stale: this branch now falls through and applies handler models before returning. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3267-3268` · Confidence: high

- Evidence:
  - fact: The branch assigns `substitutedMethodType = methodTypeAtCallSite` and sets `genericInferenceFailed`; `handler.onOverrideMethodType` then runs on it, and only the PolyNull model is skipped.
- Proposed solution: Say that the branch uses the unsubstituted type, that handler models still apply below, and that the PolyNull model is skipped.
- Retest: The comment says handler models still apply and the PolyNull model is skipped, or the code returns directly.

### F36 nit: `CompositeHandler` repeats the provider validation for conflicts that no handler can produce: only `LibraryModelsHandler` supplies PolyNull locations (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java:386-410` · Confidence: high

- Problem: The receiver and top-level-only checks already run in `CombinedLibraryModels`, so the rules live in two places and the multiple-handler branch is reachable only from mocks.
- Evidence:
  - fact: A search for `onGetPolyNullLocations` in `nullaway/src/main` finds overrides only in `CompositeHandler` and `LibraryModelsHandler`.
  - fact: The same receiver and top-level-only checks are at LibraryModelsHandler.java:1532-1549.
- Proposed solution: Return the one non-empty result (or forward to `LibraryModelsHandler`) and keep validation in `CombinedLibraryModels`.
- Retest: The receiver and top-level-only rules are each written in one place.

### F37 nit: `createInferenceVariable` takes a `group` that is always 0, and `createContext` checks `parameterIndex < 0` although `Parameter` rejects negative indexes (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:115-122` · Confidence: high

- Evidence:
  - fact: The only call passes `0` (PolyNullInference.java:115); the `Parameter` record constructor throws on a negative index (LibraryModels.java).
- Retest: `createInferenceVariable` has no constant parameter and `createContext` has no unreachable negative-index check.

### F38 nit: `rejectsTopLevelOnlyPolyNullModelsPerMethod` loops over three model shapes in one test, and a failure does not say which shape was accepted (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:101-121` · Confidence: high

- Problem: The first failing shape hides the others, and `assertThrows` has no message naming it.
- Evidence:
  - fact: `LibraryModelsHandlerTest.java:101-121`: `for (ImmutableSet<PolyNullLocation> locations : ...)` with `assertThrows(IllegalArgumentException.class, ...)` and no message.
- Proposed solution: Make each shape its own test or parameterized row, or name the shape in the assertion message.
- Retest: A failure for any one shape must name it and leave the others reported.

### F39 nit: `polyNullLocationPositionsRepresentReceiverParameterAndReturn` mostly asserts record accessors return the constructor arguments, and hides the negative-index rejection under that name (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:60-70` · Confidence: high

- Evidence:
  - fact: Lines 63-68 read back `position()` and `typePath()` of records built in the same expression; line 69 asserts `new Parameter(-1)` throws.
- Proposed solution: Keep the negative-index check as a test named for it and drop the accessor assertions.
- Retest: The negative-index rejection has its own test named for it.

### F40 nit: `inheritedPolyNullOverridesFixedTopLevelModels` checks three separate rules in one compilation under one name (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:463-487` · Confidence: high

- Problem: Conditional-return precedence, retention of models on other parameters, and generic result filtering share one test, so its failure name does not say which rule broke.
- Evidence:
  - fact: Lines 479-491, 493-497 and 499-505 are three blocks with their own comments, one per rule.
- Proposed solution: Split into one test per rule.
- Retest: Each of the three rules is asserted by a test named for it.

## Class C1: Top-level PolyNull parameter relaxation is decided without knowing the kind of use

Root cause: onOverrideMethodInvocationParametersNullability marks a top-level PolyNull parameter @Nullable for every use, while the link to the result exists only at method invocations (F12 carries the fix).

### F12 minor: A handler hook that does not know the kind of use makes a top-level PolyNull parameter `@Nullable`, so a pass-through override is rejected and other uses disagree with invocations (correctness)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: It affects custom models. PolyNull links the parameter to the result only at method invocations. Override checks see a `@Nullable` parameter and a non-null return, since fixed return models are filtered out, so an override that returns the parameter has no signature that passes; constructor calls, lambdas, method references, inference, and the `@Contract` check give their own answers.
- Evidence:
  - fact: Run at head (JSpecify experimental flags): overriding `PolyNullOverrides.Base.top` in user code with `Object top(@Nullable Object linked, ...) { return linked; }` reports `returning @Nullable expression from method with @NonNull return type`; declaring the return `@Nullable Object` reports `method returns @Nullable, but superclass method ... returns @NonNull`. Declaring `linked` non-null reports `parameter linked is @NonNull, but parameter in superclass method ... is @Nullable`.
  - fact: `handlers/LibraryModelsHandler.java:187`: `argumentNullness.setParameterNullness(parameter.index(), NULLABLE);` is commented as serving the call-site solver, but the method also answers override checks.
  - fact: Re-run for this review: all three signatures (`@Nullable` parameter with non-null return, `@Nullable` parameter with `@Nullable` return, non-null parameter with non-null return) are rejected.
  - fact: Run at head with probe models: `new Fam3Probe(null, nonNullList)` and its anonymous-subclass form report nothing, while the static call with the same model reports the PolyNull inference failure.
  - fact: Run at head: a lambda `(x, s) -> x` for a modeled interface method reports `returning @Nullable expression`; an anonymous class with a non-null `x` reports `parameter x is @NonNull`.
  - fact: Run at head: `Fam3Probe.gen(null, nullableList)` for `<T> Object gen(T x, List<Object> sink)` reports `inference failure: type variable T is constrained to be @Nullable`; with the first argument pass skipped when the model has input locations it reports nothing.
  - inference: The proposed mechanism was not prototyped.
  - fact: Re-run for this review: the lambda `(x, s) -> x` and the anonymous class with a non-null `x` are rejected; `new Fam3Probe(null, list)` is silent.
  - inference: If only the relaxation is removed, `funcInterfaceParamIsNonNull` reads the declared non-null parameter and concludes the interface never passes `null`.
- Reproducer:

  ```java
  static class Sub extends PolyNullOverrides.Base {
    @Override
    public Object top(@Nullable Object linked, Object allowed, @Nullable Object required,
        Supplier<? extends Object> nested) {
      return linked; // error; with `@Nullable Object` as the return type, also an error
    }
  }
  ```

- Proposed solution: Decide the nullness in one place that takes the kind of use. For invocations, including `new`, take it from the call's resolved method type (`applyToMethodType` already writes the inferred qualifier on a top-level parameter); `getGenericParameterNullnessAtInvocation` does not consult that type for a non-generic static method today, and a failed inference must still give one diagnostic, not a second `passing @Nullable parameter`. For implementations (source override, anonymous class, lambda, method reference, `@Contract` reference), apply one documented rule about what the modeled method may be passed. Removing the relaxation alone is not enough: an implementation could then declare the parameter non-null while a call through the modeled method passes `null`, and the `@Contract` check would treat the parameter as never null. A plain Java signature cannot express PolyNull, so the change has to choose which override signature it accepts. Inference for generic methods must also stop constraining the declared parameter next to the PolyNull one.
  
  Sites under nullaway/src/main/java/com/uber/nullaway/: wrong: `handlers/LibraryModelsHandler.java:184` (the relaxation); `NullAway.java:2260` for `new`; `NullAway.java:936` (overridden method: source override, anonymous class, lambda); `NullAway.java:881` (referenced method); `generics/GenericsChecks.java:1631` with a non-null type-variable bound; `generics/GenericsChecks.java:1983` (method-reference type in inference); `handlers/contract/ContractHandler.java:206`. Right, to keep so: `NullAway.java:2260` for method, `this(...)` and `super(...)` calls; `dataflow/CoreNullnessStoreInitializer.java:156`; `generics/GenericsChecks.java:3278`, `:3520`, and `:3586`; `handlers/LibraryModelsHandler.java:1602` and `:1841`.
- Retest: With a top-level PolyNull model: `base.top(null, ...)` is accepted and its result is `@Nullable`; at least one override of `Base.top` whose body returns `linked` compiles, and so does a pass-through lambda for a modeled interface method; `new C(null, nonNullList)` for a modeled constructor is reported; `F f = base::top` with a nullable-in, non-null-out `F` is reported; `g(base::top, null)` and a direct assignment of `base::top` agree; `Object o = C.gen(null, nullableList)` for a modeled `<T> Object gen(T, List<Object>)` reports nothing.

### F13 minor: A method reference to a method with a top-level PolyNull parameter drops the link to the return, so null can go in and the result is treated as non-null (change-reach)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3519-3522` · Confidence: high

- Problem: The PolyNull model is applied only to method invocations. A method reference still gets the other half of it: the argument check treats a top-level PolyNull parameter as @Nullable, and fixed top-level return models are filtered out. A functional interface that takes @Nullable and returns non-null therefore accepts the reference with no diagnostic. This affects custom library models; the two built-in models have no top-level PolyNull parameter.
- Evidence:
  - fact: A NullAway test in JSpecify mode with TestLibraryModels reports nothing for `F f = base::top;` or for `use(base::top)` with `use(F)`. The same file reports `parameter allowed of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable` for a reference that passes @Nullable to an unmodeled parameter, and `dereferenced expression ... is @Nullable` for the direct call.
  - fact: `return tree instanceof MethodInvocationTree invocationTree ? applyPolyNullModel(...) : modeledMethodType;` (GenericsChecks.java:3519-3522), while LibraryModelsHandler.java:184-189 sets every top-level PolyNull parameter to NULLABLE for the argument check.
  - fact: Re-run for this review: `F f = base::top;` and `use(base::top)` are silent; the direct call reports the dereference.
  - fact: `new Fam3Probe(null, nonNullList)` and its anonymous-subclass form, with a modeled constructor, report nothing, while a static method with the same model reports the PolyNull inference failure.
- Reproducer:

  ```java
  // Base.top is modeled in TestLibraryModels: PolyNull on parameter 0 (top level) and on the return
  interface F {
    Object apply(@Nullable Object a, Object b, Object c, Supplier<Object> d);
  }
  void test(Base base) {
    F f = base::top; // current: no diagnostic. expected: error
    f.apply(null, "", "", () -> "").hashCode(); // no diagnostic
    base.top(null, "", "", () -> "").hashCode(); // reported: dereferenced expression is @Nullable
  }
  ```

- Proposed solution: Fixed by the per-use decision in F12. If F12 is deferred, this is deferred with it.
- Retest: With the test model for PolyNullOverrides.Base.top, both `F f = base::top;` and `use(base::top)` (F takes @Nullable for parameter 0 and returns non-null) report an error, and a reference through an interface that takes non-null and returns non-null reports none. `new C(null, nonNullList)` for a modeled constructor, with and without an anonymous body, is reported.

### F44 minor: A method reference with a top-level PolyNull parameter passed to a generic method rejects the `null` that the same reference accepts when assigned directly (change-reach)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1983` (outside the diff) · Confidence: high

- Problem: Inference for the generic method reads the referenced method's declared, non-null parameter, while the method-reference override check reads it as `@Nullable`. It affects custom models with a top-level PolyNull parameter.
- Evidence:
  - fact: Run at head (JSpecify experimental flags, TestLibraryModels): the direct assignment reports nothing; `g(b::top, null)` reports `inference failure: type variable A constrained to be both @NonNull and @Nullable` and `passing @Nullable parameter 'null' where @NonNull is required`.
  - fact: `GenericsChecks.java:1983` returns `handler.onOverrideMethodType(overridingMethod, result, state, null)`, which does not relax top-level PolyNull parameters; `NullAway.java:881` asks `onOverrideMethodInvocationParametersNullability`, which does (`LibraryModelsHandler.java:184-189`).
  - fact: Re-run for this review: the direct assignment is silent and `g(b::top, null)` gives both diagnostics.
- Reproducer:

  ```java
  // Base.top is modeled in TestLibraryModels: PolyNull on parameter 0 (top level) and on the return
  interface G<A extends @Nullable Object> {
    @Nullable Object apply(A a, Object b, @Nullable Object c, Supplier<Object> d);
  }
  static <A extends @Nullable Object> void g(G<A> f, A a) {}
  void test(Base b) {
    G<@Nullable Object> f = b::top; // current: no diagnostic
    g(b::top, null); // current: "inference failure: type variable A ..." and "passing @Nullable parameter 'null' ..."
    // expected: the same verdict for both uses
  }
  ```

- Proposed solution: Fixed by the per-use decision in F12, which must give one answer for the same reference on both paths. If F12 is deferred, this is deferred with it.
- Retest: `G<@Nullable Object> f = b::top;` and `g(b::top, null);` are either both accepted or both rejected, and the same holds for a static modeled method referenced as `Owner::method`.

### F45 nit: The `@Contract` method-reference check ignores the PolyNull relaxation and assumes the interface never passes `null` (change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/contract/ContractHandler.java:200-217` (outside the diff) · Confidence: high

- Problem: It needs a custom model on a functional interface method with a top-level PolyNull parameter, a nested location and no PolyNull return. A `@Contract("!null, _ -> !null")` reference that returns `null` for `null` is then accepted where the interface returns non-null, although callers may pass `null`.
- Evidence:
  - fact: Run at head with such a model added to TestLibraryModels: the reference reports nothing; without the `@Contract` it reports `referenced method returns @Nullable, but functional interface method ... returns @NonNull`.
  - fact: `ContractHandler.java:206-216` decides from `paramHasNullableAnnotation` and generic type arguments only, and never calls `onOverrideMethodInvocationParametersNullability`.
  - fact: Re-run for this review: the `@Contract` reference is silent, the same reference without `@Contract` is reported, and `f.apply(null, nullableList)` on a `Sink` is accepted.
- Reproducer:

  ```java
  // model on Sink.apply(Object, List<Object>): Parameter(0) top level, Parameter(1) type argument 0
  @Contract("!null, _ -> !null")
  static @Nullable Object m(@Nullable Object x, List<Object> s) { return x; }
  void test() {
    Sink f = Test::m; // current: no diagnostic; expected: "referenced method returns @Nullable ..." while Sink may receive null
  }
  ```

- Proposed solution: Fixed by the per-use decision in F12, which has to tell this check what the interface method may be passed. If F12 is deferred, this is deferred with it.
- Retest: With that model, the reference above reports the nullable return exactly when a direct `f.apply(null, list)` is accepted.

## Held until the code is settled

### F31 minor: No title or description states what the change does, and the commit messages (`WIP`, `more`, `improve`) give the squash commit nothing to say; add one, such as `Model PolyNull nullness for Optional.orElseGet and Map.computeIfAbsent` (change-description)

no line · Confidence: high

- Problem: The repository squash-merges and the description becomes the commit body. A reader needs the problem (issue #1616), the new `LibraryModels.polyNullLocations()` API, the requirement for JSpecify JDK models, and the new diagnostics a user can see.
- Evidence:
  - fact: AGENTS.md: "Pull requests are squash-merged: the description becomes the body of the single commit that lands on the target branch".
  - fact: `git log 3b3a34b2..e28cc726` has 28 commits, most titled `more`, `improve`, `cleanup`, `changes`, `WIP`; the review input holds no other title or description.
- Proposed solution: A title naming the component and the observable change, and a description with the problem, the behavior change (new default models for `Optional.orElseGet` and `Map.computeIfAbsent`, the new diagnostic text, the flag that enables it) and the new public API.
- Retest: The request has a title and description that name the modeled methods, the new LibraryModels API, the enabling flag, and the new diagnostic.
