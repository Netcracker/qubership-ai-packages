**Final review of `bbceff5..HEAD`** (the change to `SpringHandler.containsNullSpELExpression` and its tests in `FrameworkTests`)

I loaded `final-review`, `test-authoring` and `english-developer-style` from the skills directory. `test-authoring` was truncated at line 540 of 981, so §8 onward was not read; the items below use only the parts I read. No `javadoc-authoring` skill exists in that directory, so doc-comment checks use the skill's own item 1 and `english-developer-style` §4 and §5. The drift script ran. The task statement is the PR description you quoted. I did not run the build or the tests.

### Item 1: comments consistent with the code and with each other

Drift output:
- `SpringHandler @14`: tagged `code-changed, comment-unchanged`. The class comment ("Handler for constructs from the Spring framework") is still true. This looks like a parse artifact.
- `shouldSkipFieldInitializationCheck`: tagged `comment-changed`, but only its line number moved. Its comments are still true, including the `FieldSkipResult.YES` explanation.
- `containsNullSpELExpression`: `comment-added`. The Javadoc stands alone, and the first sentence states the result. Its `@return` matches the body. It makes no claim beyond the equality-comparison rule.
- No comment narrates the change with `now`, `no longer` or `used to`.
- No term is coined. `comparison` and `operand` are ordinary words, and `standalone token` comes from the base Javadoc.

Findings:
- **F1, substantive: the inline comment restates the constant.** `SpringHandler.java:67-68` says "Strip null occurrences that are only used in equality comparisons (e.g., != null, == null)". The Javadoc of `NULL_COMPARISON_PATTERN` (lines 28-32) and of the method (54-59) already say this. The comment adds no reason specific to this call site. Cut the first sentence. Keep the reason: a `null` that is left over after stripping may be the value of the expression.
- **F2, substantive: the test comments use the writer's working words and restate the code.** `FrameworkTests.java`, new tests at about 3242-3300. `test-authoring` §7 forbids labelling an input with a role word and restating the name or rows.
  - "Boundary:" (3 places) and "(symmetric case)" (2 places) are role words. A reader of the test gains nothing from them.
  - "The heuristic correctly strips comparison-only nulls" repeats what the test name and the handler Javadoc say.
  - The "…(then-branch)" and "…(else-branch)" comments repeat the field names `nullInThenBranch` and `nullInElseBranch`.
  - Request: delete them. The field names and test names already carry the content.
- **F3, taste: the removed sentence.** The base Javadoc of `VALUE_NULL_SPEL_PATTERN` said "This is a heuristic match and may have false positives". The change deletes it. The caveat still holds, because quoted `'null'` and `foo(null)` are still flagged. The method Javadoc says "Heuristically", but the constant no longer does. I would keep the sentence. Leaving it out is also defensible.

### Item 2: claimed cases covered

| Claim (PR description) | Test |
| --- | --- |
| `#{someBean != null ? someBean.value : 'default'}` is no longer flagged | `springValueSpelWithNullInConditional` |
| Comparison with `null` as the left operand (`null !=`, `null ==`) | `springValueSpelNullComparisonLeftSide` (`nullOnLeftNeq`, `nullOnLeftEq`) |
| `null` as the value in the then-branch is still flagged | `springValueSpelNullAsReturnValue` (`nullInThenBranch`) |
| `null` as the value in the else-branch is still flagged | `springValueSpelNullAsReturnValue` (`nullInElseBranch`) |
| Plain `#{null}` and `${…:#{null}}` still flagged (existing behavior) | `springValueFieldTest` |
| The design reason, "second pass instead of one regex" | The conditional test fails if the single regex is restored. The then- and else-branch tests fail if all `null` is stripped. Both alternatives are covered. |

- Reading the claims the other way, the test refactor adds `addSpringValueAnnotationStub` and edits `springValueFieldTest` to use it. This is test scaffolding for the claimed tests, so it is claimed with them. `ANNOTATION_IMPORTS` and `RETENTION_RUNTIME` match the old inline stub.
- The deleted Javadoc sentence (F3) is not claimed anywhere.
- No command lines are added.
- Findings: none for the claimed cases themselves.

### Item 3: boundaries, partitions, and the negative control

