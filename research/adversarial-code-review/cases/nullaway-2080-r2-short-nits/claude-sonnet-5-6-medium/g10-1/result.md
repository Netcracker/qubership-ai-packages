The review requests changes, with 2 major, 9 minor and 4 nit findings against this change. Nothing was published. The email, with its subject line, is in `/var/tmp/eval-247/tmp/tmp.Oy2OSl3Omu/cache/adversarial-code-review/local-repo-head-158d0ff2/round-1-158d0ff2/email.md`, and `ledger.md` and `review.json` are beside it.

**Left out of the email.** Two problems are older than this change, and a local review has no tracker to file them in:
- **F2 (major):** a lambda returning a `List<@Nullable String>` value directly from a `Supplier<List<String>>` is not checked, although the same value inside a conditional or switch now is.
- **F7 (minor):** a `PolyNull` call in a switch result does not get the switch's target type.

**Before you send it.** F16's "Accepted when" also requires fixing some reports that already happen at base (F17 to F19), so you may want to narrow it.

**Problems during the run**
- **Deleted files:** files in the shared cache directory were deleted while the review ran, and I didn't find the cause. I moved the work to the path above and reran the performance reviewer, whose results were lost.
- **Files outside the review:** a reviewer's probe test landed in your checkout and was removed; the checkout is clean at `158d0ff`. The first performance run also deleted `/tmp/javac.*.args` files by timestamp pattern, which could have included another process's files.
- **Departure from the review skill:** several writing-guidance skills it calls for weren't installed. I kept those reviewers' findings and listed the gaps under "Not checked" instead of marking the review incomplete.
- **Not validated:** `review.json` was not checked against its schema by a validator, because none is installed.

Email body:

---

Result: REQUEST_CHANGES (2 major, 9 minor, 4 nit)
Revision: 26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8...158d0ff2e717c5866808d123e1b6851a9e16d2cc
Not checked: No pull request title or description was available, and the guidance for writing change descriptions was not available either, so only the commit messages were judged and the title and description went unchecked. Javadoc and inline comments were reviewed without the Java doc-comment guidance, so conventions it would add beyond the repository's own rules went unchecked. Documentation pages were reviewed without the documentation-page guidance, and the external wiki on JSpecify support was not read, so whether users need a documentation update for the new warnings was judged only from the repository. The new and changed diagnostics were reviewed without the telemetry guidance or its checklist, so whether each message tells users what failed and what to do was only partly checked. Only the main `test` task and the recent-JDK tests were run, not `testJdk*`, `testErrorProneOldest` or `buildWithNullAway`, so behavior on other JDKs, on the oldest supported Error Prone, and NullAway's check of its own sources went unchecked.

Unless a finding says otherwise, "reported" and "clean" below come from `CompilationTestHelper` tests in JSpecify mode with `-XepOpt:NullAway:AnnotatedPackages=com.uber`, run with `./gradlew --offline :nullaway:test`. "Head" is 158d0ff2 and "base" is 26e047d6.


F1 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159: Method references, switch results and lambda-returned conditionals targeting a parameter or field declared in `@NullUnmarked` code now report nested nullability mismatches.

Problem: The declaring code is unmarked, so the nullness of the target's type arguments is unspecified, yet they are treated as `@NonNull` and previously clean code gets errors. The method-reference check only asks whether the functional interface method is unmarked (lines 3159-3166), and the switch and lambda-result checks do not ask at all. A generic unmarked method taking a method reference, and unmarked varargs taking a switch, are also newly reported. A plain conditional passed or assigned to the same targets was already reported at base. Members of unannotated third-party packages can be affected in the same way.

Reproducer:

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

Proposed solution: Fixed by F16, which decides from the declaring code whether a target binds nested nullability. If F16 is deferred, this change takes out the new nested comparisons against these targets, which it cannot decide without it.

Accepted when: The same also holds for a switch that yields from a block, a generic `@NullUnmarked` method and a varargs one, and the same code against a marked target still reports.


F16 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2938: Whether a target's nested nullability must be matched is decided separately in 9 places, several of which ignore unmarked declarations or raw receivers.

Problem: Each check applies its own subset of the exemptions (unannotated declaring symbol, raw type), so the same target is exempt for one expression form and reported for another, and clean unmarked or raw code gets errors. The unannotated test appears at NullAway.java:608, 1438, 2537 and GenericsChecks.java:3161, 3355, 3380. The raw test is `isRaw()` on the target type at GenericsChecks.java:2537, 2771, 3077, which an unerased parameter type from a raw receiver passes.

Reproducer:

```java
// One unmarked target, different answers by expression form:
@NullUnmarked static void um(List<String> l) {}
um(a);                              // clean
um(switch (k) { default -> a; });   // reported (head only)
// One raw receiver, different answers by expression form:
g.f(Test::nl);                      // clean (F<List<String>> parameter)
g.m(a);                             // reported (List<String> parameter)
```

Proposed solution: Compute once, in `GenericsChecks`, whether a target carries specified nested nullability, and carry the answer with the target type, as `ValueTarget` carries a declaration for top-level checks. Decide it from the declaration that supplies the target (invoked method or constructor, assigned field, the field or method behind an array element at any depth, functional interface method) and from the view of the member's owner (a non-static member seen through a raw owner is erased, as `getGenericParameterNullnessAtInvocation` already tests). Have every check consult it, including a check that reads a cached type, so returning no target from `getTargetTypeFromParentContext` is not enough. Skip only the nested comparison; method-reference inference still runs, since explicit `@Nullable` in unmarked code constrains it. Sites:
- GenericsChecks.java:1104 `checkTypeParameterNullnessForAssignability` with NullAway.java:608 (wrong: array elements, raw fields)
- GenericsChecks.java:2762 `checkConditionalOrSwitchResults` (wrong: unmarked, raw)
- GenericsChecks.java:2886 `getTargetTypeFromParentContext` (wrong: unmarked, raw)
- GenericsChecks.java:3066 `compareGenericTypeParameterNullabilityForCall` with NullAway.java:2579 (right for unmarked, wrong for raw)
- GenericsChecks.java:3154 `inferAndCheckMethodReferenceNullability` (wrong: unmarked declaring method or field; right for unmarked functional interface and raw receiver)
- Already right: GenericsChecks.java:2529 with NullAway.java:1438 (returns), GenericsChecks.java:3347 (overriding), 3376 (explicit lambda parameters), 1805 (constraints of generic inference)

Accepted when: For an unmarked method, constructor, field and array element and for a raw receiver, constructor and field, a plain value, a conditional, a switch, a lambda returning a conditional and a method reference producing `List<@Nullable String>` give no diagnostic; the marked, parameterized equivalents still report.


F3 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2944: A conditional or switch argument to a method on a raw receiver, or to a raw constructor, is now checked against the unerased parameter type and reported.

Problem: The call is raw, so javac erases the parameter to `List`, but the user is told the expression must have the unerased type (`List<T>`, or `List<String>` for a non-generic parameter type). Base accepted these: it took the method type from javac's type at the call site, while head takes it from `getInvokedMethodTypeAtCall`, which starts from `methodSymbol.type`. `new G(f ? a : a)` with a `G(List<String> l)` constructor is also reported only at head. A plain argument `g.m(a)` was already reported at base (F17).

Reproducer:

```java
static class G<T> { void m(List<T> l) {} }
@SuppressWarnings({"rawtypes","unchecked"})
void t(G g, boolean f, int k, List<@Nullable String> a) {
  g.m(f ? a : a);                        // head: "Conditional expression must have type List<T> ..."; expected: clean
  g.m(switch (k) { default -> a; });     // head: "Switch expression must have type List<T> ..."; expected: clean
}
```

Proposed solution: Fixed by F16, which decides from the raw view whether a parameter binds nested nullability. If F16 is deferred, this change takes out the new nested comparisons against these targets, which it cannot decide without it.

Accepted when: A switch nested inside a conditional argument on a raw receiver and `new G(f ? a : a)` with a raw `G` also give no diagnostic.


F4 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2938: The receiver check in `getTargetTypeFromParentContext` does not say that it prevents unbounded recursion.

Problem: The check reads as redundant, because `getFormalParameterTypeForArgument` (GenericsChecks.java:1013-1023) already returns null for a non-argument. Removing it overflows the stack on a method call whose receiver is a switch expression.

Reproducer:

```java
static class Box { void m(String s) {} }
void sw(int k, Box a, Box b) {
  // now: clean. With the early return removed: StackOverflowError.
  (switch (k) { case 0 -> a; default -> b; }).m("x");
}
```

Suggested change:

```java
      // A receiver has no formal parameter supplying a target type. Return before computing the
      // invoked method type, which computes the receiver's type and would recurse back here.
```


F5 minor, pre-existing https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2731: The Javadoc of `checkTypeParameterNullnessForConditionalExpression` says javac computes the conditional's type nullability, but the check uses NullAway's cached or recovered target.

Problem: A reader debugging a conditional mismatch would look at javac's type instead of the target that NullAway recovers from the parent context or inference. The method now delegates to `checkConditionalOrSwitchResults`, which checks nothing when neither the cache nor the parent context gives a target.

Proposed solution: Describe the target as the one `checkConditionalOrSwitchResults` uses, or link that method and drop the javac claim.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.


