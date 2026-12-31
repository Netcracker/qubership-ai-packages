Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit)

Revision: [`26e047d6...158d0ff2`](https://github.com/uber/NullAway/compare/26e047d6...158d0ff2)

Not checked: The test suites for other JDK and Error Prone versions were not run, so the claim of 158d0ff2 that the oldest supported Error Prone now passes is unchecked. The changed tests and the wording of the changed messages were reviewed without the usual test-design and error-message checklists, which were not available.

F1, F2, F3, and F28 are one cause: a recovered target type is treated as a requirement even where its nested nullability is unspecified. F1 asks for target recovery to say which it is, which covers all four.

F4, F7, F11, F15, and F29 are one cause: the target of a conditional or switch result is found separately for each kind of expression. F4 asks for one recovery that all of them use; F7 also needs F24.

F1 major [GenericsChecks.java:3159](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159-L3174): Method references and switch results passed or assigned to unmarked code are now rejected for nested nullability that this code leaves unspecified.

Problem: It happens when the called method or constructor, or the assigned field, is unmarked. Calls from marked code into unmarked libraries that compiled cleanly now fail, and the user cannot fix the library's signature. The equivalent lambda or direct argument is still accepted. The same new errors appear for unmarked varargs and generic methods, and for a method reference in a conditional or switch argument. At the base, the check of method references ran only for calls to annotated methods ([NullAway.java:2577-2579](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L2577-L2579)), and an assignment to an unannotated symbol returns before the generics check ([NullAway.java:608-611](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L608-L611)). Now `inferAndCheckMethodReferenceNullability` ([GenericsChecks.java:3161-3174](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3161-L3174)) tests only whether the functional interface method is unmarked, while `getTargetTypeFromParentContext` ([GenericsChecks.java:2938-2952](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2938-L2952)) returns the parameter type of any called method, and `TargetTypeAndAssignmentKind` ([GenericsChecks.java:2862](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2862)) carries only the type and whether the target is a local variable. A generic call as the result fails in inference instead: `switchOfGenericCall` gets `incompatible types: List<@Nullable String> cannot be converted to List<String>` on the argument of `copy`, because `checkConditionalOrSwitchResults` passes the target to inference ([GenericsChecks.java:2776-2778](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2776-L2778)). A conditional over plain values, `Lib.takeList(b ? nullableElements() : nullableElements())`, is reported at the base as well. On the commits of the range, the method reference errors start at e8cf3687 and the switch error at c3e0bb09.

Reproducer:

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

Proposed solution: The decision that goes wrong is treating every recovered target type as a requirement on nested nullability. Let target recovery (`getTargetTypeFromParentContext` and the cached targets) also say whether the target specifies its nested nullability. It does not where the type comes from an unmarked method, constructor, field, or element of an unmarked array field, from an unmarked functional interface method, or from a type argument inferred from the expression being checked. Carry that answer through enclosing conditionals, switches, and lambdas. Where it is unspecified, skip the nested comparison, and give inference no constraint from the target's unannotated type arguments: skipping the comparison alone leaves `switchOfGenericCall` rejected. An explicit `@Nullable` on a type argument of an unmarked declaration still constrains a method reference, as `explicitlyNullableUnmarkedMethodReferenceTargetsCheckParameterNullness` expects. A test of the called method alone would miss the assigned field and `Lib.takeSupSup(() -> Test::nullableElements)`.

In this change, that answer is needed in `getTargetTypeFromParentContext`, `checkConditionalOrSwitchResults`, `inferAndCheckMethodReferenceNullability`, and `NullAway.matchAssignment` for an array element (F28). `getInferredLambdaParameterType` has a fix of its own (F24). `getDirectCallContextForInference`, `checkTypeParameterNullnessForExplicitLambdaParameters`, and `passingLambdaOrMethodRefWithGenericReturnToUnmarkedCode` get this wrong at the base too, and can use the same answer later. I tried this for all of these sources except inferred type arguments (F3): the reproducer reports nothing, marked declarations are still reported, and `./gradlew :nullaway:test` passes.

Accepted when: the reproducer reports nothing, and neither do `Lib.takeSup(switch (i) { default -> Test::nullableElements; })`, `Lib.takeSupSup(() -> Test::nullableElements)` for an unmarked `takeSupSup(Sup<Sup<List<String>>>)`, `Lib.snk(Test::nonNull)` for an unmarked `snk(Snk<List<@Nullable String>>)` with a marked `interface Snk<T extends @Nullable Object> { void put(T t); }` and `static <T> void nonNull(List<T> l)`, `Lib.takeSup(() -> b ? copy(nullableElements()) : copy(nullableElements()))`, `Lib.takeList(switch (i) { default -> switch (i) { default -> copy(copy(nullableElements())); }; })`, and `Lib.takeFn(Test::copy)` for an unmarked `takeFn(Fn<List<@Nullable String>, List<String>>)`, each with and without `WarnOnGenericInferenceFailure`. The same calls to marked declarations still report a mismatch.

F2 major [GenericsChecks.java:2920](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): Conditional and switch results of a lambda are now checked against an unmarked functional interface, which the direct return and the method reference both skip.

Problem: The nullness of the target's type arguments is unspecified for such an interface, so code that compiled cleanly now fails, depending only on whether the value is written behind `?:` or `switch`. Without `JSpecifyExperimental`, `java.util.function.Supplier` is such an interface and gives the same split. The direct return is guarded at [NullAway.java:1434-1440](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L1434-L1440) ("Type arguments of an unannotated method's return type are unspecified, so they are not compared"), and `lambdaReturnTypeArgumentsAreCheckedOnlyAgainstMarkedInterface` pins that; the change states the same rule for method references at [GenericsChecks.java:3159-3160](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159-L3160). Commit b15066de announces this check with `Supplier` in its example, but does not mention unmarked interfaces: the tests of this change run with `JSpecifyExperimental=true`, where `Supplier` is modeled as marked. Introduced in [`c3e0bb09`](https://github.com/uber/NullAway/commit/c3e0bb09).

Reproducer:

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

Proposed solution: F1 carries the fix: the target recovered at this branch has to say that an unmarked interface method leaves its nested nullability unspecified. If F1 is deferred, take the check of conditional and switch results returned from a lambda out of this change with it.

Accepted when: the block-body form `() -> { return b ? nullableElements() : nullableElements(); }` and the lambda passed to `void take(USrc<List<String>> s)` report nothing either. The same lambdas for a marked interface are still reported.

F3 major [GenericsChecks.java:2774](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2783): Correct code is now rejected where javac inferred the target's type argument from the lambda or method reference being checked, as in `rows.map(row -> switch (k) { ... })`.

Problem: The inferred type can lose nested `@Nullable` annotations, and the new checks compare the results with it as if the called method required it. Ordinary `Stream.map` and `Optional.map` calls that compiled cleanly in JSpecify mode now fail. The equivalent forms `rows.map(row -> { if (b) return empty(); return row; })` and `s.map(x -> box(x))` are accepted. It is not specific to unmarked callees: with `<R extends @Nullable Object> My<R> map(Fn<? super T, ? extends R> f)` declared in the marked source, `m.map(Test::box)` and `ml.map(x -> b ? x : x)` give the same new errors. With `-XepOpt:NullAway:JSpecifyExperimental=true`, `sw` and `cond` are new errors too, `ref` is already reported at the base, and a generic call as the result also fails: `rows.map(row -> switch (k) { default -> copy(row); })`, with `static <T extends @Nullable Object> List<T> copy(List<T> l)`, is rejected while `rows.map(row -> copy(row))` is accepted. The error for `ref` starts at e8cf3687, those for `sw` and `cond` at c3e0bb09.

Reproducer:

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

Proposed solution: F1 carries the fix: the recovered target has to say that a type argument inferred from this lambda or reference does not specify nested nullability. A check for unmarked callees alone would still reject `ml.map(x -> b ? x : x)`. If F1 is deferred, take out the checks of lambda results and of references whose target depends on such a type argument with it.

Accepted when: `Optional.of(list).map(x -> { return x.isEmpty() ? new ArrayList<>(x) : x; })` with `List<@Nullable String> list`, and `ml.map(x -> b ? x : x)` with `My<List<@Nullable String>> ml`, report nothing either, nor does the `copy(row)` switch with `JSpecifyExperimental=true`. `Src<List<String>> s = () -> b ? nullableElements() : nonNullElements()`, with a marked `interface Src<T extends @Nullable Object> { T get(); }`, is still reported.

F4 major [GenericsChecks.java:2774](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2783): A parenthesized generic call in a switch arm is inferred without the switch's target, so valid code now gets a mismatch error.

Problem: The new switch check rejects compatible code in JSpecify mode whenever a generic call or a diamond is in parentheses. The same error appears for `yield (listOf("a"));`, for the switch as a method argument, returned from a lambda, or in a conditional arm, and for `(new G<>())`. `getTypeForRhsOfAssignment` tests `isCallNeedingInference(rhsTree)` without stripping parentheses, so the call goes to `getTreeType`, which asks `getDirectCallContextForInference` for the target. That method handles a `ConditionalExpressionTree` parent, but has no branch for the `CaseTree` or `YieldTree` parent of a switch result. Introduced in [`c3e0bb09`](https://github.com/uber/NullAway/commit/c3e0bb09).

Reproducer:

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

Proposed solution: The target of a result is decided separately for each kind of expression, often from the immediate parent. `getTargetTypeFromParentContext`, which already climbs through conditionals and switches, should be the only place that finds it. `getDirectCallContextForInference` should take the target from it for every call that `getEnclosingResultExpressionPath` places inside a conditional or switch, together with the answer F1 adds, so that a call passed to unmarked code is not rejected again. Stripping parentheses in `checkConditionalOrSwitchResults` alone is a stopgap: other callers of `getTreeType` would still infer such a call without a target.

The same recovery should serve a PolyNull-modeled call in `addPolyNullResultConstraintsFromDirectAssignmentContext` (F29); lambdas in `checkConditionalOrSwitchResults`, `getTreeType`, `maybeStoreLibraryModeledPolyExpressionType`, and `runInferenceForCall` (F7); and it should stop at a condition (F11). For PolyNull calls, use `getTargetTypeFromParentContext` rather than `getDirectCallContextForInference`: the latter overflowed the stack in 22 existing tests, where such a call is a receiver. With this shape, the reproducers of F4, F7, F11, and F29 report nothing, and `./gradlew :nullaway:test` passes.

Accepted when: a parenthesized generic call and a parenthesized diamond report nothing as an arrow body and as a `yield` value, with the switch assigned to a local, passed as an argument, and returned from a lambda, and neither does `switch (k) { default -> (switch (k) { default -> (listOf("a")); }); }` assigned to `List<@Nullable String>`.

F5 major [GenericsChecks.java:1855](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1855-L1869): Inference through switch results doubles its work at each nesting level of generic calls that take lambdas.

Problem: For a generic call whose lambda returns a switch containing another such call, the number of inference runs grows from n(n+1) at the base to 2^n at the head. Each run also rebuilds the control flow graphs of the lambdas inside it: 91 at the base and 529 at the head for n=8, 179 and 8213 for n=12. User CPU time of the whole javac run goes from 2.9 s to 5.0 s at n=10, and from 3.1 s to 9.3 s at n=14. `CLAUDE.md` (Performance) forbids repeating dataflow or inference once per nesting level. Without a switch, `sup(() -> sup(() -> ...))` already takes 256 runs at n=8 at the base, so the change brings switch results into an existing exponential path. The doubling can come from visiting a nested call twice per level: once for constraints, and once when `refineArgumentTypeWithDataflow` analyzes the lambda, because `okToCacheInferenceResult` rejects results computed during dataflow. Introduced in [`5ad5fbdc`](https://github.com/uber/NullAway/commit/5ad5fbdc).

Reproducer:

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

Proposed solution: The switch branch should not start a fresh inference of a nested call that the current run already covers. Compute the nested result once per outer run and reuse it, both while generating constraints and when dataflow asks for it. Fixing the reuse where nested lambdas are inferred covers direct lambda arguments and conditional arms too; a depth limit or a special case for switches would not.

Accepted when: the runs also stay polynomial when the lambdas are the switch results, `sup(switch (k) { case 1 -> () -> <nested>; default -> () -> a; })` (16 runs at the base and 256 at the head for n=8), and a test with a timeout or a count fails without the fix.

F6 major [GenericsChecks.java:2920](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): No test covers a plain value with mismatched nested nullability in a conditional or switch returned from a lambda, although commit b15066de announces that new warning.

Problem: The tests that return a conditional or switch from a lambda use only method references, which are checked when the reference itself is visited. With `checkConditionalOrSwitchResults` changed to report nothing when the enclosing target comes from a lambda return, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` still passes, and the three incompatible methods below lose their diagnostics.

Test to add:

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

Proposed solution: Add the cases to `conditionalAndSwitchResultsCheckNestedNullability`, with a functional interface that is marked whatever the options.

Accepted when: the tests fail when `checkConditionalOrSwitchResults` skips results whose target is a lambda's return type.

F7 major, pre-existing [GenericsChecks.java:2775](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2775): A lambda in a conditional arm or switch result still loses the target's nested `@Nullable`, so compatible code is rejected where a direct lambda or a method reference is now accepted.

Problem: The parameter of an implicitly typed lambda in this position has javac's type without the annotations, `List<String>` instead of `List<@Nullable String>`. The same happens in assignments, in method arguments, and inside another returned lambda. The lost annotation also hides a dereference: with `interface Box<T extends @Nullable Object> { T get(); }`, `l -> l.get().length()` for `Con<Box<@Nullable String>>` is reported when returned directly, but not as a conditional arm or a switch result. Library calls are affected too: `o.map(b ? x -> null : x -> null)` for `Optional<String> o` is reported, `o.map(x -> null)` is not. For `static <T extends @Nullable Object> void ap(Con<List<T>> c, T t)` and a nullable `n`, `ap(switch (k) { default -> l -> take(l); }, n)` is rejected and `ap(l -> take(l), n)` is accepted. `getTreeType` ([GenericsChecks.java:803-808](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L803-L808)) recovers the target of a method reference through `getMethodReferenceType`, but uses `getPolyExpressionType(tree)` for a lambda, which does not look at the enclosing conditional or switch.

Reproducer:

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

Proposed solution: Which lambdas get a recovered target should depend on the lambda being a result of an expression that has a target, not on its being the returned expression itself. `checkConditionalOrSwitchResults` has both the target and every result, so storing the target there with `maybeStorePolyExpressionTypeFromTarget`, before the result is checked, covers returns, assignments, and arguments alike. Apply it together with F24, since the stored type otherwise replaces the declared type of an explicit parameter and adds a false error. Storing it only for implicitly typed lambdas is not enough: `o.map(b ? (String x) -> null : (String x) -> null)` would stay rejected. With both, and the fixes of F1, F4, and F11, `./gradlew :nullaway:test` passes.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F24 major [GenericsChecks.java:2543](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2543-L2552): A returned lambda with an explicit parameter type `List<@Nullable String>` is now analyzed as if the parameter were `List<String>` when its functional interface is unmarked.

Problem: The return check now stores the recovered target for the lambda, and `getInferredLambdaParameterType` ([GenericsChecks.java:1055](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1055)) reads the type of its parameter from that target, also for an explicitly typed parameter. The interface leaves the nested nullability unspecified, so correct code in the body is rejected, although the parameter's type is written out. The base already reports the same lambda when it is assigned to a local or passed directly as an argument.

Reproducer:

```java
@NullUnmarked interface USnk<T> { void put(T t); }
interface Sup<T extends @Nullable Object> { T get(); }
static void consume(List<@Nullable String> l) {}

// Both: no error before the change (expected); after it
// "incompatible types: List<String> cannot be converted to List<@Nullable String>".
USnk<List<String>> returned() { return (List<@Nullable String> l) -> consume(l); }
Sup<USnk<List<String>>> nested() { return () -> (List<@Nullable String> l) -> consume(l); }
```

Proposed solution: In `getInferredLambdaParameterType`, use the stored functional interface type only for implicitly typed lambdas. An explicit parameter has its declared type, whatever the target specifies, so this does not depend on F1. It also fixes the assigned and the passed lambda.

Accepted when: `USnk<List<String>> s = (List<@Nullable String> l) -> consume(l);` reports nothing either. `USnk<List<String>> f(boolean b) { return b ? (List<@Nullable String> l) -> consume(l) : (List<@Nullable String> l) -> consume(l); }` stays accepted.

F9 minor [GenericsChecks.java:2774](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2783): No test fails if only one result of a switch expression is checked for nested nullability.

Problem: Every new switch with an incompatible plain value has a single `default` result. The loop is shared with conditionals, whose tests cover both arms, so the gap is only in how switch results reach it. With the loop changed to check only the first result of a switch, and separately only the last, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes. Commit b15066de announces that "JSpecify mode now checks each switch-expression result".

Test to add:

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

Proposed solution: Add both cases, as `incompatibleTrueArm` and `incompatibleFalseArm` do for conditional method references.

F10 minor [GenericsChecks.java:2944](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2944-L2950): Recovering an argument's target re-infers the whole receiver chain for each link whose conditional argument contains a generic call.

Problem: In a fluent chain with generic links, inference runs grow quadratically with the chain length, where they were linear at the base. The cost is small for ordinary chains: user CPU time goes from 4.6 s to 5.7 s at 160 repetitions. `CLAUDE.md` (Performance) asks not to repeat inference per link of a chain, and to flag a change that reaches such a site more often. The commit replaced `ASTHelpers.getType(parentInvocation.getMethodSelect())` with `getInvokedMethodTypeAtCall`, which computes the receiver type. With `put(id(a))` in place of the conditional, both revisions take 940 runs at n=40, so direct arguments already had this cost. The repeated runs can come from dataflow queries for `id(a)`: `okToCacheInferenceResult` rejects results computed during dataflow, so each query infers every generic receiver before it again. Introduced in [`907a3fdc`](https://github.com/uber/NullAway/commit/907a3fdc).

Reproducer:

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

Proposed solution: Decide the receiver type of a link once per dataflow run and reuse it for the later links, instead of inferring the chain from its start for each argument.

Accepted when: the count is linear at n=80 too, where the head takes 3480 runs.

F11 minor [GenericsChecks.java:2991](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991-L2992): A switch or conditional used as the condition of a conditional expression is checked against the conditional's own target type.

Problem: A condition's value never reaches the target, so the error is false. It needs a boxed `Boolean` condition and a `Comparable` target with another nested nullability, so it is rare. `result = (flag ? first : second) ? result : result;` reports the matching conditional error twice, at the base as well. The Javadoc of `getEnclosingResultExpressionPath` promises the expression `whose result contains {@code tree}`, which a condition is not; that of `getTargetTypeFromParentContext` lists `the arms and condition of a conditional expression`. `boxedConditionalGuardsDoNotInheritSwitchResultTargets` already tests that a `when` guard with the same types reports nothing. Introduced in [`c3e0bb09`](https://github.com/uber/NullAway/commit/c3e0bb09).

Reproducer:

```java
void test(int k, Boolean first,
    @SuppressWarnings("NullAway") Comparable<@Nullable Boolean> result) {
  // current: "Switch expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean"
  // expected: no diagnostic
  result = switch (k) { default -> first; } ? result : result;
}
```

Proposed solution: The climb decides whether an expression supplies the parent's result. For a conditional it should stop at the condition, compared by identity after stripping parentheses, as it does for an arrow body. Remove `and condition` from the Javadoc of `getTargetTypeFromParentContext`. `getOutermostConditionalExpressionPath` climbs from a condition in the same way.

Accepted when: a parenthesized conditional used as the condition reports nothing either, and a mismatched true or false expression is still reported.

F12 minor [NullAway.java:1102](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L1102-L1105): A reference to a method with a `T...` parameter reports one inference failure twice when `WarnOnGenericInferenceFailure` is on.

Problem: The suppression of duplicates covers a parameter declared as `T` and misses a variable-arity parameter whose element type is `T`: `isMethodTypeVariable(paramSymbol.type, ...)` requires `TypeKind.TYPEVAR`, and the type of `xs` is the array `T[]`. The base reports only the parameter error. At bf4451b0, the parent of the commit below, only the inference failure is reported. Introduced in [`865f802e`](https://github.com/uber/NullAway/commit/865f802e).

Reproducer:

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

Proposed solution: The check should test the type the argument is compared with: the element type where a functional interface parameter is passed as an individual variable-arity argument, and the declared type otherwise. The only message for the first assignment is then `inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull`.

Accepted when: for `<T> void m(T x, String s)` with two `@Nullable` functional interface parameters, the error for the unrelated `s` is still reported.

F13 minor, pre-existing [GenericsChecks.java:1597](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1597-L1601): An inference failure at an enclosing call does not name the class when the failed type variable belongs to a nested diamond constructor call.

Problem: The message names an `E` that the call's method does not declare. Where both declare `T`, it reads as if the enclosing method's `T` failed. The change removes this ambiguity for methods only, as in `type variable T of com.uber.Test.inner`: the condition is `owner.getKind() == ElementKind.METHOD && !owner.equals(reportedMethod)`, and the type parameters of a class have the class as their enclosing element.

Reproducer:

```java
static class Box<E> { Box(List<E> values) {} }
static <V extends @Nullable Object> V pass(V value) { return value; }

void test(List<@Nullable String> nullableElements) {
  // current:  inference failure: type variable E is constrained to be @Nullable, ...
  // expected: inference failure: type variable E of com.uber.Test.Box is constrained to be @Nullable, ...
  pass(new Box<>(nullableElements));
}
```

Proposed solution: Name the declaring class whenever the reported call does not construct it. Rendered for the reproducer: `inference failure: type variable E of com.uber.Test.Box is constrained to be @Nullable, but its upper bound requires it to be @NonNull`. A failure reported on `new Box<>(...)` itself keeps its present text.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F14 minor [GenericsTests.java:1171](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java#L1171-L1176): No test checks that a switch selector does not inherit the switch's result target; only labels and guards are tested.

Problem: The Javadoc of `getTargetTypeFromParentContext` and of `getEnclosingResultExpressionPath` promises this for selectors too ("Switch selectors, labels, and guards do not inherit the result target", [GenericsChecks.java:2975](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2975)). With `getEnclosingResultExpressionPath` changed to climb from a selector to its switch expression, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes, while the case below reports `Conditional expression must have type Comparable<@Nullable String> but the sub-expression has type String` twice.

Test to add:

```java
void selector(boolean flag, String first, String second,
    // Relax Comparable's bound only on the parameter declaration, not in the body.
    @SuppressWarnings("NullAway") Comparable<@Nullable String> result) {
  result = switch (flag ? first : second) { default -> result; }; // no diagnostic
}
```

Proposed solution: Add a selector case to this test, with a target whose nested nullability differs from the selector's type, as `boxedConditionalGuardsDoNotInheritSwitchResultTargets` does for guards.

Accepted when: the test fails when the switch's result target is applied to the selector.

F15 minor [GenericsChecks.java:2801](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2801-L2811): The shared target recovery leaves three conditional-only helpers that repeat it; removing them passes the module's tests.

Problem: `inferConditionalExpressionType`, `getTargetTypeForConditionalExpression`, and `getOutermostConditionalExpressionPath` still compute for conditionals what this method and `getEnclosingResultExpressionPath` now compute for conditionals and switches. A later fix to one path, such as which positions inherit a target, has to be made in both; the two climbs already differ, since `getOutermostConditionalExpressionPath` does not know switches, which is the cause of F4. I removed the three helpers and the two `ConditionalExpressionTree` branches in `getTypeForRhsOfAssignment` and `checkTypeParameterNullnessForFunctionReturnType`, and called `getTargetTypeFromParentContext` in `getDirectCallContextForInference`: that is 92 lines fewer, and `./gradlew :nullaway:test` passes.

Proposed solution: F4 moves the last caller that needs a conditional-only path, `getDirectCallContextForInference`, to the shared recovery. The helpers and the two branches can then go, with `getTreeType` resolving conditionals as it does switches. If F4 is deferred, this is deferred with it.

Accepted when: `:nullaway:buildWithNullAway` passes too.

F16 minor, medium confidence [GenericsChecks.java:2973](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2973-L2981): `getEnclosingResultExpressionPath` returns the enclosing conditional or switch, not a result expression.

Problem: JLS 15.28.1 defines the result expressions of a switch expression from its switch rule expressions and the expressions of its `yield` statements (cited from memory, not checked against the text), which here are the input rather than the output. The change itself uses "result" in that sense in `getSwitchExpressionResults` and `checkConditionalOrSwitchResults`, so a caller can read the name backwards. The Javadoc says `Finds the outermost conditional or switch expression whose result contains {@code tree}` and then `@return the enclosing result expression's path`. Introduced in [`55eb54d1`](https://github.com/uber/NullAway/commit/55eb54d1).

Proposed solution: Name it after what it returns, such as `getOutermostConditionalOrSwitchPath`, and word the `@return` as `the path of the outermost enclosing conditional or switch expression, or {@code path} if there is none`.

Accepted when: the three callers use the new name.

F17 minor [GenericsChecks.java:2752](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2752-L2763): The Javadoc of `checkConditionalOrSwitchResults` does not say that nothing is checked without a target type.

Problem: A caller cannot tell from the contract that a switch in a `var` initializer, or one with a raw target, is accepted unchecked: the method returns early in both cases.

Suggested change:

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

F18 minor [GenericsChecks.java:3167](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3167-L3169): The comment gives annotations on type arguments as the reason to infer for unmarked targets, but the test it cites has none.

Problem: The cited test uses the non-generic `@NullUnmarked interface ExplicitNullableFn { @Nullable Object apply(@Nullable Object value); }`. The comment also omits who uses the result. The method returns `false` for an unmarked target right after the inference, so the call looks removable. `getInferredMethodTypeForGenericMethodReference` can read the cached result when `NullAway` later checks the top-level parameter and return nullness, which would be what lets `Test::identity` be accepted. Introduced in [`fe8edde5`](https://github.com/uber/NullAway/commit/fe8edde5).

Suggested change:

```java
    // Inference runs even for an unmarked target: explicit @Nullable annotations in the interface
    // method's signature constrain it, and the later check of top-level parameter and return
    // nullness reads the cached result; see the test
    // `GenericMethodLambdaOrMethodRefArgTests.explicitlyNullableUnmarkedMethodReferenceTargetsCheckParameterNullness`
```

F19 minor [GenericsChecks.java:3257](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3257-L3260): The Javadoc says inference "runs again" for an example in which it has not run before.

Problem: A reference passed to a non-generic method has no enclosing inference. The case where inference does run a second time, a cached success whose `typeVarNullabilityForSite(tree)` is empty, is described only in the method body. Introduced in [`a102b704`](https://github.com/uber/NullAway/commit/a102b704).

Suggested change:

```java
   * Infers a generic method reference's type argument nullability from its known target type before
   * checking target compatibility. Reuses a cached failure or a solution containing bindings for
   * this reference's type variables. Otherwise, runs inference here: either no enclosing generic
   * call covered the reference, e.g., an argument of a non-generic method, or the enclosing call's
   * solution has no bindings for it, e.g., a reference returned from a lambda argument.
```

F20 minor, pre-existing [GenericsChecks.java:2731](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2731-L2742), outside the diff: The Javadoc says javac computes the conditional's type parameter nullability, but the check uses the recovered or inferred target.

Problem: A maintainer who trusts it would read `ASTHelpers.getType(tree)`, whose nested annotations can be missing. The method now delegates to `checkConditionalOrSwitchResults`, which compares with the cached or recovered target and returns early without one. The sentence, `Note that the type parameter nullability for <em>c</em> is computed by javac and reflects what is required of the surrounding context`, was already there; the change rewrites the body below it.

Proposed solution: Say that the nullability of c comes from its target type, as inferred by an enclosing generic call or recovered from the parent context, and link `checkConditionalOrSwitchResults`.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.

F28 minor [NullAway.java:608](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L608-L615), outside the diff: An assignment to an element of an unmarked array field is checked against nested nullability that the field leaves unspecified.

Problem: An assignment to the field itself is exempt. For an element, `ASTHelpers.getSymbol` can return null, so the exemption finds no symbol. The base reports only the plain value, and a conditional over plain values; the change extends the false error to method references and switch results.

Reproducer:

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

Proposed solution: F1 carries the fix: the target of an assignment to an array element has to take its answer from the declaration of the array, and `matchAssignment` has to use the same answer for a plain value. If F1 is deferred, this finding is deferred with it.

Accepted when: `Lib.sups[0] = switch (k) { default -> Test::nullableElements; }` reports nothing either. The same assignments to a marked array field are still reported.

F29 minor [GenericsChecks.java:4306](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L4306-L4311), outside the diff: A call with a PolyNull library model is resolved without the switch's target, so a compatible switch result is now rejected.

Problem: It needs `JSpecifyExperimental` and a custom library model that links the nested nullability of the return type. The same call assigned directly, returned, or used as a conditional arm is accepted. The method returns unless the direct parent is an `AssignmentTree`, a `VariableTree`, a `ReturnTree`, or a `ConditionalExpressionTree` ([GenericsChecks.java:4306-4311](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L4306-L4311)). The base already rejects it as a direct method argument, `takeNullable(PolyNullMethods.varargsContents(o))`.

Reproducer:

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

Proposed solution: F4 carries the fix: the constraint has to be added wherever the shared recovery finds a target for the call, instead of for a list of parents. Adding the parents of a switch result to the list would still miss the direct method argument. If F4 is deferred, this finding is deferred with it.

Accepted when: the switch returned from a method, `yield PolyNullMethods.varargsContents(o)`, and the switch passed to `static void takeNullable(List<@Nullable Object> l)` report nothing either.

F21 nit [GenericInferenceErrorReportingTests.java:365](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericInferenceErrorReportingTests.java#L365-L367): The case `compatibleReference` passes a lambda, so the test has no compatible method reference.

Problem: The two failing cases beside it pass method references, so this case does not show that a compatible reference in the same position reports nothing. Introduced in [`45b6c75a`](https://github.com/uber/NullAway/commit/45b6c75a).

Suggested change:

```java
              static <T extends @Nullable Object> T nullableId(T value) { return value; }
              void compatibleReference() {
                accept(Test::nullableId, "");
              }
```

F22 nit [GenericsChecks.java:3086](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3086-L3096): Two adjacent comments both say that the visitor checks the method reference later.

Problem: Introduced in [`001af54a`](https://github.com/uber/NullAway/commit/001af54a).

Suggested change:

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

F23 nit [GenericsChecks.java:2899](https://github.com/uber/NullAway/blob/158d0ff2/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2899-L2900): The step numbering starts at 2 and counts three cases, since the change removed step 1 and added a lambda case.

Problem: The change deletes `// 1. Climb up to corresponding "assignment-like" context:` and keeps `// 2. We are at the right point in the tree now. Three cases:`.

Proposed solution: Drop the step number `2.` and the count, and the labels `2b.`, `2c.`, and `Also 2c` from the comments of the following branches.
