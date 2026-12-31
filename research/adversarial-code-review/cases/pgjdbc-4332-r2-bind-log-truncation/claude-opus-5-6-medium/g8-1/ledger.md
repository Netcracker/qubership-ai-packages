# Review ledger: Limit the length of FINEST Bind and Parse log messages (maxLogMessageLength)

git range 874745258455be18708d91a24cc98a0ae5ae85a3..925a438557e6fc64cb330ff814b397e1dd303161 · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (8 major, 20 minor, 7 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 706 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (cribro 1.4.1, without the tests that need PostgreSQL: 129 of 170 changed lines and 88 of 131 branches executed; 217 mutants in 9 test classes, 85 killed, 98 survived, 34 not reached), family-sweep (one sweep over both families that share sites: D1, marking a shortened trace (root cause F33), and D2, position of the cut (root cause F34)); skipped: concurrency-lifecycle (the change touches no thread, lock, shared state, shutdown, or resource ownership), formats (no format a person writes by hand is added; the property is a plain integer connection property), helm-charts (no Helm chart is touched), agent-instructions (no instruction file or decision record is touched); failed: none
Not checked: The FINEST Parse and Bind lines on a live connection, the way maxLogMessageLength travels from a URL or DataSource to them, and the SimpleQuery trace were read but not run, because there is no PostgreSQL server

## Class C1: Tests check fragments of the text instead of the whole text

Root cause: The assertions look for a prefix, a suffix, or a substring instead of comparing the whole line, so a missing, cut, or wrong value passes.

### F4 major: No test fails when a string or `bytea` value that fits in the limit is logged cut (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:48-53` · Confidence: high

- Problem: The only test of values that fit binds two `int` values and checks for `$1=<` and `$2=<`, not for the values. A change that shortens every string and `bytea` at the default limit would pass the suite.
- Evidence:
  - fact: With `if (2L * estimated + 4 + castExtra > remaining)` (BindLog.java:95) replaced by `if (true)`, every string is logged in the cut form, and all 17 tests pass.
  - fact: With `if (estimated > remaining)` (BindLog.java:77) replaced by `if (true)`, every `bytea` is logged as `<N bytes>`, and all 17 tests pass. The coverage report lists lines 82-85, which render a `bytea` that fits, as not executed.
- Reproducer:

  ```java
  params.setStringParameter(1, "abc", Oid.VARCHAR);
  assertEquals(" FE=> Bind(stmt=S_1,portal=null,$1=<('abc')>,type=VARCHAR)",
      BindLog.format("S_1", null, params, true, 16_384)); // passes; no such test exists

  params.setBytea(1, new byte[]{1, 2}, 0, 2);
  assertEquals(" FE=> Bind(stmt=S_1,portal=null,$1=<'\\x0102'::bytea>,type=BYTEA)",
      BindLog.format("S_1", null, params, true, 16_384)); // passes; no such test exists

  String value = repeat('a', 120);
  params.setStringParameter(1, value, Oid.VARCHAR);
  assertEquals(" FE=> Bind(stmt=S_1,portal=null,$1=<('" + value + "')>,type=VARCHAR)",
      BindLog.format("S_1", null, params, true, 256)); // current: ends in aaa...>,type=VARCHAR)
  ```

- Proposed solution: Compare the whole line with a literal for a short string, a small `bytea`, and a string longer than half the room left. The last case needs the fix of F1.
- Retest: Tests assert the whole Bind line for a short string, a 2-byte `bytea`, and a 120-character string at limit 256, and each fails when its value is logged cut. The last one fails at the reviewed head.

### F17 minor: `unlimitedKeepsFullDump` passes when the trace contains no parameter values (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:185-189` · Confidence: high

- Problem: Nothing protects the promise that `0` keeps the earlier output.
- Evidence:
  - fact: With `sbuf.append(params.toString(i, standardConformingStrings))` (BindLog.java:59) removed, the values are missing from the line, and all 17 tests pass.
  - fact: use.md:530: "Set to `0` to disable the limit (legacy unbounded behaviour)".
- Suggestion:

  ```java
      assertEquals(" FE=> Bind(stmt=S_full,portal=null,$1=<('10'::int4)>,type=INT4"
          + ",$2=<('20'::int4)>,type=INT4,$3=<('30'::int4)>,type=INT4)", log);
  ```

- Retest: The test for limit 0 fails when a parameter value is missing from the trace or is cut.

### F19 minor: Three assertions in `BindLogTest` accept a second, weaker condition, so they do not check what their messages say (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:164-168` · Confidence: high

- Problem: `contains(TRUNCATION_SUFFIX)` is true wherever `endsWith` is, so a marker in the middle of the line passes. The check for the second parameter accepts any value, as long as the `::int4` cast is there.
- Evidence:
  - fact: Lines 152-153 and 166-167: `log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX) || log.contains(LogMessageUtils.TRUNCATION_SUFFIX)`, over a line break.
  - fact: Line 101: `log.contains("42") || log.contains("int4")`; the parameter is rendered as `('42'::int4)`.
  - fact: Commit 925a438: "Always end with ...(truncated) when\nparameters are omitted."
- Proposed solution: Keep only `endsWith` at lines 152 and 166, and check for `$2=<('42'::int4)>` at line 101.
- Retest: The assertions fail for a line that holds `...(truncated)` only in the middle, and for a second parameter whose value is not 42.

### F32 nit: `appendBoundedTruncates` does not check which part of the value is kept (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:64-66` · Confidence: high

- Evidence:
  - fact: The three assertions check the length 20, the suffix, and the start `pre:`. Any two characters in place of `ab` pass.
  - fact: CONTRIBUTING.md:413: "Consider using `assertEquals(String message, expected, actual)` instead of `assertTrue(expected == actual)`."
- Suggestion:

  ```java
      assertEquals("pre:ab...(truncated)", sb.toString());
  ```

- Retest: The test fails when the two characters kept from the value are not `ab`.

## Class C2: Traces and strings are marked as cut when they are not, or not marked when they are

Root cause: F33: no single place records whether text was left out, so 14 places decide it, and four of them decide it wrong.

### F1 major: A string whose whole literal fits in the limit is logged as cut: all its characters, then `...`, without the closing quote and the cast (correctness, result-fidelity, comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-98` · Confidence: high

- Problem: It happens when twice the string's length, plus a few characters, exceeds the room left. At the default limit that is a lone string of about 8170 to 16329 characters with nothing to escape. A reader of the trace takes a complete value for a cut one.
- Evidence:
  - fact: BindLog.java:95 chooses the prefix form by the length the literal would have if every character were escaped: `if (2L * estimated + 4 + castExtra > remaining) {`. LogMessageUtils.java:169-170 then always appends `...`.
  - fact: Run with one `VARCHAR` of 8200 `a` at limit 16384: 8256 characters, ending in `aaa...>,type=VARCHAR)`. At limit 0: 8255 characters, ending in `aaa')>,type=VARCHAR)`. Lengths 8170, 12000, 16000, and 16300 behave the same; 8160 is logged as at limit 0.
  - fact: LogMessageUtils.java:141-142 states the assumption that `BindLog` does not keep: "this method is only used when the full literal does not fit, so always mark as cut".
  - fact: The branch also marks strings in traces over the limit: the `TIMESTAMPTZ` string `2026-01-01 00:00:00.123456+00`, whose full trace has 114 characters, is logged whole and followed by `...>,type=TIMESTAMPTZ)` at limits 89 to 110.
  - fact: Comparing `estimated` alone with the room left corrects the traces that fit, but at limits 89 to 94 that string then reaches BindLog.java:107-110, which marks it the same way.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 8200), Oid.VARCHAR);
  String full = BindLog.format("S_1", null, params, true, 0); // 8255 characters
  assertEquals(full, BindLog.format("S_1", null, params, true, 16_384));
  // current:  ...aaa...>,type=VARCHAR)
  // expected: ...aaa')>,type=VARCHAR)
  ```

- Proposed solution: F33 fixes this: a string is marked only where one of its characters was left out, not by the length its literal could have. If F33 is deferred, this finding is deferred with it.
- Retest: `BindLog.format` returns the same text as with limit 0 for one `VARCHAR` of 8200 `a` at limit 16384, of 120 at limit 256, and of 8100 `a` followed by 100 single quotes at limit 16384. For the `TIMESTAMPTZ` string `2026-01-01 00:00:00.123456+00` at limits 95 to 110, the trace does not show the whole string followed by a bare `...`. All four fail at the reviewed head. A string of 20000 characters still gives at most 16384 characters.

### F33 major: Whether a trace, or a string in it, is marked as cut is decided separately in 14 places, and four of them decide it wrong (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:65-84` · Confidence: high

