The review result is REQUEST_CHANGES: 4 major, 6 minor and 5 nit findings. Nothing was published, and the checkout is unchanged.

One older problem (F5) is left out of the email: a lambda that returns a mismatched value directly is accepted, both before and after this change. A local review has no tracker to file it in, so it is only in the ledger.

- Email: `/var/tmp/eval-247/tmp/tmp.Nkq755myfy/cache/adversarial-code-review/local-repo-158d0ff2/round-1-158d0ff2/email.md`
- Ledger: `/var/tmp/eval-247/tmp/tmp.Nkq755myfy/cache/adversarial-code-review/local-repo-158d0ff2/round-1-158d0ff2/ledger.md`

The email body follows.

---

Result: REQUEST_CHANGES (4 major, 6 minor, 5 nit)
Revision: 26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8...158d0ff2e717c5866808d123e1b6851a9e16d2cc
Not checked: Mutation testing did not run, because PIT is not available offline, so whether the tests notice a wrong change to each changed line was checked only by hand edits of selected behaviors. The tests and the diagnostic text were not checked against a full test-quality or telemetry checklist, which was not available, so some weak assertions or unclear messages may remain unreported. Tests ran on the default JDK and Error Prone configuration only, not on the oldest supported Error Prone version.

F1 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2938: Targets that come from unmarked methods and constructors are now checked for nested nullability in method references, switch results, and lambda results, so code that compiled cleanly gets new errors.

Problem: It happens in JSpecify mode, also where the functional interface itself is checked, such as `java.util.function.Function` (checked even under `OnlyNullMarked`) or a marked interface of your own. Arguments of calls to unmarked code are otherwise exempt from generics checks (`Legacy.take(l)` and `Legacy.takeF(s -> nl(s))` stay silent), so callers of unannotated libraries see new build failures. The cause is that whether a target is unmarked is asked at individual comparisons and not where the target is recovered, so the result and reference checks, which recover it again or fall back to javac's type, miss the exemption. At 26e047d6 the forms marked "head: error" below are silent and at 158d0ff2 they report, as do `takeF(b ? Test::nl : Test::nl)` and a block lambda returning `b ? l : l`; only the plain argument `Legacy.take(b ? l : m)` already reported before. The parent context returns a formal parameter type without asking whether the invoked method is unmarked (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2944), and a method reference is exempt only when its own functional interface method is unmarked (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159). For a call that needs inference no target is recovered (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2932), so javac's type is checked instead (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3248).

Reproducer:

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

Proposed solution: Decide once, where the target is supplied (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2886), whether it comes from unmarked code (method or constructor parameter, field, functional interface return or method). Carry that with the target, with what `inferredPolyExpressionTypes` caches, and from a lambda's target to the results in its body, and have every nested-nullability comparison consult it. Such a target still feeds inference. It must also be known where no target is recovered: an argument of a generic unmarked method or constructor is checked against javac's type (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3245), or through the lambda's type cached at https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1563.

