# Review ledger: Check method references consistently across target contexts

https://github.com/uber/NullAway · revision 158d0ff2e717c5866808d123e1b6851a9e16d2cc

Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 498 lines, scanned only: 0, shards/unread.md), performance (single, profile medium; not read: 0 of 498 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 51 of 2341 lines (2%), scanned only: 0, shards/unread.md; not in the read-gap pass; coverage and mutation reports name the changed lines no test checks; checklist record incomplete: test-authoring is not available in the session), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 498 lines, scanned only: 0, shards/unread.md; telemetry-authoring checklist not run: the skill is not available in the session), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), result-fidelity (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 498 lines, scanned only: 0, shards/unread.md), measurements (212 of 212 changed lines and 139 of 146 branches covered in :nullaway; 89 of 92 mutants killed; :nullaway:test, :jdk-recent-unit-tests:test and :nullaway:buildWithNullAway pass), family-sweep (FAM1 (root cause F1) and FAM2 (root cause F4) swept in one sweep, since they share sites); skipped: problem-fit (no claimed speed, memory, capacity, or usability benefit and no feature request), concurrency-lifecycle (no threads, locks, or shared mutable state across threads), security (no trust boundary, secret, or dependency changed), reliability (no timeout, retry, limit, or replaced mechanism), formats (no hand-written format changed), helm-charts (no chart changed), agent-instructions (no instructions or decision record changed); failed: none
Not checked: The test suites for other JDK and Error Prone versions were not run, so the claim of 158d0ff2 that the oldest supported Error Prone now passes is unchecked; The changed tests and the wording of the changed messages were reviewed without the usual test-design and error-message checklists, which were not available

## Class C1: Recovered target types are treated as requirements even where their nested nullability is unspecified

Root cause: Target recovery returns only a type, so the checks cannot tell a declared nested nullability from one that unmarked code leaves unspecified or that javac inferred from the checked expression itself. F1 carries the fix.

### F1 major: Method references and switch results passed or assigned to unmarked code are now rejected for nested nullability that this code leaves unspecified (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3159-3174` · Confidence: high

- Problem: It happens when the called method or constructor, or the assigned field, is unmarked. Calls from marked code into unmarked libraries that compiled cleanly now fail, and the user cannot fix the library's signature. The equivalent lambda or direct argument is still accepted.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base (26e047d6) reports nothing, the head (158d0ff2) reports every line under the second comment. The same new errors appear for unmarked varargs and generic methods, for a method reference in a conditional or switch argument, and for a switch passed to an unmarked constructor or assigned to an unmarked field.
  - fact: Running the reproducer on the commits of the range: the errors for method references start at e8cf3687, the one for the switch result at c3e0bb09.
  - fact: NullAway.java:2577-2579 calls `compareGenericTypeParameterNullabilityForCall` under the comment `perform generics checks for calls to annotated methods in JSpecify mode`, and NullAway.java:608-611 returns before the generics check when the assigned symbol is unannotated. At the base the check of method references ran only there.
  - fact: `inferAndCheckMethodReferenceNullability` (GenericsChecks.java:3161-3174) tests only whether the functional interface method is unmarked. `getTargetTypeFromParentContext` (GenericsChecks.java:2938-2952) returns the parameter type of any called method.
  - fact: A conditional over plain values, `Lib.takeList(b ? nullableElements() : nullableElements())`, is reported at the base as well.
  - fact: A generic call as the result fails in another place: for `switchOfGenericCall` the head reports `incompatible types: List<@Nullable String> cannot be converted to List<String>` on the argument of `copy`, because `checkConditionalOrSwitchResults` passes the target to `getTypeForRhsOfAssignment` (GenericsChecks.java:2776-2778) as the assignment context for inference. The same happens for `Lib.takeSup(() -> b ? copy(nullableElements()) : copy(nullableElements()))` and for a diamond call in a switch passed to unmarked code; the base accepts all of them.
  - fact: For an unmarked `takeFn(Fn<List<@Nullable String>, List<String>>)`, `Lib.takeFn(Test::copy)` is a new parameter mismatch, and with `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true` a new `inference failure: type variable T constrained to be both @NonNull and @Nullable`.
  - fact: `TargetTypeAndAssignmentKind` (GenericsChecks.java:2862) carries only the type and whether the target is a local variable.
  - fact: In an experiment that treated the target as unspecified for an unmarked method, constructor, field, array element of such a field, or functional interface method, through enclosing conditionals, switches, and lambdas, the comparisons were skipped and inference got no target. The reproducer and the retest inputs then report nothing, the same code against marked declarations is still reported, and `./gradlew :nullaway:test` passes. The experiment did not cover type arguments inferred from the checked expression (F3).
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Sup<T extends @Nullable Object> { T get(); }
    @NullUnmarked static class Lib {
      Lib(Sup<List<String>> s) {}
      static void takeList(List<String> l) {}
      static void takeSup(Sup<List<String>> s) {}
      static @Nullable Sup<List<String>> field;
    }
    static List<@Nullable String> nullableElements() { throw new RuntimeException(); }
    static <T extends @Nullable Object> List<T> copy(List<T> l) { return l; }

    void direct() { Lib.takeList(nullableElements()); }          // no error, before and after
    void lambda() { Lib.takeSup(() -> nullableElements()); }     // no error, before and after

    // Each line below: no error before the change (expected), an error after it.
    void reference() { Lib.takeSup(Test::nullableElements); }
    void constructor() { new Lib(Test::nullableElements); }
    void assignReference() { Lib.field = Test::nullableElements; }
    void switchResult(int i) { Lib.takeList(switch (i) { default -> nullableElements(); }); }
    void switchOfGenericCall(int i) { Lib.takeList(switch (i) { default -> copy(nullableElements()); }); }
  }
  ```

- Proposed solution: The decision that goes wrong is treating every recovered target type as a requirement on nested nullability. Let target recovery (`getTargetTypeFromParentContext` and the cached targets) also say whether the target specifies its nested nullability. It does not where the type comes from an unmarked method, constructor, field, or element of an unmarked array field, from an unmarked functional interface method, or from a type argument inferred from the expression being checked. Carry that answer through enclosing conditionals, switches, and lambdas. Where the nested nullability is unspecified, skip the nested comparison, and give inference no constraint from the target's unannotated type arguments: skipping the comparison alone leaves `switchOfGenericCall` rejected. An explicit `@Nullable` on a type argument of an unmarked declaration still constrains a method reference, as `explicitlyNullableUnmarkedMethodReferenceTargetsCheckParameterNullness` expects. A test of the called method alone would miss the assigned field and `Lib.takeSupSup(() -> Test::nullableElements)`.
  
  The property is decided in 11 places today, eight of them wrong. For this change: `getTargetTypeFromParentContext` (GenericsChecks.java:2886), `checkConditionalOrSwitchResults` (GenericsChecks.java:2762), `inferAndCheckMethodReferenceNullability` (GenericsChecks.java:3154), `matchAssignment` for an array element (NullAway.java:608, F28), and `getInferredLambdaParameterType` (GenericsChecks.java:1055, F24, which has a fix of its own). Older than this change, and able to use the same answer later: `getDirectCallContextForInference` (GenericsChecks.java:4014, F25), `checkTypeParameterNullnessForExplicitLambdaParameters` (GenericsChecks.java:3376, F26), and `passingLambdaOrMethodRefWithGenericReturnToUnmarkedCode` (GenericsChecks.java:4920, F27). Already right: `checkReturnExpression` (NullAway.java:1438), the check of a call's arguments (NullAway.java:2577), and `checkTypeParameterNullnessForMethodOverriding` (GenericsChecks.java:3354).
- Retest: The reproducer reports nothing. Neither do the neighbors `Lib.takeSup(switch (i) { default -> Test::nullableElements; })`, `Lib.takeSupSup(() -> Test::nullableElements)` for an unmarked `takeSupSup(Sup<Sup<List<String>>>)`, and `Lib.snk(Test::nonNull)` for an unmarked `snk(Snk<List<@Nullable String>>)`, a marked `interface Snk<T extends @Nullable Object> { void put(T t); }`, and `static <T> void nonNull(List<T> l)`. Neither do `Lib.takeSup(() -> b ? copy(nullableElements()) : copy(nullableElements()))`, `Lib.takeList(switch (i) { default -> switch (i) { default -> copy(copy(nullableElements())); }; })`, and `Lib.takeFn(Test::copy)` for an unmarked `takeFn(Fn<List<@Nullable String>, List<String>>)`, each with and without `WarnOnGenericInferenceFailure`. All of these fail at the reviewed head. The same calls to marked declarations still report a mismatch.

### F2 major: Conditional and switch results of a lambda are now checked against an unmarked functional interface, which the direct return and the method reference both skip (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929` · Confidence: high

