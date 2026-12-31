The review found 20 problems and asks for changes. Nine major, five minor and five nit findings were introduced by this change; one more minor finding (F9) predates it. Every finding was checked by a separate verification pass, which dropped none. Most false warnings were reproduced as tests at both the head and the base.

- **Build workaround:** the offline build fails because pitest 1.30.1 isn't cached. The review changed it to the cached 1.30.2, but only in its own temporary worktrees. With that, the full `:nullaway:test` suite passed, diff coverage was 212/212 lines and 139/146 branches, and mutation testing killed 89 of 92 mutants.
- **Checkout:** your checkout is unchanged at 158d0ff2, nothing was committed or published, and the temporary worktrees are removed.
- **Files:** the review record, the ledger and the email are in `/var/folders/hq/dhvxggnd1gv0fpmt8lg8xzkc0000gn/T/tmp.42TjQ3mPii/cache/adversarial-code-review/local-repo-158d0ff2/round-1-158d0ff2/` (`review.json`, `ledger.md`, `email.md`).

---

Subject: Review of Check method references consistently across target contexts: Result: REQUEST_CHANGES (9 major, 5 minor, 5 nit)

Result: REQUEST_CHANGES (9 major, 5 minor, 5 nit)
Revision: 26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8...158d0ff2e717c5866808d123e1b6851a9e16d2cc
Not checked: The new and changed tests were judged against the repository's own test rules only; general test-writing guidance was not available to this review, so test style beyond those rules was not checked.

Line references in Problem paragraphs are to the reviewed head: https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/ ; "GenericsChecks.java" is nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java. "The base" is 26e047d.


F1 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2991-2992 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991-L2992): A switch or conditional expression used as the condition of a `?:` takes the `?:` result's target type, so its Boolean results are reported as mismatching it.

Problem: getEnclosingResultExpressionPath climbs into a conditional from any operand, the condition included, so checkConditionalOrSwitchResults gives the condition the outer `?:` target: a false warning on code with no nested-nullness problem. Only the switch form is new; a conditional in the condition already warned at the base. GenericsChecks.java:2991-2992 climbs for every conditional parent (`if (parent instanceof ConditionalExpressionTree) {` / `expressionPath = parentPath;`) without checking which operand the expression is, while the case branch at 2993-2996 checks identity (`ASTHelpers.stripParentheses(caseBody) == expressionTree`). The Javadoc of getTargetTypeFromParentContext (2874-2876) lists "the arms and condition of a conditional expression" as target-inheriting, while getEnclosingResultExpressionPath (2974-2976) says the walk finds the expression "whose result contains {@code tree}". A CompilationTestHelper test in JSpecify mode shows the same warning for the yield form `(switch (k) { default -> { yield first; } }) ? result : result` and for the form nested in a switch result, `r = switch (k) { default -> (switch (k) { default -> b; }) ? r : r; };`; the base reports nothing for the switch forms. `result = (flag ? first : second) ? result : result;` reports `Conditional expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean` twice, at both the base and the head. Per JLS 15.25, the first operand of a conditional must be boolean or Boolean; it may not be in the conditional's assignment context, so it would receive no target type from it.

Reproducer:

```java
// JSpecify mode, AnnotatedPackages=com.uber
void switchInCond(int k, Boolean first,
    @SuppressWarnings("NullAway") Comparable<@Nullable Boolean> result) {
  // current: Switch expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean, which has mismatched nullability of type parameters
  // expected: no diagnostic (the condition is not in the conditional's assignment context, JLS 15.25)
  result = (switch (k) { default -> first; }) ? result : result;
}
```

Proposed solution: Resolved by the single result-position walk proposed in F6, which restricts the conditional case of getEnclosingResultExpressionPath to the true and false operands and names the condition beside switch selectors, labels, and guards in the Javadocs of both walks; a check of the operand here alone leaves the generic-call context walk reported in F20 wrong. If that fix is deferred, this finding is deferred with it. The fix also removes the warnings a conditional used as the condition gave at the base.

Accepted when: With target `Comparable<@Nullable Boolean>` and `Boolean` results, `(switch (k) { default -> first; }) ? r : r`, `(switch (k) { default -> { yield first; } }) ? r : r`, `(flag ? first : second) ? r : r`, and, one level deeper, `return switch (j) { default -> ((switch (k) { default -> b; })) ? r : r; };` report no `Switch expression must have type` or `Conditional expression must have type` diagnostic, while `List<String> x = flag ? nullableList : nullableList;` still reports the arm mismatch. Both Javadocs name the same set of target-inheriting positions.


F2 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2764-2770 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2764-L2770): A switch expression passed to an unmarked method is now checked against that method's parameter type, which a plain argument is not.

Problem: NullAway checks generic arguments only for calls to annotated methods, and the change itself skips unmarked functional interface targets because their nested nullness is unspecified. Any switch passed to an unmarked library method or constructor with a parameterized parameter type can now warn, also through varargs, parentheses, a conditional nested in the switch, `super(...)`, and an anonymous subclass. The cause is that getTargetTypeFromParentContext returns only the target type, so every check built on it compares against targets whose nested nullness is unspecified, and each consumer would need its own copy of the annotation test. NullAway.java:2540 and 2577-2579 run compareGenericTypeParameterNullabilityForCall only inside `if (isMethodAnnotated) {`. GenericsChecks.java:3159-3160, new in this change: "Type arguments of an unmarked functional interface method have unspecified nullness, as for the arguments of a call to an unmarked method." GenericsChecks.java:2764-2770 takes the target from getTargetTypeFromParentContext with no marked/unmarked test, and 2945-2952 resolves it from the invoked method's formal parameter whatever its annotation status; the record `TargetTypeAndAssignmentKind` at 2862-2863 carries no record of where the target came from. A CompilationTestHelper test in JSpecify mode with `com.other` unmarked shows at the head: the yield form and `new Lib(switch (k) { default -> nl; })` (unmarked constructor) report the same Switch mismatch; so do `Lib.vtake(switch (k) { default -> nl; })` (unmarked varargs), `Lib.take((switch (k) { default -> nl; }))`, `super(switch (k) { default -> nl; })` in a marked subclass of the unmarked `Lib`, and `new Lib(switch (k) { default -> nl; }) {}`; `Lib.take(switch (k) { default -> b ? nl : nl; })` reports one Switch and two Conditional mismatches; `super(nl)` reports nothing. At the base none of the switch forms reports anything. `Lib.take(f ? nl : nl)` reports two Conditional mismatches at both the base and the head: the conditional check already had this gap, and the change extends it to switch expressions. For an anonymous class, `ASTHelpers.getSymbol(NewClassTree)` can name the anonymous class's own constructor, which belongs to the marked compilation unit, so a test of that symbol alone may miss `new Lib(switch ...) {}`.

