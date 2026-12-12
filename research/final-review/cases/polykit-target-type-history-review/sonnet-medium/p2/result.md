# Final review of `3d482ce..HEAD` (4 commits, `TargetTypes.java` and `TargetTypesTest.java`)

I loaded `final-review`, and read `test-authoring` §4 and the `english-developer-style` headings. I ran `comment-drift.py` (plain and `--history`). I did not build the project or run any tests. The task statement is the issue quoted in the request, and I have no pull request title or description. The writer's claim ("each new test fails on the commit before the one that adds it") is the only handed-over check. I answer it under item 6.

## Item 1: comments consistent with the code and with each other

Drift tags:
- `TargetTypes.of(Node) @14`: `code-changed, comment-unchanged`.
- Five test methods: `code-changed, no-comment`.

**Substantive.** The comment on `of` (`TargetTypes.java:13`) says it returns null "where the context gives no type". That sentence is false for inputs the change was meant to cover. A lambda inside a parenthesized call argument has a context that gives a type, and the method returns null. Item 8 lists the inputs. The request is to fix the code there, after which the comment is true again. Failing that, the comment must state which wrappers it looks through.

- The class comment is still true.
- No comment narrates the change.
- There are no added inline comments.
- The change introduces no terms, so there are no coinages.
- No added sentence needs unpacking.
- The added `Conditional` guard `cond.condition() != expr` has no comment. I treat it as readable from the type, so it is not a finding.

## Item 2: claimed cases covered

| Claim | Test | Result |
| --- | --- | --- |
| #11 a lambda passed as a call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` | Covered, but see item 3 |
| #12 a returned lambda | `returnedLambdaGetsTheReturnType` | Covered, but see item 3 |
| #14 a parenthesized lambda (`f = (s -> s);`) | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` | Covered |
| #15 a lambda in a conditional, both branches (`f = flag ? s -> s : s -> s + "!";`) | `lambdaInAConditionalBranchGetsTheVariableType` | Covered; asserts both branches |

- The commit messages claim nothing beyond the issues.
- No hunk goes beyond the claims. The diff is 12 lines of code and the 30 lines of tests that go with them.
- The task statement gives no design reason, and there are no commands to list.

## Item 3: boundaries, partitions, and the negative control

**Substantive: the `Call` and `Return` tests cannot tell the two types apart.**
- `APPLY` is `new Method("apply", List.of(FN), FN)` (`TargetTypesTest.java:19`). Its parameter type and return type are the same `FN`.
- The `Return` branch could read `paramTypes().get(0)`, and the `Call` branch could read `returnType()`. Both tests would stay green.
- The request is a method whose parameter type differs from its return type, for example `new Method("apply", List.of(FN), new Type("Runnable"))`, with each test asserting the type it is supposed to find.
- The Item 6 mutation check below rests on this.

**Substantive: no `Call` test uses an argument other than the first.**
- The code uses `call.args().indexOf(expr)`.
- A mutation to `get(0)` passes the existing test.
- The request is a two-parameter method (`FN`, `Type("int")`) with the lambda as the second argument, expecting `FN`.
- Missing case 1: the lambda is the second argument, so the lookup has to use the position.
- Missing case 2: the lambda is the first argument and the second parameter has a different type.

**Substantive: no negative control for the guards the change added.**
- The `Conditional` guard `cond.condition() != expr`: nothing checks that an expression in the condition position gets null (or gets no assignment's type). Removing the guard keeps every test green. The request is a test that puts a lambda or other expression in the condition slot.
- The `Assign` branch guard `assign.value() == expr` is likewise untested. It cannot fire in this model because the target is a `Variable`.
- There is no null case at all, such as a lambda with no context. The request is one test where `of` returns null.

**Item 3a: placement.** The new tests are in the existing class and share its fixture, and the behavior is in-process, so none of this applies.

## Item 4: names by content, not by position

None. The test names state their content (`parenthesizedLambdaInAnAssignmentGetsTheVariableType` and so on). I found no ordinals.

## Item 5: the failure report

None. `assertEquals(FN, …)` prints both operands. No boolean assertions, no messages repeating the test name, and no parameterized ids.

The conditional test has two asserts in one method, and the second operand shows which one fails. That is acceptable.

## Item 6: what the writer says it verified

- The writer states red runs on each parent commit, but no run output is attached, and I did not run anything.
- By reading the code, each new test would return null (not `FN`) before its commit, so each can fail.
- A mutation of the `Call` or `Return` branch to the other type would not fail the tests. Item 3 has the details.

## Item 7: siblings of the change

- Callers of `TargetTypes.of`: no callers outside the tests (`git grep` finds six uses, all in `TargetTypesTest`). The README mentions `TargetTypes.of` and still says what it does, so it is not stale.
- Model nodes the change did not reach: `Binary` and `Lambda` cannot wrap a lambda in the model, so they are not siblings.
- An argument position beyond `paramTypes().size()` (a varargs-style call) throws `IndexOutOfBoundsException` from `get(...)`. `Method` has no varargs flag, so the model cannot express it. I note it and make no request.

The wrapper siblings that do exist are under item 8.

## Item 8: cases added at one site

- Member: `TargetTypes.of(Node)`. `--history` lists it with 4 commits (02a3550, b6aa0fe, 4607b57, 7b767d6). Each added one more `parent instanceof …` branch.
- **Property:** the type the context expects for an expression, looking through whatever wrappers sit between the expression and the context that gives the type (parentheses, conditional branches).
- The branches nest differently. `Parens` looks through only to `Assign`. `Conditional` looks through only to `Assign`. `Call` and `Return` handle only a direct child.

Two inputs the list does not name (both read from the code, not run):

1. `apply((s -> s))`. The lambda's parent is `Parens`, whose parent is `Call`. No branch matches, so the result is null. The property says `FN`.
2. `return flag ? s -> s : s -> s + "!";`. The lambda's parent is `Conditional`, whose parent is `Return`. The guard needs `Assign`, so the result is null. The property says the return type.

A third, `f = (flag ? a : b)` or `f = flag ? (s -> s) : t`, nests the two wrappers and also gets null.

**Substantive.** The issue title lists four contexts, and the change adds each as its own branch. The next shape nobody listed (parentheses in a call, a conditional in a return, parentheses inside a conditional) still gets null.

The request is to compute the property in one place, as one step that skips `Parens` and the branch positions of a `Conditional` and then looks at the enclosing context. Folding in the four earlier commits' cases lets those four branches shrink. Adding the two inputs above as further `if` branches is not a remedy. The test owed for the fix: the inputs above, one per wrapper, each once for `Assign`, `Call`, and `Return` contexts. Part of the missing control from item 3 is owed here too, and is filed once at this item.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `of` returns null for `apply((s -> s))` and `return flag ? s -> s : s -> s;`, so its "null where the context gives no type" is false; the cases are listed branch by branch | Substantive | `TargetTypes.java:19-30` (comment at `:13`) | 8, and 1 |
| `APPLY` has the same type for its parameter and its return, so the `Call` and `Return` tests pass with the two swapped | Substantive | `TargetTypesTest.java:19, 27, 34` | 3 |
| No `Call` test puts the lambda in a later argument, so `get(0)` passes | Substantive | `TargetTypesTest.java:27` | 3 |
| No negative control: the condition position of a `Conditional` and a lambda with no context are untested | Substantive | `TargetTypesTest.java:48` | 3 |

Every check the form asks for was done, except that I did not run the red-run check item 6 mentions, since the review forbids running the tests.
