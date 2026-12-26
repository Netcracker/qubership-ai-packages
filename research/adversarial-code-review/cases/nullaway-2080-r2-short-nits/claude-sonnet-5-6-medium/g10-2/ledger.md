# Review ledger: Check method references and switch results against inferred target types (issue 2063)

/var/tmp/eval-247/tmp/tmp.Nkq755myfy/repo · revision 158d0ff2e717c5866808d123e1b6851a9e16d2cc

Result: REQUEST_CHANGES (4 major, 6 minor, 5 nit)
Axes run: correctness (single, profile medium; read-gap pass over 412 lines; not read: 0 of 498 lines, scanned only: 0, shards/unread.md), performance (single, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 2341 lines; test-authoring skill not installed, its checklist not applied), naive-reader (group-1, profile medium), change-description (group-1, profile medium; change-description-authoring not installed), comments (group-1, profile medium; javadoc-authoring and english-developer-style not installed), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 lines), architecture (group-2, profile medium), docs-pages (group-2, profile medium; docs-page-authoring, english-developer-style, telemetry-authoring not installed), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium; docs-page-authoring, english-developer-style, telemetry-authoring not installed), telemetry (group-2, profile medium; docs-page-authoring, english-developer-style, telemetry-authoring not installed), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (swept family D1; root-cause finding F1); skipped: security (no trust boundary, secret, or dependency changed), concurrency-lifecycle (no thread, lock, or resource ownership changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: measurements (diff coverage ran (212/212 lines, 139/146 branches; nullaway and jdk-recent tests and buildWithNullAway passed); mutation testing did not run: pitest-command-line 1.30.1 not cached, Gradle offline)
Not checked: Mutation testing did not run, because PIT is not available offline, so whether the tests notice a wrong change to each changed line was checked only by hand edits of selected behaviors; The tests and the diagnostic text were not checked against a full test-quality or telemetry checklist, which was not available, so some weak assertions or unclear messages may remain unreported; Tests ran on the default JDK and Error Prone configuration only, not on the oldest supported Error Prone version

## Class C1: Targets from unmarked declarations are checked

Root cause: Whether a target type comes from unmarked code is asked at individual comparisons instead of being decided where the target is recovered and carried with it; F1 carries the fix.

### F1 major: Targets that come from unmarked methods and constructors are now checked for nested nullability in method references, switch results, and lambda results, so code that compiled cleanly gets new errors. (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2938-2952` · Confidence: high

- Problem: It happens in JSpecify mode, also where the functional interface itself is checked, such as `java.util.function.Function` (checked even under `OnlyNullMarked`) or a marked interface of your own. Arguments of calls to unmarked code are otherwise exempt from generics checks (`Legacy.take(l)` and `Legacy.takeF(s -> nl(s))` stay silent), so callers of unannotated libraries see new build failures. The cause is that whether a target is unmarked is asked at individual comparisons and not where the target is recovered, so the result and reference checks, which recover it again or fall back to javac's type, miss the exemption.
- Evidence:
  - fact: Compiled with JSpecifyMode and OnlyNullMarked at 26e047d6 and 158d0ff2: the calls in the reproducer marked `head: error` report "referenced method returns List<@Nullable String>, but functional interface method returns List<String>, ..." or "Switch/Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>, ..." at head only. `takeF(b ? Test::nl : Test::nl)` and a block lambda returning `b ? l : l` are new errors too.
  - fact: `Legacy.take(b ? l : m)`, a plain conditional argument, already reports at base; that one form is older than the change.
  - fact: `GenericsChecks.java:2944-2952` returns the formal parameter type of any invoked method without asking whether the method is unmarked. `GenericsChecks.java:3159-3166` exempts a method reference only when the functional interface method is unmarked, although its comment says "as for the arguments of a call to an unmarked method". `checkConditionalOrSwitchResults` has no unmarked exemption.
  - fact: `NullAway.java` runs the call-site check only to "perform generics checks for calls to annotated methods in JSpecify mode".
  - fact: With `@NullUnmarked static class Legacy { static <T> void gen(Function<T, List<String>> f, T t) {} <T> Legacy(Function<T, List<String>> f, T t) {} }`, `Legacy.gen(Test::nl, "a")`, `new Legacy(Test::nl, "a")`, and `Legacy.gen(s -> b ? l : l, "a")` are silent at 26e047d6 and report at 158d0ff2. `getTargetTypeFromParentContext` returns no target for a call that needs inference (`GenericsChecks.java:2932-2937`), so `getMethodReferenceType` falls back to javac's type (`GenericsChecks.java:3248-3250`).
  - fact: Markedness is asked at `NullAway.java:608`, `NullAway.java:1438`, `NullAway.java:2579` (under `isMethodAnnotated`), and `GenericsChecks.java:3163`, `:3355`, `:3380`. `getTargetTypeFromParentContext` and `checkConditionalOrSwitchResults` ask it nowhere.
- Reproducer:

  ```java
  // JSpecify mode, inside a @NullMarked class
  @NullUnmarked static class Legacy {
    interface Src { List<String> get(); }
    static void src(Src s) {}
    static void take(List<String> l) {}
    static void takeF(Function<String, List<String>> f) {}
    Legacy(Function<String, List<String>> f) {}
    static <T> void gen(Function<T, List<String>> f, T t) {}
    <T> Legacy(Function<T, List<String>> f, T t) {}
    Legacy() {}
  }
  static List<@Nullable String> nl(String s) { throw new RuntimeException(); }
  void f(List<@Nullable String> l, List<@Nullable String> m, boolean b, int k) {
    Legacy.take(l);                                        // base and head: silent
    Legacy.takeF(s -> nl(s));                              // base and head: silent
    Legacy.takeF(Test::nl);                                // base: silent; head: error
    new Legacy(Test::nl);                                  // base: silent; head: error
    Legacy.takeF(switch (k) { default -> Test::nl; });     // base: silent; head: error
    Legacy.take(switch (k) { default -> l; });             // base: silent; head: error
    Legacy.src(() -> b ? l : l);                           // base: silent; head: 2 errors
    Legacy.src(() -> switch (k) { default -> l; });        // base: silent; head: error
    Legacy.gen(Test::nl, "a");                             // base: silent; head: error
    new Legacy(Test::nl, "a");                             // base: silent; head: error
    Legacy.gen(s -> b ? l : l, "a");                       // base: silent; head: 2 errors
  }
  // expected: every line silent
  ```

- Proposed solution: Decide once, where the target is supplied (`getTargetTypeFromParentContext`, `GenericsChecks.java:2886`), whether it comes from unmarked code (method or constructor parameter, field, functional interface return or method). Carry that with the target, with what `inferredPolyExpressionTypes` caches, and from a lambda's target to the results in its body, and have every nested-nullability comparison consult it. Such a target still feeds inference. It must also be known where no target is recovered: an argument of a generic unmarked method or constructor is checked against javac's type (`GenericsChecks.java:3245`), or through the lambda's type cached at `GenericsChecks.java:1563`.
  
  The comparisons this covers: assignment (`NullAway.java:608`, already exempt), switch results (`NullAway.java:855`, `GenericsChecks.java:2762`, not exempt), conditional arms (`NullAway.java:2379`, not exempt), returns (`NullAway.java:1438`, already exempt), arguments (`NullAway.java:2579`, `GenericsChecks.java:3132`, already exempt for their own comparison), target recovery (`GenericsChecks.java:2886`, does not ask), method references (`GenericsChecks.java:3163`, asks only about the reference's own functional interface), the javac-type fallback for references (`GenericsChecks.java:3245`, not exempt for generic unmarked calls), overrides (`GenericsChecks.java:3355`, already exempt), and explicit lambda parameters (`GenericsChecks.java:3380`, already exempt).
  
  Where `java.util.function.Supplier` is unmarked, this also drops the warnings that commit b15066de shows for conditional and switch lambda bodies assigned to a `Supplier`, so its description should use a marked interface.
- Retest: With the unmarked class above, every call in the reproducer, `Legacy.takeF(b ? Test::nl : Test::nl)`, and a conditional nested in a switch arm (`Legacy.take(switch (k) { default -> b ? l : l; })`) report nothing, while the same calls to @NullMarked declarations still report. The same holds for targets from unmarked fields and functional interface return types.

### F16 major: A switch result, method reference, or lambda conditional assigned to a field of unmarked code is now checked against the field's unspecified type, although assigning the plain value is exempt. (correctness, compatibility)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2900-2903` · Confidence: high

- Problem: In JSpecify mode, `Legacy.field = l` stays silent because `matchAssignment` skips unannotated fields, but `Legacy.field = switch (k) { default -> l; }`, `Legacy.fnField = Test::nl`, and a lambda body with a conditional or switch now fail the build, so code that compiled cleanly against unannotated fields gets new errors.
- Evidence:
  - fact: Compiled with JSpecifyMode and OnlyNullMarked at 26e047d6 and 158d0ff2: the lines marked `head: error` report only at head; `Legacy.field = l` and `Legacy.fnField = s -> nl(s)` are silent at both. `fnField = switch (k) { default -> Test::nl; }` and a switch lambda body are new errors too.
  - fact: `NullAway.java:608-611` returns early for `codeAnnotationInfo.isSymbolUnannotated(assigned, ...)` ("assigning to symbol that is unannotated"), but the conditional, switch, and method reference visitors run on their own and recover the field's type through `getTargetTypeFromParentContext` (`GenericsChecks.java:2901-2903`) without asking the same.
  - fact: `Legacy.field = b ? l : l` already reports at base; that one form is older than the change.
- Reproducer:

  ```java
  // JSpecify mode, inside a @NullMarked class
  @NullUnmarked static class Legacy {
    static List<String> field;
    static Function<String, List<String>> fnField;
  }
  static List<@Nullable String> nl(String s) { throw new RuntimeException(); }
  void f(List<@Nullable String> l, boolean b, int k) {
    Legacy.field = l;                                      // base and head: silent
    Legacy.field = switch (k) { default -> l; };           // base: silent; head: error
    Legacy.fnField = Test::nl;                             // base: silent; head: error
    Legacy.fnField = b ? Test::nl : Test::nl;              // base: silent; head: 2 errors
    Legacy.fnField = s -> b ? nl(s) : nl(s);               // base: silent; head: 2 errors
  }
  // expected: every line silent
  ```

- Proposed solution: Fixed by the change F1 asks for, which takes the unmarked state where the target is recovered, field targets included; no separate change here. If F1 is deferred, this is deferred with it.
- Retest: With the class above, every assignment in the reproducer and a conditional nested in a switch arm (`Legacy.field = switch (k) { default -> b ? l : l; }`) report nothing, while the same assignments to fields of a @NullMarked class still report.

### F4 minor: Method references, conditional results, and switch results in the body of a lambda are checked against an unmarked functional interface's return type, although a directly assigned method reference to an unmarked interface is exempt. (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2928` · Confidence: medium

- Problem: Under `OnlyNullMarked`, `java.util.function.Supplier` is unmarked: `Supplier<List<String>> s = () -> nl();` and `Supplier<List<String>> s = Test::nl;` are accepted, but `() -> b ? nl() : other` and the switch form are now errors on code that compiled before. The same holds for any @NullUnmarked interface, including a lambda that returns a method reference.
- Evidence:
  - fact: Compiled at both revisions with JSpecifyMode and OnlyNullMarked: `cond` and its switch form are clean at base and report "Conditional/Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>" at head; `plain` is clean at both.
  - fact: `Unm<Function<String, List<String>>> s = () -> Test::nlOf;` and its `return` block form are clean at 26e047d6 and report "referenced method returns List<@Nullable String>" at 158d0ff2: `GenericsChecks.java:3159-3166` asks about the reference's own functional interface (`Function`), not the lambda's.
  - fact: Commit b15066d claims the new check with `Supplier<List<String>>` examples; commit 529077c and GenericsChecks.java:3159-3167 exempt unmarked functional interface methods for method references.
  - inference: The commit message may intend the Supplier warnings, since the type arguments are written in marked code; it does not say how that squares with the method-reference exemption.
- Reproducer:

  ```java
  @NullUnmarked interface Unm<T> { T get(); }
  static List<@Nullable String> nl() { throw new RuntimeException(); }
  void plain() { Unm<List<String>> s = () -> nl(); }  // head: clean
  void cond(boolean b) {                              // base: clean, head: error
    Unm<List<String>> s = () -> b ? nl() : new ArrayList<>();
  }
  static List<@Nullable String> nlOf(String s) { throw new RuntimeException(); }
  void ref() {                                        // base: clean, head: error
    Unm<Function<String, List<String>>> s = () -> Test::nlOf;
  }
  // expected: all clean
  ```

- Proposed solution: Fixed by the change F1 asks for, which carries the unmarked state of the lambda's functional interface to the results in its body; no separate change here. If F1 is deferred, this is deferred with it.
- Retest: For an @NullUnmarked `Unm<T>`, conditional and switch lambda bodies returning List<@Nullable String> into `Unm<List<String>>`, the same nested one lambda deeper, and `() -> Test::nlOf` with its block form into `Unm<Function<String, List<String>>>` report nothing; with a @NullMarked interface they still report.

## Findings without a class

### F2 major: A conditional or switch in a lambda passed to a generic method is checked against javac's lambda type, which drops nested @Nullable, so correct code now warns. (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2928` · Confidence: high

- Problem: This happens when the functional interface's return type is a type variable bound to a type with nested @Nullable, such as List<@Nullable String>. Even `x -> flag ? x : x`, which returns its argument unchanged, gets one warning per arm; the base reports nothing.
- Evidence:
  - fact: A CompilationTestHelper run of this source at 158d0ff2 (JSpecifyMode, OnlyNullMarked) reports on both methods, twice each: "Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>" and the "Switch expression" form. javac with the base GenericsChecks classes reports nothing on either.
  - fact: GenericsChecks.java:2921 takes `getPolyExpressionType(lambda)` as the lambda's type. For a lambda argument of an inferred call, that value is stored at GenericsChecks.java:1550-1563 from `ASTHelpers.getType(argument)` through `updateTypeWithInferredNullability(..., typeVarNullability, ...)`.
  - inference: That update applies the nullability inferred for U itself, not the annotations nested in the type bound to U, so the return type read at line 2927 is List<String>.
  - fact: The same false warnings appear for `x -> { return f ? x : bad; }` and for `Opt.of(bad).map(x -> f ? x : bad)`, where `<U> Opt<U> map(Fn<? super T, ? extends U> f)` is declared in marked code and `bad` is a List<@Nullable String>.
  - fact: The verifier reproduced it at both revisions: with `Function` and with an equivalent interface declared in the @NullMarked source, head reports 8 errors over the conditional, switch, block-body, and non-`@Nullable`-bounded forms, and base reports none.
- Reproducer:

  ```java
  @NullMarked class Test {
    static <T extends @Nullable Object, U extends @Nullable Object> void ap(T t, Function<T, U> g) {}
    void conditional(boolean f, List<@Nullable String> values) {
      ap(values, x -> f ? x : x); // base: silent; head: 2 errors; expected: silent
    }
    void switched(int k, List<@Nullable String> values) {
      ap(values, x -> switch (k) { case 0 -> x; default -> x; }); // base: silent; head: 2 errors
    }
  }
  ```

- Proposed solution: The return target of such a lambda must carry the nested nullability of the type inference bound to the type variable (here List<@Nullable String>); where that is not known, the results should not be checked against javac's unannotated type.
- Retest: Both methods in the reproducer give no warning, and so does the block-bodied `ap(values, x -> { return f ? x : x; })`; an arm of type List<@Nullable String> returned from a lambda whose declared target return type is List<String> still warns.

### F3 major: No test asserts the new mismatch diagnostic for a conditional or switch expression returned from a lambda; the whole suite passes with that check disabled. (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929` · Confidence: high

- Problem: A later change could drop these warnings, which commit b15066de announces as new behavior, without any test failing. The tests that return a conditional or switch from a lambda use only compatible method references.
- Evidence:
  - fact: Commit b15066de: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type, so these also report nested nullability mismatches".
  - fact: `GenericMethodLambdaOrMethodRefArgTests.java:303-310` (`switchInLambda`, `switchYieldInLambda`, `switchInBlockLambda`) expect no diagnostic.
  - fact: Mutation: `checkConditionalOrSwitchResults` returns early when any ancestor of the expression is a `LambdaExpressionTree`. `./gradlew :nullaway:test` and `:jdk-recent-unit-tests:test` still pass.
  - fact: The reproducer's three cases report at 158d0ff2 and not at 26e047d6.
- Reproducer:

  ```java
  interface Src<T extends @Nullable Object> { T get(); } // @NullMarked, like the enclosing class
  void conditional(boolean flag, List<@Nullable String> n, List<String> s) {
    // BUG: Diagnostic contains: Conditional expression must have type
    Src<List<String>> f = () -> flag ? n : s;
  }
  void switched(int k, List<@Nullable String> n) {
    // BUG: Diagnostic contains: Switch expression must have type
    Src<List<String>> f = () -> switch (k) { default -> n; };
  }
  void block(int k, List<@Nullable String> n) {
    // BUG: Diagnostic contains: Switch expression must have type
    Src<List<String>> f = () -> { return switch (k) { default -> n; }; };
  }
  ```

- Proposed solution: Add incompatible cases, one method each, for a conditional arm and a switch result in an expression lambda, and for a result returned from a block lambda. A @NullMarked functional interface keeps them valid whatever is decided for unmarked ones.
- Retest: Tests expect the mismatch diagnostic for a conditional and a switch returned from an expression lambda and from a block lambda, and fail when results inside lambdas are not checked.

### F6 minor: On-demand inference gets no target for a generic call used as a switch result, so one bad argument now yields two contradictory errors. (change-reach, simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4084-4094` (outside the diff) · Confidence: high

- Problem: The visitor infers T as @NonNull from the switch target and rejects the argument, while dataflow infers the same call with no target as T = @Nullable and also reports the switch result as @Nullable. A conditional arm gets only the argument error.
- Evidence:
  - fact: With JSpecifyMode, `String swRet(int k) { return switch (k) { default -> id(null); }; }` reports only the return error at 26e047d6, and both the return error and the argument error at 158d0ff2; `b ? id(null) : ""` reports only the argument error at both. A field assignment of a switch with `yield id(null)` and a method argument double the same way.
  - fact: `GenericsChecks.java:4084` matches only `exprParent instanceof ConditionalExpressionTree`; a switch result's parent is a CaseTree or YieldTree.
  - fact: `addPolyNullResultConstraintsFromDirectAssignmentContext` returns unless the parent is an assignment, variable, return, or ConditionalExpressionTree.
  - fact: `getOutermostConditionalExpressionPath` (`GenericsChecks.java:3039`) is a second walk up conditional parents beside `getEnclosingResultExpressionPath`, and only the new one knows switch expressions.
- Reproducer:

  ```java
  static <T extends @Nullable Object> T id(T t) { return t; }

  String condRet(boolean b) { return b ? id(null) : ""; }
  // head: one error, "passing @Nullable parameter 'null' where @NonNull is required"

  String swRet(int k) { return switch (k) { default -> id(null); }; }
  // head: two errors:
  //   "returning @Nullable expression from method with @NonNull return type"
  //   "passing @Nullable parameter 'null' where @NonNull is required"
  // expected: only the second, as for the conditional
  ```

- Proposed solution: `getDirectCallContextForInference` and `addPolyNullResultConstraintsFromDirectAssignmentContext` should find the target of a switch result as they do for a conditional arm, through the climb `getEnclosingResultExpressionPath` already does, which also makes `getOutermostConditionalExpressionPath` (its only use is here) redundant. That change alone is not enough: in a prototype it fixed `return switch ... yield id(null)` but arrow bodies in return and argument position still reported both errors.
- Retest: `return switch (k) { default -> id(null); };`, its `yield` form, a field assignment of it, and `take(switch (k) { default -> id(null); })` each report exactly one error, the argument one.

### F7 minor: Calling `TreePath.getPath` once per switch result rescans the switch each time, so checking a switch expression is quadratic in its number of cases. (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2775` · Confidence: high

- Problem: Each search starts at the switch, so N results cost about N^2/2 case visits. This runs in JSpecify mode for every switch expression with a target type, and again in `generateConstraintsForPseudoAssignment` for a switch passed to a generic method. The cost is a few milliseconds up to a few hundred cases and only shows on very large generated switches, but the repository's rule is not to repeat work that grows with the code checked.
- Evidence:
  - fact: GenericsChecks.java:2774-2775: `for (ExpressionTree result : results) {` / `TreePath resultPath = castToNonNull(TreePath.getPath(state.getPath(), result));`. The same call is at GenericsChecks.java:1860, inside the loop over `NullabilityUtil.getSwitchExpressionResults(switchExpressionTree)`.
  - fact: A javac tree API probe (JDK 25) timing only the `TreePath.getPath` calls over all arrow cases took about 1 ms at 100 cases, 5 ms at 500, 35 ms at 1000, 0.1 s at 2000, and 1.2-1.6 s at 8000. In a full compile of a 2000-case switch, other costs present with JSpecify mode off too dominate.
  - inference: SwitchExpressionWorkTests counts only reads of the case list, so it does not observe these searches.
- Reproducer:

  ```java
  @NullMarked class Test {
    String f(int k) {
      return switch (k) {
        case 0 -> "v0";
        // ... case i -> "vi"; for several thousand i
        default -> "d";
      };
    }
  }
  // current: one TreePath.getPath scan of the switch per result (quadratic)
  // expected: all result paths found in one traversal of the switch
  ```

- Proposed solution: Obtain the paths of all results in one traversal of the switch, for example by having the result collector (NullabilityUtil.getSwitchExpressionResults or a variant) record each result's TreePath under the switch's path as it scans, and use those paths at both call sites.
- Retest: A test counting the work done to locate result paths, for a switch with many cases and a target type, both returned and passed to a generic method, shows it grows linearly with the number of cases.

### F8 minor: No test covers a mismatched switch or conditional argument to a generic method, so dropping the cached-target half of this guard passes the whole suite. (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2765-2769` · Confidence: high

- Problem: For an argument of a generic call the parent context supplies no target, so only `inferredPolyExpressionTypes.containsKey(tree)` lets the results be checked. Without it the warning disappears silently. For switch expressions this warning is new in this change.
- Evidence:
  - fact: Mutation: removing `&& !inferredPolyExpressionTypes.containsKey(tree)` at `GenericsChecks.java:2767`; `./gradlew :nullaway:test` and `:jdk-recent-unit-tests:test` both still pass.
  - fact: A test with the reproducer passes at head and fails under that mutation. At base 26e047d6 it fails on the switch case (no diagnostic).
  - fact: The only incompatible switch argument with a plain value, `incompatibleSwitchValueArgument` (`GenericMethodLambdaOrMethodRefArgTests.java:312`), calls `acceptNonNull`, which is not generic.
- Reproducer:

  ```java
  static <U> void m(List<String> a, U u) {}
  void switched(int k, List<@Nullable String> n) {
    // BUG: Diagnostic contains: Switch expression must have type
    m(switch (k) { default -> n; }, "");
  }
  void conditional(boolean f, List<@Nullable String> n) {
    // BUG: Diagnostic contains: Conditional expression must have type
    m(f ? n : n, "");
  }
  ```

- Proposed solution: Add a switch case and a conditional case passed to a generic method whose parameter at that position does not mention the method's type variable.
- Retest: A test passes a mismatched switch expression to a generic method, expects the switch mismatch diagnostic, and fails when cached argument targets are ignored by the result check.

### F9 minor: The claim that a switch selector does not inherit the switch result's target has no negative test. (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2991-3001` · Confidence: high

- Problem: Labels and guards have controls, but an implementation that also climbs from the selector reports a false mismatch and passes every test.
- Evidence:
  - fact: Javadoc at `GenericsChecks.java:2975-2976`: "Switch selectors, labels, and guards do not inherit the result target".
  - fact: Mutation: adding `else if (parent instanceof SwitchExpressionTree) { expressionPath = parentPath; }` to the climb; `./gradlew :nullaway:test` and `:jdk-recent-unit-tests:test` both still pass, while the reproducer then reports a diagnostic. It reports none at head.
- Reproducer:

  ```java
  // pattern switch on a List selector: Java 21+, so this belongs in jdk-recent-unit-tests
  List<String> selectorIsNotAResult(boolean flag, List<@Nullable String> n, List<String> s) {
    // no diagnostic expected
    return switch (flag ? n : n) { default -> s; };
  }
  ```

- Retest: A test with a conditional selector whose arms do not match the switch result target expects no diagnostic, and fails if the selector inherits that target.

### F10 minor: The Javadoc of getEnclosingResultExpressionPath says the result "contains" the tree, but the method also climbs from a conditional's condition, which is not a result. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2974-2976` · Confidence: high

- Problem: A reader relying on this would expect a condition to get no result target, as switch guards and selectors do; it gets the conditional's target.
- Evidence:
  - fact: GenericsChecks.java:2974: "Finds the outermost conditional or switch expression whose result contains {@code tree}."
  - fact: GenericsChecks.java:2991-2992 sets expressionPath = parentPath for any child of a ConditionalExpressionTree, including the condition.
  - fact: The Javadoc of getTargetTypeFromParentContext says it handles "the arms and condition of a conditional expression" (GenericsChecks.java:2875).
- Suggestion:

  ```java
     * Finds the outermost conditional or switch expression that {@code tree} belongs to, climbing
     * from any operand of a conditional, including its condition, and from switch arrow bodies and
     * yield values. Parentheses do not change the target. Switch selectors, labels, and guards do not
     * inherit the result target.
  ```

- Retest: The helper's Javadoc and its behavior for a conditional's condition agree.

### F11 nit: The explicit arguments that "can still constrain an enclosing call" read as method arguments; say "explicit type arguments". (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:145-148` · Confidence: high

- Evidence:
  - fact: GenericsChecks.java:145: "Only omitted type arguments are inferred; explicit arguments can still constrain an"
- Suggestion:

  ```java
     * result. Only omitted type arguments are inferred; explicit type arguments can still constrain
     * an enclosing call. If a tree is absent, no inference result has been cached for that site.
     */
    private final Map<Tree, CallInferenceResult> inferredTypeVarNullabilityForGenericCalls =
  ```

- Retest: The map's Javadoc names explicit type arguments.

### F12 nit: "A lambda's declared return type" does not say it means the enclosing lambda, not the returned lambda being cached. (naive-reader)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2544-2546` · Confidence: high

- Problem: The comment is about two lambdas (the returned one and the one that returns it) and calls both "lambda", so a reader takes the unsubstituted return type to be the returned lambda's.
- Evidence:
  - fact: GenericsChecks.java:2544-2546: "A lambda's declared return type may be an unsubstituted type variable, so recover its instantiated return type from the parent context before caching the returned lambda."
  - fact: getTargetTypeFromParentContext takes the return type of the enclosing lambda's functional interface method (GenericsChecks.java:2919-2928).
- Suggestion:

  ```java
        // Lambda parameter checking needs the target's nested annotations in the cache. The declared
        // return type of an enclosing lambda may be an unsubstituted type variable, so recover its
        // instantiated return type from the parent context before caching the returned lambda.
  ```

- Retest: The comment distinguishes the enclosing function from the returned lambda.

### F13 nit: inferredPolyExpressionTypes is documented as holding context-derived types, but it now also stores javac's attributed type for a method reference with no recovered target. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:157-158` · Confidence: high

- Evidence:
  - fact: getMethodReferenceType returns ASTHelpers.getType(tree) when targetType is null (GenericsChecks.java:3239-3242), and inferAndCheckMethodReferenceNullability stores that with inferredPolyExpressionTypes.putIfAbsent(tree, targetType) (line 3157).
- Suggestion:

  ```java
    /**
     * Maps poly expressions to their context-derived types, or, for a method reference with no
     * recovered target, to javac's attributed type.
     */
    private final Map<Tree, Type> inferredPolyExpressionTypes = new LinkedHashMap<>();
  ```

- Retest: The field's Javadoc covers every value stored in the map.

### F14 nit: The @return of inferAndCheckMethodReferenceNullability is false for a non-generic referenced method even when an enclosing call already reported a failure involving the reference. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3151-3154` · Confidence: high

- Problem: Joint inference records every method reference, generic or not, so the documented condition can hold while the method returns false. The only caller uses the value to skip the method's own type variables, so behavior is unaffected.
- Evidence:
  - fact: generateConstraintsForPseudoAssignment adds every MemberReferenceTree to allCalls (GenericsChecks.java:1881).
  - fact: inferMethodReferenceTypeArguments returns null for a non-generic method or explicit type arguments before reading the cache (lines 3278-3281), so warnedAboutInferenceFailure is false.
- Suggestion:

  ```java
     * @return whether the referenced method is generic with omitted type arguments and an inference
     *     failure involving this reference was already reported, on the reference or on an enclosing
     *     call; always {@code false} for an unmarked target
     */
    public boolean inferAndCheckMethodReferenceNullability(
  ```

- Retest: The @return text is true for a non-generic method reference inside a failed generic call.

### F15 nit: The new comment capitalizes "Later" after a semicolon. (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3088` · Confidence: high

- Evidence:
  - fact: `GenericsChecks.java:3088`: "// Later, when we visit the MemberReferenceTree directly," follows a line ending in a semicolon.
- Suggestion:

  ```java
                  // later, when we visit the MemberReferenceTree directly,
  ```

- Retest: The sentence is punctuated consistently.

## Older than this change

### F5 minor, pre-existing: A lambda that returns a mismatched value directly is accepted, while the same value returned through a conditional or switch is now rejected. (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2928` · Confidence: high

- Problem: So rewriting `() -> flag ? nl() : x` as an `if` with two returns silences the error this change adds.
- Evidence:
  - fact: Compiled with a marked `Src` and `nl()` returning List<@Nullable String>: `() -> nl()`, `() -> { return nl(); }`, and `() -> () -> nl()` are silent at both 26e047d6 and 158d0ff2; the conditional body reports at 158d0ff2 only.
  - fact: Commit b15066de: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type"; no commit message claims plain lambda results.
- Reproducer:

  ```java
  interface Src<T extends @Nullable Object> { T get(); }
  Src<List<String>> a = () -> nl();                              // head: clean, expected: error
  Src<List<String>> b = () -> { return nl(); };                  // head: clean, expected: error
  Src<List<String>> c = () -> flag ? nl() : new ArrayList<>();   // head: error
  ```

- Proposed solution: In a follow-up, check plain lambda results, expression and block bodies, against the same functional interface return type, with the same treatment of unmarked targets.
- Retest: `Src<List<String>> s = () -> nl();`, its block form, and a nested `() -> () -> nl()` report a mismatch, or the description names plain lambda results as not checked.
- Disposition: follow_up
- Follow-up: not filed
