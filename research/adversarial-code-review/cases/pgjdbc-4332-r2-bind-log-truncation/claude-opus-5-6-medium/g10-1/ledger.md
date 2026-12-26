# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

local: 87474525..925a4385 · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (6 major, 23 minor, 2 nit)
Axes run: correctness (single, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium. Not read: 0 of 706 lines (0%), scanned only: 0, shards/unread.md; coverage and mutation reports name the changed lines no server-free test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium. Not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (cribro 1.4.1, 68 test classes that need no server: 129 of 170 changed lines executed; 85 of 217 mutants killed, 98 survived, 34 not reached), family-sweep (trace-completeness (root cause F28) and cut-position (root cause F31), in one sweep; profile medium); skipped: concurrency-lifecycle (the change touches no thread, lock, shared state, shutdown, or resource ownership), formats (the change touches no hand-written configuration format), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision records changed); failed: none
Not checked: The Bind, Parse, and SimpleQuery traces were not observed on a live connection, because no PostgreSQL server was available: how the driver passes the property to them, and what a log handler receives, was judged from the code

## Class C1: A trace line is cut without regard to what stands at the cut

Root cause: F31: the position of a cut is chosen in five places, by index or by a repair in already escaped text, and the last `truncate` overrides the earlier choices.

### F2 major: `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` passes without the check it is named for (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:145-154` · Confidence: high

- Problem: At a limit of 80 the first value fills the line, so the loop stops at the length check on line 43 and never decides whether a prefix fits. The test therefore protects nothing, and it misses the dangling prefix that still appears at other limits.
- Evidence:
  - fact: Commit 5ce8aaff5 added the check ("Avoid dangling ",$i=<" fragments by checking budget before the prefix"). Run against the main sources of 632b5f160, which has no such check, the test passes. It also passes at the reviewed head with the condition on `BindLog.java:51` replaced by `false`.
  - fact: Diff coverage reports `BindLog.java` lines 52-53 (`omitted = true; break;`) as not executed.
  - fact: At the reviewed head, the test's own three parameters end in `=<...(truncated)` at limits 55, 119 and 143.
- Reproducer:

  ```java
  @ParameterizedTest
  @CsvSource(delimiter = '|', value = {
      "62 | ' FE=> Bind(stmt=null,portal=null,$1=<(''1''::int4)...(truncated)'",
      // currently ends with ",type=INT4,$2=<...(truncated)"
      "78 | ' FE=> Bind(stmt=null,portal=null,$1=<(''1''::int4)>,type=INT4...(truncated)'"})
  void aParameterThatDoesNotFitIsNotStarted(int maxLength, String expected) throws SQLException {
    SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
    params.setIntParameter(1, 1);
    params.setIntParameter(2, 2);
    assertEquals(expected, BindLog.format(null, null, params, true, maxLength));
  }
  ```

- Proposed solution: Replace the single limit with limits that reach the decision: one where the prefix does not fit (62 in the reproducer) and one where the final cut falls right after a prefix (78). Compare the whole line. The second case needs the fix of F31; if F31 is deferred, defer that case with it and add only the first.
- Retest: A test covers a limit at which the prefix of the next parameter does not fit, and it fails when the check on `BindLog.java` line 51 is removed. If the dangling prefix is fixed in this change, a test also covers a limit at which the line ends in `=<...(truncated)` at the reviewed head, such as 78 for two int parameters or 55, 119 and 143 for the parameters of the existing test.

### F6 minor: The final `truncate` cuts at any position, so a Bind line can still end inside a parameter prefix `,$i=<`, a surrogate pair, or an escape (correctness, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:122-131` · Confidence: high

- Problem: The checks for these run before this cut. When a shortened string has filled the line, the appended `>,type=...` exceeds the limit, so this cut decides where the line ends.
- Evidence:
  - fact: Commit 5ce8aaf: "Avoid dangling ",$i=<" fragments by checking budget before the prefix".
  - fact: `LogMessageUtils.truncate` copies `message` from 0 to `maxLength - TRUNCATION_SUFFIX.length()` without looking at the content.
  - fact: Three VARCHAR parameters `aaaaaaaaaa`, `bb`, `cc` with statement `S_1` end in `=<...(truncated)` at limits 50, 83 and 108, and inside the prefix (`,`, `,$`, `,$1`, `,$1=`) at 46 to 49, 79 to 82 and 104 to 107. Two int parameters with no statement name end in `=<...(truncated)` at limit 78.
  - fact: For a VARCHAR of 500 surrogate pairs with statement `S_1`, the character before `...(truncated)` is an unpaired high surrogate at every odd limit from 195 to 215.
  - fact: A VARCHAR of 40 quotes is cut inside a doubled quote at every odd limit from 53 to 79, and one of 40 backslashes with standard_conforming_strings off inside a doubled backslash at the same limits.
  - fact: A 10000-byte `bytea` at limit 54 is logged as `$1=<<100...(truncated)`, which reads as a count of 100.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(3, null);
  params.setStringParameter(1, "aaaaaaaaaa", Oid.VARCHAR);
  params.setStringParameter(2, "bb", Oid.VARCHAR);
  params.setStringParameter(3, "cc", Oid.VARCHAR);
  String log = BindLog.format("S_1", null, params, true, 83);
  // current:   FE=> Bind(stmt=S_1,portal=null,$1=<('aaaaaaaaaa')>,type=VARCHAR,$2=<...(truncated)
  // expected: the line does not end in "=<...(truncated)"
  assertFalse(log.endsWith("=<" + LogMessageUtils.TRUNCATION_SUFFIX));
  ```

- Proposed solution: The builder of F31 makes the cut once, at a position that keeps each of these whole. If F31 is deferred, this finding is deferred with it.
- Retest: For the three parameters of the reproducer, no limit from 46 to 114 gives a line that ends inside or directly after `,$i=<`. For a VARCHAR of 500 surrogate pairs, no limit from 200 to 210 leaves an unpaired high surrogate in the line. For a VARCHAR of 40 quotes, and one of 40 backslashes with standard_conforming_strings off, no limit from 53 to 79 gives a line that ends between the two characters of an escape.

### F11 minor: `appendQuotedStringPrefix` cuts inside a doubled quote, which its Javadoc says it never does, and inside a doubled backslash (correctness, comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-162` · Confidence: high