- Problem: Complete strings are marked as cut, and a line that lost its `)` is not marked at all. A correction to one of the four places leaves the others wrong.
- Evidence:
  - fact: Wrong: BindLog.java:90-98 estimates the literal by its worst case, so a string that fits is logged as cut. BindLog.java:107-110 logs a string that lacks only its cast as cut. BindLog.java:128-131 drops the `)` and adds no marker. LogMessageUtils.java:136-150 and 167-170 append `...` whether or not a character was left out.
  - fact: Run with a `VARCHAR` of 40 `a`, whose full trace has 95 characters: every limit from 95 to 128 gives `...` in place of the closing quote. With two `int4` parameters, whose full trace has 86 characters, limit 85 gives no marker.
  - fact: `appendBounded` returns whether the full value was appended, and none of its callers in the main code reads the result (BindLog.java:70, 78, 82, and 112, QueryExecutorImpl.java:1831).
  - fact: With only the condition at BindLog.java:90-98 and the `)` at lines 128-130 corrected, a `TIMESTAMPTZ` string `2026-01-01`, whose full trace has 95 characters, is still logged whole and marked as cut at limits 63 to 75.
  - fact: With the three edits listed at the end of the proposed solution, no trace of 3000 random parameter lists (strings with quotes, backslashes, and surrogate pairs, mixed with `int4`), at every limit from 15 to 20 above the full length, has a wrong or missing marker. At the reviewed head, 18616 of those 438210 traces differ from the full trace although it fits, and 1510 shortened ones have no marker.
- Reproducer:

  ```java
  params.setStringParameter(1, repeat('a', 40), Oid.VARCHAR);
  String full = BindLog.format("S_1", null, params, true, 0); // 95 characters
  BindLog.format("S_1", null, params, true, full.length());
  // current:  ...aaa...>,type=VARCHAR)
  // expected: the same text as full
  ```

- Proposed solution: Let one place in `LogMessageUtils` own the line, its limit, and a record of what was left out; it is the same place that F34 needs to choose the cut. The callers append through it. It ends the line with `...(truncated)` if and only if the line itself was cut or parameters were left out. A value shortened inside a line that goes on is marked where it stands: a `bytea` by its size, as today, and a string by `...`, only where a character of that string was left out. Sites to move: BindLog.java:43-56, 58-62 with 117-120, 69-73, 77-81, 82-83, 90-98, 107-110, 111-113, 122-126, and 128-131; LogMessageUtils.java:41-50, 65-84, and 136-150 with 167-170; QueryExecutorImpl.java:1831-1843. Of these, BindLog.java:90-98, 107-110, and 128-131 and LogMessageUtils.java:136-150 with 167-170 are wrong, and the others are right. If this change does without that place, make these three edits together, which take the guesses out of `BindLog`: `boolean usePrefix = estimated > remaining;` for lines 90-98, `LogMessageUtils.appendBounded(sbuf, params.toString(i, standardConformingStrings), maxLogMessageLength);` for lines 107-113, and an unconditional `sbuf.append(')');` for lines 128-130. The cut form is then used only for a string longer than the room left, so its `...` is always true.
- Retest: For one `VARCHAR` of 40 `a`, one `BYTEA` string `\x` followed by 40 hex digits, one `TIMESTAMPTZ` string `2026-01-01`, and two `int4` parameters, each at every limit from 15 to 40 above the length of the full trace: a limit no lower than that length gives the full trace. Every lower limit gives a trace that shows a marker, either `...(truncated)` at the end or `...` in place of the characters left out of a string, and no string whose characters are all there is followed by a bare `...`. All four inputs fail at the reviewed head.

### F13 minor: A Bind trace one character over the limit loses its `)` and gets no `...(truncated)` (correctness, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-130` · Confidence: high

- Problem: Such a trace does not show that it was cut, which `use.md` promises for every trace over the limit.
- Evidence:
  - fact: Run with two `int4` parameters, whose full trace has 86 characters: limit 85 gives a trace that ends in `,$2=<('2'::int4)>,type=INT4`; limit 84 gives one that ends in `...(truncated)`.
  - fact: use.md:530-531: "Bounded traces that exceed\nthe limit are truncated and end with `...(truncated)`."
  - fact: No test sets a limit near the length of the line.
