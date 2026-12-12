# Final review of `3d482ce..7b767d6`

## 1. Comments consistent with the code and with each other

The drift check flagged the unchanged `of(Node)` Javadoc. It promises the type expected by the context, or `null` when the context supplies none. HEAD diverges from that contract on the inputs filed in Item 8. The diff adds no doc or inline comments, and the new test names introduce no coinages. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:13)

## 2. Claimed cases covered

| Issue and commit claim | Test |
| --- | --- |
| #11 / `02a3550` — a lambda passed as a call argument gets the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 / `b6aa0fe` — a returned lambda gets the method’s return type | `returnedLambdaGetsTheReturnType` |
| #14 / `4607b57` — a parenthesized lambda on the right side of an assignment gets the variable type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 / `7b767d6` — both branches of a conditional on the right side of an assignment get the variable type | `lambdaInAConditionalBranchGetsTheVariableType`, with one assertion per branch |

Each quoted example has a corresponding test. The fixture’s ability to distinguish type sources is covered in Item 8. No PR title, description, or PR merge base was supplied. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:27)

## 3. Boundaries, partitions, and the negative control

The rule depends on the enclosing source of the type, the expression’s role within its parent, the depth and order of enclosing expressions, and the argument’s position in the method signature. The existing `lambdaAssignedToAVariableGetsTheVariableType` test covers direct assignment on the base. The missing cases and controls for `of(Node)` are filed together in Item 8. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:20)

## 3a. Level, placement, and the environment

None. The new JUnit tests exercise the public lookup in memory with real model nodes, alongside the existing assignment test.

## 4. Names by content, not by position

None. The test names identify the expression context and the expected type source.

## 5. The failure report

**Substantive.** The `assertEquals` calls print expected and actual types, but the conditional test makes two independent lookups under one test name. A failure for `whenTrue` prevents the `whenFalse` lookup, and the method name identifies neither branch. Give the true and false branches separate named tests or named parameterized cases so both failures can appear in one run. See `test-authoring` §7, *Related cases*. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reports that each new test failed on the commit immediately before it was added and passed on HEAD. Those are the writer’s results. This review used static inspection.

## 7. Siblings of the change

`git grep` found six `TargetTypes.of` calls, all in `TargetTypesTest`: the direct assignment, call argument, return, parenthesized assignment, and two conditional branch lookups. Each queries a shape HEAD handles. The parent and type accessors used by the change have no other production callers. Semantic search and the README check found no separate lookup implementation or text that documents assignment-only behavior. The remaining expression paths reach the same member and are filed in Item 8. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:20)

## 8. Cases added at one site

**Substantive.** `comment-drift.py --history` identified `TargetTypes.of(Node)` as the only production member changed in all four commits. A lambda gets its target type from the enclosing assignment, call parameter, or method return. Parentheses and conditional value branches carry that type inward through any nesting.

Two inputs traced through HEAD still return `null`:

| Input | Expected | What HEAD does |
| --- | --- | --- |
| `f = ((s -> s))` | The declared type of `f` | The lambda’s immediate parentheses are inside another `Parens`. The assignment-only check from `4607b57` stops there. |
| `apply(flag ? s -> s : s -> s + "!")` | The parameter type of `apply` for both lambdas | Each lambda is directly inside the conditional. The assignment-only check from `7b767d6` fails, and the call lookup from `02a3550` never sees the enclosing `Call`. |

Resolve the target type one parent-child relationship at a time in `TargetTypes.of`. Propagate it through parentheses and conditional value branches, and use the assignment target, corresponding parameter, or method return type where the context supplies one. Keep the four original examples and add the two above, a parenthesized argument, a conditional return, and a mixed chain such as `return (flag ? (s -> s) : s -> s)`. Add base-green controls for a lambda with no enclosing target and a lambda in the condition position of an assigned conditional. Both should yield `null` in this model.

The call lookup also needs to handle a missing parameter. `Call` accepts a lambda argument against an empty parameter list, and HEAD throws `IndexOutOfBoundsException` where the base returned `null`. Check that case and an extra argument after a nonempty parameter list separately. For valid calls, test the first and last parameters of a two-argument call with distinct types and a distinct return type. Give the return test a signature whose return type differs from its parameter type. The shared `FN` fixture currently lets the wrong type source pass, and the one-argument case lets an implementation that always selects the first parameter pass. See `test-authoring` §4. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:19) · [Nodes.java](src/main/java/polykit/Nodes.java:49) · [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:17)

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The first conditional assertion can mask the other branch’s failure | Substantive | `TargetTypesTest.java:48` | 5 |
| Target lookup stops at nested contexts and throws when a call argument has no parameter | Substantive | `TargetTypes.java:19`, `:25`, `:28` | 8 |

The supplied skill directory lacked `javadoc-authoring`, so I checked the unchanged Javadoc directly against the implementation.
