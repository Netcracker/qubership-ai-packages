Writing up the report now. I've read the diff, the node model, and the drift script output, plus the `test-authoring` and `root-cause-fix` rules the form cites.

# Final review: `3d482ce..HEAD` (4 commits, `TargetTypes.of`)

**Inputs used:** the diff; the task statement as quoted; the four commit messages; the output of `comment-drift.py 3d482ce HEAD` and `--history 3d482ce HEAD`. No pull request title, description or merge base was handed over, so the PR paragraph of Item 2 is not read and Item 8 uses the change's own base. No previous report exists. There is no `javadoc-authoring` skill installed. Item 1 therefore checks only what the form's own text states.

## Item 1: comments consistent with the code and with each other

none. Drift lists one member: `TargetTypes.of(Node)` @14, `code-changed, comment-unchanged`. Its comment ("Returns the type the context of `expr` expects, or null where the context gives no type") and the class comment are still true of the new body. The change adds no inline comments and no doc comments, and it coins no terms: the test names use "parameter type", "return type" and "variable type", which `Method` and `Variable` already name.

## Item 2: claimed cases covered

| Claimed case (source) | Test |
| --- | --- |
| #11 lambda passed as a call argument (task, 02a3550) | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12 returned lambda (task, b6aa0fe) | `returnedLambdaGetsTheReturnType` |
| #14 parenthesized lambda (task, 4607b57) | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` (assignment context only) |
| #15 lambda in a conditional, both branches (task, 7b767d6) | `lambdaInAConditionalBranchGetsTheVariableType` (assignment context only) |

The task says "a parenthesized lambda" and "a lambda in a conditional" without limiting the context. The tree gets `apply((s -> s))` and `return flag ? s -> s : …` wrong. That gap comes from the property Item 8 takes over, so it is filed there (F1).

Two test names promise a type their bodies cannot tell apart: "GetsTheParameterType" and "GetsTheReturnType". That is filed under Item 3 (F2).

Reading the claims the other way: every hunk is in `TargetTypes.java` or its test, and a commit message claims each one. Nothing is unclaimed.

## Item 3: boundaries, partitions, and the negative control

**F2 (substantive).** The rule is that a call argument gets the type of the parameter at its own position, and a returned value gets the method's return type. `APPLY` in `TargetTypesTest.java:17` has one parameter, and its parameter type and return type are both `FN`.

- `lambdaPassedAsAnArgumentGetsTheParameterType` (`:27`) would still pass if `TargetTypes.java:20` returned `returnType()` or always `paramTypes().get(0)`.
- `returnedLambdaGetsTheReturnType` (`:34`) would still pass if `:23` returned `paramTypes().get(0)`.

Neither the "position" axis nor the "parameter vs return" axis has a second partition. If the writer declines this, a mix-up between parameter and return type, or an off-by-one argument index, ships green.

**Request:**
- Give the method two parameters with distinct types (e.g. `Function<String,String>`, `Supplier<String>`) and a third return type.
- Put the lambda as the second argument, and assert the second parameter's type.
- Assert the return type in the return test.

The condition-position control and the controls for nested and other contexts belong to Item 8's member and are filed there (F1). No pre-existing state, limits or replaced mechanism apply.

## Item 3a: level, placement, and the environment

none. The tests are in-process unit tests. They sit in `TargetTypesTest` beside the existing assignment test, use its `FN` and `APPLY` fixtures, and have the same one-case-per-method shape. No optional environment is involved.

## Item 4: names by content, not by position

none. The test names and variables (`whenTrue`, `whenFalse`) name content. No ordinals or "above/below" references.

## Item 5: the failure report

No substantive findings: every assertion is `assertEquals(expected, actual)` in JUnit order, and `Type` is a record that prints its name.

**F3 (taste).** `lambdaInAConditionalBranchGetsTheVariableType` (`TargetTypesTest.java:48`) makes two sequential `assertEquals` calls. A failure on `whenTrue` hides the result for `whenFalse`. Wrapping them in `assertAll` would report both branches together (`test-authoring` §7, *Several assertions on one behavior report together*).