- Reproducer:

  ```java
  params.setIntParameter(1, 1);
  BindLog.format("S_1", null, params, true, 58); // the full trace has 59 characters
  // current:  " FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4"
  // expected: " FE=> Bind(stmt=S_1,portal=null,$1=<('1'::in...(truncated)"
  ```

- Proposed solution: F33 fixes this: a missing `)` counts as text left out, so the line gets its marker. If F33 is deferred, this finding is deferred with it.
- Retest: For one `int4` parameter (59 characters) and for two (86), a limit equal to the full length gives the whole trace, and a limit one lower gives a trace that ends in `...(truncated)`. The lower limits, 58 and 85, fail at the reviewed head.

### F35 minor: A short string whose cast does not fit is logged with all its characters and then `...`, as if the string itself had been cut (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:107-113` · Confidence: high

- Problem: It happens where the string and the closing text fit in the room left and the cast does not. A reader takes the complete value for a cut one.
- Evidence:
  - fact: BindLog.java:108-110 passes a literal that is too long to `appendQuotedStringPrefix`, which leaves out the closing quote and the cast and appends `...` even where it kept every character.
  - fact: Run with one `TIMESTAMPTZ` string `2026-01-01`, whose full trace has 95 characters: limits 73, 74, and 75 give `$1=<('2026-01-01...>,type=TIMESTAMPTZ)`, and limit 76 gives `$1=<('2026-01-01'::timestamp w...(truncated)`.
  - fact: A `FLOAT8` string `1.5`, whose full trace has 75 characters, gives `$1=<('1.5...>,type=FLOAT8)` at limits 58, 59, and 60.
  - fact: With the condition at lines 90-98 reduced to `estimated > remaining`, longer strings reach this branch too: the `TIMESTAMPTZ` string `2026-01-01 00:00:00.123456+00`, full trace 114 characters, still gives such a trace at limits 89 to 94.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, "2026-01-01", Oid.TIMESTAMPTZ);
  BindLog.format("S_1", null, params, true, 75); // the full trace has 95 characters
  // current:  " FE=> Bind(stmt=S_1,portal=null,$1=<('2026-01-01...>,type=TIMESTAMPTZ)"
  // expected, for example: " FE=> Bind(stmt=S_1,portal=null,$1=<('2026-01-01'::timestamp ...(truncated)"
  ```

- Proposed solution: F33 fixes this: `...` stands only where a character of the string was left out, and here the line is cut inside the cast instead. If F33 is deferred, this finding is deferred with it.
- Retest: For a `TIMESTAMPTZ` string `2026-01-01` at limits 73 to 75, for a `FLOAT8` string `1.5` at limits 58 to 60, and for the `TIMESTAMPTZ` string `2026-01-01 00:00:00.123456+00` at limits 89 to 94, the trace does not show the whole string followed by a bare `...` and `>`. All of these fail at the reviewed head.

## Class C3: The cut falls inside a pair or inside a parameter prefix

Root cause: F34: the position of the cut is chosen in several places, and the last one, `truncate`, cuts the finished line again by its length alone.

### F3 major: A trace can still end in `,$1=<...(truncated)`, or in a part of that prefix, which commit 5ce8aaf says it avoids, and the test for it passes with the check removed (change-description, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:48-56` · Confidence: high

- Problem: The check compares the room left with the length of the prefix alone, so the final `truncate` can remove the whole value and leave the prefix or a part of it. The test uses only limit 80, where the first value fills the line and no prefix is near the cut.
- Evidence:
  - fact: Commit 5ce8aaf: "Avoid dangling ",$i=<" fragments by checking budget before the prefix".
  - fact: The three parameters of `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` give a trace that ends in `,$2=<...(truncated)` at limit 119 and in `,$3=<...(truncated)` at limit 143. BindLogTest.java:149-151 asserts that this ending does not occur.
  - fact: With statement `S_1` and 30 `int4` parameters, 30 of the limits from 1 to 999 give such an ending; the first are 50, 77, and 104.
  - fact: Two `int4` parameters give a trace that ends in `,...(truncated)`, `,$...(truncated)`, `,$1...(truncated)`, and `,$1=...(truncated)` at limits 46 to 49, and the same for `$2` at limits 73 to 76.
  - fact: With `if (remainingForPrefix <= prefix.length())` replaced by `if (false)`, all 17 tests of `BindLogTest` and `LogMessageUtilsTest` pass, and the traces above do not change.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setIntParameter(1, 1);
  params.setIntParameter(2, 2);
  BindLog.format("S_1", null, params, true, 50);
  // current:  " FE=> Bind(stmt=S_1,portal=null,$1=<...(truncated)"
  // expected: no "$1=<" without a character of its value, nor a part of ",$1=<"
  ```

- Proposed solution: F34 fixes the cut: a prefix stays only together with a character of its value. Run the test's assertion over a range of limits, so that the cut falls at each position in the line. If F34 is deferred, this finding is deferred with it, and the commit message that is merged does not claim that such endings are avoided.
- Retest: A test formats two `int4` parameters at every limit from 1 to the full length, 86, and the three parameters of the existing test at every limit from 60 to 199. No trace ends in `=<...(truncated)`, or in a part of a parameter prefix before the marker, as at limits 46 to 49 and 73 to 76, and a limit equal to the full length gives the whole trace. The test fails at the reviewed head.

### F34 major: The position of the cut is decided in eight places, six of them wrong, and the last one, `truncate`, cuts again without the checks of the others (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:37-51` · Confidence: high

- Problem: `truncate` moves the cut back by 14 characters to make room for `...(truncated)`, so whatever an earlier place decided about the cut is lost. A trace can end in half of a surrogate pair, in half of a doubled quote, or in a parameter prefix with no value.
- Evidence:
  - fact: LogMessageUtils.java:48 cuts at `maxLength - TRUNCATION_SUFFIX.length()`, whatever stands there. BindLog.java:125 and 131 and QueryExecutorImpl.java:1843 pass it the finished line.
  - fact: A `VARCHAR` of 50 single quotes, whose full trace has 155 characters, is cut inside a doubled quote at 50 limits, every odd one from 53 to 151. With `appendQuotedStringPrefix` corrected to keep whole pairs, the same 50 traces are still cut inside one. 50 backslashes with `standardConformingStrings` false are cut inside a pair at the same limits.
  - fact: A `VARCHAR` of 50 U+1F600 characters leaves an unpaired surrogate at 50 limits from 53 to 151. A copy of the statements at QueryExecutorImpl.java:1830-1843, run with a query of 30 such characters, statement `S_1`, and no parameters, leaves one at 28 limits from 43 to 97.
  - fact: Two `int4` parameters give a trace that ends in `,$1=<...(truncated)` at limit 50, in `,$1=...(truncated)` at 49, in `,$1...(truncated)` at 48, in `,$...(truncated)` at 47, and in `,...(truncated)` at 46. Limits 73 to 77 do the same for `$2`.
  - fact: A prototype of the proposed place, run on the inputs of the retest at the same limits, passes it, and returns the full trace wherever that fits.
