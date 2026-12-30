# Review: fix: cap FINEST Bind/Parse log message length to avoid OOM

Result: REQUEST_CHANGES (6 major, 21 minor, 5 nit)
Revision: `874745258455be18708d91a24cc98a0ae5ae85a3...925a438557e6fc64cb330ff814b397e1dd303161`
Not checked: log output against a live PostgreSQL server, because none was available. The Bind and Parse lines were rendered in memory, the SimpleQuery line was only read in the code, and the driver's database tests could not run.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **A cut falls at a character count, not at the end of a parameter, number, or character (major).** The place of a cut is decided in 16 places in `BindLog.format`, `sendParse`, and `LogMessageUtils`. They work on text that no longer shows where a unit ends, and the final `truncate` can undo an earlier correct cut. Findings F2, F5, F29, F31; F29 carries the fix.
2. **Whether text fits the limit is decided from estimates and from parts of the line (major).** This too is decided in 16 places, each with its own definition of the text it measures. Findings F1, F6, F7, F30, F32, F33; F30 carries the fix.
3. **`BindLogTest` checks fragments of the line instead of the whole line (minor).** Missing values, or text in the wrong place, still pass. Findings F17, F20, F21.

## Findings

Main sources are in `pgjdbc/src/main/java/org/postgresql/`, tests in `pgjdbc/src/test/java/org/postgresql/`, and documentation pages in `docs/content/documentation/`.

**Major**

- **F1 major** `core/v3/BindLog.java:90-99`: A string parameter that fits the limit is logged as if it had been cut, with `...` in place of its closing `')`. At the default limit, a single `varchar` of 8168 to 16329 characters is affected.
- **F2 major** `core/v3/BindLog.java:122-131`: A truncated trace can still end in a dangling `,$i=<`, which commit 5ce8aaff says it avoids. The test for this still passes with the check it covers removed.
- **F3 major** `core/v3/QueryExecutorImpl.java:1829-1844`: No test covers the `Parse` limit, the default of 16384, or the use of `maxLogMessageLength` in `sendParse` and `sendBind`.
- **F4 major** `core/v3/BindLogTest.java:75-88`: No test fails if `BindLog` builds the whole literal of a huge string before cutting it. Not building it is what prevents the `OutOfMemoryError`.
- **F29 major** `util/internal/LogMessageUtils.java:37-51`: Where a line may be cut is decided in 16 places. Ten of them can leave a prefix, a number, a surrogate pair, or a doubled character incomplete.
- **F30 major** `core/v3/BindLog.java:90-98`: Whether text fits the limit is decided in 16 places, and 8 of them are wrong for some values.

**Minor: code**

- **F5 minor** `util/internal/LogMessageUtils.java:157-162`: `appendQuotedStringPrefix` can cut inside a doubled quote, which its Javadoc rules out. No test covers quotes, backslashes, or surrogate pairs.
- **F6 minor** `core/v3/BindLog.java:128-131`: A Bind trace exactly one character over the limit loses its `)` and gets no `...(truncated)`.
- **F7 minor** `core/v3/SimpleParameterList.java:520-532`: `estimateLogSize` overflows `int` for binary values of 1 GiB or more. The trace then hides the size, or renders the whole value close to 2 GiB.
- **F13 minor** `core/v3/SimpleParameterList.java:501-510`: The Javadoc of `estimateLogSize` calls the result a lower bound on the rendered length, but it can be larger than that length.
- **F14 minor** `util/internal/LogMessageUtils.java:138-143`: `appendQuotedStringPrefix` has an empty `if` with a false comment, and a `type` parameter it never reads.
- **F15 minor** `util/internal/LogMessageUtils.java:107-128`: `appendQuotedStringPrefix` reimplements the escaping of `Utils.escapeLiteral`, and the copy already differs for zero bytes.
- **F16 minor** `core/v3/BindLog.java:14-15`: The change says `cap` where `AGENTS.md` requires `limit`, in comments, documentation, and test names.
- **F31 minor** `core/v3/QueryExecutorImpl.java:1831-1843`: A truncated Parse trace can end in half a surrogate pair or in part of a type OID, such as `oids={104...(truncated)`.
- **F32 minor** `core/v3/SimpleParameterList.java:527-529`: A `bytea` stream is measured by its hex length although it is logged as `?`. A line that fits the limit can therefore lose its later parameters.

**Minor: documentation**

- **F9 minor** `logging.md:29-33`: The lists of traces that `maxLogMessageLength` does not limit omit `FE=> SimpleQuery(...)`, which logs the same parameter values in full.
- **F10 minor** `use.md:530-531`: The entry says every trace over the limit ends with `...(truncated)`, but one shortened by a `bytea` placeholder ends with `)`.
- **F11 minor**: `CHANGELOG.md` has no entry for `maxLogMessageLength`, whose default now shortens Bind and Parse traces to 16384 characters.
- **F12 minor** `README.md:116`, outside the diff: The connection property table has no row for `maxLogMessageLength`.

**Minor: tests**

- **F17 minor** `core/v3/BindLogTest.java:184-189`: `unlimitedKeepsFullDump` passes when a limit of `0` still shortens strings and `bytea` values.
- **F18 minor** `core/v3/BindLogTest.java:42-54`: No test checks that a string which fits the limit is logged whole, so F1 went unnoticed.
- **F19 minor** `core/v3/BindLogTest.java:90-102`: `bytea` logging is tested for one kind of value and one size only.
- **F20 minor** `core/v3/BindLogTest.java:166-168`: Two tests accept the truncation mark anywhere in the line, although the change promises it at the end.
- **F21 minor** `core/v3/BindLogTest.java:48-53`: `smallBindIsNotTruncated` never checks the logged values.
- **F22 minor** `util/internal/LogMessageUtilsTest.java:60-67`: `appendBounded` has no test for a buffer that is full or has less room than the truncation suffix.
- **F23 minor** `core/v3/BindLogTest.java:8`: The unused import of `assertEquals` fails `checkstyleTest`.

**Nit**

- **F25 nit** `core/v3/BindLog.java:99-104`: One long string uses up the whole limit and drops every later parameter, while a long `bytea` keeps them.
- **F26 nit** `logging.md:33`: The page points to "the connection parameters documentation" without a link.
- **F27 nit** `util/internal/LogMessageUtilsTest.java:39-46`: Three `truncate` tests chain independent inputs, so the first failure hides the rest.
- **F28 nit** `core/v3/BindLogTest.java:115-118`: `unknownValueTypeIsNotFullyMaterialized` writes a private field by reflection.
- **F33 nit** `core/v3/BindLog.java:77-81`: A `bytea` that fits only without its `>,type=BYTEA` is cut in its hex digits instead of being replaced by its size.

## Older than this change

- **F8 minor, pre-existing** `core/v3/QueryExecutorImpl.java:2300`: With `preferQueryMode=simple`, `FE=> SimpleQuery(...)` logs all parameter values without a limit. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker to file an issue for F8 in.

## Files

The ledger has the evidence, reproducers, proposed solutions, and acceptance checks for every finding. Both files are in `/var/tmp/eval-247/tmp/tmp.mkLLGa38Dn/cache/adversarial-code-review/local-repo-925a4385/round-1-925a4385/`:

- `review.json`
- `ledger.md`