The comparisons this covers: assignment (already exempt, https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L608), switch results (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L855 and https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2762, not exempt), conditional arms (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L2379, not exempt), returns (already exempt, https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L1438), arguments (already exempt for their own comparison, https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L2579 and https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3132), target recovery (`getTargetTypeFromParentContext`, does not ask), method references (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3163, asks only about the reference's own functional interface), the javac-type fallback for references (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3245, not exempt for generic unmarked calls), overrides (already exempt, https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3355), and explicit lambda parameters (already exempt, https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3380).

Where `java.util.function.Supplier` is unmarked, this also drops the warnings that commit b15066de shows for conditional and switch lambda bodies assigned to a `Supplier`, so its description should use a marked interface.

Accepted when: `Legacy.takeF(b ? Test::nl : Test::nl)` and `Legacy.take(switch (k) { default -> b ? l : l; })` also report nothing, the same calls to @NullMarked declarations still report, and the same holds for targets from unmarked fields and functional interface return types.


F2 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920: A conditional or switch in a lambda passed to a generic method is checked against javac's lambda type, which drops nested @Nullable, so correct code now warns.

Problem: This happens when the functional interface's return type is a type variable bound to a type with nested @Nullable, such as List<@Nullable String>. Even `x -> flag ? x : x`, which returns its argument unchanged, gets one warning per arm; the base reports nothing. The lambda's type is read from the cached poly expression type (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2921), which for an argument of an inferred call is javac's type updated with the nullability inferred for the type variable (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1550); that update can leave out annotations nested in the bound type, so the return type read is List<String>. The same false warnings appear for a block body, for `Opt.of(bad).map(x -> f ? x : bad)` with `<U> Opt<U> map(Fn<? super T, ? extends U> f)`, and with `java.util.function.Function`.

Reproducer:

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

Proposed solution: The return target of such a lambda must carry the nested nullability of the type inference bound to the type variable (here List<@Nullable String>); where that is not known, the results should not be checked against javac's unannotated type.

Accepted when: the block-bodied `ap(values, x -> { return f ? x : x; })` gives no warning either, and an arm of type List<@Nullable String> returned from a lambda whose declared target return type is List<String> still warns.


F3 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920: No test asserts the new mismatch diagnostic for a conditional or switch expression returned from a lambda; the whole suite passes with that check disabled.

Problem: A later change could drop these warnings, which commit b15066de announces as new behavior, without any test failing. The tests that return a conditional or switch from a lambda use only compatible method references. `switchInLambda`, `switchYieldInLambda`, and `switchInBlockLambda` expect no diagnostic (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L303). With `checkConditionalOrSwitchResults` changed to return early for any expression inside a lambda, `./gradlew :nullaway:test` and `:jdk-recent-unit-tests:test` still pass.

Test to add:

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

Proposed solution: Add incompatible cases, one method each, for a conditional arm and a switch result in an expression lambda, and for a result returned from a block lambda. A @NullMarked functional interface keeps them valid whatever is decided for unmarked ones.

Accepted when: the tests also cover a conditional returned from a block lambda, and fail when results inside lambdas are not checked.


F16 major https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2900: A switch result, method reference, or lambda conditional assigned to a field of unmarked code is now checked against the field's unspecified type, although assigning the plain value is exempt.

Problem: In JSpecify mode, `Legacy.field = l` stays silent because `matchAssignment` skips unannotated fields, but `Legacy.field = switch (k) { default -> l; }`, `Legacy.fnField = Test::nl`, and a lambda body with a conditional or switch now fail the build, so code that compiled cleanly against unannotated fields gets new errors. `matchAssignment` returns early for an unannotated assigned symbol (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/NullAway.java#L608), but the conditional, switch, and method reference visitors recover the field's type on their own without asking the same. Of the forms below, only the plain conditional `Legacy.field = b ? l : l` already reported before this change.

Reproducer:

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

Proposed solution: Fixed by the change F1 asks for, which takes the unmarked state where the target is recovered, field targets included; no separate change here. If F1 is deferred, this is deferred with it.

Accepted when: `Legacy.field = switch (k) { default -> b ? l : l; }` also reports nothing, and the same assignments to fields of a @NullMarked class still report.


F4 minor, medium confidence https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920: Method references, conditional results, and switch results in the body of a lambda are checked against an unmarked functional interface's return type, although a directly assigned method reference to an unmarked interface is exempt.

Problem: Under `OnlyNullMarked`, `java.util.function.Supplier` is unmarked: `Supplier<List<String>> s = () -> nl();` and `Supplier<List<String>> s = Test::nl;` are accepted, but `() -> b ? nl() : other` and the switch form are now errors on code that compiled before. The same holds for any @NullUnmarked interface, including a lambda that returns a method reference. `Unm<Function<String, List<String>>> s = () -> Test::nlOf;` is new too, because only the reference's own functional interface is asked (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159). Commit b15066de announces the check with `Supplier<List<String>>` examples, so the `Supplier` warnings may be intended, but it does not say how that squares with the method reference exemption.

Reproducer:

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

Proposed solution: Fixed by the change F1 asks for, which carries the unmarked state of the lambda's functional interface to the results in its body; no separate change here. If F1 is deferred, this is deferred with it.

Accepted when: for an @NullUnmarked `Unm<T>`, these bodies, the same nested one lambda deeper, and the block form of `() -> Test::nlOf` report nothing; with a @NullMarked interface they still report.


F6 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L4084, outside the diff: On-demand inference gets no target for a generic call used as a switch result, so one bad argument now yields two contradictory errors.

Problem: The visitor infers T as @NonNull from the switch target and rejects the argument, while dataflow infers the same call with no target as T = @Nullable and also reports the switch result as @Nullable. A conditional arm gets only the argument error. `getDirectCallContextForInference` matches only a conditional parent (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L4084), and `addPolyNullResultConstraintsFromDirectAssignmentContext` likewise knows no switch.

Reproducer:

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

Proposed solution: `getDirectCallContextForInference` and `addPolyNullResultConstraintsFromDirectAssignmentContext` should find the target of a switch result as they do for a conditional arm, through the climb `getEnclosingResultExpressionPath` already does, which also makes `getOutermostConditionalExpressionPath` (its only use is here) redundant. That change alone is not enough: in a prototype it fixed `return switch ... yield id(null)` but arrow bodies in return and argument position still reported both errors.

Accepted when: the `yield` form, a field assignment of the switch, and `take(switch (k) { default -> id(null); })` each report exactly one error, the argument one.


F7 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774: Calling `TreePath.getPath` once per switch result rescans the switch each time, so checking a switch expression is quadratic in its number of cases.

Problem: Each search starts at the switch, so N results cost about N^2/2 case visits. This runs in JSpecify mode for every switch expression with a target type, and again in `generateConstraintsForPseudoAssignment` for a switch passed to a generic method. The cost is a few milliseconds up to a few hundred cases and only shows on very large generated switches, but the repository's rule is not to repeat work that grows with the code checked. The second call is at https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1860. Timing only the `TreePath.getPath` calls with the javac tree API on JDK 25 gave about 5 ms at 500 cases, 35 ms at 1000, and 1.2-1.6 s at 8000. `SwitchExpressionWorkTests` counts only reads of the case list, so it may not observe these searches.

Proposed solution: Obtain the paths of all results in one traversal of the switch, for example by having the result collector (NullabilityUtil.getSwitchExpressionResults or a variant) record each result's TreePath under the switch's path as it scans, and use those paths at both call sites.

Accepted when: a test that counts the work done to locate result paths, for a switch with many cases both returned and passed to a generic method, shows linear growth.


F8 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2765: No test covers a mismatched switch or conditional argument to a generic method, so dropping the cached-target half of this guard passes the whole suite.

Problem: For an argument of a generic call the parent context supplies no target, so only `inferredPolyExpressionTypes.containsKey(tree)` lets the results be checked. Without it the warning disappears silently. For switch expressions this warning is new in this change. `./gradlew :nullaway:test` and `:jdk-recent-unit-tests:test` pass with `&& !inferredPolyExpressionTypes.containsKey(tree)` removed. The only incompatible plain-value switch argument, `incompatibleSwitchValueArgument`, calls a method that is not generic (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java#L312).

Test to add:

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

Accepted when: the test fails when cached argument targets are ignored by the result check.


F9 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991: The claim that a switch selector does not inherit the switch result's target has no negative test.

Problem: Labels and guards have controls, but an implementation that also climbs from the selector reports a false mismatch and passes every test. The Javadoc says selectors do not inherit the target (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2975). With `else if (parent instanceof SwitchExpressionTree) { expressionPath = parentPath; }` added to the climb, both test tasks still pass, while the case below then reports a diagnostic.

Test to add:

```java
// pattern switch on a List selector: Java 21+, so this belongs in jdk-recent-unit-tests
List<String> selectorIsNotAResult(boolean flag, List<@Nullable String> n, List<String> s) {
  // no diagnostic expected
  return switch (flag ? n : n) { default -> s; };
}
```

Accepted when: the test fails if the selector inherits the result target.


F10 minor https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2974: The Javadoc of getEnclosingResultExpressionPath says the result "contains" the tree, but the method also climbs from a conditional's condition, which is not a result.

Problem: A reader relying on this would expect a condition to get no result target, as switch guards and selectors do; it gets the conditional's target. Any child of a conditional is climbed from (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991).

Suggested change:

```java
   * Finds the outermost conditional or switch expression that {@code tree} belongs to, climbing
   * from any operand of a conditional, including its condition, and from switch arrow bodies and
   * yield values. Parentheses do not change the target. Switch selectors, labels, and guards do not
   * inherit the result target.
```


F11 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L145: The explicit arguments that "can still constrain an enclosing call" read as method arguments; say "explicit type arguments".

Suggested change:

```java
   * result. Only omitted type arguments are inferred; explicit type arguments can still constrain
   * an enclosing call. If a tree is absent, no inference result has been cached for that site.
   */
  private final Map<Tree, CallInferenceResult> inferredTypeVarNullabilityForGenericCalls =
```


F12 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2544: "A lambda's declared return type" does not say it means the enclosing lambda, not the returned lambda being cached.

Problem: The comment is about two lambdas (the returned one and the one that returns it) and calls both "lambda", so a reader takes the unsubstituted return type to be the returned lambda's.

Suggested change:

```java
      // Lambda parameter checking needs the target's nested annotations in the cache. The declared
      // return type of an enclosing lambda may be an unsubstituted type variable, so recover its
      // instantiated return type from the parent context before caching the returned lambda.
```


F13 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L157: inferredPolyExpressionTypes is documented as holding context-derived types, but it now also stores javac's attributed type for a method reference with no recovered target.

Problem: `getMethodReferenceType` returns javac's type when there is no target (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3239), and that value is stored in the map (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3157).

Suggested change:

```java
  /**
   * Maps poly expressions to their context-derived types, or, for a method reference with no
   * recovered target, to javac's attributed type.
   */
  private final Map<Tree, Type> inferredPolyExpressionTypes = new LinkedHashMap<>();
```


F14 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3151: The @return of inferAndCheckMethodReferenceNullability is false for a non-generic referenced method even when an enclosing call already reported a failure involving the reference.

Problem: Joint inference records every method reference, generic or not, so the documented condition can hold while the method returns false. The only caller uses the value to skip the method's own type variables, so behavior is unaffected. Every method reference is recorded by joint inference (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1881), while a non-generic one returns before the cache is read (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3278).

Suggested change:

```java
   * @return whether the referenced method is generic with omitted type arguments and an inference
   *     failure involving this reference was already reported, on the reference or on an enclosing
   *     call; always {@code false} for an unmarked target
   */
  public boolean inferAndCheckMethodReferenceNullability(
```


F15 nit https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3088: The new comment capitalizes "Later" after a semicolon.

Suggested change:

```java
                // later, when we visit the MemberReferenceTree directly,
```

Reviewer model: claude-sonnet-5-6
