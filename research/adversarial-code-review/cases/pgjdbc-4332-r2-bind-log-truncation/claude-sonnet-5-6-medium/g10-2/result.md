# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (4 major, 20 minor, 6 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161
Not checked: how the Parse dump and the Bind trace behave on a live connection, including how `maxLogMessageLength` reaches them, was checked by reading the code only. There is no PostgreSQL server, so the tests that need one could not run.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **The Bind line is rendered and cut apart from the value renderer (major).** `BindLog` and `LogMessageUtils` quote, size and cut values themselves, then guess afterwards whether to mark the line as cut. One bounded rendering in `SimpleParameterList` that records what it cut would address this (F8). Findings F1, F5, F6, F7, F8, F11, F28, F29, F30, F31.

## Findings

Paths are under `pgjdbc/src/main/java/org/postgresql/` unless they start with `pgjdbc/`, `docs/` or are a root file.

- **F1 major** `core/v3/BindLog.java:90`: A string longer than about half the remaining room is logged as cut, even when its whole literal fits within `maxLogMessageLength`.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:76`: No test fails if the driver builds a whole parameter or Bind line first and truncates it afterwards, which is the memory failure this change fixes.
- **F3 major** `core/v3/QueryExecutorImpl.java:1831`: The Parse dump limit and the path from the connection property to `BindLog` have no test.
- **F8 major** `core/v3/BindLog.java:121`: `BindLog` handles values apart from `SimpleParameterList.toString`, so lines that fit are shortened and cut lines can lack `...(truncated)`.
- **F4 minor, pre-existing** `core/v3/QueryExecutorImpl.java:2300`: With `preferQueryMode=simple`, parameter values are still logged without a limit in `FE=> SimpleQuery(query=...)`. It predates this change: fix it here or in a separate issue.
- **F5 minor** `core/v3/BindLog.java:128`: A Bind line that reaches the limit just before its closing `)` loses the `)` and gets no truncation marker.
- **F6 minor** `core/v3/BindLog.java:48`: A cut line can still end in `,$i=<...(truncated)`. The check meant to prevent this changes nothing, and its test passes without it.
- **F7 minor** `util/internal/LogMessageUtils.java:157`: A value with consecutive quotes can be cut inside a doubled quote, which the Javadoc says never happens.
- **F9 minor** `core/v3/BindLog.java:99`: One oversized string drops all later parameters from the trace, while an oversized bytea keeps them.
- **F10 minor** `docs/content/documentation/use.md:530`: The page says an over-limit trace ends with `...(truncated)`, but a line with a `<N bytes>` placeholder ends with `)`.
- **F11 minor** `util/internal/LogMessageUtils.java:99`: `appendQuotedStringPrefix` never reads its `type` argument, although its Javadoc documents a `::cast` for it.
- **F12 minor** `core/v3/SimpleParameterList.java:501`: The Javadoc of `estimateLogSize` promises a lower bound, but binary parameters are over-estimated.
- **F13 minor** `core/v3/QueryExecutorImpl.java:270`: A negative `maxLogMessageLength` silently turns the limit off, although only `0` is documented as unlimited.
- **F14 minor** `PGProperty.java:475`: The name `maxLogMessageLength` suggests a limit on every log message, but it covers only the Bind and Parse dumps.
- **F15 minor** `CHANGELOG.md`: There is no entry, although FINEST Parse and Bind traces are now truncated at 16384 characters by default.
- **F16 minor** `README.md:116`: The connection property table has no `maxLogMessageLength` row.
- **F17 minor** `core/v3/BindLog.java:14`: Docs, comments and test names write `cap`, where `AGENTS.md` asks for `limit`.
- **F19 minor** `ds/common/BaseDataSource.java:1857`: No test covers the 16384 default or the `DataSource` setter.
- **F20 minor** `util/internal/LogMessageUtils.java:152`: The quoting, escaping and cut rules of the string prefix have no test.
- **F21 minor** `core/v3/BindLog.java:75`: No test covers a bytea that fits, or the `<N bytes>` placeholder for `byte[]` and `ByteStreamWriter` values.
- **F22 minor** `core/v3/BindLog.java:128`: No test sets the limit at or just below the line length, or around the suffix length.
- **F23 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:43`: The new tests assert fragments rather than the logged line, some through `||` or without a message.
- **F28 minor** `core/v3/BindLog.java:107`: A value with a long cast, such as a text-mode `setDouble`, can be shortened in a line that ends with `)` and has no marker.
- **F29 minor** `util/internal/LogMessageUtils.java:47`: The final cut can split a surrogate pair, leaving half a character before `...(truncated)`.
- **F24 nit** `core/v3/BindLog.java:78`: `<<10000 bytes>>` shows doubled angle brackets that look like a formatting error.
- **F25 nit** `core/v3/QueryExecutorImpl.java:3417`: The field comment says it limits FINEST protocol dump lines, but only Parse and Bind use it.
- **F26 nit** `pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:40`: Test names such as `truncateVerySmallMaxLength` give no expected outcome.
- **F27 nit** `core/v3/SimpleParameterList.java:512`: No test renders an unset parameter.
- **F30 nit** `core/v3/BindLog.java:77`: A stream-backed bytea can be logged as `<N bytes>` although the whole line, which would show `?`, fits.
- **F31 nit** `core/v3/SimpleParameterList.java:521`: `estimateLogSize` overflows `int` for binary values of about 1 GiB or more.

## Needed to complete the review

- The text of issue #995 and of the earlier review on #4332 was not available. If leaving the simple-query trace unlimited was agreed there, F4 may not stand.

Nothing was published, and your checkout's files are unchanged. I removed the review's clone and worktrees. No JSON Schema validator is installed, so `review.json` was not fully validated against its schema.

Files:
- `/var/tmp/eval-247/tmp/tmp.8YJg1vrW3f/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/ledger.md` (evidence, fixes and the held finding)
- `/var/tmp/eval-247/tmp/tmp.8YJg1vrW3f/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/review.json`
