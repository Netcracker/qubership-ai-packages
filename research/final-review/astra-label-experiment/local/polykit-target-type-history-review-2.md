## 1. Comments consistent with the code and with each other

**Substantive. An argument without a corresponding parameter throws.** The unchanged Javadoc promises `null` when the context supplies no type. A `Call` can be constructed with one lambda argument and a `Method` whose parameter list is empty. The new lookup calls `get(0)` and throws `IndexOutOfBoundsException`. Preserve the documented result and test that unmatched argument on its own. The diff adds no comments. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:20) · [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49)

## 2. Claimed cases covered

| Issue and case | Test |
| --- | --- |
| #11 Direct call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 Direct return value | `returnedLambdaGetsTheReturnType` |
| #14 Parenthesized lambda on the right of an assignment | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 Both result arms of a conditional on the right of an assignment | `lambdaInAConditionalBranchGetsTheVariableType` |

None for the four shapes shown in the commit messages. Item 8 covers composition and the test fixtures. A pull request title, description, and merge base were not supplied. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27)

## 3. Boundaries, partitions, and the negative control

The existing `lambdaAssignedToAVariableGetsTheVariableType` exercises direct assignment on the base and HEAD by inspection. The test gaps for context composition, parameter selection, and the missing negative controls are filed under Item 8. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20)

## 3a. Level, placement, and the environment

None. All four additions call `TargetTypes.of` in process beside its existing test, using the same fixture and no external prerequisites. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15)

## 4. Names by content, not by position

None. The added test names describe the expression context and expected type source. The conditional operands are named `whenTrue` and `whenFalse`. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27)

## 5. The failure report

**Substantive. A failure for the true arm masks the false arm.** The equality assertions print both types, but JUnit stops on the first failed assertion and the shared method name identifies neither arm. Give each arm its own named test or named parameterized invocation so a regression affecting both arms reports both failures (`test-authoring` §7). [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reported that each new test failed on the commit immediately before its addition and passed on HEAD. The code paths agree with that account on inspection. I did not build the project or run its tests.

## 7. Siblings of the change

`git grep` found six calls to `TargetTypes.of`, all in `TargetTypesTest`. The node constructors establish the parent links and the accessors read them or return the declared types. There is no second production caller or separate lookup to fix. The remaining expression paths through this same method are filed under Item 8. [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:25) · [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20)

## 8. Cases added at one site

**Substantive. Parentheses and conditional result arms lose the type supplied by a call or return.** The history scan identified only `TargetTypes.of(Node)`. Commits `02a3550`, `b6aa0fe`, `4607b57`, and `7b767d6` added direct argument, direct return, parenthesized assignment, and conditional assignment cases to the same lookup. A lambda inside parentheses or in a conditional result arm inherits the expected type of the enclosing expression. I traced two untested inputs through HEAD:

| Input | Expected | HEAD by inspection |
| --- | --- | --- |
| `apply((s -> s))` | The parameter type | `null`. The immediate parent is `Parens`, which bypasses `02a3550`'s direct call case, and its parent is a `Call`, which bypasses `4607b57`'s assignment case. |
| `return flag ? s -> s : s -> s + "!";` | The declared return type for either arm | `null` for both. The immediate parent is `Conditional`, which bypasses `b6aa0fe`'s direct return case, and its parent is a `Return`, which bypasses `7b767d6`'s assignment case. |

Resolve the expected type in one place by following parentheses and conditional result arms to the enclosing assignment, call argument, or return. If the fix is intentionally limited to the exact reported shapes, narrow the claim and file the shared propagation defect with both examples. For the general fix, keep the four reproductions and cover both outer contexts above, nested parentheses in an assignment, and a case combining both kinds of wrapper. Test that the conditional's condition does not inherit the assignment's type and that a parenthesized lambda with no enclosing context returns `null`. Both null outcomes hold on the base by inspection. Use a two-argument method with distinct parameter types and a distinct return type, so the argument tests catch a fixed parameter index and the call and return tests catch a lookup that reads the wrong declaration (`test-authoring` §§1, 4). [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14) · [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:17)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Unmatched argument throws despite the documented null result | Substantive | `TargetTypes.java:20` | 1 |
| Failure for the true arm masks the false arm | Substantive | `TargetTypesTest.java:48` | 5 |
| Wrappers drop the target type in calls and returns | Substantive | `TargetTypes.java:25` | 8 |

Both drift scans ran. The read-only sandbox could not launch semantic search, so the sibling check used `git grep` across all tracked source and documentation.