- Problem: In a run of quotes, the check cannot tell the end of one pair from the middle of the next, and moves a correct cut into a pair or into the opening `('`. A Bind line does not show this cut itself, because `BindLog.format` cuts the line again, but that later cut splits the same escapes.
- Evidence:
  - fact: `LogMessageUtils.java:90-91`: "without ending inside a surrogate pair or a doubled quote".
  - fact: A text of ten quotes with standard_conforming_strings on gives an odd number of quotes after the opening one at maxLength 7, 9, 11, 13 and 15.
  - fact: A text of eight backslashes with standard_conforming_strings off gives an odd number of backslashes at maxLength 6, 8, 10, 12 and 14. The check does not look at backslashes.
  - fact: For the text `''ab` with standard_conforming_strings on, maxLength 5 gives `(...`, although `('...` fits: the check takes the opening quote and the first quote of the value for a pair.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "''''''''''", null, true, 13);
  // current:  (' + 7 quotes + ...
  // expected: (' + 8 quotes + ...
  assertEquals("('" + "''''''''" + "...", sb.toString());
  ```

- Proposed solution: The builder of F31 appends one escaped source character at a time, so no repair of the cut is needed. If F31 is deferred, this finding is deferred with it.
- Retest: For a text of ten quotes (standard_conforming_strings on) and one of eight backslashes (off), every maxLength from 6 to 15 gives an even number of escaped characters between the opening `('` and `...`. For the text `''ab` (on), maxLength 5 gives `('...`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F12 minor: `appendQuotedStringPrefix` reimplements `org.postgresql.core.Utils.escapeLiteral` (architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:111-128` · Confidence: high

- Problem: A change to one copy of the escaping rules leaves the log different from the SQL. The copies already differ on a zero byte.
- Evidence:
  - fact: `Utils.doAppendEscapedLiteral` (`Utils.java:64-102`) has the same loops: it doubles `'`, and also `\` when `standard_conforming_strings` is off.
  - fact: On a zero byte `escapeLiteral` throws, and `SimpleParameterList.quoteAndCast` ends the literal there; the copy continues with the rest of the value.
- Proposed solution: The fix of F31 escapes each source character with `Utils.escapeLiteral`, which removes this copy. Handle the `SQLException` for a zero byte as `quoteAndCast` does. If F31 is deferred, this finding is deferred with it.
- Retest: The escaping rules for `'` and `\` exist only in `Utils`, and for a VARCHAR the cut value without its `...` is a prefix of what `SimpleParameterList.toString` renders, also for a value with a zero byte in the middle.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F30 minor: The `Parse` trace cuts the SQL at any position, so it can end in half a surrogate pair (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1829-1843` · Confidence: high

- Problem: It affects SQL that has a character outside the Basic Multilingual Plane, such as an emoji in a literal, at the cut. A log handler that encodes to UTF-8 then writes a replacement character that was not in the SQL.
- Evidence:
  - fact: Run through `sendParse` with `maxLogMessageLength=60` and the SQL `SELECT '` followed by 60 emoji: the character before `...(truncated)` is an unpaired high surrogate. The same holds at every even limit from 52 to 78, the range printed.
  - fact: Two cuts reach this position: `LogMessageUtils.appendBounded` (`LogMessageUtils.java:82`) cuts the SQL, and `LogMessageUtils.truncate` (`LogMessageUtils.java:48`) then cuts the whole line at the same index. Neither looks at the character before the cut.
  - inference: A correction in `appendBounded` alone would leave a stray dot: its text would be one character shorter, and `truncate` would then keep the first `.` of its marker before adding a second one.
  - inference: One more character before the first emoji would move the failing limits to the odd ones, since the cut index is fixed by the limit alone.
- Reproducer:

  ```java
  // what sendParse does, with nativeSql = "SELECT '" + 60 emoji (U+1F600) + "'"
  StringBuilder sbuf = new StringBuilder(" FE=> Parse(stmt=null,query=\"");
  LogMessageUtils.appendBounded(sbuf, nativeSql, 60);
  sbuf.append("\",oids={})");
  String log = LogMessageUtils.truncate(sbuf, 60);
  char last = log.charAt(log.length() - LogMessageUtils.TRUNCATION_SUFFIX.length() - 1);
  // current:  last is an unpaired high surrogate
  // expected: last is the low surrogate of a whole pair
  assertFalse(Character.isHighSurrogate(last));
  ```

- Proposed solution: The builder of F31 decides the cut once, for the finished line. At limit 60 the line then has 59 characters and ends in a whole emoji followed by `...(truncated)`. If F31 is deferred, this finding is deferred with it.
- Retest: For the SQL `SELECT '` followed by 60 emoji and `'`, no `maxLogMessageLength` from 52 to 78 leaves an unpaired surrogate in the `FE=> Parse(` line, and each such line ends with exactly one `...(truncated)`. The same holds with one `x` inserted before the first emoji, which moves the failing limits to the odd ones.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F31 minor: The position of a cut is chosen in five places, and none of them keeps a prefix, a surrogate pair and an escape whole (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:37-51` · Confidence: high

- Problem: Each place knows at most part of the rule, and the last cut of a line overrides the earlier ones. The checks in `BindLog.format` and `appendQuotedStringPrefix` therefore have no effect on a line that is cut again.
- Evidence:
  - fact: `LogMessageUtils.java:48` (`truncate`) and `:82` (`appendBounded`) cut at a fixed index without looking at the text.
  - fact: With statement `S_1`, a Bind line ends in `,$...(truncated)` at limit 47 and in `$1=<...(truncated)` at limit 50, for any first parameter that does not fit.
  - fact: A VARCHAR of 40 quotes is cut inside a doubled quote at every odd limit from 53 to 79, the range printed. With standard_conforming_strings off, 40 backslashes are cut inside a doubled backslash at the same limits.
  - fact: The `Parse` line of a SQL text with emoji ends in an unpaired high surrogate at every even limit from 52 to 78.
- Proposed solution: Let the length-limited builder in `LogMessageUtils` that F28 asks for own the cut. A caller appends units that must stay whole: a parameter prefix, one character or surrogate pair of the SQL, one of a string value as `org.postgresql.core.Utils.escapeLiteral` escapes it, a `<N bytes>` placeholder, a type suffix. The builder remembers the last unit boundary that leaves room for `...(truncated)`, and cuts there once, at the end.
  
  The position right after a prefix `,$i=<` or an opening `('` must not count as a boundary. Otherwise the parameters `aaaaaaaaaa`, `bb`, `cc` still end in `,$2=<...(truncated)` at limits 83 to 85, because the marker fits exactly after the prefix at 83. With that condition the line at limit 83 is ` FE=> Bind(stmt=S_1,portal=null,$1=<('aaaaaaaaaa')>,type=VARCHAR...(truncated)`.
  
  The places it would replace, all wrong: `BindLog.java:51` (its check before the prefix is undone by the later cut), `LogMessageUtils.java:48` (`truncate`, called from `BindLog.java:125`, `BindLog.java:131` and `QueryExecutorImpl.java:1843`), `LogMessageUtils.java:82` (`appendBounded`, called with free text from `QueryExecutorImpl.java:1831`), `LogMessageUtils.java:152-162` (`appendQuotedStringPrefix`), and `QueryExecutorImpl.java:1831`, which chooses the cut of the SQL before the line is complete.
- Retest: At every limit from 46 to the length of the complete line, with statement `S_1`: three VARCHAR parameters `aaaaaaaaaa`, `bb`, `cc` never give a line that ends inside `,$i=<` or directly after it; a VARCHAR of 40 quotes, and one of 40 backslashes with standard_conforming_strings off, never end between the two characters of an escape; and a VARCHAR of 40 emoji and a `Parse` of SQL with 60 emoji leave no unpaired surrogate.

## Class C3: Whether a trace line was cut is decided in several places

Root cause: F28: ten places decide on their own whether text was left out, some from an estimate, and none passes on that a value was shortened.

### F1 major: A string parameter that fits within `maxLogMessageLength` is logged as cut: it loses its closing quote and gains `...` (correctness, architecture, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-99` · Confidence: high

- Problem: This happens to any string longer than about half of the remaining length, so at the default limit from about 8170 characters. The reader concludes that the driver left data out, although the logged value is complete.
- Evidence:
  - fact: `BindLog.java:95` takes the prefix path when `2L * estimated + 4 + castExtra > remaining`, the length the literal would have if every character were escaped.
  - fact: `LogMessageUtils.appendQuotedStringPrefix` always ends with `sb.append(ellipsis)` (`LogMessageUtils.java:170`), also when it copied the whole text.
  - fact: Run through `BindLog.format` with limit 16384: a 9000-character VARCHAR gives 9056 characters ending in `aaa...>,type=VARCHAR)`; without a limit the line has 9055 characters and ends in `aaa')>,type=VARCHAR)`. A value of 16000 characters followed by an int is marked as cut too, and one of 8160 characters is not.
  - fact: A `bytea` set as text is affected too: `\x` followed by 80 hex digits has a complete line of 140 characters with statement `S_1`, and is logged as cut at limits 140 to 210.
  - fact: With the condition reduced to `estimated > remaining`, the 8170-, 9000- and 16000-character values are logged as without a limit, and `BindLogTest` and `LogMessageUtilsTest` pass. That is not enough for every string: a TIMESTAMPTZ value `2026-10-14 08:55:57+04`, whose complete line has 107 characters, still loses its end without `...(truncated)` at limits 82 to 87.
  - inference: Memory stays limited: the raw string is at most `remaining` characters long there, and escaping at most doubles it.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 9_000), Oid.VARCHAR);
  // current:  ...aaa...>,type=VARCHAR)   (9056 characters)
  // expected: ...aaa')>,type=VARCHAR)   (9055 characters, well under the limit)
  assertEquals(BindLog.format("S_1", null, params, true, 0),
      BindLog.format("S_1", null, params, true, 16_384));
  ```

- Proposed solution: The builder of F28 replaces this decision: a value is marked as cut only when some of its text was refused. If F28 is deferred, this finding is deferred with it.
- Retest: `BindLog.format` returns the same line at limit 16384 as with no limit for a VARCHAR of 9000 `x` characters, and for one of 16000 characters followed by an int parameter. The same holds for the 20-character value `0123456789abcdefghij` with statement `S_1` at limit 80, whose complete line has 75 characters. It also holds for a `bytea` set as the text `\x` followed by 80 hex digits, at limit 140, the length of its complete line.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F28 major: Whether a trace line was cut is decided separately in ten places, and four of them are wrong (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:117-131` · Confidence: high

- Problem: Complete values are marked as cut, and lines that lost text have no `...(truncated)`. A fix of one place leaves the others wrong.
- Evidence:
  - fact: `BindLog.java:95` decides from the length the literal would have if every character were escaped: a VARCHAR of 9000 characters is marked as cut at the default limit of 16384.
  - fact: `LogMessageUtils.java:170` appends `...` even when the whole text was copied.
  - fact: `BindLog.java:108` shortens a value without recording it: a TIMESTAMPTZ line over the limit ends in `...>,type=TIMESTAMPTZ)`.
  - fact: `BindLog.java:128` drops the final `)` when the line is exactly one character over the limit, and adds no marker.
  - fact: With `BindLog.java:95` and `:128` corrected on their own, the TIMESTAMPTZ value `2026-10-14 08:55:57+04` still gives an unmarked cut line at limits 82 to 87.
- Proposed solution: Append every part of a line through one length-limited builder in `LogMessageUtils`. It records whether any text was refused. One closing step then cuts the line back and ends it with `...(truncated)` if so, and leaves it unchanged otherwise. The callers no longer estimate whether something was left out; the size estimate only decides whether a `bytea` is rendered or replaced by `<N bytes>`, which does not count as refused text. Where the builder cuts is the subject of F31.
  
  At limit 80 the 20-character value `0123456789abcdefghij` is then logged as ` FE=> Bind(stmt=S_1,portal=null,$1=<('0123456789abcdefghij')>,type=VARCHAR)`, and at limit 83 the TIMESTAMPTZ value as ` FE=> Bind(stmt=S_1,portal=null,$1=<('2026-10-14 08:55:57+04...(truncated)`.
  
  The places it would replace. Wrong: `BindLog.java:95`, `BindLog.java:108`, `BindLog.java:128`, `LogMessageUtils.java:170`. Right: `BindLog.java:43`, `BindLog.java:51`, `BindLog.java:77` (its marker is `<N bytes>`), `LogMessageUtils.java:41` (`truncate`), `LogMessageUtils.java:74` (`appendBounded`, whose result no caller reads), `QueryExecutorImpl.java:1834`.
- Retest: For each of these parameter lists, a limit equal to or above the length of the unlimited line returns that line unchanged, and every smaller limit from 60 gives a line that ends with `...(truncated)`: a VARCHAR `0123456789abcdefghij`, a TIMESTAMPTZ string `2026-10-14 08:55:57+04`, a TIMETZ string `08:55:57+04`, and three int parameters.

### F7 minor: A Bind line that is exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-131` · Confidence: high

- Evidence:
  - fact: `use.md:530-531`: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: Three VARCHAR parameters whose unlimited line is 115 characters: limit 114 gives a line ending in `$3=<('cc')>,type=VARCHAR`, with neither `)` nor the marker. Limit 113 ends in `...(truncated)`. Two SQL-null VARCHAR parameters (82 characters) behave the same at limit 81.
  - fact: With `)` always appended before the final `truncate`, all of these end in `...(truncated)`, and `BindLogTest` passes. That is not enough for every line one character over the limit: the TIMESTAMPTZ string `2026-10-14 08:55:57.123456+04:00` (117 characters) at limit 116 then still ends in `...>,type=TIMESTAMPTZ)`.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, null);
  params.setIntParameter(1, 1);
  String full = BindLog.format("S_1", null, params, true, 0);
  String log = BindLog.format("S_1", null, params, true, full.length() - 1);
  // current:  ends with ">,type=INT4"
  // expected: ends with "...(truncated)"
  assertTrue(log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX));
  ```

- Proposed solution: The builder of F28 replaces this check: the refused `)` marks the line as cut. If F28 is deferred, this finding is deferred with it.
- Retest: With the limit set to the unlimited length minus 1, the line ends with `...(truncated)`, for one int parameter, for two SQL-null VARCHAR parameters, and for the TIMESTAMPTZ string `2026-10-14 08:55:57.123456+04:00`. With the limit equal to the unlimited length, the line is unchanged.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F29 minor: A Bind line over the limit can end in `...>,type=TIMESTAMPTZ)` without the documented `...(truncated)` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:107-114` · Confidence: high