Reproducer:

```java
// com.other is unmarked: public static void take(List<String> l) {}
void plainArg(List<@Nullable String> nl) {
  Lib.take(nl);                                   // no diagnostic
}
void sw(int k, List<@Nullable String> nl) {
  // current: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>, which has mismatched nullability of type parameters
  // expected: no diagnostic, as for plainArg
  Lib.take(switch (k) { default -> nl; });
}
```

Proposed solution: Have getTargetTypeFromParentContext return, with the target type, whether the declaration that supplies it has specified nullness: the assigned variable (unspecified for a field of unmarked code), the invoked method or constructor (the superclass constructor for an anonymous class), the enclosing method, or, for a lambda, both its functional interface method and the specified-ness of the lambda's own target, recursively; have getMethodReferenceType carry the same answer from the enclosing conditional or switch. Every consumer then skips an unspecified target from that one answer: GenericsChecks.java:2764 (checkConditionalOrSwitchResults) and 3161 (inferAndCheckMethodReferenceNullability), fed by the branches of getTargetTypeFromParentContext at 2901 (assignment and variable), 2920-2929 (lambda return), 2931-2952 (method arguments), 2954-2966 (constructor arguments), and by getMethodReferenceType at 3232-3245; the method-return branch at 2905-2914 is right, since the enclosing method is in annotated code. Returning no target instead would also change method-reference and lambda target recovery, which this does not ask for. The plain-value gates that are right today (NullAway.java:608, 1438, 2536-2540 and 2579, GenericsChecks.java:3378-3381) can use the same predicate. The same decision removes the conditional warnings the base already gave for these targets.

Accepted when: With an unmarked `take(List<String>)`, `vtake(List<String>...)`, `Lib(List<String>)`, and an unmarked `GFn<T> { T get(); }`: `take(switch (k) { default -> nl; })`, `take(switch (k) { default -> { yield nl; } })`, `vtake(switch (k) { default -> nl; })`, `new Lib(switch (k) { default -> nl; })`, the anonymous `new Lib(switch (k) { default -> nl; }) {}`, `super(switch (k) { default -> nl; })` in a marked subclass, and `GFn<List<String>> f = () -> switch (k) { default -> nl; };` report nothing, while the same calls to a marked `take(List<String>)` still report the switch mismatch.


F3 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): Conditional and switch results returned from a lambda are checked against the return type of an unmarked functional interface, or of a marked one whose type arguments come from an unmarked declaration.

Problem: The change suppresses method-reference checks for unmarked functional interface methods, and NullAway already skips explicit lambda parameter checks against them, because their nested nullness is unspecified; the new lambda-return check warns on those same interfaces, even where returning the plain value does not. GenericsChecks.java:2920-2928 takes the return type of the lambda's functional interface method with no `isSymbolUnannotated` test, while inferAndCheckMethodReferenceNullability (3159-3174) returns `false` before the compatibility checks for an unannotated functional interface method and checkTypeParameterNullnessForExplicitLambdaParameters (3378-3381) returns for an unannotated `fiMethod`. A CompilationTestHelper test in JSpecify mode with `com.other` unmarked also shows at the head: `Fn f = () -> b ? nl : nl;` reports two Conditional mismatches and the block form `GFn<List<String>> f = () -> { return b ? nl : nl; };` two; `Fn f = () -> nl;` reports nothing. With a marked `MFn<T extends @Nullable Object> { T get(); }` and an unmarked `Lib.takeFn(MFn<List<String>> f)` and `static MFn<List<String>> fnField`: `Lib.takeFn(() -> b ? nl : nl)` reports two Conditional mismatches, `Lib.takeFn(() -> switch (k) { default -> nl; })` and `Lib.fnField = () -> switch (k) { default -> nl; }` one Switch mismatch each, while `Lib.takeFn(() -> nl)` reports nothing. At the base none of these reports anything. A test of the functional interface method alone does not catch these inputs.

Reproducer:

```java
// com.other is unmarked: public interface GFn<T> { T get(); }   public interface Fn { List<String> get(); }
void f(boolean b, int k, List<@Nullable String> nl) {
  GFn<List<String>> plain = () -> nl;                       // no diagnostic
  // current: Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>, ... (twice)
  GFn<List<String>> cond = () -> b ? nl : nl;
  // current: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>, ...
  Fn sw = () -> switch (k) { default -> nl; };
  // expected: no diagnostic on any line, as for unmarked method reference targets
}
```

Proposed solution: Resolved by the decision proposed in F2, which records for a lambda both its functional interface method and the specified-ness of the lambda's own target; this site needs no fix of its own. If that fix is deferred, this finding is deferred with it.

Accepted when: For an unmarked `GFn<T> { T get(); }`, the block form `() -> { return b ? nl : nl; }` also reports nothing; with a marked `MFn<T>` and an unmarked `takeFn(MFn<List<String>>)`, `Lib.takeFn(() -> b ? nl : nl)` and `Lib.takeFn(() -> switch (k) { default -> nl; })` report nothing; the same lambdas targeting `java.util.function.Supplier<List<String>>` still report the mismatch the change added.


