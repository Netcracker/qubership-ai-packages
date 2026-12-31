# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

/var/tmp/eval-247/tmp/tmp.2wWpHPxm9m/repo · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (7 major, 17 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 706 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 98 of 433 lines (23%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 29 of 433 lines (7%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), simplicity (group-2, profile medium; not read: 29 of 433 lines (7%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (full :postgresql suite, coverage and single-thread mutation run), family-sweep (bind-cut swept, root-cause finding F29); skipped: concurrency-lifecycle (no threads, locks, shared mutable state, shutdown, or resource ownership changed), formats (no hand-written configuration format, schema, or chart values changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none

## Class C1: Each part of a Bind line decides its own cut and marker

Root cause: No single place owns the limit: the branches of BindLog.format, the LogMessageUtils helpers and the final truncate each decide by their own measure how much room a value gets, where to cut and whether to mark it (F29).

### F1 major: A string value that fits within `maxLogMessageLength` can be logged as cut: the whole value, then `...`, without its closing quote. (correctness,result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:89-105` · Confidence: high

- Problem: It affects any string parameter whose worst-case length exceeds the room left, a lone string of about 8200 characters or more at the default 16384. The reader concludes the value was longer than what is shown, and near the limit a line that fits also loses `)` or is logged as `...(truncated)`.
- Evidence:
  - fact: BindLog.java:95-96 chooses the prefix path from a worst-case length, not the rendered one: `if (2L * estimated + 4 + castExtra > remaining) { usePrefix = true; }`. LogMessageUtils.java:170 then appends `...` even when the whole source was taken (the `if` at lines 138-143 has an empty body).
  - fact: Run at the reviewed head, one 9000-character VARCHAR, stmt S_1, limit 16384: the unlimited line is 9055 characters and ends `xxx')>,type=VARCHAR)`; the limited line is 9056 characters, holds all 9000 characters, and ends `xxx...>,type=VARCHAR)`. The same happens with 10000 characters, and with one single quote added to the value.
  - fact: The false `...` makes the line one character longer than the unlimited one. Run at the reviewed head, `''` then a 30-character VARCHAR at limit 108, the full length: the result ends `...>,type=VARCHAR` with no `)` and no `...(truncated)`. An 80-character then a 30-character VARCHAR at limit 188, the full length: the result ends `.....(truncated)`.
- Reproducer:

  ```java
  params.setStringParameter(1, repeat('x', 9000), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, params, true, 16_384);
  // expected: equals BindLog.format("S_1", null, params, true, 0)
  // actual:   ...$1=<('xxx...xxx...>,type=VARCHAR)
  ```

- Proposed solution: The bounded writer of F29 fixes this: `...` follows from characters actually left out of the rendered literal. For the input below the line then reads as the unlimited one: ` FE=> Bind(stmt=S_1,portal=null,$1=<('xxx…xxx')>,type=VARCHAR)`. If F29 is deferred, this is deferred with it, or the change removes the worst-case check at BindLog.java:91-98.
- Retest: A dump of string parameters whose unlimited rendering fits maxLogMessageLength equals the unlimited rendering at that limit: a 9000-character string at 16384, the same string with one single quote in it, and, at a limit equal to the unlimited length, an empty then a 30-character VARCHAR, and an 80-character then a 30-character VARCHAR.

### F2 major: A Bind dump exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker. (result-fidelity,tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-131` · Confidence: high

- Evidence:
  - fact: BindLog.java:128-131 appends `)` only while `sbuf.length() < maxLogMessageLength`; at equality `truncate` sees nothing to cut.
  - fact: Run at the reviewed head with one int parameter: the unlimited line is 59 characters; with maxLogMessageLength=58 the result is ` FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4`. A two-parameter dump behaves the same.
  - fact: docs/content/documentation/use.md:530-531: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: No test covers the exact-fit boundary: both mutants of line 128 (boundary, always true) survived the mutation run.
- Reproducer:

  ```java
  params.setIntParameter(1, 1);
  String full = BindLog.format("S_1", null, params, true, 0);
  BindLog.format("S_1", null, params, true, full.length() - 1);
  // expected: ends with ...(truncated)
  // actual:   ends with type=INT4
  ```

- Proposed solution: With the suggestion the input below logs ` FE=> Bind(stmt=S_1,portal=null,$1=<('1'::in...(truncated)`. Add a test at the limits full length and full length - 1. While a value that fits still gets a false `...` (F1), such a line at its full length then ends in `...(truncated)` although it fits.
- Suggestion:

  ```java
      sbuf.append(')');
      return LogMessageUtils.truncate(sbuf, maxLogMessageLength);
  ```

- Retest: At maxLogMessageLength = full length the unlimited line is returned; at full length - 1 the result ends with ...(truncated) and is within the limit, for a one-parameter and a two-parameter dump; a test asserts both.

### F3 major: A cut Bind line can still end in a dangling `,$2=<...(truncated)`; the check meant to prevent it never changes the output, and its test tries only a limit that avoids the case. (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:48-56` · Confidence: high

- Evidence:
  - fact: Commit 5ce8aaff: "Avoid dangling ",$i=<" fragments by checking budget before the prefix".
  - fact: Run at the reviewed head with the parameters of budgetExhaustionDoesNotLeaveDanglingParameterPrefix (40 'a', "bb", "cc") and limit 119: the line ends `>,type=VARCHAR,$2=<...(truncated)`.
  - fact: The condition at BindLog.java:51 was made never true: output was identical for 4200 combinations of parameters and limits, and BindLogTest and LogMessageUtilsTest all pass. Lines 52-53 are not executed by any test.
  - inference: The check fires only when at most `prefix.length()` characters are left, fewer than the 14 characters that the final `truncate` removes from such a line, so the prefix it skips would be cut anyway.
  - fact: The assertion at BindLogTest.java:149-151 runs at the single limit 80; lines 152-154 (`endsWith(SUFFIX) || contains(SUFFIX)`) reduce to `contains(SUFFIX)`.
- Reproducer:

  ```java
  // three VARCHAR parameters: 40 x 'a', "bb", "cc"
  String log = BindLog.format("S_dangle", null, params, true, 119);
  // expected: no ",$2=<" without a value
  // actual:   ...$1=<('aaa...>,type=VARCHAR,$2=<...(truncated)
  ```

- Proposed solution: The bounded writer of F29 fixes this: a parameter is written only when its `,$i=<`, a value and `>,type=X` fit. If F29 is deferred, this is deferred with it, or the change removes the check at BindLog.java:51 and the test that claims no dangling prefix.
- Retest: For every limit from 80 to 130 with that input, no line ends in `=<...(truncated)`, and a test asserts the whole line at a limit that ends inside the second parameter (such as 119).

### F29 major: Where a Bind or Parse dump is cut at `maxLogMessageLength`, and whether the cut is marked, is decided separately by each branch and helper, which use different measures and disagree at the limit. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:34-35` · Confidence: high

- Problem: Values that fit are shown as cut, a line one character over loses `)` without a marker, a line that fits can be logged as `...(truncated)`, and a cut can split a surrogate pair. Fixing one branch leaves the others deciding by their own measure.
- Evidence:
  - fact: The decision uses a worst-case length (`BindLog.java:95`), a size estimate (`BindLog.java:77`, `:90`), the rendered length (`:108`), the buffer length before `)` is added (`:128`), and three separate cutting helpers in `LogMessageUtils`, two of which append their own marker.
  - fact: A run at the reviewed head over string, bytea, int, null and unset parameters at every limit from 14 past the full length gave: lines that fit but changed, lines over the limit with a value replaced or `)` dropped and no `...(truncated)`, and unpaired surrogates. No line exceeded the limit.
  - inference: The Parse branch of `sendParse` (`core/v3/QueryExecutorImpl.java:1831-1843`) was read, not run; it cuts the SQL with `appendBounded`, which has no surrogate check.
- Proposed solution: Give one bounded writer, used by both `BindLog.format` and the Parse branch of `sendParse`, sole ownership of the limit. Every piece (header, `,$i=<`, value, type, `)` or oid list) goes through it. A value is rendered from a bounded prefix of its source, and whether it or a placeholder is shown follows from the length of that rendered text, never from a worst case or an estimate. The writer also owns the room per value: `,$i=<` is written only when a value and `>,type=X` fit after it, and otherwise the parameter counts as omitted. It adds `...` to a value only where characters were left out, records whether anything was left out, cuts once on a code point boundary, and appends `...(truncated)` only then. Sites to route through it or keep consistent with it, under `pgjdbc/src/main/java/org/postgresql/`: `core/v3/BindLog.java:43`, `:49`, `:58`, `:69`, `:75`, `:82`, `:88`, `:107`, `:123`, `:128`; `util/internal/LogMessageUtils.java:37`, `:65`, `:99`; `core/v3/QueryExecutorImpl.java:270`, `:1831`, `:1834`, `:1843`.
- Retest: For Bind and Parse with string, escape-format and hex bytea, byte[] and stream bytea, and supplementary characters, at every limit from 14 to the unlimited length plus 2: the result is within the limit; it equals the unlimited line when that fits; otherwise it says that something was left out; it has no unpaired surrogate.

### F9 minor: One long string takes the whole Bind line, cutting off its own type and every later parameter, while an oversized bytea is replaced by its size and the rest are still logged. (architecture,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: Someone debugging `INSERT (large_text, id)` loses the id and every other short parameter.
- Evidence:
  - fact: BindLog.java:100-102 gives appendQuotedStringPrefix all the room up to maxLogMessageLength, then appends `>,type=...`; line 131 cuts the last 14 characters of the whole line, so the prefix's own `...` is always cut away.
  - fact: Run at the reviewed head, limit 256, a 200000-character string then an int: the line ends `HHH...(truncated)`, with no type and no `$2`. With a 200000-byte bytea instead, `$2=<('42'::int4)>,type=INT4` is logged.
  - inference: Parse behaves alike: SQL longer than the limit fills the buffer (QueryExecutorImpl.java:1831), so the oid list is cut.
- Reproducer:

  ```java
  params.setStringParameter(1, repeat('H', 200_000), Oid.VARCHAR);
  params.setIntParameter(2, 42);
  BindLog.format("S_1", null, params, true, 256);
  // expected: type of $1 and $2 are logged, as after an oversized bytea
  // actual:   ...$1=<('HHH...HHH...(truncated)
  ```

- Proposed solution: The bounded writer of F29 fixes this where its room per value reserves `>,type=X` and the truncation suffix and, so that later parameters survive, gives one value only part of the limit. For the input below the line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<('HHH…HHH...>,type=VARCHAR,$2=<('42'::int4)>,type=INT4)`; the use.md sentence about `...(truncated)` has to cover a value cut this way. If F29 is deferred, this is deferred with it.
- Retest: With one oversized string followed by a short int, the dump at limit 256 contains the type of $1 and $2 and stays within the limit; the same holds for a string of supplementary characters.

### F30 minor: A bytea parameter backed by a stream renders as `?`, yet the dump picks `<N bytes>` from its stream length, so a line that fits `maxLogMessageLength` is logged as truncated. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-81` · Confidence: high

- Problem: It happens when the unlimited line ends within a few characters of the limit: the placeholder is longer than `?`, so the line loses the parameter's type or later parameters.
- Evidence:
  - fact: `PGbytea.toPGLiteral` returns `?` for a `StreamWrapper` over a stream when the context is idempotent (`util/PGbytea.java:225-228`), which `SimpleParameterList.toString(int, boolean)` always requests.
  - fact: `core/v3/BindLog.java:77` compares `estimated` (`2 * length + 11`), not the length of the rendered text, with the room left.
  - fact: Run at the reviewed head with `setBytea(1, stream, 100000)`: the unlimited line is ` FE=> Bind(stmt=S_1,portal=null,$1=<?>,type=BYTEA)` (50 characters); at maxLogMessageLength=50 the result is ` FE=> Bind(stmt=S_1,portal=null,$1=<...(truncated)`. With a second int parameter and the limit at the full length, 78, `$2` is lost.
- Reproducer:

  ```java
  params.setBytea(1, new ByteArrayInputStream(new byte[100_000]), 100_000);
  String full = BindLog.format("S_1", null, params, true, 0);
  BindLog.format("S_1", null, params, true, full.length());
  // expected: equals full
  // actual:   ...$1=<...(truncated)
  ```

- Proposed solution: The bounded writer of F29 fixes this: a stream-backed value renders as `?` without being read, and the placeholder is used only when that text does not fit (a `StreamWrapper` that holds bytes still renders as hex). For the input below the line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<?>,type=BYTEA)`. If F29 is deferred, this is deferred with it, or the change stops choosing `<N bytes>` from the estimate for stream-backed values.
- Retest: For a stream-backed bytea of 100000 bytes, alone and followed by an int, the dump at maxLogMessageLength = length of the unlimited line equals the unlimited line.

### F24 nit: The final truncate of a Bind or Parse line can split a surrogate pair and leave a lone surrogate in the log message. (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:47-49` · Confidence: high

- Evidence:
  - fact: LogMessageUtils.truncate cuts at `maxLength - 14` with no surrogate check; appendBounded, which cuts the Parse SQL, does the same.
  - fact: Run at the reviewed head: a VARCHAR of 9 'a', U+1F600, 100 'b' at maxLogMessageLength=63 returns a line with a high surrogate and no low surrogate.
- Reproducer:

  ```java
  params.setStringParameter(1, "aaaaaaaaa\uD83D\uDE00" + repeat('b', 100), Oid.VARCHAR);
  BindLog.format(null, null, params, true, 63);
  // actual:   ...$1=<('aaaaaaaaa\uD83D...(truncated)
  // expected: no unpaired surrogate
  ```

- Proposed solution: Make both cuts step back one character when they would fall after a high surrogate. For the input above the line then reads ` FE=> Bind(stmt=null,portal=null,$1=<('aaaaaaaaa...(truncated)`.
- Retest: For every limit from 50 to 75 with that value, and for Parse SQL with a supplementary character at the cut, the logged message has no unpaired surrogate.

## Findings without a class

### F4 major: No test checks that the driver applies maxLogMessageLength to the Bind and Parse records it logs, so Parse truncation and the property wiring can break unnoticed (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1830-1843` · Confidence: high

- Problem: The tests call BindLog.format and LogMessageUtils directly. The connection property, its default of 16384, the 0 and negative values, the whole Parse path and the call from sendBind could all stop limiting with the suite still green.
- Evidence:
  - fact: No file under pgjdbc/src/test mentions maxLogMessageLength or MAX_LOG_MESSAGE_LENGTH. The `FE=> Parse`/`FE=> Bind` matches there are comments, and the log patterns in BatchDeadlockTest match only Describe, Execute and Sync.
  - fact: Mutation report: all six mutants of `if (maxLogMessageLength > 0 && sbuf.length() >= maxLogMessageLength)` (QueryExecutorImpl.java:1834) survived, and the `break` at 1835 is never executed.
  - inference: PIT made no mutant for QueryExecutorImpl.java:270, 1831, 1843 or 1887-1888, so its report says nothing about them; replacing `LogMessageUtils.truncate(sbuf, ...)` with `sbuf.toString()` or passing 0 to BindLog.format would fail no assertion.
- Reproducer:

  ```java
  // connection with maxLogMessageLength=100, FINEST handler on org.postgresql.core.v3.QueryExecutorImpl
  // execute "SELECT ?, '<500 x>'" with a 500-character string parameter
  // expected: the " FE=> Parse(" and " FE=> Bind(" records are each <= 100 chars and end with ...(truncated)
  // current: no test asserts this
  ```

- Proposed solution: Add a test that connects with a small maxLogMessageLength, records FINEST records with TestLogHandler, runs a statement with long SQL and large parameters, and asserts the Parse and Bind records. Cover the default and 0 as well.
- Retest: A test fails when either sendParse or sendBind ignores the connection's maxLogMessageLength, and another shows that 0 logs the whole SQL and values.

### F5 major: unlimitedKeepsFullDump passes when 0 is treated as the 16384 default, because its dump is under 100 characters (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:177-190` · Confidence: high

- Problem: The claim that 0 disables the limit is untested: the test checks only the `$i=<` prefixes of three small ints, so neither a remaining limit nor a lost value fails it.
- Evidence:
  - fact: With `format` changed to replace a limit <= 0 with 16384, BindLogTest and LogMessageUtilsTest all pass with `./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest`.
  - fact: Mutation report: the mutant of `if (unlimited) {` (BindLog.java:58) survived, as did the one of `if (!unlimited) {` (line 49).
- Reproducer:

  ```java
  String big = repeat('x', 20_000);
  params.setStringParameter(1, big, Oid.VARCHAR);
  assertEquals(" FE=> Bind(stmt=S_full,portal=null,$1=<('" + big + "')>,type=VARCHAR)",
      BindLog.format("S_full", null, params, true, 0));
  ```

- Proposed solution: Use a string parameter longer than 16384 characters and compare the whole line with the expected dump.
- Retest: A test fails when a limit of 0 truncates a value longer than the default, or omits any value.

### F6 major: No test can tell whether a value is rendered before it is cut, so the claim that oversized values are not materialized is unchecked (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:106-126` · Confidence: high

- Problem: The test asserts only the output, which looks the same when toString() builds the whole value and discards it. That allocation is the OOM the change is meant to prevent.
- Evidence:
  - fact: With `params.toString(i, ...)` added inside the `estimated < 0` branch of BindLog.format, BindLogTest and LogMessageUtilsTest all pass with `./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest`.
  - fact: `assertFalse(log.contains(huge))` (line 124, and line 85) cannot fail while the length assertion above it holds: a 256-character line cannot contain the value.
  - fact: Mutation report: the mutants of `estimated > remaining` and `if (usePrefix)` (BindLog.java:90-99) survived, since the fallback at line 108 builds the full literal and prints the same prefix.
  - fact: The test writes its value into the private paramValues array by reflection; the SimpleParameterList setters store only String, byte[], StreamWrapper, ByteStreamWriter or the null marker, all of which estimateLogSize sizes.
- Reproducer:

  ```java
  final int[] calls = {0};
  Object unknown = new Object() {
    @Override public String toString() { calls[0]++; return "U"; }
  };
  // ... BindLog.format(null, null, params, true, 256);
  assertEquals(0, calls[0], "toString() calls");
  ```

- Proposed solution: Observe the rendering itself: count toString() calls on the injected value, and use a ByteStreamWriter or InputStream that records whether it was read for the oversized bytea case. Strings need a seam or an allocation measurement, or the pull request should say this is unverified.
- Retest: The unknown-type test fails when toString() is called; an oversized bytea test fails when its source is read.

### F7 minor, pre-existing: With `preferQueryMode=simple`, the FINEST `FE=> SimpleQuery` line still logs every bind value inlined into the SQL, with no length limit. (correctness,reliability,change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2296-2300` (outside the diff) · Confidence: high

- Problem: Large or numerous bind parameters still build an unlimited FINEST record on this path, and maxLogMessageLength has no effect on it.
- Evidence:
  - fact: QueryExecutorImpl.java:2296-2300: `String nativeSql = query.toString(params, ...)` then `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql);`, with no use of maxLogMessageLength. The base has the same call.
  - fact: QueryExecutorImpl.sendOneQuery returns through sendSimpleQuery when QUERY_EXECUTE_AS_SIMPLE is set, before sendParse or sendBind.
  - fact: The note added to docs/content/documentation/logging.md names the traces that are not limited (ErrorMessage, NoticeResponse, AsyncNotify, ParameterStatus, getObject) and leaves this one out.
  - inference: A log formatter that expands `{0}` builds a second copy of the whole SQL, the same symptom the change removes from Bind.
- Reproducer:

  ```java
  // preferQueryMode=simple, maxLogMessageLength=256, logger level FINEST
  ps.setString(1, "x".repeat(1_000_000)); // on "SELECT ?"
  ps.execute();
  // actual:   the "FE=> SimpleQuery" record is over 1000000 characters
  // expected: at most 256
  ```

- Proposed solution: Limit the logged copy of this message with maxLogMessageLength; the SQL sent to the server stays whole. Make the copy only when FINEST is loggable, since `truncate` would otherwise run on every simple query. Name SimpleQuery in the property documentation. With a limit of 100 and a 10000-character string the record reads ` FE=> SimpleQuery(query="SELECT ('xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...(truncated)`.
- Retest: With preferQueryMode=simple, FINEST and maxLogMessageLength=256, the SimpleQuery record is at most 256 characters for a 100000-character string parameter and for a plain Statement with a literal of that size, and the server still receives the whole SQL.
- Disposition: extend_scope
- Follow-up: not filed

### F8 minor: `use.md` says a trace over the limit ends with `...(truncated)`, but some shortened traces have no such marker: one with the `<N bytes>` placeholder, and a string-valued `bytea` that loses only its closing quote and cast. (docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A reader or a script that looks for `...(truncated)` to find incomplete traces misses these.
- Evidence:
  - fact: use.md:530-531: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: Run at the reviewed head with maxLogMessageLength=256, a 200000-byte bytea and an int: ` FE=> Bind(stmt=S_1,portal=null,$1=<<200000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: Run at the reviewed head: 30 'b' bound as a string with `Oid.BYTEA` at limit 84 (unlimited length 90) is logged as `$1=<('bbbbbbbbbbbbbbbbbbbbbbbbbbbbbb...>,type=BYTEA)`, with all the content and no `...(truncated)`.
- Proposed solution: Say that a `bytea` value whose literal does not fit is logged as its size, `<N bytes>`, that a value cut short ends in `...`, possibly on a line without `...(truncated)`, and that `...(truncated)` marks a line that was cut or has parameters left out. A change to the code that marks these lines instead also resolves this.
- Retest: use.md describes every form of shortened trace the code emits; the placeholder case and the string-valued bytea case above each either carry the documented marker or are documented as not carrying it.

### F13 minor: The `estimateLogSize` Javadoc promises a lower bound on the rendered length, in raw bytes for binary payloads, but the method returns `2 * n + 11` and can exceed the rendered length many times over. (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:498-510` · Confidence: high

- Problem: A maintainer who trusts the lower bound would drop or replace a value whenever the estimate exceeds the room left, which loses values that render short, such as a text stream.
- Evidence:
  - fact: SimpleParameterList.java:503 and 507-508 promise "a non-negative lower bound on rendered log size" and "raw bytes for binary payloads"; lines 521-532 return `2 * length + 11` for byte[], StreamWrapper and ByteStreamWriter.
  - fact: Run at the reviewed head: a 100000-byte text stream set with setText renders as `('<stream of 100000 bytes>')` while the estimate is 200011; a binary int8 renders as `('1'::int8)`, 11 characters, while the estimate is 27.
- Proposed solution: Describe the result as an estimate of the bytea hex literal length (`2n + 11`) for byte and stream values and the raw character count for strings, with no lower-bound or raw-bytes claim.
- Retest: Every statement of the Javadoc about the return value holds for a `setText` stream and for a binary int8 parameter.

### F14 minor: No test logs a bytea that fits the limit, or a byte[] or ByteStreamWriter bytea, so the hex-length sizing is unchecked (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: The only bytea test is one oversized StreamWrapper. Always printing `<N bytes>` passes, and so does a wrong size for ByteStreamWriter, which setObject callers reach.
- Evidence:
  - fact: With `if (estimated > remaining)` (BindLog.java:77) replaced by `if (true)`, BindLogTest and LogMessageUtilsTest all pass with `./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest`.
  - fact: Coverage: BindLog.java:82-85 (rendering a bytea that fits), SimpleParameterList.java:531 (ByteStreamWriter estimate), 544 and 550 (byte[] and ByteStreamWriter byte counts) and 514 (unset parameter) are not executed.
  - fact: Mutation report: the mutants of the `2 * n + 11` estimates at SimpleParameterList.java:522 and 528 survived; those at line 531 are reached by no test.
- Reproducer:

  ```java
  params.setBytea(1, new byte[] {1, 2}, 0, 2);
  // expected: the line contains the literal '\x0102'::bytea, not <2 bytes>
  params.setBytea(1, writerOfLength(10_000));
  // expected: <10000 bytes>, and the writer is never invoked
  ```

- Proposed solution: Add cases for a small bytea logged in full, the limit at and one below the literal's 2n+11 characters, an oversized ByteStreamWriter, and an unset parameter.
- Retest: Tests fail when a fitting bytea is replaced by a placeholder, when the estimate differs from the literal length at the boundary, and when an oversized ByteStreamWriter is rendered.

### F15 minor: The escaping and safe-cut rules of appendQuotedStringPrefix have no test: standard_conforming_strings=off, quotes, surrogate pairs (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:111-128` · Confidence: high

- Problem: The Javadoc promises an escaped prefix that does not end inside a surrogate pair or a doubled quote. Every test passes standardConformingStrings=true and ASCII text without quotes or backslashes.
- Evidence:
  - fact: With the standard_conforming_strings branch changed so that quotes are no longer doubled, BindLogTest and LogMessageUtilsTest all pass with `./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest`.
  - fact: Coverage: LogMessageUtils.java:114-115 (NUL), 119 (quote doubling), 123-126 (standard_conforming_strings off), 148-149 (no room for content), 155 (surrogate pair) and 161 (doubled quote) are not executed; LogMessageUtilsTest has no case for this public method.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "a\\b'c", null, false, 100);
  assertEquals("('a\\\\b''c...", sb.toString());
  ```

- Proposed solution: Add LogMessageUtilsTest cases that call appendQuotedStringPrefix with exact expected output: quote and backslash with the setting on and off, a cut between the two halves of a surrogate pair, a cut inside and just after a doubled quote, and a room of 3 or fewer.
- Retest: Tests with literal expected strings fail when quote or backslash doubling is removed for either standard_conforming_strings setting, or when a cut leaves a lone high surrogate or half of a doubled quote.

### F16 minor: BindLogTest and LogMessageUtilsTest assert fragments through assertTrue instead of the expected line (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:48-53` · Confidence: high

- Problem: The dumps are deterministic, yet the tests check prefixes such as `$1=<`, `...` or the suffix. Wrong values, types or cut positions pass, and several failures print only `expected: <true> but was: <false>`.
- Evidence:
  - fact: smallBindIsNotTruncated (lines 48-53) checks no value and no type; its assertions have no message.
  - fact: `log.contains("...")` (line 87) is also satisfied by `...(truncated)`, so it does not show that the value prefix ends with an ellipsis.
  - fact: truncateAppendsSuffix and appendBoundedTruncates (LogMessageUtilsTest.java:33-36, 63-66) check length, prefix and suffix separately where one literal states the result.
- Reproducer:

  ```java
  assertEquals(" FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4,$2=<('2'::int4)>,type=INT4)", log);
  // derive the literal from SimpleParameterList's rendering and check it once
  ```

- Proposed solution: Compare the whole returned string with a literal using assertEquals.
- Retest: For a small two-parameter dump and one truncated dump, a test compares the whole line, and fails when a value or type is wrong.

### F17 minor: The small-limit and exact-fit partitions of appendBounded and BindLog.format are untested (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:71-81` · Confidence: high

- Problem: A limit that leaves room for only part of the suffix, a full buffer, a value that exactly fills the room, and a limit shorter than the Bind header have no case.
- Evidence:
  - fact: Coverage: LogMessageUtils.java:72 and 79-80 are not executed; BindLog.java:109 (cut after rendering a String) is not executed.
  - fact: Mutation report: the boundary mutants at LogMessageUtils.java:44, 71, 74 and 78 survived.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(sb, "abcdefghijklmnopqrstuvwxyz", 7));
  assertEquals("pre:...", sb.toString());
  ```

- Proposed solution: Add appendBounded cases with 0, 14 and 15 characters of room and a value of exactly the room, and a format case with a limit below the header length.
- Retest: Tests with literal results exist for a value of exactly the remaining room (appended whole), one longer, and a room smaller than the suffix.

### F18 minor: No test reads back maxLogMessageLength through BaseDataSource, so an empty setter passes (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1857-1868` · Confidence: high

- Evidence:
  - fact: Mutation report: removing the `PGProperty.set` call in setMaxLogMessageLength and returning 0 from the getter both survived; PGPropertyTest.dataSourceProperties checks that the accessors exist.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  assertEquals(16384, ds.getMaxLogMessageLength());
  ds.setMaxLogMessageLength(100);
  assertEquals(100, ds.getMaxLogMessageLength());
  ```

- Proposed solution: Set a value on PGSimpleDataSource and assert the getter returns it.
- Retest: A test fails when the setter stores nothing or the getter returns a constant.

### F20 minor: The change adds `maxLogMessageLength` and truncates FINEST Bind/Parse lines by default, but `CHANGELOG.md` has no entry. (change-description,compatibility)

no line · Confidence: high

- Problem: Someone who relies on FINEST traces gets truncated lines after upgrading and finds nothing that names the property that restores the full dump.
- Evidence:
  - fact: `CHANGELOG.md` is not among the changed files, and it keeps a hand-written `## [Unreleased]` section with entries for other changes.
  - fact: PGProperty.java:476 sets the default to `16384`.
- Proposed solution: Add an Unreleased entry that states the new property, that Bind/Parse dumps longer than 16384 characters now end with `...(truncated)`, and that `maxLogMessageLength=0` restores the previous output.
- Retest: `CHANGELOG.md` under Unreleased names `maxLogMessageLength`, its default and how to get the old behavior.

### F21 minor: The connection properties table in `README.md` has no row for `maxLogMessageLength`. (change-reach,docs-pages)

`README.md:114` (outside the diff) · Confidence: high

- Problem: README readers do not learn that FINEST Bind and Parse lines are now shortened by default, or how to turn that off.
- Evidence:
  - fact: README.md lists sibling properties such as `logServerErrorDetail` (line 114), `logUnclosedConnections` and `maxResultBuffer`; it does not mention maxLogMessageLength.
- Retest: README.md has a maxLogMessageLength row with type Integer, default 16384, and the meaning of 0.

### F22 minor: Should the property be renamed before release, given that `maxLogMessageLength` reads as a limit on every driver log message but limits only the FINEST Bind and Parse dumps? (question) (least-surprise)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:474-477` · Confidence: medium

- Problem: The name becomes a compatibility promise once released, and a user who sets it to limit log volume or memory still gets unlimited value traces.
- Evidence:
  - fact: PGProperty.java:477: "Does not bound server ErrorMessage/NoticeResponse/AsyncNotify/ParameterStatus or PgConnection.getObject traces."
  - fact: PgConnection.java:781 logs `Constructing object from type={0} value=<{1}>` with the full value.
  - fact: Commit 925a438: "Document that maxLogMessageLength bounds Bind and Parse dumps only."
- Retest: Settled by a maintainer accepting the general name with the documented Bind/Parse scope, or by a rename that states that scope, or by applying the property to the other value-carrying traces.

### F25 nit: An oversized bytea is logged as `<<10000 bytes>>`, with doubled angle brackets that read like a typo or an unfilled placeholder. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78` · Confidence: high

- Evidence:
  - fact: Rendered by calling BindLog.format with a 10000-byte bytea and an int: ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`. The outer `<...>` is the `$i=<` wrapper and the inner pair comes from BindLog.java:78, `"<" + byteaBytes + " bytes>"`.
- Proposed solution: The line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<10000 bytes>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
- Suggestion:

  ```java
            LogMessageUtils.appendBounded(sbuf, byteaBytes + " bytes", maxLogMessageLength);
  ```

- Retest: The same call renders `$1=<10000 bytes>` or another form with one pair of angle brackets.

### F26 nit: The new note in `logging.md` says to see the connection parameters documentation but does not link to it. (docs-pages)

`docs/content/documentation/logging.md:33` · Confidence: high

- Evidence:
  - fact: logging.md:33: "See the connection parameters documentation for details." There is no link.
- Proposed solution: Link the phrase to the page that documents maxLogMessageLength.
- Retest: The note links to the page that documents maxLogMessageLength.

### F28 nit: The `estimated < 0` branch and its `...(unestimated)` placeholder are reached by no bindable type, only by the int overflow of `2 * length + 11` for a payload of 1 GiB or more. (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:69-73` · Confidence: high

- Problem: The guard against unknown types protects no current input, and the one real input that reaches it loses its size in the log.
- Evidence:
  - fact: Every setter in SimpleParameterList stores byte[], String, StreamWrapper, ByteStreamWriter, or NULL_OBJECT, and estimateLogSize handles each; BindLogTest reaches the branch only by writing into `paramValues` by reflection.
  - fact: Commit 5ce8aaff added it on review: "Treat estimateLogSize < 0 (unknown type) as unestimated and use a placeholder instead of fully materializing via toString".
  - inference: For a length of 2^30 or more the int expression is negative, so that value is logged as `...(unestimated)` instead of its size.
- Proposed solution: Compute the size in long. The unknown-type branch and its reflection test can then go, unless the reviewer who asked for it wants it kept for future types.
- Retest: A bytea bound with a declared length of 2^30 (setBytea with a stream, which is not read) is logged as its size or as `?`, not as `...(unestimated)`.

## Class C2: Cut string values are rendered by a second, hand-written literal renderer

Root cause: appendQuotedStringPrefix quotes and cuts values itself instead of reusing the existing quoting code on a bounded substring.

### F10 minor: `appendQuotedStringPrefix` documents a `type` argument for `::cast` that it never reads, so `typeNameForCast` is dead code, and the method also carries an empty `if` and notes to the author. (correctness,comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136-150` · Confidence: high

- Problem: A reader expects a cast in the output and cannot tell whether the empty branch is unfinished work.
- Evidence:
  - fact: LogMessageUtils.java:99-171: `type` appears only in the signature, though the Javadoc says "SQL type name for {@code ::cast}"; BindLog.java:100 and 109 pass `typeNameForCast(oid)`.
  - fact: LogMessageUtils.java:138-143 is an `if` whose body is only comments; line 107 says `(review: never build the full literal)` and lines 163-165 narrate the author's reasoning (`If cut ends on ' that started a doubling and we already decremented, fine.`).
  - fact: `room` (lines 131-134) repeats `remaining` (102-105), and `cut < 0` (166) cannot occur. BindLog.java:94 tests `typeName != null && !"?".equals(typeName)`, but Oid.toString returns a name or `<unknown:N>`.
- Proposed solution: Remove the parameter with its `@param`, `typeNameForCast`, the empty `if`, the unreachable checks, and the reasoning comments. Replacing the method as F12 asks removes these too.
- Retest: No unused parameter, empty conditional, or comment referring to a review remains, and no code computes a cast type that nothing appends.

### F11 minor: The quote guard in `appendQuotedStringPrefix` splits a doubled quote that the Javadoc says it keeps whole. (comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-162` · Confidence: high

- Evidence:
  - fact: LogMessageUtils.java:157-161 tests only that the characters on both sides of the cut are quotes, which is also true between two complete pairs.
  - fact: Run at the reviewed head: `appendQuotedStringPrefix(sb, "''''''''", "varchar", true, 9)` on an empty builder gives `(''''...`, three escaped quotes after the opening one.
  - inference: Through BindLog the final truncate removes this end of the line, so only a direct caller of the public method sees it.
- Proposed solution: Drop the doubled-quote promise from the Javadoc, or make the guard count the run of quotes before the cut. Replacing the method as F12 asks removes the guard.
- Retest: For a value of eight quotes and every maxLength from 6 to 20, an even number of escaped quotes follows the opening one, or the Javadoc no longer promises it.

### F12 minor: `appendQuotedStringPrefix` re-implements the literal escaping of `Utils.escapeLiteral`. (architecture,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:111-128` · Confidence: medium

- Problem: The limited and unlimited paths can drift in how they render the same value.
- Evidence:
  - fact: LogMessageUtils.java:111-128 branches on standardConformingStrings and doubles quotes and backslashes as Utils.doAppendEscapedLiteral does; SimpleParameterList.quoteAndCast, which the unlimited path uses, calls Utils.escapeLiteral.
  - fact: They already differ on NUL: Utils.escapeLiteral throws SQLException, the copy appends the NUL and continues.
- Proposed solution: Quote a bounded substring through the existing quoting code and cut the result, keeping a surrogate-pair check; a marker appears only where characters were left out.
- Retest: Bind logging has one implementation of literal escaping, and a huge string still logs a bounded readable prefix.

## Class C3: `cap` used for a limit

Root cause: The change words its length limit as a cap, against the word list in AGENTS.md.

### F19 minor: The new comments, docs and test names say `cap`, `capped` and `hard length cap`, which AGENTS.md tells authors to write as `limit` or to replace with what the limit does. (comments,vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:13-19` · Confidence: high

- Evidence:
  - fact: AGENTS.md: `| ceiling, cap | limit | As noun and as verb: limit a length, do not cap it. |` and `| hard cap, soft cap | say what the limit does |`; the list also binds identifiers.
  - fact: Occurrences: BindLog.java:14; QueryExecutorImpl.java:3417; SimpleParameterList.java:556; LogMessageUtils.java:13, 62, 97; logging.md:29; BindLogTest.java:22, 57 (`manyBindsAreCapped`), 68, 71, 72, 84, 85, 123.
- Proposed solution: Use `limit` in each place, rename manyBindsAreCapped (for example to manyBindsStayWithinTheLimit), and in BindLog.java:14 say that the line is no longer than maxLogMessageLength.
- Retest: No added line or identifier uses cap or capped for a limit.

## Held until the code is settled

### F23 minor: The two review follow-up commits and the merge of master would land in history as separate commits; squash them into the first and rebase. (change-description)

no line · Confidence: medium

- Problem: The middle commit describes behavior the last one removes, so `git log` and bisect readers get a state that was never meant to ship.
- Evidence:
  - fact: The branch is 632b5f1, 5ce8aaf (`Address davecramer's review on #4332`), merge ea77f52, and 925a438 (`address Bind log cap review`).
  - fact: 5ce8aaf says `Label oversized placeholders as "~N chars"`; no `~N chars` text exists at 925a438.
  - inference: The base history is linear and mostly lacks the `(#n)` suffix of squash merges, so the branch commits likely survive the merge.
- Retest: The branch is one commit, or each commit describes a change that survives, with no merge commit.

### F27 nit: The commit subject and bodies say `cap`, which AGENTS.md tells commit messages to write as `limit`. (change-description,vocabulary)

no line · Confidence: high

- Evidence:
  - fact: 632b5f1 subject: `fix: cap FINEST Bind/Parse log message length to avoid OOM`; 5ce8aaf: `fix: tighten Bind log cap for unknown sizes and review nits`; 925a438: `fix: address Bind log cap review (literal size, prefix, package)`.
  - fact: AGENTS.md applies its word list to `commit messages, and pull request descriptions`.
- Proposed solution: When rewording the commits, use a subject such as `fix: limit the length of FINEST Bind/Parse log messages to avoid OOM`.
- Retest: The surviving commit messages and the title say `limit`.

## Needed to complete the review

- The text of issue #995 was not available. If it asks for bounded logging beyond Bind and Parse, such as under preferQueryMode=simple, F7 becomes a gap in what this change promises to fix and would be major.
