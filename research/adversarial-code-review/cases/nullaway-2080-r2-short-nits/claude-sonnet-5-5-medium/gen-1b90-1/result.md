Review finished and worktrees cleaned up. Here is the body of `email.md`:

Subject: Review of Check method references and result expressions consistently across target contexts (issue-2063, PR #2080): Result: REQUEST_CHANGES (1 major, 3 minor, 1 nit)

Result: REQUEST_CHANGES (1 major, 3 minor, 1 nit)
Revision: https://github.com/uber/NullAway/compare/26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8...158d0ff2e717c5866808d123e1b6851a9e16d2cc
Not checked: Nothing was run: line and mutation coverage of the changed code could not be measured because the build dependencies were unavailable offline, so the tests were judged by reading only. The pull request description and discussion were not available, so the claims the change makes about new warnings and fixed issues were checked against commit messages only.

One finding blocks the merge: the new method-reference inference cache has no test that shows it hits (F1). F4 is an open question whose answer can change its severity.

F1 major [`GenericsChecks.java:3283-3290`](https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L3283-L3290): The method-reference inference cache has no test that shows it hits.

Problem: the repository's performance rule requires a new cache to come with a test that shows it hits, because javac creates new Type objects and TreePath has no equals. Removing the early return, or the put, still prints each failure once and leaves every test result unchanged, so a regression that solves the same reference twice is invisible. The case the early return was written for, a cached success with non-empty nullability for this reference, has no test that observes a second solve. In `inferMethodReferenceTypeArguments`, `GenericsChecks.java:3285-3289` returns the cached result and line 3302 stores it again. `reportInferenceFailure` (`GenericsChecks.java:4350-4354`) returns early when `!callsWithReportedInferenceFailures.add(callTree)`, so a repeated solve prints nothing extra. `GenericInferenceErrorReportingTests.java:301` (`methodReferenceInferenceFailuresAreReportedOnce`) and the `cached(...)` case near line 632 assert only printed diagnostics. The counting tests in the change (`ResultExpressionTargetTests` CountingPath, `SwitchExpressionWorkTests`) count parent-path reads and case-list reads, not solver runs for a method reference. No test was run, so that the tests still pass without the early return is inferred from the assertions.

Test to add:
```java
// Needed: a NullAway subclass that counts ConstraintSolver runs (or inferMethodReferenceTypeArguments solves) per MemberReferenceTree,
// compiling a generic method reference visited after enclosing-call inference already cached its result.
// Expected: one solve per reference. Today: deleting `return result;` at GenericsChecks.java:3288 changes no test result.
```

Proposed solution: add a counting test, in the style of `ResultExpressionTargetTests`, that fails if the same generic method reference is solved twice: one reference whose inference succeeds with non-empty nullability and one whose inference fails. Show too that the `getMethodReferenceType` lookup in `inferredPolyExpressionTypes` hits for a plain argument or assignment reference, not only for returned references.

Accepted when: a test counts solver runs (or parent-path reads) per generic method reference, once for a success with non-empty nullability and once for a failure. It fails when the early return at `GenericsChecks.java:3288` or the `inferredPolyExpressionTypes` lookup in `getMethodReferenceType` is removed.

F2 minor [`GenericsChecks.java:2991-2992`](https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2991-L2992): A conditional or switch expression in the condition position of a conditional inherits the outer conditional's target and is checked against it.

Problem: `getEnclosingResultExpressionPath` climbs whenever the parent is a `ConditionalExpressionTree`, without asking whether the child is the true or false arm. A boxed-Boolean conditional or switch used as the condition therefore takes the outer target type, and `checkConditionalOrSwitchResults` reports a false mismatch at its results. A probe at head in JSpecify mode gave 'Conditional expression must have type Comparable<@Nullable Boolean> but the sub-expression has type Boolean' twice, on b1 and b2, for `r1`. It gave 'Switch expression must have type ...' on b1 for `r2`. `nb` matches the target and the inner expressions are conditions, not results. The Javadoc of `getTargetTypeFromParentContext` (`GenericsChecks.java:2875-2884`) lists 'the arms and condition of a conditional expression' as inheriting the target. At the base the conditional-in-condition form likely already climbed the same way (not run at base). The switch-in-condition form and the Javadoc claim come from this change. Introduced in [`55eb54d`](https://github.com/uber/NullAway/commit/55eb54d1ba38e6404859b6097c706c409998d5fc).

Reproducer:
```java
static void f(boolean b, int k, Boolean b1, Boolean b2, Comparable<@Nullable Boolean> nb) {
  Comparable<@Nullable Boolean> r1 = (b ? b1 : b2) ? nb : nb;                  // current: 2 'Conditional expression must have type' errors; expected: none
  Comparable<@Nullable Boolean> r2 = (switch (k) { default -> b1; }) ? nb : nb; // current: 'Switch expression must have type' error; expected: none
}
```

Proposed solution: decide 'is a result of the enclosing conditional' by identity with its parenthesis-stripped true or false expression, as the switch case compares with the case body, so that the condition position does not climb. Update the Javadoc of `getTargetTypeFromParentContext` to say that only the arms inherit.

Accepted when: the two statements above give no 'Conditional expression must have type' or 'Switch expression must have type' diagnostic. A boxed-Boolean conditional nested one level deeper in the condition (`(b ? (b ? b1 : b2) : b2) ? nb : nb`) also gives none. Arms such as `flag ? x : y` still inherit the target.

F3 minor, medium confidence [`GenericsChecks.java:2774-2776`](https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2774-L2776): Each switch result gets its path from a fresh `TreePath.getPath` search, so a switch with N arms does quadratic work where `pathWithLeaf` was constant.

Problem: `TreePath.getPath(state.getPath(), result)` walks the switch subtree from its root until it meets `result`, so the loop over N results costs the sum over arms of the size of the preceding arms. It runs for every switch expression with a target type in JSpecify mode, and again in `generateConstraintsForPseudoAssignment` for each inference run the switch takes part in. A generated switch with thousands of arms allocates millions of TreePath nodes per visit. The call is at `GenericsChecks.java:2775` inside `for (ExpressionTree result : results)` and at `GenericsChecks.java:1860`. The conditional code it replaces used `NullabilityUtil.pathWithLeaf(state.getPath(), part)`, a single `new TreePath(path, leaf)`. Introduced in [`c3e0bb0`](https://github.com/uber/NullAway/commit/c3e0bb092f7de732d01a0cf7d8cc906d02a0b830).

Proposed solution: build each result's path once from the switch path: `pathWithLeaf(switchPath, body)` for an arrow body, and for a yield value the path collected while the results are gathered, so no result triggers a search from the switch root.

Accepted when: a JSpecify-mode test with `return switch (k) { case 0 -> a0; ... }`, and one with yield blocks, shows by a counting hook that the number of TreePath nodes created for result paths grows linearly with the number of arms (2N arms at most about twice N). A generic-call argument switch of the same size also stays linear.

F4 minor, question [`GenericsChecks.java:2980-2981`](https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2980-L2981): Do generic and PolyNull-modeled calls that are switch results get the switch's target in the call-inference paths that still climb only conditionals?

Problem: the change makes switch results share the target of the enclosing expression, but the conditional-only helpers remain beside their shared twins. Three callers still recognise only a conditional parent:
- `getDirectCallContextForInference` (a CaseTree or YieldTree parent falls to the unhandled case, `GenericsChecks.java:4084-4094`).
- The PolyNull result-constraint gate (`GenericsChecks.java:4309-4312`, which lists AssignmentTree, VariableTree, ReturnTree and ConditionalExpressionTree only).
- The assignment and return checks.

The checker path passes the switch's target explicitly (`GenericsChecks.java:1855-1870` does so for generic-call arguments), so a check works when the switch is visited first. An inference not preceded by that check, or not cached (dataflow), runs without the target, unlike the same call as a conditional arm. The climb and the cache-and-fallback logic also exist twice (`inferConditionalExpressionType`, called at `GenericsChecks.java:1377` and `:2571`, duplicates `getConditionalOrSwitchExpressionType`; `getTargetTypeForConditionalExpression` only forwards to `getTargetTypeFromParentContext`), so the two copies can drift.

Proposed solution: answer whether a test infers a generic call, and a PolyNull-modeled call, as a switch result outside `checkConditionalOrSwitchResults`, for example in a dataflow-dependent position. If not, make the three remaining conditional-only callers use `getEnclosingResultExpressionPath` and `getConditionalOrSwitchExpressionType`. Then delete `getOutermostConditionalExpressionPath`, `inferConditionalExpressionType` and `getTargetTypeForConditionalExpression` if nothing else uses them. If a caller must stay conditional-only, say why in its Javadoc.

Accepted when: with `static <T extends @Nullable Object> List<T> make()`, these give identical diagnostics: `List<@Nullable String> l = flag ? make() : make();`, the same with `switch (k) { default -> make(); }` and with `yield make();`, and the dataflow-dependent form `switch (k) { default -> make(); }.get(0).length()`. Also, one climb helper and one cache-and-fallback type helper exist for conditional and switch expressions.

F5 nit [`GenericsChecks.java:2899-2900`](https://github.com/uber/NullAway/blob/158d0ff2e717c5866808d123e1b6851a9e16d2cc/nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java#L2899-L2900): The step comments in `getTargetTypeFromParentContext` start at '2.' and say 'Three cases' after the code grew a lambda-parent case.

Problem: the change deleted step '1. Climb up to corresponding assignment-like context'. The climb now happens in `getEnclosingResultExpressionPath`, so the numbering begins at 2 with no 1. An unnumbered lambda-parent case now sits between 2b and 2c, so 'Three cases' and the labels no longer match the code. Introduced in [`55eb54d`](https://github.com/uber/NullAway/commit/55eb54d1ba38e6404859b6097c706c409998d5fc).

Proposed solution: say that the climb to the result expression is done by `getEnclosingResultExpressionPath`, drop or renumber the steps, and label the lambda-parent case.

Reviewed at [`158d0ff2`](https://github.com/uber/NullAway/compare/26e047d6d0c6cf408b2c898dcbc03b7f964ea5a8...158d0ff2e717c5866808d123e1b6851a9e16d2cc).
