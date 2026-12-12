## 1. Comments consistent with the code and with each other

**None.** The unchanged comment on `TargetTypes.of` states the intended contract; the implementation’s failure to meet it for composed contexts is reported in item 8. The change adds no comments.

## 2. Claimed cases covered

The task and commit messages name these cases:

| Claimed case | Test |
| --- | --- |
| Lambda passed as a call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| Returned lambda | `returnedLambdaGetsTheReturnType` |
| Parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| Lambda in either conditional branch | `lambdaInAConditionalBranchGetsTheVariableType` |

**Substantive — conditional branches do not have independently reported cases.** In [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:48), the first failing assertion stops the test before the false branch is checked. Give each branch its own named case so a failure in one cannot hide a failure in the other. See test-authoring §7 and its JUnit 5 assertions reference.

No PR title, description, or merge base was supplied, so the PR diff and its claims could not be reviewed. The change adds no documented commands.

## 3. Boundaries, partitions, and the negative control

The rule is that an expression receives the type expected by its context. Its relevant axes include the enclosing context, argument position, and whether parentheses or a conditional branch intervenes. The existing assignment test provides a direct-context control. The missing combinations and controls for the recurring decision in `TargetTypes.of` are included in item 8.

## 3a. Level, placement, and the environment

**None.** The tests call `TargetTypes.of` in process and sit beside the existing test for that method.

## 4. Names by content, not by position

**None.** The added test names describe their inputs and expected results without referring to an ordinal or position in the file.

## 5. The failure report

**None.** The added assertions use `assertEquals` with expected and actual operands in the JUnit order. The independent reporting of the two conditional branches is addressed in item 2.

## 6. What the writer says it verified

The writer reports that each new test failed on the commit before its addition and passed on HEAD. The report does not state the failure output or its cause, so it does not establish whether each red run showed the intended missing target type. The suite was not run as part of this review.

## 7. Siblings of the change

The repository search found five calls to `TargetTypes.of`, all in `TargetTypesTest`; the existing assignment call exercises the previously supported path. The changed code is the only consumer of the relevant `parent`, `args`, `paramTypes`, `returnType`, and `condition` accessors found in the source. The README states the general target-type contract and does not describe an obsolete special case. The other expression paths covered by that contract are addressed in item 8.

## 8. Cases added at one site

**Substantive — `TargetTypes.of` lists contexts instead of carrying the expected type through expression wrappers.** The history check identifies four commits changing [TargetTypes.java](src/main/java/polykit/TargetTypes.java:19): `02a3550`, `b6aa0fe`, `4607b57`, and `7b767d6`. Each adds a case to the same decision: what type the expression’s context expects.

Reading the code for two unlisted inputs shows the recurring defect:

- For `apply((lambda))`, the lambda’s parent is `Parens`, whose parent is `Call`. The parentheses branch requires an `Assign`, so `of(lambda)` returns `null` instead of the parameter type.
- For `return flag ? lambda : lambda`, each lambda’s parent is `Conditional`, whose parent is `Return`. The conditional branch also requires an `Assign`, so both return `null` instead of the method’s return type.

These inputs bypass the cases added by the call, return, parentheses, and conditional commits. Compute the expected type through the enclosing expression in the place that owns the rule, folding the existing cases into that behavior; alternatively, narrow the change and record an issue naming the general property and failing inputs. Adding these examples as further special cases would leave the same class of defect. Include tests for composed wrappers and contexts, distinct argument positions and parameter types, and contexts that give no target type, with a control that remains green on the base. See test-authoring §4.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Conditional branch failures are not independently reported | Substantive | [TargetTypesTest.java:48](src/test/java/polykit/TargetTypesTest.java:48) | 2 |
| Composed expression contexts lose the expected type | Substantive | [TargetTypes.java:19](src/main/java/polykit/TargetTypes.java:19) | 8 |

The Java doc-comment skill was unavailable in the supplied skill directory, and the semantic `sb search` check was not run under the no-file-changes constraint.