F4 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2774-2775 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2775): Each switch-expression result is located with TreePath.getPath from the switch, so the new checks rescan every earlier case and their cost grows quadratically with the number of cases.

Problem: `TreePath.getPath(path, target)` scans the subtree at `path` until it reaches `target`, so the result of case i is found only after scanning cases 0..i-1. The visitor check runs for every switch expression with a target in JSpecify mode, and the inference site again whenever such a switch is an argument of a generic call. AGENTS.md forbids work that repeats per link when its cost grows with the checked code. GenericsChecks.java:2774-2775 (the visitor check, called from NullAway.matchSwitchExpression at NullAway.java:853-855 with all results) runs `TreePath.getPath(state.getPath(), result)` per result with `state.getPath()` ending at the switch; GenericsChecks.java:1858-1860 (inference constraints for a switch argument) does the same. Measured with a CompilationTestHelper test in JSpecify mode and a timer around both getPath calls, with the switch in a return position (visitor site only): getPath 108 / 307 ms for N = 500 / 1000; whole compilation 740 / 2188 ms at the base vs 913 / 2545 ms at the head. Conditional chains are not affected: for an 800-level `k == 0 ? a : k == 1 ? a : ...` the getPath time stayed at 0 ms. Before the change the conditional check located arms with `pathWithLeaf`, O(1) per arm.

Reproducer:

```java
// JSpecify mode, AnnotatedPackages=com.uber; generate N cases of the form below
@NullMarked class Test {
  static <T extends @Nullable Object> T id(T t) { return t; }
  List<String> f(int k, List<String> a) {
    return id(switch (k) {
      case 0 -> { String s = String.valueOf(k + 0); if (s.isEmpty()) { s = s.trim().toLowerCase().strip(); } yield a; }
      // ... cases 1 .. N-1 alike
      default -> a;
    });
  }
}
// Time in TreePath.getPath at the two switch sites (head): N=250: 89 ms, N=500: 271 ms, N=1000: 1197 ms
// Whole compilation, base -> head: N=500: 592 -> 868 ms, N=1000: 2266 -> 3385 ms
// Expected: locating results is linear in the switch size, so head stays within noise of base
```

Proposed solution: Build each result's path during the one walk that collects the results, instead of searching for it from the switch afterwards: for example, let the collector take the switch's TreePath and return paths, using `new TreePath(new TreePath(switchPath, caseTree), body)` for an arrow expression body and a TreePathScanner started at the case's path, whose `getCurrentPath()` at `visitYield` gives the yield's parent, for yield values. Both sites then iterate those paths.

Accepted when: For a switch expression with N block-bodied cases (each `{ ...; yield a; }`) returned from a method and, as a neighbor, the same switch passed to `static <T extends @Nullable Object> T id(T t)`, the tree nodes visited to locate the result paths (or the time spent) grow linearly: doubling N from 500 to 1000 at most about doubles it, where the head grows it about 4.4x for the argument case. A test that counts the scanner visits, or a timeout at N near 1,000, fails at the reviewed head.


F5 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2920-2929 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2920-L2929): No test covers the new nested-nullability warnings for conditional and switch values returned from a lambda, which commit b15066d announces as new behavior.

Problem: Every lambda-return test in the change returns a method reference. If the lambda-return target is lost again for plain values, the warnings b15066d describes stop and every test still passes. Commit b15066d: "Conditional and switch expressions returned from a lambda are now checked against the functional interface's return type, so these also report nested nullability mismatches: Supplier<List<String>> conditional = () -> flag ? nullableElements : nonNullElements; Supplier<List<String>> switched = () -> switch (key) { default -> nullableElements; };" The commit changes no files. A search of nullaway/src/test and jdk-recent-unit-tests/src/test at the head for `Conditional expression must have type` and `Switch expression must have type` finds no expectation on a lambda body; the new ones are in GenericsTests.conditionalAndSwitchResultsCheckNestedNullability (local assignments, nullaway/src/test/java/com/uber/nullaway/jspecify/GenericsTests.java:1139-1152) and GenericMethodLambdaOrMethodRefArgTests.java:314 (an argument). The test below passes at the head and fails at the base ("Did not see an error on line 8 matching Conditional expression must have type List<String> ...", the same for the switch and block-lambda lines); run it with `./gradlew :nullaway:test --tests <class holding it>`.

Test to add:

```java
// in GenericsTests, with makeHelper() (JSpecify mode)
import java.util.List;
import java.util.function.Supplier;
import org.jspecify.annotations.Nullable;
class Test {
  void conditional(boolean flag, List<@Nullable String> nullableElements, List<String> nonNullElements) {
    // BUG: Diagnostic contains: Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>
    Supplier<List<String>> s = () -> flag ? nullableElements : nonNullElements;
  }
  void switched(int key, List<@Nullable String> nullableElements) {
    // BUG: Diagnostic contains: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>
    Supplier<List<String>> s = () -> switch (key) { default -> nullableElements; };
  }
  void blockConditional(boolean flag, List<@Nullable String> nullableElements, List<String> nonNullElements) {
    // BUG: Diagnostic contains: Conditional expression must have type List<String> but the sub-expression has type List<@Nullable String>
    Supplier<List<String>> s = () -> { return flag ? nullableElements : nonNullElements; };
  }
  void compatible(boolean flag, List<String> a, List<String> b) {
    Supplier<List<String>> s = () -> flag ? a : b;  // no diagnostic
  }
}
// head: passes; base 26e047d: none of the three diagnostics is reported
```

Proposed solution: Add the reproducer's cases to GenericsTests.conditionalAndSwitchResultsCheckNestedNullability, or to a test of their own next to it.

Accepted when: The test fails when the lambda branch of getTargetTypeFromParentContext returns no target.


F6 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2973-2981 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2973-L2981): Which positions of a conditional or switch expression inherit its result target is decided by three separate walks that disagree, so a generic call as a switch result now gets an extra `assigning @Nullable expression` diagnostic.