- Problem: The nullness of the target's type arguments is unspecified for such an interface, so code that compiled cleanly now fails, depending only on whether the value is written behind `?:` or `switch`. Without `JSpecifyExperimental`, `java.util.function.Supplier` is such an interface.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base reports nothing; the head reports `Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>` twice for `cond` and the `Switch expression` form for `sw`, and accepts `direct` and `ref`. `java.util.function.Supplier` in place of `USrc` gives the same split. The errors start at c3e0bb09.
  - fact: NullAway.java:1434-1440 guards the direct return: "Type arguments of an unannotated method's return type are unspecified, so they are not compared". The change states the same rule for method references: "Type arguments of an unmarked functional interface method have unspecified nullness" (GenericsChecks.java:3159-3160). The test `lambdaReturnTypeArgumentsAreCheckedOnlyAgainstMarkedInterface` pins it for direct returns.
  - fact: Commit b15066de announces the check of results returned from a lambda with `Supplier` in its example. That does not make an exception for unmarked interfaces: the tests of this change run with `-XepOpt:NullAway:JSpecifyExperimental=true`, where `Supplier` is modeled as marked, and with that flag the head also reports `Supplier<List<String>> s = Test::nullableElements`.
- Reproducer:

  ```java
  @NullUnmarked interface USrc<T> { T get(); }
  static List<@Nullable String> nullableElements() { throw new RuntimeException(); }

  void test(boolean b, int k) {
    USrc<List<String>> direct = () -> nullableElements(); // no error
    USrc<List<String>> ref = Test::nullableElements;      // no error
    // Both lines below: an error after the change; expected: no error, as before it.
    USrc<List<String>> cond = () -> b ? nullableElements() : nullableElements();
    USrc<List<String>> sw = () -> switch (k) { default -> nullableElements(); };
  }
  ```

- Proposed solution: F1 carries the fix: the target recovered at this branch has to say that an unmarked interface method leaves its nested nullability unspecified. If F1 is deferred, take the check of conditional and switch results returned from a lambda out of this change with it.
- Retest: The reproducer, its block-body form `() -> { return b ? nullableElements() : nullableElements(); }`, and the lambda passed to `void take(USrc<List<String>> s)` report nothing. The same lambdas for a marked interface are still reported.
- Introduced by: c3e0bb092f7de732d01a0cf7d8cc906d02a0b830

### F3 major: Correct code is now rejected where javac inferred the target's type argument from the lambda or method reference being checked, as in `rows.map(row -> switch (k) { ... })` (compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2783` · Confidence: high

- Problem: The inferred type can lose nested `@Nullable` annotations, and the new checks compare the results with it as if the called method required it. Ordinary `Stream.map` and `Optional.map` calls that compiled cleanly in JSpecify mode now fail.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base reports nothing; the head reports `Switch expression must have type List<String> but the sub-expression has type ArrayList<@Nullable String>` for `sw`, the `Conditional expression` form for `cond`, and `referenced method returns List<@Nullable A>, but functional interface method returns List<String>` for `ref`.
  - fact: The error for `ref` starts at e8cf3687, those for `sw` and `cond` at c3e0bb09.
  - fact: The equivalent forms `rows.map(row -> { if (b) return empty(); return row; })` and `s.map(x -> box(x))` are accepted at the head.
  - fact: It is not specific to unmarked callees: with `<R extends @Nullable Object> My<R> map(Fn<? super T, ? extends R> f)` declared in the marked source, `m.map(Test::box)` and `ml.map(x -> b ? x : x)` give the same new errors.
  - fact: With `-XepOpt:NullAway:JSpecifyExperimental=true`, `sw` and `cond` are new errors too; `ref` is then already reported at the base.
  - fact: With that flag, a generic call as the result fails too: `rows.map(row -> switch (k) { default -> copy(row); })` and `rows.map(row -> b ? copy(row) : copy(row))`, with `static <T extends @Nullable Object> List<T> copy(List<T> l)`, are new errors (`Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>`), while `rows.map(row -> copy(row))` is accepted. Without the flag none of them is reported.
- Reproducer:

  ```java
  static ArrayList<@Nullable String> empty() { return new ArrayList<>(); }
  static <A> List<@Nullable A> box(A a) { return new ArrayList<>(); }

  long sw(Stream<List<@Nullable String>> rows, int k) {
    // current: Switch expression must have type List<String> ...; expected: no error
    return rows.map(row -> switch (k) { case 0 -> empty(); default -> row; }).count();
  }
  long cond(Stream<List<@Nullable String>> rows, boolean b) {
    // current: Conditional expression must have type List<String> ...; expected: no error
    return rows.map(row -> b ? empty() : row).count();
  }
  long ref(Stream<String> s) {
    // current: referenced method returns List<@Nullable A> ...; expected: no error
    return s.map(Test::box).count();
  }
  ```

- Proposed solution: F1 carries the fix: the recovered target has to say that a type argument inferred from this lambda or reference does not specify nested nullability. A check for unmarked callees alone would still reject `ml.map(x -> b ? x : x)`. If F1 is deferred, take out the checks of lambda results and of references whose target depends on such a type argument with it.
- Retest: All three methods of the reproducer, `ml.map(x -> b ? x : x)` with the marked `map` above and `My<List<@Nullable String>> ml`, and `Optional.of(list).map(x -> { return x.isEmpty() ? new ArrayList<>(x) : x; })` with `List<@Nullable String> list` compile without a NullAway error. With `JSpecifyExperimental=true`, neither does `rows.map(row -> switch (k) { default -> copy(row); })`. All of them fail at the reviewed head. `Src<List<String>> s = () -> b ? nullableElements() : nonNullElements()`, with a marked `interface Src<T extends @Nullable Object> { T get(); }`, is still reported.

### F24 major: A returned lambda with an explicit parameter type `List<@Nullable String>` is now analyzed as if the parameter were `List<String>` when its functional interface is unmarked (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2543-2552` · Confidence: high

- Problem: The return check now stores the recovered target for the lambda, and the type of its parameter is then read from that target instead of from the declaration. The interface leaves the nested nullability unspecified, so correct code in the body is rejected, although the parameter's type is written out.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base accepts both methods; the head reports `incompatible types: List<String> cannot be converted to List<@Nullable String>` on the argument of `consume` in both.
  - fact: The base already reports it for the same lambda assigned to a local or passed directly as an argument, where the target was stored before this change.
  - fact: `getInferredLambdaParameterType` (GenericsChecks.java:1055) returns the parameter type of the stored functional interface type for every lambda parameter, also an explicitly typed one.
  - fact: With that method restricted to lambdas whose `paramKind` is `IMPLICIT`, the reproducer and the local and argument forms report nothing.
- Reproducer:

  ```java
  @NullUnmarked interface USnk<T> { void put(T t); }
  interface Sup<T extends @Nullable Object> { T get(); }
  static void consume(List<@Nullable String> l) {}

  // Both: no error before the change (expected); after it
  // "incompatible types: List<String> cannot be converted to List<@Nullable String>".
  USnk<List<String>> returned() { return (List<@Nullable String> l) -> consume(l); }
  Sup<USnk<List<String>>> nested() { return () -> (List<@Nullable String> l) -> consume(l); }
  ```