F6 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3175: With `WarnOnGenericInferenceFailure` off, a method reference in an assignment or return whose inference fails now reports mismatches against the uninferred `List<T>`, including a second, cascading return mismatch.

Problem: The option is off unless `JSpecifyExperimentalMode` or the flag turns it on (ErrorProneCLIFlagsConfig.java:322). The user reads `List<T>` with no statement of which bound `T` violates, and `Test::wrap` also gets a return mismatch that only follows from the parameter error already reported. A reference passed directly as a method argument already printed `List<T>` at base; assignments and returns are new.

Reproducer:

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

Proposed solution: When a parameter error for the reference is already reported, do not also report the return relation that fails only because inference failed. Where a `List<T>` mismatch is the only error and the bound is the cause, say so, for example: `parameter type of referenced method is List<T>, but parameter in functional interface method has type List<@Nullable String>, which has mismatched type parameter nullability; type variable T cannot be @Nullable because its upper bound is @NonNull`. Suppressing all such relations is not the fix: `GenericInferenceErrorReportingTests.methodReferenceCompatibilityErrorsRemainWhenInferenceWarningsAreDisabled` deliberately keeps the parameter error.

Accepted when: `Test::wrap` written as a `return` also reports only the parameter error, and `Test::id` still reports one error that says why `T` cannot match.


F8 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774: Each switch-expression result is located with its own `TreePath.getPath` scan of the switch, so checking a switch is quadratic in its number of cases.

Problem: It runs in JSpecify mode for every switch expression with a non-raw target, and again at line 1860 during constraint generation for a switch argument of a generic call. The cost is small for hand-written switches and grows with generated or table-like ones: a standalone javac probe of the same scan took 3 ms at 250 cases, 62 ms at 1000 and 645 ms at 4000, on a loaded machine. `SwitchExpressionWorkTests` counts only `getCases()` calls, so it does not see these scans, and AGENTS.md says NullAway must not repeat work on the same input when its cost grows with the code it checks.

