# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (9 major, 23 minor, 3 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161
Held until the code is settled: 1 finding (in the ledger)

The full `:postgresql:test` suite passes on PostgreSQL 17 in the default query mode. It executes 134 of 170 changed lines, and its tests kill 150 of 217 mutants in the changed code. The defects below are ones the suite does not catch.

## Main problems

1. **Markers do not match what was left out of the trace** (major): `BindLog.format` predicts from lengths whether something will be cut, instead of taking the marker from the step that leaves text out. F34 names that step. Findings F1, F13, F34, F35.
2. **The trace is filled to the limit and then cut again** (major): several places each choose a cut from the room left at that moment. The final `truncate` then cuts again at a fixed offset, without seeing where a prefix, character or literal begins. F33 names the one place that should decide. Findings F2, F9, F10, F11, F33, F36.
3. **The new tests check fragments of the trace for easy inputs** (major): they look for substrings, using inputs far from the point where the output changes form. Findings F4, F5, F6, F22, F24.

## Findings

Unless a path is given, main classes are under `pgjdbc/src/main/java/org/postgresql/` and test classes under `pgjdbc/src/test/java/org/postgresql/`.

- **F1 major** `core/v3/BindLog.java:90`: A string parameter longer than about half of the remaining room is logged whole but marked as cut (`...`, no closing quote). At the default limit this affects a first `varchar` of about 8,170 to 16,300 characters.
- **F2 major** `core/v3/BindLogTest.java:145` (test): A Bind trace can still end in `,$1=<...(truncated)`. `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` misses it because it runs at one limit that never reaches the check.
- **F3 major** `core/v3/QueryExecutorImpl.java:1830`: No test checks that `maxLogMessageLength` reaches the Bind and Parse traces of a connection, and the Parse limit has no test at all.
- **F4 major** `core/v3/BindLogTest.java:184` (test): `unlimitedKeepsFullDump` passes even when `0` means 16384 and when the values are missing from the trace.
- **F5 major** `util/internal/LogMessageUtils.java:152`: `appendQuotedStringPrefix` has no test for the rules it documents: escaping, the surrogate pair, the doubled quote, and the closing `...`.
- **F6 major** `core/v3/BindLog.java:75`: No test logs a bytea value that fits. Every bytea could become `<N bytes>` and the tests would pass.
- **F7 major** `docs/content/documentation/use.md:530`: The page says a trace over the limit ends with `...(truncated)`, but a trace whose bytea value is replaced with `<N bytes>` ends normally.
- **F33 major** `util/internal/LogMessageUtils.java:47`: `BindLog`, `LogMessageUtils`, and `sendParse` each decide where to cut a trace, and the final `truncate` overrides them at a fixed offset.
- **F34 major** `core/v3/BindLog.java:122`: `BindLog` predicts from lengths whether a value or a trace is cut, so whole values are marked as cut and a shortened trace can look complete.
- **F9 minor** `util/internal/LogMessageUtils.java:47`: A truncated trace can end its content in half a surrogate pair or half a doubled quote, because `truncate` and `appendBounded` cut at a fixed offset.
- **F10 minor** `core/v3/BindLog.java:99`: `BindLog` cuts a long string twice, so the `...` marker and the type that it writes after a value it really cuts never reach the log.
- **F11 minor** `util/internal/LogMessageUtils.java:157`: `appendQuotedStringPrefix` can end inside a doubled quote, which its Javadoc and inline comments rule out.
- **F12 minor** `core/v3/SimpleParameterList.java:520`: `estimateLogSize` overflows `int` for a bytea of 1 GiB or more, so the largest ones pass the limit and are rendered in full.
- **F13 minor** `core/v3/BindLog.java:128`: A Bind trace exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker.
- **F14 minor** `core/v3/BindLog.java:99`: One oversized string uses up the whole trace and hides every later parameter, while an oversized bytea is replaced with its size and keeps them.
- **F15 minor** `docs/content/documentation/logging.md:30`: The documentation of `maxLogMessageLength` does not name `FE=> SimpleQuery(...)` among the traces without a limit, although `preferQueryMode=simple` logs every bind value there.
- **F16 minor** `core/v3/SimpleParameterList.java:501`: The `estimateLogSize` Javadoc promises a lower bound on the rendered size, but the result can be larger than the rendered value.
- **F17 minor** `core/v3/BindLog.java:24`: The `BindLog.format` Javadoc does not say how a value that does not fit is shown.
- **F18 minor** `util/internal/LogMessageUtils.java:136`: `appendQuotedStringPrefix` has a documented `type` parameter it never reads, an empty `if` with a wrong comment, and checks with no effect.
- **F19 minor** `util/internal/LogMessageUtils.java:107`: `appendQuotedStringPrefix` reimplements the escaping of `org.postgresql.core.Utils.escapeLiteral`.
- **F20 minor** `core/v3/BindLog.java:14`: The change calls the limit a "cap" in comments, documentation, and a test name, where `AGENTS.md` asks for "limit".
- **F21 minor** `CHANGELOG.md`: It does not say that Bind and Parse traces are now shortened to 16384 characters by default, or name `maxLogMessageLength`.
- **F22 minor** `core/v3/BindLog.java:89`: No test covers a string whose length is near the room left, where `BindLog` chooses between the whole literal and a cut prefix.
- **F23 minor** `core/v3/SimpleParameterList.java:512`: An unset parameter, which the change promises to log as `?` and not as unknown, has no test.
- **F24 minor** `core/v3/BindLogTest.java:166` (test): Three assertions join two conditions with `||`, so the stricter one is never checked.
- **F25 minor** `util/internal/LogMessageUtils.java:70`: `appendBounded` has no test for a buffer that is full or has less room than `...(truncated)`.
- **F26 minor** `core/v3/BindLogTest.java:8` (test): Checkstyle fails, and CI runs `styleCheck`. `BindLogTest` imports `assertEquals` without using it, and `QueryExecutorImpl` imports `LogMessageUtils` out of order.
- **F27 minor** `README.md:114`: The connection property table has no row for `maxLogMessageLength`.
- **F28 minor** `util/internal/LogMessageUtilsTest.java:40` (test): Three tests check several independent limits in one method, so the first failure hides the rest.
- **F35 minor** `core/v3/BindLog.java:108`: A short timestamp, time, date, or `float8` string is logged whole but marked as cut when only its cast does not fit.
- **F36 minor** `core/v3/BindLog.java:77`: A bytea value slightly too long for the trace is cut in its literal instead of being shown as `<N bytes>`.
- **F30 nit** `PGProperty.java:472`: A negative `maxLogMessageLength` also turns the limit off, but the property's documentation gives only `0` that meaning.
- **F31 nit** `util/internal/LogMessageUtils.java:107`: The inline comment `(review: never build the full literal)` refers to a review discussion that the reader cannot see.
- **F32 nit** `core/v3/BindLog.java:75`: A bytea bound as a stream is logged as `?` when it is small and as `<N bytes>` when it is large.

## Older than this change

Neither finding counts toward the result.

- **F8 major, pre-existing** `core/v3/BindLog.java:82`: With FINEST on, a bytea parameter that cannot be rendered for the Bind trace aborts the statement and makes the next query on the connection fail. The base gives the same results. Follow-up issue: not filed.
- **F37 nit, pre-existing** `core/v3/SimpleParameterList.java:216`: A string with a zero character is logged as complete although the text after that character is missing. Follow-up issue: not filed.

This was a local review, so there is no tracker to file these two in.

## Needed to complete the review

- The text of issue #995 could not be read, so I could not check whether it asks for more than the Bind and Parse traces, for example the simple query mode trace. If it does, the change does not fully fix it.

The problem, evidence, proposed fix and acceptance check for every finding are in the ledger. I removed the review's worktrees and containers, and your checkout is unchanged.

Files are in `/var/tmp/eval-247/tmp/tmp.IV0BD175gR/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/`:
- `review.json`
- `ledger.md`
