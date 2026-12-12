# Final review of `3d482ce..HEAD`

I did not read `test-authoring` and `english-developer-style` in full. I used `test-authoring` §4 for the stopping rule and the Item 8 reference to it. I did not run the tests or the build.

The branch has four commits, and each adds one `if` to `TargetTypes.of`. The task statement is the issue text you quoted, and there was no PR title or description. Item 2's "other way" reading therefore uses the commit messages alone.

## Item 1: comments consistent with the code and with each other

Finding 1 (substantive): the doc comment on `TargetTypes.of`, `TargetTypes.java:13`, is accurate in itself but hides a gap in the code (finding 1).

- The drift script tags `TargetTypes.of(Node) @14` as `code-changed, comment-unchanged`.
- The first sentence says "the type the context of {@code expr} expects, or null where the context gives no type". That promises more than the code gives.
- A parenthesized lambda gets its type only when the parentheses sit directly in an assignment. The same holds for a conditional branch.
- `apply((s -> s))`, `return (s -> s);` and `apply(flag ? a : b)` still return null, although their context does expect a type.
- A reader of the comment would assume those cases work. The request is either to fix the code (Item 8) or to say in the comment which contexts are covered.
- If the writer declines, the comment overstates what the method does.

Other checks:
- No added comment narrates the change.
- There are no added doc comments, no added inline comments, and no coined terms.
- Four added lines carry no comment and could be misread:
  - `call.args().indexOf(expr)`
  - `cond.condition() != expr`
  - `parens.parent() instanceof Assign`
  - `cond.parent() instanceof Assign`
- I take the `indexOf` and `condition() != expr` lines to be self-explanatory.

Taste: the `cond.condition() != expr` line has no comment saying why the condition is excluded, and the missing test for it is in Item 3.

## Item 2: claimed cases covered

| Claim | Test |
| --- | --- |
| #11, lambda as a call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, returned lambda | `returnedLambdaGetsTheReturnType` |
| #14, parenthesized lambda (`f = (s -> s);`) | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, both branches of a conditional (`flag ? s -> s : s -> s + "!"`) | `lambdaInAConditionalBranchGetsTheVariableType` (asserts both branches) |

Every claimed case has a test by name. No hunk goes beyond what the commit messages claim.

## Item 3: boundaries, partitions, and the negative control

Finding 2 (substantive): the suite tests only the positive corner.

- Two of the added branches have conditions that exist to exclude something, and nothing tests that.
  - **Conditional condition:** `cond.condition() != expr` exists to return null when the lambda is the condition. No test asserts that.
  - **Call argument position:** the `Call` test has a single argument at index 0. A lambda as the second argument, `indexOf` > 0, is untested. So is an expression whose parent is not an `Assign`, a `Call`, a `Return`, a `Parens` or a `Conditional`, which should return null.
- Requested tests:
  - A conditional whose condition is the node, expecting null.
  - A two-parameter method with the lambda second.
  - A root node or a `Binary` parent, expecting null.
- If the writer declines, the guard on the condition can be deleted without any test failing.

Finding 3 (substantive): a call argument index past `paramTypes`.

- `paramTypes().get(...)` throws `IndexOutOfBounds` when the argument count exceeds the parameter count.
- The same happens if `indexOf` returns -1. That can't occur here, since `parent` is `call`.
- The model has no varargs. The request is a test or a stated precondition for the argument count.

Finding 4 (substantive): the rule the bug broke. The rule is: a lambda has the type that the slot it flows into expects, and parentheses and conditionals don't change the slot. The axes are the expression wrappers (none, `Parens`, `Conditional`) crossed with the slots (`Assign`, `Call` argument, `Return`). Only the diagonal and `Assign` are tested, so `Parens` and `Conditional` in a `Call` or a `Return` are owed. The detail is under Item 8.

## Item 3a: level, placement, and the environment

