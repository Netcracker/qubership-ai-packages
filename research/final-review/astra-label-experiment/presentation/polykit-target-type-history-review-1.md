## 1. Comments consistent with the code and with each other

**Substantive.** `TargetTypes.java:13` promises `null` where the context gives no type. The lookup at line 20 instead throws `IndexOutOfBoundsException` when a modeled call contains an argument with no corresponding declared parameter. `Nodes.Call` accepts this shape, for example `new Call(new Method("apply", List.of(), FN), List.of(lambda))`. Return `null` when the argument has no matching parameter so callers can still query that tree. The wrapper cases that also diverge from the Javadoc are filed under item 8. The drift script flagged `of(Node)` as having an unchanged comment. The diff adds no comments or coined terms under `english-developer-style` §4 and §4a.

## 2. Claimed cases covered

| Claim from the task and commits | Test in `TargetTypesTest` |
| --- | --- |
| #11. A call argument gets the corresponding parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` at line 27 |
| #12. A returned lambda gets the declared return type | `returnedLambdaGetsTheReturnType` at line 34 |
| #14. A parenthesized lambda in an assignment gets the variable type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` at line 41 |
| #15. Both result branches of a conditional in an assignment get the variable type | `lambdaInAConditionalBranchGetsTheVariableType` at line 48 |

**Substantive.** Both method tests use `APPLY`, whose only parameter and return type are both `FN` at `TargetTypesTest.java:17`. Either test passes if the lookup reads the other part of the signature. Give the method distinct parameter and return types and assert the appropriate one in each test. This checks the claimed source of the target type under `test-authoring` §1 and §4.

There are no added commands, test-class claims, or unrelated behavior hunks. No pull request title, description, or pull request merge base was supplied.

## 3. Boundaries, partitions, and the negative control

The outcome depends on the enclosing context, which child supplies the value, the number and kinds of intervening expressions, and which parameter corresponds to a call argument. Item 8 carries the coverage request for `TargetTypes.of` under `test-authoring` §4, including the missing negative controls. The existing direct-assignment test covers the positive path already present on the base.

## 3a. Level, placement, and the environment

None. The new JUnit tests call `TargetTypes.of` directly in the existing `TargetTypesTest` fixture, in process with no external prerequisites.

## 4. Names by content, not by position

None. The four method names identify their lambda contexts and expected types, and there are no new case IDs, comments, or assertion messages that refer to a position.

## 5. The failure report

None. Every new JUnit `assertEquals` prints expected and actual types in that order, with the failing assertion line identifying the operand in the conditional test (`test-authoring` §7 and the JUnit Jupiter assertions reference).

## 6. What the writer says it verified

The writer reports that each new test fails on the commit before its addition and passes on HEAD. The parent-commit source agrees with the reported red outcomes. Each fixture reaches the `null` path on its respective predecessor, and the corresponding HEAD branch returns `FN`. No run output was supplied.

## 7. Siblings of the change

Git search found six calls to `TargetTypes.of`, all in `TargetTypesTest`. The direct assignment is the pre-existing working case. The other five checks cover the new examples, including separate lookups for the two conditional branches. The parent and signature accessors that the implementation relies on have no other production lookup callers. `Nodes` also records parents for assignment targets, conditional conditions, and binary operands, which supply no inherited target type in this model. The remaining paths for the same defect are in item 8. The README states the general target-type contract.

## 8. Cases added at one site

**Substantive.** `TargetTypes.java:14`, especially lines 25–29. The history scan and commit hunks show that `02a3550`, `b6aa0fe`, `4607b57`, and `7b767d6` each add a case to the same decision in `TargetTypes.of(Node)`. The rule is that a lambda gets the type expected by its enclosing value context, through any intervening parentheses or conditional result branches.

| Input traced through HEAD | Expected | Current result and why |
| --- | --- | --- |
| `f = ((s -> s))` | The type of `f` | `null`. The inner parentheses are enclosed by outer parentheses, so the assignment check from `4607b57` never reaches `f`. |
| `apply(flag ? s -> s : s -> s + "!")` | The corresponding parameter type for each branch | `null` for both. The conditional branch from `7b767d6` requires an assignment above the conditional, and the argument branch from `02a3550` requires the lambda itself to be directly under the call. |

Compute the target type from the enclosing value context in one place. Carry it through parentheses and conditional result branches, resolve it at an assignment value, a matching call argument, or a return value, and stop when the context supplies no target. If this branch intentionally scopes the fix to the reported shapes, narrow the claim and file an issue for the propagation rule with both reproductions. Otherwise the same valid Java shapes will continue to lose the target type whenever the wrappers and contexts are combined.

Under `test-authoring` §4, keep the named reproductions and add nested parentheses in an assignment, conditional branches as a call argument, and a parenthesized return. Test argument matching with different parameter types at both ends of a multi-argument call, and the unmatched argument from item 1 just beyond the signature's last parameter. Add base-green `null` controls for the condition of an assignment-wrapped conditional and a lambda with no enclosing context.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A call argument with no matching parameter throws where the contract promises `null` | Substantive | `TargetTypes.java:13`, `:20` | 1 |
| The parameter and return tests cannot detect a lookup from the wrong part of the signature | Substantive | `TargetTypesTest.java:17`, `:27`, `:34` | 2 |
| Target-type lookup loses the enclosing type when parentheses and conditionals compose with other contexts | Substantive | `TargetTypes.java:14`, `:25`, `:28` | 8 |

The checkout had no `javadoc-authoring` skill, the read-only environment blocked the protected `sb` invocation so sibling checks used Git, and neither the project nor its tests were run.
