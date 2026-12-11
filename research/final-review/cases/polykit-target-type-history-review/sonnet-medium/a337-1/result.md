## Final review of `3d482ce..HEAD`

I loaded `test-authoring` and `root-cause-fix`. `english-developer-style` and `change-description-authoring` are installed but I did not load them. No comment wording is in question, and no pull request text was handed over. I did not run the build or the tests. The drift script ran. I read the change at each of the four commits and at HEAD.

### Item 1: comments consistent with the code and with each other
Finding 3 (taste): the `Call` branch has no comment. The `of` doc comment is the only member the drift script tags `code-changed, comment-unchanged`.
- **`TargetTypes.java:13`:** "Returns the type the context of `expr` expects, or null where the context gives no type" is still true of the new body. The class comment at line 9 is also still true.
- **`README.md:3`:** it says `TargetTypes.of` "returns that type for an expression", which is still true.
- **Narration and terms:** no added comment narrates the change. The change adds no new terms, so there is no coinage.
- **Unexplained expressions:** `cond.condition() != expr` (line 28) excludes the condition operand. That is a guard a reader could find arbitrary.
- **The `Call` lookup (line 20):** `call.args().indexOf(expr)` relies on `Node` having identity equality.
- **Taste, finding 3:** add one comment at line 28 saying that only the two branches receive the target type. The alternative would be a comment at line 20 on identity matching.