- Proposed solution: In `getInferredLambdaParameterType`, use the stored functional interface type only for implicitly typed lambdas. An explicit parameter has its declared type, whatever the target specifies, so this does not depend on F1. It also fixes the assigned and the passed lambda.
- Retest: The reproducer reports nothing. Neither does `USnk<List<String>> s = (List<@Nullable String> l) -> consume(l);`, which fails at the reviewed head. `USnk<List<String>> f(boolean b) { return b ? (List<@Nullable String> l) -> consume(l) : (List<@Nullable String> l) -> consume(l); }` stays accepted.

### F28 minor: An assignment to an element of an unmarked array field is checked against nested nullability that the field leaves unspecified (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:608-615` (outside the diff) · Confidence: high

- Problem: An assignment to the field itself is exempt. For an element, the exemption finds no symbol. The change extends the false error to method references and switch results.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base reports only `value`, with `incompatible types: List<@Nullable String> cannot be converted to List<String>`. The head reports all three lines.
  - fact: A conditional, `Lib.lists[0] = b ? nullableElements() : nullableElements()`, is reported at the base as well.
  - inference: `ASTHelpers.getSymbol` returns null for an array access, so `assigned != null && codeAnnotationInfo.isSymbolUnannotated(...)` (NullAway.java:608) is false.
- Reproducer:

  ```java
  interface Sup<T extends @Nullable Object> { T get(); }
  @NullUnmarked static class Lib {
    static List<String>[] lists;
    static Sup<List<String>>[] sups;
  }
  static List<@Nullable String> nullableElements() { throw new RuntimeException(); }

  void value() { Lib.lists[0] = nullableElements(); }        // error before and after; expected: none
  void reference() { Lib.sups[0] = Test::nullableElements; } // new error; expected: none
  void switched(int k) { Lib.lists[0] = switch (k) { default -> nullableElements(); }; } // new error; expected: none
  ```

- Proposed solution: F1 carries the fix: the target of an assignment to an array element has to take its answer from the declaration of the array, and `matchAssignment` has to use the same answer for a plain value. If F1 is deferred, this finding is deferred with it.
- Retest: The reproducer reports nothing, and neither does `Lib.sups[0] = switch (k) { default -> Test::nullableElements; }`, which fails at the reviewed head. The same assignments to a marked array field are still reported.

## Class C2: The target of a conditional or switch result is found separately for each kind of expression

Root cause: The change adds a recovery shared by conditionals and switches but leaves the older helpers in use, so calls, PolyNull-modeled calls, lambdas, and conditions each decide on their own whether they have the target. F4 carries the fix.

### F4 major: A parenthesized generic call in a switch arm is inferred without the switch's target, so valid code now gets a mismatch error (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2783` · Confidence: high

- Problem: The new switch check rejects compatible code in JSpecify mode whenever a generic call or a diamond is in parentheses. The same call without them, or in a conditional arm, is accepted.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base reports nothing; the head reports `Switch expression must have type List<@Nullable String> but the sub-expression has type List<String>, which has mismatched nullability of type parameters` for `arrow`. The error starts at c3e0bb09.
  - fact: The same error appears for `yield (listOf("a"));`, for the switch as a method argument, returned from a lambda, or in a conditional arm, and for `(new G<>())`.
  - fact: `getTypeForRhsOfAssignment` tests `isCallNeedingInference(rhsTree)` without stripping parentheses, so the call goes to `getTreeType`, which asks `getDirectCallContextForInference` for the target. That method handles a `ConditionalExpressionTree` parent, through `getOutermostConditionalExpressionPath`, and has no branch for the `CaseTree` or `YieldTree` parent of a switch result.
  - fact: With `getDirectCallContextForInference` changed to take the target from `getTargetTypeFromParentContext` for every call that `getEnclosingResultExpressionPath` places inside a conditional or switch, all inputs above report nothing. `./gradlew :nullaway:test` passes with it applied together with the fixes of F7 and F11.
  - fact: Other results lose the target as well: an implicitly typed lambda (F7) and a call with a PolyNull model (F29) are rejected in a switch where the same expression without the switch, or a method reference in it, is accepted.
  - fact: In an experiment where calls, PolyNull-modeled calls, and lambdas in a conditional or switch took their target from `getTargetTypeFromParentContext`, and the climb stopped at the condition, these inputs and the reproducers of F7, F11, and F29 report nothing, and `./gradlew :nullaway:test` passes. A variant that asked `getDirectCallContextForInference` for the target of every PolyNull-modeled call overflowed the stack in 22 existing tests, where such a call is a receiver.
- Reproducer:

  ```java
  static <T extends @Nullable Object> List<T> listOf(T t) { return new ArrayList<>(); }
  void arrow(int k) {
    // current: "Switch expression must have type List<@Nullable String> but the sub-expression has type List<String>"
    // expected: no diagnostic, as without the parentheses
    List<@Nullable String> l = switch (k) { default -> (listOf("a")); };
  }
  void conditional(boolean k) {
    // no diagnostic
    List<@Nullable String> l = k ? (listOf("a")) : (listOf("a"));
  }
  ```

- Proposed solution: The target of a result is decided separately for each kind of expression, often from the immediate parent. `getTargetTypeFromParentContext`, which already climbs through conditionals and switches, should be the only place that finds it. `getDirectCallContextForInference` should take the target from it for every call that `getEnclosingResultExpressionPath` places inside a conditional or switch, together with the answer F1 adds, so that a call passed to unmarked code is not rejected again. The constraints of a PolyNull-modeled call should come from it too; it supplies no target for a receiver, which avoids the endless recursion. Stripping parentheses in `checkConditionalOrSwitchResults` alone is a stopgap: other callers of `getTreeType` would still infer such a call without a target.
  
  The target is computed in 14 places today, nine of them wrong. For a call: `getDirectCallContextForInference` (GenericsChecks.java:4014) and `addPolyNullResultConstraintsFromDirectAssignmentContext` (GenericsChecks.java:4306, F29). For a lambda, all covered by F7: `checkConditionalOrSwitchResults` (GenericsChecks.java:2762), `getTreeType` (GenericsChecks.java:803), `maybeStoreLibraryModeledPolyExpressionType` (GenericsChecks.java:213), and `runInferenceForCall` (GenericsChecks.java:1551). For a condition, F11: `getTargetTypeFromParentContext` (GenericsChecks.java:2886), `getEnclosingResultExpressionPath` (GenericsChecks.java:2981), and `getOutermostConditionalExpressionPath` (GenericsChecks.java:3039). Already right: `compareGenericTypeParameterNullabilityForCall` (GenericsChecks.java:3101), `getConditionalOrSwitchExpressionType` (GenericsChecks.java:2795), `inferConditionalExpressionType` (GenericsChecks.java:2830), `getMethodReferenceType` (GenericsChecks.java:3230), and `generateConstraintsForPseudoAssignment` (GenericsChecks.java:1832 and 1855).
- Retest: No diagnostic for a parenthesized generic call and a parenthesized diamond as an arrow body and as a `yield` value, with the switch assigned to a local, passed as an argument, and returned from a lambda, and none for the nested `switch (k) { default -> (switch (k) { default -> (listOf("a")); }); }` assigned to `List<@Nullable String>`. All of these fail at the reviewed head.
- Introduced by: c3e0bb092f7de732d01a0cf7d8cc906d02a0b830

### F7 major, pre-existing: A lambda in a conditional arm or switch result still loses the target's nested `@Nullable`, so compatible code is rejected where a direct lambda or a method reference is now accepted (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2775` · Confidence: high

