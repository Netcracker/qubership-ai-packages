# Final review: `3d482ce..HEAD` (#11, #12, #14, #15)

Inputs used: the diff, the issue text you quoted, the four commit messages, both outputs of `comment-drift.py`, and the writer's statement. This is not a pull request, so no title, description or merge base was involved. There was no previous report. Loaded skills: `test-authoring` and `english-developer-style`. The repository has no copy of `javadoc-authoring`, so the doc-comment checklist of item 1 was not run. That is noted at the end.

## Item 1: comments consistent with the code and with each other

none. The drift script lists one comment that changed code left alone: `TargetTypes.of(Node)` @14, "Returns the type the context of `expr` expects, or null where the context gives no type." It is still true of every new branch. The class comment (`TargetTypes.java:9`) and `README.md:3` say nothing that the change contradicts. The change adds no inline comments and no doc comments, and it introduces no terms. No added expression would be misread without a comment: `cond.condition() != expr` and `call.args().indexOf(expr)` read plainly.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| Lambda passed as a call argument, `apply(s -> s)` | #11, 02a3550 | `lambdaPassedAsAnArgumentGetsTheParameterType` |
| Returned lambda, `return s -> s;` | #12, b6aa0fe | `returnedLambdaGetsTheReturnType`. Its fixture cannot tell the return type from the parameter type; see item 8 |
| Parenthesized lambda, `f = (s -> s);` | #14, 4607b57 | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` |
| Lambda in a conditional, both branches, `f = flag ? s -> s : s -> s + "!";` | #15, 7b767d6 | `lambdaInAConditionalBranchGetsTheVariableType`, which asserts both `whenTrue` and `whenFalse` |

The issue claims more than the tests show. It says "a parenthesized lambda" and "a lambda in a conditional" in general, but the fix handles them only inside an assignment. That gap belongs to the member that item 8 takes over, and it is filed there. Read the other way, every hunk is claimed by its commit. The change adds no commands.

## Item 3: boundaries, partitions, and the negative control

All of this item's inputs are on `TargetTypes.of`, which item 8 takes over. See item 8 for:
- the unguarded `condition() != expr` check;
- the single-argument `Call`;
- the `Return` fixture whose return type equals its parameter type;
- the missing null control.

No earlier state or limits are involved.

## Item 3a: level, placement, and the environment

none. Every new test is small and in-process, runs through `TargetTypes.of`, and sits in `TargetTypesTest` beside the existing assignment test, sharing `FN` and `APPLY`. None of them needs an optional environment.

## Item 4: names by content, not by position

none. The test names state the context and the type they expect. The locals are named `whenTrue` and `whenFalse`, after their content, not their position.

## Item 5: the failure report

none substantive. Every assertion is `assertEquals(expected, actual)`, in JUnit order, with no boolean wrapping and no parameterized index ids.

**Taste:** `TargetTypesTest.java:52-53` runs two hard assertions. If `whenTrue` fails, the report never shows whether `whenFalse` passed. `assertAll` would report both (`test-authoring` §7, *Several assertions on one behavior report together*).

## Item 6: what the writer says it verified

The red-run evidence is stated: "Each new test fails on the commit before the one that adds it and passes on HEAD." I did not run anything. Reading each test against its parent commit supports the claim: every new shape fell through to `return null` before its commit. No mutation verdict is stated, and the guards named in item 8 are exactly what such a run would catch.

## Item 7: siblings of the change

Nothing in `src/main` calls `TargetTypes.of`. Outside the tests, `git grep` finds only `README.md:3`, which is still accurate. The only other node kind is `Binary`, and its operand is not a context that gives a type, so `null` is right there. The sibling contexts this change misses are wrappers around the contexts it handles. Item 8 owns those and files them.

## Item 8: cases added at one site

**`TargetTypes.of(Node)`: finding.** `--history` lists four commits on this member: 02a3550, b6aa0fe, 4607b57 and 7b767d6.

1. **Pattern.** Each commit adds one more early return to the same decision, "which node kind is the parent". 4607b57 and 7b767d6 each add a wrapper kind (`Parens`, `Conditional`) as a special case under one fixed outer context: `parent() instanceof Assign`.
2. **Property.** A lambda gets the target type of the nearest enclosing context that gives one: an assignment, a call argument, or a return. Parentheses and the branches of a conditional pass the outer target type through. This is JLS §15.8.5 and §15.25.3, the same rule the issue relies on.
3. **Two inputs the list does not name:**
   - `apply((s -> s))`: `new Call(APPLY, List.of(new Parens(lambda)))`. The parent is `Parens`, and `parens.parent()` is a `Call`, not an `Assign`, so `of` returns **null**. The property gives `FN`.
   - `return flag ? s -> s : t -> t;`: `new Return(APPLY, new Conditional(cond, a, b))`. The parent is `Conditional`, and `cond.parent()` is a `Return`, so `of` returns **null**. The property gives the return type.

   Other inputs fail the same way: `f = ((s -> s))`, with nested `Parens`, and `f = (flag ? s -> s : t -> t)`, a `Conditional` under `Parens`.
4. **Decision: a substantive finding.** These inputs bypass the cases from 4607b57 and 7b767d6, and through them the contexts from 02a3550 and b6aa0fe.

   **Request:** compute the property in one place. When the parent is a `Parens`, or a `Conditional` and `expr` is not its condition, return `of(parent)`. Otherwise, read the type from the immediate `Assign`, `Call` or `Return`. The `Assign` special cases from 4607b57 and 7b767d6 fold into that recursion. The alternative is to narrow #14 and #15 to assignments and open an issue that names the property and `apply((s -> s))`. Adding `Parens`-in-`Call` and the like as further cases is not a remedy.

**Tests owed for that fix** (`test-authoring` §4, the rule the bug broke and its axes). These are also the item 3 inputs this item takes over:
- **Wrappers inside each context:** parentheses and a conditional inside an assignment, a call and a return. Add one nested wrapper, `((s -> s))` or a conditional inside parentheses.
- **The condition operand gets null.** A lambda as the `Conditional`'s condition should give `null`. Today nothing tests `cond.condition() != expr` (`TargetTypes.java:28`): deleting it leaves every test green.
- **A context that gives no type gets null.** For example, a lambda as a `Binary` operand. No test covers `null`, the second outcome in the method's own comment.
- **The second argument of a call.** Use a `Method` whose two parameters have different types, and pass the lambda as the second argument. With one argument, the mutation `paramTypes().get(0)` passes (`TargetTypes.java:20`, `TargetTypesTest.java:29`).
- **A return type that differs from the parameter types.** `APPLY` has `paramTypes == [FN]` and `returnType == FN`, so `returnedLambdaGetsTheReturnType` (`TargetTypesTest.java:36`) also passes if the code reads `paramTypes().get(0)`. Give the `Return` test a method whose return type is distinct.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `of` handles parentheses and conditionals only inside an assignment, so `apply((s -> s))` and `return c ? s -> s : t -> t` get null. The `condition() != expr` guard, the argument index, the return type and the null outcome are untested | Substantive | `TargetTypes.java:25-28`, `TargetTypesTest.java:29,36` | 8 |
| Two hard assertions in the conditional test; `assertAll` would report both | Taste | `TargetTypesTest.java:52-53` | 5 |

I could not run the doc-comment review checklist in item 1: the skills directory has no `javadoc-authoring`, and you said not to load any other copy.
