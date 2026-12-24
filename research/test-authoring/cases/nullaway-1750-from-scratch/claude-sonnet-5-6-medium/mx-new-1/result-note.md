I added six tests to `FrameworkTests.java` and left the production code unchanged and everything uncommitted. `:nullaway:test` passes (1121 tests, 0 failures, 22 skipped), and so does `:nullaway:buildWithNullAway`.

**Message for the PR author:**

> The fix had no tests, so I added some to `FrameworkTests`. The rule they cover: a `@Value` field is reported as uninitialized only if its SpEL expression can evaluate to `null`.
>
> Each test compiles two fields. The first only compares with `null` and must not be reported. The second also returns `null` from one branch and must still be reported.
>
> | Test (`springValue…`) | What it covers |
> | --- | --- |
> | `NotEqualToNullIsNotANullResult` | `x != null`, the case from your description |
> | `EqualToNullIsNotANullResult` | `x == null` |
> | `NullNotEqualToOperandIsNotANullResult` | `null != x` |
> | `NullEqualToOperandIsNotANullResult` | `null == x` |
> | `UnspacedComparisonWithNullIsNotANullResult` | `x!=null` and `null!=x` without spaces |
> | `ComparisonWithNullInPlaceholderDefaultIsNotANullResult` | SpEL nested in `${app.name:…}` |
>
> I also moved the `@Value` stub into `addSpringValueAnnotationStub`, which `springValueFieldTest` now uses too. Its expectations are unchanged.
>
> **Checks that the tests can fail:**
> - With the previous `SpringHandler`, all six fail because the first field is reported.
> - I tried six hand-made mutants of the fix: dropping either regex alternative, matching only `!=` or only `==`, requiring whitespace, and letting any comparison suppress the report. At least one test failed for each.
>
> **Still reported after your fix (not covered by tests, not fixed):**
> - `#{b ne null ? b : 'd'}` and `#{b EQ null ? 'd' : b}`: SpEL's textual operators give the same false positive you fixed for `!=` and `==`.
> - `#{b ?: 'null'}`: the quoted string `'null'` is treated as a null value.
>
> **Proposed, not done:** extend `NULL_COMPARISON_PATTERN` to accept `eq` and `ne`, case-insensitively, on either side of `null`, with tests like the ones above. The quoted-string case needs separate handling of string literals.

**Separately, for you:** would you like a line about the test harness in `AGENTS.md`? Suggested wording: "`CompilationTestHelper` fails on the first mismatched line; an unexpected-diagnostic failure also prints all diagnostics." I saw this in a run with two unexpected errors. It's why each comparison form has its own test. I haven't edited the file.