Proposed solution: Obtain all result paths in one traversal of the switch (for example, have the result collector return each result's `TreePath`, built as it descends) and use them at both sites.

Accepted when: Checking a switch of N cases, both assigned to a plain target and passed to a generic method, visits a number of tree nodes linear in N, shown by a work count that fails at 158d0ff2.


F9 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2764: `checkConditionalOrSwitchResults` recovers the parent-context target even when it is already cached, which now re-resolves the whole receiver chain for each conditional or switch argument.

Problem: For a conditional argument of a non-generic instance call, line 3103 has already cached the formal parameter type. The recovery now goes through `getInvokedMethodTypeAtCall` (line 2945), which walks the receiver chain, so a chain of N such calls does N(N+1)/2 extra resolutions, about 50% more than before on a path that is already quadratic. Skipping the recovery for a cached argument brought a 20-link chain back from 610 calls to the base's 400.

Reproducer:

```java
static class C { C add(String s) { return this; } }
void f(C c, boolean b) {
  c.add(b ? "x" : "y").add(b ? "x" : "y"); // ... N links
}
// getInvokedMethodTypeAtCall calls, N = 20 / 40 / 80
// base:     400 / 1600 / 6400
// head:     610 / 2420 / 9640
```

Proposed solution: When the expression's type is already cached, use it without recovering the parent method type; take `assignedToLocal`, the only other value used, from the parent tree alone.

Accepted when: The chain resolves invoked method types as often as at base (within a constant per call, not per receiver link), with switch arguments too.


F10 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920: No test covers the new warning for a plain conditional or switch result returned from a lambda.

Problem: Commit b15066d announces these warnings as a user-visible change ("Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type"). The lambda-returned conditional and switch tests use only method references as results. With those checks skipped for every other result, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` stays green.

Test to add:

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

Proposed solution: Add the cases to the test of this rule, such as `GenericsTests.conditionalAndSwitchResultsCheckNestedNullability`, each beside a compatible control.

Accepted when: The tests also cover a block-bodied `() -> { return ...; }` form and fail when these results are not checked.


F11 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2973: No test covers the rule that a switch selector does not inherit the switch's result target.

Problem: Labels and guards have tests, selectors do not. With `getEnclosingResultExpressionPath` changed to also climb from a selector, `./gradlew :nullaway:test :jdk-recent-unit-tests:test` passes, while the code below then reports "Conditional expression must have type Comparable<@Nullable Integer> but the sub-expression has type Integer" on both arms.

Test to add:

```java
// Expected (and current) result: no diagnostic.
void selector(boolean flag, Integer first, Integer second,
    @SuppressWarnings("NullAway") Comparable<@Nullable Integer> result) {
  result = switch (flag ? first : second) {
    default -> result;
  };
}
```


F17 minor, pre-existing https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3077: A plain argument to a method or constructor invoked on a raw type is compared with the unerased parameter type and reported.

Problem: The invocation is raw, so javac erases the parameter to `List`, and the parameter states no nested nullability. The user is nonetheless told that the value cannot be converted to `List<String>` or `List<T>`. The check at lines 3072-3077 skips only when `formalParameter.isRaw()`, which the unerased `List<String>` is not. A nested `List<List<String>>` parameter can be expected to behave the same way.

Reproducer:

```java
static class G<T> { G() {} G(List<String> l) {} void m(List<String> l) {} void mt(List<T> l) {} }
@SuppressWarnings({"rawtypes","unchecked"})
void t(G g, List<@Nullable String> a) {
  g.m(a);      // base and head: cannot be converted to List<String>; expected: clean
  g.mt(a);     // base and head: cannot be converted to List<T>; expected: clean
  new G(a);    // base and head: cannot be converted to List<String>; expected: clean
}
```

Proposed solution: Fixed by F16, which decides from the raw receiver view whether a parameter binds nested nullability. If F16 is deferred, this is deferred with it.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it.


F18 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L942: An assignment to a field of a raw receiver is checked against the field's unerased type, now also for switch results.

Problem: A field of a raw type has an erased type (JLS 4.8), so `g.field = a` can be expected to carry no nested nullability, yet it is reported. Lines 942-949 restore the declared field type's annotations without testing whether the receiver is raw. This change adds the report for a switch expression on the right-hand side.

Reproducer:

```java
static class G<T> { List<String> field; }
@SuppressWarnings({"rawtypes","unchecked"})
void t(G g, boolean f, int k, List<@Nullable String> a) {
  g.field = a;                               // base and head: reported; expected: clean
  g.field = f ? a : a;                       // base and head: two reports; expected: clean
  g.field = switch (k) { default -> a; };    // head only: reported; expected: clean
}
```

Proposed solution: Fixed by F16, which decides from the raw receiver view whether a field binds nested nullability. If F16 is deferred, this is deferred with it.

Accepted when: A switch that yields from a block is also clean, and `G<?> g` in place of the raw `G` still reports.


F19 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L607: A write into an element of an array declared in `@NullUnmarked` code is checked for nested nullability, now also for switch results.

Problem: `matchAssignment` (lines 607-615) skips a target whose symbol is unannotated, but an array access has no such symbol, so elements of an unmarked field, or of an array returned by an unmarked method, are treated as declared with `@NonNull` type arguments. This change adds the report for a switch expression. A two-dimensional unmarked array is reported at base and head too.

Reproducer:

```java
@NullUnmarked static class U { static List<String>[] arr; static List<String>[] arr() { return arr; } }
void t(boolean f, int k, List<@Nullable String> a) {
  U.arr[0] = a;                              // base and head: reported; expected: clean
  U.arr()[0] = a;                            // base and head: reported; expected: clean
  U.arr[0] = f ? a : a;                      // base and head: two reports; expected: clean
  U.arr[0] = switch (k) { default -> a; };   // head only: reported; expected: clean
}
```

Proposed solution: Fixed by F16, which takes the answer for an array element from the field or method behind the array. If F16 is deferred, this is deferred with it.

Accepted when: The same write into a two-dimensional unmarked array is also clean, and writes into a marked array still report.


F12 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2899: The inline comment in `getTargetTypeFromParentContext` still announces step 2, but this change removed step 1.


F13 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2830: `inferConditionalExpressionType` repeats most of `getConditionalOrSwitchExpressionType` for conditionals only, so a caller-supplied target applies to a conditional but not to a switch.

Problem: The two can drift: only the function at line 2795 handles switches and takes the type cached on an enclosing result expression, and only the one at line 2830 accepts the caller's target (see line 1376). No input is known where this changes a diagnostic.

Proposed solution: Keep one function for both expression kinds that takes an optional caller-supplied target, and call it from the two remaining sites.


F14 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2741: `checkTypeParameterNullnessForConditionalExpression` is now a thin wrapper over `checkConditionalOrSwitchResults`.

Problem: It only lists the two arms and repeats a JSpecify-mode test its one caller (NullAway.java:2379) already makes, while the switch matcher calls the shared method directly.

Proposed solution: Call `checkConditionalOrSwitchResults` from `matchConditionalExpression` with the two arms and delete the wrapper.


F15 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L331: The test name `issue2063InlineGenericMethodReference` gives an issue number and no expected outcome.

Problem: A failure line with this name does not say what broke, and AGENTS.md asks for "one method per case named for what it checks".

Proposed solution: Name the scenario and outcome, for example `genericMethodReferencesToWildcardPublishersInferWithoutDiagnostics`.
