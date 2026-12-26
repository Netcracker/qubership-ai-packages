# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (6 major, 23 minor, 2 nit)
Revision: `874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161`
Not checked: The Bind, Parse, and SimpleQuery traces were not observed on a live connection, because no PostgreSQL server was available. How the driver passes the property to them, and what a log handler receives, was judged from the code.
Held until the code is settled: 2 findings (F24 and F25, in the ledger)

## Main problems

1. **Whether a trace line was cut is decided in several places** (major): ten places decide on their own whether text was left out, some from an estimate, and none passes on that a value was shortened. F28 carries the shared fix, one length-limited builder. Findings F1, F7, F28, F29.
2. **A trace line is cut without regard to what stands at the cut** (major): the position is chosen in five places, and the last `truncate` overrides the earlier choices. F31 carries the fix, in the same builder. Findings F2, F6, F11, F12, F30, F31.

## Findings

Main sources are under `pgjdbc/src/main/java/org/postgresql/`, and tests are under `pgjdbc/src/test/java/org/postgresql/`.

**Major**

- **F1 major** `core/v3/BindLog.java:90`: A string parameter that fits within `maxLogMessageLength` is logged as cut: it loses its closing quote and gains `...`. At the default limit this starts at about 8170 characters.
- **F2 major** `core/v3/BindLogTest.java:145`: `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` passes without the check it is named for.
- **F3 major** `core/v3/BindLogTest.java:76`: No test fails when an oversized value is rendered whole before it is cut, which is the out-of-memory case the change fixes.
- **F4 major** `core/v3/QueryExecutorImpl.java:1829`: No test covers the `Parse` limit or the path from `maxLogMessageLength` to the log lines.
- **F5 major** `core/v3/BindLogTest.java:178`: `unlimitedKeepsFullDump` still passes when `0` is treated as the default limit.
- **F28 major** `core/v3/BindLog.java:117`: Whether a trace line was cut is decided separately in ten places, and four of them are wrong.

**Minor**

- **F6 minor** `core/v3/BindLog.java:122`: The final `truncate` cuts at any position, so a Bind line can still end inside a parameter prefix `,$i=<`, a surrogate pair, or an escape.
- **F7 minor** `core/v3/BindLog.java:128`: A Bind line that is exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker.
- **F8 minor** `docs/content/documentation/use.md:530`: The page says a trace that exceeds the limit ends with `...(truncated)`, but a Bind trace whose `bytea` was replaced by `<N bytes>` ends normally.
- **F9 minor** `docs/content/documentation/logging.md:29`: The documentation does not name `FE=> SimpleQuery(...)`, which logs the SQL with its parameter values without a limit under `preferQueryMode=simple`.
- **F10 minor** `core/v3/SimpleParameterList.java:520`: `estimateLogSize` overflows `int` for binary lengths of 1073741819 bytes or more, so the trace loses the byte count, and a length near `Integer.MAX_VALUE` can exhaust the heap.
- **F11 minor** `util/internal/LogMessageUtils.java:157`: `appendQuotedStringPrefix` cuts inside a doubled quote, which its Javadoc says it never does, and inside a doubled backslash.
- **F12 minor** `util/internal/LogMessageUtils.java:111`: `appendQuotedStringPrefix` reimplements `org.postgresql.core.Utils.escapeLiteral`.
- **F13 minor** `core/v3/BindLog.java:99`: A string that does not fit uses all the remaining length, so the parameters after it disappear, while an oversized `bytea` keeps them.
- **F14 minor** `core/v3/SimpleParameterList.java:501`: The Javadoc of `estimateLogSize` promises raw bytes and a lower bound for binary values, and the method returns neither.
- **F15 minor** `util/internal/LogMessageUtils.java:95`: `appendQuotedStringPrefix` documents a `type` parameter for `::cast` that it never reads.
- **F16 minor** `util/internal/LogMessageUtils.java:136`: `appendQuotedStringPrefix` contains branches that do nothing and comments that record the author's deliberation, one of them false.
- **F17 minor** `PGProperty.java:467`: The documentation of `maxLogMessageLength` does not say that a negative value also removes the limit.
- **F18 minor** `CHANGELOG.md`: There is no entry for `maxLogMessageLength` or for the shorter FINEST traces it causes by default.
- **F19 minor** `README.md:114`: The connection property table has no row for `maxLogMessageLength`.
- **F20 minor** `core/v3/BindLog.java:13`: The added comments, documentation and tests use `cap` for the length limit, where `AGENTS.md` requires `limit`.
- **F21 minor** `util/internal/LogMessageUtils.java:87`: No test covers the escaping and the cut positions that `appendQuotedStringPrefix` promises.
- **F22 minor** `core/v3/BindLog.java:75`: The `bytea` tests miss a value that fits, the size at which the placeholder starts, and the `byte[]` and `ByteStreamWriter` forms.
- **F23 minor** `core/v3/BindLogTest.java:42`: Several `BindLogTest` assertions accept a wrong parameter value or a suffix in the wrong place.
- **F29 minor** `core/v3/BindLog.java:107`: A Bind line over the limit can end in `...>,type=TIMESTAMPTZ)` without the documented `...(truncated)`.
- **F30 minor** `core/v3/QueryExecutorImpl.java:1829`: The `Parse` trace cuts the SQL at any position, so it can end in half a surrogate pair.
- **F31 minor** `util/internal/LogMessageUtils.java:37`: The position of a cut is chosen in five places, and none of them keeps a prefix, a surrogate pair and an escape whole.

**Nit**

- **F26 nit** `core/v3/BindLog.java:78`: A replaced `bytea` value is logged with doubled brackets, `$1=<<10000 bytes>>`.
- **F27 nit** `util/internal/LogMessageUtils.java:87`: The Javadoc of `appendQuotedStringPrefix` limits the escaping by `remaining`, a local variable the reader cannot see.

## Needed to complete the review

- Does issue #995 report the out-of-memory error for Bind traces only, or for the simple-query trace too? Its text was not available. If it names simple mode, the change does not fix the issue it claims to fix, and F9 weighs more.

The ledger has the evidence, reproducers, proposed fixes and acceptance checks for every finding. The new unit tests pass at the reviewed head. The checkout is unchanged, nothing was published, and the review's temporary worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.pOUAwth9s4/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/review.json`
- `/var/tmp/eval-247/tmp/tmp.pOUAwth9s4/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/ledger.md`
