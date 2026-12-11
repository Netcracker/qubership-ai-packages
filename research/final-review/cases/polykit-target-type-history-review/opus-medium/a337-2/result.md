# Final review of `3d482ce..HEAD` (four commits: #11, #12, #14, #15)

I loaded `test-authoring`, `root-cause-fix` and `english-developer-style`. `javadoc-authoring` is not installed, so item 1 checks only what the form's own text asks. No previous report exists. No pull request title, description or merge base was handed over. I ran the drift script both ways: `TargetTypes.of(Node)` is tagged `code-changed, comment-unchanged`, and `--history` lists it with 4 commits.

## Item 1: comments consistent with the code and with each other

none. The only drifted comment, on `TargetTypes.of` ("Returns the type the context of `expr` expects, or null where the context gives no type"), still describes the body. The class comment and `README.md:3` are also still true. The change adds no comments, so nothing narrates the change and there is no coined term. The restriction to `Assign` in the `Parens` and `Conditional` branches has no comment, but it is a defect rather than a missing comment (item 8).

## Item 2: claimed cases covered

| Claimed case (source) | Test |
| --- | --- |
| #11 `apply(s -> s)`: gets the parameter type (task, 02a3550) | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 `return s -> s;`: gets the return type (task, b6aa0fe) | `returnedLambdaGetsTheReturnType` |
| #14 `f = (s -> s);` (task, 4607b57) | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 `f = flag ? s -> s : s -> s + "!";`, both branches (task, 7b767d6) | `lambdaInAConditionalBranchGetsTheVariableType` (asserts `whenTrue` and `whenFalse`) |

The commit messages claim every hunk, and no hunk changes behavior beyond them. The task says "a parenthesized lambda" and "a lambda in a conditional" without limiting them to an assignment. The tree handles both only under an `Assign`. That wider reading is filed once, under item 8.

## Item 3: boundaries, partitions, and the negative control

**Substantive: the tests can't tell the parameter type, the return type and the argument position apart.** At `TargetTypesTest.java:16-17`, `APPLY` has a single parameter, and its parameter type and return type are the same type, `FN`.
- What passes anyway:
  - a `Call` branch that returns `paramTypes().get(0)` or `returnType()`;
  - a `Return` branch that returns `paramTypes().get(0)`.
- What goes wrong if declined: a mix-up of these lookups, or a lost argument index, ships with every test green.
- Request: a method with two parameters of different types and a third, distinct return type. Pass the lambda at index 1 and assert the second parameter type. Assert that type in the `Return` test as well.

**Substantive: an extra call argument throws instead of returning null.** `TargetTypes.java:20` runs `paramTypes().get(call.args().indexOf(expr))`.
- Input: `new Call(APPLY, List.of(other, lambda))` with a one-parameter `APPLY`.
- Before the change, `of(lambda)` returned null. Now it throws `IndexOutOfBoundsException`, although the doc comment promises null "where the context gives no type". This is a defect the change caused (`test-authoring` §4).
- Request: return null when the index is outside `paramTypes()`, with a test that uses that input.

The missing controls (the condition of a conditional, the target of an assignment) and the inputs through wrappers belong to the property that item 8 takes over, and are filed there.

## Item 3a: level, placement, and the environment

none. All four tests are small, in-process tests that call `TargetTypes.of` directly. They sit in the existing `TargetTypesTest`, beside the assignment test, and reuse its `FN` and `APPLY`.

## Item 4: names by content, not by position

none. The test names and locals (`whenTrue`, `whenFalse`) name content, not positions.

## Item 5: the failure report

**Taste:** `TargetTypesTest.java:52-53` makes two separate `assertEquals` calls, on two different nodes. If the `whenTrue` check fails, the `whenFalse` result is never reported, and the failure doesn't say which branch it was. `assertAll` with a message per branch would report both (`test-authoring` §7, *Several assertions on one behavior report together*). Otherwise every assertion is an `assertEquals` that prints its operands.

## Item 6: what the writer says it verified

The writer reports that each new test is red on the commit before the one that adds it and green on HEAD. That is red-run evidence for the issues' own example inputs, and I did not run it. A red run can't show the type mix-up from item 3, because the fixtures use identical types. No mutation result is reported.

## Item 7: siblings of the change

none. `git grep` finds no caller of `TargetTypes.of` outside the tests, and no other code works out a context type. `Binary` operands correctly get no type. No document states the old behavior.

## Item 8: cases added at one site

**Substantive: `TargetTypes.of` (`TargetTypes.java:14-31`) handles each new context as one more special case, and misses the combinations.**
- **Pattern:** all four commits add an early-return case for one more kind of parent: `Call`, `Return`, `Parens`-under-`Assign` and `Conditional`-under-`Assign`.
- **Property:** a lambda gets the type its context expects. Parentheses and a conditional's branches pass through the context of the expression around them. An assignment, a call argument or a return gives the type itself (JLS §15.2, §15.27.3).
- **Inputs tried (by reading the code):**
  - `apply((s -> s))`: the `Parens` parent's own parent is a `Call`, not an `Assign`, so the result is null instead of the parameter type.
  - `return flag ? s -> s : t -> t;`: the `Conditional`'s parent is a `Return`, so the result is null instead of the return type.
  - `f = ((s -> s));` and `f = flag ? (s -> s) : g;`: the wrappers are nested one level deeper, so both return null instead of the variable type.
- **Commits whose cases these inputs bypass:** 4607b57 and 7b767d6 only look one level up and only for an `Assign`. 02a3550 and b6aa0fe are never reached through a wrapper.
- **Request:** fix the recurring class (`root-cause-fix` §8: `removes_cause`, never `adds_case`). Walk up through `Parens` and through a conditional's branches to the first real context, and look up the type for that context once. That replaces the two `parent()` checks that only match `Assign`.
- **Tests owed** (the existing four stay):
  - parentheses inside a call and inside a return;
  - nested parentheses;
  - a conditional inside a call and inside a return;
  - parentheses inside a conditional branch;
  - controls: the conditional's condition and an `Assign`'s target variable both return null.

No other member outside the tests is changed, so there are no other entries.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Parentheses and conditionals pass the type through only under an `Assign`, so wrapped lambdas in calls or returns and nested wrappers get null | Substantive | `TargetTypes.java:25,28` | 8 |
| The test fixtures can't tell the parameter type, the return type and the argument position apart | Substantive | `TargetTypesTest.java:16-17` | 3 |
| A call with more arguments than parameters now throws `IndexOutOfBoundsException` instead of returning null | Substantive | `TargetTypes.java:20` | 3 |
| The two branch assertions should report together | Taste | `TargetTypesTest.java:52-53` | 5 |

Not done: the pull request reading of item 2, because no title, description or merge base was handed over; and the `javadoc-authoring` checklist, because that skill is not installed.
