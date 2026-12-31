# Review: Limit the length of FINEST Bind and Parse log messages (`maxLogMessageLength`)

Result: REQUEST_CHANGES (8 major, 20 minor, 7 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161
Not checked: there is no PostgreSQL server, so these were read but not run:
- the FINEST Parse and Bind lines on a live connection
- how `maxLogMessageLength` travels from a URL or `DataSource` to those lines
- the `SimpleQuery` trace

Held until the code is settled: 1 finding (F25, in the ledger)

## Main problems

1. **Traces and strings are marked as cut when they are not, or not marked when they are** (major): no single place records whether text was left out. 14 places decide it, and four of them decide it wrong. Findings F1, F13, F33, F35.
2. **The cut falls inside a pair or inside a parameter prefix** (major): several places choose where to cut, and the last one, `truncate`, cuts the finished line again by its length alone. Findings F3, F11, F12, F34.
3. **Tests check fragments of the text instead of the whole text** (major): the assertions look for a prefix, a suffix, or a substring, so a missing, cut, or wrong value passes. Findings F4, F17, F19, F32.

F33 and F34 carry the fixes for the first two problems; the other findings in those groups depend on them. One place that owns the line and its limit would serve both.

## Findings

Main sources are under `pgjdbc/src/main/java/org/postgresql/`, tests under `pgjdbc/src/test/java/org/postgresql/`, and documentation pages under `docs/content/documentation/`.

**Major**

- **F1 major** `core/v3/BindLog.java:90`: A string whose whole literal fits in the limit is logged as cut: all its characters, then `...`, without the closing quote and the cast. At the default limit this affects a lone string of about 8170 to 16329 characters.
- **F2 major** `use.md:530`: The `maxLogMessageLength` entry says every trace over the limit ends with `...(truncated)`, but a Bind trace whose `bytea` was replaced by its size ends with `)`.
- **F3 major** `core/v3/BindLog.java:48`: A trace can still end in `,$1=<...(truncated)`, or in a part of that prefix, which commit 5ce8aaf says it avoids. The test for it passes with the check removed.
- **F4 major** `core/v3/BindLogTest.java:48`: No test fails when a string or `bytea` value that fits in the limit is logged cut.
- **F5 major** `core/v3/QueryExecutorImpl.java:1829`: No test covers the limit on the `FE=> Parse(...)` trace, or that `maxLogMessageLength` reaches either trace.
- **F6 major** `core/v3/BindLogTest.java:81`: `hugeSingleValueKeepsReadablePrefix` passes when the full literal is built before it is cut, so no test covers the memory limit for strings.
- **F33 major** `util/internal/LogMessageUtils.java:65`: Whether a trace, or a string in it, is marked as cut is decided separately in 14 places, and four of them decide it wrong.
- **F34 major** `util/internal/LogMessageUtils.java:37`: The position of the cut is decided in eight places, six of them wrong. The last one, `truncate`, cuts again without the checks of the others.

**Minor**

- **F7 minor** `core/v3/SimpleParameterList.java:520`: `estimateLogSize` overflows `int` for a declared length of about 1 GiB or more, so the value is logged as `...(unestimated)` or rendered in full.
- **F8 minor** `core/v3/QueryExecutorImpl.java:270`: A negative `maxLogMessageLength` silently turns the limit off, and the documentation names only `0`.
- **F9 minor** `logging.md:29`: The documentation does not name the FINEST `FE=> SimpleQuery(...)` trace among those `maxLogMessageLength` does not limit.
- **F10 minor** `core/v3/BindLog.java:99`: One long string hides its own type and every later parameter in the Bind trace, while an oversized `bytea` does not.
- **F11 minor** `util/internal/LogMessageUtils.java:48`: The final `truncate` cuts at a fixed index, so a trace can end in half of a surrogate pair or of a doubled quote.
- **F12 minor** `util/internal/LogMessageUtils.java:157`: The Javadoc of `appendQuotedStringPrefix` promises not to cut inside a doubled quote, but the method does so when the value has consecutive quotes.
- **F13 minor** `core/v3/BindLog.java:128`: A Bind trace one character over the limit loses its `)` and gets no `...(truncated)`.
- **F14 minor** `core/v3/SimpleParameterList.java:501`: The Javadoc of `estimateLogSize` promises raw bytes for binary values and a lower bound on the rendered length, and the method returns neither.
- **F15 minor** `util/internal/LogMessageUtils.java:95`: `appendQuotedStringPrefix` documents `type` as the SQL type name for `::cast` but never reads it, so `BindLog.typeNameForCast` has no effect either.
- **F16 minor** `util/internal/LogMessageUtils.java:107`: `appendQuotedStringPrefix` repeats the escaping rules of `Utils.escapeLiteral` and already differs from them for a zero character.
- **F17 minor** `core/v3/BindLogTest.java:185`: `unlimitedKeepsFullDump` passes when the trace contains no parameter values.
- **F18 minor** `util/internal/LogMessageUtils.java:153`: No test covers how a cut string is escaped, or that the cut does not split a surrogate pair or a doubled quote.
- **F19 minor** `core/v3/BindLogTest.java:164`: Three assertions accept a second, weaker condition, so they do not check what their messages say.
- **F20 minor** `util/internal/LogMessageUtilsTest.java:60`: `appendBounded` has no test for a full buffer or for room no longer than the suffix.
- **F21 minor** `core/v3/BindLogTest.java:91`: The `<N bytes>` placeholder is tested for one of three payload types and not at its size boundary.
- **F22 minor** `core/v3/BindLogTest.java:8`: An unused `assertEquals` import here and a misplaced import in `QueryExecutorImpl` make `autostyleJavaCheck` fail; run `./gradlew autostyleApply`.
- **F23 minor** `CHANGELOG.md` has no entry for the new `maxLogMessageLength` property, or for the default that now shortens Bind and Parse traces.
- **F24 minor** `core/v3/BindLog.java:14`: The change says "cap" and "hard length cap" where the repository's rules require "limit".
- **F35 minor** `core/v3/BindLog.java:107`: A short string whose cast does not fit is logged with all its characters and then `...`, as if the string itself had been cut.

**Nit**

- **F26 nit** `README.md:114`, outside the diff: The connection property table has no row for `maxLogMessageLength`.
- **F27 nit** `logging.md:33`: The logging note sends the reader to "the connection parameters documentation" without a link.
- **F28 nit** `util/internal/LogMessageUtils.java:88`: The Javadoc of `appendQuotedStringPrefix` limits the escaping to "the first {@code remaining} source characters", but `remaining` is a local variable the comment never defines.
- **F29 nit** `core/v3/BindLog.java:69`: No parameter value reaches the unknown-type branch, so `...(unestimated)` and the test that writes a private field by reflection cover a case the driver cannot produce.
- **F30 nit** `core/v3/BindLog.java:69`: `BindLog.format` repeats the `>,type=` line six times, once for each way to render the value.
- **F31 nit** `util/internal/LogMessageUtilsTest.java:39`: `truncateVerySmallMaxLength` and two other tests chain independent cases, so the first failure hides the rest.
- **F32 nit** `util/internal/LogMessageUtilsTest.java:64`: `appendBoundedTruncates` does not check which part of the value is kept.

Nothing was published, and the checkout is unchanged. The ledger has the evidence, proposed fix, and acceptance check for each finding.

Files, in `/var/tmp/eval-247/tmp/tmp.hlx7GtMelE/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/`:
- `review.json`
- `ledger.md`
