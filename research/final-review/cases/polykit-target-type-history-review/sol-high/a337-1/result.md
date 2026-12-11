## 1. Comments consistent with the code and with each other

The drift scan flagged the unchanged `TargetTypes.of` Javadoc. It promises the type the context expects, or `null` when the context supplies none. The class comment and README describe the same contract. The code diverges from it in the cases filed in items 3 and 8. The diff adds no comments. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:13)

## 2. Claimed cases covered

| Claim | Commit | Test |
| --- | --- | --- |
| #11, a direct call argument gets the parameter type | `02a3550` | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, a directly returned lambda gets the return type | `b6aa0fe` | `returnedLambdaGetsTheReturnType` |
| #14, a parenthesized lambda on the right of an assignment gets the variable type | `4607b57` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, both result branches of a conditional on the right of an assignment get the variable type | `7b767d6` | `lambdaInAConditionalBranchGetsTheVariableType`, which queries `whenTrue` and `whenFalse` |

The tests cover all four commit examples. Item 8 addresses the broader issue claims for parentheses and conditionals in other contexts. There are no test-class comments, documented commands, or unrelated hunks. The pull request title, description, and merge base were unavailable, so the review uses the supplied branch range. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:27)

## 3. Boundaries, partitions, and the negative control

The rule is that an expression gets the type required by its enclosing position. The relevant axes are the kind of enclosing context, the expression’s role within it, and, for calls, the argument’s position and whether a corresponding parameter exists. Item 8 covers propagation across enclosing expressions and its controls.

- **Substantive — An argument without a corresponding parameter makes the lookup throw.** The `Call` constructor accepts a call whose argument list is longer than the parameter list. Querying the first extra lambda reaches `List.get` past the end and throws `IndexOutOfBoundsException`. The base returned `null`. Preserve the type-or-`null` contract and test the first extra argument for a nonempty parameter list and a lambda argument for an empty parameter list. (`test-authoring` §4, *Which inputs*.) [TargetTypes.java](src/main/java/polykit/TargetTypes.java:20)
- **Substantive — The call and return tests cannot distinguish the promised type sources.** `APPLY` has one parameter, and its parameter and return types are both `FN`. The tests would pass if every call argument used parameter zero or if the call and return paths read each other’s type. Use distinct parameter and return types, and exercise lambdas at the first and last positions of a call with distinct parameter types. (`test-authoring` §4, *Which inputs*.) [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:17)

## 3a. Level, placement, and the environment

None. The new tests exercise `TargetTypes.of` in process beside its existing assignment test, with short, visible setup and no optional service or environment dependency.

## 4. Names by content, not by position

None. The method and fixture names identify their contexts by content, including the two conditional branches.

## 5. The failure report

**Substantive — A true-branch failure masks the false-branch result.** The conditional test uses `assertEquals` in the correct operand order, but a failure on `whenTrue` prevents the `whenFalse` lookup from running. Give the branches independently named cases so one run reports every failing branch by name. (`test-authoring` §7, *Each case fails on its own, under a name of its own*.) [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:52)

## 6. What the writer says it verified

None. The writer reports that each new test failed on the parent of the commit that added it and passed on `HEAD`. The individual diffs are consistent with that account. This review used source inspection for verification.

## 7. Siblings of the change

None outside item 8. The caller search found six `TargetTypes.of` calls, all in `TargetTypesTest`. The relevant node and method accessors have no other production consumer of this rule. The repository search found no second target-type resolver or text describing assignment-only behavior.

## 8. Cases added at one site

**Substantive — `TargetTypes.of` loses the expected type when the supported contexts are combined.** The history scan found one qualifying member. Each of the four commits added a case to the same decision. The rule is that a lambda gets the type required by its enclosing position, through parentheses and conditional result branches. Two source traces demonstrate the gap:

| Input | Expected | Result on `HEAD` |
| --- | --- | --- |
| `apply(((s -> s)))`, where `apply` takes `FN` | `FN` from the parameter | `null`. The inner parentheses are enclosed by more parentheses, so the assignment-only case in `4607b57` misses and the call case in `02a3550` is never reached. |
| `return flag ? s -> s : s -> s;` from a method returning `FN` | `FN` for both lambdas | `null` for both. The conditional case in `7b767d6` requires an assignment, and the return case in `b6aa0fe` sees only direct children. |

Resolve this as one recurring defect by making parentheses and conditional result branches inherit the target type of the enclosing expression. Keep the existing direct-context tests and add regressions for the two compositions above. Add base-green controls for a parenthesized expression with no outer target and for the predicate of a conditional whose branches have a target. The existing direct-assignment test covers preservation of the original successful path. (`root-cause-fix` §8, *Earlier fixes*, and `test-authoring` §4, *Which inputs*.) [TargetTypes.java](src/main/java/polykit/TargetTypes.java:14)

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| An argument without a corresponding parameter makes the lookup throw | Substantive | `TargetTypes.java:20` | 3 |
| Call and return tests cannot distinguish the type sources | Substantive | `TargetTypesTest.java:17` | 3 |
| A true-branch failure masks the false-branch result | Substantive | `TargetTypesTest.java:52` | 5 |
| Combined contexts lose the expected type | Substantive | `TargetTypes.java:14` | 8 |

The Java doc-comment checklist was unavailable because the supplied skill directory has no `javadoc-authoring` copy.
