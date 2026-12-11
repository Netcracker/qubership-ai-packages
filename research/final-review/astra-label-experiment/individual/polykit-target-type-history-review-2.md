## Comments consistent with the code and with each other

**Substantive.** The unchanged Javadoc says `TargetTypes.of` returns `null` when the context supplies no type. The model accepts a `Call` containing a lambda and a `Method` with an empty parameter list. For that lambda, the new lookup indexes the empty list and throws `IndexOutOfBoundsException`. Return `null` when the argument has no corresponding parameter and add a regression test, or enforce matching arity at construction and document that invariant. Under the current contract, a caller can encounter an undocumented exception while checking the lambda. The Javadoc's positive promise also applies to the cases in Item 8. Both drift modes ran. The diff adds no comments. [Javadoc](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13), [Call constructor](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49).

## Claimed cases covered

| Issue and commit claim | Test |
| --- | --- |
| #11, an argument lambda gets the declared parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, a returned lambda gets the declared return type | `returnedLambdaGetsTheReturnType` |
| #14, parentheses preserve the assignment target type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, both branches of an assigned conditional get the variable type | `lambdaInAConditionalBranchGetsTheVariableType` |

Each test constructs the shape in the corresponding commit message. Item 5 addresses whether the tests distinguish the two declared type sources. The branch contains only the claimed implementation and tests. The handoff supplied no pull request title, description, or separate pull request merge base. [Tests](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27).

## Boundaries, partitions, and the negative control

The rule is that a lambda gets its expected type from the context that consumes it. The relevant inputs are the source of that type, the nesting of parentheses and conditional branches, a child's role in its parent, and the argument's corresponding parameter. The existing direct assignment test covers the assignment path on the base. The new tests all expect a type. Item 8 carries the missing composition cases and the `null` controls under `test-authoring` §4 and §7. Item 1 covers the missing parameter boundary. [Existing assignment test](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:20).

## Level, placement, and the environment

None. The four tests invoke the public lookup directly on in-memory nodes in the existing `TargetTypesTest` class, with no service or environment prerequisite. [Test class](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15).

## Names by content, not by position

None. The added test names identify their expression context and expected type, and the diff adds no positional labels or messages. [Tests](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:27).

## The failure report

- **Substantive.** The argument and return tests share `APPLY`, whose only parameter and return type are both `FN`. The argument test would pass if the lookup returned the method's return type. The return test would pass if the lookup returned the parameter type. Give those types distinct values and assert the expected type in each test so each fails on its own fault (`test-authoring` §1 and §7). [Shared fixture and tests](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:17).
- **Taste.** The conditional branch assertions print both operands in JUnit's expected-then-actual order. Either branch defect alone fails the test. Give the branches separate case names or group and label the assertions so one run identifies both branches when both fail (`test-authoring` §7 and the JUnit Jupiter assertion reference). [Branch assertions](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:52).

## What the writer says it verified

None. The writer reports that each new test failed against the parent of the commit that added it and passed on HEAD. Every test uses model classes already present on the base.

## Siblings of the change

The five `TargetTypes.of` callers are all in `TargetTypesTest`. The conditional test calls it for each branch. The model accessors used by the changed method have no independent callers in the tracked sources, and the README states the same target-type rule. The uncovered paths are compositions of the existing node kinds handled by the same method. Item 8 covers them. [Test class](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:15), [README](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/README.md:3).

## Cases added at one site

**Substantive.** The history identifies `TargetTypes.of(Node)` as the sole member changed in at least three commits. Commits `02a3550` and `b6aa0fe` added direct call and return contexts. Commits `4607b57` and `7b767d6` added checks for one parenthesized expression or conditional branch immediately inside an assignment. The shared property is that a lambda inherits the expected type of the expression it supplies, through any enclosing parentheses and conditional result branches.

| Input traced through HEAD | Expected | Actual |
| --- | --- | --- |
| `f = ((s -> s));` | The declared type of `f` | `null`. The second pair of parentheses bypasses the immediate-assignment check from `4607b57`. |
| `apply(flag ? s -> s : s -> s + "!")` | The declared parameter type for either branch | `null`. The lambda's parent is the conditional, which bypasses the direct call check from `02a3550`. The conditional's parent is the call, which bypasses the assignment check from `7b767d6`. |

Compute the type in one lookup that follows parentheses and conditional result branches until it reaches the assignment value, call argument, or return value that supplies the type. Test both compositions and a call with distinct parameter types and the lambda in a later argument slot. Add a `null` control for a detached lambda and for a lambda in the conditional condition slot, whose result must be independent of the assignment type. Those controls return `null` on the base by inspection. If the fixes are deliberately limited to the four examples, state that scope and record the propagation rule and the failing inputs as an open issue (`test-authoring` §4). Otherwise, valid composed expressions will continue to lose their target type. [Lookup](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14).

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A missing parameter throws despite the documented `null` result | Substantive | `TargetTypes.java:13`, `TargetTypes.java:20` | 1 |
| Shared fixture masks use of the wrong declared type | Substantive | `TargetTypesTest.java:17`, `TargetTypesTest.java:27`, `TargetTypesTest.java:34` | 5 |
| Conditional checks stop after the first failing branch | Taste | `TargetTypesTest.java:52` | 5 |
| The lookup loses the target type through composed contexts | Substantive | `TargetTypes.java:14` | 8 |

The review used source tracing and `git grep` to keep the checkout read-only. The assignment excluded test runs, the supplied skills lacked `javadoc-authoring`, and I skipped `sb` semantic indexing to avoid cache writes.
