Reviewed all four commits in `3d482ce..7b767d6`. The four reported examples have named regression tests. Source tracing shows that `TargetTypes.of` still loses the expected type when parentheses wrap a call argument or a conditional supplies a method’s return value.

### 1. Comments consistent with the code and with each other

**Substantive.** The unchanged Javadoc says `TargetTypes.of` returns the expected type or `null` where the context gives none. `Call` accepts a lambda argument even if the method declares zero parameters. The new lookup then calls `get(0)` and throws `IndexOutOfBoundsException`. Return `null` when no parameter corresponds to the argument, or enforce and document matching arity when constructing a `Call`. Otherwise a caller can receive an unexpected exception from a tree the model accepts. The same Javadoc’s promise for composed expressions is addressed in item 8. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13), [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49)

### 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| #11 · A lambda passed directly as an argument gets the corresponding parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 · A lambda returned directly gets the method’s return type | `returnedLambdaGetsTheReturnType` |
| #14 · A parenthesized lambda assigned to a variable gets the variable type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 · The true and false branches of a conditional assigned to a variable both get the variable type | `lambdaInAConditionalBranchGetsTheVariableType` |

None. The four commit messages account for all behavioral hunks, and the change adds no documented commands. The review inputs included no pull request title, description, or merge base.

### 3. Boundaries, partitions, and the negative control

`lambdaAssignedToAVariableGetsTheVariableType` already covers direct assignment, whose implementation is the same at the base and HEAD. Item 8 covers the missing cases and negative controls for `TargetTypes.of` under `test-authoring` §4.

### 3a. Level, placement, and the environment

None. The new JUnit tests sit beside the existing assignment test and call the public method directly in process, with no external prerequisites.

### 4. Names by content, not by position

None. Each new test name identifies the expression context and expected type by content.

### 5. The failure report

**Substantive.** The new `assertEquals` calls print expected and actual values in JUnit order. In `lambdaInAConditionalBranchGetsTheVariableType`, failure of the true-branch assertion prevents the false-branch assertion from running. Give each branch a named test or parameterized case so one run reports both failures and identifies each branch by name, as required by `test-authoring` §7. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:48)

### 6. What the writer says it verified

The writer reports that each new test failed on the commit immediately preceding its introduction and passed on HEAD. That is the reported red and green evidence. This review used source and history only.

### 7. Siblings of the change

`git grep` found six invocations of `TargetTypes.of`, all in `TargetTypesTest`, and no production callers. The parent, assignment, call, return, and conditional accessors used in this lookup have no other production call sites in the repository. The README states the general expected-type rule. The sibling expression paths are covered by item 8.

### 8. Cases added at one site

**Substantive.** Both drift checks identified `TargetTypes.of(Node)` as the only production member changed by all four commits. Its history adds one case at a time: direct argument in `02a3550`, direct return in `b6aa0fe`, parentheses under assignment in `4607b57`, and conditional branches under assignment in `7b767d6`. The rule is that a lambda receives the type required by its use. Parentheses and conditional result branches carry that requirement through to the lambda.

| Input traced at HEAD | Expected type | Result from source inspection |
| --- | --- | --- |
| `apply((s -> s))` with a functional parameter type | The parameter type | `null`. The immediate parent is `Parens`, whose handler requires an `Assign` above it. The direct-call case from `02a3550` and the parentheses case from `4607b57` both miss this shape. |
| `return flag ? (s -> s) : (s -> s);` with a functional return type, represented by a `Return` containing a `Conditional` with lambda branches | The return type for both branches | `null` for both branches. The conditional handler requires an `Assign` above it. The direct-return case from `b6aa0fe` and the conditional case from `7b767d6` both miss this shape. |

Compute the expected type in one lookup that follows parentheses and conditional result branches until it reaches the assignment, parameter, or return position that supplies the type. Stop where the enclosing expression supplies no target type. The alternative in the review form is to narrow the stated scope and record the rule and both reproductions in an open issue. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14)

For the composed lookup, add both reproductions and an assignment with repeated parentheses, `f = ((s -> s));`. Cover the first and last argument positions in a two-parameter call with distinct parameter and return types. The current `APPLY` fixture uses `FN` for its only parameter and return, so the argument and return regressions pass even if those sources are swapped. Exercise the unmatched argument from item 1 independently. Add a base-green negative control that queries the condition node of an assigned conditional and expects `null`. A root lambda and a lambda under an unsupported `Binary` parent inside an assignment also exercise where lookup must stop. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A call’s unmatched argument throws despite the documented type-or-null contract | Substantive | `TargetTypes.java:13,20` | 1 |
| A true-branch failure hides the false-branch result | Substantive | `TargetTypesTest.java:52` | 5 |
| Target-type lookup stops at parentheses and conditional branches outside immediate assignments | Substantive | `TargetTypes.java:14,25,28` | 8 |
