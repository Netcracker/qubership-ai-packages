# Final review: `3d482ce..HEAD`, `TargetTypes.of` and four lambda contexts

I loaded `test-authoring` and `english-developer-style`. The change is Java, but no `javadoc-authoring` copy came with this case, so no doc-comment checklist was run. The change adds no doc comment, so item 1 needed only the drift check. I ran both modes of `comment-drift.py`. Inputs I used: the issue quoted in the task, the four commit messages, and the writer's red-run claim. No pull request text or earlier report was handed over.

## Item 1: comments consistent with the code and with each other

none for anything owned by this item. The drift script tags one member, `TargetTypes.of(Node)` @14, as `code-changed, comment-unchanged`. Its comment says it returns "the type the context of `expr` expects, or null where the context gives no type". That is false for inputs like `apply((s -> s))`, where the context does give a type and `of` returns null. That is the defect filed under item 8, and fixing it there makes the comment true again. Nothing else changed in the comments: no comment was added or edited, nothing narrates the change, and no term is coined. "Target type", used in the commit subjects, is the field's term (JLS §15.27.3).

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| #11, a lambda passed as a call argument gets the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` (only partly; see finding 2a) |
| #12, a returned lambda gets the method's return type | `returnedLambdaGetsTheReturnType` (only partly; see finding 2a) |
| #14, a parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` covers only parentheses inside an assignment. The issue says "a parenthesized lambda" with no limit (item 8). |
| #15, a lambda in a conditional, both branches | `lambdaInAConditionalBranchGetsTheVariableType` covers only a conditional inside an assignment (item 8). |

**Finding 2a (substantive): the tests cannot tell the parameter type from the return type.**
- **Where:** `TargetTypesTest.java:17`, `:27–39`.
- **Problem:** `APPLY` is `new Method("apply", List.of(FN), FN)`, so its one parameter type and its return type are the same `FN`. Every test expects `FN`. Three wrong implementations pass every test:
  - the `Call` branch returns `call.method().returnType()`;
  - the `Return` branch returns `paramTypes().get(0)`;
  - the `Call` branch returns `paramTypes().get(0)` instead of looking up the lambda's position with `indexOf`.
- **Effect:** the test names promise "the parameter type" and "the return type", but the bodies never check which one is used.
- **Request:**
  - Give the method fixture three different types, for example `new Method("m", List.of(STRING, FN), PRED)`.
  - Pass the lambda as the second argument and assert `FN`.
  - Return the lambda from that method and assert `PRED`.
- **If declined:** any of those three mutations ships green, so a lambda gets checked against the wrong type.

Reading the claims the other way: every hunk is one of the four claimed fixes or its test. The imports `TargetTypes` uses were already there at the base. Nothing unclaimed. The change documents no command.

## Item 3: boundaries, partitions, and the negative control

**Rule the bug broke:** a lambda's target type is the type its context expects. A parenthesized expression and either branch of a conditional pass their own context's target type through to the operand (JLS §15.8.5, §15.25.3).

**Axes:**
- the context kind: assignment, call argument, return;
- the wrapper between the lambda and that context: none, parentheses, a conditional branch, or wrappers nested inside each other.

The suite tests the wrapper axis only under assignment. It also has no negative control: no test asserts `null`, for example for a conditional's condition or a lambda with no parent. Item 8 takes over `TargetTypes.of`, so the missing cases and the negative controls are filed once there.

## Item 3a: level, placement, and the environment

none. All four tests are small and run in one process. They sit in the existing `TargetTypesTest` beside the assignment test, share its `FN`/`APPLY` fixture, and need no optional environment.

## Item 4: names by content, not by position

none. The test names and the variables `whenTrue`/`whenFalse` name content. There are no ordinals and no "above"/"below".

## Item 5: the failure report

**Finding 5a (taste): the two assertions in the conditional test should report together.**
- **Where:** `TargetTypesTest.java:52–53`.
- **Problem:** two `assertEquals` calls on two separate acts, the true branch and the false branch, are hard assertions. If the first fails, the report hides whether the second would have failed (`test-authoring` §7, *Several assertions on one behavior report together*).
- **Request:** wrap them in `assertAll`.
- **What it improves:** one red run shows whether one branch or both lost the type.

