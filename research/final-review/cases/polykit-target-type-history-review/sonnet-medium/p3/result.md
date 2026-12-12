# Final review of `3d482ce..HEAD`

I read the form, the diff, the drift output and `--history`. I did not build the project or run any test. For the English wording rules I used the section references the skill gives. I did not open `english-developer-style` or the `test-authoring` references for JUnit, because every finding below rests on the rules in the final-review and `test-authoring` text I read. A first review: no previous report exists. The task statement was handed over.

## Item 1: comments consistent with the code and with each other

Drift output: `TargetTypes.of(Node) @14: code-changed, comment-unchanged`. Test members are `code-changed, no-comment` because the test file gained methods, so there is nothing to re-read there.

**Finding (substantive), `TargetTypes.java:14`.** The doc comment reads "Returns the type the context of {@code expr} expects, or null where the context gives no type."

- It overclaims after this change. A lambda in a conditional whose parent is a call or a return has a context that gives a type (`apply(flag ? a : b)`). So does a lambda in parentheses inside a call or a return. `of` returns null for both (see Item 8).
- The comment says null only where the context gives no type, so a reader will not expect that null.
- Request: state what is handled. For example, "Returns the parameter type, return type or variable type that the context of {@code expr} expects, looking through one pair of parentheses or one conditional branch directly under an assignment, or null otherwise." Alternatively, fix `of` as Item 8 requests and keep the comment.

**Finding (substantive), `TargetTypes.java:25`.** `cond.condition() != expr` has no comment. A reader will find this guard arbitrary. The comment must answer why the condition operand gets no target type.

There is no narrated change (`now`, `no longer`) and no coined term. `README.md:3` says `TargetTypes.of` returns the type "for an expression". That is the same overclaim and is fixed by the same request.

## Item 2: claimed cases covered

| Claim (issue / commit message) | Test |
| --- | --- |
| #11 `apply(s -> s)` checked against the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 `return s -> s;` checked against the return type | `returnedLambdaGetsTheReturnType` |
| #14 `f = (s -> s);` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 `f = flag ? s -> s : s -> s + "!";`, both branches | `lambdaInAConditionalBranchGetsTheVariableType`, which asserts both branches |

Every claimed case has a named test. I found no commands to run and no unclaimed hunks. The change is 12 lines of code and 30 lines of tests, all claimed.

**Finding (substantive), `TargetTypesTest.java:11-12`, `:27`, `:34`.** `APPLY` is `new Method("apply", List.of(FN), FN)`, so its parameter type and its return type are both `FN`.

- `lambdaPassedAsAnArgumentGetsTheParameterType` passes if the Call branch returns `returnType()` instead of `paramTypes()`.
- `returnedLambdaGetsTheReturnType` passes if the Return branch returns a parameter type.
- Neither test can tell the two apart, so the claim that #11 is checked against the parameter type is not established.
- Request: give the test method distinct types, for example `new Method("apply", List.of(PARAM), RET)`. Both tests then fail when the branches are swapped.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke is: the target type of a lambda is the type the nearest enclosing context expects, looking through parentheses and conditional branches. The axes are the context kind (assignment, argument, return) and the wrapper (none, parentheses, conditional branch).

The test set covers only the diagonal: each wrapper under assignment, and the argument and return contexts bare. Missing cases:

- **Argument position (substantive).** A call with two parameters of different types and the lambda as the second argument. This tests `indexOf`. It would also expose swapping parameter types.
- **Negative control for the conditional (substantive).** The condition operand of a conditional gets null. This is the only test of the `cond.condition() != expr` guard; deleting the guard leaves every test green.
- **Negative controls for the null path (substantive).** A parenthesized lambda whose parent is not an assignment, and a conditional branch whose conditional is not in an assignment. Both are owed as controls. No test reaches `return null` after the change.
- **Combinations.** These belong to Item 8, which takes `of` over: parentheses or a conditional inside a call or return, nested parentheses, and a conditional inside parentheses.

The Return branch has a possible failure on a returned expression with a lambda from another method. That is untestable in this model, so I list nothing for it.

There is no persisted state, setting or limit, and no mechanism replaced.

## Item 3a: level, placement, and the environment

None. The tests are small and in-process, in the existing `TargetTypesTest`, sharing its fixture (`FN`, `APPLY`). There is no environment prerequisite.