- Problem: The parameter of an implicitly typed lambda in this position has javac's type without the annotations, `List<String>` instead of `List<@Nullable String>`. The lost annotation also hides a dereference of a nullable value in the body. Library calls such as `Optional.map` are affected too.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base rejects `direct`, `conditional`, and `switched`; the head accepts `direct` and still rejects the other two with `incompatible types: List<String> cannot be converted to List<@Nullable String>`. The defect is older than this change, which fixes the direct form.
  - fact: The same error remains at the head for such lambdas in assignments and method arguments, and inside another returned lambda.
  - fact: With `interface Box<T extends @Nullable Object> { T get(); }`, the head reports the dereference in `Con<Box<@Nullable String>> d() { return l -> l.get().length(); }`, but not in the same lambda returned as a conditional arm or a switch result.
  - fact: `getTreeType` (GenericsChecks.java:803-808) recovers the target of a method reference through `getMethodReferenceType`, but uses `getPolyExpressionType(tree)` for a lambda, which does not look at the enclosing conditional or switch.
  - fact: For `Optional<String> o` and `static @Nullable String nul(String s)`, `o.map(b ? x -> null : x -> null)` is reported at the base and the head with `returning @Nullable expression from method with @NonNull return type`, `o.map(b ? Test::nul : Test::nul)` only at the base, and `o.map(x -> null)` at neither.
  - fact: For `static <T extends @Nullable Object> void ap(Con<List<T>> c, T t)` and a nullable `n`, `ap(switch (k) { default -> l -> take(l); }, n)` is rejected at the base and the head; `ap(l -> take(l), n)` is accepted.
  - fact: With the target stored for every lambda result in `checkConditionalOrSwitchResults`, all the cases above give the expected result. That alone adds a false error: for `@NullUnmarked interface USnk<T> { void put(T t); }`, `USnk<List<String>> f(boolean b) { return b ? (List<@Nullable String> l) -> consume(l) : (List<@Nullable String> l) -> consume(l); }`, with `static void consume(List<@Nullable String> l)`, is accepted at the base and the head and is then rejected with `List<String> cannot be converted to List<@Nullable String>`. With the fix of F24 as well it stays accepted, and `./gradlew :nullaway:test` passes with both applied together with the fixes of F1, F4, and F11.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface Con<T extends @Nullable Object> { void accept(T t); }
    static void take(List<@Nullable String> l) {}

    Con<List<@Nullable String>> direct() { return l -> take(l); }  // fixed by this change
    Con<List<@Nullable String>> references(boolean b) { return b ? Test::take : Test::take; }  // no error
    // Both lines below: "List<String> cannot be converted to List<@Nullable String>"; expected: no error.
    Con<List<@Nullable String>> conditional(boolean b) { return b ? Test::take : l -> take(l); }
    Con<List<@Nullable String>> switched(int i) { return switch (i) { default -> l -> take(l); }; }
  }
  ```

- Proposed solution: Which lambdas get a recovered target should depend on the lambda being a result of an expression that has a target, not on its being the returned expression itself. `checkConditionalOrSwitchResults` has both the target and every result, so storing the target there with `maybeStorePolyExpressionTypeFromTarget`, before the result is checked, covers returns, assignments, and arguments alike. Apply it together with F24, since the stored type otherwise replaces the declared type of an explicit parameter. Storing it only for implicitly typed lambdas is not enough: `o.map(b ? (String x) -> null : (String x) -> null)` would stay rejected.
- Retest: With a target `Con<List<@Nullable String>>`, `l -> take(l)` as a conditional arm and as a switch result reports nothing when returned, assigned to a local, and passed as an argument, and also inside a returned lambda, `() -> switch (i) { default -> l -> take(l); }`. With `interface Box<T extends @Nullable Object> { T get(); }` and a target `Con<Box<@Nullable String>>`, `l -> l.get().length()` in the same positions reports the dereference, as it does when the lambda is returned directly. `o.map(b ? x -> null : x -> null)`, the same with `(String x) -> null`, and `ap(switch (k) { default -> l -> take(l); }, n)` report nothing. `USnk<List<String>> f(boolean b) { return b ? (List<@Nullable String> l) -> consume(l) : (List<@Nullable String> l) -> consume(l); }` stays accepted.
- Disposition: extend_scope
- Follow-up: not filed

### F11 minor: A switch or conditional used as the condition of a conditional expression is checked against the conditional's own target type (architecture, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2991-2992` · Confidence: high

- Problem: A condition's value never reaches the target, so the error is false. It needs a boxed `Boolean` condition and a `Comparable` target with another nested nullability, so it is rare.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the head reports `Switch expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean`; the base reports nothing. The error starts at c3e0bb09.
  - fact: `result = (flag ? first : second) ? result : result;` reports the matching conditional error twice, at the base as well.
  - fact: Commit d4edd1b7 tests that a `when` guard with the same types reports nothing (`boxedConditionalGuardsDoNotInheritSwitchResultTargets`). The Javadoc of `getEnclosingResultExpressionPath` promises the expression `whose result contains {@code tree}`, which a condition is not; that of `getTargetTypeFromParentContext` lists `the arms and condition of a conditional expression`.
- Reproducer:

  ```java
  void test(int k, Boolean first,
      @SuppressWarnings("NullAway") Comparable<@Nullable Boolean> result) {
    // current: "Switch expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean"
    // expected: no diagnostic
    result = switch (k) { default -> first; } ? result : result;
  }
  ```

- Proposed solution: The climb decides whether an expression supplies the parent's result. For a conditional it should stop at the condition, compared by identity after stripping parentheses, as it does for an arrow body. Remove `and condition` from the Javadoc of `getTargetTypeFromParentContext`. `getOutermostConditionalExpressionPath` climbs from a condition in the same way.
- Retest: No diagnostic for a switch and for a parenthesized conditional used as the condition, with the types of the reproducer, while a mismatched true or false expression is still reported.
- Introduced by: c3e0bb092f7de732d01a0cf7d8cc906d02a0b830

### F15 minor: The shared target recovery leaves three conditional-only helpers that repeat it; removing them passes the module's tests (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2801-2811` · Confidence: high

- Problem: `inferConditionalExpressionType`, `getTargetTypeForConditionalExpression`, and `getOutermostConditionalExpressionPath` still compute for conditionals what this method and `getEnclosingResultExpressionPath` now compute for conditionals and switches. A later fix to one path, such as which positions inherit a target, has to be made in both.
- Evidence:
  - fact: Removed the three helpers and the two `ConditionalExpressionTree` branches in `getTypeForRhsOfAssignment` and `checkTypeParameterNullnessForFunctionReturnType`, and called `getTargetTypeFromParentContext(exprParent, parentPath, state, calledFromDataflow)` in `getDirectCallContextForInference`: 92 lines fewer, and `./gradlew :nullaway:test` passes.
  - fact: `getTargetTypeFromParentContext` climbs to the outermost conditional or switch itself, so the climb before it in `getDirectCallContextForInference` is repeated.
  - fact: The two climbs already differ: `getOutermostConditionalExpressionPath` does not know switches, which is the cause of F4.
- Proposed solution: F4 moves the last caller that needs a conditional-only path, `getDirectCallContextForInference`, to the shared recovery. The helpers and the two branches can then go, with `getTreeType` resolving conditionals as it does switches. If F4 is deferred, this is deferred with it.
- Retest: One method recovers the target of a conditional and of a switch, one method finds the outermost enclosing expression, and `:nullaway:test` and `:nullaway:buildWithNullAway` pass.

### F29 minor: A call with a PolyNull library model is resolved without the switch's target, so a compatible switch result is now rejected (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4306-4311` (outside the diff) · Confidence: high

- Problem: It needs `JSpecifyExperimental` and a custom library model that links the nested nullability of the return type. The same call assigned directly, returned, or used as a conditional arm is accepted.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `JSpecifyExperimental=true`, JDK 25) with the PolyNull models of `TestLibraryModels` on the reproducer: the base reports nothing; the head reports `Switch expression must have type List<@Nullable Object> but the sub-expression has type List<Object>, which has mismatched nullability of type parameters` for `assigned`, and also for the returned switch and a `yield`.
  - fact: The method returns unless the direct parent is an `AssignmentTree`, a `VariableTree`, a `ReturnTree`, or a `ConditionalExpressionTree` (GenericsChecks.java:4306-4311).
  - fact: With `getDirectCallContextForInference` changed to find the target of a switch result, the errors remain, because this list of parents returns first.
  - fact: As a direct method argument, `takeNullable(PolyNullMethods.varargsContents(o))` is rejected at the base and the head.