Problem: The result positions of a conditional (its true and false operands) and of a switch expression (arrow bodies and yield values) are decided by getEnclosingResultExpressionPath, by getOutermostConditionalExpressionPath with the conditional branch of getDirectCallContextForInference, and by the parent list of addPolyNullResultConstraintsFromDirectAssignmentContext, while getSwitchExpressionResults and generateConstraintsForPseudoAssignment enumerate them downward. Two walks treat the condition as a result position, and the call-context walks do not climb through switch results, so checkConditionalOrSwitchResults infers a generic call in a switch result against the switch target while call-context inference gives it none, and both report. A fix to one walk, like the guard fix in d4edd1b or the one F1 asks for, does not reach the others. GenericsChecks.java:4084-4089: getDirectCallContextForInference handles a ConditionalExpressionTree parent via getOutermostConditionalExpressionPath and getTargetTypeForConditionalExpression, and has no CaseTree or YieldTree branch. GenericsChecks.java:4306-4309: PolyNull result constraints are added only when the parent is an AssignmentTree, VariableTree, ReturnTree, or ConditionalExpressionTree. GenericsChecks.java:1377 and 2571 route a conditional through inferConditionalExpressionType (2830-2858), which repeats the cached-type, parent-target and caching steps of getConditionalOrSwitchExpressionType (2795-2819) for conditionals only; the change replaced getTargetTypeFromParentContext's call to getOutermostConditionalExpressionPath with the new walk and left the call at 4085. GenericsChecks.java:2991-2992 climbs into any conditional parent, and 4084-4085 and 3048-3051 do the same for generic-call context, while 1832-1853 constrains only getTrueExpression() and getFalseExpression(), and 2748-2749 checks only those two operands. A CompilationTestHelper test in JSpecify mode with WarnOnGenericInferenceFailure=true shows the same three diagnostics for the yield form at the head; at the base the switch forms report only the `assigning` diagnostic.

Reproducer:

```java
// JSpecify mode, WarnOnGenericInferenceFailure=true
static <T extends @Nullable Object> T id(T t) { return t; }
String field = "";
void arm(boolean flag, @Nullable String ns) {
  // inference failure: type variable T constrained to be both @NonNull and @Nullable
  // passing @Nullable parameter 'ns' where @NonNull is required
  field = flag ? id(ns) : "x";
}
void sw(int k, @Nullable String ns) {
  // current: the two diagnostics above, plus assigning @Nullable expression to @NonNull field
  // expected: the same diagnostics as the conditional arm
  field = switch (k) { default -> id(ns); };
}
```

Proposed solution: Make one helper own the question "is this expression a result of an enclosing conditional or switch expression, and which is the outermost one": getEnclosingResultExpressionPath, with the conditional case restricted to the true and false operands (the condition, switch selectors, labels and guards are not result positions). Every upward walk asks it, and the downward enumerations agree with it:
- GenericsChecks.java:2981 getEnclosingResultExpressionPath (wrong: climbs from the condition)
- GenericsChecks.java:2886 getTargetTypeFromParentContext and its Javadoc at 2874-2879 (wrong through 2981)
- GenericsChecks.java:2795 getConditionalOrSwitchExpressionType (wrong through 2981: reuses the enclosing conditional's cached type for its condition)
- GenericsChecks.java:2830 inferConditionalExpressionType and 2865 getTargetTypeForConditionalExpression (wrong through 2886 when no explicit target is passed); route conditionals through getConditionalOrSwitchExpressionType with an optional explicit target and remove these two
- GenericsChecks.java:4084 getDirectCallContextForInference conditional branch and 3039 getOutermostConditionalExpressionPath (wrong: the condition inherits; replace both by the helper and remove getOutermostConditionalExpressionPath)
- GenericsChecks.java:4014 getDirectCallContextForInference (wrong: no switch-result case; the helper supplies it)
- GenericsChecks.java:4306 addPolyNullResultConstraintsFromDirectAssignmentContext parent list (wrong: admits the condition, omits switch results)
- right today: GenericsChecks.java:3230 getMethodReferenceType, 2548 returned-lambda target recovery, 1832 and 1855 generateConstraintsForPseudoAssignment, 2741 checkTypeParameterNullnessForConditionalExpression, 3101 conditional or switch argument caching, NullAway.java:853 matchSwitchExpression with NullabilityUtil.java:93 getSwitchExpressionResults.

Accepted when: `field = switch (k) { default -> id(ns); };` and `field = switch (k) { default -> { yield id(ns); } };` report the same diagnostics as `field = flag ? id(ns) : "x"`; a switch, a conditional, a generic call and a PolyNull call each used as the condition of a `?:` whose target is `String` or `Comparable<@Nullable Boolean>` get no diagnostic about that target; and getOutermostConditionalExpressionPath has no caller.


F18 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2900-2903 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2900-L2903): A switch expression assigned to a field of unmarked code is now checked against the field's type, which a plain assignment to that field is not.

Problem: matchAssignment skips every check when the assigned field belongs to unmarked code, because its type arguments have unspecified nullness, but the new switch-result check takes the same field's declared type as its target with no such test. Any switch assigned to an unmarked library's parameterized field can now warn. NullAway.java:608-611 returns `Description.NO_MATCH` for an assignment to an unannotated symbol before checkTypeParameterNullnessForAssignability. GenericsChecks.java:2901-2903 sends assignments and variables to getTargetTypeForAssignmentContext, which (3018-3030) returns the assigned variable's declared type whatever its annotation status, and checkConditionalOrSwitchResults (2764-2770) checks every result against it. A CompilationTestHelper test in JSpecify mode with `com.other` unmarked shows at the head that `Lib.field = b ? nl : nl;` reports two Conditional mismatches; at the base the switch line reports nothing and the conditional line reports the same two mismatches.

Reproducer:

```java
// com.other is unmarked: public class Lib { public static List<String> field; }
void plain(List<@Nullable String> nl) {
  Lib.field = nl;                                   // no diagnostic
}
void sw(int k, List<@Nullable String> nl) {
  // current: Switch expression must have type List<String> but the sub-expression has type List<@Nullable String>, which has mismatched nullability of type parameters
  // expected: no diagnostic, as for plain
  Lib.field = switch (k) { default -> nl; };
}
```

