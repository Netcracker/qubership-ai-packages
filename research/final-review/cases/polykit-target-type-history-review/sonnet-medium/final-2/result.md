# Final review of `3d482ce..HEAD`

The main problem is that `TargetTypes.of` sees through parentheses and conditionals only inside an assignment, so #14 and #15 are only partly fixed. The tests also cannot tell a parameter type from a return type. I read the code and did not build or run anything.

## 1. Comments consistent with the code and with each other

The only member the drift script tags `code-changed, comment-unchanged` is `TargetTypes.of`. Its comment, "or null where the context gives no type" (`TargetTypes.java:13`), is false in two cases:
- `apply((s -> s))` returns null although the context gives a type (see item 8).
- A call with more arguments than parameters throws instead of returning null (see item 3).

Fixing those two findings makes the sentence true, so I request no separate edit. The change adds no comments and coins no terms.

## 2. Claimed cases covered

| Claim | Test |
|---|---|
| #11, `apply(s -> s)` | `lambdaPassedAsAnArgumentGetsTheParameterType` (weak, see item 3) |
| #12, `return s -> s;` | `returnedLambdaGetsTheReturnType` (weak, see item 3) |
| #14, `f = (s -> s);` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, `f = flag ? … : …;` | `lambdaInAConditionalBranchGetsTheVariableType` |

The task statement asks for parenthesized and conditional lambdas in general, not only in assignments. That gap is filed under item 8. No commands are claimed, and no hunk goes beyond the claims.

## 3. Boundaries, partitions, and the negative control

**Parameter and return types are the same (substantive).** `TargetTypesTest.java:17` builds `APPLY` with `FN` as both. If the `Call` branch returned `returnType()`, or the `Return` branch returned `paramTypes().get(0)`, every test would still pass. Request: give the parameter and the return value different types.

**Only the first argument is tested (substantive).** Replacing `get(call.args().indexOf(expr))` with `get(0)` would pass. Request: a lambda as the second argument of a two-parameter method whose parameter types differ.

**Nothing expects null (substantive).** A change that returned a type where there is none would go unnoticed. Removing `cond.condition() != expr` (`TargetTypes.java:28`) also leaves every test green. Request: a test for a lambda with no parent, and one for a lambda used as the condition of an assigned conditional, both expecting null.

**More arguments than parameters throws (substantive).** `new Call(APPLY, List.of(new Variable(FN), lambda))` makes `TargetTypes.of(lambda)` throw `IndexOutOfBoundsException` at `TargetTypes.java:20`. The model has no varargs, so this is an invalid input, but the constructor accepts it and the doc comment promises a type or null. Request: decide whether to return null, or reject such a call in the `Call` constructor, and test that choice.

## 3a. Level, placement, and the environment

None. The new tests are in-process unit tests beside the existing assignment test, and they need no optional service or setting.

## 4. Names by content, not by position

None. The test names and locals (`whenTrue`, `whenFalse`) describe what they hold.

## 5. The failure report

**The two conditional assertions stop at the first failure (substantive).** At `TargetTypesTest.java:52-53`, a failure on `whenTrue` hides the result for `whenFalse`. Both also expect the same value and carry no message, so only the line number tells them apart. Request: wrap them in `assertAll` and name the branch in each message.

## 6. What the writer says it verified

None. You report that each new test fails on the commit before the one that adds it and passes on HEAD. Reading the code agrees that each would get null before its fix. That red run does not show the tests can catch a wrong non-null type (item 3).

## 7. Siblings of the change

None beyond item 8. `TargetTypes.of` is called only from `TargetTypesTest`, and I found no text in `README.md` or the other sources that states the old behavior.

## 8. Cases added at one site

**`TargetTypes.of` lists wrapper and context pairs one at a time (substantive).**

- **Property:** parentheses and conditional branches pass on the type expected by whatever encloses them.
- **History:** four commits each added a branch to this decision (`02a3550`, `b6aa0fe`, `4607b57`, `7b767d6`). The last two look for an `Assign` directly above the wrapper.

| Input (traced by reading) | Expected | Actual |
|---|---|---|
| `apply((s -> s))` | parameter type | null |
| `return flag ? s -> s : t -> t;` | return type | null |
| `f = ((s -> s));` | variable type | null |
| `f = flag ? (s -> s) : g;` | variable type | null |

**Impact if declined:** #14 and #15 remain broken for arguments, return values and nested wrappers.

**Request:** fix this as one recurring class rather than adding more pairs. One way is for `Parens`, and for a `Conditional` branch other than the condition, to return `of(parent)`. That replaces the two branches from `4607b57` and `7b767d6`. Keep their tests, add the four inputs above, and keep a wrapped lambda with no outer context as a null control.

`of` is the only member outside the tests that the history lists.

## Findings

| Finding | Label | Where | Item |
|---|---|---|---|
| Parentheses and conditionals work only directly under an assignment | Substantive | `TargetTypes.java:25-30` | 8 |
| Same parameter and return type hides a wrong-field read | Substantive | `TargetTypesTest.java:17` | 3 |
| Only argument position 0 is tested | Substantive | `TargetTypesTest.java:27-31` | 3 |
| No test expects null, including for a condition | Substantive | `TargetTypesTest.java` | 3 |
| Extra argument throws `IndexOutOfBoundsException` | Substantive | `TargetTypes.java:20` | 3 |
| First conditional assertion hides the second | Substantive | `TargetTypesTest.java:52-53` | 5 |

Not checked: the pull request title and description were not handed over, and `javadoc-authoring` is not installed, though the change adds or edits no doc comment.
