# Final review of `3d482ce..HEAD` (four commits, `TargetTypes.java` and `TargetTypesTest.java`)

**What I checked.** I read the whole diff, the four commit messages, the task statement, `Nodes.java`, `Node.java` and `Method.java`. I loaded `final-review`. For the test rules I used `test-authoring` §4 (*A bug fix is tested over the rule the bug broke*). I did not load a Javadoc skill or `english-developer-style`, because none of the three skills I was told to use is a Javadoc skill. The drift script ran. I did not build or run anything, and no `sb` command was used.

## Item 1: comments consistent with the code and with each other

Drift output:
- `TargetTypes.of(Node) @14` is tagged `code-changed, comment-unchanged`.
- Five test methods are tagged `code-changed, no-comment`. They are new tests that need no doc comment.

**Finding 1 (substantive), `TargetTypes.java:13`.**
- The comment says `of` returns "null where the context gives no type".
- After this change the method returns null for contexts that do give a type. `apply((s -> s))` has a `Parens` whose parent is a `Call`. `return flag ? a : b;` has a `Conditional` whose parent is a `Return`. In both, the lambda's context expects the parameter type or the return type, and `of` returns null.
- A reader who trusts the comment would conclude those lambdas have no target type. The behavior is in finding 3. The request is to fix the code (finding 3) or to make the comment state the supported contexts.

**Finding 2 (substantive), `TargetTypes.java:28`.**
- `cond.condition() != expr` carries no comment. A reader would find it arbitrary.
- The comment has to answer one question: why does a conditional's condition get no target type, while its branches get the type of the assignment?
- The same applies to the `Parens`/`Conditional` branches, which only look at an `Assign` parent. The comment must say whether that restriction is intended.

The other items in this section found nothing to report:
- No comment in the change narrates the change.
- The change introduces no new term. "Target type" and "context" are the issue's own words.
- No added inline comment restates a callee.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| #11 lambda passed as a call argument | `lambdaPassedAsAnArgumentGetsTheParameterType`. It covers one argument in the first position of a one-parameter method. |
| #12 returned lambda | `returnedLambdaGetsTheReturnType` |
| #14 parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType`. It covers assignment only. |
| #15 lambda in a conditional | `lambdaInAConditionalBranchGetsTheVariableType`. It covers both branches, in an assignment only. |

The task statement says "a parenthesized lambda" and "a lambda in a conditional" in general. The code and tests handle them only directly under an `Assign`. That gap is finding 3.

The `Call` branch is untested for a second or later argument. That is where `indexOf` matters, and it is finding 4.

Hunks beyond the claim: none.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke is: "A lambda's target type is the type its position expects, and `Parens` and the branches of a `Conditional` pass their own position through." The axes are the wrapper and the enclosing context. The wrapper is none, `Parens`, a `Conditional` branch, or a nesting of the two. The enclosing context is `Assign`, `Call` or `Return`.

**Finding 3 (substantive), `TargetTypes.java:25-30`.**
- Only wrapper-in-`Assign` is implemented and tested.
- `Parens` in a `Call` argument, `Parens` in a `Return`, a `Conditional` branch in a `Call` argument or a `Return`, and `Parens` around a `Conditional` branch (or the reverse) all still return null.
- These are second instances of the bug under the same rule. The task asks to fix a parenthesized lambda and a lambda in a conditional, not only inside an assignment.
- The request is to resolve a `Parens` or `Conditional` parent by recursing into the parent's own target type. Then add a test for each untested combination, for example `apply((s -> s))`, `return (s -> s);`, `apply(flag ? a : b)`, and `f = flag ? (a) : b`. Alternatively, name those paths as open defects in a place `test-authoring` §4 lists.

**Finding 4 (substantive), `TargetTypesTest.java`. Missing partitions and controls:**
- **Negative control for the conditional.** The `Conditional` condition operand should return null. This is the one case `cond.condition() != expr` exists for, and no test covers it. If the guard were deleted, no test would fail.
- **Null result.** A lambda with no parent, or under an unsupported parent such as `Binary`, should return null. No test covers it.
- **`Call` with several arguments.** The lambda should be in a later position, for example `new Method("m", List.of(INT, FN), FN)` with the lambda second. A mutation such as `get(0)` currently passes, because the only test has one parameter.
- **Varargs or arity mismatch.** `paramTypes().get(index)` throws `IndexOutOfBoundsException` when there are more arguments than parameters. Either test the behavior or comment that the model forbids it.

## Item 3a: level, placement, and the environment

none. All five new tests are in-process unit tests, in the existing `TargetTypesTest`, and they share its `FN` fixture. Nothing is optional.

## Item 4: names by content, not by position

none. The test names describe content, such as `returnedLambdaGetsTheReturnType`. I found no ordinals.

## Item 5: the failure report

**Finding 5 (taste), `TargetTypesTest.java:51-53`.**
- The conditional test makes two unlabeled `assertEquals` calls. A failure prints `expected FN but was null` without saying which branch.
- I would split it into two tests or add a branch label. Declining this is fine.

The other assertions are `assertEquals` on values and print their operands.

## Item 6: what the writer says it verified

- The writer says each new test fails on the commit before it and passes on HEAD. The change carries no red-run output or mutation verdict, so the claim is stated but not evidenced.
- I did not run the suite. By reading the code, each test would return null on its parent commit, so the claim is plausible.
- The mutation noted in finding 4 (`get(0)` instead of the index) would not be caught by any of these tests. The claim covers only that each test fails on the commit before its fix. It does not show the tests are sufficient.

## Item 7: siblings of the change

- `TargetTypes.of` has no other callers: `git grep` finds only the tests. There are 0 call sites to read.
- The siblings are the other paths under the same rule, which are finding 3.
- `Binary` and its operands return null. This is correct for Java, since an operand of a binary expression is not a lambda context.
- The README only says `TargetTypes.of` returns the type the context expects, so it is not stale.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `of` doc says null "where the context gives no type", but it returns null for `Parens` and `Conditional` in a `Call` or `Return` | Substantive | `TargetTypes.java:13` | 1 |
| `cond.condition() != expr` and the Assign-only restriction are uncommented | Substantive | `TargetTypes.java:28` | 1 |
| `Parens` and `Conditional` only resolve under `Assign`, not under `Call`, `Return`, or each other | Substantive | `TargetTypes.java:25-30` | 3 |
| No test for the conditional's condition operand, the null result, a later call argument, or arity mismatch | Substantive | `TargetTypesTest.java` | 3 |
| Conditional test's two assertions do not say which branch failed | Taste | `TargetTypesTest.java:51-53` | 5 |

Not done: I did not run the tests or a build, as instructed. The writer's red-then-green claim in item 6 is therefore unconfirmed beyond my reading of the code.