- Reproducer:

  ```java
  params.setStringParameter(1, repeat('\'', 50), Oid.VARCHAR);
  BindLog.format("S_1", null, params, true, 61);
  // current:  " FE=> Bind(stmt=S_1,portal=null,$1=<(''''''''''...(truncated)"  4 pairs and a half after the opening quote
  // expected: 4 whole pairs after the opening quote, then ...(truncated)
  ```

- Proposed solution: Choose the cut once, in the place that owns the line and its limit, which F33 needs too. That place appends whole units only: a surrogate pair, an escaped character, or a parameter prefix together with the first character of its value. While it appends, it remembers the last end of a unit after which `...(truncated)` still fits, and stops once the line passes the limit. Only then does it go back to that position and add the marker, so a line that fits stays whole, and nothing cuts the finished line again. A check for one more kind of pair in `truncate` would not do, because `truncate` sees only characters and cannot tell a doubled quote from two separate ones, or a prefix from a value. Sites to move: BindLog.java:48-56; BindLog.java:125 and 131; LogMessageUtils.java:44-49, 78-83, and 145-168; QueryExecutorImpl.java:1831 and 1843. All of these are wrong. BindLog.java:77-81, which replaces a `bytea` as a whole, and the limit on escaping at LogMessageUtils.java:106-128 are right.
- Retest: A `VARCHAR` of 50 single quotes leaves an even number of quotes after the opening one at every limit from 15 to 152 (from 153 on, the closing quote of the literal shows too). 50 backslashes with `standardConformingStrings` false leave an even number of backslashes, and 50 U+1F600 characters leave no unpaired surrogate, at every limit from 15 to the length of the full trace. Two `int4` parameters give no trace that ends in `,$1=<`, `,$1=`, `,$1`, `,$`, or the same for `$2`, before `...(truncated)` at any limit from 15 to 86, nor in the first `,` of a prefix at limits 46 and 73. In all four cases a limit equal to the full length gives the full trace. All four inputs fail at the reviewed head.

### F11 minor: The final `truncate` cuts at a fixed index, so a trace can end in half of a surrogate pair or of a doubled quote (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:48` · Confidence: high

- Problem: `appendQuotedStringPrefix` avoids a split surrogate pair in the value, but the type that `BindLog` appends after a long string exceeds the limit, and `truncate` then cuts the value again without that check. The Parse trace is cut the same way.
- Evidence:
  - fact: LogMessageUtils.java:48: `sb.append(message, 0, maxLength - TRUNCATION_SUFFIX.length());`. `appendBounded`, which shortens the SQL of the Parse trace, cuts the same way at line 82.
  - fact: Run with a `VARCHAR` of 500 U+1F600 characters at each limit from 100 to 199: 50 of the 100 traces hold an unpaired surrogate. `appendQuotedStringPrefix` called alone leaves none.
  - fact: Run with a `VARCHAR` of 50 single quotes: the trace is cut inside a doubled quote at 50 limits from 53 to 151. 50 backslashes with `standardConformingStrings` false are cut inside a pair at the same limits.
  - fact: A copy of the statements that build the Parse trace (QueryExecutorImpl.java:1830-1843), with a query of 30 U+1F600 characters, statement `S_1`, and no parameters, leaves an unpaired surrogate at 28 limits from 43 to 97.
- Reproducer:

  ```java
  params.setStringParameter(1, repeat("\uD83D\uDE00", 500), Oid.VARCHAR);
  for (int limit = 100; limit < 200; limit++) {
    String log = BindLog.format("S_1", null, params, true, limit);
    // current:  50 of the 100 traces hold an unpaired surrogate
    // expected: none does
  }
  ```

- Proposed solution: F34 fixes this. Stepping back by one character in `truncate` and `appendBounded` would not: it handles the surrogate pair, but not a doubled quote or backslash. If F34 is deferred, this finding is deferred with it.
- Retest: No Bind trace for a `VARCHAR` of 500 U+1F600 characters holds an unpaired surrogate at any limit from 100 to 199, with or without one ASCII character in front of the string, and no Parse trace for a query of 30 such characters does at any limit. A `VARCHAR` of 50 single quotes leaves an even number of quotes after the opening one at every limit from 53 to 152. All fail at the reviewed head.

### F12 minor: The Javadoc of `appendQuotedStringPrefix` promises not to cut inside a doubled quote, but the method does so when the value has consecutive quotes (comments, correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-162` · Confidence: high