- Reproducer:

  ```java
  // PolyNullMethods.varargsContents is modeled in test-library-models: the nullness of the returned
  // list's elements is linked to the varargs array.
  void direct(Object[] o) { List<@Nullable Object> l = PolyNullMethods.varargsContents(o); } // no error
  void conditional(Object[] o, boolean b) {
    List<@Nullable Object> l = b ? PolyNullMethods.varargsContents(o) : PolyNullMethods.varargsContents(o); // no error
  }
  void assigned(Object[] o, int k) {
    // current: "Switch expression must have type List<@Nullable Object> but the sub-expression has type List<Object>"
    // expected: no error, as before the change
    List<@Nullable Object> l = switch (k) { default -> PolyNullMethods.varargsContents(o); };
  }
  ```

- Proposed solution: F4 carries the fix: the constraint has to be added wherever the shared recovery finds a target for the call, instead of for a list of parents. Adding the parents of a switch result to the list would still miss the direct method argument. If F4 is deferred, this finding is deferred with it.
- Retest: No diagnostic for the reproducer, for the switch returned from a method, for `yield PolyNullMethods.varargsContents(o)`, and for the switch passed to `static void takeNullable(List<@Nullable Object> l)`. All of the switch forms fail at the reviewed head.

## Findings without a class

### F5 major: Inference through switch results doubles its work at each nesting level of generic calls that take lambdas (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1855-1869` · Confidence: high

- Problem: For a generic call whose lambda returns a switch containing another such call, the number of inference runs grows from n(n+1) at the base to 2^n at the head. Each run also rebuilds the control flow graphs of the lambdas inside it. `CLAUDE.md` (Performance) forbids repeating dataflow or inference once per nesting level.
- Evidence:
  - fact: Counted the calls of `runInferenceForCall` and the control flow graphs built, base/head: n=8 inference 72/256, graphs 91/529; n=12 inference 156/4096, graphs 179/8213; n=14 inference 210/16384. JSpecify mode, JDK 25, on the reproducer nested to depth n.
  - fact: User CPU time of the whole javac run, base/head: n=10 2.9 s/5.0 s; n=14 3.1 s/9.3 s.
  - fact: The count at n=8 is 72 at the parent of 5ad5fbdc and 256 at 5ad5fbdc, which added the recursion into every switch result (GenericsChecks.java:1855-1869).
  - fact: The same happens when the lambdas are the switch results, `sup(switch (k) { case 1 -> () -> <nested>; default -> () -> a; })`: 16 runs at the base and 256 at the head for n=8.
  - fact: Without a switch, `sup(() -> sup(() -> ...))` already takes 256 inference runs at n=8 at the base. The change brings switch results into an existing exponential path.
  - inference: The doubling comes from visiting a nested call twice per level: once for constraints, and once when `refineArgumentTypeWithDataflow` analyzes the lambda, whose transfer function infers the nested call again. `okToCacheInferenceResult` rejects the results computed during dataflow.
- Reproducer:

  ```java
  static <Q extends @Nullable Object> Q sup(Supplier<Q> f) { return f.get(); }

  void test(int k, String a) {
    // Repeat the nesting to depth n. Calls of runInferenceForCall:
    //   n = 8:  base 72,  head 256
    //   n = 12: base 156, head 4096
    //   n = 14: base 210, head 16384
    // Expected: polynomial growth in n, as at the base.
    String r = sup(() -> switch (k) {
      case 1 -> sup(() -> switch (k) {
        case 1 -> a; // nest the same call here
        default -> a;
      });
      default -> a;
    });
  }
  ```

- Proposed solution: The switch branch should not start a fresh inference of a nested call that the current run already covers. Compute the nested result once per outer run and reuse it, both while generating constraints and when dataflow asks for it. Fixing the reuse where nested lambdas are inferred covers direct lambda arguments and conditional arms too; a depth limit or a special case for switches would not.
- Retest: For the reproducer at depths 8 and 12, the number of `runInferenceForCall` runs grows polynomially with depth rather than doubling per level (256 and 4096 at the reviewed head). The same holds when the lambdas are the switch results (256 runs at depth 8 at the reviewed head, 16 at the base). A test with a timeout or a count covers this and fails at the reviewed head.
- Introduced by: 5ad5fbdc0e4251d739a352c1375cd1b33703bc24

### F6 major: No test covers a plain value with mismatched nested nullability in a conditional or switch returned from a lambda, although commit b15066de announces that new warning (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929` · Confidence: high

- Problem: The tests that return a conditional or switch from a lambda use only method references, which are checked when the reference itself is visited. If the check of plain results under a lambda target stops working, no test fails.
- Evidence:
  - fact: Commit b15066de: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type, so these also report nested nullability mismatches: `Supplier<List<String>> conditional = () -> flag ? nullableElements : nonNullElements;`"
  - fact: With `checkConditionalOrSwitchResults` changed to report nothing when the enclosing target comes from a lambda return, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes, and the three incompatible methods of the reproducer lose their diagnostics.
  - fact: Ran NullAway on the reproducer: the head reports its three incompatible methods, the base none.
- Reproducer:

  ```java
  interface Source<T extends @Nullable Object> { T get(); }
  Source<List<String>> incompatibleConditionalInLambda(boolean flag, List<@Nullable String> values) {
    // BUG: Diagnostic contains: Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>
    return () -> flag ? values : List.of();
  }
  Source<List<String>> incompatibleSwitchInLambda(int selector, List<@Nullable String> values) {
    // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
    return () -> switch (selector) { default -> values; };
  }
  Source<List<String>> incompatibleSwitchInBlockLambda(int selector, List<@Nullable String> values) {
    // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
    return () -> { return switch (selector) { default -> values; }; };
  }
  Source<List<@Nullable String>> compatibleSwitchInLambda(int selector, List<@Nullable String> values) {
    return () -> switch (selector) { default -> values; }; // no diagnostic
  }
  ```

- Proposed solution: Add the cases to `conditionalAndSwitchResultsCheckNestedNullability`, with a functional interface that is marked whatever the options.
- Retest: Tests return a conditional and a switch with an incompatible plain (not method reference) result from an expression lambda and from a block lambda, and fail when `checkConditionalOrSwitchResults` skips results whose target is a lambda's return type.

### F9 minor: No test fails if only one result of a switch expression is checked for nested nullability (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2783` · Confidence: high

- Problem: Every new switch with an incompatible plain value has a single `default` result. The loop is shared with conditionals, whose tests cover both arms, so the gap is only in how switch results reach it.
- Evidence:
  - fact: Commit b15066de: "JSpecify mode now checks each switch-expression result against the switch's target type".
  - fact: With this loop changed to check only the first result of a switch, and separately only the last, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes. The first change loses the diagnostic of `incompatibleLastResult` in the reproducer, the second that of `incompatibleFirstResult`.
  - fact: At the head both methods of the reproducer are reported.
- Reproducer:

  ```java
  void incompatibleFirstResult(int selector, List<String> values, List<@Nullable String> nullable) {
    List<String> result = switch (selector) {
      // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
      case 0 -> nullable;
      default -> values;
    };
  }
  void incompatibleLastResult(int selector, List<String> values, List<@Nullable String> nullable) {
    List<String> result = switch (selector) {
      case 0 -> values;
      // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
      default -> nullable;
    };
  }
  ```

- Proposed solution: `incompatibleTrueArm` and `incompatibleFalseArm` do the same for conditional method references.
- Retest: Tests fail when `checkConditionalOrSwitchResults` checks only the first result of a switch, and when it checks only the last.

### F10 minor: Recovering an argument's target re-infers the whole receiver chain for each link whose conditional argument contains a generic call (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2944-2950` · Confidence: high