Everything else uses `assertEquals(expected, actual)` in JUnit's operand order, so the operands are printed. There are no boolean assertions and no parameterized cases.

## Item 6: what the writer says it verified

The writer says each new test fails on the commit before the one that adds it and passes on HEAD, but gives no output, file, or line. I did not run anything, as instructed. Reading the code agrees with the claim: on each parent commit, the new test's lambda reaches `return null`, and `Parens`, `Call`, `Return` and `Conditional` all exist at the base, so the failure is a wrong value, not a missing symbol. No mutation verdict is stated. Finding 2a shows which mutants would survive.

## Item 7: siblings of the change

`TargetTypes.of` has no caller outside the tests (`git grep -n 'of('` over `src`). The README sentence "`TargetTypes.of` returns that type for an expression" stays true. The other sites with the same defect, wrappers under call and return contexts, are owned by item 8.

## Item 8: cases added at one site

`--history` lists `TargetTypes.of(Node)` with four commits: 02a3550, b6aa0fe, 4607b57 and 7b767d6.

1. **Pattern:** each commit adds one early-return `instanceof` branch to the same decision, "which context gives `expr` its type". Two of the branches (`Parens`, `Conditional`) handle a wrapper, but only when an `Assign` is directly above it.
2. **Property:** an expression's target type is the target type of the nearest context above it that is neither parentheses nor a conditional branch.
3. **Two inputs the list does not name:**
   - `apply((s -> s))`, a lambda inside `Parens` inside `Call`. The parent is `Parens`, but `parens.parent()` is a `Call`, not an `Assign`, so `of` returns **null**. Expected: the parameter type.
   - `return flag ? s -> s : s -> s + "!";`, a lambda in a `Conditional` inside `Return`. `cond.parent()` is a `Return`, so `of` returns **null**. Expected: the return type.
   - Also checked: `f = ((s -> s));` (nested parentheses) and `f = (flag ? a : b);` (a conditional inside parentheses). Both return **null**.
4. **Decision — finding 8a (substantive):**
   - **What fails:** the property gets the wrong answer on every input above. These inputs bypass the cases of 02a3550 and b6aa0fe (call and return are reached only without a wrapper) and of 4607b57 and 7b767d6 (wrappers are handled only directly under `Assign`). Issues #14 and #15 are stated without the "in an assignment" limit, so the branch only partly fixes them.
   - **Request:** compute the property in one place. When the parent is `Parens`, or a `Conditional` and `expr` is not its condition, return `of(parent)`. That replaces the two branches at `TargetTypes.java:25–30`. The alternative is to narrow #14 and #15 to assignments and open an issue that names the property and the inputs above. Adding these inputs as more branches is not a fix.
   - **Tests the fix owes** (`test-authoring` §4):
     - one wrapper under each non-assignment context: `Parens` in `Call`, `Conditional` in `Return`;
     - nested wrappers: `Parens` in `Parens`, `Conditional` in `Parens`;
     - a negative control: the conditional's condition gets `null`, not the branch type, which checks the `cond.condition() != expr` guard that no test covers now;
     - a node with no context, such as a lambda with no parent or an operand of a `Binary`, gets `null`.
   - **If declined:** the next wrapped lambda in a call or return reaches `null` and is not checked. The `of` comment then states something false (item 1).

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A wrapper (`Parens`/`Conditional`) is handled only directly under `Assign`; `apply((s -> s))` and a conditional under `return` get `null`; the property should be computed in one place | Substantive | `src/main/java/polykit/TargetTypes.java:25` | 8 |
| `APPLY` has the same parameter and return type and the lambda is always argument 0, so the call and return tests cannot catch a wrong type or a wrong index | Substantive | `src/test/java/polykit/TargetTypesTest.java:17` | 2 |
| The two hard assertions in the conditional test hide each other; use `assertAll` | Taste | `src/test/java/polykit/TargetTypesTest.java:52` | 5 |

The doc-comment checklist of item 1 was not run because this case came with no `javadoc-authoring` skill. The change adds no doc comment for it to check.
