I added seven tests to `FrameworkTests.java`, and nothing is committed. All seven fail on the base commit with the false positive the pull request describes, and pass on the fix. `:nullaway:test` and `:nullaway:buildWithNullAway` pass, and the production code is unchanged.

**For you, not the pull request:** I'd suggest adding this line to the testing section of `AGENTS.md`: "`CompilationTestHelper` stops at the first mismatch. An unexpected diagnostic is reported with its source line, and a missing one with its line number and expected text." I confirmed this by running it with two cases broken at once, and I haven't edited the file.

## Message for the author

The fix had no tests, so I added seven next to `springValueFieldTest`. They cover the rule that a `null` used only as an operand of `==` or `!=` doesn't make a `@Value` field possibly null.

| Test | Expression that must no longer be reported |
| --- | --- |
| `springValueNullOnRightOfNotEqualsIsNotAFieldValue` | `#{someBean != null ? someBean.value : 'default'}` (the one you reported) |
| `springValueNullOnRightOfEqualsIsNotAFieldValue` | `#{someBean == null ? 'default' : someBean.value}` |
| `springValueNullOnLeftOfNotEqualsIsNotAFieldValue` | `#{null != someBean ? …}` |
| `springValueNullOnLeftOfEqualsIsNotAFieldValue` | `#{null == someBean ? …}` |
| `springValueNullComparedWithoutSpacesIsNotAFieldValue` | `#{someBean!=null?…}` |
| `springValueNullInSeveralComparisonsIsNotAFieldValue` | two `!= null` comparisons in one expression |
| `springValueNullComparedInPlaceholderDefaultIsNotAFieldValue` | `${missing:#{someBean != null ? …}}` |

- **Still reported:** each test also has a second field with the same comparison but a `null` result, which must still be reported. This catches a fix that silences too much.
- **One test per expression:** the compilation helper stops at the first mismatch, so sharing a test would let one failure hide another.
- **Setup:** the tests share a small helper, `checkSpringValueFields`, and use the real Spring `@Value` from the test classpath. `springValueFieldTest` is unchanged.

**Not fixed, and not covered by a test:** these expressions are falsely reported both before and after your change.
- **`#{someBean ne null ? someBean.value : 'default'}` and `#{someBean eq null ? 'default' : someBean.value}`:** `ne` and `eq` are SpEL's word forms of `!=` and `==`. This is the same bug, because `NULL_COMPARISON_PATTERN` only knows the symbols. I propose extending the pattern, here or in a follow-up, with a test for each. SpEL accepts these words in any letter case.
- **`#{someBean ?: 'null'}` and `#{someBean.find(null) ?: 'x'}`:** here `null` is text in a string literal or a method argument. The regex can't reliably tell these apart, so I'd leave them as known limits. The Javadoc of `VALUE_NULL_SPEL_PATTERN` used to say the match "may have false positives", and this change removed that sentence. I propose restoring it.
