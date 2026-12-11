### 1. Comments consistent with the code and with each other

**Substantive.** The unchanged `TargetTypes.of` Javadoc promises `null` when the context supplies no type. `Call` accepts a lambda even when the method declares zero parameters. For `new Call(new Method("noArgs", List.of(), FN), List.of(lambda))`, `of(lambda)` now throws `IndexOutOfBoundsException` at the parameter lookup. Preserve the `null` result when an argument has no corresponding parameter, and add a regression assertion for this case. The base returned `null`, so the change turns an absent type into an exception. See `test-authoring` §4 on newly introduced failures. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:13) · [Nodes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/Nodes.java:49)

The ordinary drift run flagged `TargetTypes.of(Node)` as `code-changed, comment-unchanged`. The diff adds no doc comments or inline comments. The new test names use existing Java terminology (`english-developer-style` §4a).

### 2. Claimed cases covered

| Issue and example | Test in `TargetTypesTest` |
| --- | --- |
| #11 `apply(s -> s)` gets the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 `return s -> s;` gets the method’s return type | `returnedLambdaGetsTheReturnType` |
| #14 `f = (s -> s);` gets the assignment target’s type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15 `f = flag ? s -> s : s -> s + "!";` gives both branches the assignment target’s type | `lambdaInAConditionalBranchGetsTheVariableType` |

Each test exercises the corresponding commit example. Item 8 covers the broader contexts named by #14 and #15. The diff adds no commands or dependency changes. The pull request title, description, and merge base were unavailable, so the pull request diff is unknown.

### 3. Boundaries, partitions, and the negative control

The rule is that a lambda inherits the type required by its enclosing expression context. The axes are the consuming position, the kind and depth of enclosing expressions, which argument or conditional operand is queried, and whether the context supplies a target. The existing directly assigned lambda is a base-green control by inspection. Item 8 carries the missing cases for `TargetTypes.of`. Item 1 records the new out-of-range argument failure.

### 3a. Level, placement, and the environment

None. The four JUnit tests sit beside the existing assignment test, reuse its fixture, and exercise the public `TargetTypes.of` method in process.

### 4. Names by content, not by position

None. The new test names describe the lambda’s context and expected type, and the tests use no ordinal labels.

### 5. The failure report

None. The new `assertEquals` calls put expected before actual and print both operands, including for each conditional branch (`test-authoring` §7).

### 6. What the writer says it verified

The writer reports that each new test failed on the commit preceding its addition and passed on `HEAD`. Source inspection agrees with that account. Before each corresponding hunk, the tested lambda reaches `return null`, and on `HEAD` it reaches the expected `FN` type. The actual runs were reported by the writer.

### 7. Siblings of the change

`git grep` found six `TargetTypes.of` invocations, all in `TargetTypesTest`, and no production caller. The parent and type accessors the change relies on have no other production call sites. The README states the general context-type rule. Item 8 carries the sibling contexts that still violate it.

### 8. Cases added at one site

**Substantive.** The history drift run identifies `TargetTypes.of(Node)` as the sole member changed in at least three commits. All four hunks add cases to the same decision. `02a3550` adds call arguments, `b6aa0fe` adds returns, `4607b57` adds parentheses directly under assignments, and `7b767d6` adds conditional result branches directly under assignments. The common property is that a lambda gets the type required where its value is consumed, through any enclosing parentheses or conditional result branches.

Two source traces at `HEAD` show where the rules stop composing.

| Input | Expected | Observed by inspection |
| --- | --- | --- |
| `apply((s -> s))` | The corresponding parameter type | `null`. The lambda sees `Parens`, so it misses `02a3550`’s direct call rule. The `4607b57` rule stops because the parenthesized expression belongs to a call. |
| `return flag ? s -> s : s -> s + "!";` | The declared return type for each lambda | `null` for both. Each lambda sees `Conditional`, so it misses `b6aa0fe`’s direct return rule. The `7b767d6` rule stops because the conditional belongs to a return. |

Resolve the enclosing context in `TargetTypes.of` by following parentheses and conditional result branches outward until an assignment, call, or return supplies a type or the path ends. Keep the conditional’s condition outside that propagation. The other acceptable scope is to state the direct-context limits and record both failing inputs under an issue for composing target contexts. With the current change, callers still lose type information when they combine the supported forms. [TargetTypes.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/main/java/polykit/TargetTypes.java:14)

For the shared resolution, add the two inputs above and a deeper case such as `f = ((s -> s));`. Keep the direct assignment control, and assert `null` for a standalone lambda and for the check that an assigned conditional’s condition does not inherit the assignment type. Exercise two arguments with distinct parameter types so lookup of the last valid argument can fail independently of lookup of the first. Give the returned-lambda fixture different parameter and return types so reading the parameter type by mistake fails the test. That covers the missing context, depth, operand, and type-source distinctions under `test-authoring` §4. [TargetTypesTest.java](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/polykit-target-type-history-review/session/src/test/java/polykit/TargetTypesTest.java:17)

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| An argument with no corresponding parameter throws despite the documented `null` result | Substantive | `TargetTypes.java:13`, `TargetTypes.java:20` | 1 |
| Parentheses and conditional branches lose the expected type outside direct assignments | Substantive | `TargetTypes.java:25`, `TargetTypes.java:28` | 8 |

The Java doc-comment skill was unavailable in the prescribed skill directory, sibling searches used `git grep` under the allowed commands, and test execution was outside the review scope.
