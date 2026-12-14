## 1. Comments consistent with the code and with each other

**Substantive.** `TargetTypes.java:13` promises `null` when the context supplies no type. The new lookup at line 20 throws `IndexOutOfBoundsException` for an argument past the end of the formal parameter list. The public `Call` constructor at `Nodes.java:49` accepts that tree. For example, construct a method with zero parameters and pass it a lambda. Check for a matching formal parameter before indexing and test that this argument yields `null`. Otherwise a caller checking an incomplete or malformed call gets an exception when it asks whether the argument has a target type.

## 2. Claimed cases covered

| Issue and isolated example | Test in `TargetTypesTest.java` |
| --- | --- |
| #11 · Lambda passed as an argument | `lambdaPassedAsAnArgumentGetsTheParameterType` (27) |
| #12 · Returned lambda | `returnedLambdaGetsTheReturnType` (34) |
| #14 · Parenthesized lambda on the right-hand side of an assignment | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` (41) |
| #15 · Lambdas in both branches of a conditional on the right-hand side of an assignment | `lambdaInAConditionalBranchGetsTheVariableType` (48) |

The four commit messages and the issue statement agree on these examples. Item 8 covers where the contexts combine. The diff adds the four implementations and their tests. The review brief supplied the branch base. It supplied no pull request title, description, or designated pull request merge base.

## 3. Boundaries, partitions, and the negative control

The rule is that a lambda receives the type supplied by its enclosing context. The axes are the source of that type, the lambda's role within the enclosing expression, and the nesting of parentheses and conditional branches. The existing direct-assignment test at `TargetTypesTest.java:20` exercises the old success path. Item 8 carries the missing propagation cases and negative controls. Item 1 covers the out-of-range argument.

## 3a. Level, placement, and the environment

None. All four tests sit beside the existing JUnit test, call the public `TargetTypes.of` method in process, and use only the in-memory node model.

## 4. Names by content, not by position

None. Each new test name identifies the expression context and the expected source of the type.

## 5. The failure report

**Taste.** The two assertions at `TargetTypesTest.java:52` and `:53` each print expected and actual types. The true-branch failure stops the false-branch check from running in the same test. Group them with JUnit's `assertAll` and label the branches if seeing both failures in one run would help diagnosis. Each failure already fails the test on its own. See `test-authoring` §7.

## 6. What the writer says it verified

The writer reports that each new test failed on the parent of the commit that added it and passed on HEAD. This was a source and history review, with no build or test run.

## 7. Siblings of the change

The six `TargetTypes.of` call sites are all in `TargetTypesTest.java` at lines 23, 30, 37, 44, 52, and 53. Direct assignment, call argument and return lookups obtain their type from the parent. The parenthesis and conditional test sites each exercise one level under an assignment. The changed method is the sole caller of the relevant accessors. `Node.adopt` is used by the assignment, call, return, parentheses, conditional, and binary constructors in `Nodes.java`; they already record the immediate parent. The missing behavior on composed paths is in the lookup and is filed in Item 8. `README.md:3` states the general contract and also applies to those paths.

## 8. Cases added at one site

**Substantive.** `TargetTypes.of(Node)` at `TargetTypes.java:14` gained one case in each of `02a3550` (call argument), `b6aa0fe` (return), `4607b57` (parentheses under assignment), and `7b767d6` (conditional branches under assignment). A lambda inside parentheses or a value branch of a conditional inherits the expected type of that enclosing expression, through every such level.

| Input traced through HEAD | Expected | Result from the code |
| --- | --- | --- |
| `f = ((s -> s));` with `f` of type `FN` | `FN` for the lambda | `null`. The inner `Parens` has a `Parens` parent, so it bypasses `4607b57`'s assignment check at line 25. |
| `return flag ? s -> s : s -> s + "!";` in a method returning `FN` | `FN` for both lambdas | `null` for both. The `Conditional` has a `Return` parent, so line 28 bypasses `7b767d6`'s assignment check and the lambda never reaches `b6aa0fe`'s return lookup. |

Compute the expected type in one lookup. Have parentheses and the conditional's value branches ask for the type of their enclosing expression. Resolve that type at the assignment value, matching call parameter, or return value. Otherwise ordinary combinations of the fixed contexts still leave the lambda untyped.

Keep the four explicit regressions. For the composed rule, cover the two examples above and a wrapped lambda at a later call argument whose formal type differs from the first parameter and the return type. Give the direct return fixture distinct parameter and return types as well. Add a root expression without a type source and the boolean condition of a conditional assigned to `FN` as negative controls for type propagation. Both paths currently yield `null`, including on the base by inspection. See `test-authoring` §4.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Unmatched argument throws where the lookup promises `null` | Substantive | `TargetTypes.java:13`, `:20` | 1 |
| Conditional branch failures can report together | Taste | `TargetTypesTest.java:52` | 5 |
| Contextual types are lost when supported expressions compose | Substantive | `TargetTypes.java:14`, `:25`, `:28` | 8 |

Both drift checks ran against the committed range. Caller and text searches used `git grep` to keep the review read-only, including tool caches.