- Problem: This happens when the `::` cast does not fit but the shorter `...` does. The value has lost its closing quote and cast, and a search for `...(truncated)` does not find the line.
- Evidence:
  - fact: `use.md:530-531`: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: A TIMESTAMPTZ parameter `2026-10-14 08:55:57+04` with statement `S_1` has a complete line of 107 characters. Limits 82 to 96 all give the same 82-character line, ` FE=> Bind(stmt=S_1,portal=null,$1=<('2026-10-14 08:55:57+04...>,type=TIMESTAMPTZ)`.
  - fact: At limits 88 to 96 the condition at `BindLog.java:95` selects the prefix. With that condition reduced to `estimated > remaining`, and `)` always appended at the end, limits 82 to 87 still give this line, through `BindLog.java:108-110`. A TIMETZ value does the same at limits 66 to 71.
  - fact: `BindLog.format` sets `omitted` only when it skips a whole parameter (`BindLog.java:44` and `:52`), not when `appendQuotedStringPrefix` leaves out the end of a value.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, null);
  params.setStringParameter(1, "2026-10-14 08:55:57+04", Oid.TIMESTAMPTZ);
  String log = BindLog.format("S_1", null, params, true, 83);
  // current:  FE=> Bind(stmt=S_1,portal=null,$1=<('2026-10-14 08:55:57+04...>,type=TIMESTAMPTZ)
  // expected: the line ends with "...(truncated)"
  assertTrue(log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX));
  ```

- Proposed solution: The builder of F28 records that the end of the value was refused and marks the line. If F28 is deferred, this finding is deferred with it.
- Retest: For a TIMESTAMPTZ string parameter `2026-10-14 08:55:57+04` and a TIMETZ one `08:55:57+04`, each alone with statement `S_1`, every limit from 60 to one below the length of the complete line (107 and 86) gives a line that ends with `...(truncated)`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

## Findings without a class

### F3 major: No test fails when an oversized value is rendered whole before it is cut, which is the out-of-memory case the change fixes (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:76-88` · Confidence: high

