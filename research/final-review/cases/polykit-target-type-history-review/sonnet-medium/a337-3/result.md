# Final review of `3d482ce..HEAD`

The drift script ran. The change adds four branches to `TargetTypes.of`. They fix #11, #12, #14 and #15 only for the exact shapes the tests use, and the same defect remains one level out.

I did not build or run anything. `sb` was not used. The change has no pull request text, so none was read. The task statement was handed over, and the four commit messages claim the same four cases.

## Item 1: comments consistent with the code and with each other
- **None.**
- The drift script tags only `TargetTypes.of` as `code-changed, comment-unchanged`. Its doc comment ("the type the context of `expr` expects, or null where the context gives no type") is still true of the new body.
- The class comment, `Node.java` and the README agree with it.
- No comment narrates the change.
- No added comment is an inline comment or states a term.
- Comments the change adds: none. Terms it coins: none.

## Item 2: claimed cases covered

| Claim | Test |
| --- | --- |
| #11 lambda as call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 returned lambda | `returnedLambdaGetsTheReturnType` |
| #14 parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 lambda in a conditional (both branches) | `lambdaInAConditionalBranchGetsTheVariableType` |

No command lines are claimed. No hunk goes beyond the claimed changes.

**Finding (substantive).** The call and return tests cannot tell their branch from a wrong one.
- **Where:** `TargetTypesTest.java:16-17`, used by tests at lines 27-31 and 34-38.
- **Cause:** `APPLY` is `new Method("apply", List.of(FN), FN)`, so its parameter type and its return type are both `FN`.
- **Effect:** the return branch could read `paramTypes().get(0)`, or the call branch could read `returnType()`, and both tests would still pass.
- **If declined:** a swapped field in either branch ships green. The issues claim "the parameter type" for #11 and "the return type" for #12.
- **Request:** give the method distinct types, for example parameter `FN` and return a different `Type`, and assert each branch against its own.

## Item 3: boundaries, partitions, and the negative control

**Finding (substantive).** The new tests check only the success case of each new condition. Each condition has an excluded partition that nothing exercises.
- **Conditional (`TargetTypes.java:28`):** `cond.condition() != expr` guards the condition operand. The test builds a `Conditional` whose condition is a `Variable`, but never asks `TargetTypes.of` about that operand. Dropping the guard would still pass. The request is an assertion that `of(condition)` is null.
- **Parenthesized (`:25`):** the case of parentheses not under an `Assign` is missing. The expected answer is null, as with `(s -> s);` as a statement.
- **Call (`:19-20`):** only a single-argument call is tested. A lambda in the second argument position would pin `indexOf`. A lambda with no corresponding parameter, as with extra or variadic arguments, would throw `IndexOutOfBoundsException` from `get`. The request is a two-argument case and a decision on the excess-argument case.

**Rule the bug broke:** a lambda's target type is the type its context expects. Its axes are the context kind (assign, call, return) and the nesting of the lambda in that context (direct, parenthesized, in a conditional branch).
- Every test sits at a nesting depth of one, and the combinations are untested. Those cases fail, and they are filed under Item 8.

## Item 3a: level, placement, and the environment
- **None.** The tests are in-process, sit beside the existing test, and use the file's `FN` and `APPLY`.
- Only the conditional test builds its own boolean `Variable`.

## Item 4: names by content, not by position
- **None.** Every test name states its content.

## Item 5: the failure report
- **None.** Every assertion is `assertEquals(FN, …)`, which prints both operands. No boolean assertions and no parameterized ids.

## Item 6: what the writer says it verified
- The writer states a red run for each test on the commit before it. I did not run the suite, and the commits carry no run output, so this is unverified.
- Reading the code agrees for each test, since the base returns null there.
- The Item 2 and Item 3 findings show the tests can pass on wrong code.

## Item 7: siblings of the change
- `TargetTypes.of` has no callers in the repository. `git grep` finds only the tests and the README.
- **No sibling findings.** The same-defect siblings in the new branches are filed once, under Item 8.

## Item 8: cases added at one site
`TargetTypes.of` is the only member that reached step 3. It was changed in four commits, and each added one context shape: call, return, parentheses, conditional. The other members changed in the range are test members, which are not collected.

**Property:** the target type of an expression is the type its nearest enclosing context expects, seen through the wrappers that pass it on (parentheses and conditional branches).

The code was read for each input, not run.

| Input | Answer the property gives | What the code returns |
| --- | --- | --- |
| `apply((s -> s))`, parentheses under a call | the parameter type | **null**: the parent is `Parens`, and `parens.parent()` is a `Call`, which the check at `:25` rejects |
| `return (s -> s);` | the return type | **null**, for the same reason |
| `f = ((s -> s));`, parentheses nested twice | the variable type | **null**: the outer `Parens` has parent `Parens`, not `Assign` |
| `f = flag ? (s -> s) : t;`, parentheses inside a branch | the variable type | **null** |
| `apply(flag ? s -> s : s -> t)` or `return flag ? … : …;` | the parameter or return type | **null**: the conditional's parent is not an `Assign` |

**Finding (substantive).** Each new branch hard-codes one parent shape, so the wrappers do not compose. #14 and #15 therefore remain true for the sibling contexts of #11 and #12.
- **Commits whose cases the failing inputs bypass:** `4607b57` and `7b767d6` only recognise a wrapper under `Assign`, and `02a3550` and `b6aa0fe` only recognise the direct child.
- **Request:** a fix of the recurring class (`root-cause-fix`, *Earlier fixes*), such as one step that walks up through `Parens` and `Conditional` (outside its condition) to the first real context and then applies the assign, call or return rule. Adding more `instanceof` cases is not a remedy.
- **Tests owed:** a parenthesized and a conditional lambda in each of the three contexts, double parentheses, and the condition-operand negative control.
- **If declined:** the defect the issue describes ("a lambda … finds no such type") still occurs for `apply((s -> s))`, `return flag ? a : b`, and similar forms.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Call and return tests use identical parameter and return types, so they cannot tell the branches apart | Substantive | `TargetTypesTest.java:16-17` | 2 |
| The condition-operand guard, parentheses outside an assignment, and a second or excess argument are untested | Substantive | `TargetTypes.java:19-28` | 3 |
| The wrappers (`Parens`, `Conditional`) are matched only under `Assign`, so `apply((s -> s))`, `return (s -> s)`, `((s -> s))` and a conditional under a call or return still give null | Substantive | `TargetTypes.java:25-30` | 8 |
