## Comments consistent with the code and with each other

None. The unchanged comment on `TargetTypes.of` was checked against the changed body; its incomplete handling of expected types is reported under item 8. The Java doc-comment skill, `javadoc-authoring`, is not installed.

## Claimed cases covered

| Claimed case | Test |
| --- | --- |
| A lambda passed as a call argument gets the parameter type (#11) | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| A returned lambda gets the return type (#12) | `returnedLambdaGetsTheReturnType` |
| A parenthesized lambda in an assignment gets the variable type (#14) | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| Either branch of a conditional in an assignment gets the variable type (#15) | `lambdaInAConditionalBranchGetsTheVariableType` |

The assignment case in the commit messages is exercised, but the broader task cases for parentheses and conditionals are incomplete; see item 8. The commit messages account for the behavior-changing hunks. No command was added.

No pull request title, description, or merge base was handed over, so the pull request diff and its claims could not be checked.

## Boundaries, partitions, and the negative control

**Substantive — argument position is untested.** [TargetTypesTest.java:27](src/test/java/polykit/TargetTypesTest.java:27) tests only a single-parameter method. The rule is that an argument gets the type of its corresponding parameter; position changes the answer. Add a call with distinct parameter types and a lambda in a later position, asserting that position’s type. Otherwise an implementation that always selects the first parameter passes the test. See `test-authoring` §4.

**Substantive — no negative control checks a context with no expected type.** Add a case such as an unparented lambda that returns `null`, alongside an expected-type case that already passed at the base. Without it, the suite can pass an implementation that supplies a type when the context gives none. See `test-authoring` §4 and the form’s item 3.

Combinations of contexts belong to the recurring-property finding in item 8.

## Level, placement, and the environment

None. The new tests exercise `TargetTypes.of` in process and sit beside the existing test of that method.

## Names by content, not by position

None. The added test names identify their scenarios without positional labels.

## The failure report

**Substantive — the conditional test hides one branch’s failure.** [TargetTypesTest.java:48](src/test/java/polykit/TargetTypesTest.java:48) calls the unit separately for the true and false branches, but the first failing assertion prevents the second call and the shared test name does not identify the branch. Split or parameterize the cases so each reports independently by branch. Otherwise one failure masks the other. See `test-authoring` §7, “Each case fails on its own.”

The equality assertions print expected and actual values in the correct order.

## What the writer says it verified

The writer reports that each new test failed on the commit before its addition and passed on HEAD. That is the requested red/green evidence; the underlying output was not supplied or independently checked because the review excludes running tests.

## Siblings of the change

None outside the recurring decision reported in item 8. The repository search found `TargetTypes.of` calls only in `TargetTypesTest`; the changed method is the only production caller of the relevant `parent`, `args`, `paramTypes`, `returnType`, and target-type accessors.

## Cases added at one site

**Substantive — `TargetTypes.of` enumerates immediate contexts instead of carrying the expected type through expression wrappers.** The property is the type expected by the enclosing context of an expression, including through parentheses and conditional branches. The history check found four commits changing [TargetTypes.java:14](src/main/java/polykit/TargetTypes.java:14); commits `02a3550`, `b6aa0fe`, `4607b57`, and `7b767d6` each add a case to that decision.

Reading the code gives these results:

- For a lambda inside two pairs of parentheses in an assignment, the expected result is the variable type, but the immediate `Parens` parent’s parent is another `Parens`, so the method returns `null`.
- For a lambda in a conditional passed as a call argument, the expected result is the corresponding parameter type, but the conditional’s parent is a `Call`, so the method returns `null`.

Both bypass the cases added by the four commits. Fix the recurring computation so expected types propagate through the applicable contexts, and test its rule and boundaries; adding these examples as further isolated branches would leave the same class of defect. Otherwise valid combinations of the requested cases still lose their target type. See `root-cause-fix`, “Earlier fixes,” and `test-authoring` §4.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Argument position is untested | Substantive | `TargetTypesTest.java:27` | 3 |
| Context with no expected type has no negative control | Substantive | `TargetTypesTest.java` | 3 |
| Conditional branch failures mask each other | Substantive | `TargetTypesTest.java:48` | 5 |
| Expected types are lost through combined contexts | Substantive | `TargetTypes.java:14` | 8 |

The pull request comparison could not be performed because its title, description, and merge base were not supplied.
