# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (7 major, 17 minor, 5 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161
Held until the code is settled: 2 findings (in the ledger)

## Main problems

1. Each part of a Bind line decides its own cut and marker (major): no single place owns the limit, so the branches, the helpers and the final truncation disagree about where to cut and whether to mark it. Findings F1, F2, F3, F29, F9, F30, F24.
2. Cut string values are rendered by a second, hand-written literal renderer (minor): `appendQuotedStringPrefix` quotes and cuts values itself instead of reusing the existing quoting code on a bounded substring. Findings F10, F11, F12.
3. `cap` used for a limit (minor): the wording goes against the word list in `AGENTS.md`. Findings F19, F27 (F27 is held).

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:89`: A string value that fits within `maxLogMessageLength` can be logged as cut: the whole value, then `...`, without its closing quote.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128`: A Bind dump exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:48`: A cut Bind line can still end in a dangling `,$2=<...(truncated)`. The check meant to prevent this never changes the output, and its test tries only a limit that avoids the case.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1830`: No test checks that the driver applies `maxLogMessageLength` to the Bind and Parse records it logs, so Parse truncation and the property wiring can break unnoticed.
- **F5 major** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:177`: `unlimitedKeepsFullDump` still passes when 0 is treated as the 16384 default, because its dump is under 100 characters.
- **F6 major** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:106`: No test can tell whether a value is rendered before it is cut, so the claim that oversized values are not materialized is unchecked.
- **F29 major** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:34`: Where a Bind or Parse dump is cut, and whether the cut is marked, is decided separately by each branch and helper. They use different measures and disagree at the limit.
- **F7 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2296`: With `preferQueryMode=simple`, the FINEST `FE=> SimpleQuery` line still logs every bind value inlined into the SQL, with no length limit. You could fix it here or in a separate issue.
- **F8 minor** `docs/content/documentation/use.md:530`: `use.md` says a trace over the limit ends with `...(truncated)`, but some shortened traces have no such marker.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99`: One long string takes the whole Bind line, cutting off its own type and every later parameter.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136`: `appendQuotedStringPrefix` never reads its `type` argument, so `typeNameForCast` is dead code. The method also has an empty `if` and notes to the author.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157`: The quote guard splits a doubled quote that the Javadoc says it keeps whole.
- **F12 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:111`: `appendQuotedStringPrefix` re-implements the literal escaping of `Utils.escapeLiteral`.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:498`: The `estimateLogSize` Javadoc promises a lower bound on the rendered length, but the result can exceed that length many times over.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75`: No test logs a `bytea` that fits the limit, or a `byte[]` or `ByteStreamWriter` `bytea`, so the hex-length sizing is unchecked.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:111`: The escaping and safe-cut rules of `appendQuotedStringPrefix` have no test.
- **F16 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:48`: The new tests assert fragments through `assertTrue` instead of the expected line.
- **F17 minor** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:71`: The small-limit and exact-fit cases of `appendBounded` and `BindLog.format` are untested.
- **F18 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1857`: No test reads `maxLogMessageLength` back through `BaseDataSource`, so an empty setter passes.
- **F19 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:13`: New comments, docs and test names say `cap`, `capped` and `hard length cap`, which `AGENTS.md` asks authors to avoid.
- **F20 minor** (no line): `CHANGELOG.md` has no entry, although FINEST Bind/Parse lines are now truncated by default.
- **F21 minor** `README.md:114`: The connection properties table has no row for `maxLogMessageLength`.
- **F22 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:474`: Should the property be renamed before release? `maxLogMessageLength` reads as a limit on every driver log message, but it limits only the Bind and Parse dumps.
- **F30 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75`: A stream-backed `bytea` renders as `?`, but the dump picks `<N bytes>` from its stream length, so a line that fits the limit is logged as truncated.
- **F24 nit** `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:47`: The final truncation can split a surrogate pair and leave a lone surrogate in the log message.
- **F25 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78`: An oversized `bytea` is logged as `<<10000 bytes>>`, with doubled angle brackets.
- **F26 nit** `docs/content/documentation/logging.md:33`: The new note refers to the connection parameters documentation but does not link to it.
- **F28 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:69`: No bindable type reaches the `...(unestimated)` branch. Only integer overflow does, for a payload of 1 GiB or more.

## Needed to complete the review

- The text of issue #995 was not available. If it asks for bounded logging beyond Bind and Parse, such as under `preferQueryMode=simple`, then F7 is a gap in what this change promises to fix and would be major.

Files, under `/var/tmp/eval-247/tmp/tmp.2wWpHPxm9m/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/`:
- `review.json`
- `ledger.md`, which has the evidence, proposed fixes and retest for each finding, plus the two held ones

The full `:postgresql` test suite passed on the head (19347 tests, 0 failed, 63 skipped) and executed 134 of 170 changed lines. Your checkout is unchanged, and the review's clones, worktrees and containers are removed.