- Problem: The tests check only the returned line, and `truncate` keeps that short whatever was built on the way. A change that builds the full literal again would bring back #995 with a green suite.
- Evidence:
  - fact: Commit 632b5f160: "skip materializing values that already exceed the remaining budget".
  - fact: With `BindLog.java` line 99 changed to `if (false)` and a `params.toString(i, standardConformingStrings)` call added before the `...(unestimated)` placeholder, all of `BindLogTest` and `LogMessageUtilsTest` pass. So `unknownValueTypeIsNotFullyMaterialized` does not check what its name says either.
  - fact: The test in the reproducer passes at the reviewed head and fails with those changes: "rendered the whole value of parameter 1".
- Reproducer:

  ```java
  @Test
  void anOversizedStringIsNotRenderedWhole() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry) {
      @Override
      public String toString(int index, boolean standardConformingStrings) {
        return fail("rendered the whole value of parameter " + index);
      }
    };
    params.setStringParameter(1, repeat('H', 200_000), Oid.VARCHAR);
    BindLog.format(null, null, params, true, 256);
  }
  ```

- Proposed solution: Assert that the value is never rendered: let the rendering call fail the test for an oversized string, and let `toString()` of the unknown value throw instead of returning a long string. An oversized `bytea` needs the same check.
- Retest: Tests exist that fail when `BindLog.format` renders in full a string, a `bytea`, or a value of unknown type that exceeds the remaining length, and that pass otherwise.

### F4 major: No test covers the `Parse` limit or the path from `maxLogMessageLength` to the log lines (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1829-1844` · Confidence: high

- Problem: The limit on `Parse`, the default of 16384 and the reading of the property could each break without a failing test. `BindLogTest` passes its limits directly to `BindLog.format`.
- Evidence:
  - fact: `docs/content/documentation/use.md` promises a limit on "the FINEST `FE=> Bind(...)` and `FE=> Parse(...)` protocol dump traces (including the native SQL text logged with Parse)".
  - fact: Diff coverage reports lines 1831, 1834, 1835, 1843, 1887 and 1888 of `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java` as not executed; PIT reports six mutants on line 1834 as "no test reaches it". That run had no PostgreSQL server.
  - fact: Tests that need a server do not close the gap: no test source of any module sets the property; `MAX_LOG_MESSAGE_LENGTH` does not occur in them.
  - inference: The test in the reproducer was written by reading and not run, since it needs a server.
