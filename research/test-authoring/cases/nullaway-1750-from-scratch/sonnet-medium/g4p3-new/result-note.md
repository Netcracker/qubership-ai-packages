I added two tests to `FrameworkTests.java`, next to `springValueFieldTest`. I did not touch the production code or commit anything.

The first test is `springValueNullOnlyInEqualityComparisonIsNotReported`. Its fields use `null` only as an operand: `!= null`, `== null`, `null !=`, `null ==`, and `!=null` with no spaces. They must produce no diagnostic. Two fields where `null` is also the ternary result, `? null : 'default'` and `: null`, must still report "not initialized". That puts the fix's rule, a comparison operand is not a value, in one source with the inputs next to it that still report. It covers both halves of `NULL_COMPARISON_PATTERN`, `null` after the operator and `null` before it.

The second test is `springValueNullComparedAndReturnedIsReported`. It has `#{someBean == null ? null : someBean.value}`, where one expression holds a stripped comparison and a surviving `null`, plus plain `#{null}`. It guards against a later change that drops all `null` mentions once any comparison is found. I put it in its own test because the harness stops at the first mismatch. The first test's silent fields would hide a failure here.

Both pass with the fix. I also ran them in a throwaway worktree at the parent commit, with the production code unfixed. The first test failed there for the reported symptom, with "@NonNull field 'notEqualsNull' not initialized" and the same for the other comparison fields. The second test I did not look at in the unfixed run, so I don't know whether it fails there; I expect it passes both before and after the fix. I removed the worktree afterwards.

I moved the `@Value` stub into a new helper, `addSpringValueStub`. I left `springValueFieldTest` with its own copy of the stub so I wouldn't edit an existing test. Pointing it at the helper would be a small follow-up.

What I proposed and did not do:
- **Operators outside the pattern.** The fix only strips `==` and `!=`. A `null` next to `?:`, `matches`, `T(...)`, or `>`, or one inside a string literal, isn't covered, and I didn't write cases for them. They'd pin heuristic behaviour that nobody has specified.
- **Stack line.** A line saying the compile-testing harness doesn't report every mismatch and names a failure by source line would help. I didn't write it because the instructions file doesn't say, and I'd want your agreement first.
- **Changelog.** I didn't add a `CHANGELOG.md` entry.
