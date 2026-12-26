# Review ledger: Preserve inferred targets for method references and switch or conditional results

26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8..158d0ff2e717c5866808d123e1b6851a9e16d2cc · revision 158d0ff2e717c5866808d123e1b6851a9e16d2cc

Result: REQUEST_CHANGES (2 major, 9 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), performance (single, profile medium; run a second time because the first run's files were deleted; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 2341 lines (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium; description skill not installed; judged from commit messages), comments (group-1, profile medium; doc-comment skill not installed), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium; documentation-page skill not installed), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; telemetry skill not installed, so its checklist was not run; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 498 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (diff coverage and diff mutation coverage; PIT 1.30.2 used because 1.30.1 is not cached), family-sweep (one family swept after verification); skipped: problem-fit (the change fixes wrong diagnostics and claims no speed, memory, or capacity benefit), concurrency-lifecycle (no threads, locks, shutdown, or resource ownership changed), security (no trust boundary, input handling, secret, or dependency changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: No pull request title or description was available, and the guidance for writing change descriptions was not available either, so only the commit messages were judged and the title and description went unchecked; Javadoc and inline comments were reviewed without the Java doc-comment guidance, so conventions it would add beyond the repository's own rules went unchecked; Documentation pages were reviewed without the documentation-page guidance, and the external wiki on JSpecify support was not read, so whether users need a documentation update for the new warnings was judged only from the repository; The new and changed diagnostics were reviewed without the telemetry guidance or its checklist, so whether each message tells users what failed and what to do was only partly checked; Only the main `test` task and the recent-JDK tests were run, not `testJdk*`, `testErrorProneOldest` or `buildWithNullAway`, so behavior on other JDKs, on the oldest supported Error Prone, and NullAway's check of its own sources went unchecked

## Class C1: Nested nullability is compared against unmarked and raw targets

Root cause: No single place decides whether a contextual target's nested nullability must be matched, so each check applies its own subset of the unmarked and raw exemptions (F16).

### F1 major: Method references, switch results and lambda-returned conditionals targeting a parameter or field declared in `@NullUnmarked` code now report nested nullability mismatches (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3159-3166` · Confidence: high

- Problem: The declaring code is unmarked, so the nullness of the target's type arguments is unspecified, yet they are treated as @NonNull and previously clean code gets errors. The method-reference check only asks whether the functional interface method is unmarked, and the switch and lambda-result checks do not ask at all.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, CompilationTestHelper under `./gradlew --offline :nullaway:test`: every statement marked `now: mismatch` above reports at 158d0ff2 and reports nothing at 26e047d6. The plain value `um2(nl())` is clean at both.
  - fact: GenericsChecks.java:3159-3160: `Type arguments of an unmarked functional interface method have unspecified nullness, as for the arguments of a call to an unmarked method.` Only the functional interface method (3161-3166) is tested.
  - fact: A plain conditional passed or assigned to the same unmarked targets (`um2(b ? nl() : nl())`, `U.l = b ? nl() : nl()`) reports at both 26e047d6 and 158d0ff2, so that form is older than the change.
  - inference: Members of unannotated third-party packages would go through the same symbol-based distinction and report too.
  - fact: Re-run at 26e047d6 and 158d0ff2 (CompilationTestHelper, JSpecify mode, AnnotatedPackages=com.uber): also reported only at the head are `U.umf(Test::nl, "")` with `@NullUnmarked static <S> void umf(F<List<String>> l, S s)`, and `U.v(switch (k) { default -> a; })` with an unmarked `v(List<String>... l)`.
- Reproducer:

  ```java
  @NullMarked class Test {
    interface F<T extends @Nullable Object> { T get(); }
    static List<@Nullable String> nl() { throw new RuntimeException(); }
    @NullUnmarked static void um(F<List<String>> f) {}
    @NullUnmarked static void um2(List<String> l) {}
    @NullUnmarked static class U { static F<List<String>> f; static List<String> l; U(F<List<String>> x) {} }
    void t(int k, boolean b) {
      um(Test::nl);                             // now: mismatch; expected: clean
      new U(Test::nl);                          // now: mismatch; expected: clean
      U.f = Test::nl;                           // now: mismatch; expected: clean
      um(() -> b ? nl() : nl());                // now: two mismatches; expected: clean
      um2(switch (k) { default -> nl(); });     // now: mismatch; expected: clean
      U.l = switch (k) { default -> nl(); };    // now: mismatch; expected: clean
      um2(nl());                                // clean
    }
  }
  ```

- Proposed solution: Fixed by F16, which decides from the declaring code whether a target binds nested nullability. If F16 is deferred, this change takes out the new nested comparisons against these targets, which it cannot decide without it.
- Retest: In a marked class, a method reference, a switch expression and a lambda returning a conditional, each producing List<@Nullable String>, passed to a @NullUnmarked method or constructor or assigned to a field of a @NullUnmarked class declared as List<String> or F<List<String>>, give no diagnostic, including a switch that yields from a block, a generic @NullUnmarked method and a varargs one; the same against a marked target still reports.

### F16 major: Whether a target's nested nullability must be matched is decided separately in 9 places, several of which ignore unmarked declarations or raw receivers (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2938-2952` · Confidence: high

- Problem: Each check applies its own subset of the exemptions (unannotated declaring symbol, raw type), so the same target is exempt for one expression form and reported for another, and clean unmarked or raw code gets errors.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, a CompilationTestHelper test run with `./gradlew --offline :nullaway:test`: the outcomes in the reproducer at 158d0ff2.
  - fact: The unannotated test appears at NullAway.java:608, 1438, 2537 and GenericsChecks.java:3161, 3355, 3380; the raw test is `isRaw()` on the target type at GenericsChecks.java:2537, 2771, 3077, which an unerased parameter type from a raw receiver passes.
  - fact: Re-run at 26e047d6 and 158d0ff2 (CompilationTestHelper, JSpecify mode, AnnotatedPackages=com.uber): `um(a)` is clean and `um(switch ...)` reports only at the head; on a raw receiver `g.f(Test::nl)` is clean at the head while `g.m(a)` reports.
- Reproducer:

  ```java
  // One unmarked target, different answers by expression form:
  @NullUnmarked static void um(List<String> l) {}
  um(a);                              // clean
  um(switch (k) { default -> a; });   // reported
  // One raw receiver, different answers by expression form:
  g.f(Test::nl);                      // clean (F<List<String>> parameter)
  g.m(a);                             // reported (List<String> parameter)
  ```

- Proposed solution: Compute once, in GenericsChecks, whether a target carries specified nested nullability, and carry the answer with the target type, as ValueTarget carries a declaration for top-level checks. Decide it from the declaration that supplies the target (invoked method or constructor, assigned field, the field or method behind an array element at any depth, functional interface method) and from the view of the member's owner (a non-static member seen through a raw owner is erased, as getGenericParameterNullnessAtInvocation already tests). Have every check consult it, including a check that reads a cached type, so returning no target from getTargetTypeFromParentContext is not enough. Skip only the nested comparison; method-reference inference still runs, since explicit `@Nullable` in unmarked code constrains it. Sites: GenericsChecks.java:1104 checkTypeParameterNullnessForAssignability with NullAway.java:608 (wrong: array elements, raw fields); GenericsChecks.java:2762 checkConditionalOrSwitchResults (wrong: unmarked, raw); GenericsChecks.java:2886 getTargetTypeFromParentContext (wrong: same); GenericsChecks.java:3066 compareGenericTypeParameterNullabilityForCall with NullAway.java:2579 (right for unmarked, wrong for raw); GenericsChecks.java:3154 inferAndCheckMethodReferenceNullability (wrong: unmarked declaring method or field; right for unmarked functional interface and raw receiver). Right already: GenericsChecks.java:2529 with NullAway.java:1438 (returns), GenericsChecks.java:3347 (overriding), GenericsChecks.java:3376 (explicit lambda parameters), GenericsChecks.java:1805 (constraints of generic inference).
- Retest: For an unmarked method, constructor, field and array element and for a raw receiver, constructor and field, a plain value, a conditional, a switch, a lambda returning a conditional and a method reference producing List<@Nullable String> give no diagnostic; the marked, parameterized equivalents of these still report.

### F3 minor: A conditional or switch argument to a method on a raw receiver, or to a raw constructor, is now checked against the unerased parameter type and reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2944-2952` · Confidence: high

- Problem: The call is raw, so javac erases the parameter to `List`, but the user is told the expression must have the unerased type (`List<T>`, or `List<String>` for a non-generic parameter type). Both forms were accepted before.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, CompilationTestHelper under `./gradlew --offline :nullaway:test`: 158d0ff2 reports the conditional (both arms) and the switch with `must have type List<T>`; 26e047d6 reports neither.
  - fact: The base took the method type from `ASTHelpers.getType(parentInvocation.getMethodSelect())`, which is javac's type at the call site; the head takes it from getInvokedMethodTypeAtCall, which starts from `methodSymbol.type`.
  - fact: A plain argument `g.m(a)` already reports `cannot be converted to List<T>` at both base and head, through compareGenericTypeParameterNullabilityForCall. That report is a false positive too (F17).
  - inference: The nested form would fail at this head, since its results are compared with the same cached formal parameter type.
  - fact: Re-run at 26e047d6 and 158d0ff2 (CompilationTestHelper, JSpecify mode, AnnotatedPackages=com.uber): `new G(f ? a : a)` with `G(List<String> l)` reports on both arms only at the head.
- Reproducer:

  ```java
  static class G<T> { void m(List<T> l) {} }
  @SuppressWarnings({"rawtypes","unchecked"})
  void t(G g, boolean f, int k, List<@Nullable String> a) {
    g.m(f ? a : a);                        // head: "Conditional expression must have type List<T> ..."; expected: clean
    g.m(switch (k) { default -> a; });     // head: "Switch expression must have type List<T> ..."; expected: clean
  }
  ```

- Proposed solution: Fixed by F16, which decides from the raw view whether a parameter binds nested nullability. If F16 is deferred, this change takes out the new nested comparisons against these targets, which it cannot decide without it.
- Retest: The two calls in the reproducer give no diagnostic, and so do a switch nested inside a conditional argument on a raw receiver and `new G(f ? a : a)` with a raw `G` whose constructor takes `List<String>`.

### F17 minor, pre-existing: A plain argument to a method or constructor invoked on a raw type is compared with the unerased parameter type and reported (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3077-3080` · Confidence: high

- Problem: The invocation is raw, so javac erases the parameter to `List`, and the parameter states no nested nullability. The user is nonetheless told that the value cannot be converted to `List<String>` or `List<T>`.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, a CompilationTestHelper test run with `./gradlew --offline :nullaway:test`: the three calls report at 26e047d6 and at 158d0ff2.
  - fact: `GenericsChecks.java:3072-3077` takes the type from getInvokedMethodTypeAtCall and skips only when `formalParameter.isRaw()`, which the unerased `List<String>` is not.
  - fact: The comment in getGenericParameterNullnessAtInvocation says of raw receivers: `javac erases these parameter types, and we intentionally do not try to recover a nullness contract after erasure`.
  - inference: The nested `List<List<String>>` form reports at this head in the same way.
- Reproducer:

  ```java
  static class G<T> { G() {} G(List<String> l) {} void m(List<String> l) {} void mt(List<T> l) {} }
  @SuppressWarnings({"rawtypes","unchecked"})
  void t(G g, List<@Nullable String> a) {
    g.m(a);      // now: cannot be converted to List<String>; expected: clean
    g.mt(a);     // now: cannot be converted to List<T>; expected: clean
    new G(a);    // now: cannot be converted to List<String>; expected: clean
  }
  ```

- Proposed solution: Fixed by F16, which decides from the raw receiver view whether a parameter binds nested nullability. If F16 is deferred, this is deferred with it.
- Retest: The three calls in the reproducer give no diagnostic, as does a `List<List<@Nullable String>>` passed to a `List<List<String>>` parameter of a raw receiver; the same arguments to a parameterized receiver still report.
- Disposition: extend_scope
- Follow-up: not filed

### F18 minor: An assignment to a field of a raw receiver is checked against the field's unerased type, now also for switch results (correctness)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:942-950` (outside the diff) · Confidence: high

- Problem: The type of a field of a raw type is erased, so `g.field = a` is legal and carries no nested nullability, yet it is reported. This change adds the report for a switch expression on the right-hand side.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, a CompilationTestHelper test run with `./gradlew --offline :nullaway:test`: at 26e047d6 the plain and conditional assignments report and the switch does not; at 158d0ff2 all three report.
  - fact: `GenericsChecks.java:942-949` restores the annotations of `memberSelectSymbol.type`, the declared field type, onto the type of the field access without testing whether the receiver is raw.
  - inference: JLS 4.8 gives a non-static field of a raw type the erasure of its declared type.
  - fact: Re-run at 26e047d6 and 158d0ff2 (CompilationTestHelper, JSpecify mode, AnnotatedPackages=com.uber): `g.field = switch (k) { default -> { yield a; } };` also reports only at the head, and `q.field = a` with `G<?> q` reports at both.
- Reproducer:

  ```java
  static class G<T> { List<String> field; }
  @SuppressWarnings({"rawtypes","unchecked"})
  void t(G g, boolean f, int k, List<@Nullable String> a) {
    g.field = a;                               // base and head: reported; expected: clean
    g.field = f ? a : a;                       // base and head: two reports; expected: clean
    g.field = switch (k) { default -> a; };    // head only: reported; expected: clean
  }
  ```

- Proposed solution: Fixed by F16, which decides from the raw receiver view whether a field binds nested nullability. If F16 is deferred, this is deferred with it.
- Retest: The three assignments give no diagnostic, and so does a switch that yields from a block; `G<?> g` in place of the raw `G` still reports.

### F19 minor: A write into an element of an array declared in `@NullUnmarked` code is checked for nested nullability, now also for switch results (correctness)

`nullaway/src/main/java/com/uber/nullaway/NullAway.java:607-615` (outside the diff) · Confidence: high

- Problem: `matchAssignment` skips a target whose symbol is unannotated, but an array access has no such symbol, so elements of an unmarked field, or of an array returned by an unmarked method, are treated as declared with `@NonNull` type arguments. This change adds the report for a switch expression.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, a CompilationTestHelper test run with `./gradlew --offline :nullaway:test`: the plain, method-returned and conditional writes report at 26e047d6 and 158d0ff2; the switch write reports only at 158d0ff2. `U.f = a` to an unmarked non-array field is clean.
  - fact: `NullAway.java:607-615`: `assigned = ASTHelpers.getSymbol(tree.getVariable())` is tested with isSymbolUnannotated only when non-null, then checkTypeParameterNullnessForAssignability runs.
  - fact: Re-run at 26e047d6 and 158d0ff2 (CompilationTestHelper, JSpecify mode, AnnotatedPackages=com.uber): a write into an element of an unmarked two-dimensional array reports at both.
- Reproducer:

  ```java
  @NullUnmarked static class U { static List<String>[] arr; static List<String>[] arr() { return arr; } }
  void t(boolean f, int k, List<@Nullable String> a) {
    U.arr[0] = a;                              // base and head: reported; expected: clean
    U.arr()[0] = a;                            // base and head: reported; expected: clean
    U.arr[0] = f ? a : a;                      // base and head: two reports; expected: clean
    U.arr[0] = switch (k) { default -> a; };   // head only: reported; expected: clean
  }
  ```

- Proposed solution: Fixed by F16, which takes the answer for an array element from the field or method behind the array. If F16 is deferred, this is deferred with it.
- Retest: The four writes give no diagnostic, and so does the same write into an element of a two-dimensional unmarked array; the same writes into a marked array still report.

## Class C2: Leftover conditional wrapper and its Javadoc

Root cause: Extracting checkConditionalOrSwitchResults left the old conditional method in place with its outdated description.

### F5 minor, pre-existing: The Javadoc of `checkTypeParameterNullnessForConditionalExpression` says javac computes the conditional's type nullability, but the check uses NullAway's cached or recovered target (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2731-2732` (outside the diff) · Confidence: high

- Problem: A reader debugging a conditional mismatch would look at javac's type instead of the target that NullAway recovers from the parent context or inference.
- Evidence:
  - fact: GenericsChecks.java:2731-2732: `the type parameter nullability for <em>c</em> is computed by javac and reflects what is required of the surrounding context`.
  - fact: The method now delegates to checkConditionalOrSwitchResults, which takes the type from getConditionalOrSwitchExpressionType (cache, then parent context) and returns without checking when neither gives a target.
  - fact: At 26e047d6 the same Javadoc sat on a method that already compared the arms with the target NullAway recovered (`getTargetTypeForConditionalExpression`, `inferConditionalExpressionType`), so the sentence was wrong before this change.
- Proposed solution: Describe the target as the one `checkConditionalOrSwitchResults` uses, or link that method and drop the javac claim.
- Retest: The Javadoc no longer says javac computes the type the arms are compared with.
- Disposition: extend_scope
- Follow-up: not filed

### F14 nit: `checkTypeParameterNullnessForConditionalExpression` is now a thin wrapper over `checkConditionalOrSwitchResults` (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2741-2750` · Confidence: high

- Problem: It only lists the two arms and repeats a JSpecify-mode test its one caller already makes, while the switch matcher calls the shared method directly.
- Evidence:
  - fact: The only caller is `NullAway.java:2379`, inside `if (config.isJSpecifyMode())`.
- Proposed solution: Call `checkConditionalOrSwitchResults` from `matchConditionalExpression` with the two arms and delete the wrapper.
- Retest: The wrapper is gone and the conditional tests pass.

## Findings without a class

### F4 minor: The receiver check in `getTargetTypeFromParentContext` does not say that it prevents unbounded recursion (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2938` · Confidence: high

- Problem: The check reads as redundant, because `getFormalParameterTypeForArgument` already returns null for a non-argument. Removing it overflows the stack on a method call whose receiver is a switch expression.
- Evidence:
  - fact: The comment at GenericsChecks.java:2938 is `// A receiver has no formal parameter supplying a target type.`
  - fact: getFormalParameterTypeForArgument (GenericsChecks.java:1013-1023) returns null unless one of the invocation's arguments, stripped of parentheses, is the given tree.
  - fact: With the early return disabled, the reproducer fails with java.lang.StackOverflowError (JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, CompilationTestHelper under `./gradlew --offline :nullaway:test`).
- Reproducer:

  ```java
  static class Box { void m(String s) {} }
  void sw(int k, Box a, Box b) {
    // now: clean. With the early return removed: StackOverflowError.
    (switch (k) { case 0 -> a; default -> b; }).m("x");
  }
  ```

- Suggestion:

  ```java
        // A receiver has no formal parameter supplying a target type. Return before computing the
        // invoked method type, which computes the receiver's type and would recurse back here.
  ```

- Retest: The comment at the early return states that computing the method type for a receiver recurses, or the recursion is prevented where it arises so that the early return is no longer needed for it.

### F6 minor: With `WarnOnGenericInferenceFailure` off, a method reference in an assignment or return whose inference fails now reports mismatches against the uninferred `List<T>`, including a second, cascading return mismatch (telemetry)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3175-3176` · Confidence: high

- Problem: The option is off unless `JSpecifyExperimentalMode` or the flag turns it on. The user reads `List<T>` with no statement of which bound `T` violates, and `Test::wrap` also gets a return mismatch that only follows from the parameter error already reported.
- Evidence:
  - fact: `ErrorProneCLIFlagsConfig.java:322`: `flags.getBoolean(FL_WARN_ON_GENERIC_INFERENCE_FAILURE).orElse(jspecifyExperimental)`.
  - fact: `GenericsChecks.java:3175-3176`: `inferenceResult instanceof InferenceFailure && config.warnOnGenericInferenceFailure()`.
  - fact: A run of the reproducer at 26e047d6 and 158d0ff2 gave the outputs in its comments. With the option on, the head reports only `inference failure: type variable T is constrained to be @Nullable, ...`.
  - fact: Keeping a compatibility error with the option off is deliberate: `GenericInferenceErrorReportingTests.methodReferenceCompatibilityErrorsRemainWhenInferenceWarningsAreDisabled` asserts `parameter type of referenced method is List<T>`, and it fails if the parameter relation is skipped whenever inference fails. So suppressing all such relations is not the fix.
  - fact: A reference passed directly as a method argument already printed `List<T>` at 26e047d6; the assignment and return contexts are new.
- Reproducer:

  ```java
  @NullMarked class Test {
    static <T> void id(List<T> t) {}
    static <T> List<T> wrap(T t) { throw new RuntimeException(); }
    // -XepOpt:NullAway:WarnOnGenericInferenceFailure=false
    void a() {
      // before: no diagnostic
      // now: parameter type of referenced method is List<T>, but parameter in functional interface
      //      method has type List<@Nullable String>, which has mismatched type parameter nullability
      Consumer<List<@Nullable String>> c = Test::id;
    }
    void b() {
      // before: parameter t of referenced method is @NonNull, but ... is @Nullable
      // now: the same, plus "referenced method returns List<T>, but functional interface method
      //      returns List<@Nullable String>, which has mismatched type parameter nullability"
      Function<@Nullable String, List<@Nullable String>> c = Test::wrap;
    }
  }
  ```

- Proposed solution: When a parameter error for the reference is already reported, do not also report the return relation that fails only because inference failed. Where a `List<T>` mismatch is the only error and the bound is the cause, say so, for example: `parameter type of referenced method is List<T>, but parameter in functional interface method has type List<@Nullable String>, which has mismatched type parameter nullability; type variable T cannot be @Nullable because its upper bound is @NonNull`.
- Retest: With the option off: `Function<@Nullable String, List<@Nullable String>> c = Test::wrap;`, also written as a `return`, reports the parameter error and no return mismatch; `Consumer<List<@Nullable String>> c = Test::id;` still reports one error that says why `T` cannot match.

### F8 minor: Each switch-expression result is located with its own `TreePath.getPath` scan of the switch, so checking a switch is quadratic in its number of cases. (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2776` · Confidence: high

- Problem: It runs in JSpecify mode for every switch expression with a non-raw target, and again during constraint generation for a switch argument of a generic call. The cost is small for hand-written switches and grows with generated or table-like ones.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2775`: `TreePath resultPath = castToNonNull(TreePath.getPath(state.getPath(), result));` inside `for (ExpressionTree result : results)`; `state.getPath()` ends at the switch expression, and `TreePath.getPath` scans that subtree in pre-order until it meets the target. The same call is at line 1860 in `generateConstraintsForPseudoAssignment`.
  - fact: A standalone javac program over `case i -> "v" + k` switches, scanning as `TreePath.getPath` does, visited 190,006 nodes at 250 cases, 3,010,006 at 1000 and 48,040,006 at 4000; the `TreePath.getPath` loop took 3, 62 and 645 ms (best of 3, loaded machine).
  - fact: `SwitchExpressionWorkTests` counts only `getCases()` calls, so it does not see these scans.
  - fact: The base revision's AGENTS.md says NullAway must not repeat work on the same input when its cost grows with the code it checks.
- Reproducer:

  ```java
  String f(int k) {
    return switch (k) {
      case 0 -> "v";
      case 1 -> "v";
      // ... N cases
      default -> "";
    };
  }
  // current: the N-th result's lookup rescans the N-1 cases before it (about N*N/2 case visits)
  // expected: one traversal of the switch for all results
  ```

- Proposed solution: Obtain all result paths in one traversal of the switch (for example, have the result collector return each result's `TreePath`, built as it descends) and use them at both sites.
- Retest: Checking a switch expression of N cases, both assigned to a plain target and passed to a generic method, visits a number of tree nodes linear in N (a work count that fails at the reviewed head).

### F9 minor: `checkConditionalOrSwitchResults` recovers the parent-context target even when it is already cached, which now re-resolves the whole receiver chain for each conditional or switch argument. (performance)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2764-2770` · Confidence: high

- Problem: For a conditional argument of a non-generic instance call, the invocation visit has already cached the formal parameter type. The recovery now goes through `getInvokedMethodTypeAtCall`, which walks the receiver chain, so a chain of N such calls does N(N+1)/2 extra resolutions, about 50% more than before on a path that is already quadratic.
- Evidence:
  - fact: `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2764-2767` calls `getTargetTypeFromParentContext` before looking at `inferredPolyExpressionTypes`; line 3103 has already stored the formal parameter type for a conditional or switch argument.
  - fact: For a method-invocation parent, `getTargetTypeFromParentContext` now calls `getInvokedMethodTypeAtCall` (line 2945) where the base read `ASTHelpers.getType(parentInvocation.getMethodSelect())`.
  - fact: Counting calls to `getInvokedMethodTypeAtCall` on the chain in JSpecify mode gave, for 20 links, 400 at 26e047d6 and 610 at 158d0ff2; skipping the recovery in `checkConditionalOrSwitchResults` for a cached method argument brought the head back to 400. For 40 and 80 links the counts were 1600/6400 at base and 2420/9640 at head.
- Reproducer:

  ```java
  static class C { C add(String s) { return this; } }
  void f(C c, boolean b) {
    c.add(b ? "x" : "y").add(b ? "x" : "y"); // ... N links
  }
  // getInvokedMethodTypeAtCall calls, N = 20 / 40 / 80
  // base:     400 / 1600 / 6400
  // head:     610 / 2420 / 9640
  ```

- Proposed solution: When the expression's type is already cached, use it without recovering the parent method type; take `assignedToLocal`, the only other value used, from the parent tree alone.
- Retest: The chain above with conditional arguments resolves invoked method types as often as at base (within a constant per call, not per receiver link), and the same holds with switch arguments; the current head fails both.

### F10 minor: No test covers the new warning for a plain conditional or switch result returned from a lambda (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2928` · Confidence: high

- Problem: Commit b15066d announces these warnings as a user-visible change. The lambda-returned conditional and switch tests use only method references as results, so the warnings for ordinary values can disappear with the suite still green.
- Evidence:
  - fact: Commit b15066d: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type", with `Supplier<List<String>> conditional = () -> flag ? nullableElements : nonNullElements;` and a switch example.
  - fact: The reproducer passes at the head and fails with the base's main sources (no diagnostics at all).
  - fact: Making `checkConditionalOrSwitchResults` skip every result that is not a method reference when the expression is a lambda result leaves `./gradlew :nullaway:test :jdk-recent-unit-tests:test` green.
- Reproducer:

  ```java
  // Reported at the head; not reported at the base. No test in the change asserts either line.
  void conditional(boolean flag, List<@Nullable String> a, List<String> b) {
    // BUG: Diagnostic contains: Conditional expression must have type
    Supplier<List<String>> s = () -> flag ? a : b;
  }
  void switched(int key, List<@Nullable String> a) {
    // BUG: Diagnostic contains: Switch expression must have type
    Supplier<List<String>> s = () -> switch (key) { default -> a; };
  }
  ```

- Proposed solution: Add the cases to the test of this rule, such as `GenericsTests.conditionalAndSwitchResultsCheckNestedNullability`, each beside a compatible control.
- Retest: A test asserts the diagnostic for a plain List<@Nullable String> value returned through a conditional and through a switch from a Supplier<List<String>> lambda, including a block-bodied `() -> { return ...; }` form, and fails when those results are not checked.

### F11 minor: No test covers the rule that a switch selector does not inherit the switch's result target (tests)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2973-2977` · Confidence: high

- Problem: Labels and guards have tests, selectors do not. A regression that climbs from a selector would report a false mismatch on a conditional selector without failing any test.
- Evidence:
  - fact: The comment says "Switch selectors, labels, and guards do not inherit the result target".
  - fact: With getEnclosingResultExpressionPath changed to also climb from a switch selector, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes, while the reproducer then reports "Conditional expression must have type Comparable<@Nullable Integer> but the sub-expression has type Integer" on both arms. At the unchanged head the reproducer is silent.
- Reproducer:

  ```java
  // Expected (and current) result: no diagnostic.
  void selector(boolean flag, Integer first, Integer second,
      @SuppressWarnings("NullAway") Comparable<@Nullable Integer> result) {
    result = switch (flag ? first : second) {
      default -> result;
    };
  }
  ```

- Retest: A test with a conditional switch selector under a target with different nested nullability expects no diagnostic, and fails when the selector inherits the switch target.

### F12 nit: The inline comment in `getTargetTypeFromParentContext` still announces step 2, but this change removed step 1 (comments)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2899` · Confidence: high

- Evidence:
  - fact: GenericsChecks.java:2899 reads `// 2. We are at the right point in the tree now. Three cases:`; the change removed `// 1. Climb up to corresponding "assignment-like" context:`.
- Retest: The comments in the method contain no step number that refers to a missing step.

### F13 nit: `inferConditionalExpressionType` repeats most of `getConditionalOrSwitchExpressionType` for conditionals only, so a caller-supplied target applies to a conditional but not to a switch (simplicity)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2830-2836` (outside the diff) · Confidence: high

- Problem: The two can drift: only the new one handles switches and takes the type cached on an enclosing result expression, and only the older one accepts the caller's target.
- Evidence:
  - fact: `GenericsChecks.java:2795` and `:2830` are the two functions; in `getTypeForRhsOfAssignment` (`:1376`) a conditional goes to the older one with `typeFromAssignmentContext`, while a switch goes to `getTreeType`, which does not receive it.
  - inference: No input is known where this changes a diagnostic.
- Proposed solution: Keep one function for both expression kinds that takes an optional caller-supplied target, and call it from the two remaining sites.
- Retest: One method computes the target type of conditional and switch expressions, and the existing tests pass.

### F15 nit: The test name issue2063InlineGenericMethodReference gives an issue number and no expected outcome (tests)

`nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java:331` · Confidence: high

- Problem: A failure line with this name does not say what broke; the outcome (wildcard publisher references infer without diagnostics) appears only in the Javadoc.
- Evidence:
  - fact: The source in this test has no `// BUG:` marker: it asserts that inline, parenthesized, constructor-argument and assigned `Mono::from` references report nothing.
  - fact: The base revision's AGENTS.md asks for `one method per case named for what it checks`.
- Proposed solution: Name the scenario and outcome, for example genericMethodReferencesToWildcardPublishersInferWithoutDiagnostics.
- Retest: The test's name states the scenario and that no diagnostic is expected.

## Older than this change

### F2 major, pre-existing: A lambda that returns a `List<@Nullable String>` value directly from a `Supplier<List<String>>` is not checked for nested nullability, while the same value inside a conditional or switch now is (least-surprise)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2928` · Confidence: high

- Problem: The mismatch is missed, and the diagnostic appears or vanishes on a refactoring that does not change the returned value.
- Evidence:
  - fact: JSpecify mode, -XepOpt:NullAway:AnnotatedPackages=com.uber, CompilationTestHelper under `./gradlew --offline :nullaway:test`: the two direct returns report nothing at 26e047d6 and at 158d0ff2; the conditional form reports nothing at 26e047d6 and two mismatches at 158d0ff2.
  - fact: Commit b15066d announces the check for `Conditional and switch expressions returned from a lambda` only, so direct returns are not claimed.
- Reproducer:

  ```java
  @NullMarked class Test {
    Supplier<List<String>> plain(List<@Nullable String> n) {
      return () -> n;               // now: clean; expected: mismatch
    }
    Supplier<List<String>> block(List<@Nullable String> n) {
      return () -> { return n; };   // now: clean; expected: mismatch
    }
    Supplier<List<String>> cond(boolean f, List<@Nullable String> n) {
      return () -> f ? n : n;       // now: mismatch
    }
  }
  ```

- Proposed solution: Check every lambda result, not only conditional and switch results, against the functional interface method's return type.
- Retest: `Supplier<List<String>> s = () -> nullableElements;` and the block-body `return nullableElements;` form report a nested nullability mismatch.
- Disposition: follow_up
- Follow-up: not filed

### F7 minor, pre-existing: A PolyNull call in a switch result still does not get the switch's target, so it is diagnosed differently from the same call in a conditional arm (architecture)

`nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4306-4311` (outside the diff) · Confidence: high

- Problem: `getEnclosingResultExpressionPath` now knows every position that inherits a target, but `getCallAndContextForInference` and `addPolyNullResultConstraintsFromDirectAssignmentContext` keep their own lists that name only `ConditionalExpressionTree`.
- Evidence:
  - fact: `GenericsChecks.java:4306-4311` returns unless the parent is an assignment, variable, return or `ConditionalExpressionTree`; `:4084-4085` climbs only conditionals through `getOutermostConditionalExpressionPath` (`:3039`), which `getEnclosingResultExpressionPath` supersedes.
  - fact: Both diagnostics in the reproducer appear at 158d0ff2 and at 26e047d6.
- Reproducer:

  ```java
  // -XepOpt:NullAway:WarnOnGenericInferenceFailure=true
  String c(boolean f, Optional<String> o) {
    return f ? o.orElseGet(() -> null) : "";   // inference failure: linked nullness for call to orElseGet ...
  }
  String s(int k, Optional<String> o) {        // expected: the same diagnostic
    // now: returning @Nullable expression from method with @NonNull return type
    return switch (k) { case 0 -> o.orElseGet(() -> null); default -> ""; };
  }
  ```

- Proposed solution: Let both sites take the enclosing result expression and its target from `getEnclosingResultExpressionPath` and `getTargetTypeFromParentContext`, and remove `getOutermostConditionalExpressionPath`.
- Retest: The switch form and the conditional form in the reproducer give the same diagnostic, and so does the switch form with the call in a `yield` inside a nested block.
- Disposition: follow_up
- Follow-up: not filed