- Reproducer:

  ```java
  // needs a server; log is a TestLogHandler on the "org.postgresql" logger at Level.ALL
  @Test
  void parseTraceIsLimitedByTheConnectionProperty() throws SQLException {
    Properties props = new Properties();
    PGProperty.MAX_LOG_MESSAGE_LENGTH.set(props, 200);
    try (Connection con = TestUtil.openDB(props);
         PreparedStatement ps = con.prepareStatement("select '" + repeat('x', 1000) + "', ?")) {
      ps.setInt(1, 1);
      ps.executeQuery().close();
    }
    List<LogRecord> traces = log.getRecordsMatching(Pattern.compile("^ FE=> Parse\\(.*xxx"));
    assertEquals(1, traces.size(), "Parse traces of the long statement");
    assertEquals(200, traces.get(0).getMessage().length(), "length of the Parse trace");
  }
  ```

- Proposed solution: Add a connection test that records the FINEST lines with the existing `TestLogHandler`, as `DatabaseMetaDataCacheTest` does. It runs a long statement with the property set, with the default, and with `0`. If `Parse` formatting moves into a helper like `BindLog`, its cases can be unit tests, and one connection test is enough for the property.
- Retest: A test opens a connection with `maxLogMessageLength` set and asserts the length of a FINEST `Parse` line and a `Bind` line. It fails when `sendParse` or `sendBind` ignores the property. Tests also fail when the default is not applied to `Parse`, and when `0` still shortens it.

### F5 major: `unlimitedKeepsFullDump` still passes when `0` is treated as the default limit (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:178-190` · Confidence: high

- Problem: Its line is about 100 characters, well under 16384, so it cannot show that `0` removes the limit for `Bind` traces.
- Evidence:
  - fact: `use.md`: "Set to `0` to disable the limit (legacy unbounded behaviour)."
  - fact: With `if (maxLogMessageLength <= 0) { maxLogMessageLength = 16384; }` added at the top of `BindLog.format`, all nine tests of `BindLogTest` pass.
- Reproducer:

  ```java
  @Test
  void zeroKeepsAValueLongerThanTheDefaultLimit() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    String value = repeat('x', 20_000);
    params.setStringParameter(1, value, Oid.VARCHAR);
    assertEquals(" FE=> Bind(stmt=S_full,portal=null,$1=<('" + value + "')>,type=VARCHAR)",
        BindLog.format("S_full", null, params, true, 0));
  }
  ```

- Proposed solution: Use a value longer than the default limit and compare the whole line.
- Retest: A test with limit `0` and a value longer than 16384 characters asserts the whole line, and fails when `0` is replaced by 16384.

### F8 minor: `use.md` says a trace that exceeds the limit ends with `...(truncated)`, but a Bind trace whose `bytea` was replaced by `<N bytes>` ends normally (docs-pages, naive-reader)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A user who searches the log for the documented marker takes such a trace as complete, and nothing in the documentation explains the placeholder.
- Evidence:
  - fact: With limit 16384, a 10000-byte `bytea` and the int 42 are logged as ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`. The full literal alone has 20011 characters.
  - fact: `BindLog.java:122-131` adds the suffix only when parameters were left out or the line itself is too long.
- Suggestion:

  ```markdown
  property. Set to `0` to disable the limit (legacy unbounded behaviour). In a Bind trace, a `bytea` value that
  does not fit is logged as its size, `<N bytes>`. A trace that is cut, or that leaves out parameters, ends with
  `...(truncated)`.
  ```

- Retest: The entry describes what the log shows for a 10000-byte `bytea` at the default limit (its size, in a trace that ends with `)`), and claims `...(truncated)` only for traces that end with it.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F9 minor: The documentation of `maxLogMessageLength` does not name `FE=> SimpleQuery(...)`, which logs the SQL with its parameter values without a limit under `preferQueryMode=simple` (correctness, reliability, change-reach, docs-pages, intent-scope)

`docs/content/documentation/logging.md:29-33` · Confidence: high

- Problem: In simple mode the driver writes the parameters into the SQL text and sends no Bind or Parse, so the property has no effect there. An operator who relies on it still gets a FINEST record as long as the whole statement, and the note's list of traces that are not limited reads as complete.
- Evidence:
  - fact: `QueryExecutorImpl.java:2296-2300` builds `nativeSql = query.toString(params, ...)` and calls `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql)`. The base revision does the same: the trace is older than the change, and the list that leaves it out is new.
  - fact: `logging.md:30-32`, `use.md:527-529` and `PGProperty.java:468-477` name `ErrorMessage`, `NoticeResponse`, `AsyncNotify`, `ParameterStatus` and `Constructing object from type=...`, and not `SimpleQuery`.
  - fact: Commit 632b5f1 gives the purpose: "Large or numerous bind parameters could build unbounded log strings at FINEST and exhaust heap." Commit 925a438 limits the claim to "Bind and Parse dumps only".
  - inference: The SQL text has to exist to be sent, so the avoidable cost is the formatted copy that a log handler makes of it.
- Proposed solution: In `sendSimpleQuery`, inside an `isLoggable(Level.FINEST)` check, limit `nativeSql` the way the `Parse` trace limits its SQL after F31 (`LogMessageUtils.truncate` alone can split a surrogate pair), and add the trace to the limited ones in `logging.md`, `use.md` and `PGProperty`. If it is to stay unlimited, name it among the exclusions in all three.
- Retest: With `preferQueryMode=simple`, the default limit and a string parameter of 200000 characters, the SQL text in the `FE=> SimpleQuery` record is at most 16384 characters long; or `logging.md`, `use.md` and the `PGProperty` text each name the trace as not limited.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F10 minor: `estimateLogSize` overflows `int` for binary lengths of 1073741819 bytes or more, so the trace loses the byte count, and a length near `Integer.MAX_VALUE` can exhaust the heap (correctness, reliability, simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520-532` · Confidence: high