Proposed solution: Resolved by the decision proposed in F2, which marks a target supplied by a field of unmarked code as unspecified; this site needs no fix of its own. If that fix is deferred, this finding is deferred with it.

Accepted when: The nested `Lib.field = switch (k) { default -> b ? nl : nl; };` also reports nothing, while the same assignments to a field of a marked class still report the switch mismatch.


F19 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3159-3174 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3159-L3174): A method reference whose target type comes from an unmarked parameter or field is now checked against that type, as a plain value and as a conditional or switch result, although a lambda in the same place is not.

Problem: The reference check now runs when the reference is visited, whatever supplied its target, and skips only a target whose functional interface method is unmarked. When the interface is marked but its type arguments come from an unmarked method's parameter or an unmarked field, those type arguments have unspecified nullness, yet the reference is reported. At the base, such references were checked only for calls to annotated methods. GenericsChecks.java:3161-3174: the test of the functional interface method's annotation status (`if (unannotatedTarget) { return false; }`) is the only one; the target type comes from getMethodReferenceType (3232-3252), which takes it from getTargetTypeFromParentContext or the enclosing conditional or switch with no annotation test. NullAway.java:1528-1535: matchMemberReference calls inferAndCheckMethodReferenceNullability for every reference in annotated code; NullAway.java:2540 and 2579 run the argument check only `if (isMethodAnnotated)`, and NullAway.java:608 skips an assignment to an unannotated symbol. A CompilationTestHelper test in JSpecify mode with `com.other` unmarked, a marked `MFn<T extends @Nullable Object> { T get(); }`, and an unmarked `com.other.Lib` declaring `static void takeFn(MFn<List<String>> f)` and `static MFn<List<String>> fnField` shows at the head: `Lib.fnField = this::nlist`, `Lib.fnField = switch (k) { default -> this::nlist; }` and `Lib.takeFn(switch (k) { default -> this::nlist; })` each report the return mismatch once; `Lib.takeFn(b ? () -> nl : () -> nl)` reports nothing. At the base none of these lines reports anything.

Reproducer:

```java
// com.uber (marked): public interface MFn<T extends @Nullable Object> { T get(); }
// com.other (unmarked): public class Lib { public static void takeFn(MFn<List<String>> f) {} }
List<@Nullable String> nlist() { ... }
void lam(List<@Nullable String> nl) {
  Lib.takeFn(() -> nl);                               // no diagnostic
}
void ref(boolean b) {
  // current: referenced method returns List<@Nullable String>, but functional interface method returns List<String>, which has mismatched type parameter nullability (once, then twice)
  // expected: no diagnostic, as for lam
  Lib.takeFn(this::nlist);
  Lib.takeFn(b ? this::nlist : this::nlist);
}
```

Proposed solution: Resolved by the decision proposed in F2, which gives getMethodReferenceType the specified-ness of the target together with the type, so inferAndCheckMethodReferenceNullability skips a target whose type arguments come from an unmarked parameter or field as it skips an unmarked functional interface method; testing the interface method alone misses a marked interface instantiated by an unmarked declaration. If that fix is deferred, this finding is deferred with it.

Accepted when: `Lib.takeFn(switch (k) { default -> this::nlist; })` and `Lib.fnField = this::nlist` also report nothing, while `MFn<List<String>> f = this::nlist;` and the same call to a marked `takeFn` still report the return mismatch.


F20 major nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:4084-4093 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L4084-L4093), outside the diff: A generic or PolyNull call used as the condition of a `?:` takes the `?:` result's target type, so a nullable argument is reported as `passing @Nullable parameter` and the unboxing error is lost.

Problem: getDirectCallContextForInference gives a call whose parent is a conditional the target of the outermost enclosing conditional, without checking that the call is the true or false operand, and getOutermostConditionalExpressionPath climbs out of a condition the same way. A call in the condition is inferred against the target of the conditional's value, and drops the `unboxing of a @Nullable expression` that `if (id(nb))` gets. The PolyNull result constraints go through the same lookup. This change makes it reach conditionals inside switch results, where the base gave the right unboxing error. GenericsChecks.java:4084-4085 takes any operand of the conditional, the condition included, and 3048-3051 in getOutermostConditionalExpressionPath climbs without checking the operand either; getTargetTypeForConditionalExpression then delegates to getTargetTypeFromParentContext, which since this change climbs through switch results as well (getEnclosingResultExpressionPath, 2981-3005). GenericsChecks.java:4306-4309: addPolyNullResultConstraintsFromDirectAssignmentContext admits a ConditionalExpressionTree parent for any operand and then calls getDirectCallContextForInference (4313). A CompilationTestHelper test in JSpecify mode with WarnOnGenericInferenceFailure=true shows that `return id(nb) ? "a" : "b"`, `takes(id(nb) ? "a" : "b")` and `field = (flag ? id(nb) : b) ? "a" : "b"` report the same two diagnostics as `field = id(nb) ? "a" : "b"` at both the base and the head. With OnlyNullMarked=true, `field = o.orElseGet(ns) ? "a" : "b"` (Optional<Boolean>, Supplier<@Nullable Boolean>), the return and argument forms, and at the head the switch-arm form `return switch (k) { default -> o.orElseGet(ns) ? "a" : "b"; };` report `inference failure: linked nullness for call to orElseGet constrained to be both @NonNull and @Nullable`; `if (o.orElseGet(ns)) {}` and, at the base, the switch-arm form report `unboxing of a @Nullable expression`. Per JLS 15.25, the first operand of a conditional must be boolean or Boolean; only the second and third operands may be in the conditional's assignment or invocation context.

Reproducer:

```java
// JSpecify mode, AnnotatedPackages=com.uber, WarnOnGenericInferenceFailure=true
static <T extends @Nullable Object> T id(T t) { return t; }
String field = "";
String switchCond(int k, @Nullable Boolean nb) {
  // current (head): inference failure: type variable T constrained to be both @NonNull and @Nullable
  //                 passing @Nullable parameter 'nb' where @NonNull is required
  // expected (and base 26e047d): unboxing of a @Nullable expression 'id(nb)'
  return switch (k) { default -> id(nb) ? "a" : "b"; };
}
void fieldCond(@Nullable Boolean nb) {
  // current (head and base): the same two diagnostics; expected: unboxing of a @Nullable expression
  field = id(nb) ? "a" : "b";
}
```

Proposed solution: Resolved by the single result-position walk proposed in F6: getDirectCallContextForInference and addPolyNullResultConstraintsFromDirectAssignmentContext ask it for the expression whose result contains the call, so a call that is the condition of a conditional gets no target from it, as a call in an `if` condition gets none; this site needs no fix of its own. If that fix is deferred, this finding is deferred with it.

Accepted when: One level deeper, `field = (flag ? id(nb) : b) ? "a" : "b"` also reports `unboxing of a @Nullable expression` and no `passing @Nullable parameter 'nb'` or inference failure; `field = o.orElseGet(ns) ? "a" : "b"` with `Supplier<@Nullable Boolean> ns` reports the unboxing error, not `linked nullness ... constrained to be both`; `field = flag ? id(ns) : "x"` with `@Nullable String ns` still reports the inference failure.


F7 minor nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3101-3104 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3101-L3104): Caching the formal parameter as a conditional or switch argument's type makes the subtype check below compare that parameter with itself, and nothing says so.

Problem: A reader sees `subtypeParameterNullability(formalParameter, actualParameterType, state)` with `actualParameterType` read back from the map just written, and cannot tell that the argument is never checked here on purpose; the method-reference branch above explains and returns early in the same situation. GenericsChecks.java:3103 writes `inferredPolyExpressionTypes.put(actualParameterWithoutParentheses, formalParameter);`, 3109-3113 read it back into `actualParameterType`, and 3132 runs the subtype check. GenericsChecks.java:3093-3097, the method-reference branch: "Return early: the cached method reference type is derived from the formal parameter type, so the subtype check below would compare that type with itself." followed by `return;`. Since `isCallNeedingInference` is false for a conditional or a switch, nothing between the cache write and the check should change `actualParameterType`; the results are checked against the cached type in checkConditionalOrSwitchResults when the expression is visited. Introduced in 55eb54d1 (https://github.com/uber/NullAway/commit/55eb54d1ba38e6404859b6097c706c409998d5fc).

Suggested change:

```java
              if (actualParameterWithoutParentheses instanceof ConditionalExpressionTree
                  || actualParameterWithoutParentheses instanceof SwitchExpressionTree) {
                // checkConditionalOrSwitchResults checks the results against this cached type when
                // the expression is visited; the check below would compare the formal parameter
                // type with itself.
                inferredPolyExpressionTypes.put(actualParameterWithoutParentheses, formalParameter);
                return;
              }
```

Accepted when: GenericsTests still reports `Conditional expression must have type ...` and `Switch expression must have type ...` on the incompatible arguments.


F8 minor nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3167-3169 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3167-L3169): The comment on running inference for unmarked targets puts the constraining annotations on the target's type arguments, but the test it cites has them on the interface method's parameter and return.

Problem: The next lines return `false` for an unmarked target without using `inferenceResult`, so the reader relies on the comment for what the inference is for; it names the wrong annotations and not the consumer, the override checks. GenericsChecks.java:3167-3168: "Inference runs even for an unmarked target, because explicit @Nullable annotations on its type arguments can constrain it;". nullaway/src/test/java/com/uber/nullaway/jspecify/GenericMethodLambdaOrMethodRefArgTests.java:145-147 declares `@NullUnmarked interface ExplicitNullableFn { @Nullable Object apply(@Nullable Object value); }` (no type arguments), and its Javadoc at 128-131 says "Explicit {@code @Nullable} parameter and return annotations within a {@code @NullUnmarked} functional interface are used". GenericsChecks.java:3302 caches the result in inferredTypeVarNullabilityForGenericCalls; getMemberReferenceMethodType (2272) reads it through getInferredMethodTypeForGenericMethodReference, called from NullAway.java:996 in the override check.

Suggested change:

```java
    // Inference runs even for an unmarked target: explicit @Nullable annotations on its method's
    // parameter and return types can constrain the referenced method's type variables, and the
    // override checks read the cached result through getMemberReferenceMethodType. See the test
    // `GenericMethodLambdaOrMethodRefArgTests.explicitlyNullableUnmarkedMethodReferenceTargetsCheckParameterNullness`
```


F9 minor, pre-existing nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1599-1601 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L1599-L1601): An inference failure on a nested diamond's class type variable is still reported at the enclosing call as a bare `T`, because the new suffix names only method type variables.

Problem: Joint inference also solves the class type variables of a nested diamond constructor. When one fails, the message reported on `id(...)` reads as if it were about `id`'s own `T`, whose bound in the reproducer is `@Nullable`, so the message contradicts the declaration the reader looks at. GenericsChecks.java:1599-1600 adds the suffix only `if (owner.getKind() == ElementKind.METHOD && !owner.equals(reportedMethod))`. getCallTypeParameters (1613-1624) infers, for a diamond call, `getConstructedTypeAtCallSite(newClassTree).tsym.getTypeParameters()`, the class's own type variables. A CompilationTestHelper test in JSpecify mode with WarnOnGenericInferenceFailure=true also reports `passing @Nullable parameter 's' where @NonNull is required` on the reproducer's line; `id`'s `T` has a `@Nullable` bound, so the failing `T` is `Box`'s. At the base, inferenceFailureMessage formats every variable bare, so the bare `T` predates the change; commit 45b6c75 adds the suffix for "a type variable belonging to another method". A deeper nesting, `Object o = id(id(new Box<>(s)));`, may report at the outermost call through the same joint inference and get the same bare `T` (by reading; not run).

