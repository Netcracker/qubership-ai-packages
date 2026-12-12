# Final review: `3d482ce..HEAD` (4 commits, `TargetTypes.of`)

The change fixes the four reported examples, but it does not fix the problem behind them. The parenthesis and conditional handling only works when the enclosing context is an assignment, so `apply((s -> s))` and `return flag ? s -> s : s -> s;` still get no type. That is one substantive finding, under item 8. Everything else is clean apart from two taste remarks.

Inputs used: the diff, the task statement, the four commit messages, the writer's verification claim, and both runs of `comment-drift.py`. The test class has no class comment. There is no pull request title or description, and no earlier report.

Drift output:
- `TargetTypes.of(Node) @14`: code changed, comment unchanged.
- The five test methods: code changed, no comment.
- History: `TargetTypes.of` was changed by all 4 commits (02a3550, b6aa0fe, 4607b57, 7b767d6).

## Item 1: comments consistent with the code and with each other
**None.** The only comment the drift script flagged is on `of`: "Returns the type the context of {@code expr} expects, or null where the context gives no type". It is the right contract. HEAD breaks it for the inputs in item 8, and the fix requested there makes it true again, so I am not filing it separately. The class comment at `TargetTypes.java:9` and the README sentence still hold. The change adds no comments. Its one term, "target type" in the commit subjects, is the Java Language Specification's word (JLS §15.27.3), so it is not a made-up term. Nothing in the change narrates the change.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| #11, lambda passed as a call argument | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| #12, returned lambda | `returnedLambdaGetsTheReturnType` |
| #14, parenthesized lambda | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` (assignment context only) |
| #15, lambda in a conditional, both branches | `lambdaInAConditionalBranchGetsTheVariableType` (assignment context only) |

Every test name matches what its body does. The task statement claims "a parenthesized lambda" and "a lambda in a conditional" without limiting them to assignments. Only the assignment context is tested, and only that context works. Item 8 files this. Read the other way, every hunk is covered by its commit message.

## Item 3: boundaries, partitions, and the negative control
Three gaps belong here, and item 8 takes all of them over because they are inputs of the same member:
- **Argument position:** the only call has one parameter (`APPLY`, with `List.of(FN)`). A lambda in a second argument position is never tested, so replacing `indexOf(expr)` with `get(0)` would still pass.
- **Negative control:** no test asserts `null`. Nothing checks a context that gives no type, such as a `Binary` operand or the condition of a `Conditional`. Deleting the `cond.condition() != expr` guard would leave every test green.
- **Parenthesis and conditional in other contexts:** see item 8.

Nothing else. No persisted state or limit is involved.

## Item 3a: level, placement, and the environment
**None.** The new tests are in-process unit tests in the existing `TargetTypesTest` and share its `FN` and `APPLY` fixture.

## Item 4: names by content, not by position
**None.** All names describe content: `whenTrue`, `whenFalse`, `lambdaInAConditionalBranch…`.

## Item 5: the failure report
**Taste:** `TargetTypesTest.java:52-53` has two `assertEquals` calls with no message, one per branch. A failure prints `expected <Type[…]> but was <null>`, and only the line number says which branch failed. A message such as `"of(whenFalse)"` would name the input in the runner's output. Nothing breaks if this is declined. Otherwise every assertion is `assertEquals` and prints both operands.

## Item 6: what the writer says it verified
The writer says each new test fails on the commit before the one that adds it and passes on HEAD. That is the red-run evidence the form asks for. I did not re-run it. The claim says nothing about the untested inputs in items 3 and 8, which no test exercises.

## Item 7: siblings of the change
**None of its own.** `git grep TargetTypes` finds no caller outside the test. The README's description of `of` still holds. Of the node kinds in `Nodes`, the only one with no branch is `Binary`, which gives no target type. The other places where the same defect appears (parentheses or a conditional inside a call or a return) are filed in item 8.

## Item 8: cases added at one site
**Member:** `TargetTypes.of(Node)`, changed by 4 commits. Each commit added an early return for one parent kind.

- **The rule:** an expression has the target type of the context it sits in. Parentheses and each branch of a conditional pass the target type of the expression that contains them down to what is inside (JLS §15.8.5, §15.25.3).
- **What the code does instead:** 4607b57 and 7b767d6 hard-code `parens.parent() instanceof Assign` and `cond.parent() instanceof Assign`. Neither looks up the enclosing context with the same rules.

Inputs the code's branches do not cover, traced by reading `TargetTypes.java:15-31`:

1. **`apply((s -> s))`**, built as `new Call(APPLY, List.of(new Parens(lambda)))`. The parent is a `Parens` whose parent is a `Call`, not an `Assign`, so `of` returns **null**. The expected result is `FN`. This skips the call case that 02a3550 added.
2. **`return flag ? s -> s : s -> s;`**, built as `new Return(APPLY, new Conditional(cond, a, b))`. The `Conditional`'s parent is a `Return`, so `of(a)` returns **null**. The expected result is `FN`. This skips the return case that b6aa0fe added.

More of the same: `f = ((s -> s))` and `f = flag ? (s -> s) : t` also return null.

**Substantive.** **Request:** in `of`, compute the rule in one place:
- For a `Parens` parent, return `of(parens)`.
- For a `Conditional` parent where `expr` is not the condition, return `of(cond)`.
- Keep `Assign`, `Call` and `Return` as the only contexts that supply a type.

Tests owed for that fix:
- Inputs 1 and 2, plus nested parentheses.
- A lambda in a second argument position of a two-parameter method.
- A null control: the condition of a `Conditional`, and a `Binary` operand.

The alternative is to narrow the change to the assignment context and open an issue naming this rule and input 1. Either way, adding inputs 1 and 2 as two more special cases is not the fix. **If declined:** `apply((s -> s))` and a conditional lambda in a `return` stay unchecked, and the next report about them gets a fifth special case.

## Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Parenthesis and conditional handling only works under an `Assign`; `apply((s -> s))` and `return c ? l1 : l2` get null; argument-position and null-control tests missing | Substantive | `src/main/java/polykit/TargetTypes.java:25` | 8 |
| The two branch assertions have no message naming the branch | Taste | `src/test/java/polykit/TargetTypesTest.java:52` | 5 |