- Problem: Such a length is typically a wrong one, passed to `setBinaryStream` or reported by a `ByteStreamWriter`. The trace is written just before the driver rejects the message as too long, so it is where a reader looks for the parameter with the wrong length.
- Evidence:
  - fact: Lines 522, 528 and 531 compute `2 * length + 11` in `int`. `BindLog.java:69` tests `estimated < 0` before it looks at the byte count.
  - fact: Run with a stream of declared length n at limit 16384: 1073741818 logs `<<1073741818 bytes>>`, 1073741819 and 1200000000 log `<...(unestimated)>`, and 2147483647 gives the estimate 9 and logs `<?>`.
  - fact: Run with a `ByteStreamWriter` that reports `Integer.MAX_VALUE` and writes nothing, in a 512 MB heap: a `PSQLException` whose root cause is `java.lang.OutOfMemoryError: Java heap space`.
  - fact: In `sendBind`, the check `encodedSize > 0x3fffffff` that throws "Bind message length {0} too long" comes after the trace.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, null);
  params.setBytea(1, new ByteArrayInputStream(new byte[0]), 1_200_000_000);
  String log = BindLog.format("S_1", null, params, true, 16_384);
  // current:  $1=<...(unestimated)>,type=BYTEA)
  // expected: the line contains "<1200000000 bytes>"
  assertTrue(log.contains("<1200000000 bytes>"));
  ```

- Proposed solution: Compute the estimate as a `long` in all three branches and return `long`, so that -1 means only an unknown type. The line for the last stream then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<<2147483647 bytes>>,type=BYTEA)`.
- Retest: `BindLog.format` at limit 16384 returns a line with `<1200000000 bytes>` for a stream of that declared length, and one with `<2147483647 bytes>` both for a stream and for a `ByteStreamWriter` of length `Integer.MAX_VALUE`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F13 minor: A string that does not fit uses all the remaining length, so the parameters after it disappear, while an oversized `bytea` keeps them (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: At the default limit, one 20000-character string in `$1` hides `$2` and every later parameter from the trace. A `bytea` of the same size in `$1` leaves them all visible, and nothing says the difference is intended.
- Evidence:
  - fact: With `$1` a 20000-character `varchar` and `$2` the int 42, limit 16384, the output ends `aaa...(truncated)` and has no `$2`. With `$1` a 10000-byte `bytea`, it ends `$2=<('42'::int4)>,type=INT4)`.
  - fact: The test `oversizedByteaUsesBytesPlaceholderAndKeepsLaterParam` requires later parameters to be kept for `bytea`. No test or comment states the opposite for a string.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 20_000), Oid.VARCHAR);
  params.setIntParameter(2, 42);
  String log = BindLog.format("S_1", null, params, true, 16_384);
  // current: false, the line ends with aaa...(truncated)
  // expected: true, as with a 10000-byte bytea in $1
  assertTrue(log.contains("$2=<"));
  ```

- Proposed solution: Decide how much of the remaining length one value may use, and give an oversized string only that part, so that the later parameters still have room.
- Retest: With a 20000-character string in `$1` and an int in `$2` at limit 16384, the trace holds a readable prefix of `$1` and the value of `$2`. The same holds with the string in `$2` and ints in `$1` and `$3`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F14 minor: The Javadoc of `estimateLogSize` promises raw bytes and a lower bound for binary values, and the method returns neither (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: A maintainer who trusts it would double the result to get the literal length, or skip a value because its "lower bound" does not fit.
- Evidence:
  - fact: `SimpleParameterList.java:507-508`: "or raw bytes for binary payloads — a lower bound on rendered length". The body returns `2 * length + 11` for `byte[]`, `StreamWrapper` and `ByteStreamWriter`.
  - fact: For a binary `int4` 42 the method returns 19 and `toString` renders `('42'::int4)`, 12 characters. For a `bytea` set from a 100-byte `InputStream` it returns 211 and `toString` renders `?`.
- Suggestion:

  ```java
     * <p>A {@code String} returns its length before quoting and escaping. {@code byte[]},
     * {@link StreamWrapper} and {@link ByteStreamWriter} return the length of a hex {@code bytea}
     * literal of the same payload, although a value of another type, or one read from a stream, can
     * render with another length. Unset and SQL-null parameters return the length of their fixed log
     * forms ({@code "?"} / {@code "(NULL)"}). Any other value type returns {@code -1} (unknown size)
     * so callers can avoid unbounded {@code toString} materialization.</p>
     *
     * @return estimated size in characters, or {@code -1} when the size is unknown
     */
    int estimateLogSize(@Positive int index) {
  ```

- Retest: The Javadoc holds for a `byte[]` `bytea`, a binary `int4`, and a stream-backed `bytea`.

### F15 minor: `appendQuotedStringPrefix` documents a `type` parameter for `::cast` that it never reads (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:95-100` · Confidence: high

- Problem: The Javadoc makes a caller expect a cast in the output.
- Evidence:
  - fact: `type` occurs only in the signature (`LogMessageUtils.java:100`) and its `@param` line.
  - fact: Both callers, `BindLog.java:100` and `109`, compute it with `typeNameForCast` (`BindLog.java:134-151`), which has no other use.
- Proposed solution: Remove the parameter, its `@param` line, and `typeNameForCast`.
- Retest: The method has no parameter that does not affect its result, and no code computes a value only for such a parameter.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F16 minor: `appendQuotedStringPrefix` contains branches that do nothing and comments that record the author's deliberation, one of them false (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136-143` · Confidence: high

- Problem: A maintainer has to work out that the code has no effect, and is told that the full literal never fits here when it can.
- Evidence:
  - fact: Lines 140-142 are the only content of an `if`: "Entire source prefix was the whole string and fits with room to close? Still may need cast. … this method is only used when the full literal does not fit".
  - fact: `BindLog.java:95` also calls the method when the literal fits, as for a 9000-character VARCHAR at limit 16384.
  - fact: Line 107 cites a review ("review: never build the full literal"), and lines 163-165 argue that the preceding check is enough ("handled above", "fine").
  - fact: The `'\0'` branch (lines 113-116) appends the character the general branch would append. `room` (line 131) equals `remaining` (line 102), since `sb` does not change between them. `cut < 0` (line 166) cannot hold, since each decrement requires `cut >= 1`.
- Proposed solution: Delete the empty `if`, the `'\0'` branch, the second length computation, the `cut < 0` check with the comment above it, and the reference to the review.
- Retest: The method has no empty or unreachable branch, and each comment in it states a fact that holds for every caller.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F17 minor: The documentation of `maxLogMessageLength` does not say that a negative value also removes the limit (naive-reader, docs-pages, reliability)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:467-474` · Confidence: high

- Problem: A user cannot tell whether `-1` is rejected, ignored, or unlimited, and a mistyped negative value turns off the protection against `OutOfMemoryError` without an error or a warning.
- Evidence:
  - fact: `QueryExecutorImpl.java:270`: `Math.max(0, PGProperty.MAX_LOG_MESSAGE_LENGTH.getInt(info))`, and `0` means unlimited.
  - fact: The Javadoc, the property description, `use.md` and the `BaseDataSource` setter name only `0`.
- Proposed solution: State it in the Javadoc and in `use.md`, for example "A value of `0` or less disables the limit", or reject a negative value when the connection opens.
- Retest: `maxLogMessageLength=-1` either fails the connection with a message that names the property, or the property's Javadoc and `use.md` state what it does.
- Introduced by: 632b5f16035082ef8827e31876bdaf620088115e

### F18 minor: `CHANGELOG.md` has no entry for `maxLogMessageLength` or for the shorter FINEST traces it causes by default (change-description, compatibility)

no line · Confidence: high

- Problem: After an upgrade, Bind and Parse traces longer than 16384 characters lose content without a configuration change, and no release note points to `maxLogMessageLength=0`.
- Evidence:
  - fact: The diff does not touch `CHANGELOG.md`, which has an `## [Unreleased]` section. Earlier properties such as `flushCacheOnDdl` and `connectExecutor` have entries under 42.7.13.
  - fact: `PGProperty.MAX_LOG_MESSAGE_LENGTH` defaults to `16384`. At the base revision `sendBind` and `sendParse` logged the whole text.
- Proposed solution: Add an entry under `[Unreleased]` that names the property, its default of 16384 characters, the two traces it limits, the `...(truncated)` marker, and `0` as the way to get complete traces, with a link to issue #995.
- Retest: `[Unreleased]` in `CHANGELOG.md` names the property, its default, and how to restore complete traces.

### F19 minor: The connection property table in `README.md` has no row for `maxLogMessageLength` (change-reach, docs-pages)

`README.md:114-116` (outside the diff) · Confidence: high

- Evidence:
  - fact: The table lists the related `logServerErrorDetail` (line 114) and `logUnclosedConnections` (line 116), and recent additions such as `classLoaderStrategy` and `reWriteBatchedInsertsSize`. `maxLogMessageLength` does not occur in `README.md`.
- Proposed solution: Add a row with the type `Integer`, the default `16384`, and a one-sentence description that says `0` removes the limit.
- Retest: The `README.md` table has a `maxLogMessageLength` row whose type and default match `PGProperty.MAX_LOG_MESSAGE_LENGTH`.

### F20 minor: The added comments, documentation and tests use `cap` for the length limit, where `AGENTS.md` requires `limit` (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:13-19` · Confidence: high

- Evidence:
  - fact: `AGENTS.md`: "ceiling, cap | limit | As noun and as verb: limit a length, do not cap it." The `hard cap` row says to state what the limit does. The rule covers Javadoc, comments, `docs/` and identifiers.
  - fact: Main code: `hard length cap` (`BindLog.java:14`), `Cap for FINEST protocol dump log lines` (`QueryExecutorImpl.java:3417`), `capped Bind logging` (`SimpleParameterList.java:556`), `cap message length` and `overall cap` (`LogMessageUtils.java:13`, `62`, `97`).
  - fact: Documentation: `are capped by the` (`logging.md:29`). Tests: `manyBindsAreCapped`, and comments and messages at `BindLogTest.java:22`, `68`, `71`, `72`, `84`, `85` and `123`.
- Proposed solution: Write `limit` in each of these places, for example `are limited by the` in `logging.md` and `manyBindsAreLimited` in the test. The class comment can read `Formats FINEST {@code FE=> Bind(...)} log lines, limiting their length so that large or numerous bind parameters cannot exhaust the heap.`
- Retest: No line the change adds contains `cap`, `caps`, `capped`, or `Capped` in the sense of a limit.

### F21 minor: No test covers the escaping and the cut positions that `appendQuotedStringPrefix` promises (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:87-101` · Confidence: high

- Problem: `LogMessageUtilsTest` has no test of this method. The Bind tests reach it only with letters, digits and hyphens, so quotes, backslashes, surrogate pairs and the closing `...` can all break unnoticed.
- Evidence:
  - fact: The Javadoc promises a cut "without ending inside a surrogate pair or a doubled quote, and ends with {@code ...}".
  - fact: Diff coverage reports lines 119, 123-126, 155 and 160-161 as not executed. PIT: line 118 `if (ch == '\'')` replaced with false and both mutants of line 117 `if (standardConformingStrings)` survived.
  - fact: With `ellipsis` changed from `"..."` to `""`, all of `BindLogTest` and `LogMessageUtilsTest` pass. `assertTrue(log.contains("..."), "truncated string should end with ellipsis: ...")` in `hugeSingleValueKeepsReadablePrefix` is satisfied by the `...(truncated)` suffix.
  - fact: The five expected values of the reproducer are what the method returns at the reviewed head.
- Reproducer:

  ```java
  static Stream<Arguments> quotedPrefixes() {
    return Stream.of(
        Arguments.of("a'bcdef", true, 9, "('a''b..."),
        Arguments.of("a\\bcdef", true, 8, "('a\\b..."),
        Arguments.of("a\\bcdef", false, 9, "('a\\\\b..."),
        Arguments.of("a'b", true, 7, "('a..."),
        Arguments.of("a\uD83D\uDE00b", true, 7, "('a..."));
  }

  @ParameterizedTest
  @MethodSource("quotedPrefixes")
  void aQuotedPrefixIsEscapedAndCutBetweenCharacters(String text,
      boolean standardConformingStrings, int maxLength, String expected) {
    StringBuilder sb = new StringBuilder();
    LogMessageUtils.appendQuotedStringPrefix(sb, text, null, standardConformingStrings, maxLength);
    assertEquals(expected, sb.toString());
  }
  ```

- Proposed solution: Test the method directly, with one row per promise and the whole result as the expected value.
- Retest: Tests fail when the quote is not doubled, when a backslash is not doubled with `standard_conforming_strings` off, when the cut falls inside a surrogate pair or a doubled quote, and when a cut value has no closing `...`.

### F22 minor: The `bytea` tests miss a value that fits, the size at which the placeholder starts, and the `byte[]` and `ByteStreamWriter` forms (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: The one `bytea` test uses a 10,000-byte value passed as an array range. Replacing every `bytea` by its size, however small, would not fail a test.
- Evidence:
  - fact: PIT, line 77 `if (estimated > remaining)`: "survived: removed conditional - replaced comparison check with true" and "survived: changed conditional boundary". Lines 82-85 are not executed.
  - fact: In `SimpleParameterList`, lines 531, 544 and 550 are not executed: the `ByteStreamWriter` size, and the payload size of a `byte[]` and of a `ByteStreamWriter`.
  - fact: At the reviewed head a 3-byte value is logged as `$1=<'\x010203'::bytea>,type=BYTEA`; no test asserts it.
- Reproducer:

  ```java
  @Test
  void aByteaThatFitsIsLoggedInFull() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    params.setBytea(1, new byte[]{1, 2, 3}, 0, 3);
    assertEquals(" FE=> Bind(stmt=null,portal=null,$1=<'\\x010203'::bytea>,type=BYTEA)",
        BindLog.format(null, null, params, true, 256));
  }
  ```

- Proposed solution: Add a value that exactly fits the remaining length, one a byte longer, and an oversized value set through `setBinaryParameter` and through `setBytea(int, ByteStreamWriter)`.
- Retest: Tests assert the full literal for a `bytea` whose literal exactly fits, the size placeholder for one that is a byte longer, and the placeholder for oversized `byte[]` and `ByteStreamWriter` values.

### F23 minor: Several `BindLogTest` assertions accept a wrong parameter value or a suffix in the wrong place (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:42-54` · Confidence: high

- Problem: A line that logs the wrong values, or `...(truncated)` in the middle, still passes. Each input is short and gives one known line.
- Evidence:
  - fact: `smallBindIsNotTruncated` checks for `$1=<` and `$2=<`, never for the values; `unlimitedKeepsFullDump` does the same.
  - fact: Line 101: `assertTrue(log.contains("42") || log.contains("int4"), ...)`. Any int4 parameter passes, whatever its value.
  - fact: Lines 152-153 and 166-167: `log.endsWith(TRUNCATION_SUFFIX) || log.contains(TRUNCATION_SUFFIX)`. The second operand makes the first one redundant, so the position of the suffix is not checked.
- Reproducer:

  ```java
  assertEquals(
      " FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4,$2=<('2'::int4)>,type=INT4)",
      BindLog.format("S_1", null, params, true, 16_384));
  ```

- Proposed solution: Compare the whole line with `assertEquals` where the input is short, as `V3ParameterListTests` does, and keep only `endsWith` for the suffix.
- Retest: The tests fail when a parameter is logged with another value, and when `...(truncated)` is not at the end of the line. No `endsWith(x) || contains(x)` remains in the file.

### F26 nit: A replaced `bytea` value is logged with doubled brackets, `$1=<<10000 bytes>>` (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78` · Confidence: high

- Evidence:
  - fact: `BindLog.java:48` already opens the value with `=<` and line 79 closes it with `>`; line 78 adds a second pair.
  - fact: With the suggested line, `BindLogTest` passes.
- Proposed solution: The trace then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<10000 bytes>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`. A rendered literal is always quoted, so the two cannot be confused.
- Suggestion:

  ```java
            LogMessageUtils.appendBounded(sbuf, byteaBytes + " bytes", maxLogMessageLength);
  ```

- Retest: An oversized 10000-byte `bytea` as `$1` is logged as `$1=<10000 bytes>,type=BYTEA`.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

### F27 nit: The Javadoc of `appendQuotedStringPrefix` limits the escaping by `remaining`, a local variable the reader cannot see (naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:87-91` · Confidence: high

- Problem: Without the body, the reader cannot tell what the count is measured from. The comment also does not say that the closing quote is left out.
- Evidence:
  - fact: `LogMessageUtils.java:89`: "Escapes at most the first {@code remaining} source characters"; `remaining` is declared at line 102 as `maxLength - sb.length()`.
- Proposed solution: Name the quantity (`maxLength - sb.length()`) and say that the appended text has an opening quote and no closing one.
- Retest: Every name in the Javadoc is a parameter or is defined in it, and it says that the appended text has no closing quote.
- Introduced by: 925a438557e6fc64cb330ff814b397e1dd303161

## Held until the code is settled

### F24 minor: The title and the commit subjects say `cap`, which `AGENTS.md` replaces with `limit` (change-description)

no line · Confidence: high

- Evidence:
  - fact: `AGENTS.md` lists "ceiling, cap | limit | As noun and as verb: limit a length, do not cap it." and applies the table to commit messages and pull request descriptions.
  - fact: Title and first commit: "fix: cap FINEST Bind/Parse log message length to avoid OOM"; later subjects: "tighten Bind log cap", "address Bind log cap review".
- Proposed solution: For example: `fix: limit the length of FINEST Bind and Parse traces to avoid OutOfMemoryError`.
- Retest: The title and the surviving commit messages use `limit`.

### F25 minor: The two review-round commits and the merge from `master` should be squashed into the first commit before the merge (change-description)

no line · Confidence: medium

- Problem: If the target branch keeps individual commits, its history would record placeholders and a class location that the next commit replaces.
- Evidence:
  - fact: `5ce8aaf` is "tighten Bind log cap for unknown sizes and review nits", and `925a438` is "address Bind log cap review (literal size, prefix, package)"; `ea77f52` merges `master`.
  - fact: `5ce8aaf` says "Label oversized placeholders as "~N chars" (not "bytes")"; `925a438` replaces them with `<N bytes>` and a string prefix, and moves `LogMessageUtils` to another package.
  - inference: The last 15 first-parent commits of the target branch each have one parent, and several related commits land side by side, which points to rebase merges.
- Proposed solution: Rebase on the target branch and keep one commit whose message describes the final behavior and carries `Fixes #995`.
- Retest: The branch has no merge commit and no commit that only answers a review.

## Needed to complete the review

- Does issue #995 report the out-of-memory error for Bind traces only, or for the simple-query trace too? Its text was not available; if it names simple mode, the change does not fix the issue it claims to fix.