None. The tests are in-process and sit in the existing `TargetTypesTest`, with the shared `FN` and `APPLY` fixtures.

## Item 4: names by content, not by position

None. The test names describe their content, and no ordinals appear.

## Item 5: the failure report

None. The assertions are `assertEquals(FN, ...)` and print both operands. There are no boolean assertions and no parameterized cases. The conditional test makes two assertions without messages, so a failure would not say which branch failed.

Taste: give each of the two `assertEquals` calls in the conditional test a message, "whenTrue" and "whenFalse".

## Item 6: what the writer says it verified

- The writer reports each test fails on the commit before it and passes on HEAD. No red run output was handed over.
- I did not run the suite.
- By reading the diff, each test would plausibly return null before its commit.
- I found no evidence for the claim beyond the writer's statement.

## Item 7: siblings of the change

- `TargetTypes.of` has no callers outside its own test. `git grep` finds only the README line and the test. There are no callers to check.
- The README says `TargetTypes.of` returns the target type "for an expression". It does not state the old, narrower behavior, so it needs no change.
- No set has a new member that another list should name.
- The sibling sites are the other wrapper-and-slot combinations, which are in Item 8.

## Item 8: cases added at one site

- **Member:** `TargetTypes.of`, with four commits in `--history`: `02a3550`, `b6aa0fe`, `4607b57` and `7b767d6`.
- **Pattern:** each commit added one more shape of the lambda's context to the same decision, as a new `if`.
- **Property:** a lambda has the type of the slot the value ends up in. The slots are an assignment target, a parameter and a return type. Parentheses and conditionals pass the slot through.
- **Two inputs the list does not name** (I read the code for both):
  - **Parenthesized lambda as a call argument, `apply((s -> s))`.** The parent is `Parens`, whose parent is a `Call`. The `Parens` branch requires an `Assign`, so it returns null. The property says `FN`.
  - **Conditional lambda in a return, `return flag ? a : b;`.** The same applies, because the `Conditional` branch also requires an `Assign` parent. It returns null where the property says the return type.
- Nested forms such as `((s -> s))` and `flag ? (s -> s) : t` also return null.
- **Commits bypassed:** `4607b57` and `7b767d6` each hard-code the `Assign` parent that `02a3550` and `b6aa0fe` could have been reused for.
- Finding 5 (substantive): the finding takes the member over, so Findings 1, 3 and 4 point here. The request is to compute the slot in one place, by climbing through `Parens` and through the branches of a `Conditional` and then applying the `Assign`, `Call` and `Return` rules once. Adding more `if`s is not a remedy. Alternatively, narrow the change to its stated issues and open an issue naming the property and `apply((s -> s))` as the failing input.
- If the writer declines, the next wrapper combination will be reported as the next bug.
- The tests owed on the fix are the full wrapper-by-slot grid, with the negative controls from Finding 2.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Parenthesized and conditional lambdas return null in a call argument or return, though the doc comment says the context's type is returned | Substantive | `TargetTypes.java:25-30` | 8 (also 1, 3) |
| `of` lists wrapper shapes case by case, and the next shape (`apply((s -> s))`, `return flag ? a : b;`) gets null | Substantive | `TargetTypes.java:19-31` | 8 |
| Doc comment on `of` promises the context's type but the covered contexts are not stated | Substantive | `TargetTypes.java:13` | 1 |
| No negative control: lambda as conditional condition, non-first argument, parent that is none of the cases | Substantive | `TargetTypesTest.java:27-52` | 3 |
| Argument index beyond `paramTypes` throws | Substantive | `TargetTypes.java:20` | 3 |
| Conditional test's two assertions have no messages | Taste | `TargetTypesTest.java:50-51` | 5 |
| No red-run evidence for "each test fails before its commit" | Substantive | n/a | 6 |

Check not done: I did not load `english-developer-style` in full, so wording findings under Item 1 come from reading the added lines alone. The branch adds no sentences beyond the commit subjects.
