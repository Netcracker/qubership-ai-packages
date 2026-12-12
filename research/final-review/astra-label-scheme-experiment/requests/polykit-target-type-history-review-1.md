## 1. Comments consistent with the code and with each other

`TargetTypes.of` promises a type or `null` when the context supplies none. The `Call` branch instead throws `IndexOutOfBoundsException` for a lambda passed to a method with an empty parameter list. `Call` accepts that tree, and the base lookup returns `null`. Return `null` when an argument has no corresponding parameter so the documented fallback holds. The same Javadoc overstates which composed contexts work. See item 8 for that behavior. The diff adds no comments or terminology requiring an English style finding. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13) [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49)

## 2. Claimed cases covered

| Task and commit claim | Test in `TargetTypesTest` |
| --- | --- |
| #11, a direct call argument gets its parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, a directly returned lambda gets its method's return type | `returnedLambdaGetsTheReturnType` |
| #14, a parenthesized lambda in an assignment gets the variable's type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, both lambda branches of a conditional in an assignment get the variable's type | `lambdaInAConditionalBranchGetsTheVariableType` |

Each commit's example has a matching test. Item 8 covers the broader parenthesized and conditional contexts in the task. The diff adds no commands or unrelated behavior. The review inputs supplied no pull request title, description, or designated merge base. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27)

## 3. Boundaries, partitions, and the negative control

See item 8 for the rule, the uncovered context and argument partitions, and the missing negative controls. The existing `lambdaAssignedToAVariableGetsTheVariableType` covers the direct assignment path on the base. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20)

## 3a. Level, placement, and the environment

none. All four regressions call the public lookup on in-memory trees in the existing JUnit `TargetTypesTest` class and need no optional service or setting.

## 4. Names by content, not by position

none. The new test and local names identify the expression or branch by its role.

## 5. The failure report

At `TargetTypesTest.java:48`, `lambdaInAConditionalBranchGetsTheVariableType` queries two separate inputs under one name. If both branches lose their types, the assertion for `whenTrue` aborts the test before `whenFalse` is checked. Both failures have the same expected and actual values. Give the true and false branches separately named JUnit cases so one failure cannot hide the other, and retain `assertEquals(expected, actual)` (`test-authoring` §7, “Each case fails on its own, under a name of its own”). [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reports that each new test failed on the parent of the commit that added it and passed on `HEAD`. The report supplies no failure output. This review used source inspection and did not run the build or tests.

## 7. Siblings of the change

`git grep` found six calls to `TargetTypes.of`, all in `TargetTypesTest`. The five test methods cover the direct assignment and the four simple cases mapped in item 2. The only repository calls to the parent and type-selection accessors used by the change are in `TargetTypes.of`. The `Binary` node adopts its operands, but its operator provides no functional target type to forward. The README states the general lookup contract. The sibling paths that have a target type and lose it are filed in item 8. [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:113) [README.md](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/README.md:3)

## 8. Cases added at one site

`comment-drift.py --history` lists `TargetTypes.of(Node)` as the sole production member changed in at least three commits. Reading its four hunks shows that `02a3550` adds arguments, `b6aa0fe` adds returns, `4607b57` adds parentheses directly under assignment, and `7b767d6` adds conditional branches directly under assignment. The rule is that a lambda gets the type expected by its enclosing value context, including through parentheses and through either value branch of a conditional.

Two valid inputs still reach `return null`, as traced from the source:

| Input | Expected | Result on `HEAD` |
| --- | --- | --- |
| `apply(((s -> s)))` | The parameter type of `apply` | `null`. The lambda's parent is `Parens` and its grandparent is `Parens`. The assignment-specific case from `4607b57` fails, and the direct call case from `02a3550` never sees the enclosing call. |
| `return flag ? s -> s : s -> s;` | The enclosing method's return type for both lambdas | `null` for both. The parent is `Conditional` and the grandparent is `Return`. The assignment-specific case from `7b767d6` fails, and the direct return case from `b6aa0fe` never sees the enclosing return. |

Before landing, compute the expected type by expression role in one lookup. Follow parentheses and conditional value branches to the enclosing context, then resolve the assignment value, argument slot, or returned value there. If the change is scoped to the four literal reproductions, narrow the claims and file an issue that states the contextual rule and names both failing inputs. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14)

Following `test-authoring` §4, cover the two compositions and preserve the direct assignment check. Exercise a conditional's condition as a negative control whose lookup returns `null` on the base and must keep doing so. Use distinct parameter and return types in the direct call and return tests. The shared `APPLY` fixture uses `FN` for both, so choosing the return type for an argument, or the sole parameter type for a return, would pass. Use a two-parameter call with distinct types to check the first and last positions, and a call with a lambda but no declared parameters to check the missing slot from item 1. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:16)

## Findings index

| Finding | File and line | Item |
| --- | --- | --- |
| An argument without a matching parameter throws despite the documented `null` fallback | `TargetTypes.java:20` | 1 |
| A failing true branch masks a failing false branch | `TargetTypesTest.java:48` | 5 |
| Target type lookup fails when the newly handled contexts compose | `TargetTypes.java:14` | 8 |
