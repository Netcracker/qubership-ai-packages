**1. Comments Consistent With the Code and With Each Other**

**Substantive.** The unchanged Javadoc at `src/main/java/polykit/TargetTypes.java:13` promises the context’s type, or `null` when the context supplies none. The nested examples in Item 8 have a target type but return `null`; a call argument with no corresponding parameter instead throws at `src/main/java/polykit/TargetTypes.java:20`. `README.md:3` makes the same broad promise. Make the implementation honor that contract, or state any intentional limits in both places. No comments were added or rewritten, and the added test names introduce no coined terms (`english-developer-style` §4a).

**2. Claimed Cases Covered**

The issue and commit examples each have a named test for the direct form:

| Claimed case | Test |
| --- | --- |
| #11: call argument gets the parameter type | `lambdaPassedAsAnArgumentGetsTheParameterType` — `src/test/java/polykit/TargetTypesTest.java:27` |
| #12: returned lambda gets the return type | `returnedLambdaGetsTheReturnType` — `src/test/java/polykit/TargetTypesTest.java:34` |
| #14: parentheses preserve the assignment target type | `parenthesizedLambdaInAnAssignmentGetsTheVariableType` — `src/test/java/polykit/TargetTypesTest.java:41` |
| #15: both conditional arms get the assignment target type | `lambdaInAConditionalBranchGetsTheVariableType` — `src/test/java/polykit/TargetTypesTest.java:48` |

No unclaimed hunk, documented command, or additional test-class claim. The broader context combinations are filed in Item 8. No PR title, description, or designated PR merge base was supplied.

**3. Boundaries, Partitions, and the Negative Control**

No separate finding: Item 8 owns the missing boundaries and controls. The existing direct-assignment test at `src/test/java/polykit/TargetTypesTest.java:20` checks an unaffected positive case, not the absence of a target type.

**3a. Level, Placement, and the Environment**

None. The new cases sit beside the existing assignment test and exercise `TargetTypes.of` directly through in-memory nodes, with no external prerequisites.

**4. Names by Content, Not by Position**

None. The names identify expression roles and expected outcomes; `whenTrue` and `whenFalse` identify the roles of the conditional arms, not their order in the test.

**5. The Failure Report**

**Substantive.** The assertions at `src/test/java/polykit/TargetTypesTest.java:52` print expected and actual types, but the true-arm failure prevents the false-arm check from running. Use separately named tests or parameterized cases named for each arm so both failures can be reported in one run (`test-authoring` §7, *Related cases*).

**6. What the Writer Says It Verified**

The writer reports that each new test fails against the parent of the commit that adds it and passes on `HEAD`. Static inspection agrees: each parent lacks the branch needed by its new fixture and falls through to `null`. No run output was supplied, and I did not build or run the tests.

**7. Siblings of the Change**

None outside Item 8. `git grep` found six `TargetTypes.of` calls, all in `TargetTypesTest`: the assignment, call, return, parentheses, and two conditional-arm checks listed in Item 2 or 3. The context accessors have no other production callers that resolve target types; the `adopt` calls in `src/main/java/polykit/Nodes.java:30` only set parent links. No separate text claims the old assignment-only behavior.

**8. Cases Added at One Site**

**Substantive.** Both drift checks ran. The history check identified one member: `TargetTypes.of(Node)` gained one case in each of `02a3550`, `b6aa0fe`, `4607b57`, and `7b767d6`. The rule is that an assignment, argument slot, or return supplies the expected type, and parentheses and conditional result arms pass that type through. Two source traces at `HEAD` show where the cases fail to compose:

| Input | Expected | What `HEAD` does |
| --- | --- | --- |
| `apply((s -> s))` | The type of the corresponding parameter | Returns `null`: the parentheses case from `4607b57` requires an `Assign`, so the argument case from `02a3550` never sees the enclosing `Call`. |
| `return flag ? s -> s : s -> s + "!";` | The enclosing method’s return type for both arms | Returns `null` for both: the conditional case from `7b767d6` requires an `Assign`, so the return case from `b6aa0fe` never sees the enclosing `Return`. |

Resolve the expected type once from the enclosing value position, passing it through parentheses and conditional result arms rather than adding another case for each combination. Keep the four direct examples and add the two above plus a nested-wrapper case such as `f = ((s -> s))`. Under `test-authoring` §4, also cover these axes:

- **Argument position and signature:** use distinct parameter and return types, and check both ends of a multi-parameter call. The current single-parameter fixture at `src/test/java/polykit/TargetTypesTest.java:17` lets a parameter/return mix-up pass both tests.
- **Missing parameter:** check an extra argument and a lambda argument to a zero-parameter method. Neither has a matching parameter; `src/main/java/polykit/TargetTypes.java:20` throws instead of returning `null`.
- **No target to inherit:** add base-green controls for a parenthesized lambda with no enclosing target and for the condition of an assigned conditional, which must not inherit the arms’ target type.

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The unchanged target-type contract does not match the implementation | Substantive | `src/main/java/polykit/TargetTypes.java:13` | 1 |
| A true-arm failure hides the false-arm result | Substantive | `src/test/java/polykit/TargetTypesTest.java:52` | 5 |
| Target-type cases do not compose across enclosing contexts | Substantive | `src/main/java/polykit/TargetTypes.java:25` | 8 |

The supplied skill directory did not contain `javadoc-authoring`, and `sb search` could not open its index in the read-only sandbox; I checked the Javadoc against the code and used `git grep` for the sibling search.