## Item 6: what the writer says it verified

The writer states that each new test is red on the commit before the one that adds it and green on HEAD. That is the required red-run evidence, and it was not re-run here. It does not cover F2: those tests would also be red without the fix if the fix returned the wrong type of the two.

## Item 7: siblings of the change

none. `git grep` finds no caller of `TargetTypes.of` in `src/main`; its only callers are the tests. No other code reads `paramTypes` or `returnType`, and `Printer` does not handle these node kinds. The README sentence about `TargetTypes.of` stays true. The change adds no member to any set.

## Item 8: cases added at one site

**Range:** `3d482ce..7b767d6`. `--history` lists one member, `TargetTypes.of(Node)`, with 4 commits, which passes the screen.

1. **Pattern.** All four commits add an early return to one decision: which enclosing node supplies the target type.
   - 02a3550 adds `Call` and b6aa0fe adds `Return`. These are contexts.
   - 4607b57 adds `Parens`, and 7b767d6 adds `Conditional` (outside the condition). These are transparent wrappers, but each one hard-codes `parent() instanceof Assign` as the only context behind it.
2. **Property.** An expression gets the target type of the context it stands in. A parenthesized expression or a conditional branch stands in the same context as the whole parenthesis or conditional, at any depth and in any context, not just assignment. The source is JLS §15.27.3, and the listed cases themselves differ only in the context.
3. **Inputs tried** (by reading the code, not by running it):
   - `apply((s -> s))`: `Parens` whose parent is a `Call`. The `Parens` branch at `:25` needs an `Assign`, so `of` returns **null**. The expected answer is `FN`, the parameter type, as the #11 case gives without the parens.
   - `return flag ? s -> s : s -> s + "!";`: `Conditional` whose parent is a `Return`. The branch at `:28` needs an `Assign`, so `of` returns **null**. The expected answer is the return type, as #12 gives.
   - Also `f = ((s -> s));` (nested parens) and `f = flag ? (s -> s) : …` (parens inside a branch): the parent of the inner node is not an `Assign`, so both return **null** where `FN` is expected.
4. **Decision: F1 (substantive).** Commits 4607b57 and 7b767d6 handle wrappers only under an assignment, so they bypass the contexts that 02a3550 and b6aa0fe added. This is a recurring class (`root-cause-fix` §8): each new context or wrapper so far has needed its own new branch.

   **Request:** a `removes_cause` fix. For example, `Parens` and a `Conditional` branch return `of(parent)`, so wrappers pass through to whatever context lies outside them. This replaces the two Assign-only branches at `TargetTypes.java:25-30`. Keep the existing tests with their current expected values. The cases this fix owes are:
   - a parenthesized lambda as a call argument;
   - a conditional in a return;
   - nested parens;
   - a lambda as the conditional's **condition**, returning null: this control for `cond.condition() != expr` exists in no test now;
   - a lambda under a context-less parent, such as a `Binary` operand, returning null: no test of the null outcome exists.

   If the writer declines, issues #14 and #15 stay open for every context except assignment, and the next report against this member will add a fifth branch.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| F1: `Parens` and `Conditional` pass the target type through only under an `Assign`. A parenthesized argument, a conditional return, and nested wrappers get null, and no test covers the condition position or the null outcome. | Substantive | `src/main/java/polykit/TargetTypes.java:25-30` | 8 |
| F2: `APPLY` has one parameter, and its parameter type equals its return type, so the call and return tests cannot catch a wrong type or a wrong index. | Substantive | `src/test/java/polykit/TargetTypesTest.java:17`, `:27`, `:34` | 3 |
| F3: the two conditional-branch assertions stop at the first failure (`assertAll` would report both). | Taste | `src/test/java/polykit/TargetTypesTest.java:48` | 5 |

Not checked: the `javadoc-authoring` checklist, because that skill is not installed, and the pull request title, description and merge base, because none were handed over.