## Item 4: names by content, not by position

None. The test names are by content. No ordinal appears in any added comment or name.

## Item 5: the failure report

None blocking. `assertEquals(FN, ...)` prints the operands, and there are no booleans and no messages.

**Finding (taste), `TargetTypesTest.java:52-53`.** The conditional test makes two assertions in one method, so a failure on `whenTrue` hides the state of `whenFalse`. Two methods or `assertAll` would report both. Declining it leaves nothing wrong.

## Item 6: what the writer says it verified

The writer reports that each new test fails on the commit before the one that adds it. The commit messages carry no red-run output and no mutation verdict. I did not run anything.

By reading, each new test returns null on the preceding commit (the new branch is absent), so the claim is plausible. The tests for #11 and #12 would also pass under the wrong-type mutation described in Item 2, so a red run would not show they can fail for that reason. No mutation verdict is stated.

## Item 7: siblings of the change

- `git grep` finds no caller of `TargetTypes.of` outside its tests, so the helper has no other call sites.
- The set of context kinds has siblings in `Nodes`: `Binary` and `Lambda` are not handled and need none.
- The README sentence at `README.md:3` is a text that states the old behaviour. It is covered by the Item 1 request.

## Item 8: cases added at one site

`--history` lists `of` with four commits: `02a3550`, `b6aa0fe`, `4607b57`, `7b767d6`. Each added one early-return branch. The subjects name an input and the decision (`Find the target type of a returned lambda`, `Keep the target type of a parenthesized lambda`).

- **Property.** The target type of an expression is the type expected by the nearest enclosing context, looking through parentheses and conditional branches.
- **Inputs the list does not name.** I traced both by reading the code.
  - **Nested wrapper.** `f = ((s -> s));`. The lambda's parent is an inner `Parens`, whose parent is an outer `Parens`, not an `Assign`. The Parens branch fails and `of` returns null. A single pair of parentheses is a listed case, and the nested one gets a different answer.
  - **Wrapper in another context.** `apply(flag ? s -> s : t)`, `return flag ? a : b;`, `apply((s -> s))` and `return (s -> s);`.
    - The Conditional and Parens branches both require the grandparent to be an `Assign`.
    - Every one of these returns null, although the call and return contexts give a type.
- **Commits bypassed.** `4607b57` (Parens) and `7b767d6` (Conditional) ask for the wrapper only under an assignment. `02a3550` and `b6aa0fe` handle the call and return contexts only for a bare lambda.

**Finding (substantive), `TargetTypes.java:15-31`.** The list of cases fails on the inputs beside it, which are the ones above. Declining it leaves #14 and #15 fixed only for the exact shapes in the tests. `return (s -> s);` and `((s -> s))` are the same defect in a different position.

- **Request.** Compute the property in one place. For example, climb through `Parens` and through a `Conditional` where the node is a branch, then switch on the context that remains (assign value, call argument, return). The earlier commits' cases fold into that.
- **Tests owed for the fix.** These take over the Item 3 combinations:
  - parentheses in a call argument and in a return;
  - a conditional in a call argument and in a return;
  - nested parentheses;
  - a conditional in parentheses and parentheses in a conditional branch.
- Adding further branches to `of` is not a remedy.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Branches for parentheses and conditionals work only under an assignment, so `return (s -> s)`, `apply(flag ? a : b)` and `((s -> s))` still return null | Substantive | `TargetTypes.java:15-31` | 8 |
| The doc comment says null only where the context gives no type, but `of` returns null for a wrapped lambda in a call or a return | Substantive | `TargetTypes.java:14` | 1 |
| `cond.condition() != expr` has no comment saying why | Substantive | `TargetTypes.java:25` | 1 |
| `APPLY` has the same parameter and return type, so the call and return tests do not tell the two apart | Substantive | `TargetTypesTest.java:11-12`, `:27`, `:34` | 2 |
| No test for the second argument, the conditional's condition, or the null-returning parentheses and conditional | Substantive | `TargetTypesTest.java` | 3 |
| No red run or mutation verdict is stated | Substantive | commit messages | 6 |
| Two assertions in one method (`whenTrue`, `whenFalse`) | Taste | `TargetTypesTest.java:52-53` | 5 |

The drift script ran from the repository without error. I did not run the tests, so the red-run claim is checked by reading only.
