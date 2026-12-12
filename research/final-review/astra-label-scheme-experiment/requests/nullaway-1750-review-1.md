## 1. Comments consistent with the code and with each other

The Javadocs describe semantic SpEL operands and values, while the implementation matches annotation text. `VALUE_NULL_SPEL_PATTERN` matches `#{'null'}` and stops at the first `}`. `NULL_COMPARISON_PATTERN` matches the text `== null` even inside `#{'== null'}`. Restore the heuristic caveat and describe the lexical scope in the pattern and method Javadocs, including the `@return` clause. Align the inline explanation with that scope. [SpringHandler.java:21](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/nullaway-1750-review/session/nullaway/src/main/java/com/uber/nullaway/handlers/SpringHandler.java:21)

## 2. Claimed cases covered

| Claim | Test |
| --- | --- |
| Right-hand `!= null` used only in the condition gives no diagnostic | `springValueSpelWithNullInConditional` |
| A comparison plus a `null` result in either ternary arm gives the uninitialized-field diagnostic for that field | `springValueSpelNullAsReturnValue` |
| A left-hand `null` with `!=` or `==` gives no diagnostic | `springValueSpelNullComparisonLeftSide` |

Items 3 and 7 give counterexamples to the broader claims that nullable results remain detectable and that comparison-only uses are handled. The supplied PR heading and description were checked against the reviewed tree. The review base is the parent of `HEAD`. A separately identified PR merge base was unavailable. No unclaimed behavioral hunk was found in the commit diff.

## 3. Boundaries, partitions, and the negative control

The rule is that a comparison-only `null` should leave the field initialization check skipped, while a `null` that can be returned should keep the check active. Relevant axes are the comparison operator and operand position, the presence and location of a returnable `null`, and the expression and token boundaries. The mixed-operand-and-result fixtures and the pre-existing `#{null}` and `${missing:#{null}}` fixtures are base-green controls by inspection. The existing fixture also covers an ordinary property placeholder and a plain string.

- **The patch can suppress a real warning.** With `@Value("#{someBean != null ? '}' : null}")`, the first match on the base finds the comparison operand before the quoted `}`. On `HEAD`, stripping that operand leaves the returnable `null` beyond the first `}`, where the second regex scan cannot see it. A nested brace has the same effect in `#{someBean != null ? {'default'}[0] : null}`. Preserve the diagnostic across literal and nested braces and add both regression inputs. `test-authoring` §4. [SpringHandler.java:63](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/nullaway-1750-review/session/nullaway/src/main/java/com/uber/nullaway/handlers/SpringHandler.java:63)
- **Coverage gaps remain even for simple inputs.** Add a right-hand `==` case without spaces, such as `@Value("#{someBean==null}")` on a `Boolean` field, and cases for an empty annotation value, `null` outside a SpEL fragment, and an identifier containing `null`, such as `#{someBean.nullValue}`. These exercise the other operator on the right and the empty, fragment, and token boundaries. `test-authoring` §4. [FrameworkTests.java:1848](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/nullaway-1750-review/session/nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java:1848)

## 3a. Level, placement, and the environment

none. The tests exercise the normal handler path through the existing in-process javac fixture, share the `@Value` annotation stub, and require no Spring service.

## 4. Names by content, not by position

none. Test methods and field names identify the expression or the syntactic role of `null`. There are no ordinal case identifiers.

## 5. The failure report

`springValueSpelNullAsReturnValue` combines two independently expected diagnostics in one compilation. The pinned Error Prone 2.50.0 `DiagnosticTestHelper.assertHasDiagnosticOnAllMatchingLines` asserts each expected marker inside its loop. If both warnings disappear, the first failed assertion names only its field. Give the then- and else-arm expectations separately named tests using the shared fixture. `test-authoring` §7. [FrameworkTests.java:3260](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/nullaway-1750-review/session/nullaway/src/test/java/com/uber/nullaway/FrameworkTests.java:3260)

## 6. What the writer says it verified

The commit message describes adding a reproducer before the fix. It records neither a failed base run nor a mutation verdict. The behavior above was traced from source and the project tests were not run.

## 7. Siblings of the change

The sole direct caller of `containsNullSpELExpression` is `SpringHandler.shouldSkipFieldInitializationCheck`. `NullAway` and `CompositeHandler` route the check there, and `Handlers` registers it. The JPA handler reads persistence metadata, the other `getAnnotationValue` path extracts contract text, and the four callers of the new test stub only supply source. The documentation search found only the historical Spring support entry in `CHANGELOG.md`.

Other valid expression forms reach the same matcher and retain the base false positive. In `#{null == null ? 'yes' : 'no'}`, the match on `null ==` consumes the operator and prevents an overlapping match on `== null`. Parenthesized operands such as `#{someBean == (null) ? 'default' : someBean.value}`, textual `eq`/`ne`, and ordered comparisons such as `#{someBean > null ? 'yes' : 'no'}` also bypass the filter. Cover these comparison forms or narrow the PR wording and record the remaining inputs as open defects. `test-authoring` §4. [SpringHandler.java:33](/private/tmp/claude-501/s/680680811278/scratchpad/astra-exp/nullaway-1750-review/session/nullaway/src/main/java/com/uber/nullaway/handlers/SpringHandler.java:33)

## 8. Cases added at one site

none. The history drift report is empty and the reviewed range contains one commit.

| Finding | File and line | Item |
| --- | --- | --- |
| Comments overstate the regex’s understanding of SpEL | `SpringHandler.java:21`, `:29`, `:55`, `:67` | 1 |
| Stripping a comparison operand can hide a nullable result after `}` | `SpringHandler.java:63` | 3 |
| Simple comparison, empty value, fragment, and token cases are missing | `FrameworkTests.java:1848`, `:3242`, `:3282` | 3 |
| One missing diagnostic masks the other expected diagnostic | `FrameworkTests.java:3260` | 5 |
| Other comparison forms retain the false positive | `SpringHandler.java:33` | 7 |

The checkout’s skill set lacks `javadoc-authoring`, so its separate checklist was unavailable.