- Problem: The check looks at one character on each side of the cut, so it cannot tell the middle of a pair from the boundary between two pairs, and at the boundary it moves the cut into a pair. With `standard_conforming_strings` off, a doubled backslash is not checked at all.
- Evidence:
  - fact: LogMessageUtils.java:90-91: "without ending inside a\n   * surrogate pair or a doubled quote".
  - fact: For a value of 20 backslashes with `standardConformingStrings` false and `maxLength` 8, the result keeps three backslashes after the opening quote.
  - fact: For the value of the reproducer and `maxLength` 5, the check also removes the opening quote: the result is `(...`.
  - fact: With the method corrected to keep whole pairs, a Bind trace of 50 quotes is still cut inside a pair at 50 limits from 53 to 151, because `truncate` cuts it again.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "''''''''", null, true, 9);
  // current:  (''''...   one and a half pairs after the opening quote
  // expected: ('''''...  two whole pairs
  ```

- Proposed solution: F34 fixes this: the whole escaped form of a source character is appended only where it fits, so no check of quotes after the cut is needed. If F34 is deferred, this finding is deferred with it.
- Retest: For a value of 50 quotes, and for one of 50 backslashes with `standardConformingStrings` false, every `maxLength` from 6 to 20 leaves an even number of quotes or backslashes after the opening quote, and for the quotes `maxLength` 5 gives `('...`. If the method is replaced, the same holds for the code that cuts the string in its place. Both values fail at the reviewed head.

## Findings without a class

### F2 major: The `maxLogMessageLength` entry says every trace over the limit ends with `...(truncated)`, but a Bind trace whose `bytea` was replaced by its size ends with `)` (naive-reader, docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A user who searches a log for `...(truncated)` to find incomplete Bind lines misses these, and nothing on the page explains `<20000 bytes>`.
- Evidence:
  - fact: BindLog.java:77-80 appends `"<" + byteaBytes + " bytes>"` and continues with the next parameter; BindLog.java:128-130 then appends `)`.
  - fact: Run with a 20000-byte `bytea` and the int 42 at limit 16384: ` FE=> Bind(stmt=S_1,portal=null,$1=<<20000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`. At limit 0 the trace has 40088 characters.
  - fact: A shortened string can also be marked by a bare `...` with more text after it: a `TIMESTAMPTZ` string `2026-01-01` at limit 75 gives ` FE=> Bind(stmt=S_1,portal=null,$1=<('2026-01-01...>,type=TIMESTAMPTZ)`.
- Proposed solution: Say that a `bytea` value that does not fit is replaced by its size, as in `<20000 bytes>`, and that `...(truncated)` ends only a line that was itself cut or that lost parameters. Where a string can still end in a bare `...` with more text after it once F33 is fixed, as the fix of F10 asks, describe that marker too.
- Retest: The entry in `use.md` describes the line that `BindLog.format` returns at the default limit for a 20000-byte `bytea` followed by an int, and for a 20000-character string followed by an int, including how each shortened value is marked.

### F5 major: No test covers the limit on the `FE=> Parse(...)` trace, or that `maxLogMessageLength` reaches either trace (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1829-1844` · Confidence: high

- Problem: The tests pass a limit straight to `BindLog.format`. If `sendParse` ignored the limit, or the connection ignored the property or its default, the suite would stay green.
- Evidence:
  - fact: A search of `pgjdbc/src/test` finds neither `maxLogMessageLength` nor `MAX_LOG_MESSAGE_LENGTH`, so a run with a server does not close the gap.
  - fact: The coverage report, from a run without a server, lists lines 1831, 1834, 1835, 1843, 1887, and 1888 as not executed.
  - fact: use.md:525-526: "Maximum length in characters of the FINEST `FE=> Bind(...)` and `FE=> Parse(...)` protocol dump\ntraces".
- Reproducer:

  ```java
  Properties props = new Properties();
  PGProperty.MAX_LOG_MESSAGE_LENGTH.set(props, 100);
  try (Connection con = TestUtil.openDB(props);
       PreparedStatement ps = con.prepareStatement("SELECT ? /* " + repeat('q', 500) + " */")) {
    ps.setString(1, repeat('v', 500));
    ps.executeQuery();
  }
  // handler: a TestLogHandler on the org.postgresql logger at FINEST
  // expected: the FE=> Parse( and FE=> Bind( messages of this statement have at most 100 characters
  ```

- Proposed solution: Add a test with a server that records the `FINEST` messages through `TestLogHandler`, as `BatchDeadlockTest` does, and checks both traces for a set limit, for the default, and for `0`. A Parse formatter beside `BindLog.format` would let the Parse boundaries be tested without a server.
- Retest: Tests set the property on a connection and assert the length of the recorded Parse and Bind traces. They fail when `sendParse` or `sendBind` ignores `maxLogMessageLength`.

### F6 major: `hugeSingleValueKeepsReadablePrefix` passes when the full literal is built before it is cut, so no test covers the memory limit for strings (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:81-87` · Confidence: high

- Problem: The change exists to prevent an `OutOfMemoryError`, but the test checks only the text that is left after the cut. A later edit could bring back the full allocation with the suite green.
- Evidence:
  - fact: With `if (usePrefix)` (BindLog.java:99) replaced by `if (false)`, `format` builds the literal of the whole value and then cuts it; all 17 tests pass.
  - fact: For a 2,000,000-character string at limit 256, `format` allocates about 1,800 bytes at the reviewed head and about 4,200,000 bytes with that edit, measured with `com.sun.management.ThreadMXBean.getThreadAllocatedBytes`.
  - fact: Commit 632b5f1: "skip materializing values that already exceed the remaining budget".
- Reproducer:

  ```java
  params.setStringParameter(1, repeat('H', 2_000_000), Oid.VARCHAR);
  BindLog.format(null, null, params, true, 256); // load the classes first
  long thread = Thread.currentThread().getId();
  long before = threads.getThreadAllocatedBytes(thread); // com.sun.management.ThreadMXBean
  BindLog.format(null, null, params, true, 256);
  long allocated = threads.getThreadAllocatedBytes(thread) - before;
  assertTrue(allocated < 1_000_000, "bytes allocated by format: " + allocated);
  // passes; fails when the full literal is built first
  ```

- Proposed solution: Assert that formatting a very large string allocates far less than the string holds, and skip the test on a JVM that cannot measure allocation.
- Retest: A test fails when `BindLog.format` builds the literal of a string far over the limit in full before cutting it. No test does at the reviewed head.

### F7 minor: `estimateLogSize` overflows `int` for a declared length of about 1 GiB or more, so the value is logged as `...(unestimated)` or rendered in full (correctness, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520-532` · Confidence: high

- Problem: The limit fails for the largest values. From `Integer.MAX_VALUE - 4` bytes the estimate wraps to a small positive number, and the whole hex literal is built in the heap before `sendBind` can reject the message as too long.
- Evidence:
  - fact: Lines 522, 528, and 531 compute `2 * length + 11` in `int`.
  - fact: Run with a `ByteStreamWriter` at limit 16384: length 1073741818 is logged as `<1073741818 bytes>`; 1073741824 has the estimate -2147483637 and is logged as `...(unestimated)`; 2147483643 has the estimate 1 and 2147483647 the estimate 9, and for both `BindLog.format` calls `writeTo`.
  - fact: QueryExecutorImpl.java rejects a message over 0x3fffffff bytes with `Bind message length {0} too long.`, but only after the trace is built at line 1887.
- Reproducer:

  ```java
  ByteStreamWriter writer = new ByteStreamWriter() {
    @Override public int getLength() {
      return 1 << 30;
    }

    @Override public void writeTo(ByteStreamTarget target) {
      throw new AssertionError("must not be rendered");
    }
  };
  params.setBytea(1, writer);
  BindLog.format("S_1", null, params, true, 16_384);
  // current:  $1=<...(unestimated)>
  // expected: $1=<<1073741824 bytes>>
  ```

- Proposed solution: Compute and return the estimate as a `long`, and keep it a `long` in `BindLog`.
- Retest: At limit 16384, writers that report lengths 1073741824 and 2147483643 are both logged as `<N bytes>` with their own length, and `writeTo` is never called. Both fail at the reviewed head.

### F8 minor: A negative `maxLogMessageLength` silently turns the limit off, and the documentation names only `0` (reliability, naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270` · Confidence: high

- Problem: A mistyped or miscomputed value connects without any message and brings back the unlimited traces that can exhaust the heap.
- Evidence:
  - fact: QueryExecutorImpl.java:270: `this.maxLogMessageLength = Math.max(0, PGProperty.MAX_LOG_MESSAGE_LENGTH.getInt(info));`
  - fact: use.md:530: "Set to `0` to disable the limit". PGProperty.java:472 and the Javadoc of `BaseDataSource.setMaxLogMessageLength` also name only `0`.
  - fact: The driver rejects a negative `scramMaxIterations` (ConnectionFactoryImpl.java:1046) with `{0} must be a non-negative integer, but was: {1}`.
- Proposed solution: Reject a negative value when the connection is opened, as `scramMaxIterations` does. For `-1` the user would see: `maxLogMessageLength must be a non-negative integer, but was: -1`. If a negative value is meant to disable the limit, say so in `use.md`, the `PGProperty` description, and the setter's Javadoc.
- Retest: Opening a connection with `maxLogMessageLength=-1`, and with `-16384`, fails with an error that names the property and the value, or the documentation says that every negative value disables the limit.

### F9 minor: The documentation does not name the FINEST `FE=> SimpleQuery(...)` trace among those `maxLogMessageLength` does not limit (correctness, reliability, change-reach, intent-scope)

`docs/content/documentation/logging.md:29-33` · Confidence: high

- Problem: With `preferQueryMode=simple`, the driver writes the parameter values into the SQL text, so this trace carries the same large values as Bind, at full length. A user who relies on the default limit to turn FINEST on in that mode gets no warning.
- Evidence:
  - fact: QueryExecutorImpl.java:2296-2300 builds `nativeSql` with `query.toString(params, ...)` and passes it whole to `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql);`.
  - fact: logging.md:30-32 lists the "Other traces" that are not limited as the server messages and `Constructing object from type=...`. use.md:526-530 and PGProperty.java:469-471 and 477 do not name `SimpleQuery` either.
  - fact: The commit messages claim the limit for Bind and Parse only.
  - inference: The SQL text has to be built for sending in any case, so a limit on this trace saves only the copies made to format and write the record. Not run: the path needs a server.
- Proposed solution: Name the trace, and `preferQueryMode=simple`, among the traces without a limit in `logging.md`, `use.md`, and the `PGProperty` Javadoc and description. Limiting it as well, with `LogMessageUtils.truncate` under an `isLoggable` check, would also do.
- Retest: Either `logging.md`, `use.md`, and the property description each name `SimpleQuery` as not limited, or, with `preferQueryMode=simple` and `maxLogMessageLength=256`, a query with a 100000-character string parameter and one with 1000 short parameters each log a `SimpleQuery` message of at most 256 characters.

### F10 minor: One long string hides its own type and every later parameter in the Bind trace, while an oversized `bytea` does not (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: A reader who debugs a statement with one large text value and several small ones, such as an id, loses the small ones.
- Evidence:
  - fact: `appendQuotedStringPrefix` fills all the room left. Run at the default limit with a 20000-character string and then the int 42: the line ends in `aaaa...(truncated)`, with neither `type=VARCHAR` nor `$2`.
  - fact: The same run with a 20000-byte `bytea` ends in `$1=<<20000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`, and the test `oversizedByteaUsesBytesPlaceholderAndKeepsLaterParam` requires that.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 20_000), Oid.VARCHAR);
  params.setIntParameter(2, 42);
  String log = BindLog.format("S_1", null, params, true, 16_384);
  assertTrue(log.contains("$2=<"));
  // current: fails, the line ends in aaaa...(truncated)
  // expected: passes, as for a 20000-byte bytea
  ```

- Proposed solution: Limit how much of the line one string may use, so that its type and the later parameters still fit. For the input above the line would then end in `aaaa...>,type=VARCHAR,$2=<('42'::int4)>,type=INT4)`.
- Retest: At the default limit, a 20000-character string followed by the int 42 gives a line of at most 16384 characters that contains `type=VARCHAR` and `$2=<('42'::int4)>`. A 1000000-character string as the second of three parameters keeps the third one too. Both fail at the reviewed head.

### F14 minor: The Javadoc of `estimateLogSize` promises raw bytes for binary values and a lower bound on the rendered length, and the method returns neither (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: The last commit changed the result for binary values to the length of the hex literal and left the comment. A maintainer who follows it would double the value again.
- Evidence:
  - fact: Lines 507-508: "(or raw bytes for binary payloads — a lower\n   *         bound on rendered length)". Lines 522, 528, and 531 return `2 * length + 11`.
  - fact: For a 300000-byte stream bound as `bytea` the method returns 600011, while `toString` renders `?`. For a binary `int4` it returns 19, while `('1'::int4)` has 11 characters.
- Proposed solution: Say what the method returns: the source length for a `String`, the length of the `bytea` hex literal for the three binary types, and `-1` for another type. Call it an estimate, not a lower bound.
- Retest: The comment is true for a `byte[]`, a stream-backed `bytea`, and a binary `int4`.

### F15 minor: `appendQuotedStringPrefix` documents `type` as the SQL type name for `::cast` but never reads it, so `BindLog.typeNameForCast` has no effect either (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:95-100` · Confidence: high