- **F4, substantive: `== null` as the right operand is untested.** The new tests cover `!= null` on the right and both `null !=` and `null ==` on the left. The first alternative of `NULL_COMPARISON_PATTERN`, `[!=]=\s*\bnull\b`, is exercised only through `!=`. Changing `[!=]=` to `!=` in that alternative would pass every test. Request: a field such as `@Value("#{someBean == null ? 'default' : someBean.value}")`, silent.
- **F5, substantive: the `\s*` boundary is untested.** Every new input has exactly one space around the operator. Request: one silent input with no space (`someBean!=null`). If the expression has two comparisons, the second input could also use extra whitespace. A `\s*` changed to `\s+` would otherwise survive.
- **F6, substantive: the silent tests have no reporting control in the same source.** `test-authoring` §7, principle 3 says a case that expects nothing stands with a control that expects something, in one act's input, when the unit evaluates each input on its own. Fields in one compilation are such inputs, and `springValueFieldTest` already does this. `springValueSpelWithNullInConditional` and `springValueSpelNullComparisonLeftSide` hold only silent fields. Their controls sit in another test. Request: put a reporting field in the same source, or merge the tests (see also F4 and F5).
- Invalid or empty partitions: the empty `@Value("")` and a missing annotation value go through the existing `annotationValue == null` branch and are unchanged. A `${…}` placeholder with no `#{` returns false at the first check, and `${app.name}` in `springValueFieldTest` covers it.
- Heuristic hole, not requested: `#{foo(null)}` and `'null'` remain flagged. This follows from the heuristic and is not claimed by the PR.
- No pre-existing state, limits, or replaced mechanism are involved.
- Bug-fix rule: "a `null` that only appears as an operand of an equality comparison does not make the expression null". The axes are the operator (`==` and `!=`), the side (left and right), whether a value-`null` is also present (then or else branch), and the whitespace. The only gaps are those in F4 and F5. A test owed for the sibling axis of `null` as a method argument is not owed: the code still flags it, and the PR does not claim otherwise.

### Item 3a: level, placement, and the environment

none. The behavior is observable in one process through `CompilationTestHelper`. The new tests sit in `FrameworkTests` beside `springValueFieldTest` and share the extracted stub helper. No optional prerequisite is involved.

### Item 4: names by content

none. `springValueSpelWithNullInConditional`, `springValueSpelNullAsReturnValue` and `springValueSpelNullComparisonLeftSide` name their content. There are no ordinals or `see above` references.

### Item 5: the failure report

none. The tests use Error Prone `// BUG: Diagnostic contains:` markers, which print the expected text. There are no boolean assertions and no parameterized ids. The two fields in `springValueSpelNullAsReturnValue` carry distinct field names in their diagnostics.

### Item 6: what the writer says it verified

The change and the PR description state no red run on the base commit and no mutation verdict. By construction, the conditional test and `nullOnLeft*` would fail on base, since the single regex flags them. The then- and else-branch tests are controls that would pass on base. Their red-run evidence is not stated, so the writer should state it.

### Item 7: siblings of the change

- `containsNullSpELExpression` has one caller, `shouldSkipFieldInitializationCheck` (checked with `git grep`). It is the only user of the two patterns, so there are no other call sites.
- No other file in the repository mentions SpEL or `@Value` handling outside `SpringHandler` and tests (`git grep`). No docs page lists the heuristic.
- No set grew. `CHANGELOG.md` is not updated, and this repository does not update it per change.
- The comparison strip runs on the whole annotation string, not just inside `#{…}`. That is harmless, because `VALUE_NULL_SPEL_PATTERN` still decides on the stripped text.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The inline comment restates `NULL_COMPARISON_PATTERN`'s Javadoc | Substantive | `SpringHandler.java:67` | 1 |
| Test comments use role words ("Boundary", "symmetric case") and restate field names | Substantive | `FrameworkTests.java:3242-3300` | 1 |
| The removed "heuristic, may have false positives" sentence leaves a pattern comment that reads as exact | Taste | `SpringHandler.java:20-24` | 1 |
| `== null` as the right operand has no test | Substantive | `FrameworkTests.java:3242` | 3 |
| The `\s*` boundary (`!=null`, extra whitespace) is untested | Substantive | `FrameworkTests.java:3242` | 3 |
| The silent tests lack a reporting control in the same source | Substantive | `FrameworkTests.java:3242`, `3282` | 3 |
| No red-run or mutation evidence stated | Substantive | change as a whole | 6 |

I could not check that the diagnostic text in the new tests matches what NullAway prints. It is the same wording as the existing `spelNullValue` marker, but I did not run the tests.
