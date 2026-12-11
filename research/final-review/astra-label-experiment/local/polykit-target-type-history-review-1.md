## 1. Comments consistent with the code and with each other

The drift report identifies the unchanged Javadoc for `TargetTypes.of(Node)`. It promises the type supplied by the expression’s context, or `null` when the context supplies no type. The class Javadoc and README describe the same lookup. Item 8 records where the implementation breaks that contract and requests the repair. The diff adds no comments. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13)

## 2. Claimed cases covered

| Issue and expected behavior | Test in `TargetTypesTest` |
| --- | --- |
| #11 Call argument gets the corresponding parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 Returned lambda gets the method’s return type | `returnedLambdaGetsTheReturnType` |
| #14 Parenthesized lambda retains the assignment target type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 Both conditional branches get the assignment target type | `lambdaInAConditionalBranchGetsTheVariableType` |

The tests exercise all four examples in the commit messages. There are no test class comments, command claims, or unrelated behavior changes. Review inputs included the branch base and commit messages. PR title, description, and merge base were not supplied. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:26)

## 3. Boundaries, partitions, and the negative control

Item 8 owns the coverage gaps for `TargetTypes.of` under `test-authoring` §4. The existing assignment test covers the original positive path. Every test expects a type, leaving the no-target control and the distinctions among type providers untested. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15)

## 3a. Level, placement, and the environment

None. The new JUnit tests exercise the public method in process, beside the existing assignment test, using the same AST fixtures and requiring no external service. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15)

## 4. Names by content, not by position

None. The new test names identify their expression contexts and expected types. The branch variables identify their roles in the conditional. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:26)

## 5. The failure report

**Substantive.** The two sequential `assertEquals` calls in `lambdaInAConditionalBranchGetsTheVariableType` print expected and actual types, but a failure for `whenTrue` prevents the check for `whenFalse` from running. The test name also leaves the reader to identify the failing arm from the line number. Give each arm an independently reported case named for its role, or group the two checks in `assertAll` with an arm-specific label on each assertion. This lets one run identify both failures under `test-authoring` §7. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reports that each new test failed on the parent of its introducing commit and passed on HEAD. The history is consistent with that account. In each parent, the lookup for that fixture reaches the `null` fallback. Independent test output was outside this source-only review. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14)

## 7. Siblings of the change

Git finds six calls to `TargetTypes.of`, all in `TargetTypesTest`. The production uses of the parent, assignment, call, return, and conditional accessors involved in the fix are all inside `of`. Reading the AST constructors shows that `adopt` records each child's immediate parent. `Binary` also records operand parents, but supplies no expected lambda type, so that edge should stop the lookup. `Printer` only selects an operator token. The README states the intended contract. Item 8 covers the sibling paths that still lose a type. [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:25) [Printer.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Printer.java:7) [README.md](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/README.md:3)

## 8. Cases added at one site

**Substantive.** The history drift report lists one member, `TargetTypes.of(Node)`, changed by all four commits. `02a3550` and `b6aa0fe` added sources for the expected type, the call parameter and the method return type. `4607b57` and `7b767d6` added parentheses and conditional value arms as paths to an assignment type. The rule is that an expression receives the expected type supplied by its enclosing context. Parentheses and conditional value arms pass that expectation through. Source inspection gives two counterexamples:

- `f = ((s -> s))` should give the lambda the type of `f`. The lambda’s parentheses are immediately inside another pair of parentheses, so the assignment-only case from `4607b57` falls through to `null`.
- `apply(flag ? s -> s : s -> s + "!")` should give either lambda the parameter type of `apply`. Querying the conditional itself finds that type through `02a3550`. Querying either branch returns `null` because `7b767d6` requires the conditional’s parent to be an assignment.

Have `TargetTypes.of` follow parentheses and conditional value arms to the context supplying the type, with assignment values, call arguments, and return values each supplying it once. Otherwise valid combinations of the four cases continue to lose the type needed to check the lambda. Use the two examples above and a wrapped return such as `return (s -> s)` to cover depth, composition, and the return path. Add base-green cases for an unattached lambda and a conditional predicate receiving no target type. Use a call with distinct first, interior, and last parameter types, and make the return type differ from the parameter types. The current single-argument fixture uses `FN` for both, so a lookup of the wrong type source or an implementation that always chooses the first parameter can pass. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14) [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15)

The same lookup has an invalid-input boundary. `Call` accepts one lambda argument for a zero-parameter method, but the new lookup throws `IndexOutOfBoundsException` when it indexes the empty parameter list. Include that case and preserve the documented `null` outcome when no parameter supplies a type. If callers must provide matching arity, enforce and document that requirement in `Call` and test the rejection there. This prevents the accepted tree from failing inside target-type lookup. [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49) [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:19)

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A failing assertion can hide the other conditional arm | Substantive | `src/test/java/polykit/TargetTypesTest.java:48` | 5 |
| Expected types disappear through composed contexts, and an unmatched argument can throw | Substantive | `src/main/java/polykit/TargetTypes.java:14` | 8 |

The supplied skills lacked `javadoc-authoring`, and the read-only `sb` invocation was blocked by the sandbox, so the comment and sibling checks used source inspection and Git.