- Problem: In a fluent chain with generic links, inference runs grow quadratically with the chain length, where they were linear at the base. The cost is small for ordinary chains: about 1 s of extra CPU time at 160 repetitions. `CLAUDE.md` (Performance) asks not to repeat inference per link of a chain, and to flag a change that reaches such a site more often.
- Evidence:
  - fact: Counted the calls of `runInferenceForCall`, base/head: n=40 120/940, n=80 240/3480, n=160 480/13360. User CPU time at n=160: 4.6 s/5.7 s.
  - fact: At n=40 the count is 120 at the parent of 907a3fdc and 940 at 907a3fdc. That commit replaced `ASTHelpers.getType(parentInvocation.getMethodSelect())` with `getInvokedMethodTypeAtCall` (GenericsChecks.java:2944-2950), which computes the receiver type.
  - fact: With `put(id(a))` in place of the conditional, both revisions take 940 runs at n=40, so direct arguments already had this cost.
  - inference: The repeated runs come from dataflow queries for `id(a)`: okToCacheInferenceResult rejects results computed during dataflow, so each query infers every generic receiver before it again.
- Reproducer:

  ```java
  static class B<X extends @Nullable Object> {
    B<X> put(X x) { return this; }
    <Y extends @Nullable Object> B<X> gen(Y y) { return this; }
  }
  static <Q extends @Nullable Object> Q id(Q q) { return q; }

  void test(boolean c, String a) {
    // Repeat .gen(a).put(c ? id(a) : a) n times. Calls of runInferenceForCall:
    //   n = 40:  base 120, head 940
    //   n = 160: base 480, head 13360
    // Expected: 3n, as at the base.
    B<@Nullable String> r = new B<@Nullable String>()
        .gen(a).put(c ? id(a) : a)
        .gen(a).put(c ? id(a) : a);
  }
  ```

- Proposed solution: Decide the receiver type of a link once per dataflow run and reuse it for the later links, instead of inferring the chain from its start for each argument.
- Retest: For the reproducer, the number of runInferenceForCall runs grows linearly with n at n=40 and n=80. It is 940 and 3480 at the reviewed head.
- Introduced by: 907a3fdc6385d3ec72ccfeefe3ba72eb4113ad44

### F12 minor: A reference to a method with a `T...` parameter reports one inference failure twice when `WarnOnGenericInferenceFailure` is on (change-reach)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:1102-1105` · Confidence: high

- Problem: The suppression of duplicates covers a parameter declared as `T` and misses a variable-arity parameter whose element type is `T`.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25, `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true`) on the reproducer: the head reports for each assignment both `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull` and `parameter xs of referenced method is @NonNull, but parameter in functional interface method ... is @Nullable`. The base reports only the second.
  - fact: At bf4451b0, the parent of 865f802e, only the inference failure is reported; 865f802e brings the second error back for variable-arity parameters.
  - fact: `isMethodTypeVariable(paramSymbol.type, ...)` requires `TypeKind.TYPEVAR`; the type of `xs` is the array `T[]`.
- Reproducer:

  ```java
  // with -XepOpt:NullAway:WarnOnGenericInferenceFailure=true
  interface Fn<A extends @Nullable Object> { void apply(A a); }
  interface Fn2<A extends @Nullable Object, B extends @Nullable Object> { void apply(A a, B b); }
  static <T> void nonNullElements(T... xs) {}
  static <T> void withPrefix(String s, T... xs) {}
  void test() {
    // current: an inference failure and "parameter xs of referenced method is @NonNull"
    // expected: only the inference failure
    Fn<@Nullable String> f = Test::nonNullElements;
    Fn2<String, @Nullable String> f2 = Test::withPrefix; // the same
  }
  ```

- Proposed solution: The check should test the type the argument is compared with: the element type where a functional interface parameter is passed as an individual variable-arity argument, and the declared type otherwise. The only message for the first assignment is then `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`.
- Retest: Exactly one diagnostic for each assignment of the reproducer. For `<T> void m(T x, String s)` with two `@Nullable` functional interface parameters, the error for the unrelated `s` is still reported.
- Introduced by: 865f802e6d7db2bbad7bf37bdc2432c7f17ab0dd

### F13 minor, pre-existing: An inference failure at an enclosing call does not name the class when the failed type variable belongs to a nested diamond constructor call (naive-reader, telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1597-1601` · Confidence: high

- Problem: The message names an `E` that the call's method does not declare. Where both declare `T`, it reads as if the enclosing method's `T` failed. The change removes this ambiguity for methods only.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25, `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true`) on the reproducer: the base and the head report `inference failure: type variable E is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. For a nested generic method in the same position, the head names the method that declares `T`, as in `type variable T of com.uber.Test.inner`.
  - fact: The condition is `owner.getKind() == ElementKind.METHOD && !owner.equals(reportedMethod)`; the type parameters of a class have the class as their enclosing element.
- Reproducer:

  ```java
  static class Box<E> { Box(List<E> values) {} }
  static <V extends @Nullable Object> V pass(V value) { return value; }

  void test(List<@Nullable String> nullableElements) {
    // current:  inference failure: type variable E is constrained to be @Nullable, ...
    // expected: inference failure: type variable E of com.uber.Test.Box is constrained to be @Nullable, ...
    pass(new Box<>(nullableElements));
  }
  ```

- Proposed solution: Name the declaring class whenever the reported call does not construct it. Rendered for the reproducer: `inference failure: type variable E of com.uber.Test.Box is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. A failure reported on `new Box<>(...)` itself keeps its present text.
- Retest: The reproducer, and `takeBox(new Box<>(nullableElements), nullableElements)` with `static <A extends @Nullable Object> void takeBox(Box<A> box, List<A> values)`, name `com.uber.Test.Box`; a failure reported on the diamond call itself does not.
- Disposition: extend_scope
- Follow-up: not filed

### F14 minor: No test checks that a switch selector does not inherit the switch's result target; only labels and guards are tested (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java:1171-1176` · Confidence: high

- Problem: The Javadoc of `getTargetTypeFromParentContext` and of `getEnclosingResultExpressionPath` promises this for selectors too. A conditional or switch used as a selector would get false mismatch errors if the target leaked into it.
- Evidence:
  - fact: GenericsChecks.java:2975, Javadoc of `getEnclosingResultExpressionPath`: "Switch selectors, labels, and guards do not inherit the result target".
  - fact: With `getEnclosingResultExpressionPath` changed to climb from a selector to its switch expression, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes.
  - fact: The reproducer reports nothing at the head. With that change it reports `Conditional expression must have type Comparable<@Nullable String> but the sub-expression has type String` twice.
- Reproducer:

  ```java
  void selector(boolean flag, String first, String second,
      // Relax Comparable's bound only on the parameter declaration, not in the body.
      @SuppressWarnings("NullAway") Comparable<@Nullable String> result) {
    result = switch (flag ? first : second) { default -> result; }; // no diagnostic
  }
  ```

- Proposed solution: Add a selector case to this test, with a target whose nested nullability differs from the selector's type, as `boxedConditionalGuardsDoNotInheritSwitchResultTargets` does for guards.
- Retest: A test with a conditional or switch as the selector of a switch expression reports nothing, and fails when the switch's result target is applied to the selector.

### F16 minor: `getEnclosingResultExpressionPath` returns the enclosing conditional or switch, not a result expression (vocabulary)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2973-2981` · Confidence: medium

- Problem: In the Java Language Specification, the result expressions of a switch are the values its rules and `yield` statements supply, which is the input here rather than the output. The change itself uses "result" in that sense in `getSwitchExpressionResults` and `checkConditionalOrSwitchResults`, so a caller reads the name backwards.
- Evidence:
  - inference: JLS 15.28.1 defines the result expressions of a switch expression from its switch rule expressions and the expressions of its `yield` statements. Cited from knowledge of the specification; web access was not used.
  - fact: The method's Javadoc says it `Finds the outermost conditional or switch expression whose result contains {@code tree}` and then `@return the enclosing result expression's path`.
- Proposed solution: Name it after what it returns, such as `getOutermostConditionalOrSwitchPath`, and word the `@return` as `the path of the outermost enclosing conditional or switch expression, or {@code path} if there is none`.
- Retest: The method's name and `@return` describe the conditional or switch expression it returns, at the declaration and its three callers.
- Introduced by: 55eb54d1ba38e6404859b6097c706c409998d5fc

### F17 minor: The Javadoc of `checkConditionalOrSwitchResults` does not say that nothing is checked without a target type (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2752-2763` · Confidence: high

