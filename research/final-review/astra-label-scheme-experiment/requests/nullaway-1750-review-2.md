## Comments consistent with the code and with each other

- Restore the limitation in the `VALUE_NULL_SPEL_PATTERN` Javadoc at `SpringHandler.java:21`. The pattern sees word boundaries, so it matches the quoted string in `#{'null'}`. Describe the textual match and limit the claim about string literals to text outside a SpEL fragment.
- Describe the actual scope of the comparison filter at `SpringHandler.java:29`, `:55`, and `:67`. The pattern matches text adjacent to symbolic equality operators, including inside quoted strings. The helper's `@return` currently reads like a statement about what SpEL can evaluate to. State that the result is based on a remaining textual match and keep the inline comment only if it explains why the second scan is needed. Align the examples and the contract with the resolution under Item 7. See `english-developer-style` §4 and §7, “Javadoc, docstrings, code comments.”

## Claimed cases covered

| Claim | Test |
| --- | --- |
| `null` used only as the right operand of `!=` in a ternary condition permits Spring initialization. | `FrameworkTests.springValueSpelWithNullInConditional` |
| A genuine `null` in the then or else branch still yields an uninitialized-field diagnostic, even with a comparison in the condition. | `FrameworkTests.springValueSpelNullAsReturnValue` checks both fields and names both in the expected diagnostics. |
| `null` on the left of either symbolic equality operator permits Spring initialization. | `FrameworkTests.springValueSpelNullComparisonLeftSide` |
| The initial check recognizes direct `#{null}` and a property placeholder defaulting to `#{null}`, and Spring still initializes fields with ordinary property placeholders or plain literals. | `FrameworkTests.springValueFieldTest` |
| Plain literal annotation text containing the letters `null` stays eligible for Spring initialization. | No test uses that text. Add `@Value("null")` to `springValueFieldTest` at `FrameworkTests.java:1859`. The current literal is `"'literal'"`. See `test-authoring` §4. |

The quoted title and description were checked against the supplied review range, `bbceff5..f1ab72a`. Their general comparison-only claim has the counterexamples in Item 7. If the implementation remains limited, narrow the title and description to the forms the patch handles. No separate PR merge base was supplied, so the independent PR diff is unknown. The reviewed diff has no additional behavior or dependency change beyond the Spring check and its tests. The commit describes a two-commit development sequence, and the supplied range contains its single squash commit.

## Boundaries, partitions, and the negative control

- The rule is that a comparison operand alone should not trigger an uninitialized-field diagnostic, while an explicit `null` result should. The axes are the operand side and operator spelling, token separation, and the presence and role of other `null` tokens. The then and else cases at `FrameworkTests.java:3268` are negative controls that should produce the same diagnostics on the base. `springValueFieldTest` also covers a bare `#{null}` and a nullable field. Add right-hand `==` with `#{someBean == null ? 'default' : someBean.value}` and zero whitespace with `#{someBean!=null ? someBean.value : 'default'}` to exercise the uncovered operator and spacing partitions. Add `@Value("")`, a nonstandalone occurrence such as `#{'nullify'}`, and an unterminated fragment such as `#{null` to exercise the empty input and the word and fragment boundaries independently. See `FrameworkTests.java:3242` and `test-authoring` §4. Item 7 covers inputs that still show the original false positive.

## Level, placement, and the environment

None. All three new tests use the in-process compilation harness, share the Spring annotation stub with the existing `FrameworkTests.springValueFieldTest`, and require no Spring installation.

## Names by content, not by position

None. The test and field names identify the expression case, operand side, or ternary branch.

## The failure report

None. The harness reports unexpected diagnostics and matches expected diagnostics by source location and field name.

## What the writer says it verified

The commit says the first development commit added a test demonstrating the false positive. It records neither a red run on `bbceff5` nor a mutation verdict. Record the base failure and fixed result for `FrameworkTests.springValueSpelWithNullInConditional` at `FrameworkTests.java:3242`, or the result of disabling comparison filtering. See `test-authoring` §1 and §10.

## Siblings of the change

- At `SpringHandler.java:34`, `#{null == null ? 'same' : 'different'}` still triggers the false positive. The match consumes the first `null` and the operator, leaving the second `null` for the final scan. `#{someBean != (null) ? someBean.value : 'default'}` also still warns because the opening parenthesis prevents a match. The same happens with the textual equality operator in `#{someBean eq null ? 'default' : someBean.value}`. These inputs use `null` only in comparisons on both the base and the reviewed implementation. Fix the classification and add named regression coverage, or record the deferred inputs as open defects and narrow the claim as described in Item 2. See `test-authoring` §4.

`git grep` found one caller of `containsNullSpELExpression`, the Spring override at `SpringHandler.java:46`. `Handlers.java:89` registers that override through `CompositeHandler.java:386`, and the Jakarta persistence override applies its own persistence rules. The other caller of `NullabilityUtil.getAnnotationValue(AnnotationMirror)` is its method-annotation overload, reached by `ContractUtils.java:147` to read contract strings. Annotation extraction does not classify SpEL. The stub helper has four callers, all in the reviewed tests. The search found no other production SpEL classifier or current documentation stating the old rule.

## Cases added at one site

None. The drift history found no production member changed by three or more commits. The reviewed range has a single commit.

| Finding | File and line | Item |
| --- | --- | --- |
| The fragment pattern's Javadoc overstates how it distinguishes string literals | `SpringHandler.java:21` | 1 |
| The comparison filter's comments overstate the textual heuristic | `SpringHandler.java:29`, `:55`, `:67` | 1 |
| The test for plain literal annotation text omits the claimed `null` spelling | `FrameworkTests.java:1859` | 2 |
| Operator, spacing, and fragment boundary coverage is incomplete | `FrameworkTests.java:3242` | 3 |
| The base failure or mutation verdict is unrecorded | `FrameworkTests.java:3242` | 6 |
| Comparison-only `null` still warns with two null operands, parentheses, or a textual operator | `SpringHandler.java:34` | 7 |

The checkout had no `javadoc-authoring` skill, so I checked the Javadocs against the code and the review form. The review was static as requested.
