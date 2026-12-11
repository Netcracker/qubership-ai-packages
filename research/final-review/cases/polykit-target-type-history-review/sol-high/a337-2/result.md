## 1. Comments consistent with the code and with each other

None. The drift check flagged the unchanged Javadoc on `TargetTypes.of(Node)` and found no added or edited comments. Its expected-type and `null` contract is the basis for the implementation findings in Items 3 and 8. The local skills directory had no `javadoc-authoring` copy, so I used the final-review form’s comment checks. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:13)

## 2. Claimed cases covered

The issue and the four commit messages have a named test for each concrete example. The coverage gaps are in Items 3 and 8.

| Issue and commit | Claimed case | Test |
| --- | --- | --- |
| #11 `02a3550` | A lambda passed directly to a call gets the parameter type | [`lambdaPassedAsAnArgumentGetsTheParameterType`](src/test/java/polykit/TargetTypesTest.java:27) |
| #12 `b6aa0fe` | A directly returned lambda gets the method’s return type | [`returnedLambdaGetsTheReturnType`](src/test/java/polykit/TargetTypesTest.java:34) |
| #14 `4607b57` | A parenthesized lambda on the right of an assignment gets the variable type | [`parenthesizedLambdaInAnAssignmentGetsTheVariableType`](src/test/java/polykit/TargetTypesTest.java:41) |
| #15 `7b767d6` | Lambdas in both branches of a conditional on the right of an assignment get the variable type | [`lambdaInAConditionalBranchGetsTheVariableType`](src/test/java/polykit/TargetTypesTest.java:48) |

No test-class comments or documented commands add claims. The call hunk also introduces an exception outside the outcome described in `02a3550`, detailed in Item 3.

## 3. Boundaries, partitions, and the negative control

- **Substantive — An argument without a corresponding parameter throws.** `Call` accepts an argument list of any length. With a lambda in the first slot and zero declared parameters, `paramTypes().get(0)` throws `IndexOutOfBoundsException` on HEAD. The base implementation returns `null`, which matches the documented result when the context supplies no type. Preserve that result and test both the empty parameter list and a lambda just beyond the last declared parameter. This is a regression under `test-authoring` §4. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:20) · [Nodes.java](src/main/java/polykit/Nodes.java:49)
- **Substantive — The fixtures cannot distinguish which declaration supplies the type.** `APPLY` has one parameter, and its type equals the return type. Both tests would pass if either lookup read the other declaration, and the call test would pass if the implementation always chose parameter zero. Use different parameter and return types, and exercise the first and last slots of a method with distinct parameter types. The rule is that a call uses the declaration for the argument’s slot and a return uses the method’s return declaration. The axes are where the lambda appears and which argument slot it occupies. See `test-authoring` §4. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:17)

Item 8 owns the tests for wrapper depth, enclosing context, and the base-green controls for propagation.

## 3a. Level, placement, and the environment

None. The new JUnit tests call `TargetTypes.of` directly in the existing unit test class and use its fixtures without external prerequisites. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:15)

## 4. Names by content

None. The four new method names describe the lambda’s context and expected type, and there are no ordinal labels or parameterized case IDs. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:27)

## 5. The failure report

**Substantive — A true-branch failure hides the false-branch result.** `lambdaInAConditionalBranchGetsTheVariableType` makes two separate calls to `of`. The first failing `assertEquals` stops the test, so a run with both branches broken reports only one. Give each branch an independently reported test or a named parameterized case, following `test-authoring` §7. The existing equality assertions already print expected and actual values in JUnit order. [TargetTypesTest.java](src/test/java/polykit/TargetTypesTest.java:48)

## 6. What the writer says it verified

The writer reports that each new test fails on the commit before its introduction and passes on HEAD. The four diffs support that report by inspection. Each queried lambda reaches the `null` fallback before its fix, and each gets `FN` on HEAD. The test runs were not independently reproduced.

## 7. Siblings of the change

None outside Item 8. Repository searches found six `TargetTypes.of` calls, all in `TargetTypesTest`, and no other callers of the AST accessors used by `of`. The node constructors record parent links, and `Printer` only maps binary operators. The README describes the expected-type contract that Item 8 checks. [Nodes.java](src/main/java/polykit/Nodes.java:5) · [README.md](README.md:3)

## 8. Cases added at one site

**Substantive — Target types stop at parentheses and conditional branches unless an assignment immediately encloses them.** The history check found one qualifying member, `TargetTypes.of(Node)`, changed by all four commits. Each commit added an arm to the same lookup. The rule is that a lambda gets the type supplied by its enclosing context through any depth of parentheses and through either value branch of a target-typed conditional. [TargetTypes.java](src/main/java/polykit/TargetTypes.java:14) · [JLS §15.8.5](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.8.5) · [JLS §15.25.3](https://docs.oracle.com/javase/specs/jls/se21/html/jls-15.html#jls-15.25.3)

| Input traced on HEAD | Expected | Result and bypassed commits |
| --- | --- | --- |
| `apply(((s -> s)))` with a functional-interface parameter | The parameter type | `null`. The lambda’s grandparent is another `Parens`, so the assignment check from `4607b57` misses it. The call check from `02a3550` only sees direct arguments. |
| `return flag ? s -> s : s -> s + "!";` in a method returning a functional interface | The declared return type for both lambdas | `null` for both. The conditional check from `7b767d6` requires an assignment, and the return check from `b6aa0fe` only sees the immediate return value. |

Replace the assignment-specific wrapper checks with one rule that carries the enclosing context through parentheses and conditional value branches. Keep the four reported examples, add the two compositions above, and add base-green controls for a parenthesized lambda with no enclosing target and for a conditional test operand that must never inherit the branch target. Otherwise valid calls and returns still lose the type needed to check their lambdas. See `root-cause-fix` §8, *Earlier fixes*, and `test-authoring` §4 and §7.

## Findings index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| An argument without a corresponding parameter throws | Substantive | `TargetTypes.java:20` | 3 |
| Fixtures cannot distinguish which declaration supplies the type | Substantive | `TargetTypesTest.java:17` | 3 |
| A true-branch failure hides the false-branch result | Substantive | `TargetTypesTest.java:48` | 5 |
| Target types stop at nested or composed expressions | Substantive | `TargetTypes.java:25` | 8 |

The pull request title, description, and merge base were not supplied, so the review used the specified commit range.
