# Review ledger: Support PolyNull library models in JSpecify mode

local:NullAway · revision e28cc72601f15d61b7e5cf364fc5a6ca7a30430d

Result: REQUEST_CHANGES (19 major, 15 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; not read: 5 of 2186 lines (0%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 1374 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage 393 of 405 changed lines in :nullaway; 270 mutants, 200 killed, 65 survived, 5 not reached; :test-java-lib has no tests and is unmeasured), family-sweep (FAM1 (PolyNull result target), root cause F30; FAM2 (PolyNull varargs argument), root cause F31); skipped: problem-fit (no claimed performance or usability benefit and no feature request in the commit messages), concurrency-lifecycle (no threads, locks, shared state across threads, or owned resources touched), security (no trust boundary, secrets, or dependencies touched), reliability (no timeouts, retries, limits, or resumption touched), formats (no hand-written format touched), helm-charts (no Helm chart touched), agent-instructions (no instruction or decision-record file touched); failed: none
Not checked: Whether a page of the NullAway user wiki needs an entry for PolyNull models was not checked, because the wiki is outside the repository and there was no network access

## Class C1: A PolyNull conflict with the result target

Root cause: A PolyNull call that has no solution together with its result target is treated as a failed inference, instead of getting its nullness from the arguments and leaving the target to the ordinary assignment and return checks.

### F3 major: With `WarnOnGenericInferenceFailure` off, a nullable argument that flows through a generic PolyNull method into a `@NonNull` field or return is not reported at all (correctness, result-fidelity, telemetry, comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1462-1465` · Confidence: high

- Problem: The model turns off the ordinary argument check and leaves the conflict to the solver. Here the solver's failure is suppressed, and the call falls back to a type that reads as non-null. The option is off by default outside `JSpecifyExperimental`.
- Evidence:
  - fact: Run at the head with `WarnOnGenericInferenceFailure=false`: assigning `PolyNullMethods.genericObject(nullable, () -> "y")` to a non-null field, returning it from a method with a non-null return type, and `field = base.generic(() -> "a", nullable)` give no diagnostic. The assignment is also silent with only `JSpecifyMode` and `JSpecifyJDKModels` on. With the option on, each gives "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable".
  - fact: With the option off, the non-generic `field = base.top(nullable, "", "", () -> "")` and the explicit `field = base.<String>generic(() -> "a", nullable)` are still reported, because `reportPolyNullInferenceFailure` (`GenericsChecks.java:3693`) does not read the option. An ordinary generic `field = id(nullable)` is caught by the argument check: "passing @Nullable parameter 'x' where @NonNull is required".
  - fact: `LibraryModelsHandler.java:182-183`: "The PolyNull solver checks whether a nullable argument is compatible with the result target. The ordinary top-level argument check must allow that argument through to the solver."
  - fact: `GenericsChecks.substituteTypeArgsInGenericMethodType` skips `applyPolyNullModel` when `genericInferenceFailed`.
  - fact: `field = PolyNullMethods.genericFirst(nullable, () -> "y")` is silent too. Its conflict is on the type variable `T`, not on the PolyNull variable, so a report limited to PolyNull variables would miss it.
- Reproducer:

  ```java
  // -XepOpt:NullAway:WarnOnGenericInferenceFailure=false
  private Object field = new Object();

  void test(@Nullable Object nullable) {
    // current: no diagnostic; expected: an error, since field receives null
    field = PolyNullMethods.genericObject(nullable, () -> "y");
  }
  ```

- Proposed solution: When a PolyNull call has no solution together with its result target, solve again from the arguments alone, for generic and non-generic calls alike. The result is then `@Nullable`, and the ordinary check reports the assignment or the return, whatever the option says. A trial of this change reported every case above, and the only existing tests that failed were the four that expect "polymorphic nullness" for a field assignment.
- Retest: With `WarnOnGenericInferenceFailure=false`, `field = PolyNullMethods.genericObject(nullable, () -> "y")`, `return PolyNullMethods.genericObject(nullable, () -> "y")` from a method with a non-null return type, and `field = PolyNullMethods.genericFirst(nullable, () -> "y")` each give a diagnostic, and `field = PolyNullMethods.genericObject(nonNull, () -> "y")` gives none.

### F12 minor: `field = optional.orElseGet(() -> null)` now reports a "polymorphic nullness" conflict instead of the nullable assignment, and names neither the method nor the nullable value (naive-reader, telemetry, result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:26-28` · Confidence: high

- Problem: A user of `Optional.orElseGet` or `Map.computeIfAbsent` never wrote or saw a polymorphic annotation, so the message does not say what to fix. The error type changes as well.
- Evidence:
  - fact: Base: "assigning @Nullable expression to @NonNull field", and for a return "returning @Nullable expression from method with @NonNull return type". Head: "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" for both.
  - fact: At the head, `field = (String) optional.orElseGet(() -> null)` still gives "assigning @Nullable expression to @NonNull field", and the call passed as an argument gives "passing @Nullable parameter 'o.orElseGet(() -> null)' where @NonNull is required".
  - fact: `GenericsChecks.java:3699-3701` uses `GENERIC_INFERENCE_FAILURE`. `ErrorBuilder.addSuggestedSuppression` offers the `castToNonNull` fix for `ASSIGN_FIELD_NULLABLE` and `RETURN_NULLABLE`.
- Reproducer:

  ```java
  private String field = "initial";

  void test(Optional<String> optional) {
    // current:  inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected: assigning @Nullable expression to @NonNull field
    field = optional.orElseGet(() -> null);
  }
  ```

- Proposed solution: For a conflict with the assignment or return target, F3 brings back the ordinary message; if F3 is deferred, that part is deferred with it. What remains is a conflict between the arguments. For `PolyNullMethods.first(nonNull, nullable)` the message would read: `inference failure: PolyNullMethods.first needs one nullness that fits all of its arguments, but the arguments of this call require both @NonNull and @Nullable`.
- Retest: `field = optional.orElseGet(() -> null)`, and returning that call from a method with a non-null return type, give messages that say a nullable value reaches a non-null target. The message for `PolyNullMethods.first(nonNull, nullable)` names the called method and says that its arguments disagree, without the term "polymorphic nullness".

## Class C2: PolyNull locations on varargs parameters

Root cause: The PolyNull code has no single place that decides whether a use supplies the varargs array or its elements, so each site maps a modeled location on its own (F31).

### F9 major: A top-level PolyNull location on a varargs parameter crashes NullAway with `ArrayIndexOutOfBoundsException` when a call passes two or more individual varargs, and gives a wrong `@Nullable` result when it passes one nullable element (correctness, least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:134-142` · Confidence: high

- Problem: The array type of the parameter is replaced by the inference variable, after which the method no longer looks variadic. The model is accepted when it is loaded, so a provider sees the crash only at a call.
- Evidence:
  - fact: Run at the head with the model in the reproducer: "An unhandled exception was thrown by the Error Prone static analysis plugin", "java.lang.ArrayIndexOutOfBoundsException: Index 2 out of bounds for length 2". Calls with zero or one individual argument do not crash. A generic method, `<T> Object garr(Supplier<? extends T> s, T... xs)`, crashes in the same way, and so does a model with both `[]` and `[ARRAY_ELEMENT]` on the parameter.
  - fact: With the elements also modeled `@Nullable` by a fixed nested annotation, `arr(() -> "a", nullable)` is a valid call, but its result is reported as `@Nullable`, although neither modeled input is null: the variable stands for the whole parameter, so the element constrains it.
  - fact: `InvocationArguments` treats a call as variadic only if the last parameter type is `instanceof Type.ArrayType`, and otherwise indexes the parameter types by argument position.
  - fact: The `polyNullLocations()` Javadoc names no varargs restriction, and fixed models support this location through `setVarargsArrayNullness`.
- Reproducer:

  ```java
  // library: static Object arr(Supplier<? extends Object> s, Object... xs)
  // PolyNull locations: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //                     Parameter(1) at [], Return()
  void test() {
    // current: NullAway throws ArrayIndexOutOfBoundsException; expected: no diagnostic
    PolyNullMethods.arr(() -> "a", "x", "y");
  }
  ```

- Proposed solution: F31 keeps the parameter an array type and skips the empty path where the elements are passed individually; an array passed as a whole still decides the PolyNull variable. If F31 is deferred, reject a PolyNull location on a varargs array or on its elements when the model is loaded, as receiver locations are.
- Retest: With a model whose varargs parameter has an empty type path, calls with zero, one, two, and three individual varargs, and with an explicit array, complete without an exception. One nullable element that a fixed model allows leaves the result non-null, and a nullable array gives a `@Nullable` result. Or loading a model with such a location fails with a message that names the method.

### F10 major: PolyNull locations on a varargs parameter set the wrong argument check: nullable elements are rejected where they are modeled, and accepted where only the array is (correctness, architecture)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:182-189` · Confidence: high

- Problem: The loop handles only empty paths and always calls `setParameterNullness`, which for the varargs index means the individually passed elements. A nullable array is rejected even where the array is modeled.
- Evidence:
  - fact: Run at the head with the two models in the reproducer: the `varElem` call and the `varArr` call with an array each give "passing @Nullable parameter '...' where @NonNull is required", and the `varArr` call with a single nullable element has no diagnostic.
  - fact: Dereferencing the `varElem` result is reported as `@Nullable`, so the solver does use the location that the argument check rejects.
  - fact: For fixed models the same method distinguishes the two: `setVarargsArrayNullness` for an empty path at the varargs index, and `setParameterNullness(varargsIndex, ...)` for a single `ARRAY_ELEMENT` entry.
  - fact: The rejection of nullable elements affects non-generic methods only: `<T> Object gelem(Supplier<? extends T> s, T... xs)` with the element modeled accepts them at the head. The rejection of a nullable array affects generic methods too.
  - fact: In a trial that mapped the two paths in this loop as the fixed models do, the three calls of the reproducer were right, but method references, lambdas, and overrides that were right at the head became wrong (F31).
- Reproducer:

  ```java
  // library: static Object varElem(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //             Parameter(1) at [ARRAY_ELEMENT], Return()
  // library: static Object varArr(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: the same, but Parameter(1) at []
  void test(Object n, @Nullable Object x, Object @Nullable [] array) {
    var a = varElem(() -> n, x);    // current: error; expected: accepted
    var b = varArr(() -> n, array); // current: error; expected: accepted
    var c = varArr(() -> n, x);     // current: accepted; expected: error
  }
  ```

- Proposed solution: F31 maps an empty path to the varargs array and a single `ARRAY_ELEMENT` entry to the individually passed elements, together with the readers of these values. Changing this loop alone breaks those readers. If F31 is deferred, reject a PolyNull location on a varargs array or on its elements when the model is loaded, as receiver locations are.
- Retest: With PolyNull on the varargs element, a nullable individual argument is accepted and the result is `@Nullable`. With PolyNull on the varargs array, a nullable array is accepted and a nullable individual argument is reported. A lambda `(s, xs) -> xs.length` for a functional interface with PolyNull on the varargs array still reports the dereference. Or loading a model with such a location fails with a message that names the method.

### F31 major: Four places decide wrongly whether a PolyNull location on a varargs parameter applies to the array or to the elements, because each place decides it on its own (architecture)

`nullaway/src/main/java/com/uber/nullaway/NullabilityUtil.java:699-714` (outside the diff) · Confidence: high

- Problem: An empty type path governs only an array passed as a whole, and a path that starts with `ARRAY_ELEMENT` governs the elements. The solver, the argument check, and the method reference check each apply a different rule, so correcting one of them changes which of the others is wrong.
- Evidence:
  - fact: Wrong at the head: `PolyNullInference.createContext` (crash or a wrong `@Nullable` result), `LibraryModelsHandler.onOverrideMethodInvocationParametersNullability` (wrong argument check), and `NullAway.paramOfOverridingMethodIsNonNull` and `NullAway.checkParamOverriding` (wrong check and crash for method references).
  - fact: In a trial that corrected only the loop in `LibraryModelsHandler`, all calls got the right argument check, but these cases, right at the head, became wrong. With PolyNull on the array: `ArrayFn f = PolyNullMethods::varArr` was rejected, `(s, xs) -> xs.length` lost its dereference error, and an override with a non-null array lost its error. With PolyNull on the element: `ArrayFn f = PolyNullMethods::varElem` was accepted, and `(s, xs) -> xs.length` and an override declared with `@Nullable Object... xs` each got a false error.
  - fact: In the same trial, `varArr(() -> n, x)` still gave a `@Nullable` result, and two individual elements still crashed, because `createContext` was unchanged.
  - fact: In a trial that changed the four wrong places and the two readers below together, every call, method reference, lambda, and override in these cases gave the expected result, and the existing `:nullaway:test` suite passed.
- Reproducer:

  ```java
  // library: static Object varElem(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0], Parameter(1) at [ARRAY_ELEMENT], Return()
  // library: static Object varArr(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: the same, but Parameter(1) at []
  void test(Object n, @Nullable Object x) {
    varArr(() -> n, n, n);               // current: crash; expected: accepted
    varElem(() -> n, x);                 // current: error; expected: accepted
    ElemFn f = PolyNullMethods::varElem; // current: error; expected: accepted
  }
  interface ElemFn { Object f(Supplier<? extends Object> s, @Nullable Object a); }
  ```

- Proposed solution: Decide in one place which part of the varargs parameter a use supplies, and let every site ask it. `NullabilityUtil.isVarArgsCall` already decides this for calls; extend it to method references, and treat the parameter of an override or a lambda as the whole array. An empty path then applies only to the array, and a path that starts with `ARRAY_ELEMENT` applies to the elements. `createContext` keeps the array type and skips the empty path when elements are passed individually. Readers of `MethodParameterNullness` take the value for the part they check. The two readers that fill it from annotations for an override or a lambda store the nullness of the array under the last parameter; they have to store and read it as the varargs array value. An index of the functional interface is mapped to the parameter of the referenced method before every lookup (F37).
  
  Sites that are wrong:
  - `generics/PolyNullInference.java:134`
  - `handlers/LibraryModelsHandler.java:184`
  - `NullAway.java:1061`
  - `NullAway.java:977`
  
  Sites that are right at the head, but that read the last parameter as the array and need the change together with `LibraryModelsHandler.java:184`:
  - `NullAway.java:969`
  - `dataflow/CoreNullnessStoreInitializer.java:179`
  
  Other sites that are right:
  - `NullAway.java:2266`
  - `NullAway.java:1083`
  - `InvocationArguments.java:66`
  - `generics/PolyNullInference.java:49`
  - `generics/GenericsChecks.java:927`
  - `generics/GenericsChecks.java:1439`
  - `generics/GenericsChecks.java:2696`
  - `generics/GenericsChecks.java:3677`
  - `generics/GenericsChecks.java:3751`
  - `handlers/LibraryModelsHandler.java:1585`
  - `handlers/LibraryModelsHandler.java:1607`
  - `handlers/LibraryModelsHandler.java:1851`
  - `handlers/LibraryModelsHandler.java:1907`
- Retest: For PolyNull on the varargs array and, separately, on the varargs element: calls and method references that pass a nullable array, one nullable element, and two nullable elements complete without an exception and accept exactly the modeled part. A lambda and an override for a functional interface with each model treat `xs` as nullable only where the array is modeled. Or loading a model with such a location fails with a message that names the method.

### F36 major: A method reference to a method with a PolyNull varargs parameter is checked against one nullness value whether it passes an array or single elements, so nullable elements are accepted or rejected wrongly (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1061-1068` (outside the diff) · Confidence: high

- Problem: The handler value of the last parameter describes the individually passed elements, but this check also uses it when the method reference passes a whole array. Correcting only the PolyNull loop in `LibraryModelsHandler` fixes the element form and breaks the array form.
- Evidence:
  - fact: Run at the head: `ElemFn f = PolyNullMethods::varArr` has no diagnostic, although it can pass a null element where only the array is modeled. `ElemFn f = PolyNullMethods::varElem` gives "parameter xs of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable", although the element is modeled.
  - fact: Run with `LibraryModelsHandler` changed so that `[]` sets the varargs array and `[ARRAY_ELEMENT]` sets the elements: both element references are right, but `ArrayFn f = PolyNullMethods::varArr` is now rejected and `ArrayFn f = PolyNullMethods::varElem` is now accepted, both wrong.
  - fact: `paramOfOverridingMethodIsNonNull` returns on `getParameterNullness(methodParamInd)` before it reaches its own `memberRefToVarargsPassedIndividually` check, and never reads `getVarargsArrayNullness()`.
  - fact: `MethodParameterNullness` Javadoc: "the nullability of individual arguments is represented in the last parameter position, while the nullability of the varargs array itself is represented separately".
  - fact: For fixed models, the array form is already wrong at the base: `NullMarkedVarargsWithModel::nullableContents`, where only the elements are nullable, is accepted for a functional interface with a `String @Nullable []` parameter. The two element forms of the reproducer go wrong through the PolyNull value that this change adds.
- Reproducer:

  ```java
  // library: static Object varElem(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0], Parameter(1) at [ARRAY_ELEMENT], Return()
  // library: static Object varArr(Supplier<? extends Object> s, Object... rest)
  //   PolyNull: the same, but Parameter(1) at []
  interface ElemFn { Object f(Supplier<? extends Object> s, @Nullable Object a); }
  interface ArrayFn { Object f(Supplier<? extends Object> s, Object @Nullable [] a); }
  void test() {
    ElemFn a = PolyNullMethods::varArr;   // current: accepted; expected: error
    ElemFn b = PolyNullMethods::varElem;  // current: error; expected: accepted
    ArrayFn c = PolyNullMethods::varArr;  // accepted, and must stay accepted
    ArrayFn d = PolyNullMethods::varElem; // error, and must stay an error
  }
  ```

- Proposed solution: F31 chooses the value by the form the method reference uses: that of the last parameter for single elements, that of the varargs array for an array. Changing this check without the PolyNull loop in `LibraryModelsHandler`, or that loop without this check, leaves one form wrong. If F31 is deferred, reject a PolyNull location on a varargs array or on its elements when the model is loaded, as receiver locations are.
- Retest: The four method references of the reproducer give the expected results in one run, and a method reference to `varElem` that passes two nullable elements is accepted. Or loading a model with such a location fails with a message that names the method.

### F37 major, pre-existing: A method reference that passes two nullable values to a varargs parameter crashes NullAway with `IndexOutOfBoundsException` (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:976-986` (outside the diff) · Confidence: high

- Problem: The loop uses the parameter index of the functional interface as an index into the parameters of the referenced method, which can have fewer. The crash is older than this change, but a PolyNull location on the varargs parameter is a new way to reach it, and correcting the argument check for such models (F10) makes a valid method reference crash.
- Evidence:
  - fact: Run at the base and at the head with the reproducer: "An unhandled exception was thrown by the Error Prone static analysis plugin", "java.lang.IndexOutOfBoundsException: Index: 1, Size: 1", from `overridingParamSymbols.get(methodParamInd)` (`NullAway.java:977` at the head). `NullMarkedVarargsWithModel::nullableContents`, whose elements a fixed model makes nullable, crashes at both revisions too. The change does not touch these lines.
  - fact: Run at the head with PolyNull at the empty path of the varargs parameter of `varArr(Supplier<? extends Object> s, Object... rest)`: a reference that passes two nullable elements crashes with "Index: 2, Size: 2". Without a model on the varargs parameter, such a reference gets a diagnostic.
  - fact: With only the PolyNull loop in `LibraryModelsHandler` corrected, the same reference to a method whose varargs element is modeled crashes, where the head reports an error. That reference is valid and should be accepted.
  - fact: `getMemberRefParamIndex` in the same class already maps such an index to the varargs parameter, but only for the type lookup inside `paramOfOverridingMethodIsNonNull`.
- Reproducer:

  ```java
  interface TwoStrings { void f(@Nullable String a, @Nullable String b); }
  static void all(@Nullable String... values) {}

  // current (and base): NullAway throws IndexOutOfBoundsException; expected: no diagnostic
  TwoStrings r = Test::all;
  ```

- Proposed solution: Map the functional interface index to the parameter of the referenced method before every lookup by index: `overridingParamSymbols.get(...)` and `getParameterNullness(...)` as well as the type lookup. `getMemberRefParamIndex` already computes this mapping.
- Retest: `Test::all` for a functional interface with two `@Nullable String` parameters is accepted, and so is a reference to `static void rest(String first, @Nullable String... values)` for one with a `String` and two `@Nullable String` parameters. A reference that passes two nullable elements to a method with PolyNull on the varargs array completes without an exception.
- Disposition: extend_scope
- Follow-up: not filed

## Class C3: Explicit type arguments at PolyNull locations

Root cause: The PolyNull variable replaces the nullness of an explicit type argument at a modeled location, while the Javadoc says the type argument seeds it.

### F11 major: The `polyNullLocations()` Javadoc is wrong on two points: inputs need not infer the same nullness, and explicit type arguments do not seed the variable (comments, docs-pages)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:145-149` · Confidence: high

- Problem: A model author who relies on the first sentence expects an error where the call is accepted. One who relies on the second expects `@Nullable` type arguments to make the result nullable, and they do not.
- Evidence:
  - fact: `PolyNullLibraryModelsTests.genericMethodInfersTypeArgumentsAndPolyNullTogether` accepts `genericFirst(nonNull, () -> nullable)`, one non-null and one nullable input, with a `@Nullable` result. Only invariant positions conflict, as `first(nonNull, nullable)` on a `List<Object>` and a `List<@Nullable Object>` does.
  - fact: Run at the head: `PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(n, () -> n).hashCode()` with a non-null `n` gives no diagnostic, so the result is non-null despite the type arguments. `PolyNullMethods.<String, String>genericFirst(nullable, () -> n)` is accepted.
  - fact: `PolyNullInference.createContext` replaces the type at each modeled location with one shared inference variable, which discards the annotation of the type argument. The Javadoc says "variables".
- Proposed solution: If explicit type arguments are meant to decide the nullness, change the code instead of the sentence about them.
- Suggestion:

  ```java
     * <p>At a call, NullAway introduces one nullability inference variable for all modeled locations
     * and generates constraints from invocation arguments, including lambdas and method references.
     * The inferred nullness must be compatible with every argument, so one nullable argument can make
     * it nullable, and it is then substituted at every modeled location. There it replaces the
     * nullness of an explicit method type argument. This model is used only in JSpecify mode, when
     * JSpecify JDK
  ```

- Retest: The Javadoc agrees with both calls: `genericFirst(nonNull, () -> nullable)` is accepted with a `@Nullable` result, and `<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull)` has a non-null result. Changing the code to match the text passes as well.

### F17 minor: `genericMethodAcceptsCompatibleExplicitTypeArguments` never reads a result, so no test shows what explicit type arguments do to the nullness of a PolyNull result (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/PolyNullLibraryModelsTests.java:345-351` · Confidence: high

- Problem: The test passes whether or not `@Nullable` type arguments make the result nullable.
- Evidence:
  - fact: All six calls discard their result and expect no diagnostic.
  - fact: Run at the reviewed head: the first call of the reproducer gives no diagnostic, although the `polyNullLocations()` Javadoc says that "Explicit method type arguments seed the corresponding inference variables after substitution". The second and third calls give none either.
- Reproducer:

  ```java
  // current: no diagnostic; by the Javadoc: dereferenced expression ... is @Nullable
  PolyNullMethods.<@Nullable String, @Nullable String>genericFirst(nonNull, () -> nonNull).hashCode();
  // current: no diagnostic; the Javadoc does not say whether String rejects the nullable value
  PolyNullMethods.<String, String>genericFirst(nullable, () -> nonNull);
  PolyNullMethods.<String, String>genericFirst(nonNull, () -> nullable);
  ```

- Proposed solution: F11 settles what explicit type arguments mean. Assert that here by dereferencing the results, and by a call with a nullable argument under `<String, String>`. If F11 is deferred, this finding is deferred with it.
- Retest: A test dereferences the results of PolyNull calls with `<@Nullable String, @Nullable String>` and with `<String, String>` type arguments, and its expectations match the `polyNullLocations()` Javadoc.

## Class C4: The target type of a PolyNull result

Root cause: The type that constrains a PolyNull call's result is computed in several places from lists of parent nodes, without asking whether null is accepted there or whether the enclosing call is still being inferred (F30).

### F7 major: Assigning a nullable `orElseGet` or `computeIfAbsent` result to a target that NullAway does not check, such as a method parameter or a field of a `@NullUnmarked` class, now reports a nullness conflict (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3657-3663` · Confidence: high

- Problem: The type of the target becomes a constraint without a check that the target is annotated code and rejects null. Assigning to a method parameter needs no unannotated code.
- Evidence:
  - fact: Compiled with `JSpecifyJavacConfig.withJSpecifyModeArgs` and `OnlyNullMarked=true`: the reproducer has no diagnostic at the base and gives "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" at the head. `u.f = m.computeIfAbsent("a", k -> null)` over a `Map<String, @Nullable String>` changes in the same way.
  - fact: These also have no diagnostic at the base and the same error at the head: `p = o.orElseGet(s)` and `p = b ? o.orElseGet(s) : ""` for a method parameter `p`; the assignment to a lambda parameter, a pattern variable, or a catch parameter; to a field with a declaration annotation (`@javax.annotation.Nullable String f`); and to a field that a library model makes nullable (`UnannotatedWithModels.nullableFieldUnannotated1`).
  - fact: A generic PolyNull call gets the error as an argument of `@NullUnmarked` code: `Un.f(PolyNullMethods.genericFirst("", () -> nullable))` and `new Un(PolyNullMethods.genericFirst("", () -> nullable))` at the head.
  - fact: A plain `u.f = nullable` and a plain `p = nullable` for a method parameter `p` have no diagnostic at either revision.
  - fact: An ordinary generic call already has this gap at the base: `u.f = id(nullable)` gives "inference failure: type variable T constrained to be both @NonNull and @Nullable". This change extends it to the two JDK methods.
- Reproducer:

  ```java
  @NullUnmarked static class Un { String f; }

  void test(String p, Un u, Optional<String> o, Supplier<@Nullable String> s) {
    // current: inference failure for both; expected (and base): no diagnostic
    p = o.orElseGet(s);
    u.f = o.orElseGet(s);
  }
  ```

- Proposed solution: F30 decides whether the target constrains the result. If F30 is deferred, F3 still removes the errors on `orElseGet` and `computeIfAbsent`: once a conflict with the target is solved from the arguments alone, the ordinary assignment check decides. If both are deferred, this finding is deferred with them.
- Retest: `p = o.orElseGet(nullableSupplier)` for a method parameter `p`, `u.f = o.orElseGet(nullableSupplier)` and `u.f = m.computeIfAbsent("a", k -> null)` for a field of a `@NullUnmarked` class, and `new Un(PolyNullMethods.genericFirst("", () -> nullable))` for a constructor of such a class give no diagnostic. The same assignments to a `@NonNull` field of a `@NullMarked` class still do.

### F8 major: A PolyNull result passed as an argument gets a false "incompatible types" error, because only four kinds of parent node supply a target type (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3654` · Confidence: high

- Problem: The same call is accepted when it is assigned or returned. It affects a model whose result has the PolyNull location inside a type argument.
- Evidence:
  - fact: Run at the head with the model in the reproducer: `take(wrap(() -> n))` and `new C(wrap(() -> n))`, whose parameters are `List<@Nullable Object>`, both give "incompatible types: List<Object> cannot be converted to List<@Nullable Object>". Assigning, returning, and selecting `wrap(() -> n)` in a conditional expression are accepted.
  - fact: An ordinary generic method `<T extends @Nullable Object> List<T> gwrap(Supplier<? extends T>)` is accepted as the same argument.
  - fact: `getDirectCallContextForInference` (`GenericsChecks.java:3374`), which this method calls next, already returns the formal parameter type for `MethodInvocationTree` and `NewClassTree` parents.
  - fact: In a trial without the list, both arguments were accepted, but a call that is the receiver of its parent, such as `o.orElseGet(s).hashCode()`, ended in a `StackOverflowError`. With receivers excluded, `genericFirst(o.orElseGet(() -> n), () -> n)` still did, because the parent's inference asks for the type of the argument again. The head already has this recursion for a conditional operand (F29).
  - fact: A parent under inference cannot supply its declared parameter type instead: for `lid(wrap(() -> n))` with `<T extends @Nullable Object> List<T> lid(List<T> t)`, that type contains the variable being solved (F35).
- Reproducer:

  ```java
  // library: static List<Object> wrap(Supplier<? extends Object> s)
  // PolyNull locations: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //                     Return() at [TYPE_ARGUMENT 0]
  List<@Nullable Object> field = new ArrayList<>();
  void take(List<@Nullable Object> list) {}

  void test(Object n) {
    field = wrap(() -> n); // accepted
    // current: incompatible types: List<Object> cannot be converted to List<@Nullable Object>
    // expected: accepted
    take(wrap(() -> n));
  }
  ```

- Proposed solution: F30 replaces the list by one target computation and lets a call inside a call under inference join that inference. If F30 is deferred, this finding is deferred with it. Adding the two argument parents to the list is not enough: the lookup then recurses until the stack overflows, as the trial shows.
- Retest: With the `wrap` model, `take(wrap(() -> n))` and `new C(wrap(() -> n))` give no diagnostic for `List<@Nullable Object>` parameters. `wrap(() -> n).get(0).hashCode()` and `PolyNullMethods.genericFirst(o.orElseGet(() -> n), () -> n).hashCode()` still give none and do not crash.

### F29 major: NullAway crashes with a `StackOverflowError` when an `orElseGet` or `computeIfAbsent` call is an operand of a conditional expression passed to a diamond constructor, as in `new ArrayList<>(b ? o.orElseGet(s) : List.of())` (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3656` · Confidence: high

- Problem: Looking up the target of the conditional expression infers the type of the constructor call, and that inference asks for the type of the same operand again. The compilation fails for code that is correct.
- Evidence:
  - fact: Run with `JSpecifyJavacConfig.withJSpecifyModeArgs` and `OnlyNullMarked=true`: the reproducer ends in `java.lang.StackOverflowError` at the head and has no diagnostic at the base. `return new ArrayList<>(b ? m.computeIfAbsent(...) : List.of())`, a nested conditional expression, `new HashSet<>(...)`, an anonymous `new ArrayList<>(...) { }`, and `b ? o.orElseGet(s) : List.of()` as the argument crash too.
  - fact: The repeating frames are `inferPolyNullnessSeparately` (3599), this method (3656), `getDirectCallContextForInference` (3447), `getTargetTypeFromParentContext` (2617), `getTreeType` (784), `inferCallType` (1332), `generateConstraintsForPseudoAssignment` (1724), and `getInvokedMethodTypeAtCall` (3520).
  - fact: `getTargetTypeFromParentContext` returns no target when the parent is a generic method call (`GenericsChecks.java:2601-2605`). The constructor case at line 2616 has no such check. With `new HashSet<String>(...)`, or with the call passed without a conditional expression, there is no crash.
- Reproducer:

  ```java
  void test(boolean b, Map<String, List<String>> m) {
    // current: java.lang.StackOverflowError; expected (and base): no diagnostic
    List<String> x = new ArrayList<>(b ? m.computeIfAbsent("a", k -> new ArrayList<>()) : List.of());
  }
  ```

- Proposed solution: F30 removes the cause: a call inside a call under inference takes no target from the lookup. If F30 is deferred, take out the target lookup for a conditional expression that is an argument. In a trial, that removed the crash and gave the base diagnostics for the arguments of F32; the result of such a conditional then has the limitation of F8.
- Retest: `new ArrayList<>(b ? m.computeIfAbsent("a", k -> new ArrayList<>()) : List.of())` compiles with no diagnostic, and so does the same argument with a second conditional expression around the call, `b ? (c ? m.computeIfAbsent(...) : List.of("")) : List.of("x")`.

### F30 major: No single place decides which type constrains the result of a PolyNull call, and 12 of the 27 places involved give a wrong answer for some input (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3371-3375` (outside the diff) · Confidence: high

- Problem: Each place lists the parent nodes or the argument kinds it knows, and none asks whether NullAway checks the target at all. The results are a crash, false errors on code the base accepts, and false "incompatible types" errors.
- Evidence:
  - fact: `getDirectCallContextForInference` and `getTargetTypeFromParentContext` each climb the tree and compute the parameter type of a method argument in different ways (`GenericsChecks.java:3407-3415` and 2607-2613). `addPolyNullResultConstraintsFromDirectAssignmentContext` puts its own list of parent nodes in front of the first one (3649).
  - fact: Inputs that go wrong at the head: a conditional operand of a diamond constructor argument (stack overflow), a conditional argument of `Objects.toString`, a return from a `Void` method, an assignment to a method parameter, the condition of a conditional expression, and an argument of a generic method.
  - fact: In a trial of the proposed solution for PolyNull calls, the reproducers of F7, F8, F29, F32, F33, F34, F35, and F38 all gave the expected result, and the existing `:nullaway:test` suite passed.
  - fact: With the same rule applied to ordinary generic calls, two existing tests failed: `inferenceFailureFromDataflowReportedInFileWithCall` and `inferenceFailureFromContractDataflowReportedInFileWithCall` expect an inference failure for a generic call returned from a `Void` method.
  - fact: At the head, `p = wrap(() -> n)` for a parameter `List<@Nullable Object> p`, and the same call assigned to a `@Nullable List<@Nullable Object>` field or returned from a method with that return type, are accepted. They need the type arguments of the target, although the target accepts null.
- Proposed solution: Compute the target in one method that `getDirectCallContextForInference` and `getTargetTypeFromParentContext` both use. For the path of an expression, it returns one of these:
  
  - No target: for a receiver, for the condition of a conditional expression, and where no check applies (a field, method, or constructor of unannotated code, or a `Void` return).
  - The type the value flows to, with library models applied, and whether null is accepted there: a local variable, a parameter or another variable that is not a field, and a field, a parameter of the called method, or a return that is nullable by annotation or model. Where null is accepted, only the type arguments constrain the result, as `assignedToLocal` already does for locals. Returning no target there would reject calls that need the type arguments, such as `p = wrap(() -> n)`.
  
  `NullAway.matchAssignment` and `checkReturnExpression` already decide where null is accepted. An ordinary generic call returned from a `Void` method keeps its target, unless the two tests that expect the failure change.
  
  A PolyNull call inside a call under inference takes no target from that method. It joins the enclosing inference through `generateConstraintsForCall`, which constrains only the PolyNull return type at modeled locations. The lookup then never starts the enclosing inference again. Solving from the arguments alone after a conflict (F3) complements this and does not replace it: it leaves the crash and the errors on type arguments.
  
  Places that are wrong: `GenericsChecks.java:3649`, `GenericsChecks.java:2643`, `GenericsChecks.java:3390`, `GenericsChecks.java:3402`, `GenericsChecks.java:3444`, `GenericsChecks.java:3455`, `GenericsChecks.java:2588`, `GenericsChecks.java:2600`, `GenericsChecks.java:2616`, `GenericsChecks.java:1619`, `GenericsChecks.java:1723`, `GenericsChecks.java:2744`.
  
  Places that are right: `GenericsChecks.java:3485`, `GenericsChecks.java:2629`, `GenericsChecks.java:3352`, `GenericsChecks.java:1687`, `GenericsChecks.java:1753`, `GenericsChecks.java:1258`, `GenericsChecks.java:2227`, `GenericsChecks.java:3225`, `GenericsChecks.java:2695`, `GenericsChecks.java:3759`, `AccessPathNullnessPropagation.java:1331`, `NullAway.java:3026`, `PolyNullInference.java:165`, `NullAway.java:513`, `NullAway.java:1171`.
- Retest: No diagnostic for: `new ArrayList<>(b ? o.orElseGet(() -> List.of()) : List.of(""))`; `Objects.toString(b ? o.orElseGet(nullableSupplier) : "")`; `p = o.orElseGet(nullableSupplier)` for a method parameter `p`; `return o.orElseGet(nullableSupplier)` from a `Void` method; and, with a modeled `static List<@PolyNull Object> wrap(Supplier<? extends @PolyNull Object> s)`, `take(wrap(() -> n))` and `two("", wrap(() -> n))` for a `List<@Nullable Object>` parameter. `p = wrap(() -> n)` for a method parameter `List<@Nullable Object> p` stays accepted, and a `@NonNull` field or return in `@NullMarked` code still reports the nullable result.

### F32 major: Passing `b ? o.orElseGet(nullableSupplier) : ""` to a parameter that accepts null, such as that of `Objects.toString` or `System.out.println`, now reports a nullness conflict (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3663` · Confidence: high

- Problem: For a conditional argument, the target is the parameter type as javac reports it, without library models and without a check that the called method is annotated code. The JDK parameter then reads as `@NonNull`. The same call passed without a conditional expression is accepted.
- Evidence:
  - fact: Each of these has no diagnostic at the base and gives "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" at the head: `Objects.toString(...)`, `Objects.isNull(...)`, `String.valueOf(...)`, `System.out.println(...)`, `"a".equals(...)`, `new File(b ? o.orElseGet(s) : d, "x")`, and a method or constructor of a `@NullUnmarked` class.
  - fact: `Objects.toString(o.orElseGet(s))` has no diagnostic at either revision.
  - fact: `GenericsChecks.java:2607` reads the parameter from `ASTHelpers.getType(parentInvocation.getMethodSelect())`. `getDirectCallContextForInference` reads it from `getInvokedMethodTypeAtCall` (3407-3413), which applies the models.
  - fact: A parameter with a declaration annotation, `void f(@javax.annotation.Nullable String p)`, fails in the same way. So does an ordinary generic call as the operand, `unmarked.f(b ? id(nullable) : "")`, already at the base.
- Reproducer:

  ```java
  void test(boolean b, Optional<Object> o, Supplier<@Nullable Object> s) {
    // current: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected (and base): no diagnostic
    Objects.toString(b ? o.orElseGet(s) : "");
  }
  ```

- Proposed solution: F30 decides from the parameter's own nullness, and from whether the called method is annotated code, whether null is accepted. If F30 is deferred, take out the target lookup for a conditional expression that is an argument; in a trial, the calls above then had no diagnostic, as at the base.
- Retest: `Objects.toString(b ? o.orElseGet(s) : "")` and `new File(b ? o.orElseGet(s) : d, "x")` with a nullable supplier give no diagnostic, and `take(b ? o.orElseGet(s) : "")` for a `@NonNull` parameter of `@NullMarked` code still gives one.

### F33 major: Returning a nullable `orElseGet` or `computeIfAbsent` result from a method that returns `Void`, or whose `@Nullable` is a declaration annotation, now reports a nullness conflict (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3655-3663` · Confidence: high

- Problem: The type of the return symbol becomes the constraint. The ordinary return check treats both of these return types as nullable.
- Evidence:
  - fact: `@javax.annotation.Nullable String t(...) { return o.orElseGet(s); }`, `Void t(Optional<Void> o, Supplier<@Nullable Void> s) { return o.orElseGet(s); }`, and both with `return b ? o.orElseGet(s) : ...` have no diagnostic at the base. Each gives "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" at the head.
  - fact: `NullAway.checkReturnExpression` accepts them: it returns early for `Void` (`NullAway.java:1183-1188`) and uses `getMethodReturnNullness` for the rest (1196).
  - fact: The return target is computed in two places, `getDirectCallContextForInference` (`GenericsChecks.java:3390-3400`) and `getTargetTypeFromParentContext` (2588-2596). Both use `methodSymbol.getReturnType()`.
  - fact: An ordinary generic call already has this gap at the base: `return id(nullable)` from these methods gives "inference failure: type variable T constrained to be both @NonNull and @Nullable".
- Reproducer:

  ```java
  @javax.annotation.Nullable String test(Optional<String> o, Supplier<@Nullable String> s) {
    // current: inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected (and base): no diagnostic
    return o.orElseGet(s);
  }
  ```

- Proposed solution: F30 decides this for both places that compute the return target. If F30 is deferred, F3 still removes these errors: in a trial that solved again from the arguments alone after a conflict with the target, all four calls gave no diagnostic. If both are deferred, this finding is deferred with them.
- Retest: `return o.orElseGet(nullableSupplier)` and `return b ? o.orElseGet(nullableSupplier) : null` give no diagnostic in a method that returns `Void` and in one with a declaration `@Nullable`, and still give one in a method with a `@NonNull` return type.

### F34 major: A generic PolyNull call that returns `List<@PolyNull Object>` is rejected inside another generic call when its result has to be `List<@Nullable Object>`, because the declared return type without PolyNull is constrained to the target as well (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1622-1628` · Confidence: high

- Problem: The first constraint fixes the type argument as `@NonNull`, so the second one can no longer make it `@Nullable`. The error appears whether the target or an argument asks for `@Nullable`.
- Evidence:
  - fact: Run at the head with the model in the reproducer: "inference failure: type variable T constrained to be both @NonNull and @Nullable" and "incompatible types: List<Object> cannot be converted to List<@Nullable Object>".
  - fact: `var b = lid(gwrap("", () -> nullable))` gives "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" and "returning @Nullable expression from method with @NonNull return type".
  - fact: An ordinary generic method `<T extends @Nullable Object> List<T> pw(Supplier<? extends T> s)` is accepted in the same place. `gwrap` assigned directly to a `List<@Nullable Object>` field or local is accepted too.
  - fact: In a trial that added only the constraint on the PolyNull return type, both calls were accepted, the result of the second one was `@Nullable`, and the existing `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `GenericMethodTests` passed.
- Reproducer:

  ```java
  // library: static <T> List<Object> gwrap(T t, Supplier<? extends Object> s)
  // PolyNull locations: Parameter(1) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //                     Return() at [TYPE_ARGUMENT 0]
  static <T extends @Nullable Object> List<T> lid(List<T> t) { return t; }

  void test(Object n) {
    // current: inference failure and incompatible types; expected: no diagnostic
    List<@Nullable Object> x = lid(gwrap("", () -> n));
  }
  ```

- Proposed solution: At a modeled return location, only the PolyNull variable should be constrained to the target. The declared return type should contribute the constraints of the other locations. F30 includes this step, but it can be made without the rest of F30. F6 asks for the same rule on arguments.
- Retest: With the `gwrap` model, `List<@Nullable Object> x = lid(gwrap("", () -> n))` and `List<@Nullable Object> x = lid(lid(gwrap("", () -> n)))` give no diagnostic. `lid(gwrap("", () -> nullable)).get(0).hashCode()` reports only the nullable dereference.

### F35 major: A non-generic PolyNull call passed to a generic method or a diamond constructor is inferred without the parameter type, so a `List<@Nullable Object>` parameter gives a false "incompatible types" error (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1724-1731` (outside the diff) · Confidence: high

- Problem: The formal parameter type is known here, but the PolyNull variable is solved before the call's type reaches the enclosing inference. It affects a model whose result has the PolyNull location inside a type argument.
- Evidence:
  - fact: Run at the head with the model in the reproducer. `two("", wrap(() -> n))` gives "incompatible types: List<Object> cannot be converted to List<@Nullable Object>". `List<@Nullable Object> x = lid(wrap(() -> n))`, `lid(b ? wrap(() -> n) : wrap(() -> n))`, and `B<@Nullable Object> x = new B<>(wrap(() -> n))` for `B(List<T> l)` also give "inference failure: type variable T constrained to be both @NonNull and @Nullable".
  - fact: An ordinary generic method `<T extends @Nullable Object> List<T> pw(Supplier<? extends T> s)` is accepted as the argument of `two`, `lid`, and `new B<>`.
  - fact: Nested generic calls go through `generateConstraintsForCall` with `lhsType` (`GenericsChecks.java:1675-1688`). A non-generic PolyNull call falls to the last branch, whose `getTreeType` call does not receive `lhsType`.
  - fact: In a trial that sent PolyNull calls through `generateConstraintsForCall` as well, and read their nullness from the enclosing result, `two`, `lid`, and `new B<>` were accepted with direct arguments. The existing `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `GenericMethodTests` passed.
- Reproducer:

  ```java
  // library: static List<Object> wrap(Supplier<? extends Object> s)
  // PolyNull locations: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //                     Return() at [TYPE_ARGUMENT 0]
  <T> void two(T t, List<@Nullable Object> l) {}

  void test(Object n) {
    // current: incompatible types: List<Object> cannot be converted to List<@Nullable Object>
    // expected: no diagnostic
    two("", wrap(() -> n));
  }
  ```

- Proposed solution: F30 lets such a call add its variable to the enclosing inference, as a nested generic call does. If F30 is deferred, this finding is deferred with it.
- Retest: With the `wrap` model, `two("", wrap(() -> n))`, `List<@Nullable Object> x = lid(wrap(() -> n))` for `<T extends @Nullable Object> List<T> lid(List<T> t)`, the same with `lid(lid(wrap(() -> n)))`, and `B<@Nullable Object> x = new B<>(wrap(() -> n))` give no diagnostic.

### F38 minor: A nullable `orElseGet` result used as the condition of `field = o.orElseGet(s) ? "a" : "b"` is reported as a conflict with the type of `field` instead of as an unboxing (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3656` · Confidence: high

- Problem: The condition never flows to the target of the conditional expression, so the message points at the wrong cause.
- Evidence:
  - fact: Base: "unboxing of a @Nullable expression 'o.orElseGet(s)'". Head: "inference failure: polymorphic nullness constrained to both @NonNull and @Nullable" when the field is `@NonNull` or a primitive `boolean`. With a `@Nullable` field, the head still reports the unboxing.
  - fact: `getDirectCallContextForInference` (`GenericsChecks.java:3444-3454`) returns the target of the conditional expression without checking which of its three operands the call is.
- Reproducer:

  ```java
  String field = "";

  void test(Optional<Boolean> o, Supplier<@Nullable Boolean> s) {
    // current:  inference failure: polymorphic nullness constrained to both @NonNull and @Nullable
    // expected (and base): unboxing of a @Nullable expression 'o.orElseGet(s)'
    field = o.orElseGet(s) ? "a" : "b";
  }
  ```

- Proposed solution: F30 gives the condition of a conditional expression no target. If F30 is deferred, this finding is deferred with it.
- Retest: With a nullable supplier, `field = o.orElseGet(s) ? "a" : "b"` for a `@NonNull` field and `flag = o.orElseGet(s) ? true : false` for a `boolean` field report the unboxing.

## Findings without a class

### F1 major: After `map.computeIfAbsent(k, u -> null)`, `map.get(k)` is still treated as non-null, so NullAway misses a certain NPE (correctness, change-reach)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1241-1254` · Confidence: high

- Problem: The new model accepts a lambda or method reference that returns null, but the dataflow rule for the same method assumes that such a function cannot return null.
- Evidence:
  - fact: Base, compiled with `JSpecifyJavacConfig.withJSpecifyModeArgs` and `OnlyNullMarked=true`: the lambda is reported with "returning @Nullable expression from method with @NonNull return type", and `Test::nullableMapping` with "referenced method returns @Nullable, but functional interface method java.util.function.Function.apply(String) returns @NonNull". Head: neither program has a diagnostic.
  - fact: `AccessPathNullnessPropagation.java:1190`: "TODO: For now, Function<K, V> implies a @NonNull V." The branch sets the access path of `get` to `NONNULL` unless the javac type of the function argument has a `@Nullable` second type argument.
  - fact: With an argument of declared type `Function<String, @Nullable String>`, the head does report `m.get("k")`.
  - inference: The javac type of the lambda or method reference is `Function<String, String>`, which has no annotation to find.
- Reproducer:

  ```java
  static @Nullable String nullableMapping(String s) { return null; }

  void lambda(Map<String, String> m) {
    m.computeIfAbsent("k", u -> null); // base: reported here
    // current: no diagnostic; expected: dereferenced expression 'm.get("k")' is @Nullable
    m.get("k").hashCode();
  }

  void methodReference(Map<String, String> m) {
    m.computeIfAbsent("k", Test::nullableMapping); // base: reported here
    // current: no diagnostic; expected: dereferenced expression 'm.get("k")' is @Nullable
    m.get("k").hashCode();
  }
  ```

- Proposed solution: The `computeIfAbsent` branch of the dataflow update should take the nullness of the map entry from the resolved nullness of the call's result, since the call returns the value the map then holds, or null. Where no PolyNull model applies, such as outside JSpecify mode, the current rule stays.
- Retest: In JSpecify mode with the JDK models on, `m.get("k").hashCode()` is reported after `m.computeIfAbsent("k", u -> null)` and after `m.computeIfAbsent("k", Test::nullableMapping)`, and is not reported after `m.computeIfAbsent("k", u -> "a")`.

### F2 major: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, `optional.orElseGet(nullableSupplier)` is now treated as non-null, so NullAway no longer reports the dereference or the assignment to a `@NonNull` field (result-fidelity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1527-1530` · Confidence: high

- Problem: `JSpecifyJDKModels` alone enables the models, but both built-in ones place their input on a wildcard bound, which the solver ignores unless `HandleWildcardGenerics` is on. That option is off by default outside `JSpecifyExperimental`.
- Evidence:
  - fact: Run with `JSpecifyMode=true`, `JSpecifyJDKModels=true`, and `OnlyNullMarked=true`, without `JSpecifyExperimental`. Base: "dereferenced expression 'o.orElseGet(s)' is @Nullable" and "assigning @Nullable expression to @NonNull field". Head: neither.
  - fact: Same run: `nullableField = o.orElseGet(() -> null)` is accepted at the base and gives "returning @Nullable expression from method with @NonNull return type" at the head.
  - fact: `m.computeIfAbsent("a", f).hashCode()` with a `Function<String, @Nullable String>` over a `Map<String, @Nullable String>` is reported at the base and silent at the head, both in that configuration and with `JSpecifyExperimental=true` and `HandleWildcardGenerics=false`.
  - fact: `ErrorProneCLIFlagsConfig.java:312-313` defaults `HandleWildcardGenerics` to `JSpecifyExperimental`. Every test that uses `withJSpecifyModeArgs` sets `JSpecifyExperimental=true`.
  - inference: With no constraint on the shared variable, `PolyNullInference.resolveContext` falls back to `NONNULL`.
- Reproducer:

  ```java
  // -XepOpt:NullAway:JSpecifyMode=true -XepOpt:NullAway:JSpecifyJDKModels=true
  void test(Optional<String> o, Supplier<@Nullable String> s) {
    // current: no diagnostic; expected (and base): dereferenced expression is @Nullable
    o.orElseGet(s).hashCode();
  }
  ```

- Proposed solution: A PolyNull model should take effect only where inference can read its input locations; otherwise the result nullness from before this change should stay. Loading the models only when `handleWildcardGenerics()` is true gives the base results for all the calls above, but it also turns off models without a wildcard location, such as `PolyNullMethods.first`. Making the constraints for modeled wildcard bounds independent of the option avoids that.
- Retest: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` unset, `o.orElseGet(nullableSupplier).hashCode()` and `field = o.orElseGet(nullableSupplier)` are reported, `m.computeIfAbsent("a", nullableFunction).hashCode()` over a `Map<String, @Nullable String>` is reported, and `nullableField = o.orElseGet(() -> null)` is not.

### F4 major: On a receiver with a wildcard type argument, such as `Map<String, ? extends String>`, the resolved PolyNull nullness is dropped from the result, and `computeIfAbsent(k, u -> null).hashCode()` is no longer reported (tests)

`nullaway/src/main/java/com/uber/nullaway/librarymodel/NestedTypePathUpdater.java:105-110` · Confidence: high

- Problem: `Optional<? extends String>.orElseGet` misses the same error. For `Map<String, ? super String>` the opposite happens: a result that cannot be null is reported as nullable. No test calls a modeled method on such a receiver.
- Evidence:
  - fact: Compiled with `JSpecifyJavacConfig.withJSpecifyModeArgs` and `OnlyNullMarked=true`. Base: `nonNullBound.computeIfAbsent("k", k -> null).hashCode()` gives "returning @Nullable expression from method with @NonNull return type", and `optional.orElseGet(() -> null).hashCode()` on an `Optional<? extends String>` gives "dereferenced expression 'o.orElseGet(() -> null)' is @Nullable". Head: both are silent.
  - fact: Head and base: `computeIfAbsent("k", k -> "a").hashCode()` on a `Map<String, ? super String>`, and a lambda that only throws on a `Map<String, ? extends @Nullable String>`, are both reported as a dereference of a `@Nullable` expression.
  - fact: `NestedTypePathUpdater.java:109` returns the wildcard unchanged when an annotation is added. In a trial that annotated the wildcard's upper bound there instead, all four calls gave the expected result, and the existing PolyNull, library-model, and JSpecify generics tests passed.
- Reproducer:

  ```java
  void test(Map<String, ? extends String> nonNullBound, Map<String, ? super String> nullableBound) {
    // current: no diagnostic; expected: dereferenced expression ... is @Nullable
    nonNullBound.computeIfAbsent("k", k -> null).hashCode();
    // current: dereferenced expression ... is @Nullable; expected: no diagnostic
    nullableBound.computeIfAbsent("k", k -> "a").hashCode();
  }
  ```

- Proposed solution: Apply the resolved qualifier where the nullness of a wildcard-typed result is read, which is its upper bound, and add tests with wildcard receivers.
- Retest: Tests exist in which `computeIfAbsent("k", k -> null).hashCode()` on a `Map<String, ? extends String>` and `orElseGet(() -> null).hashCode()` on an `Optional<? extends String>` are reported, while `computeIfAbsent("k", k -> "a").hashCode()` on a `Map<String, ? super String>` and a lambda that only throws on a `Map<String, ? extends @Nullable String>` are not.

### F5 major: An inherited PolyNull model overrides the annotations of an overriding method in `@NullMarked` source, which hides a null dereference in the override (correctness, least-surprise)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1924-1931` · Confidence: high

- Problem: A user's own `Map` subclass that overrides `computeIfAbsent` is checked against the JDK model and not against its declared signature.
- Evidence:
  - fact: Compiled with `JSpecifyJavacConfig.withJSpecifyModeArgs` and `OnlyNullMarked=true`. Base: the `Strict` call gives "returning @Nullable expression from method with @NonNull return type", passing it a `Function<String, @Nullable String>` gives "incompatible types", and the `Lenient` call has no diagnostic. Head: both `Strict` calls are silent, and the `Lenient` call gives "dereferenced expression 'm.computeIfAbsent("k", u -> null)' is @Nullable".
  - fact: `LibraryModelsHandler.java:1927` passes `/* allowInheritedModelLookup= */ true` unconditionally.
  - fact: The comment in `onOverrideMayBeNullExpr` states the policy for return models: "the overriding method carries its own annotations, and an inherited model must not override them (issue #445)." The `polyNullLocations()` Javadoc announces precedence over fixed library models on overriding methods and does not mention annotations in their source.
- Reproducer:

  ```java
  static class Lenient extends HashMap<String, String> {
    @Override public String computeIfAbsent(
        String k, Function<? super String, ? extends @Nullable String> f) { return ""; }
  }
  static class Strict extends HashMap<String, String> {
    @Override public String computeIfAbsent(
        String k, Function<? super String, ? extends String> f) {
      String s = f.apply(k);
      s.hashCode(); // NullPointerException for the call below
      return s;
    }
  }
  void test(Lenient m, Strict n) {
    // current: dereferenced expression is @Nullable; expected (and base): no diagnostic
    m.computeIfAbsent("k", u -> null).hashCode();
    // current: no diagnostic; expected (and base): returning @Nullable expression ...
    n.computeIfAbsent("k", u -> null);
  }
  ```

- Proposed solution: Decide whether a method inherits a PolyNull model by whether its own declaration carries nullness annotations. A method declared in the user's `@NullMarked` code keeps its declared signature. A JDK override such as `HashMap.computeIfAbsent`, whose nullness comes only from models, keeps the inherited model.
- Retest: With the two overrides of the reproducer, the `Lenient` call has no diagnostic, and the `Strict` call is reported both for the lambda and for a `Function<String, @Nullable String>` argument. `PolyNullLibraryModelsTests.mapComputeIfAbsentModelAppliesToOverride` still passes.

### F6 major: A nullable value at a PolyNull location typed by a method type variable with a non-null bound fails inference, so the call is reported and never gets a `@Nullable` result (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1630-1645` · Confidence: high

- Problem: The arguments are first constrained against the signature without PolyNull. That forces `T` itself to be `@Nullable`, which its bound forbids. The same model on a non-generic method works.
- Evidence:
  - fact: Run at the head with the existing `PolyNullOverrides.Base` model: the reproducer gives "inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull" and "returning @Nullable expression from method with @NonNull return type". The non-generic `b.top("a", "b", "c", () -> null)` is accepted.
  - fact: A model `<T> @PolyNull T orGet(T fixed, Supplier<? extends @PolyNull T> s)` added to the test provider fails in the same way for `orGet("a", () -> null)`.
  - fact: `generateArgumentConstraintsForCall` runs with `methodType`, and only then with `polyNullContext.inferenceMethodType()`. `TestLibraryModels` gives the type variables of the `PolyNullMethods` generic methods nullable upper bounds, so their tests do not reach this.
- Reproducer:

  ```java
  // PolyNullOverrides.Base, already modeled:
  //   <T> @PolyNull Object generic(Supplier<? extends @PolyNull T> nested, @PolyNull Object linked)
  void test(PolyNullOverrides.Base b) {
    // current: "inference failure: type variable T is constrained to be @Nullable, ..."
    // expected: no diagnostic; the result is @Nullable
    b.generic(() -> null, "x");
  }
  ```

- Proposed solution: At a modeled location, an argument should constrain the nullness of the PolyNull variable and not that of the type variable it replaces. The pass over the signature without PolyNull should contribute only the nullness nested inside such a location and the constraints of the other locations; skipping that pass altogether would lose the nested constraints on `T`. F34 asks for the same rule on the result constraint above it.
- Retest: `b.generic(() -> null, "x")` has no diagnostic, and dereferencing its result reports a nullable dereference. A modeled `<T> @PolyNull T orGet(T fixed, Supplier<? extends @PolyNull T> s)` accepts `orGet("a", () -> null)` with a `@Nullable` result.

### F13 minor: When generic inference fails, the call's return loses the nullness of the receiver's inferred type argument (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3266-3270` · Confidence: high

- Problem: It affects a generic method that returns a class type variable, called on a receiver whose own type argument is inferred. The nullable dereference appears only after the first error is fixed.
- Evidence:
  - fact: Run at both revisions: the base reports "dereferenced expression 'Foo.mk(n).gen(n)' is @Nullable" beside the inference failure and the argument error, and the head reports only the latter two. A method `<U> T sup(Supplier<U> s)` called as `Foo.mk(n).sup(() -> n)` changes in the same way.
  - fact: At the base, `getGenericReturnNullnessAtInvocation` fell through to the enclosing type's view of the return when the substituted type was not nullable. The head reads only the method type computed here, which on failure is javac's type at the call site.
- Reproducer:

  ```java
  static class Foo<T extends @Nullable Object> {
    T v;
    Foo(T v) { this.v = v; }
    <U> T gen(U u) { return v; }
    static <Q extends @Nullable Object> Foo<Q> mk(Q q) { return new Foo<>(q); }
  }
  void test(@Nullable String n) {
    // current: no dereference diagnostic; expected (and base): dereferenced expression is @Nullable
    Foo.mk(n).gen(n).hashCode();
  }
  ```

- Proposed solution: On failure, the returned method type should keep the nullness that the receiver's type arguments give to the return.
- Retest: `Foo.mk(n).gen(n).hashCode()` reports the nullable dereference beside the argument error, and so does `Foo.mk(n).sup(() -> n).hashCode()` for `<U> T sup(Supplier<U> s)`.

### F14 minor: No test checks that a nested PolyNull location still rejects a null argument, as in `optional.orElseGet(null)` (tests)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:184-189` · Confidence: high

- Problem: If the empty-path condition were lost, passing null as the supplier or mapping function would go unreported.
- Evidence:
  - fact: With `&& location.typePath().isEmpty()` removed, `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `LibraryModelsHandlerTest` pass, and the reproducer gives no diagnostic. It passes at the reviewed head.
- Reproducer:

  ```java
  void test(Optional<String> optional, Map<String, String> map) {
    // BUG: Diagnostic contains: passing @Nullable parameter 'null'
    optional.orElseGet(null);
    // BUG: Diagnostic contains: passing @Nullable parameter 'null'
    map.computeIfAbsent("k", null);
  }
  ```

- Retest: A test passes `null` for a parameter that only a nested PolyNull location models, expects "passing @Nullable parameter", and fails when this condition ignores the type path.

### F15 minor: No test fails when generic inference ignores PolyNull models, because no test nests a PolyNull call in another generic call (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1603-1616` · Confidence: high

- Problem: A standalone call falls back to separate inference and gets the same answer, so a regression in the joint path would give users a false error unnoticed.
- Evidence:
  - fact: With the condition at line 1603 made false, `PolyNullLibraryModelsTests`, `JSpecifyLibraryModelsTests`, and `LibraryModelsHandlerTest` pass. The second call of the reproducer then gives "passing @Nullable parameter '...genericFirst(n, () -> x)' where @NonNull is required".
  - fact: The reproducer passes at the reviewed head.
- Reproducer:

  ```java
  static <V extends @Nullable Object> V id(V v) { return v; }

  void test(String nonNull, @Nullable String nullable) {
    id(PolyNullMethods.genericFirst(nonNull, () -> nonNull)).hashCode();
    // BUG: Diagnostic contains: dereferenced expression
    id(PolyNullMethods.genericFirst(nonNull, () -> nullable)).hashCode();
  }
  ```

- Retest: A test passes a generic PolyNull call as an argument to another generic method, and it fails when `generateConstraintsForCall` creates no PolyNull context.

### F16 minor: No test covers a PolyNull call in a `return`, in a conditional expression, or in parentheses (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3649-3654` · Confidence: high

- Problem: The Javadoc names method returns and conditional expressions as targets that constrain the result. Only assignments and variable initializers are tested.
- Evidence:
  - fact: With the `ReturnTree` and `ConditionalExpressionTree` operands removed, the existing tests pass; so they do with the loop over parentheses disabled.
  - fact: With the model in the reproducer, the three cases are accepted at the reviewed head. The first two are reported with the operands removed, and the third with the loop disabled.
- Reproducer:

  ```java
  // library: static List<Object> wrap(Supplier<? extends Object> s)
  // PolyNull locations: Parameter(0) at [TYPE_ARGUMENT 0, WILDCARD_BOUND 0],
  //                     Return() at [TYPE_ARGUMENT 0]
  List<@Nullable Object> field = new ArrayList<>();

  List<@Nullable Object> returned(Object n) {
    return PolyNullMethods.wrap(() -> n); // no diagnostic
  }

  void assigned(Object n, boolean b) {
    field = b ? PolyNullMethods.wrap(() -> n) : new ArrayList<@Nullable Object>(); // no diagnostic
    field = (PolyNullMethods.wrap(() -> n)); // no diagnostic
  }
  ```

- Proposed solution: A library method whose result has the PolyNull location inside a type argument makes the result constraint visible as an accepted or a rejected call. A test that expects the text "polymorphic nullness" would instead fix the message that F12 asks to change.
- Retest: Tests cover a PolyNull call as a returned expression, as a conditional operand, and in parentheses, and each fails when its form no longer constrains the result.

### F18 minor: The `polyNullLocations()` contract does not say that three kinds of model abort the compilation with `IllegalArgumentException` (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:155-163` · Confidence: high

- Problem: A model author can read "can be represented but are not yet supported" as "ignored", and expects models from two providers to merge, as `nestedAnnotationsForMethods()` models do.
- Evidence:
  - fact: `LibraryModelsHandler.java:1532-1549` throws for a receiver location, for a second provider of the same method ("Multiple PolyNull library model providers for"), and for a method with only top-level locations. The Javadoc says that the last one "must" not occur, but not what happens; it does not mention the second.
  - fact: The `shouldSkipModel(method)` check comes after all three, so a method the user excluded from library models throws as well.
  - inference: The built-in models own `Optional.orElseGet` and `Map.computeIfAbsent`, so a provider that adds a PolyNull model for either hits the second case.
- Proposed solution: Name the exception and the three rejected cases beside each rule: a receiver location, a method for which another provider, including the built-in models, already gives PolyNull locations, and a method with only top-level locations.
- Retest: The Javadoc of `polyNullLocations()` lets a reader tell, without the handler code, what happens to a receiver location, to a second provider for the same method, and to a model with only top-level locations.

### F19 minor: The `polyNullLocations()` Javadoc defines "linked, polymorphic nullness" with no example of a method and its locations (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:142-149` · Confidence: high

- Problem: A model author has to work out from the prose which locations to list for one method and how a type path reaches the `T` in `? extends T`.
- Evidence:
  - fact: Neither the Javadoc of `polyNullLocations()` nor that of `PolyNullLocation` has an example.
  - fact: The built-in model for `Optional.orElseGet` at `LibraryModelsHandler.java:1229-1240` lists `Parameter(0)` with the path `TYPE_ARGUMENT 0, WILDCARD_BOUND 0`, and `Return()` with an empty path.
- Proposed solution: Show `Optional.orElseGet(Supplier<? extends T>)`: the two locations of its model, and that `orElseGet(() -> null)` returns `@Nullable` while `orElseGet(() -> "x")` returns non-null.
- Retest: The Javadoc shows one method, its list of locations, and the result for a nullable and a non-null argument.

### F20 minor: The Javadoc of `inferPolyNullnessSeparately` does not say when it returns `null` or that it reports the failure itself (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3565-3573` · Confidence: high

- Problem: The caller drops the whole model on `null`, and a maintainer has to read the body to learn that `null` stands for two outcomes, one of them already reported to the user.
- Evidence:
  - fact: `GenericsChecks.java:3592-3594` returns `null` when the model has no parameter location, and `GenericsChecks.java:3616-3618` reports a diagnostic and returns `null` when the constraints conflict.
- Proposed solution: Add a `@return` that names both cases, and say that a conflict is reported on the invocation.
- Retest: The Javadoc states every condition for a `null` result and the diagnostic.

### F21 minor: `PolyNullLocation.Receiver` is a public model position, but NullAway rejects every model that uses it (intent-scope)

`nullaway/src/main/java/com/uber/nullaway/LibraryModels.java:378-382` · Confidence: high

- Problem: A provider that uses it compiles and then fails when NullAway loads the models.
- Evidence:
  - fact: `LibraryModelsHandler.java:1532-1535` and `CompositeHandler.java:391-394` throw `IllegalArgumentException` for any `Receiver` location, and no other main code handles one.
  - fact: `LibraryModels.java:155`: "Receiver locations can be represented but are not yet supported by inference."
- Proposed solution: Leave `Receiver` out until inference supports receivers, together with the two rejection branches, their tests, and the Javadoc sentence.
- Retest: No public position type exists for which every model is rejected: either `Receiver` is gone, or a receiver model is inferred.

### F22 minor: "Method-type overlay" is a coined term that four `PolyNullInference` comments use without defining it (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:30-31` · Confidence: high

- Problem: A reader cannot tell whether it is a separate structure on top of the method type or a method type itself.
- Evidence:
  - fact: The word is used at `PolyNullInference.java:30`, `:36`, `:41`, and `:104`.
  - fact: `createContext` builds an ordinary `Type.MethodType` in which the type at each modeled location is replaced by the inference variable.
- Proposed solution: Name the operation, for example at line 30: "The PolyNull inference variable for one call, and the method type with that variable substituted at each modeled location." Lines 36, 41, and 104 can then say "method type".
- Retest: No comment in `PolyNullInference` calls the substituted method type an overlay.

### F23 minor: No commit message says that `Optional.orElseGet` and `Map.computeIfAbsent` now get different diagnostics (change-description)

no line · Confidence: medium

- Problem: The squash commit takes its body from the description, and a user who upgrades with the JSpecify JDK models enabled sees both methods behave differently.
- Evidence:
  - fact: The messages between the base and the head name neither method; the closest is "handle orElse" (2192666). The one message with a description of behavior, 15142db, covers only which model wins on an override.
  - fact: `map.computeIfAbsent("k", k -> "v").hashCode()` on a `Map<String, @Nullable String>` is reported at the base ("dereferenced expression ... is @Nullable") and not at the head.
  - fact: `map.computeIfAbsent("k", k -> null)` on a `Map<String, String>` with the result unused is reported at the base ("returning @Nullable expression from method with @NonNull return type") and not at the head.
- Proposed solution: Write the description around the effect: the nullness of the result of the two methods follows what the supplier or function can return, a lambda that returns `null` is no longer an error by itself, and custom models can declare the same link through `LibraryModels.polyNullLocations()`. Name the options it needs.
- Retest: The description names both JDK methods, what changes for each, the options it needs, and the new `polyNullLocations()` extension point.

### F24 minor: `CombinedLibraryModels` filters fixed models against PolyNull locations, and `OptimizedLibraryModels` filters them again at every lookup (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/LibraryModelsHandler.java:1581-1596` · Confidence: high

- Problem: The lookup filter covers exact and inherited PolyNull locations, so the filter at construction never changes a result. A later change to the precedence rule has to be made in both places.
- Evidence:
  - fact: The filter at construction is this loop and the helpers `removePolyNullParameterModels` and `removePolyNullReturnModels`. The filter at lookup is `parameterModelsWithoutPolyNull`, `hasPolyNullReturn`, and `OptimizedLibraryModels.nestedAnnotationsForMethods`.
  - fact: With the filter at construction disabled, `./gradlew --offline :nullaway:test --tests '*PolyNull*' --tests '*LibraryModel*' --tests 'com.uber.nullaway.jspecify.*Generic*'` passes.
- Proposed solution: Keep the filter at lookup and build these fields as before the change.
- Retest: Fixed models are filtered against PolyNull locations in one place, and the override cases of `PolyNullLibraryModelsTests` still pass.

### F25 minor: `CompositeHandler` repeats, on every lookup, the PolyNull model checks that `CombinedLibraryModels` already made at load time (simplicity)

`nullaway/src/main/java/com/uber/nullaway/handlers/CompositeHandler.java:391-407` · Confidence: high

- Problem: No production handler can reach the second copy with an invalid model.
- Evidence:
  - fact: `LibraryModelsHandler.java:1532-1535` and `:1546-1549` make the same receiver and nested-location checks with the same message text.
  - fact: `LibraryModelsHandler` is the only handler in `nullaway/src/main` that provides PolyNull locations; the other callers are mocks in `LibraryModelsHandlerTest`.
- Proposed solution: Remove the two content checks from `CompositeHandler` with the mock tests that cover them. The check for two handlers that model the same method can stay, since only the composite sees that.
- Retest: The receiver and nested-location rules are checked in one place, and an invalid library model is still rejected when it is loaded.

### F26 nit: `createInferenceVariable` takes a `group` number that is always 0 (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/PolyNullInference.java:185-193` · Confidence: high

- Problem: The parameter suggests that a method can have several independent PolyNull groups, which `PolyNullLocation` cannot express.
- Evidence:
  - fact: The only call is `createInferenceVariable(methodSymbol, 0, nullableAnnotationType, state)` at `PolyNullInference.java:115`.
- Proposed solution: Drop the parameter and name the variable `$PolyNull`.
- Retest: `createInferenceVariable` has no parameter for which every caller passes the same constant.

### F27 nit: The loop in `rejectsTopLevelOnlyPolyNullModelsPerMethod` does not say which set of locations failed (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:101-105` · Confidence: high

- Evidence:
  - fact: The loop runs `assertThrows` and two `assertThat` checks for three sets of locations, with no message that names the set.
  - inference: If only the return-only set were accepted, the failure would say that `IllegalArgumentException` was expected and nothing was thrown, which fits any of the three.
- Proposed solution: Put the set in the failure message, or make each set a test that calls one shared helper.
- Retest: When one of the three sets is accepted, the failure report names that set.

### F28 nit: `polyNullLocationPositionsRepresentReceiverParameterAndReturn` mostly asserts that a record returns what the test passed to it (tests)

`nullaway/src/test/java/com/uber/nullaway/handlers/LibraryModelsHandlerTest.java:60-70` · Confidence: high

- Problem: Only the last assertion, which rejects index -1, tests code this change wrote, and the test's name does not mention it.
- Evidence:
  - fact: The first three assertions build a `PolyNullLocation` and compare `position()` or `typePath()` with the constructor argument.
  - fact: The only hand-written code in those records is the `index < 0` check in `Parameter`.
- Proposed solution: Keep the `assertThrows` line in a test named for it, such as `rejectsNegativeParameterIndex`, and drop the rest.
- Retest: The negative index is rejected in a test named for that rule, and no assertion only reads back a constructor argument.