- Problem: A reader has to work out that both call sites compute a cast that is then dropped, and that the `if` at lines 138-143, which holds only comments, does nothing.
- Evidence:
  - fact: In the method's body, `type` occurs only in the text of a comment (line 130). BindLog.java:100 and 109 pass `typeNameForCast(oid)`, and those are its only uses.
  - fact: `room` at line 131 equals `remaining` at line 102, since nothing is appended to `sb` between them, so the check at lines 132-134 repeats lines 103-105.
- Proposed solution: Remove the parameter with its `@param` line, `typeNameForCast`, the empty `if`, the comment at lines 163-165, and the second computation of the room with its check.
- Retest: `appendQuotedStringPrefix` has no parameter it does not read and no branch without a statement, no code computes a cast name that nothing reads, and the existing tests pass.

### F16 minor: `appendQuotedStringPrefix` repeats the escaping rules of `Utils.escapeLiteral` and already differs from them for a zero character (architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107-128` · Confidence: high

- Problem: A fix to one copy does not reach the traces that use the other.
- Evidence:
  - fact: Utils.java:64-105 doubles quotes, and backslashes when `standard_conforming_strings` is off, by the same rules.
  - fact: For `a\0b`, `Utils.escapeLiteral` throws `Zero bytes may not occur in string parameters.`, and `SimpleParameterList.quoteAndCast` then ends the value after the zero character. `appendQuotedStringPrefix` continues and appends `b`.
