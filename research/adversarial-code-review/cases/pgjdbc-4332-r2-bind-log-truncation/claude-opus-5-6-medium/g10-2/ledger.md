# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

874745258455be18708d91a24cc98a0ae5ae85a3..925a438557e6fc64cb330ff814b397e1dd303161 · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (6 major, 21 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (single, profile medium), tests (single, profile medium; not read: 0 of 706 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), measurements (diff coverage 129 of 170 changed lines, 88 of 131 branches; 217 mutants: 85 killed, 98 survived, 34 reached by no test; database tests could not run), family-sweep (D1 (where a cut may fall), root cause F29; D2 (whether the text fits the limit), root cause F30; one sweep, because both share BindLog.format); skipped: concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), formats (no file format a person writes by hand changed), helm-charts (no Helm chart changed), agent-instructions (no instructions file or decision record changed); failed: none
Not checked: The Bind, Parse, and SimpleQuery log lines against a live PostgreSQL server: no server was available, so the Bind and Parse lines were rendered in memory, the SimpleQuery line was only read in the code, and the driver's database tests could not run

## Class C1: A cut falls at a character count, not at the end of a parameter, number, or character

Root cause: F29: the place of a cut is decided in 16 places in `BindLog.format`, `sendParse`, and `LogMessageUtils`, on text that no longer shows where a parameter, a number, or an escaped source character ends.

### F2 major: A truncated trace can still end in a dangling `,$i=<`, and the test for it passes with the check it covers removed (correctness,change-description,tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:122-131` · Confidence: high

- Problem: The check before the prefix (lines 49-55) does not help, because the final `truncate` cuts 14 characters back, into a prefix that did fit. The same cut can leave half of a surrogate pair, one quote of a doubled pair, or part of a number: a size of 1000000000 bytes is logged as `<1000`, and parameter `$11` as `$1`.
- Evidence:
  - fact: Commit 5ce8aaff: "Avoid dangling ",$i=<" fragments by checking budget before the prefix".
  - fact: Run at the head with 30 `varchar` parameters `bb1` to `bb30`: for 82 of the 340 limits from 60 to 399, the trace ends inside a parameter prefix or right after its comma. Limit 76 gives ` FE=> Bind(stmt=S_1,portal=null,$1=<('bb1')>,type=VARCHAR,$2=<...(truncated)`.
  - fact: `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` (BindLogTest.java:139-155) uses only limit 80, where the cut falls inside the first value. With the check at BindLog.java:51 disabled, all 17 tests of `BindLogTest` and `LogMessageUtilsTest` pass.
  - fact: Run with one `varchar` of 20,000 U+1F600 characters at limit 16383: the character before `...(truncated)` is a high surrogate without its low surrogate.
  - fact: Run with a stream of 1000000000 bytes: all limits from 52 to 60 show part of its size; limit 55 gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<1000...(truncated)`.
  - fact: Run with a `varchar` of 40 times `ab'`: 38 of the limits from 60 to 230, such as 211, leave one quote of a doubled pair. With 12 int4 parameters of value 123456, limit 369 ends in `,type=INT4,$1...(truncated)`, where the cut parameter is `$11`.
  - inference: The check never changes the text: where it fires, less room is left than the suffix needs, so `truncate` cuts at `maxLogMessageLength - 14` with or without it.
- Reproducer:

  ```java
  @ParameterizedTest
  @ValueSource(ints = {55, 80, 119})
  void aCutLineDoesNotEndInAParameterPrefix(int maxLen) throws SQLException {
    // the three parameters of budgetExhaustionDoesNotLeaveDanglingParameterPrefix
    String log = BindLog.format("S_dangle", null, params, true, maxLen);
    // current at 119: ...,type=VARCHAR,$2=<...(truncated)
    // expected:       no line ends in a prefix without a value; only 80 passes at the head
    assertFalse(log.endsWith("=<" + LogMessageUtils.TRUNCATION_SUFFIX), log);
  }
  ```

- Proposed solution: Fix the cut with F29, which places it only after a complete unit. The reproducer's lines then read ` FE=> Bind(stmt=S_dangle,portal=null...(truncated)` at limit 55 and ` FE=> Bind(stmt=S_dangle,portal=null,$1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')>,type=VARCHAR...(truncated)` at limit 119. Run the test over limits where the cut falls inside or just after a prefix. If F29 is deferred, this finding is deferred with it.
- Retest: With the three parameters of the test, no limit from 37 to 140 gives a line that ends in `=<` or `=<...(truncated)` (55 and 119 fail at the reviewed head), and a test asserts this for such limits. For 30 short `varchar` parameters, no limit from 60 to 399 gives a line in which `,`, `,$`, `,$2`, `,$2=`, or `,$2=<` stands directly before `...(truncated)`. For a `varchar` of U+1F600 characters, no line holds an unpaired surrogate at limits 16383 and 16384. A stream of 1000000000 bytes gives no line with only part of its size at limits 52 to 60, a `varchar` of 40 times `ab'` gives no line with one quote of a pair directly before `...` at limits 60 to 230, and 12 int4 parameters of value 123456 give no line that ends in `,$1...(truncated)` at limit 369.

### F29 major: Where a log line may be cut is decided in 16 places, and 10 of them can leave a prefix, a number, a surrogate pair, or a doubled character incomplete (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:37-51` · Confidence: high

