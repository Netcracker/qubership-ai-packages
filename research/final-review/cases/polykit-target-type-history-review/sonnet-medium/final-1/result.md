# Final review of `3d482ce..7b767d6`

The four examples in the commit messages work, but `TargetTypes.of` still returns null for the same lambda shapes outside an assignment (item 8). I read the code and did not build or run anything. No pull request title or description was handed over, and there is no previous report or review-round record.

## 1. Comments consistent with the code and with each other

The only member tagged `code-changed, comment-unchanged` is `TargetTypes.of(Node)`. Its doc comment (`TargetTypes.java:13`) promises null "where the context gives no type". That is false for the inputs in item 8, where the context gives a type, and for the extra argument in item 3, where the method throws. Both are filed there.

The change adds or edits no comments, and introduces no terms. The class comment and the `README.md` description still hold.

## 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| #11, `apply(s -> s)` | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, `return s -> s;` | `returnedLambdaGetsTheReturnType` |
| #14, `f = (s -> s);` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, `f = flag ? s -> s : s -> s + "!";` | `lambdaInAConditionalBranchGetsTheVariableType` |

The task statement says "a parenthesized lambda" and "a lambda in a conditional" without limiting them to assignments. The code and tests handle only assignments, which is filed under item 8. Every hunk is claimed by a commit message, and no commands are claimed.

## 3. Boundaries, partitions, and the negative control

**An extra call argument throws (substantive).** `TargetTypes.java:20`: with `new Call(APPLY, List.of(first, second))`, `of(second)` calls `paramTypes().get(1)` on a one-element list and throws `IndexOutOfBoundsException`. The model lets you build this call, and a checker would meet it in source with the wrong number of arguments. If declined, checking that source crashes instead of reporting no target type. Return null when the argument has no matching parameter, and add a test for it.

**The fixture cannot tell the types or positions apart (substantive).** `TargetTypesTest.java:17`: `APPLY` has one parameter, and its parameter type and return type are both `FN`. These wrong implementations would all pass:

- the call branch returns `method().returnType()`
- the return branch returns `method().paramTypes().get(0)`
- the call branch always uses `get(0)`

Use a method whose two parameter types and return type all differ, and pass the lambda as the second argument.

The missing null-result controls are filed under item 8.

## 3a. Level, placement, and the environment

None. The tests are small in-process tests beside the existing assignment test, and they need no optional setting or service.

## 4. Names by content, not by position

None. The new test and local names (`whenTrue`, `whenFalse`) describe their content.

## 5. The failure report

**The conditional test hides its second result (taste).** `TargetTypesTest.java:52-53`: if `whenTrue` fails, `whenFalse` is never checked, and both assertions would print the same kind of message. `assertAll` with a message naming each branch would report both.

The other assertions use `assertEquals` and print both values.

## 6. What the writer says it verified

You report that each new test fails on the commit before the one that adds it and passes on HEAD. Reading the code agrees: each test reaches a shape that had no branch before its commit. I did not run it. That red run does not show the tests would catch a wrong type or argument position (item 3).

## 7. Siblings of the change

None beyond item 8. `git grep` found no production caller of `TargetTypes.of`, no other code that computes a target type, and no text that describes the old behavior.

## 8. Cases added at one site

**`of` lists parent shapes one at a time (substantive).** `TargetTypes.java:14-31` changed in all four commits, each adding a branch for one more shape.

The property is: *a lambda's target type comes from the enclosing assignment, argument position, or return, and parentheses and conditional branches pass it through.* The two wrapper branches (lines 25 and 28) apply this only when the wrapper sits directly under an assignment.

| Input | Expected | Code returns (by reading) |
| --- | --- | --- |
| `apply((s -> s))` | parameter type | null |
| `return flag ? s -> s : s -> s;` | return type | null |
| `f = ((s -> s));` | type of `f` | null |
| `f = flag ? (s -> s) : g;` | type of `f` | null |

The expected values follow from the listed cases, since only the surrounding context or nesting depth differs. They also match my recollection of JLS §15.8.5 and §15.25, which I did not look up.

- **Commits these inputs get past:** `4607b57` (parentheses only under assignment) and `7b767d6` (conditional only under assignment), and for calls and returns, `02a3550` and `b6aa0fe` (direct parent only).
- **If declined:** valid lambdas get no target type, and #14 and #15 are only partly fixed.
- **Request:** fix this as a recurring class (`root-cause-fix`, *Earlier fixes*). Replace the two wrapper branches with a general computation instead of adding cases. Resolving the wrapper's own target type recursively is one way; the shape is your choice.
- **Tests owed:**
  - parentheses and conditionals under a call and under a return
  - nested wrappers in both orders
  - null for a lambda with no context, both bare and in parentheses
  - null for a lambda as a `Binary` operand
  - null for a lambda in the condition, including a parenthesized one

  No current test asserts null, so removing `cond.condition() != expr` would leave the tests green.

## Findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Wrapped lambdas get null outside a direct assignment; null controls are missing | Substantive | `TargetTypes.java:14-31` | 8 |
| An extra call argument throws instead of returning null | Substantive | `TargetTypes.java:20` | 3 |
| The fixture cannot detect a wrong type or argument position | Substantive | `TargetTypesTest.java:17` | 3 |
| The conditional test stops at the first failing branch | Taste | `TargetTypesTest.java:52-53` | 5 |

`javadoc-authoring` is not in the supplied skills directory, so its checklist was not applied; the change adds or edits no doc comments.