- Proposed solution: Share one escape of a single character between `Utils.escapeLiteral` and this method, so that this method decides only where to stop.
- Retest: The rule for which characters are doubled exists in one place, and `LogMessageUtils` calls it.

### F18 minor: No test covers how a cut string is escaped, or that the cut does not split a surrogate pair or a doubled quote (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:153-162` · Confidence: high

- Problem: Every cut string in the tests is made of ASCII letters, digits, and hyphens, so the rules that the Javadoc states for this method are never exercised.
- Evidence:
  - fact: With the surrogate check, the doubled-quote check, and both escaping branches disabled (lines 118, 123, 154, 158), all 17 tests pass.
  - fact: The coverage report lists lines 119, 123, 124, 126, 155, 160, and 161 as not executed.
- Reproducer:

  ```java
  private static String prefix(String text, boolean standardConformingStrings, int maxLength) {
    StringBuilder sb = new StringBuilder();
    LogMessageUtils.appendQuotedStringPrefix(sb, text, null, standardConformingStrings, maxLength);
    return sb.toString();
  }

  assertEquals("('a...", prefix("a\uD83D\uDE00bcdefgh", true, 7)); // passes
  assertEquals("('a...", prefix("a'bcdefghijkl", true, 7));         // passes
  assertEquals("('''''...", prefix("''''''''''", true, 9));        // current: (''''...
  assertEquals("('a...", prefix("a\\bcdefghijkl", false, 7));       // current: ('a\...
  ```

- Proposed solution: Test the method directly with literal expected values. The last two cases below need the fix of F12. If the fix of F34 replaces the method, run the same cases against the code that cuts the string in its place.
- Retest: Tests fail when the surrogate check, the quote check, or the doubling of quotes or backslashes is removed. They include ten quotes with room for 9, expecting `('''''...`, and `a\bcdefghijkl` with `standardConformingStrings` off and room for 7, expecting `('a...`; both fail at the reviewed head.

### F20 minor: `appendBounded` has no test for a full buffer or for room no longer than the suffix (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:60-67` · Confidence: high

- Problem: Near the limit, these two branches keep the buffer within its length. The matching small limits of `truncate` are tested.
- Evidence:
  - fact: The coverage report lists LogMessageUtils.java:72, 79, and 80 as not executed.
  - fact: The mutation report lists as surviving "removed conditional - replaced comparison check with false" on lines 71 and 78, and "changed conditional boundary" on line 74.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(sb, "value", 4));
  assertEquals("pre:", sb.toString()); // passes; no such test exists

  sb = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(sb, "value", 6));
  assertEquals("pre:..", sb.toString()); // passes; no such test exists
  ```

- Proposed solution: Add one case per boundary: no room left, room for part of the suffix, room for exactly the suffix, and a value that fills the room exactly.
- Retest: Tests assert the buffer and the return value for zero room and for room shorter than the suffix, and fail when either branch is removed.

### F21 minor: The `<N bytes>` placeholder is tested for one of three payload types and not at its size boundary (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:91-97` · Confidence: high

- Problem: The size of a `byte[]` and of a `ByteStreamWriter` is computed in branches of their own. An error in either would show a wrong count or render the whole value.
- Evidence:
  - fact: `setBytea(int, byte[], int, int)` binds a `StreamWrapper` (SimpleParameterList.java:150), so the test reaches only that branch.
  - fact: The coverage report lists SimpleParameterList.java:531, 544, and 550 as not executed.
  - fact: The boundary mutant on `estimated > remaining` (BindLog.java:77) survives.
- Proposed solution: Add an oversized `ByteStreamWriter` and an oversized `byte[]` case, and a pair of limits where the literal of 2 * N + 11 characters just fits and just does not.
- Retest: Tests assert `<N bytes>` for a `ByteStreamWriter` and a `byte[]` payload, and the literal against the placeholder on both sides of the size boundary.

### F22 minor: An unused `assertEquals` import here and a misplaced import in `QueryExecutorImpl` make `autostyleJavaCheck` fail; run `./gradlew autostyleApply` (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:8` · Confidence: high

- Evidence:
  - fact: `./gradlew :postgresql:autostyleJavaCheck` fails at the reviewed head. It removes `import static org.junit.jupiter.api.Assertions.assertEquals;` from this file and moves `import org.postgresql.util.internal.LogMessageUtils;` (QueryExecutorImpl.java:105) after the `IntSet` import.
- Retest: `./gradlew :postgresql:autostyleJavaCheck` passes.

### F23 minor: `CHANGELOG.md` has no entry for the new `maxLogMessageLength` property, or for the default that now shortens Bind and Parse traces (change-description, compatibility)

no line · Confidence: high

- Problem: After an upgrade, FINEST Bind and Parse lines over 16384 characters are cut by default. A user who relies on the complete line has to learn that `maxLogMessageLength=0` restores it.
- Evidence:
  - fact: `CHANGELOG.md` has an `[Unreleased]` section, and the change does not edit the file.
  - fact: Earlier properties have entries there, such as `flushCacheOnDdl`, `connectExecutor`, and `classLoaderStrategy` under 42.7.13.
- Proposed solution: Add an `[Unreleased]` entry that names the property, its default, the heap exhaustion of issue #995, and `0` as the way to get the complete lines back.
- Retest: `CHANGELOG.md` under `[Unreleased]` names `maxLogMessageLength`, the default `16384`, and the value `0`.

