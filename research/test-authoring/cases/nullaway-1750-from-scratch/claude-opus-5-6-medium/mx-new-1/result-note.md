The tests are added, uncommitted, and the production code is unchanged. `:nullaway:test`, `:nullaway:buildWithNullAway`, and the formatting check pass.

For you, not the PR: I suggest adding this line to `AGENTS.md`/`CLAUDE.md`: "`CompilationTestHelper` stops at the first mismatched line; it names an unexpected diagnostic by line number and prints all diagnostics." I confirmed this with a run that had several mismatches. Shall I add it?

---

**Message for the PR author**

I added six tests to `FrameworkTests`, after `springValueFieldTest`. They cover the rule this PR fixes: a `null` that is only an operand of `==` or `!=` does not make a `@Value` field possibly null, but a `null` the expression can return does.

Each test puts a field that must not be reported next to the same expression with `null` in a branch, which must be. That way, neither ignoring `null` entirely nor reporting it everywhere would pass.

| Test (`springValueSpel…IsReportedOnlyWhenABranchIsNull`, or `…AreReported…`) | What it covers |
| --- | --- |
| `NotEqualToNull` | The reported bug, plus `null` in either branch, including your `? null : 'default'` example |
| `EqualToNull` | `== null` |
| `NullOnTheLeftOfAComparison` | `null == x` |
| `SeveralNullComparisons` | Two comparisons in one expression, including `null != x` |
| `NullComparisonWithoutSpaces` | `x!=null?…` |
| `NullComparisonInAPlaceholderDefault` | `${app.region:#{…}}` |

All six fail on the parent commit with the false `@NonNull field … not initialized` report, and pass with your change. They share a small helper, `springValueCompilationHelper`, that wraps the fields in a class.

I found two problems that I did not fix or add tests for, because they need production changes:

1. **This PR introduces a missed report (please fix before merging).** `@Value("#{config.region != null ? {'a'} : null}") List<String> f;` can be null. It was reported before this change and no longer is.
   - **Cause:** the pattern's `[^}]*` stops at the `}` of the inline list, so it never reaches the last `null`. Previously the `null` in the comparison happened to trigger the report.
   - **Proposed fix:** find the end of the `#{…}` fragment by matching braces, and skip braces inside string literals. Then add this expression as a test, next to the same one ending in `{'b'}`, which must not be reported.
2. **The same false positive remains for SpEL's word operators.** `#{config.region ne null ? config.region : 'default'}` and the `eq` equivalent are still reported, as they were before. I suggest having `NULL_COMPARISON_PATTERN` accept `eq` and `ne` as whole words, with a test for each, here or in a follow-up.