Reproducer:

```java
// JSpecify mode, WarnOnGenericInferenceFailure=true
@NullMarked class Test {
  static class Box<T> { Box(T t) {} }
  static <T extends @Nullable Object> T id(T t) { return t; }
  void f(@Nullable String s) {
    // current:  inference failure: type variable T is constrained to be @Nullable, but its upper bound requires it to be @NonNull
    // expected: inference failure: type variable T of com.uber.Test.Box is constrained to be @Nullable, but its upper bound requires it to be @NonNull
    Object o = id(new Box<>(s));
  }
}
```

Proposed solution: Decide whether to add the suffix by whether the failing variable is one the reported site infers, not by its owner's element kind: pass the reported site's inferred variables (`getCallTypeParameters(callTree)`, or the referenced method's type parameters for a reference) and add the suffix to any variable outside that list, whether its owner is a method, a constructor, or a class. For the reproducer the message then reads: `inference failure: type variable T of com.uber.Test.Box is constrained to be @Nullable, but its upper bound requires it to be @NonNull`

Accepted when: `Object o = id(id(new Box<>(s)));` also names `Box` as the variable's declarer, and a failure on `id`'s own `T` still carries no suffix.

Follow-up: this fails before this change too. If you like, fix it here, or file a separate issue for it; or I can file a follow-up issue.


F10 minor nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2758-2759 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2758-L2759): "arrow-case bodies" in the new comments also covers block bodies, which are not results; use the JLS term "result expressions" that the new member names already use.

Problem: In `case 1 -> { yield x; }` the block is the arrow-case body, but only `x` is a result, so a reader of `@param results the conditional arms, or the arrow-case bodies and yield values` cannot tell that block bodies are excluded. The change uses three phrasings for one concept: "arrow-case bodies" (2758, 2876, 2980), "arrow bodies" (2976), and "the body of each `case L -> expression;`" in NullabilityUtil. JLS 21 §15.28.1 (https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.28.1) defines the term: "If the switch rule is of the form ... -> Expression then Expression is a result expression of the switch expression. If the switch rule is of the form ... -> Block then every expression which is immediately contained in a yield statement in the Block whose yield target is the given switch expression is a result expression." The new members already use it: NullabilityUtil.getSwitchExpressionResults, GenericsChecks.getEnclosingResultExpressionPath, checkConditionalOrSwitchResults. Introduced in 58c40c94 (https://github.com/uber/NullAway/commit/58c40c94ddf6aab4d97c7aa15b074a9058a72cbb).

Proposed solution: Say "result expressions" in these comments, and define the term once with its JLS reference (§15.28.1) in the Javadoc of `NullabilityUtil.getSwitchExpressionResults`, which already lists the expression bodies of arrow cases and the yield values that complete this switch.


F11 minor nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:3222-3230 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3222-L3230): No test catches getMethodReferenceType caching a recovered target outside conditional and switch results, and a PIT mutant that does so survives.

Problem: earlyReferenceTypeQueriesDoNotFreezeUninferredTargets queries early only for references that are direct arguments or conditional/switch results. A direct argument of a generic call recovers no early target, so caching cannot freeze anything there; the case the rule also protects, a reference whose early recovered target is provisional, such as one returned from a lambda argument of a generic call, is not queried early by any test. GenericsChecks.java:3222-3228 documents the rule: "Does not cache the recovered method-reference type. A query can precede enclosing generic call inference ... Caching that early type would preserve it instead of recovering the final target." `./gradlew :nullaway:pitestDiff` reports line 3240 `|| enclosingExpression instanceof SwitchExpressionTree` as "survived: removed conditional - replaced equality check with false, in getMethodReferenceType", reached by 53 tests including those of ResultExpressionTargetTests; with it, every reference goes through getConditionalOrSwitchExpressionType, which caches the target getTargetTypeFromParentContext recovers (2813-2815). With line 3240 changed to `|| enclosingExpression instanceof ExpressionTree`, the test below fails on each case run alone ("nullable list element in java.util.function.Supplier<java.util.List<java.lang.String>> ... expected to be true" at TargetCheckingNullAway.matchMemberReference); both pass at the head (`./gradlew :nullaway:test --tests 'com.uber.nullaway.jspecify.ResultExpressionTargetTests'`).

Test to add:

```java
// ResultExpressionTargetTests, with TargetCheckingNullAway (queries acceptAfterEarlyQuery's first argument before inference)
@NullMarked class Test<T> {
  List<@Nullable T> nullableValues() { throw new UnsupportedOperationException(); }
  static <U extends @Nullable Object> void acceptAfterEarlyQuery(
      Supplier<Supplier<List<U>>> fn, List<U> values) {}
  static void lambda(Test<String> target, List<@Nullable String> values) {
    acceptAfterEarlyQuery(() -> target::nullableValues, values);
  }
  static void blockLambda(Test<String> target, List<@Nullable String> values) {
    acceptAfterEarlyQuery(() -> { return target::nullableValues; }, values);
  }
}
// head: passes
// with getMethodReferenceType caching every recovered target: fails,
//   "nullable list element in Supplier<List<String>> ... expected to be true"
```

Proposed solution: Add the reproducer's lambda-returned references to the early-query test.

Accepted when: With getMethodReferenceType changed to cache every non-null recovered target (for example, line 3240's condition made true for all references), a :nullaway test fails for the expression-lambda form and for the block-lambda form, each on its own.


F12 minor, medium confidence nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2804-2806 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2804-L2806): No test takes the branch where getConditionalOrSwitchExpressionType reuses an enclosing result's cached type without caching it.

