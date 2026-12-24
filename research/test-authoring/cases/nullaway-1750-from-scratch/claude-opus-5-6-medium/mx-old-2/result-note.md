I added one test for the SpEL fix. It fails on the commit before the fix and passes now. `:nullaway:test` and `:nullaway:buildWithNullAway` both pass. I didn't change production code or commit anything.

## Message for the pull request author

**Added:** `FrameworkTests.springValueFieldIsReportedOnlyWhenNullCanBeTheResultOfItsSpel`, next to `springValueFieldTest`. It covers the whole rule, not only the expression from the description: an operand of `==` or `!=` doesn't count as a possible `null` value, but a `null` result still does.

- **Fields that must not be reported:**
  - `!= null`, `== null`, `null !=` and `null ==`
  - a comparison without spaces (`app.name!=null?…`)
  - two comparisons joined by `&&`
  - a comparison inside a placeholder default, `${app.name:#{…}}`
- **Fields that must still be reported:** the four operator forms and the placeholder default, each with a branch that returns `null`. These catch a fix that silences every expression containing a comparison.

All of these are in one compiled source because a failure prints every diagnostic with its field name. The test uses the real Spring `@Value`, which is already on the test classpath, so it needs no stub.

**Checked that it can fail:** on the parent commit, all seven fields that should be silent are reported. I also broke the fix in five ways in a scratch copy, and the test failed each time:
- matching `null` only on the right
- matching only `!=`
- requiring whitespace around the operator
- stripping only the first comparison
- never reporting

**Proposed, not done:**
1. **`eq` and `ne` still give the same false positive.** SpEL accepts these as spellings of `==` and `!=`, but `NULL_COMPARISON_PATTERN` doesn't match them. `#{app.name ne null ? app.name : 'default'}` and `#{app.name eq null ? 'default' : app.name}` still match as possibly null, as they did before the fix. I'd extend the pattern here or in a follow-up, with a field for each in this test. SpEL ignores case for these operators, so the pattern should too.
2. **The quoted string `'null'` still counts as null**, for example in `#{app.name ?: 'null'}`. This isn't new and is outside this fix. However, the Javadoc on `VALUE_NULL_SPEL_PATTERN` says string literals containing those letters are excluded, and this commit removed its note about possible false positives. I'd restore that note.