- Problem: A value is cut first by `appendBounded` or `appendQuotedStringPrefix`, and the finished line is then cut again 14 characters earlier by `truncate`. A correction in one of them is therefore undone by the next.
- Evidence:
  - fact: Run with a `varchar` of 40 times `ab'`: for 38 of the 155 limits from 60 to 230 that truncate the line, the final `truncate` leaves one quote of a doubled pair. At limit 211 the whole value had been appended before that cut.
  - fact: Run with a stream of 1000000000 bytes at limit 55: ` FE=> Bind(stmt=S_1,portal=null,$1=<<1000...(truncated)`, which reads as a size of 1000.
  - fact: Run with 12 int4 parameters at limit 369: the line ends in `$10=<('123456'::int4)>,type=INT4,$1...(truncated)`, although the parameter it cut is `$11`.
  - inference: `truncate` receives finished text, in which the end of a parameter, an OID, or an escaped source character is no longer marked.
  - fact: A prototype of the proposed class, used by `BindLog.format` and `sendParse`, gives no incomplete unit for any of these inputs, exceeds no limit, and passes the 17 tests of `BindLogTest` and `LogMessageUtilsTest`. Without units inside the hex literal, 8162 bytes and an int4 at limit 16384 give the 45-character line quoted in the proposed solution.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setBytea(1, new ByteArrayInputStream(new byte[0]), 1000000000);
  String log = BindLog.format("S_1", null, params, true, 55);
  // current:   FE=> Bind(stmt=S_1,portal=null,$1=<<1000...(truncated)
  // expected:  FE=> Bind(stmt=S_1,portal=null...(truncated)
  assertFalse(log.contains("<1000..."), log);
  ```

- Proposed solution: Decide the cut in one place: a class in `LogMessageUtils`'s package that holds one log line and its limit, and that both `BindLog.format` and `sendParse` append to. The caller marks the end of each complete unit: a parameter with its prefix and type, a size placeholder, a type OID, one source character with its escaping, or one byte of a hex literal. Text that completes no unit, such as `,$2=<` or `('`, is no place to cut. The class records the last marked position that leaves room for `...(truncated)`. When appended text exceeds the limit, it returns to that position, appends the suffix, and accepts nothing more. No other code cuts the text. A limit too small for the opening of the line leaves only `...(truncated)`.
  
  The bytes of a hex literal have to be units. Otherwise a `bytea` of 8162 bytes that fits at limit 16384 disappears when an int4 follows it, and the line is only ` FE=> Bind(stmt=S_1,portal=null...(truncated)`. Correcting the cut in each method separately would still miss a unit that ends in the 14 characters `truncate` removes.
  
  The line with 12 int4 parameters then ends in `$10=<('123456'::int4)>,type=INT4...(truncated)` at limit 369.
  
  Places that decide a cut today, wrong: LogMessageUtils.java:48, LogMessageUtils.java:82, LogMessageUtils.java:152-162, BindLog.java:49-55, BindLog.java:78, BindLog.java:112, BindLog.java:122-126, BindLog.java:128-131, QueryExecutorImpl.java:1831, QueryExecutorImpl.java:1833-1843. Right: LogMessageUtils.java:44-46, LogMessageUtils.java:78-81, LogMessageUtils.java:108, LogMessageUtils.java:145-150, BindLog.java:70, BindLog.java:82.
- Retest: At every limit from 60 to 230, a `varchar` of 40 times `ab'` gives an even number of quotes in the run directly before `...` (63 and 211 fail at the reviewed head). A stream of 1000000000 bytes gives no line that contains only part of its size at limits 52 to 60 (all nine fail). With 12 int4 parameters of value 123456, no limit from 40 to 450 gives a line in which part of a parameter prefix stands directly before `...(truncated)` (369 fails). A Parse line ends in no partial OID and no unpaired surrogate at limits 60 to 247, for the two statements of F31.

### F5 minor: `appendQuotedStringPrefix` can cut inside a doubled quote, which its Javadoc rules out, and no test covers quotes, backslashes, or surrogate pairs (correctness,comments,tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-162` · Confidence: high

- Problem: The check looks at the characters on both sides of the cut. Both are also quotes when the cut falls between two complete pairs, and the check then moves the cut into the first pair. A doubled backslash, written when `standard_conforming_strings` is off, is not checked at all.
- Evidence:
  - fact: LogMessageUtils.java:90-91: "without ending inside a surrogate pair or a doubled quote".
  - fact: Run at the head: `ab''cdefgh` at `maxLength` 9 gives `('ab'...`, with one quote of a pair. `ab\\cdefgh` (two backslashes) with `standardConformingStrings` false gives `('ab\...` at 8.
  - fact: The coverage report lists as not executed: line 119 (doubling a quote), lines 123-126 (`standard_conforming_strings` off), line 155 (the surrogate step), and line 161 (the quote step).
  - fact: The surrogate step is right at the head for `ab` followed by two emoji at limits 4 to 14; no test records that.
  - fact: A cut that this method places correctly can still be undone: `BindLog.format` appends `>,type=VARCHAR` after it, and `truncate` cuts again 14 characters before the limit. With a `varchar` of 40 times `ab'`, 38 of the limits from 60 to 230 leave one quote of a pair, and with 40 times `a\` and `standardConformingStrings` false, 38 leave one backslash.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "ab''cdefgh", null, true, 9);
  // current:  ('ab'...
  // expected: ('ab''...   (the first quote, doubled, fits)
  assertEquals("('ab''...", sb.toString());
  ```

- Proposed solution: Fix it with F29, where one source character with its escaping is a unit, so no code has to look for a split pair in escaped text. Add tests through `BindLog.format` for a run of quotes, a backslash with `standard_conforming_strings` off, and a surrogate pair at the cut. A test of `appendQuotedStringPrefix` alone does not show the later cut. If F29 is deferred, this finding is deferred with it.
- Retest: At every limit from 60 to 230, `BindLog.format` for a `varchar` of 40 times `ab'` gives an even number of quotes directly before `...` (63 and 211 are odd at the reviewed head), and for 40 times `a\` with `standardConformingStrings` false an even number of backslashes (60 and 63 are odd). Where `appendQuotedStringPrefix` still exists, `ab''cdefgh` and `a'''bcdefgh` at every `maxLength` from 6 to 14 give an even number of quotes after the opening `('` (9, and 8 and 10, are odd). Tests cover quotes, backslashes, and a surrogate pair at the cut.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F31 minor: A truncated Parse trace can end in half a surrogate pair or in part of a type OID, such as `oids={104...(truncated)` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1831-1843` · Confidence: high

- Problem: A partial OID is itself a number, so a reader can look up `104` where the driver sent `1043`. The cut in the SQL text splits any character outside the Basic Multilingual Plane that it falls on, and the log then holds an invalid character.
- Evidence:
  - fact: Run through a `QueryExecutorImpl` over canned bytes, with 100 U+1F600 characters in an SQL literal: 94 of the 188 limits from 60 to 247 leave a high surrogate without its low surrogate directly before `...(truncated)`. With 20000 such characters it also happens at the default limit of 16384.
  - fact: Run the same way with 20 `varchar` parameters, whose full line has 215 characters: 52 limits from 129 to 214 end in part of an OID (`1`, `10`, or `104`). Limit 131 gives `...$19,$20",oids={104...(truncated)`.
  - fact: LogMessageUtils.java:82, `sb.append(value, 0, remaining - TRUNCATION_SUFFIX.length())`, and LogMessageUtils.java:48 cut at a character count and check nothing at the cut.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder("p:");
  // ten U+1F600 characters; sendParse passes the SQL text the same way
  LogMessageUtils.appendBounded(sb, repeat("\uD83D\uDE00", 10), 21);
  // current:  p:, two U+1F600, an unpaired \uD83D, ...(truncated)
  // expected: p:, two U+1F600, ...(truncated)
  assertEquals("p:\uD83D\uDE00\uD83D\uDE00...(truncated)", sb.toString());
  ```

- Proposed solution: Fix it with F29, which lets the SQL text be cut only after a complete character and the list only after a complete OID. At limit 131 the line then reads ` FE=> Parse(stmt=null,query="select $1,$2,$3,$4,$5,$6,$7,$8,$9,$10,$11,$12,$13,$14,$15,$16,$17,$18,$19,$20",oids={...(truncated)`. If F29 is deferred, this finding is deferred with it.
- Retest: For `select '` followed by 100 U+1F600 characters and `'`, no limit from 60 to 247 gives a Parse line with an unpaired surrogate (60 and 62 do at the reviewed head). For `select` with 20 `varchar` parameters, no limit from 129 to 214 gives a line in which `{1`, `{10`, `{104`, `,1`, `,10`, or `,104` stands directly before `...(truncated)` (129, 130, and 131 do).
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

## Class C3: Whether text fits the limit is decided from estimates and from parts of the line

Root cause: F30: `BindLog.format`, `estimateLogSize`, and `LogMessageUtils` decide in 16 places whether text fits, each with its own definition of the text it measures.

### F1 major: A string parameter that fits the limit is logged as if it had been cut: `...` replaces its closing `')` (correctness,result-fidelity,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-99` · Confidence: high

- Problem: This happens when the value fits in the room left but twice its length does not. At the default limit, with one `varchar` parameter, that is every value of 8168 to 16329 characters. A reader of the trace concludes that data is missing when all of it is there.
- Evidence:
  - fact: BindLog.java:95 tests the largest possible escaped length, `2L * estimated + 4 + castExtra > remaining`, and then calls `appendQuotedStringPrefix`, which always ends the value with `...` (LogMessageUtils.java:170).
  - fact: Run at the head with a 9000-character `varchar` and limit 16384: 9056 characters ending in `xxx...>,type=VARCHAR)`. With limit 0 the complete line has 9055 characters and ends in `xxx')>,type=VARCHAR)`.
  - fact: A zero byte has the same effect at any larger limit: for `ab`, a zero byte, and 300 `c` characters, the complete line has 58 characters, because `quoteAndCast` ends the literal at the zero byte. SimpleParameterList.java:525 measures the whole string, and limit 100 gives a line that ends in `ccc...(truncated)`.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, repeat('x', 40), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, params, true, 100);
  // current:  ...$1=<('xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...>,type=VARCHAR)
  // expected: ...$1=<('xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx')>,type=VARCHAR)   (95 characters)
  assertEquals(BindLog.format("S_1", null, params, true, 0), log);
  ```

- Proposed solution: Fix it with F30, which decides by the rendered text and not by twice the length. If F30 is deferred, this finding is deferred with it: a changed comparison here still gets a string with a zero byte wrong.
- Retest: For a string parameter whose complete line (limit 0) is no longer than the limit, `BindLog.format` returns that complete line. Check 40 `x` characters at limit 100, `O'Brien ` followed by 32 `x` characters at limit 100, 9000 `x` characters at limit 16384, and `ab`, a zero byte, and 300 `c` characters at limit 100; all four fail at the reviewed head.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F30 major: Whether text fits the limit is decided in 16 places, from estimates and from parts of the line, and 8 of them are wrong for some values (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-98` · Confidence: high

- Problem: Values that fit are logged as cut or replaced, and values that do not fit are rendered in full or lose their size.
- Evidence:
  - fact: BindLog.java:95 decides from twice the string length, BindLog.java:77 from the hex length without the type, and BindLog.java:128 from the line without its `)`.
  - fact: Run at limit 16384: a 9000-character `varchar` that fits is logged with `...` in place of its closing `')`; an 8165-byte `bytea` is cut in its hex literal rather than logged as `<8165 bytes>`.
  - fact: Run at limit 100: two 100-byte streams and an int4, 96 characters in full, are cut before `$3`.
  - fact: `estimateLogSize` returns 9 for a `ByteStreamWriter` of 2147483647 bytes, because `2 * length + 11` overflows `int`.
  - fact: With a prototype of the proposed decision, all these inputs pass at every limit from 14 to at least 60 above the complete length, and the 17 tests of `BindLogTest` and `LogMessageUtilsTest` pass.
- Proposed solution: Decide in one place in `BindLog.format`, for every kind of value, whether it is logged in full: it is if its rendered text, its `>,type=...`, and the closing `)` after the last parameter end within the limit. A `bytea` that does not fit is logged as its size, and a string is appended up to the cut that F29 describes. After that, only the length check of F29's class decides whether the line is complete, for Bind and for Parse.
  
  `estimateLogSize` then answers only whether rendering is affordable. It returns, as a `long`, the smallest length the rendered text can have, and a value is left unrendered only when that length exceeds the room left. For a string this counts only the characters before a zero byte, because the rendered text ends there. A stream that the driver has not read into memory is never rendered: log it as its size at every limit, 0 included. Correcting one comparison at a time leaves the others with different definitions of the text they measure.
  
  Places that decide it today, wrong: BindLog.java:77, BindLog.java:90-98, BindLog.java:128-131, SimpleParameterList.java:520-523, SimpleParameterList.java:524-526, SimpleParameterList.java:527-529, SimpleParameterList.java:530-532, LogMessageUtils.java:138-143. Right: BindLog.java:43-46, BindLog.java:50-54, BindLog.java:108-113, SimpleParameterList.java:512-519, LogMessageUtils.java:41-46, LogMessageUtils.java:70-81, LogMessageUtils.java:108, QueryExecutorImpl.java:1834-1836.
- Retest: Take each of these alone and followed by an int4: a `varchar` with and without quotes, a `varchar` with a zero byte, a `bytea` array, a `bytea` stream, a `ByteStreamWriter`, and an int4. Every limit at or above the length of the line at limit 0 gives that line. Every smaller limit from 14 up gives a line that ends in `...(truncated)`, shows a size such as `<100 bytes>`, or ends a cut value in `...`. At the reviewed head, 40 `x` characters at limit 100 and two 100-byte streams with an int4 at limit 100 fail the first rule, and one int4 at limit 59 fails the second. A `ByteStreamWriter` of 2147483647 bytes is logged without a call to `writeTo`.

### F6 minor: A Bind trace exactly one character over the limit loses its `)` and gets no `...(truncated)` (correctness,result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-131` · Confidence: high

- Problem: use.md promises that a trace over the limit ends with `...(truncated)`.
- Evidence:
  - fact: Run with two int4 parameters, whose full line has 86 characters: at limit 85 the result ends in `,type=INT4`, with neither `)` nor the suffix. With no parameters, limit 31 gives ` FE=> Bind(stmt=S_1,portal=null`.
  - fact: `)` is appended only while `sbuf.length() < maxLogMessageLength`, so `truncate` sees a line that fits.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setIntParameter(1, 1);
  params.setIntParameter(2, 2);
  int full = BindLog.format("S_1", null, params, true, 0).length();
  String log = BindLog.format("S_1", null, params, true, full - 1);
  // current: ends with ",type=INT4"; expected: ends with "...(truncated)"
  assertTrue(log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX), log);
  ```

- Proposed solution: Fix it with F30, which counts the closing `)` as part of the line. At limit 85 the line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4...(truncated)`. If F30 is deferred, this finding is deferred with it.
- Retest: With two int4 parameters, and with no parameters, a limit one below the length of the full line gives a line that ends in `...(truncated)`.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F7 minor: `estimateLogSize` overflows `int` for binary values of 1 GiB or more, so the trace hides the size or renders the whole value (correctness,naive-reader,comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520-532` · Confidence: high

- Problem: From 2^30 bytes the estimate is negative and the trace says `...(unestimated)`, a word nothing defines, although the size is known. From 2147483643 bytes it wraps to a small positive number, and a `ByteStreamWriter` is rendered in full, which is what the limit exists to prevent; the content of an `InputStream` is never rendered. The driver rejects such a Bind only after the trace, so the size is what the reader needs.
- Evidence:
  - fact: Run at the head: a stream or a `ByteStreamWriter` of length `1 << 30` gives the estimate -2147483637 and ` FE=> Bind(stmt=S_1,portal=null,$1=<...(unestimated)>,type=BYTEA)`.
  - fact: Run with a `ByteStreamWriter` of length `Integer.MAX_VALUE`: the estimate is 9, and `BindLog.format` calls `writeTo`.
  - fact: `sendBind` refuses an encoded size over 0x3fffffff (QueryExecutorImpl.java:1945), after it has logged the trace.
  - inference: Rendering such a writer ends in an `OutOfMemoryError`, since its hex form needs about 2^32 characters.
- Proposed solution: Fix it with F30, which makes the estimate a `long`. For a `ByteStreamWriter` of 1 GiB the line is then ` FE=> Bind(stmt=S_1,portal=null,$1=<<1073741824 bytes>>,type=BYTEA)`. If F30 is deferred, this finding is deferred with it.
- Retest: A `ByteStreamWriter` of 1073741824 bytes is logged as `<1073741824 bytes>`, and one of 2147483647 bytes as `<2147483647 bytes>`, without a call to `writeTo`. A stream of 1073741824 bytes is logged as `<1073741824 bytes>`, or as `?` where every stream is logged as `?`, and never as `...(unestimated)`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F32 minor: A `bytea` stream is measured by its hex length although it is logged as `?`, so a line that fits the limit can lose its later parameters (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:527-529` · Confidence: high

- Problem: Once `2 * length + 11` exceeds the room left, `BindLog` replaces the one-character `?` with the longer `<N bytes>`. The same stream is therefore logged in two ways depending on the room, and many such parameters push a line that fits over the limit.
- Evidence:
  - fact: `PGbytea.toPGLiteral` returns `"?"` for a `StreamWrapper` without a byte array when the context is idempotent, which `SimpleParameterList.toString(int, boolean)` always requests (PGbytea.java:225-228).
  - fact: Run at limit 100 with two 100-byte streams and an int4, whose complete line has 96 characters: ` FE=> Bind(stmt=S_1,portal=null,$1=<<100 bytes>>,type=BYTEA,$2=<<100 bytes>>,type=BYTE...(truncated)`, without `$3`.
  - fact: Run at the default limit of 16384 with 599 streams of 10000 bytes and an int4: the complete line has 11934 characters, and the trace is cut at 16384, in parameter 514.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(3, transferModeRegistry);
  params.setBytea(1, new ByteArrayInputStream(new byte[100]), 100);
  params.setBytea(2, new ByteArrayInputStream(new byte[100]), 100);
  params.setIntParameter(3, 42);
  String full = BindLog.format("S_1", null, params, true, 0);   // 96 characters
  // current: at limit 100 the line ends in ,type=BYTE...(truncated) and has no $3
  assertEquals(full, BindLog.format("S_1", null, params, true, full.length()));
  ```

- Proposed solution: Fix it with F30, which logs a stream that is not in memory as its size at every limit. Limit 0 then gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<100 bytes>>,type=BYTEA,$2=<<100 bytes>>,type=BYTEA,$3=<('42'::int4)>,type=INT4)` for the reproducer, where it shows `?` today, and any limit from 116 up gives the same line. If F30 is deferred, this finding is deferred with it.
- Retest: A stream of 100 bytes is logged in the same form at limits 0, 100, and 16384, and so is one of 10000 bytes at limits 0 and 16384 (at the reviewed head both are `?` at 0, and a size at 100 and at 16384 respectively). With two 100-byte streams and an int4, every limit from the length of the line at limit 0 upward gives that same line (96 and 100 fail).
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F33 nit: A `bytea` that fits the room left without its `>,type=BYTEA` is cut in its hex digits instead of being replaced by its size (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:77-81` · Confidence: high

- Problem: The trace then shows neither the size nor any later parameter, while a value a few bytes longer keeps both.
- Evidence:
  - fact: Run at limit 16384 with one `bytea`: 8163 to 8168 bytes give a line cut in or just after the hex literal, and the same sizes followed by an int4 give a line without the size and without `$2`. The complete line for 8162 bytes has 16384 characters.
  - fact: Run at limit 16384 with 8180 bytes and the int4 42: ` FE=> Bind(stmt=S_1,portal=null,$1=<<8180 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: Line 77 compares the literal alone with `remaining`; `>,type=BYTEA` and the closing `)` are appended after the decision.
- Proposed solution: Fix it with F30, which counts `>,type=BYTEA` and the closing `)` before it chooses between the literal and the size. For 8165 bytes the line is then ` FE=> Bind(stmt=S_1,portal=null,$1=<<8165 bytes>>,type=BYTEA)`. If F30 is deferred, this finding is deferred with it.
- Retest: At limit 16384, one `bytea` of 8163, 8165, or 8168 bytes gives a line that contains its size, such as `<8165 bytes>`; all three give cut hex digits or a cut `'::bytea` at the reviewed head.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

## Findings without a class

### F3 major: No test covers the `Parse` limit, the default of 16384, or the use of `maxLogMessageLength` in `sendParse` and `sendBind` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1829-1844` · Confidence: high

- Problem: Every new test calls `BindLog` or `LogMessageUtils` directly with a limit of its own. If `sendParse` went back to appending the whole SQL, or the executor ignored the property, no test would fail and the `OutOfMemoryError` of #995 could return.
- Evidence:
  - fact: Under `pgjdbc/src/test`, only `BindLogTest` and `LogMessageUtilsTest` use the new classes, and neither builds a `QueryExecutorImpl`.
  - fact: No database is needed: `BackendMessageEnvelopeTest.executorOf` runs a real `QueryExecutorImpl` over canned bytes, and `org.postgresql.util.TestLogHandler` collects the records.
  - fact: The reproducer logs Parse and Bind lines of 16384 characters at the head, and of 256 with `maxLogMessageLength=256`. At the base 874745258 they have 100057 and 100056 characters, so the test is red before the fix.
- Reproducer:

  ```java
  // in BackendMessageEnvelopeTest, with a TestLogHandler on the QueryExecutorImpl logger at FINEST
  QueryExecutor executor = executorOf(new Script().startup()
      .message('1', new byte[0]).message('2', new byte[0]).message('n', new byte[0])
      .message('C', cstring("SELECT 0")).readyForQuery());
  Query query = executor.createQuery("select ? /*" + longText + "*/", false, true).query;
  ParameterList params = query.createParameterList();
  params.setStringParameter(1, longText, Oid.VARCHAR);   // longText: 100000 characters
  executor.execute(query, params, new CollectingHandler(), 0, 0,
      QueryExecutor.QUERY_ONESHOT | QueryExecutor.QUERY_SUPPRESS_BEGIN);
  // head: the "FE=> Parse(" and "FE=> Bind(" records have 16384 characters
  // base: 100057 and 100056 characters
  ```

- Proposed solution: Add tests on the canned executor for both lines, one with no property set and one with a value set through the connection properties.
- Retest: A test runs `QueryExecutorImpl` at FINEST with a 100000-character SQL text and a 100000-character parameter, and asserts that the Parse and Bind lines are cut to at most 16384 characters with no property set and to at most 256 with `maxLogMessageLength=256`. It fails when `sendParse` or `sendBind` ignores the limit.

### F4 major: No test fails if `BindLog` builds the whole literal of a huge string before cutting it (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:75-88` · Confidence: high

- Problem: Not building an oversized value is what prevents the `OutOfMemoryError`. This test checks only the resulting line, which looks the same when the 200000-character literal is built first and cut afterwards.
- Evidence:
  - fact: With `if (usePrefix)` at BindLog.java:99 made always false, so that `params.toString` renders every string in full, all 17 tests of `BindLogTest` and `LogMessageUtilsTest` pass.
  - fact: Commit 632b5f16 claims to "skip materializing values that already exceed the remaining budget".
  - fact: The reproducer passes at the head and fails with that change, with `AssertionError: built the whole literal`.
- Reproducer:

  ```java
  @Test
  void aStringOverTheLimitIsNotRenderedInFull() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry) {
      @Override
      public String toString(int index, boolean standardConformingStrings) {
        throw new AssertionError("built the whole literal");
      }
    };
    params.setStringParameter(1, repeat('H', 200_000), Oid.VARCHAR);
    assertTrue(BindLog.format(null, null, params, true, 256).length() <= 256);
  }
  ```

- Retest: A test fails when the string branch of `BindLog.format` renders the full literal of a value longer than the limit, for example through `SimpleParameterList.toString`.

### F9 minor: The lists of traces that `maxLogMessageLength` does not limit omit `FE=> SimpleQuery(...)`, which logs the same parameter values in full (result-fidelity,reliability,intent-scope)

`docs/content/documentation/logging.md:29-33` · Confidence: high

- Problem: With `preferQueryMode=simple` the driver sends no Bind. A user who sets the property to keep large values out of the log, or to protect the heap, is not told that it has no effect in that mode.
- Evidence:
  - fact: logging.md:30-32 lists `ErrorMessage`, `NoticeResponse`, `AsyncNotify`, `ParameterStatus`, and `Constructing object from type=...`; use.md:527-530 and `PGProperty.MAX_LOG_MESSAGE_LENGTH` give the same list.
  - fact: Run with `preferQueryMode=simple`, `maxLogMessageLength=256`, and a 100000-character parameter and SQL comment: the SimpleQuery trace has 200043 characters.
- Proposed solution: Name `FE=> SimpleQuery(...)` in logging.md, use.md, and the Javadoc and description in `PGProperty`. The description would read: `Max length of FINEST FE=> Bind(...) and FE=> Parse(...) dumps in characters. Does not bound FE=> SimpleQuery(...), server ErrorMessage/NoticeResponse/AsyncNotify/ParameterStatus or PgConnection.getObject traces. 0 means unlimited.`
- Retest: logging.md, use.md, and `PGProperty` all name the SimpleQuery trace as not limited, or a SimpleQuery trace with a parameter value longer than the limit is limited.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F10 minor: use.md says every trace over the limit ends with `...(truncated)`, but one shortened by a `bytea` placeholder ends with `)` (correctness,result-fidelity,naive-reader,docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A user who searches the log for `...(truncated)` to find shortened traces misses these, and the page does not explain the placeholder.
- Evidence:
  - fact: Run at the head with a 10000-byte `bytea` and an int4, 20088 characters in full, at limit 16384: ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: Commit 925a438 intends the placeholder: "show oversized values as <N bytes>".
- Suggestion:

  ```markdown
  property. Set to `0` to disable the limit (legacy unbounded behaviour). A `bytea` value that does not
  fit in the remaining length is logged as its size, such as `<10000 bytes>`. A trace that still exceeds
  the limit is truncated and ends with `...(truncated)`.
  ```

- Retest: What the entry says matches the output for a 10000-byte `bytea` followed by an int4 at the default limit: it describes the size placeholder, or that trace ends with `...(truncated)`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F11 minor: `CHANGELOG.md` has no entry for `maxLogMessageLength`, whose default now shortens Bind and Parse traces to 16384 characters (result-fidelity,change-description)

no line · Confidence: high

- Problem: The traces were complete before. A user who finds shortened values after the upgrade has no release note that names the cause or the way back.
- Evidence:
  - fact: The change does not touch `CHANGELOG.md`; its `[Unreleased]` section has entries for other fixes.
  - fact: Released entries name new connection properties, such as `flushCacheOnDdl` and `reWriteBatchedInsertsSize` under 42.7.13.
- Retest: The `[Unreleased]` section of `CHANGELOG.md` names `maxLogMessageLength`, its default of 16384, and the value 0 that restores complete traces.

### F12 minor: The connection property table in `README.md` has no row for `maxLogMessageLength` (change-reach,docs-pages)

`README.md:116` (outside the diff) · Confidence: high

- Evidence:
  - fact: README.md:114, 116, and 150 list `logServerErrorDetail`, `logUnclosedConnections`, and `maxResultBuffer`; `maxLogMessageLength` does not occur in the file.
- Retest: README.md has a `maxLogMessageLength` row with type Integer and the default of `PGProperty.MAX_LOG_MESSAGE_LENGTH`, and it says what 0 means.

### F13 minor: The Javadoc of `estimateLogSize` calls the result a lower bound on the rendered length, but it can be larger than that length (comments,vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: A caller that relies on the lower bound would replace a value that fits. The `@return` text also says `raw bytes for binary payloads`, which the method does not return.
- Evidence:
  - fact: Run at the head: a binary int4 is estimated at 19 and rendered as `('7'::int4)`, 11 characters; a 100-byte stream is estimated at 211 and rendered as `?`.
  - fact: SimpleParameterList.java:522 returns `2 * length + 11` for every `byte[]`, whatever the type of the parameter.
- Proposed solution: Say what the method returns. Today that is the length of the hex literal for a binary value, whatever its type, and the unescaped length for a string. If F30 makes it return the smallest length the rendered text can have, `lower bound` becomes true, and only the text about raw bytes has to go.
- Retest: What the comment says is true of the value the method then returns for a binary int4 (19 at the reviewed head, rendered in 11 characters), for a 100-byte stream (211, rendered as `?`), and for a string with quotes, and the comment does not say that the method returns raw bytes.

### F14 minor: `appendQuotedStringPrefix` has an empty `if` with a false comment and a `type` parameter it never reads (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:138-143` · Confidence: high

- Problem: The comment says the method runs only when the full literal does not fit, which its caller does not guarantee, so a maintainer who trusts it will not look here for the wrong `...`. The `@param type` line promises a `::cast` that never appears.
- Evidence:
  - fact: BindLog.java:95-101 calls the method when twice the raw length exceeds the room, so also for literals that fit.
  - fact: `type` does not occur in the body (lines 102-171): `appendQuotedStringPrefix(sb, "abc", "varchar", true, 100)` appends `('abc...`. `BindLog.typeNameForCast` exists only to supply it.
  - fact: Lines 166-168 handle `cut < 0`, which cannot happen, since each decrement is guarded by `cut >= 1`. Lines 163-165 are a comment with no code of its own, and line 107 says `(review: never build the full literal)`.
- Proposed solution: Remove the `if`, the `cut < 0` check, the comment at lines 163-165, the review remark, the `type` parameter, and `typeNameForCast`. State the precondition in the Javadoc: the caller has established that the literal does not fit. If the class of F29 replaces the method, all of this goes with it.
- Retest: The method is gone, or it has no empty branch and no unused parameter, no comment in it mentions the review, and what the Javadoc says about its callers is true of `BindLog.format`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F15 minor: `appendQuotedStringPrefix` reimplements the escaping of `Utils.escapeLiteral`, and the copy already differs (architecture,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107-128` · Confidence: high

- Problem: The driver now has two copies of its rules for string literals, so a change to the first leaves the log text wrong.
- Evidence:
  - fact: `org.postgresql.core.Utils.escapeLiteral(StringBuilder, String, boolean)` has the same two branches on `standardConformingStrings` and the same doubling.
  - fact: The copies differ on a zero byte: `Utils.escapeLiteral` throws, and `SimpleParameterList.quoteAndCast` then ends the text there, while LogMessageUtils.java:113-116 writes the zero byte and continues. For `ab`, a zero byte, and 300 `c` characters, the line has 58 characters at limit 0 and 100 at limit 100.
- Proposed solution: Pass the source characters one at a time to `Utils.escapeLiteral`, only until the room left is full, and end the text at a zero byte as `quoteAndCast` does. The huge value is still never escaped in full, and the places between two characters, where F29 allows a cut, stay known; escaping the whole prefix in one call would lose them.
- Retest: The change adds no code outside `Utils` that doubles quotes or backslashes for an SQL literal. For `ab`, a zero byte, and 300 `c` characters, the log at limit 100 shows no `c`, as at limit 0.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F16 minor: The change says `cap` where `AGENTS.md` requires `limit`, in comments, documentation, and test names (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:14-15` · Confidence: high

- Evidence:
  - fact: AGENTS.md: "ceiling, cap | limit | As noun and as verb: limit a length, do not cap it." and "hard cap, soft cap | say what the limit does". The list binds identifiers and commit messages too.
  - fact: Main code: BindLog.java:14; LogMessageUtils.java:13, 62, 97; QueryExecutorImpl.java:3417; SimpleParameterList.java:556. Documentation: logging.md:29.
  - fact: BindLogTest.java: the class comment (22), `manyBindsAreCapped` (57), and the assertion messages at 68, 71, 72, 84, 85, and 123.
  - fact: The subjects of commits 632b5f16, 5ce8aaff, and 925a438 use `cap` as well.
- Proposed solution: Replace every use the change adds, including the method name (for example `manyBindsAreLimited`) and the subject of the commit that is merged.
- Retest: No line the change adds, and no subject of a commit it merges, uses `cap`, `capped`, or `hard cap` for a limit.

### F18 minor: No test checks that a string which fits the limit is logged whole (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:42-54` · Confidence: high

- Problem: The only case below the limit uses two integers, so the boundary between a whole string and a cut one is untested, and the defect of F1 went unnoticed.
- Evidence:
  - fact: All six mutants of the deciding condition at BindLog.java:95 survive, and so do the three at line 90.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 16_329), Oid.VARCHAR);
  // the complete line has 16384 characters
  assertEquals(BindLog.format("S_1", null, params, true, 0),
      BindLog.format("S_1", null, params, true, 16_384));
  // fails at the head: the value ends in "aaa..." and the line has no ")"
  ```

- Proposed solution: Add the longest string that fits the limit, which fails until F1 is fixed, and the first one that does not, which has to end in `...(truncated)` before and after that fix.
- Retest: A test asserts that, at limit 16384, a `varchar` whose complete line has exactly 16384 characters (16329 characters with statement name `S_1`) gives the same line as limit 0, which fails at the reviewed head. Another asserts that one character more ends in `...(truncated)`.

### F19 minor: `bytea` logging is tested for one kind of value and one size only (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:90-102` · Confidence: high

- Problem: A `bytea` that fits the limit, one passed as `byte[]` through `setBinaryParameter`, and one passed as a `ByteStreamWriter` have no case, so a wrong size or placeholder for them would go unnoticed.
- Evidence:
  - fact: The coverage report lists as not executed: BindLog.java:82-85 (a `bytea` that fits), SimpleParameterList.java:531 and 550 (`ByteStreamWriter`), and 544 (`byte[]`).
  - fact: The mutant that makes `if (estimated > remaining)` at BindLog.java:77 always true survives: printing the placeholder for every `bytea` fails no test.
- Proposed solution: Add a small `bytea` logged as hex, the largest size whose complete line fits and the next one (8162 and 8163 bytes at limit 16384 with statement name `S_1`; the second gives its size only once F33 is fixed), and an oversized `byte[]` and `ByteStreamWriter`.
- Retest: Tests cover a `bytea` that fits and is logged as hex, the first size that does not fit, and an oversized `byte[]` and `ByteStreamWriter`; the first fails when `format` always prints the placeholder.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F22 minor: `appendBounded` has no test for a buffer that is full or has less room than the truncation suffix (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:60-67` · Confidence: high

- Problem: The Javadoc sets the rule for this case ("budget permitting"), and a regression there would make the buffer longer than the limit.
- Evidence:
  - fact: The coverage report lists LogMessageUtils.java:72, 79, and 80 as not executed, and the mutants that disable the conditions at lines 71 and 78 survive.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(sb, "abcdefgh", 7));   // 3 characters of room
  assertEquals("pre:...", sb.toString());   // passes at the head
  ```

- Proposed solution: If the class of F29 replaces `appendBounded`, test the same two cases there.
- Retest: Tests of `appendBounded`, or of the code that replaces it, cover 3 characters of room and none, and fail when the result is longer than the limit.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F23 minor: The unused import of `assertEquals` fails `checkstyleTest` (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:8` · Confidence: high

- Evidence:
  - fact: `./gradlew :postgresql:checkstyleTest` at the head fails: `BindLogTest.java:8:15: Unused import - org.junit.jupiter.api.Assertions.assertEquals. [UnusedImports]`.
  - fact: .github/workflows/main.yml:58 runs `styleCheck`.
- Proposed solution: Remove it, unless a test in the class starts to use `assertEquals`.
- Retest: `./gradlew :postgresql:checkstyleTest` passes.

### F25 nit: One long string uses up the whole limit and drops every later parameter, while a long `bytea` keeps them (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: For `(long text, id)` the trace loses the `id`, often the value that identifies the row. Nothing says that the difference is intended.
- Evidence:
  - fact: Run at the head with limit 16384: a 20000-character `varchar` followed by int4 42 gives a 16384-character line ending in `...(truncated)` with no `$2`. A 10000-byte `bytea` followed by the same int4 gives `$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: `appendQuotedStringPrefix` receives the limit of the whole line, so its prefix fills all the room left.
- Proposed solution: State in the `maxLogMessageLength` entry that parameters after a string that does not fit are left out.
- Retest: What the documentation says about the parameters after a cut string is true, at the default limit, of a 20000-character `varchar` followed by int4 42 and of a 20000-character `json` value followed by the same: it says that they are left out, or both lines show `$2=<('42'::int4)>`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F26 nit: The logging page points to "the connection parameters documentation" without a link (docs-pages)

`docs/content/documentation/logging.md:33` · Confidence: high

- Evidence:
  - fact: docs/content/documentation/binary-data.md:40 links the same section as `[Connection Parameters](/documentation/use/#connection-parameters)`.
- Suggestion:

  ```markdown
  > to `0` for unlimited Bind/Parse dumps. See [Connection Parameters](/documentation/use/#connection-parameters) for details.
  ```

- Retest: The sentence links to the connection parameters section.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F27 nit: Three `truncate` tests chain independent inputs, so the first failure hides the rest (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:39-46` · Confidence: high

- Problem: `truncateDoesNotChangeShortMessages` and `truncateUnlimitedWhenMaxNonPositive` do the same.
- Evidence:
  - fact: Each method makes two or three unrelated `assertEquals` calls and stops at the first mismatch.
  - fact: `CONTRIBUTING.md`: "Consider using "single assertion" per test method."
- Proposed solution: Make the inputs the rows of a `@ParameterizedTest`, or put them in `assertAll` with the limit in each message.
- Retest: When two of the inputs of one method give a wrong result, the test report names both.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F28 nit: `unknownValueTypeIsNotFullyMaterialized` writes a private field by reflection (tests,simplicity)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:115-118` · Confidence: high

- Problem: Renaming `paramValues` breaks the test although nothing it checks has changed.
- Evidence:
  - fact: The setters of `SimpleParameterList` store only `String`, `byte[]`, `StreamWrapper`, `ByteStreamWriter`, or the null marker, and `estimateLogSize` recognizes all of them, so no setter reaches this state.
  - fact: With `estimateLogSize` overridden to return `-1` in a subclass, `BindLog.format` takes the same branch and prints `...(unestimated)`.
- Proposed solution: Override `estimateLogSize` in a subclass within the test; the class is package-private and not final. The final `return -1` of `estimateLogSize` then has no test of its own.
- Retest: The test covers the unknown-size branch of `BindLog.format` without `getDeclaredField`.
- Introduced by: 5ce8aaff5f22d8c0ffd3bc3a1fe7e3ee9f20af2f

## Class C2: `BindLogTest` checks fragments of the line instead of the line

Root cause: The assertions look for markers such as `$1=<` anywhere in the line, so missing values or text in the wrong place pass.

### F17 minor: `unlimitedKeepsFullDump` passes when a limit of `0` still shortens strings and `bytea` values (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:184-189` · Confidence: high

- Problem: It logs three integers and never asserts their values. Strings and `bytea` are the values the limit shortens, and the documentation offers `0` for complete dumps.
- Evidence:
  - fact: With the unlimited branch at BindLog.java:58 disabled, all 17 tests of `BindLogTest` and `LogMessageUtilsTest` pass.
  - fact: The reproducer passes at the head. With that branch disabled it fails with `$1=<>,type=VARCHAR,$2=<<2 bytes>>,type=BYTEA`.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setStringParameter(1, "ab", Oid.VARCHAR);
  params.setBytea(2, new byte[]{1, 2}, 0, 2);
  assertEquals(" FE=> Bind(stmt=S_full,portal=null,$1=<('ab')>,type=VARCHAR"
      + ",$2=<'\\x0102'::bytea>,type=BYTEA)",
      BindLog.format("S_full", null, params, true, 0));
  ```

- Retest: A test with limit `0` and a string and a `bytea` parameter asserts the whole line, and fails when `format` treats `0` as a limit for either.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F20 minor: Two tests accept the truncation mark anywhere in the line, although the change promises it at the end (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:166-168` · Confidence: high

- Problem: `endsWith(x) || contains(x)` is the same as `contains(x)`, so a line that goes on after the mark passes. Lines 152-154 have the same condition.
- Evidence:
  - fact: Commit 925a438: "Always end with ...(truncated) when parameters are omitted".
- Proposed solution: Keep only `endsWith` in both places; both tests then still pass at the head.
- Retest: Both tests fail when `format` returns a line with `...(truncated)` in the middle and other text after it.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F21 minor: `smallBindIsNotTruncated` never checks the logged values (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:48-53` · Confidence: high

- Problem: Empty or swapped values pass, and a failure prints only `expected: <true> but was: <false>`.
- Evidence:
  - fact: The assertions look for `$1=<` and `$2=<`, not for what follows them.
  - fact: `CONTRIBUTING.md`: "If using just `assertTrue(expected == actual)` all you get is a stacktrace and if such a test fails a developer has to reverse engineer the intention behind that code."
  - fact: `truncateAppendsSuffix` and `appendBoundedTruncates` in `LogMessageUtilsTest` check pieces of the result in the same way.
- Reproducer:

  ```java
  // replaces the five assertions; passes at the head
  assertEquals(" FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4,$2=<('2'::int4)>,type=INT4)",
      BindLog.format("S_1", null, params, true, 16_384));
  ```

- Proposed solution: Compare the whole line, as in the reproducer, and do the same in the two `LogMessageUtilsTest` methods, for example `assertEquals("abcdef...(truncated)", truncated)`.
- Retest: The test fails when either value is missing or the two are swapped, and its report prints the actual line.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

## Held until the code is settled

### F24 minor: The two review-fix commits and the merge commit should be squashed into the commit they correct before the merge (change-description)

no line · Confidence: high

- Problem: The base history is linear, so each commit would land on its own. The message of 5ce8aaff describes `~N chars` placeholders that the next commit removes.
- Evidence:
  - fact: None of the latest 40 first-parent commits on the base is a merge; 3 of them carry a squash number.
  - fact: 5ce8aaff: "Address davecramer's review on #4332" and "Label oversized placeholders as "~N chars" (not "bytes")"; 925a438: "show oversized values as <N bytes>".
- Proposed solution: Leave one commit, or a few that each stand alone, whose message describes the final behavior: the problem, the new property and its default, and `Fixes #995`.
- Retest: The branch has no merge commit and no commit whose message describes a response to review.

## Older than this change

### F8 minor, pre-existing: With `preferQueryMode=simple`, `FE=> SimpleQuery(...)` logs all parameter values without a limit (correctness,intent-scope,reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2300` (outside the diff) · Confidence: high

- Problem: The values are inlined in the SQL there, so a large value still gives a FINEST message of unbounded size, whatever `maxLogMessageLength` says. The driver needs the SQL text for sending in any case; the trace adds the copies a log handler makes.
- Evidence:
  - fact: QueryExecutorImpl.java:2296-2300 builds `nativeSql` from `query.toString(params, ...)` and calls `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql)`. The base 874745258 has the same code.
  - fact: Run at the head with `preferQueryMode=simple` and a 100000-character parameter and SQL comment: the formatted record has 200043 characters, with the default limit and with `maxLogMessageLength=256`.
  - fact: After an error, QueryExecutorImpl.java:2806 and 2811 (`FE marking set...Described(false) for query {0}`) also log the whole SQL text, without parameter values.
  - fact: Commit 925a438 limits this change on purpose: "Document that maxLogMessageLength bounds Bind and Parse dumps only."
- Proposed solution: Apply `maxLogMessageLength` to the SimpleQuery trace, inside an `isLoggable(Level.FINEST)` check, and to the SQL text at lines 2806 and 2811, and widen the description of the property to match.
- Retest: With `preferQueryMode=simple` and `maxLogMessageLength=256`, a 100000-character string parameter gives a `FE=> SimpleQuery` record whose formatted message has at most 256 characters, and so does a 100000-character SQL text without parameters.
- Disposition: follow_up
- Follow-up: not filed
