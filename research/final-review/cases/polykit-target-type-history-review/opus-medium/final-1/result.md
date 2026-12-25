# Final review of `3d482ce..HEAD`

I read the whole diff, the four commit messages, the task statement and the drift script output in both modes. No pull request text, earlier report or review-round record was handed over. All results below come from reading the code; I ran no tests.

## Item 1: comments consistent with the code and with each other

None beyond Items 3 and 8. The change adds or edits no comment, coins no term and adds no unexplained expression. The one `code-changed, comment-unchanged` member is `TargetTypes.of(Node)`. Its comment promises "the type the context of `expr` expects, or null where the context gives no type". That is the right contract, but the body breaks it in the cases filed in Items 3 and 8. The request in both is to fix the code, not the sentence. The README sentence about `TargetTypes.of` states the same contract.

## Item 2: claimed cases covered

None. Each issue and the example in its commit message has a test:

| Claimed case | Test in `TargetTypesTest` |
| --- | --- |
| #11, `apply(s -> s)` | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, `return s -> s;` | `returnedLambdaGetsTheReturnType` |
| #14, `f = (s -> s);` | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| #15, both branches of `f = flag ? … : …;` | `lambdaInAConditionalBranchGetsTheVariableType` |

The task states #14 and #15 without limiting them to assignments, and the code covers only assignments. Item 8 files that. Every behavior hunk is claimed by its commit message, and the change adds no command.

## Item 3: boundaries, partitions, and the negative control

**Finding 3.1, substantive: the argument and return tests cannot tell the types apart.** `src/test/java/polykit/TargetTypesTest.java:17`, `:27` and `:34`.
- **Problem:** The rule for #11 is that an argument gets the type of the parameter at its own position. The only call tested has one argument, and `APPLY` has `FN` as both its parameter type and its return type.
- **If declined:** Replacing `call.args().indexOf(expr)` with `0` keeps the suite green. So does swapping `returnType()` and `paramTypes().get(0)` between the two branches.
- **Request:** Add a case with a lambda as the second argument of a method whose two parameter types differ. In the argument and return tests, use a method whose return type differs from its parameter types.

**Finding 3.2, substantive: a surplus argument now throws.** `src/main/java/polykit/TargetTypes.java:20`.
- **Problem:** For a call with more arguments than `paramTypes()` has entries, such as `new Call(APPLY, List.of(a, b))`, `of(b)` calls `get(1)` on a one-element list and throws `IndexOutOfBoundsException`. The `Call` constructor accepts such a call, and the comment of `of` promises null where the context gives no type. The base commit returned null here, so the change caused this.
- **If declined:** Checking a lambda in a call with the wrong number of arguments crashes.
- **Request:** Return null for an argument with no matching parameter, or reject the call in the `Call` constructor. Test the first argument past the last parameter.

The missing control for a lambda in the condition of a conditional is part of Item 8's request. The change reads no inherited state, replaces no mechanism and sets no limit.

## Item 3a: level, placement, and the environment

None. The new tests are in-process unit tests of `TargetTypes.of`. They sit beside the existing assignment test, share its `FN` and `APPLY` constants, and need no optional service or setting.

## Item 4: names by content, not by position

None. I checked the test names, local variables and commit messages; each names its case by content.

## Item 5: the failure report

None. Every new assertion is an `assertEquals` that prints both operands. There are no boolean assertions, messages or parameterized cases.

## Item 6: what the writer says it verified

None. The writer reports that each new test fails on the commit before the one that adds it and passes on HEAD. The code agrees: before each commit, `of` has no branch for that input and returns null. The commit messages do not record these runs.

## Item 7: siblings of the change

None beyond Item 8. `git grep` finds no caller of `TargetTypes.of` outside `TargetTypesTest`, and the only other text that describes it is the README. The other paths that still show the symptom go through the same method, so Item 8 files them.

## Item 8: cases added at one site

**Finding 8.1, substantive: `TargetTypes.of(Node)` lists wrapper and context pairs instead of computing the target type through the wrapper.** `src/main/java/polykit/TargetTypes.java:25-30`.

- **History:** All four commits (`02a3550`, `b6aa0fe`, `4607b57`, `7b767d6`) added a branch to the same decision.
- **Property:** Which type the context of an expression expects, where parentheses and the branches of a conditional pass on the type that their own context expects. This is the Java rule (JLS 15.8.5 for parentheses, 15.25 for reference conditionals).
- **Cause:** The `Parens` and `Conditional` branches each look exactly one level up, and only for an `Assign`.

Inputs tried, by reading the code:

| Input | Expected | `of(lambda)` returns | Why |
| --- | --- | --- | --- |
| `apply((s -> s))` | the parameter type | null | the parent of `Parens` is a `Call`, not an `Assign` |
| `f = flag ? (s -> s) : t;` | the type of `f` | null | the parent of `Parens` is a `Conditional` |

`return (s -> s);`, `return flag ? s -> s : t;` and `f = ((s -> s));` return null for the same reason. The failing inputs bypass the cases added by `4607b57` and `7b767d6`, and those two wrappers also hide the contexts added by `02a3550` and `b6aa0fe`.

- **If declined:** #14 and #15 stay open for every context except a direct assignment. The next report will be one more pair, and the comment of `of` stays false for these inputs.
- **Request:** Fix this as a recurring class (`root-cause-fix` section *Earlier fixes*).
  - Compute the property for a wrapper from the wrapper's own context, whatever that context is, and replace the two assignment-only branches. The writer picks the shape. More pair branches are not a remedy.
  - Keep the existing tests. Add tests for a wrapper in a call argument, a wrapper in a return, and a wrapper nested in another wrapper.
  - Add the control that a lambda in the condition of a conditional gets null. The guard `cond.condition() != expr` has no test today, and a general fix could drop it unnoticed.

`TargetTypes.of(Node)` is the only member `--history` lists.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Parentheses and conditionals pass on a target type only directly under an assignment | Substantive | `src/main/java/polykit/TargetTypes.java:25-30` | 8 |
| A call argument with no matching parameter now throws instead of giving null | Substantive | `src/main/java/polykit/TargetTypes.java:20` | 3 |
| The argument and return tests pass with the wrong position or the wrong type source | Substantive | `src/test/java/polykit/TargetTypesTest.java:17`, `:27`, `:34` | 3 |

The Java doc-comment skill `javadoc-authoring` is not installed here, so its checklist could not be run; it would have had no added or changed doc comment to check.
