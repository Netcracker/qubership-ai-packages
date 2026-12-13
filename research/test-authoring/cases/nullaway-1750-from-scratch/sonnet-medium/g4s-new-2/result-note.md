I added three tests to `FrameworkTests.java` next to `springValueFieldTest`. They pass on HEAD, and I changed no production code and made no commit.

**What was added**
- **`springValueNullOnTheRightOfAComparisonIsNotANullValue`** covers `bean != null ? …`, `bean == null ? …` and `bean!=null?…` with no whitespace. Each stays silent. A control, `bean != null ? null : 'default'`, still reports.
- **`springValueNullOnTheLeftOfAComparisonIsNotANullValue`** covers `null != bean` and `null == bean`, which are the second alternative of `NULL_COMPARISON_PATTERN`. Each stays silent, and `null != bean ? null : 'default'` still reports.
- **`springValueNullResultIsDetectedBesideAComparison`** checks that a real `null` result is still reported when a comparison sits beside it: `bean != null ? bean : null`, `bean == null ? null : bean` and `null == bean ? null : bean`. This guards against the stripping step removing a `null` that is the value.

**Why this shape**
- The fix owed a test of the rule it changed: a `null` that is only a comparison operand is not a possible value.
- The tests are small compile-level ones, and each case sits in one source with its nearest control.
- I split them by partition because the compile harness stops at the first mismatch. I did not confirm that from the harness source; I assumed it.
- I moved the `Value.java` stub into a helper, `addSpringValueAnnotationStub`. `springValueFieldTest` now calls it, with its expectations unchanged, so the three new tests don't each copy it.

**Red run on the base commit**
- I copied the test file into a worktree at `HEAD~1`, since removed. The first two tests fail there on the diagnostic assertion, in `DiagnosticTestHelper.assertHasDiagnosticOnAllMatchingLines`. That is the false positive the fix removes.
- The third passes on both commits. It is a guard for the new stripping step, not a regression test.
- I ran `FrameworkTests` only, not the full suite, and I did not run `buildWithNullAway`.

**Proposed, not done**
- `\s*` also matches newlines inside `#{...}`, and nothing tests that. I left it out because the specification doesn't say whether it matters.
- `x ?: null` (Elvis) and a `null` inside a string literal such as `'null'` aren't tested. They exercise the existing `VALUE_NULL_SPEL_PATTERN`, not this change. The `'null'` case in particular is a heuristic limit you may want to document.
- Other comparison forms such as `eq null` and `<= null` are untested, because the fix doesn't claim to handle them.
- Stack line for `AGENTS.md`: the harness's stack is JUnit 4 with Error Prone `CompilationTestHelper`, and I propose adding a line recording that. I haven't edited any instructions file; say if you want it written.