- Problem: A caller cannot tell from the contract that a switch in a `var` initializer, or one with a raw target, is accepted unchecked.
- Evidence:
  - fact: The method returns early when no target is recovered or cached, and when the target is raw; the Javadoc names neither case.
- Suggestion:

  ```java
    /**
     * Checks conditional arms or switch results against their shared contextual type, preferring a
     * cached inference result to the target recovered from the parent context. Checks nothing when
     * the context supplies no target, such as a {@code var} initializer, or when the target is raw.
     * Only called in JSpecify mode.
     *
     * @param tree the conditional or switch expression
     * @param results the conditional arms, or the arrow-case bodies and yield values that complete
     *     this switch
     * @param state visitor state whose path ends at the expression
     */
    public void checkConditionalOrSwitchResults(
        ExpressionTree tree, List<ExpressionTree> results, VisitorState state) {
  ```

- Retest: The Javadoc states the result for a missing and for a raw target.

### F18 minor: The comment gives annotations on type arguments as the reason to infer for unmarked targets, but the test it cites has none (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3167-3169` · Confidence: high

- Problem: The comment also omits who uses the result. The method returns `false` for an unmarked target right after the inference, so the call looks removable.
- Evidence:
  - fact: The cited test uses the non-generic interface `@NullUnmarked interface ExplicitNullableFn { @Nullable Object apply(@Nullable Object value); }`.
  - inference: The cached result is read by `getInferredMethodTypeForGenericMethodReference` when `NullAway` later checks the top-level parameter and return nullness, which is what lets `Test::identity` be accepted.
- Suggestion:

  ```java
      // Inference runs even for an unmarked target: explicit @Nullable annotations in the interface
      // method's signature constrain it, and the later check of top-level parameter and return
      // nullness reads the cached result; see the test
      // `GenericMethodLambdaOrMethodRefArgTests.explicitlyNullableUnmarkedMethodReferenceTargetsCheckParameterNullness`
  ```

- Retest: The comment names annotations in the interface method's signature and the later use of the cached result.
- Introduced by: fe8edde5d2dbbbac003400157d959bb761dd4021

### F19 minor: The Javadoc says inference "runs again" for an example in which it has not run before (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3257-3260` · Confidence: high

- Problem: A reference passed to a non-generic method has no enclosing inference. The case where inference does run a second time, a cached success without bindings, is described only in the method body.
- Evidence:
  - fact: The body runs inference when no result is cached, or when the cached success has an empty `typeVarNullabilityForSite(tree)`.
  - fact: `Otherwise, inference runs again, e.g., if a reference to a generic method is passed as an argument to a non-generic method.`
- Suggestion:

  ```java
     * Infers a generic method reference's type argument nullability from its known target type before
     * checking target compatibility. Reuses a cached failure or a solution containing bindings for
     * this reference's type variables. Otherwise, runs inference here: either no enclosing generic
     * call covered the reference, e.g., an argument of a non-generic method, or the enclosing call's
     * solution has no bindings for it, e.g., a reference returned from a lambda argument.
  ```

- Retest: The Javadoc separates the case with no cached result from the case of a cached success without bindings.
- Introduced by: a102b70432fcf2039c353a78be5d061529f06cf5

### F20 minor, pre-existing: The Javadoc says javac computes the conditional's type parameter nullability, but the check uses the recovered or inferred target (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2731-2742` (outside the diff) · Confidence: high

- Problem: A maintainer who trusts it would read `ASTHelpers.getType(tree)`, whose nested annotations can be missing. The method now delegates to `checkConditionalOrSwitchResults`, whose Javadoc says the opposite.
- Evidence:
  - fact: `Note that the type parameter nullability for <em>c</em> is computed by javac and reflects what is required of the surrounding context`.
  - fact: `checkConditionalOrSwitchResults` compares with `getConditionalOrSwitchExpressionType`, which returns the cached or recovered target and falls back to javac's type only without one; the check returns early in that case.
  - fact: The base has the same sentence above a body that also used the recovered target. The change rewrites the body and leaves the sentence.
- Proposed solution: Say that the nullability of c comes from its target type, as inferred by an enclosing generic call or recovered from the parent context, and link `checkConditionalOrSwitchResults`.
- Retest: The Javadoc no longer attributes the compared nullability to javac.
- Disposition: extend_scope
- Follow-up: not filed

### F21 nit: The case `compatibleReference` passes a lambda, so the test has no compatible method reference (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericInferenceErrorReportingTests.java:365-367` · Confidence: high

- Problem: The two failing cases beside it pass method references, so this case does not show that a compatible reference in the same position reports nothing.
- Evidence:
  - fact: GenericInferenceErrorReportingTests.java:365-367: `void compatibleReference() { acceptList(values -> List.of(), ""); }`
  - fact: The suggested reference, `accept(Test::nullableId, "")`, reports nothing at the head.
- Suggestion:

  ```java
                static <T extends @Nullable Object> T nullableId(T value) { return value; }
                void compatibleReference() {
                  accept(Test::nullableId, "");
                }
  ```

- Retest: The compatible case of this test passes a method reference to the generic enclosing call and expects no diagnostic.
- Introduced by: 45b6c75a34bcbb64a112c8e3d71c986c5f413f69

### F22 nit: Two adjacent comments both say that the visitor checks the method reference later (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3086-3096` · Confidence: high

- Evidence:
  - fact: Both name `inferAndCheckMethodReferenceNullability` as the later check; the first also continues a sentence after `;` with a capitalized `Later`.
- Suggestion:

  ```java
                  // The formal parameter supplies the expected functional interface type. Preserve
                  // its nullability annotations in the cached method reference expression type.
                  maybeStorePolyExpressionTypeFromTarget(
                      actualParameterWithoutParentheses, formalParameter, state);
                  // Return early: the cached type is derived from the formal parameter type, so the
                  // subtype check below would compare that type with itself.
                  // inferAndCheckMethodReferenceNullability checks the referenced method's parameter
                  // and return nullability against it when the reference is visited.
  ```

- Retest: One comment describes the later check.
- Introduced by: 001af54a3314b649294718927a215d9bdc62ea8b

### F23 nit: The step numbering starts at 2 and counts three cases, since the change removed step 1 and added a lambda case (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2899-2900` · Confidence: high

- Evidence:
  - fact: The change deletes `// 1. Climb up to corresponding "assignment-like" context:` and keeps `// 2. We are at the right point in the tree now. Three cases:`.
- Proposed solution: Also drop the labels `2b.`, `2c.`, and `Also 2c` from the comments of the following branches.
- Retest: No comment in the method refers to a step 2 without a step 1.

## Older than this change

### F8 major, pre-existing: A value returned from a lambda is compared with the uninstantiated return type of the functional interface, which rejects compatible returns and accepts mismatched ones (architecture, least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2543-2559` · Confidence: high

- Problem: `checkTypeParameterNullnessForFunctionReturnType` recovers the instantiated return type for a returned lambda or method reference, and then compares with `formalReturnType`, the declared type that still contains the interface's own type variable. `List<E>` never matches `List<@Nullable String>`, and a bare `T` matches everything. The second case now shows: the same mismatched value is an error behind `?:` or `switch`, and dropping the conditional silences it.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer. For `reference` the base and the head report `incompatible types: Sup<List<@Nullable String>> cannot be converted to Sup<List<E>>`; a returned lambda and a conditional of references get the same error. For `direct` neither reports anything. For `conditional` the head reports the mismatch and the base does not.
  - fact: `formalReturnType` is `methodSymbol.getReturnType()` (GenericsChecks.java:2536), and `subtypeParameterNullability(formalReturnType, returnExpressionType, state)` uses it for every kind of expression.
  - fact: Commit c8584c6d recovers the instantiated target for caching a returned lambda or reference; `Sup<Sup<List<@Nullable String>>> f() { return () -> Test::nullableElements; }` is accepted at the head.
  - fact: With `formalReturnType` replaced by the return type that `getTargetTypeFromParentContext` recovers, the reproducer gives the expected results. The direct argument `Lib.takeSup(() -> nullableElements())` for an unmarked `takeSup`, and `s.map(x -> box(x))`, accepted today, then become errors.
