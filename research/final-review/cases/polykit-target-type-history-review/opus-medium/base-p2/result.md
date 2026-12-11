# Final review of `3d482ce..HEAD` (#11, #12, #14, #15)

The four reported inputs are fixed, but two of the four fixes are narrower than the issue asks. A parenthesized lambda gets its type only inside an assignment, and so does a lambda in a conditional. The call-argument and return tests also can't tell which type the code picked.

Inputs: the diff of four commits, the task statement, the four commit messages, and the output of `comment-drift.py 3d482ce HEAD`. There is no pull request description, no class comment on the tests, and no previous report. The drift script tagged `TargetTypes.of(Node) @14` as `code-changed, comment-unchanged`, and the five test methods as `code-changed, no-comment`. I loaded `test-authoring` and `english-developer-style`. No `javadoc-authoring` copy was provided, so I didn't run its checklist. The change adds and edits no doc comment, so that checklist had nothing to run on.

The rule the bug broke (Java Language Specification §15.27.3, §15.8.5, §15.25.3): a lambda takes its target type from an assignment, a call argument, or a return. A parenthesized expression or a conditional branch passes the type of the context around it down to the lambda. The rule has two axes:
- **Context:** assignment, call argument (with its position), or return.
- **Wrapper:** none, parentheses, a conditional branch, or a nesting of these.

## Item 1: comments consistent with the code and with each other

None. I re-read the one `code-changed, comment-unchanged` member, `TargetTypes.of` (`TargetTypes.java:13`): "Returns the type the context of `expr` expects, or null where the context gives no type." It still describes the new branches, except in the two cases filed elsewhere:
- **(a)** A call with more arguments than parameters now throws instead of returning null (item 3).
- **(b)** A context that does give a type still returns null when the lambda sits inside a wrapper that isn't directly in an assignment (item 2).

No comment narrates the change. The added code has no inline comments, and none of the added expressions needs one. The change coins no terms: the test names use "parameter type", "return type", "variable type" and "branch", which are the code's own words (`paramTypes`, `returnType`, `Variable.type`, `whenTrue`/`whenFalse`).

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| Lambda assigned to a variable (base behavior) | `README.md:3`, existing | `lambdaAssignedToAVariableGetsTheVariableType` |
| Lambda passed as a call argument gets the parameter type | #11, `02a3550` | `lambdaPassedAsAnArgumentGetsTheParameterType`, but the body can't show it is the parameter type (finding 2a) |
| Returned lambda gets the return type | #12, `b6aa0fe` | `returnedLambdaGetsTheReturnType`, same weakness (finding 2a) |
| Parenthesized lambda | #14 (the task says "a parenthesized lambda" with no qualifier) | Only inside an assignment: `parenthesizedLambdaInAnAssignmentGetsTheVariableType`. As a call argument or a return value it still returns null (finding 2b) |
| Lambda in a conditional, both branches | #15 | Only inside an assignment: `lambdaInAConditionalBranchGetsTheVariableType`. As a call argument or a return value it still returns null (finding 2b) |

**Finding 2a (substantive), `TargetTypesTest.java:17`, `:27`, `:34`.** `APPLY` is `new Method("apply", List.of(FN), FN)`, so its only parameter type, its return type and the variable type are all `FN`.
- The Call branch passes `lambdaPassedAsAnArgumentGetsTheParameterType` if it is rewritten to `return call.method().returnType()` or to `paramTypes().get(0)`.
- The Return branch passes `returnedLambdaGetsTheReturnType` if it is rewritten to `paramTypes().get(0)`.

Each test name promises a type that the body can't tell apart from the others.

Request:
- Give the method distinct types for its parameters and its return.
- Put the lambda at a second argument position, for example `new Method("m", List.of(STRING, FN), RESULT)` with the lambda as the second argument, and expect `FN`.
- In the return test, expect the return type where it differs from every parameter type.

**Finding 2b (substantive), `TargetTypes.java:25` and `:28`.** The Parens and Conditional branches give a type only when their own parent is an `Assign`. These inputs still return null on HEAD, exactly as on the base commit:
- `apply((s -> s))`
- `return (s -> s);`
- `apply(flag ? s -> s : s -> s)`
- `return flag ? s -> s : s -> s;`
- `f = ((s -> s));`
- `f = flag ? (s -> s) : s -> s;`
- `f = (flag ? s -> s : s -> s);`

