## 1. Comments consistent with the code and with each other

`TargetTypes.of` documents `null` where the context supplies no type. A `Call` can contain a lambda argument and a `Method` with an empty `paramTypes` list. The constructor accepts that tree, but the new lookup calls `get(0)` and throws `IndexOutOfBoundsException`. Return `null` when the argument has no corresponding declared parameter. The method’s Javadoc was the only unchanged member comment flagged by the drift script. The diff adds no comments. [TargetTypes.java:13](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13) · [Nodes.java:49](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49)

## 2. Claimed cases covered

| Issue and commit claim | Test in `TargetTypesTest` |
| --- | --- |
| #11. A direct call argument gets the corresponding parameter type. | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12. A directly returned lambda gets the declared return type. | `returnedLambdaGetsTheReturnType` |
| #14. A parenthesized lambda assigned to a variable gets the variable type. | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15. Both branches of a conditional assigned to a variable get the variable type. | `lambdaInAConditionalBranchGetsTheVariableType` |

No additional behavior hunks or command claims. The pull request title, description, and merge base were not supplied. The table covers the issue statement and the four commit messages. [TargetTypesTest.java:27](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27)

## 3. Boundaries, partitions, and the negative control

Item 8 covers the rule, partitions, and missing controls for `TargetTypes.of` under `test-authoring` §4. By inspection of the base, the existing `lambdaAssignedToAVariableGetsTheVariableType` test exercises the working direct-assignment path. [TargetTypesTest.java:20](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20)

## 3a. Level, placement, and the environment

None. The new tests use the public lookup on real in-process nodes beside the existing assignment test and require no external prerequisites. [TargetTypesTest.java:20](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20)

## 4. Names by content, not by position

None. The added method names describe their expressions and expected types. [TargetTypesTest.java:27](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27)

## 5. The failure report

`lambdaInAConditionalBranchGetsTheVariableType` queries the true branch before the false branch. If the true-branch assertion fails, JUnit never runs the false-branch query. Both queries print the same method name and expected type. Give the branches independently named tests or parameterized cases so each failure identifies its branch and both can be reported in one run (`test-authoring` §7 and its JUnit assertions reference). [TargetTypesTest.java:48](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reports that each new test failed on the parent of the commit that introduced it and passed at `7b767d6`. I assessed the tests by source inspection. The review did not build or run them.

## 7. Siblings of the change

`git grep` found six calls to `TargetTypes.of`, all in the five tests listed in items 2 and 3, and no production callers. The tracked call sites for `Node.parent`, the call and return method and signature accessors, `Conditional.condition`, and the assignment target and type accessors are all in `TargetTypes.of`. `Nodes` constructs the relevant parent links in `Assign`, `Call`, `Return`, `Parens`, and `Conditional`. Its `Binary` operands have their own expression context. The README describes the general target-type rule. The sibling paths that still lose the target type are filed in item 8. [Nodes.java:25](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:25) · [README.md:3](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/README.md:3)

## 8. Cases added at one site

`TargetTypes.of(Node)` was the only member listed by the history scan. Its four commits each added a case to the same decision. **Rule. A lambda takes its target type from the surrounding expression slot, including through parentheses and conditional result branches.** An assignment value takes the variable type, a call argument takes the type of its corresponding parameter, and a return value takes the declared return type.

| Input traced at HEAD | Expected | Actual and bypassed cases |
| --- | --- | --- |
| `apply((s -> s))` | `apply`’s parameter type | `null`. The immediate parent is `Parens`, so the direct-call case from `02a3550` is bypassed. The parentheses case from `4607b57` requires an outer `Assign`. |
| `return flag ? s -> s : s -> s + "!";` | The method’s return type for each branch | `null` for each branch. The immediate parent is `Conditional`, so the direct-return case from `b6aa0fe` is bypassed. The conditional case from `7b767d6` requires an outer `Assign`. |

Resolve target types in one place from the expression’s parent and its role there. Have parentheses and conditional result branches inherit the target of the enclosing expression, and resolve assignment, argument, and return types at the slots that supply them. Fold in all four existing cases. If the intended scope is narrower, state it explicitly and file the general rule and these inputs in a follow-up issue.

For the general fix, add regression tests for both traces and nested wrappers such as `f = ((s -> s))`. Cover the axes in `test-authoring` §4 by varying the outer type source and the child’s role. Use distinct types at the first and last slots of a multi-argument call and a different method return type, so a fixed parameter index or the wrong type source fails. Test the unmatched argument from item 1 in isolation. Add base-green controls for a parenthesized lambda with no surrounding target and the condition of an assigned conditional, which must never receive the assignment’s functional-interface target. [TargetTypes.java:14](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14) · [TargetTypesTest.java:17](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:17)

| Finding | File and line | Item |
| --- | --- | --- |
| A call argument without a declared parameter throws despite the documented `null` result | `TargetTypes.java:20` | 1 |
| The true-branch assertion can hide the false-branch result | `TargetTypesTest.java:52` | 5 |
| Parentheses and conditional branches lose their target type outside a direct assignment | `TargetTypes.java:25` | 8 |

The designated skill directory did not supply `javadoc-authoring` for the separate Javadoc checklist.