- Reproducer:

  ```java
  interface Sup<T extends @Nullable Object> { T get(); }
  interface Factory<E extends @Nullable Object> { Sup<List<E>> create(); }
  static List<@Nullable String> nullableElements() { throw new RuntimeException(); }

  Factory<@Nullable String> reference() {
    // current: "Sup<List<@Nullable String>> cannot be converted to Sup<List<E>>"; expected: no error
    return () -> Test::nullableElements;
  }
  Sup<List<String>> direct(List<@Nullable String> l) {
    return () -> l; // current: no error; expected: a mismatch, as in the next method
  }
  Sup<List<String>> conditional(boolean b, List<@Nullable String> l) {
    return () -> b ? l : l; // error
  }
  ```

- Proposed solution: For a lambda, compute the instantiated return type once and use it as the target for inference, for the final comparison, and in the message. This has to follow F1: until a recovered target says whether it specifies nested nullability, the change of the comparison alone adds the false errors of F1 and F3 to direct returns.
- Retest: No diagnostic for a method reference, a lambda, and a conditional of method references returned from a lambda that targets `Factory<@Nullable String>`; a reference to a method returning `List<String>` there gets one error, on the referenced method. `() -> l`, `() -> { return l; }`, and `() -> (l)` report the mismatch for `Sup<List<String>>`. `Lib.takeSup(() -> nullableElements())` for an unmarked `takeSup(Sup<List<String>>)` still reports nothing.
- Disposition: follow_up
- Follow-up: not filed

### F25 major, pre-existing: A diamond constructor call, or a generic call in a conditional, passed to unmarked code is inferred against the target's unspecified nullability, so its arguments are rejected (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4045-4055` (outside the diff) · Confidence: high

- Problem: It also happens on assignment to an unmarked field. A generic method call passed directly is accepted, so whether the code compiles depends on the form of the expression.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base and the head both report `incompatible types: List<@Nullable String> cannot be converted to List<String>` on the argument in `argument`, `field`, and `conditional`, and accept `direct`.
  - fact: `getDirectCallContextForInference` returns the formal parameter type of any invoked method, and the type of any assigned variable, without asking whether its declaration is marked.
  - fact: In an experiment where the method supplied no target for an unmarked callee or assigned field, the reproducer reports nothing, also with `-XepOpt:NullAway:WarnOnGenericInferenceFailure=true`.
- Reproducer:

  ```java
  static class G<T extends @Nullable Object> { G(List<T> l) {} }
  @NullUnmarked static class Lib {
    static void takeList(List<String> l) {}
    static void takeG(G<String> g) {}
    static @Nullable G<String> field;
  }
  static List<@Nullable String> nullableElements() { throw new RuntimeException(); }
  static <T extends @Nullable Object> List<T> copy(List<T> l) { return l; }

  void direct() { Lib.takeList(copy(nullableElements())); }  // no error
  // Each line below: "List<@Nullable String> cannot be converted to List<String>"; expected: no error.
  void argument() { Lib.takeG(new G<>(nullableElements())); }
  void field() { Lib.field = new G<>(nullableElements()); }
  void conditional(boolean b) { Lib.takeList(b ? copy(nullableElements()) : copy(nullableElements())); }
  ```

- Proposed solution: This has to follow F1. `getDirectCallContextForInference` should take from target recovery, with the type, whether the target specifies its nested nullability, and give inference no constraint from the parts that an unmarked declaration leaves unspecified.
- Retest: The reproducer reports nothing, and neither does `Lib.takeG(new G<>(copy(nullableElements())))`, which fails at the reviewed head. With a marked `takeG`, `argument` is still reported.
- Disposition: follow_up
- Follow-up: not filed

### F26 major, pre-existing: An explicitly typed lambda parameter is compared with nested nullability that an unmarked method, constructor, or field leaves unspecified (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3378-3386` (outside the diff) · Confidence: high

- Problem: The check skips only an unmarked functional interface. When a marked interface appears in an unmarked signature, no declared type but the unmarked one is accepted.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base and the head both report `Parameter has type List<@Nullable String>, but overridden method has parameter type List<String>, which has mismatched type parameter nullability` for all three calls. The same error appears for the lambda as a conditional arm, as a switch result, and inside another lambda.
  - fact: The opposite mismatch, `(List<String> l) -> {}` for an unmarked `Snk<List<@Nullable String>>`, is reported as well.
  - fact: GenericsChecks.java:3378-3381 returns early only for an implicitly typed lambda or an unannotated `fiMethod`.
- Reproducer:

  ```java
  interface Snk<T extends @Nullable Object> { void put(T t); }
  @NullUnmarked static class Lib {
    Lib(Snk<List<String>> s) {}
    static void take(Snk<List<String>> s) {}
    static @Nullable Snk<List<String>> field;
  }
  // Each line: "Parameter has type List<@Nullable String>, but overridden method has parameter type List<String>"
  // expected: no error
  void argument() { Lib.take((List<@Nullable String> l) -> {}); }
  void constructor() { new Lib((List<@Nullable String> l) -> {}); }
  void assign() { Lib.field = (List<@Nullable String> l) -> {}; }
  ```

- Proposed solution: This has to follow F1. Decide from the answer that target recovery gives for the lambda, not from the interface method alone, whether its nested nullability is specified, and skip the comparison where it is not.
- Retest: The reproducer reports nothing, and neither does `Lib.take(switch (k) { default -> (List<@Nullable String> l) -> {}; })`, which fails at the reviewed head. The same lambdas for a marked `take` are still reported.
- Disposition: follow_up
- Follow-up: not filed

### F27 major, pre-existing: A lambda or method reference that returns null is accepted as a direct argument of an unmarked method, but not for a constructor, a field, a conditional arm, a switch result, or a nested lambda (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4937-4946` (outside the diff) · Confidence: high

- Problem: The nullability of `String` in an unmarked `Sup<String>` is unspecified in all of these positions, and the exemption looks only for a method invocation as the direct parent.
- Evidence:
  - fact: Ran NullAway (JSpecify mode, `AnnotatedPackages=com.uber`, JDK 25) on the reproducer: the base and the head both accept `argument` and report `returning @Nullable expression from method with @NonNull return type` for the other lambdas.
  - fact: With `Test::nul`, for `static @Nullable String nul()`, in place of each lambda, both report `referenced method returns @Nullable, but functional interface method ... returns @NonNull` in the same positions.
  - fact: The method climbs only over parentheses and then tests `parentOfLambdaTree instanceof MethodInvocationTree` (GenericsChecks.java:4941).
- Reproducer:

  ```java
  interface Sup<T extends @Nullable Object> { T get(); }
  @NullUnmarked static class Lib {
    Lib(Sup<String> s) {}
    static void take(Sup<String> s) {}
    static void takeNested(Sup<Sup<String>> s) {}
    static @Nullable Sup<String> field;
  }
  void argument() { Lib.take(() -> null); }  // no error
  // Each line below: "returning @Nullable expression from method with @NonNull return type"; expected: no error.
  void constructor() { new Lib(() -> null); }
  void assign() { Lib.field = () -> null; }
  void conditional(boolean b) { Lib.take(b ? () -> null : () -> null); }
  void switched(int k) { Lib.take(switch (k) { default -> () -> null; }); }
  void nested() { Lib.takeNested(() -> () -> null); }
  ```

- Proposed solution: This has to follow F1. Replace the test of the parent with the answer of target recovery: whether the target specifies the nullability of the type argument that the interface method returns. One more parent kind in the test would still miss a lambda nested in another lambda.
- Retest: The reproducer reports nothing, with the lambdas and with a reference to a method that returns `@Nullable String`. `new Lib(b ? () -> null : () -> null)` reports nothing either; it combines two of the failing positions. The same lambdas for marked declarations are still reported.
- Disposition: follow_up
- Follow-up: not filed