Problem: Nothing shows that a nested result queried from dataflow, or with provisional lambda parameter types, returns the enclosing type without writing it to inferredPolyExpressionTypes; AGENTS.md asks for a test or a `diff-coverage: ignore` reason on such a line. Diff coverage of the full `./gradlew :nullaway:test -PdiffBase=26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8` run: "2804: 1 of 2 branches covered: if (okToCacheInferenceResult(calledFromDataflow)) {". To reach it, dataflow (calledFromDataflow=true) or provisional lambda-parameter inference would need to query a nested conditional or switch result after its enclosing expression's type is cached (for a generic-call argument at GenericsChecks.java:3103) but before the visitor caches the nested one.

Proposed solution: Add a case where dataflow queries a nested conditional arm of a generic-call argument, for example a dereference of an element obtained through `flag ? (g ? a : b) : c`; if no such query exists, mark the branch with `// diff-coverage: ignore -- <reason>`.

Accepted when: The diff-coverage report shows both branches as covered, or the line carries a `diff-coverage: ignore` marker whose reason holds.


F13 nit nullaway/src/test/java/com/uber/nullaway/jspecify/ResultExpressionTargetTests.java:254-261 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/test/java/com/uber/nullaway/jspecify/ResultExpressionTargetTests.java#L254-L261): The assertions in ResultExpressionTargetTests and SwitchExpressionWorkTests throw from inside the checker, so the first failing case aborts the compilation and hides the later cases in the same source.

Problem: A Truth failure inside a matcher becomes Error Prone's single `An unhandled exception was thrown` error, so a regression that breaks the arrow, yield, and nested cases shows one per run. ResultExpressionTargetTests.java:255-260, 222-224, 249-251 call assertThat/assertWithMessage inside TargetCheckingNullAway's matchers; nullaway/src/test/java/com/uber/nullaway/SwitchExpressionWorkTests.java:90-92 does the same inside matchSwitchExpression. With GenericsChecks.java:3240 changed to `|| false`, inferredTargetsAreAvailableBeforeResultExpressionsAreVisited reports only `/Test.java:14: error: An unhandled exception was thrown by the Error Prone static analysis plugin` (the arrow case); with the arrow case removed and the same change, it fails at `/Test.java:17` (the yield case), which the first run did not report.

Proposed solution: Report a failed check as a diagnostic, for example by having the matcher return `buildDescription(tree).setMessage(...)`, so each failing case shows as `Saw unexpected error on line N` in one run; or collect the messages and assert on the list after doTest().

Accepted when: With GenericsChecks.java:3240 `|| enclosingExpression instanceof SwitchExpressionTree` replaced by `|| false`, one run of inferredTargetsAreAvailableBeforeResultExpressionsAreVisited reports both the arrow case and the yield case.


F14 nit nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2885-2899 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2885-L2899): getTargetTypeFromParentContext still says `2. ... Three cases` after the step 1 comment was removed and a lambda case added, and its @SuppressWarnings reason names case bodies it no longer compares.

Problem: GenericsChecks.java:2899 `// 2. We are at the right point in the tree now. Three cases:` follows no step 1 (the change removed `// 1. Climb up to corresponding "assignment-like" context:`), and the body now has five contexts: 2a, 2b, the unlabeled lambda case at 2920, 2c, and the constructor case. GenericsChecks.java:2885: `@SuppressWarnings("ReferenceEquality") // Tree identity identifies case bodies and arguments.`; the only tree `==` in this method is the argument check (`ASTHelpers.stripParentheses(arg) == argumentTree`); the case-body comparison is in getEnclosingResultExpressionPath, which has its own suppression at 2980.

Proposed solution: Reduce the suppression reason to argument identity, and replace the numbered `2.`/`Three cases` line with labels that match the contexts the method handles, or drop the numbering.


F15 nit, medium confidence nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2544-2546 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2544-L2546): `A lambda's declared return type` reads as the returned lambda's own type, but the type that can be an unsubstituted type variable is the enclosing function's declared return type.

Problem: GenericsChecks.java:2536: `Type formalReturnType = methodSymbol.getReturnType();`, where `methodSymbol` is the enclosing method's symbol (`@param methodSymbol symbol for enclosing method`); commit c8584c6 names `Supplier.get()`'s declared type variable as the case. Introduced in abf08584 (https://github.com/uber/NullAway/commit/abf085848f2654c117520f67e6c47b4bf678e3c5).

Suggested change:

```java
      // Lambda parameter checking needs the target's nested annotations in the cache. The enclosing
      // function's declared return type may be an unsubstituted type variable, such as T of
      // Supplier.get(), so recover the instantiated return type from the parent context before
      // caching the returned lambda.
```


F16 nit, medium confidence nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:144-146 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L144-L146): `explicit arguments can still constrain an enclosing call` leaves unclear whether type or value arguments are meant, and whether a site with explicit type arguments can be a key.

Problem: The old text said the call "must not have any explicit type arguments"; the map now holds such sites, since every method-reference argument, `Test::<String>m` included, is added to `allCalls` and gets the run's result. GenericsChecks.java:1881 adds any MemberReferenceTree argument to `allCalls`; 1574-1576 caches a failure for every `inferredCall : allCalls`.

Suggested change:

```java
   * Maps each call or method reference that took part in a generic inference run to that run's
   * result. A site's explicit type arguments are not inferred, but they still constrain the run, so
   * such a site can be a key. If a tree is absent, no inference result has been cached for it.
```


F17 nit, medium confidence nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:2753-2755 (https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2753-L2755): `preferring a cached inference result` names the wrong cache: the preferred value is the contextual type cached for the expression or an enclosing conditional or switch, not a generic inference result.

Problem: In this class an inference result is a CallInferenceResult in inferredTypeVarNullabilityForGenericCalls; the method reads inferredPolyExpressionTypes. GenericsChecks.java:2795-2808: getConditionalOrSwitchExpressionType returns `inferredPolyExpressionTypes.get(tree)`, else the entry of `getEnclosingResultExpressionPath(tree, ...)`'s leaf, before recovering from the parent context.

Suggested change:

```java
   * Checks conditional arms or switch results against their shared contextual type, preferring a
   * contextual type already cached for the expression or an enclosing conditional or switch to the
   * target recovered from the parent context. Only called in JSpecify mode.
```