### Item 2: claimed cases covered
The sources of claims are the task statement (#11, #12, #14, #15) and the four commit messages. The commit messages quote `apply(s -> s)`, `return s -> s;`, `f = (s -> s);` and `f = flag ? s -> s : s -> s + "!";`. The test classes carry no class comments.

| Claimed case | Test |
| --- | --- |
| Lambda as call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| Returned lambda | `returnedLambdaGetsTheReturnType` |
| Parenthesized lambda, in an assignment | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| Conditional branches, in an assignment | `lambdaInAConditionalBranchGetsTheVariableType` (both branches) |

- **Every claimed case has a test.** The task says "a lambda passed as a call argument", "a returned lambda", "a parenthesized lambda" and "a lambda in a conditional", with no context named for the last two. The tests pin the assignment context for those two. That gap is finding 1 below.
- **Hunks and commands:** every hunk is claimed by a commit, and the change tells nobody to run a command.

### Item 3: boundaries, partitions, and the negative control
Finding 2 (substantive): two of the new branches have no negative control, and one new branch has no boundary case.
- **Rule broken and axes:** the rule is that a lambda gets the type its context expects, wherever the context passes a type through. The axes are the kind of context (assign, call argument, return, parens, conditional) and the wrapper above the lambda (none, parens, conditional).
- **Conditional:** `cond.condition() != expr` is the only thing keeping the condition operand from getting the target type. No test passes a lambda or expression as the condition and expects `null`. Deleting that clause leaves every test green.
- **Parens and conditional:** the tests use an `Assign` parent and nothing else. Neither has a case with a non-assign parent, such as parens or a conditional inside a `Call` or a `Return`. That would fail today; see Item 8.
- **Call:** the only test has one parameter and one argument, so `indexOf` is never exercised at index 1 or above. An argument count that exceeds the parameter count would throw `IndexOutOfBoundsException` rather than return `null`. That covers varargs and arity mismatch, and nothing tests it.
- **`null` result:** the "context gives no type" outcome of the doc comment has no test at all, such as a root lambda or a lambda in a `Binary`.
- **Stale state:** nothing here reads persisted state or replaces a mechanism, and there are no limits to check.
- **Request:** add the condition-operand negative control, the second-argument case, and the `null` cases. The wrapper cases are covered by Item 8's fix.

### Item 3a: level, placement, and the environment
None. The tests are in-process, sit in the existing `TargetTypesTest` and use its `FN` and `APPLY` constants. Each test builds its own `new Lambda()` and its node, but that is the same shape as the existing test, so I file no copied-setup finding. Nothing is optional in the environment.

### Item 4: names by content, not by position
None. The new test names are by content. No ordinal appears in a name or a comment.

### Item 5: the failure report
Finding 4 (taste): `lambdaInAConditionalBranchGetsTheVariableType` makes two bare `assertEquals(FN, …)` calls, so a failure does not say which branch lost its type.
- **Rest of the item:** there are no boolean assertions, and `assertEquals` prints both operands.
- **Taste:** it would be improved by a message naming the branch or by two tests. A fix is not required.

### Item 6: what the writer says it verified
The writer states "each new test fails on the commit before the one that adds it and passes on HEAD". The history is consistent with that, because each commit adds one code branch and one test (+3 and +7 lines, +3 and +9 for the last).
- **Evidence:** the red run is stated but not shown. I did not run the suite, so I cannot confirm it.
- **Not supported by the claim:** it does not cover the untested clauses named under Item 3, which no test can fail on.

### Item 7: siblings of the change
Finding 2 covers the siblings I found; no further finding is filed here.
- **Call sites of `of`:** `git grep` finds `TargetTypes.of` only in the tests. There are no other callers.
- **Old behavior stated as current:** the README and the doc comments do not claim the old behavior.
- **Siblings of the fix:** the other paths for the same symptom (a lambda wrapped in parens or a conditional inside a call argument or a return) are the Item 8 finding.

### Item 8: cases added at one site
Finding 1 (substantive): `of` is the only member `--history` lists. It has 4 commits in the range, one per case, and each added one more branch to the same chain.
- **Property:** a wrapper transparently passes the target type of its context to its operand. Parens and a conditional's branches both pass it.
- **Inputs tried:** I read the code for each. A case analysis over the closed set of contexts would be fine; this one lists the wrapper-and-context pairs instead.

| Input | Expected | Gets |
| --- | --- | --- |
| `apply((s -> s))`, Parens in a Call | `FN` | `null`, because the `Call` branch needs `parent` to be the `Call` |
| `return (s -> s);`, Parens in a Return | `FN` | `null`, same reason |
| `f = ((s -> s));`, nested Parens | `FN` | `null`; the Parens branch tests `parens.parent() instanceof Assign` and the parent is another Parens |
| `f = (flag ? a : b);`, Conditional in Parens | `FN` | `null`; the Conditional branch needs an `Assign` parent |
| `apply(flag ? a : b)` and `return flag ? a : b;` | `FN` | `null`, same reason |

- **Cause:** `Parens` and `Conditional` each hard-code `Assign` as the only context. The task names #11 and #12 for the call and return contexts, and #14 and #15 for the wrappers, but the wrappers do not compose.
- **Bypassed commits:** 4607b57 and 7b767d6 are bypassed by the wrapper-in-call and wrapper-in-return inputs. 02a3550 and b6aa0fe are bypassed by the wrapped versions of their own cases.
- **Request:** compute the target type of a wrapper by recursing. For a `Parens`, or a `Conditional` operand other than the condition, return `of(parent)`. Then each context needs one branch rather than one per wrapper. Per `root-cause-fix` §8 the recurring class should lose its four per-input branches, and the tests should cover the combinations above. Adding more cases is not a remedy.
- **If declined:** `return (s -> s);` and `apply((s -> s))` still lose the target type, which is the symptom the issue describes.

### Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| 1. Parens and conditional hard-code `Assign` as their only context, so wrappers in calls, returns, nested parens and conditional-in-parens still get `null` | Substantive | `TargetTypes.java:25`, `:28` | 8 |
| 2. No test for the condition-operand exclusion, a second call argument, the arity-overflow exception, or the `null` outcome; wrapper-in-non-assign cases are untested | Substantive | `TargetTypes.java:20`, `:28`; `TargetTypesTest.java:26-54` | 3 |
| 3. No comment on the `cond.condition() != expr` guard | Taste | `TargetTypes.java:28` | 1 |
| 4. The two conditional assertions do not say which branch failed | Taste | `TargetTypesTest.java:52-53` | 5 |

Every item above is answered. The writer supplied no checks of its own. I could not confirm the red run in Item 6, because the rules forbid running the suite. The drift script did not miss any member I could find.