The task asks for parenthesized lambdas and lambdas in conditionals in general. The commit messages narrow this to the assignment example, and no sentence names the rest as left open.

Request: in both branches, take the type of the wrapper's own context by calling `of(parens)` and `of(cond)` (keeping the guard on the condition). Add tests for:
- parentheses around a call argument;
- a conditional in a return;
- nested parentheses;
- parentheses inside a conditional branch.

The change adds no command for anyone to run, and it has no hunks outside its claims.

## Item 3: boundaries, partitions, and the negative control

**Finding 3a (substantive), `TargetTypesTest.java`: there is no negative control.** No test anywhere asserts the null result. The change adds the guard `cond.condition() != expr` (`TargetTypes.java:28`), and deleting it keeps every test green: a lambda as the condition would then get `FN`. Nothing checks either that a lambda with no typing context, such as a root or an operand of a `Binary`, gets null.

Request:
- a test that `TargetTypes.of(condition)` is null where the condition sits in a conditional assigned to `FN`;
- a test that a lambda inside a `Binary` gets null.

**Finding 3b (substantive), `TargetTypes.java:20`: a defect the change caused.** `Call` accepts any number of arguments (`Nodes.java:49`). For a lambda at a position the method has no parameter for, for example `new Call(new Method("m", List.of(), FN), List.of(lambda))`:
- The base commit returned null.
- HEAD throws `IndexOutOfBoundsException` from `paramTypes().get(...)`.

This contradicts the contract "or null where the context gives no type".

Request:
- Return null when the index is at or past `paramTypes().size()`.
- Add a test with more arguments than parameters.

The axes the rule owes are listed under finding 2b (wrapper × context) and finding 2a (argument position and distinct types). The change replaces no mechanism, changes no limit, and reads no state an earlier version left behind.

## Item 3a: level, placement, and the environment

None. All the tests are in-process unit tests in the existing `TargetTypesTest`, and they share its `FN`/`APPLY` fixture. They need no service and no optional setting.

## Item 4: names by content, not by position

None. The test names describe the context, the branches are named `whenTrue`/`whenFalse`, and no message or comment uses an ordinal.

## Item 5: the failure report

None at the substantive level. Every assertion is an `assertEquals` on `Type` records, which prints both operands, and no assertion has a redundant message.

Taste: `lambdaInAConditionalBranchGetsTheVariableType` (`:52-53`) has two assertions in a row, so a failure on `whenTrue` hides whether `whenFalse` also fails. Wrapping them in `assertAll` would report both.

## Item 6: what the writer says it verified

The writer states a red run on the commit before each test's commit. Reading the code agrees: each base-of-commit version of `of` has no branch for that parent kind, so it returns null against the expected `FN`. I didn't run the suite.

The red runs show that each branch exists, not that it picks the right type. That gap is finding 2a, and no mutation verdict was given.

## Item 7: siblings of the change

`git grep` finds no other caller of `TargetTypes.of` outside its tests, and no other reader of `Method.paramTypes` or `returnType`. The siblings of the #14 and #15 fixes are the wrapper-in-call, wrapper-in-return, and nested-wrapper paths. The task asks for them, so they are filed as finding 2b rather than here.

`Nodes` has no other construct that passes a target type through (`Binary` operands don't take one). The README names only `TargetTypes.of` and `Printer` and needs no update.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Call and Return tests can't tell the parameter type, the return type and position 0 apart | Substantive | `TargetTypesTest.java:17`, `:27`, `:34` | 2 |
| Parens and Conditional pass the type only when directly inside an `Assign`; in calls, returns and nested wrappers they still return null | Substantive | `TargetTypes.java:25`, `:28` | 2 |
| No negative control; deleting the `cond.condition() != expr` guard stays green | Substantive | `TargetTypesTest.java` | 3 |
| A call with more arguments than parameters now throws `IndexOutOfBoundsException` instead of returning null | Substantive | `TargetTypes.java:20` | 3 |
| Two assertions in a row in the conditional test; `assertAll` would report both | Taste | `TargetTypesTest.java:52` | 5 |

The `javadoc-authoring` checklist wasn't run, because no copy was provided and the change adds or edits no doc comment.