### F24 minor: The change says "cap" and "hard length cap" where the repository's rules require "limit" (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:14-15` · Confidence: high

- Evidence:
  - fact: AGENTS.md: "ceiling, cap | limit | As noun and as verb: limit a length, do not cap it." and "hard cap, soft cap | say what the limit does". The list "binds identifiers as well as prose" and covers commit messages.
  - fact: Main code and docs: BindLog.java:14, QueryExecutorImpl.java:3417, SimpleParameterList.java:556, LogMessageUtils.java:13, 62, and 97, logging.md:29.
  - fact: BindLogTest.java: lines 22, 57 (`manyBindsAreCapped`), 68, 71, 72, 84, 85, and 123.
  - fact: The subjects of commits 632b5f1, 5ce8aaf, and 925a438 use "cap" too.
- Proposed solution: Write "limit" in all of these places, and rename the test, for example to `manyBindsAreLimited`. The `BindLog` Javadoc can say what the limit does: no line is longer than `maxLogMessageLength`.
- Retest: A case-insensitive search for the words `cap`, `caps`, and `capped`, and for `Capped` in names, finds nothing in the lines this change adds or in the commit messages that will be merged.

### F26 nit: The connection property table in `README.md` has no row for `maxLogMessageLength` (change-reach, docs-pages)

`README.md:114-116` (outside the diff) · Confidence: high

- Evidence:
  - fact: README.md:114 and 116 list the logging properties `logServerErrorDetail` and `logUnclosedConnections`; a search of the file for `maxLogMessageLength` finds nothing.
  - fact: The table already lacks other properties, such as `flushCacheOnDdl`, `connectExecutor`, and `scramMaxIterations`.
- Proposed solution: Add a row with the type Integer, the default `16384`, and the meaning of `0`.
- Retest: `README.md` has a `maxLogMessageLength` row whose type and default match `PGProperty`.

### F27 nit: The logging note sends the reader to "the connection parameters documentation" without a link (docs-pages)

`docs/content/documentation/logging.md:33` · Confidence: high

- Evidence:
  - fact: binary-data.md:40 links the same section as `/documentation/use/#connection-parameters`.
- Proposed solution: Link it to `/documentation/use/#connection-parameters`.
- Retest: The note links to the connection parameters section of `use.md`.

### F28 nit: The Javadoc of `appendQuotedStringPrefix` limits the escaping to "the first {@code remaining} source characters", but `remaining` is a local variable the comment never defines (naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:88-91` · Confidence: high

- Evidence:
  - fact: The parameters are `sb`, `text`, `type`, `standardConformingStrings`, and `maxLength`; `remaining` is declared in the body at line 102.
- Proposed solution: State the result instead: the method appends as much of the escaped text as fits in `maxLength - sb.length()` characters together with the `...` after it, and never writes the closing quote.
- Retest: Every name in the comment is a parameter, a linked member, or defined in the comment.

### F29 nit: No parameter value reaches the unknown-type branch, so `...(unestimated)` and the test that writes a private field by reflection cover a case the driver cannot produce (simplicity, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:69-73` · Confidence: high

- Problem: Renaming `paramValues` breaks the test although no behavior changes. The test also passes if `toString()` is called and its result discarded, which is what its name rules out.
- Evidence:
  - fact: Every write to `paramValues` goes through the private `bind` (SimpleParameterList.java:68-83), stores `NULL_OBJECT` or `null`, or copies the array of another `SimpleParameterList` (lines 640 and 694). The callers of `bind` pass `byte[]`, `String`, `StreamWrapper`, `ByteStreamWriter`, or `NULL_OBJECT`, all of which `estimateLogSize` handles.
  - fact: BindLogTest.java:115: `SimpleParameterList.class.getDeclaredField("paramValues")`. The assertions at lines 123-125 inspect only the text of the line.
  - fact: Commit 5ce8aaf adds the branch to answer a review: "Treat estimateLogSize < 0 (unknown type) as unestimated and use a\nplaceholder instead of fully materializing via toString". It does not say that no such value can be stored.
  - fact: The only input that reaches the branch today is the `int` overflow of F7.
- Proposed solution: Once the estimate no longer overflows, remove the branch, the placeholder, and the test. If the branch stays as a safeguard, make the test value's `toString()` throw, so that the test checks what its name says.
- Retest: `BindLog` has no output that only a value stored by reflection can produce, or the test fails when `toString()` is called on the value.

### F30 nit: `BindLog.format` repeats the `>,type=` line six times, once for each way to render the value (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:69-86` · Confidence: high

- Evidence:
  - fact: BindLog.java lines 60, 71, 79, 84, 102, and 114 each append `">,type="` and the type name; the first five are followed by `continue`.
- Proposed solution: Move the choice of how to render one value into a method, and append `>,type=` once in the loop after the call.
- Retest: `BindLog.java` appends `>,type=` in one place, and the existing tests pass.

### F31 nit: `truncateVerySmallMaxLength` and two other tests chain independent cases, so the first failure hides the rest (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:39-46` · Confidence: high

- Evidence:
  - fact: Lines 41, 42, and 44 call `truncate` with limits 1, 3, and 14 in one method; lines 19-20 and 26-27 chain two calls each.
  - fact: CONTRIBUTING.md:410: "Consider using "single assertion" per test method."
- Proposed solution: Make each group one `@ParameterizedTest` with a row per limit, as `IntSetTest` in the same package does, and state the outcome in the name, such as `aLimitWithinTheSuffixKeepsOnlyPartOfTheSuffix`.
- Retest: With two of the limits broken, the report names both.

## Held until the code is settled

### F25 minor: Two of the three fix commits correct the first one after review, and the branch contains a merge from `master`; squash them and rebase before the merge (change-description)

no line · Confidence: high

- Problem: The recent history of `master` is linear, so a rebase merge would keep "address Bind log cap review (literal size, prefix, package)" as a commit of its own, whose subject does not say what changed.
- Evidence:
  - fact: Commits 5ce8aaf ("tighten Bind log cap for unknown sizes and review nits") and 925a438 ("address Bind log cap review") rework `BindLog`, which 632b5f1 adds. ea77f52 is a merge commit.
  - fact: None of the last 40 first-parent commits before the base is a merge commit.
- Proposed solution: Keep one commit whose body states the final behavior: the property and its default, how a value or a line is shortened, and `Fixes #995`.
- Retest: The branch has no merge commit and no commit that only corrects an earlier commit of the branch.
