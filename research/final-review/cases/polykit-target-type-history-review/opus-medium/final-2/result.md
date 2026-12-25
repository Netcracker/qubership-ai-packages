I've read the diff, the drift output and the skills, and here is the report.

# Final review: `3d482ce..HEAD` (4 commits)

I checked all inputs below by reading the code. No test was run.

## Item 1: comments consistent with the code and with each other

None filed here. The drift script tags one member with a doc comment, `TargetTypes.of(Node)` (`code-changed, comment-unchanged`). The change adds no comments and coins no terms. The comment promises "or null where the context gives no type". The code departs from that sentence in two places, and both are code defects, filed under items 3 and 8. The sentence itself should stay.

## Item 2: claimed cases covered

| Claimed case (task statement and commit messages) | Test in `TargetTypesTest` |
| --- | --- |
| #11, lambda passed as a call argument, `apply(s -> s)` | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, returned lambda, `return s -> s;` | `returnedLambdaGetsTheReturnType` |
| #14, parenthesized lambda, `f = (s -> s);` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, lambda in either branch, `f = flag ? s -> s : s -> s + "!";` | `lambdaInAConditionalBranchGetsTheVariableType` |

- **Coverage:** every quoted input has a test. The task states #14 and #15 without limiting them to assignments, and the code handles them only there. That gap is filed under item 8.
- **Commands:** the change documents none.
- **Unclaimed hunks:** none. Each commit's hunk is the one its message claims.
- **Pull request:** no title, description or merge base was handed over, so nothing was read against them.

## Item 3: boundaries, partitions, and the negative control

**3.1 Substantive: a call with more arguments than parameters now throws.** `src/main/java/polykit/TargetTypes.java:20`, `paramTypes().get(call.args().indexOf(expr))`.
- **Input:** `new Call(APPLY, List.of(first, second))`, where `APPLY` has one parameter. `TargetTypes.of(second)` calls `get(1)` on a one-element list and throws `IndexOutOfBoundsException`.
- **Why it is a regression:** the base returned null, which is what the doc comment promises where the context gives no type. `Call` accepts any number of arguments.
- **Request:** return null for an argument that has no matching parameter, and add a test with that surplus argument.
- **If declined:** checking a call with the wrong number of arguments crashes the checker.

**3.2 Substantive: the call and return tests cannot tell the right type from a wrong one.** `src/test/java/polykit/TargetTypesTest.java:27` and `:34`.
- **Cause:** both use `APPLY = new Method("apply", List.of(FN), FN)`, which has one parameter whose type equals the return type.
- **Wrong code that stays green:** the `Call` branch returning `returnType()`, the `Call` branch always using `get(0)`, or the `Return` branch returning `paramTypes().get(0)`.
- **Request:** use a method with two different parameter types and a third type as its return type. Assert the type for the lambda in the second position, and the return type for the returned lambda.
- **If declined:** the choice of parameter by position, which is the behavior #11 adds, has no test.

The missing controls for the wrapper branches are filed under item 8. The change touches no setting, limit, persisted state or replaced mechanism.

## Item 3a: level, placement, and the environment

None. The new tests call `TargetTypes.of` in process, sit beside the existing assignment test, reuse its `FN` and `APPLY` constants, and need no service or setting.

## Item 4: names by content, not by position

None. I checked the new test names, local variables and commit messages. They name the context or the branch.

## Item 5: the failure report

**5.1 Taste: one test holds two separate calls.** `TargetTypesTest.java:52-53`. If the `whenTrue` assertion fails, the `whenFalse` one never runs, and neither failure message says which branch lost its type (`test-authoring` §7, *Each case fails on its own*). `assertAll` with the messages `whenTrue` and `whenFalse`, or one test per branch, would report both by name.

All assertions are `assertEquals` in expected, actual order, so they print their operands.

## Item 6: what the writer says it verified

None. The writer states the red run: "Each new test fails on the commit before the one that adds it and passes on HEAD." Reading the code agrees: before each commit, `of` falls through to `return null` for that commit's input. I did not rerun it.

## Item 7: siblings of the change

None filed here. `git grep 'TargetTypes.of('` finds six call sites, all in `TargetTypesTest`, so no production caller is affected. No other member computes a target type. The README's sentence about `TargetTypes.of` does not describe the old behavior. The other paths that show the same symptom are inside `of` itself, under item 8.

## Item 8: cases added at one site

**8.1 Substantive: `TargetTypes.of` lists wrapper and context pairs instead of passing the target type through the wrapper.** `src/main/java/polykit/TargetTypes.java:25-30`. The history shows four commits on this member.

- **Pattern:** `4607b57` added "parentheses directly in an assignment" and `7b767d6` added "conditional directly in an assignment". Both add a case to the same decision. The `Call` and `Return` branches (`02a3550`, `b6aa0fe`) are not part of the pattern, because each names a context that supplies a type of its own.
- **Property:** an expression in parentheses, or in a branch of a conditional, has the target type of the expression that encloses it.
- **Inputs tried, by reading the code:**

| Input | Type the property gives | What `of` returns | Bypasses |
| --- | --- | --- | --- |
| `return (s -> s);` | the method's return type | null | `4607b57`, `b6aa0fe` |
| `apply(flag ? s -> s : s -> s)` | the parameter type | null | `7b767d6`, `02a3550` |
| `f = ((s -> s));` | the variable's type | null | `4607b57` |
| `f = flag ? (s -> s) : s -> s;`, parenthesized branch | the variable's type | null | `4607b57`, `7b767d6` |

- **Request:** fix it as a recurring class (`root-cause-fix` §8, *Earlier fixes*), so that the two assignment-only branches are replaced by a general computation of the property. Adding these four inputs as further branches is not a remedy. The writer picks the shape.
- **Tests owed with the fix:**
  - each wrapper in a context other than an assignment, and one nested wrapper, such as the inputs above;
  - a lambda as the condition of an assigned conditional, expecting null. The `cond.condition() != expr` check has no test today, so deleting it leaves the suite green;
  - an operand of an assigned `Binary`, expecting null, so that a fix that climbs through every parent fails.
- **If declined:** #14 and #15 stay open for returned lambdas, call arguments and nested wrappers. A null result there means those lambdas are not checked against the type their context expects.

No other member outside the tests has three or more changes.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Parentheses and conditionals pass the target type on only when directly inside an assignment | Substantive | `TargetTypes.java:25-30` | 8 |
| A call with more arguments than parameters throws `IndexOutOfBoundsException`, where the base returned null | Substantive | `TargetTypes.java:20` | 3 |
| The `APPLY` fixture cannot tell parameter position, parameter type and return type apart | Substantive | `TargetTypesTest.java:27`, `:34` | 3 |
| The first failing branch assertion hides the second, and neither names its branch | Taste | `TargetTypesTest.java:52-53` | 5 |

`javadoc-authoring` is not among the supplied skills, so I checked the one affected doc comment against this form's own text only.
