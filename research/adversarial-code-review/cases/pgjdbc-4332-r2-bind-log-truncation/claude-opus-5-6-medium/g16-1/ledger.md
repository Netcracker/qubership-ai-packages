# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

/var/tmp/eval-247/tmp/tmp.IV0BD175gR/repo · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (9 major, 23 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 706 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (full :postgresql:test suite and diff mutation run; 134 of 170 changed lines executed; 150 of 217 mutants killed, 39 survived, 28 not reached; measure/README.md), family-sweep (one sweep for both families that qualified: D1, where the trace is cut (root cause F33), and D2, whether the trace is marked as cut (root cause F34)); skipped: concurrency-lifecycle (the change touches no thread, lock, shared state, shutdown, or resource ownership), formats (no configuration file, schema, or chart changed; the new option joins the existing connection property syntax), helm-charts (no Helm chart changed), agent-instructions (no agent instructions or decision records changed); failed: none

## Class C1: The trace is filled to the limit and then cut again

Root cause: `BindLog`, `LogMessageUtils`, and `sendParse` each place a cut from the room left at that moment, and the final `truncate` cuts again at a fixed offset without seeing where a prefix, a character, or a literal begins; F33 names the one place that should decide.

### F2 major: A Bind trace can still end in `,$1=<...(truncated)`, and `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` misses it because it runs at one limit that never reaches the check (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:145-154` · Confidence: high

- Problem: At limit 80 the first value uses all the room, so the loop stops at the earlier length check. At other limits the same parameters give the cut-off prefix that the test and the commit message rule out.
- Evidence:
  - fact: The test's three parameters end in `=<...(truncated)` at limits 55, 119, and 143, and at no other limit from 20 to 260.
  - fact: Two int4 parameters in statement `S_1` end in `=<...(truncated)` at limits 50 and 77, two int4 nulls at 50 and 72, and a 20-byte bytea with an int at 50, 77, and 118. One to three characters below, the trace ends in part of the prefix: `,$...(truncated)`, `,$1...(truncated)`, `,$1=...(truncated)` at 47 to 49.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:52-53`, the branch taken when the prefix does not fit, is not executed by any test. With the condition on line 51 replaced by `false`, `BindLogTest` passes.
  - fact: Commit 5ce8aaf: "Avoid dangling \",$i=<\" fragments by checking budget before the prefix".
  - fact: The prefix fits when it is written. `LogMessageUtils.truncate`, called at `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:125` and `131`, then replaces the end of the line with the 14 characters of `...(truncated)`, which removes the value behind the prefix.
- Reproducer:

  ```java
  @ParameterizedTest
  @ValueSource(ints = {55, 80, 119, 143})
  void aTruncatedTraceDoesNotEndInAParameterPrefix(int limit) throws SQLException {
    SimpleParameterList params = new SimpleParameterList(3, transferModeRegistry);
    params.setStringParameter(1, repeat('a', 40), Oid.VARCHAR);
    params.setStringParameter(2, "bb", Oid.VARCHAR);
    params.setStringParameter(3, "cc", Oid.VARCHAR);

    String log = BindLog.format("S_dangle", null, params, true, limit);

    // limit 55, current: " FE=> Bind(stmt=S_dangle,portal=null,$1=<...(truncated)"
    // 55, 119, and 143 fail today; 80 passes
    assertFalse(log.endsWith("=<" + LogMessageUtils.TRUNCATION_SUFFIX), log);
  }
  ```

- Proposed solution: F33 fixes the trace: a prefix is written only together with the start of its value and is never cut. The test then has to run over the limits around each prefix. If F33 is deferred, this finding is deferred with it.
- Retest: For the three parameters of the test, no limit from 20 to 260 gives a trace that ends in `,$`, `,$N`, `,$N=`, or `,$N=<`, with or without `...(truncated)` after it. A test covers 55, 119, and 143, and also the limits around the second and third prefix where the values are integers.

### F33 major: `BindLog`, `LogMessageUtils`, and `sendParse` each decide where to cut a trace, and the final `truncate` overrides them at a fixed offset (architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:47-50` · Confidence: high

- Problem: Each place knows only the room left at that moment, and none leaves room for `...(truncated)`. The last cut therefore falls wherever 14 characters before the limit happens to be: in a parameter prefix, a surrogate pair, a doubled quote, or a bytea literal.
- Evidence:
  - fact: Two int4 parameters end in `$1=<...(truncated)` at limit 50 and in `$2=<...(truncated)` at 77. Limits 47 to 49 end in `,$`, `,$1`, and `,$1=` before the suffix.
  - fact: A `varchar` of 40 quotes leaves an odd number of quotes in the Bind trace at every odd limit from 61 to 133, because `truncate` cuts after `appendQuotedStringPrefix` has chosen its position.
  - fact: One 20-byte bytea followed by the int 42 is cut inside the bytea literal at limits 87 to 101.
- Proposed solution: Keep the limit and the cut in one writer in `LogMessageUtils`. Callers append text in pieces that must stay whole: a parameter prefix with the start of its value, one escaped source character, a bytea literal with its type. The writer remembers the last boundary after which `...(truncated)` still fits. When a piece passes the limit, it goes back to that boundary, writes the suffix, and ignores the rest. `BindLog.format` and `sendParse` then need no length checks to place the cut. One check stays, because it chooses a form and not a cut: a bytea is written as its literal only where the literal, `>,type=BYTEA`, and what must follow fit, which is `)` after the last parameter and `...(truncated)` after any other; otherwise it is written as `<N bytes>`. Correcting `truncate` alone is not enough, because it no longer sees where the pieces begin.
  
  Two int4 parameters at limit 77 then give ` FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4...(truncated)`, and a 20-byte bytea with the int 42 at limit 87 gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<20 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  
  Places that take part in the cut today: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:43`, `51`, `70`, `77` (keeps only the choice of form), `100`, `109`, `112`, `125`, `131`; `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:48`, `79`, `82`, `108`, `148`, `152-162`; `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1831`, `1834`, `1843`.
- Retest: For every limit from 60 to one below the length of the full trace, a Bind trace that ends in `...(truncated)` does not end, before that suffix, in part of `,$N=<`, half a surrogate pair, half a doubled quote, or part of a bytea literal. Check it with two integers, a value of 40 quotes, a value of 40 emoji, and a 20-byte bytea followed by an integer. A Parse trace whose SQL text is emoji has no unpaired surrogate, with and without type OIDs.

### F9 minor: A truncated trace can end its content in half a surrogate pair or half a doubled quote, because `truncate` and `appendBounded` cut at a fixed offset (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:47-50` · Confidence: high

- Problem: An unpaired surrogate is shown as `?` in a UTF-8 log file, and half a doubled quote misstates the value. The checks in `appendQuotedStringPrefix` do not help, because `truncate` cuts the line again after them.
- Evidence:
  - fact: `BindLog.format` with one `varchar` of 100 emoji gives an unpaired surrogate at each odd limit from 61 to 75.
  - fact: `appendBounded` (`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:82`), which cuts the SQL text of a Parse trace, does the same: a buffer of 2 characters, 50 emoji, and limit 21 give an unpaired surrogate.
  - fact: `BindLog.format` with one `varchar` of 40 quotes leaves an odd number of quotes from the value at every odd limit from 61 to 133.
  - fact: The final `truncate` of `sendParse` (`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1843`) does it too: for a SQL text of 30 emoji and three type OIDs, limits 99 and 101 give an unpaired surrogate, although `appendBounded` appended the text whole.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, String.join("", Collections.nCopies(100, "\uD83D\uDE00")), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, params, true, 61);
  // current:  the character before "...(truncated)" is an unpaired high surrogate
  // expected: only whole surrogate pairs
  ```

- Proposed solution: F33 fixes this: the cut falls only between whole escaped characters. Moving the cut only for a surrogate pair would leave the doubled quotes, and doubled backslashes with `standard_conforming_strings` off. If F33 is deferred, this finding is deferred with it.
- Retest: For every limit from 60 to 75, a Bind trace of a value made of emoji contains no unpaired surrogate, and for every limit from 61 to 133 one of a value of 40 quotes does not end inside a doubled quote. A Parse trace whose SQL text contains emoji has no unpaired surrogate, with and without type OIDs.

### F10 minor: `BindLog` cuts a long string twice, so the `...` marker and the type that it writes after a value it really cuts never reach the log (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: The helper fills the line up to the limit, the caller appends `>,type=...`, and the final `truncate` removes both again.
- Evidence:
  - fact: At limit 16384, a 20000-character `varchar` followed by an int gives a trace that ends in `aaa...(truncated)`, with no `>,type=VARCHAR`.
  - fact: Over all limits from 60 to 399 and string lengths from 1 to 499 whose full trace exceeds the limit, no trace of a value that was cut contains `...>`.
  - fact: The `...` reaches the log only where the value is whole, for example TIMETZ `09:00+00` at limit 68: `$1=<('09:00+00...>,type=TIMETZ)`.
- Proposed solution: F33 fixes this: the writer makes the only cut. If F33 is deferred, this finding is deferred with it.
- Retest: For a 20000-character and a 200000-character string at limit 16384, the trace either keeps `...>,type=VARCHAR`, or no code computes a cut that `truncate` then discards.

### F11 minor: `appendQuotedStringPrefix` can end inside a doubled quote, which its Javadoc and inline comments rule out (correctness, comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-165` · Confidence: high

- Problem: The check looks only at the two characters around the cut. In a run of quotes these are both quotes between two pairs as well, so it moves a correct cut into the middle of a pair. Doubled backslashes with `standard_conforming_strings` off are not checked at all.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:90-91`: "without ending inside a surrogate pair or a doubled quote".
  - fact: For `a` followed by ten quotes, on an empty buffer, each even limit from 8 to 16 leaves an odd number of quotes after `a`. For ten backslashes with `standardConformingStrings=false`, the same limits leave an odd number of backslashes.
  - fact: Correcting this method alone does not change where a Bind trace ends: `truncate` (`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:48`) cuts the value again and also ends inside doubled quotes, for a value of 40 quotes at every odd limit from 61 to 133.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "a''''", null, true, 8);
  // current:  ('a'...
  // expected: ('a''...
  ```

- Proposed solution: F33 fixes this: a source character and its escaped form are one piece, which covers quotes, backslashes, and surrogate pairs together, and the comments at lines 163-165 can go. If F33 is deferred, this finding is deferred with it.
- Retest: For `a` followed by ten quotes and every limit from 8 to 16, the number of quotes after `a` is even. The same holds for the backslashes of a value of ten backslashes with `standardConformingStrings=false`.

### F36 minor: A bytea value slightly too long for the trace is cut in its literal instead of being shown as `<N bytes>` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:77` · Confidence: high

- Problem: The check leaves out the `>,type=BYTEA)` that follows the literal. A value that fits only without it fills the trace with hex digits, is cut by the final `truncate`, and hides every later parameter. A value a few bytes longer takes 61 characters and hides none.
- Evidence:
  - fact: At limit 16384, one bytea of 8163 to 8168 bytes gives 16384 characters ending in `...(truncated)`. One of 8169 bytes gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<8169 bytes>>,type=BYTEA)`.
  - fact: At a small limit the cut falls among the digits: 20 bytes and the int 42 at limit 87 end in `0000...(truncated)`, although ` FE=> Bind(stmt=S_1,portal=null,$1=<<20 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)` has exactly 87 characters.
  - fact: Commit 925a438: "Size bytea by hex literal length and show oversized values as <N bytes>."
  - fact: Counting `>,type=BYTEA)` in the check on line 77 gives the placeholder for 8163 and 8168 bytes and still logs 8162 bytes in full, but is not enough where a parameter follows: 20 bytes and the int 42 are then still cut inside the literal at limits 100 and 101, because no room is left for `...(truncated)`.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setBytea(1, new byte[8163], 0, 8163);
  String log = BindLog.format("S_1", null, params, true, 16_384);
  // current:  16384 characters that end in '::by...(truncated)
  // expected: " FE=> Bind(stmt=S_1,portal=null,$1=<<8163 bytes>>,type=BYTEA)"
  assertTrue(log.contains("<8163 bytes>"));
  ```

- Proposed solution: F33 fixes this: it chooses the literal only where the type and what must follow it fit too. If F33 is deferred, this finding is deferred with it.
- Retest: At limit 16384, one bytea of 8163 bytes and one of 8168 bytes are shown as `<N bytes>`, and one of 8162 bytes is shown in full. A 20-byte bytea followed by the int 42 is not cut inside its literal at any limit from 87 to 127.

## Class C2: The new tests check fragments of the trace for easy inputs

Root cause: The tests look for substrings, for inputs far from the point where the output changes form, so a wrong choice on either side of that point passes.

### F4 major: `unlimitedKeepsFullDump` passes even when `0` means 16384 and when the values are missing from the trace (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:184-189` · Confidence: high

- Problem: The trace is far shorter than the default limit, and the assertions look only for `$1=<`, `$2=<`, and `$3=<`. The documented meaning of `0`, the whole trace without a limit, therefore has no test in `BindLog`.
- Evidence:
  - fact: With `if (maxLogMessageLength <= 0) { maxLogMessageLength = 16_384; }` added at the start of `BindLog.format`, `BindLogTest` passes.
  - fact: With `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:59` changed to append an empty string in place of the value, `BindLogTest` passes.
- Reproducer:

  ```java
  @Test
  void zeroKeepsTheWholeTrace() throws SQLException {
    String value = repeat('x', 20_000);
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    params.setStringParameter(1, value, Oid.VARCHAR);

    assertEquals(
        " FE=> Bind(stmt=S_full,portal=null,$1=<('" + value + "')>,type=VARCHAR)",
        BindLog.format("S_full", null, params, true, 0));
  }
  ```

- Proposed solution: Use a value longer than 16384 characters and compare the whole trace.
- Retest: A `BindLog` test with limit `0` fails when `0` is treated as 16384, and fails when the parameter value is left out of the trace.

### F5 major: `appendQuotedStringPrefix` has no test for the rules it documents: escaping, the surrogate pair, the doubled quote, and the closing `...` (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:152-170` · Confidence: high

- Problem: `LogMessageUtilsTest` does not call the method, and `BindLogTest` reaches it only with plain ASCII letters and `standardConformingStrings=true`. One of the untested rules is already broken: a value with two quotes in a row is cut inside a doubled quote.
- Evidence:
  - fact: Not executed by the full test suite: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:119` (doubling a quote), `123-126` (`standardConformingStrings=false`), `148-149` (room for no more than the `...`), `155` (surrogate pair), `160-161` (doubled quote).
  - fact: With `ellipsis` set to an empty string, `BindLogTest` and `LogMessageUtilsTest` pass. `hugeSingleValueKeepsReadablePrefix` asserts `contains("...")`, which the final `...(truncated)` satisfies.
  - fact: `appendQuotedStringPrefix(sb, "ab''cd", null, true, 9)` on an empty `sb` gives `('ab'...`, with a single quote after `ab`.
- Reproducer:

  ```java
  @ParameterizedTest
  @CsvSource(quoteCharacter = '"', value = {
      // text, standardConformingStrings, limit, expected
      "ab'cd,        true,  8,  ('ab...",
      "ab'cd,        true,  9,  ('ab''...",
      "ab''cd,       true,  9,  ('ab''...",    // current: ('ab'...
      "ab\\cd,       true,  9,  ('ab\\c...",
      "ab\\cd,       false, 9,  ('ab\\\\...",
      "ab\uD83D\uDE00cd, true,  8,  ('ab...",
      "ab\uD83D\uDE00cd, true,  9,  ('ab\uD83D\uDE00..."})
  void aCutStringKeepsWholeCharactersAndEscapes(
      String text, boolean standardConformingStrings, int limit, String expected) {
    StringBuilder sb = new StringBuilder();
    LogMessageUtils.appendQuotedStringPrefix(sb, text, null, standardConformingStrings, limit);
    assertEquals(expected, sb.toString());
  }
  ```

- Proposed solution: Test the method directly in `LogMessageUtilsTest`, comparing the whole result with a literal for each rule. Where F33 replaces the method, test the same rules on the writer, whose cut text ends in `...(truncated)`.
- Retest: Tests of the code that cuts a string value fail when quote doubling, backslash doubling with `standardConformingStrings=false`, the handling of surrogate pairs, or the marker after a cut value is removed, and when `ab''cd` is cut after an odd number of quotes.

### F6 major: No test logs a bytea value that fits: every bytea could become `<N bytes>` and the tests would pass (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: The change sizes a bytea by its hex literal to choose between the literal and the size, but the tests cover only one 10000-byte array set through `setBytea`. A bytea set as a `ByteStreamWriter` or through `setBinaryParameter` is not covered on either side of the choice.
- Evidence:
  - fact: Mutation report, `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:77`: `if (estimated > remaining)` survives both a changed boundary and replacement with `true`. Lines 82-85, which print the literal, are not executed by any test.
  - fact: Not executed: `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:531` and `550` (`ByteStreamWriter`), and `544` (a `byte[]` bound as bytea).
  - fact: Three bytes `01 02 03` in an unnamed statement print ` FE=> Bind(stmt=null,portal=null,$1=<'\x010203'::bytea>,type=BYTEA)` at limit 16384 for all three ways to bind them.
- Reproducer:

  ```java
  @Test
  void aByteaThatFitsIsLoggedAsAHexLiteral() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    params.setBytea(1, new byte[]{1, 2, 3}, 0, 3);

    assertEquals(
        " FE=> Bind(stmt=null,portal=null,$1=<'\\x010203'::bytea>,type=BYTEA)",
        BindLog.format(null, null, params, true, 16_384));
    // passes today; no existing test fails if "<3 bytes>" is printed instead
  }
  // The same for setBytea(1, ByteStreamWriter.of(ByteBuffer.wrap(...))) and setBinaryParameter(..., Oid.BYTEA),
  // and a 10000-byte ByteStreamWriter that must give "<10000 bytes>".
  ```

- Proposed solution: Add the value that fits, the limits on each side of the point where the literal no longer fits (F36 corrects that point), and one case for each way to bind a bytea.
- Retest: Tests fail when a small bytea is logged as `<N bytes>`, and when the size of a large `ByteStreamWriter` or `byte[]` bytea is not taken into account.

### F22 minor: No test covers a string whose length is near the room left, where `BindLog` chooses between the whole literal and a cut prefix (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:89-113` · Confidence: high

- Problem: The tests use strings that are far too long or that follow other long strings, so the choice can be wrong in either direction without a failure. It is wrong today: a string that fits is marked as cut.
- Evidence:
  - fact: Mutation report: all 11 mutants on `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:94-95` survive, including the condition replaced with `true` and with `false`. Line 109 is not executed.
  - fact: A 100-character string whose full trace has 156 characters prints whole and closed at limit 253, and ends in `...>,type=VARCHAR)` at limit 200.
- Reproducer:

  ```java
  @Test
  void aStringThatFitsIsLoggedWhole() throws SQLException {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    params.setStringParameter(1, repeat('a', 100), Oid.VARCHAR);

    assertEquals(
        " FE=> Bind(stmt=null,portal=null,$1=<('" + repeat('a', 100) + "')>,type=VARCHAR)",
        BindLog.format(null, null, params, true, 200));
    // current: "...aaa...>,type=VARCHAR)" with no closing quote
  }
  ```

- Proposed solution: Add the limit at which the whole trace just fits, and the one below it.
- Retest: A test with a string whose whole trace fits the limit expects the closed literal, and one with the limit one below that length expects a truncated trace. The first also holds for a string with a quote in it.

### F24 minor: Three `BindLogTest` assertions join two conditions with `||`, so the stricter one is never checked (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:166-168` · Confidence: high

- Problem: A trace with the marker in the middle passes `endsWith(...) || contains(...)`, although the commit message promises that it always ends with `...(truncated)`.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:152-153` and `166-167` assert `endsWith(TRUNCATION_SUFFIX) || contains(TRUNCATION_SUFFIX)`; the second operand is true whenever the first is.
  - fact: `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:101` asserts `log.contains("42") || log.contains("int4")`, which does not require the value 42; it prints as `('42'::int4)`.
  - fact: Commit 925a438: "Always end with ...(truncated) when parameters are omitted".
- Proposed solution: Keep only `endsWith` on lines 152-153 and 166-167, and assert `contains("$2=<('42'::int4)>")` on line 101.
- Retest: The two truncation tests fail for a trace that contains `...(truncated)` but ends otherwise, and the bytea test fails when the second parameter's value is not 42.

## Class C3: Markers do not match what was left out of the trace

Root cause: `BindLog.format` predicts from lengths whether something will be cut, instead of taking the marker from the step that leaves text out; F34 names that step.

### F1 major: A string parameter longer than about half of the remaining room is logged whole but marked as cut (`...`, no closing quote) (correctness, naive-reader, reliability, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-99` · Confidence: high

- Problem: With the default limit this affects a first `varchar` value of about 8,170 to 16,300 characters, even one with nothing to escape. A reader of the trace concludes that data is missing, and cannot tell a complete value from a cut one.
- Evidence:
  - fact: At limit 16384, `varchar` values of 8200, 9000, and 16000 letters `a` give traces of 8256, 9056, and 16056 characters that hold the whole value and end with `aaa...>,type=VARCHAR)`. With limit 0 the traces are one character shorter and end with `aaa')>,type=VARCHAR)`. A value of 8100 characters gives the same trace with both limits.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:95`: `if (2L * estimated + 4 + castExtra > remaining) {` assumes that every character is escaped, and `appendQuotedStringPrefix` always appends `...` (`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:170`).
  - fact: Comparing only the raw length on line 95 is not enough. It makes the 8200-character value render as with limit 0, but `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:108-110` still marks a whole value as cut where only its cast does not fit: TIMETZ `09:00+00` at limits 62 to 68.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, repeat('a', 35), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, params, true, 100);
  // current:  ...,$1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...>,type=VARCHAR)
  // expected: ...,$1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')>,type=VARCHAR)
  assertEquals(BindLog.format("S_1", null, params, true, 0), log);
  ```

- Proposed solution: F34 fixes this: the marker follows from what was left out, not from a worst-case length. If F34 is deferred, this finding is deferred with it.
- Retest: With limit 16384, `varchar` values of 8200 and 16000 characters without quotes, and one of 9000 characters that contains a few single quotes, give the same trace as with limit 0. A value of 9000 single quotes, which does not fit once escaped, is still marked as cut within 16384 characters.

### F34 major: `BindLog` predicts from lengths whether a value or a trace is cut, so whole values are marked as cut and a shortened trace can look complete (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:122-131` · Confidence: high

- Problem: A reader cannot rely on the markers in either direction.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:95` marks a value as cut when twice its length does not fit, `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:108` when its cast does not fit, and `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:170` marks whatever it is given.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128` drops the closing `)` when it does not fit and adds no marker. A trace without parameters does the same: at limit 31 it is ` FE=> Bind(stmt=S_1,portal=null`.
  - fact: `appendBounded` returns whether the full value was appended, and none of its callers in `BindLog` and `QueryExecutorImpl` reads the result.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:41-50`: `truncate` adds `...(truncated)` exactly when the text is longer than the limit. `BindLog.format` keeps the missing `)` from it.
- Proposed solution: The step that enforces the limit should also decide the marker, since it alone knows whether it dropped a character: the writer of F33, or today's `truncate` if F33 is deferred. `BindLog.format` appends the value with its cast, the type, and the closing `)` without predicting whether they fit, and that step adds `...(truncated)` only when it leaves something out. The `omitted` flag, the worst-case estimate for strings, and the `...` after a value that is not cut can then go. A check that the raw string alone is longer than the room left may stay, so that a huge value is not copied whole; the size check stays for bytea. A form that shortens one value on purpose, `<N bytes>` or a limited prefix as in F14, keeps its own marker.
  
  TIMETZ `09:00+00` at limit 68 then gives ` FE=> Bind(stmt=S_1,portal=null,$1=<('09:00+00...(truncated)`: the cast and the type are left out, so the trace is marked.
  
  Places that take part in the decision today: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:43-53` with `122-125`, `58-61` with `117-119`, `69-72`, `77-80`, `90-96`, `108-110`, `128-131`; `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:41-46`, `74-84`, `137-170`; `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1834-1843`; `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:213-234`; `pgjdbc/src/main/java/org/postgresql/util/PGbytea.java:225-229`. `quoteAndCast` and `PGbytea.toPGLiteral` also serve callers other than the log and stay as they are. What `quoteAndCast` drops after a zero character is not visible to the step that enforces the limit; F37 covers it.
- Retest: At every limit from the length of the full trace upward, the result equals the full trace. At every smaller limit from 15, the trace ends in `...(truncated)`, or each value it shortens carries a marker of its own (`...` or `<N bytes>`) and everything else is present with the closing `)`. No whole value is followed by `...>`. Check it with a 35-character `varchar`, TIMETZ `09:00+00`, two integers, and no parameters.

### F13 minor: A Bind trace exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-130` · Confidence: high

- Evidence:
  - fact: Two int4 parameters whose full trace has 86 characters give `...$2=<('2'::i...(truncated)` at limit 84, `...$2=<('2'::int4)>,type=INT4` at limit 85, and the full trace at limit 86.
  - fact: `docs/content/documentation/use.md:530-531`: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(2, transferModeRegistry);
  params.setIntParameter(1, 1);
  params.setIntParameter(2, 2);
  String full = BindLog.format("S_1", null, params, true, 0);
  String log = BindLog.format("S_1", null, params, true, full.length() - 1);
  // current:  ends with ">,type=INT4"
  // expected: ends with "...(truncated)"
  assertTrue(log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX));
  ```

- Proposed solution: This is the part of F34 that concerns the closing `)`. It is complete on its own, because `truncate` then sees that the trace is too long.
- Suggestion:

  ```java
      sbuf.append(')');
  ```

- Retest: For limits one and two characters below the length of the full trace, the result ends with `...(truncated)`; at that length it equals the full trace. The same holds for a trace with no parameters.

### F35 minor: A short timestamp, time, date, or `float8` string is logged whole but marked as cut when only its cast does not fit (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:108-110` · Confidence: high

- Problem: The cast, such as `::time with time zone`, is dropped, and the whole value is followed by `...` instead of its closing quote. The trace can then end normally, without `...(truncated)`, so the reader takes a complete value for a cut one and does not learn that the cast is missing.
- Evidence:
  - fact: `BindLog.format` for one TIMETZ string `09:00+00` gives `$1=<('09:00+00...>,type=TIMETZ)` at limits 63 to 68. The full trace has 83 characters.
  - fact: The whole value followed by `...>` also appears for TIMESTAMPTZ `2026-12-31 09:00:00+00` at limits 78 to 96, DATE `2026-12-31` at 62 to 65, and FLOAT8 `12.5` at 58 to 61. At the default limit it takes a parameter near the end of the trace.
  - fact: Correcting the worst-case check at `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:95` does not remove it: with that check disabled, TIMETZ still fails at the same limits, and TIMESTAMPTZ at 78 to 87.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:170` appends `...` whether or not the source text was cut.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
  params.setStringParameter(1, "09:00+00", Oid.TIMETZ);
  String log = BindLog.format("S_1", null, params, true, 68);
  // current:  ...,$1=<('09:00+00...>,type=TIMETZ)
  // expected: ends with "...(truncated)", since the cast does not fit
  assertTrue(log.endsWith(LogMessageUtils.TRUNCATION_SUFFIX), log);
  ```

- Proposed solution: F34 fixes this: the trace is marked because the cast was left out, and the value gets no `...` of its own. If F34 is deferred, this finding is deferred with it.
- Retest: No limit from 58 to 110 gives a trace that contains the whole value followed by `...>`, for TIMETZ `09:00+00` and for TIMESTAMPTZ `2026-12-31 09:00:00+00`, and every trace shorter than the full one ends in `...(truncated)`.

## Findings without a class

### F3 major: No test checks that `maxLogMessageLength` reaches the Bind and Parse traces of a connection, and the Parse limit has no test at all (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1830-1843` · Confidence: high

- Problem: All new tests call `BindLog` and `LogMessageUtils` directly. If the property were not read, or `sendParse` stopped truncating, the suite would stay green while the traces grew without a limit again.
- Evidence:
  - fact: With `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270` changed to `this.maxLogMessageLength = 0;`, `BindLogTest`, `LogMessageUtilsTest`, and `PGPropertyTest` still pass.
  - fact: No test asserts the text or length of a `FE=> Parse` or `FE=> Bind` trace from a connection; the only assertions on protocol traces, in `BatchDeadlockTest`, match Describe, Execute, and Sync.
  - fact: Diff coverage of the full `:postgresql:test` run: `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1834` has 2 of 4 branches covered, and line 1835 (`break;`) is not executed.
  - fact: Against PostgreSQL 17 with a 40000-character SQL text and string value, the longest Parse and Bind traces have 200 characters for `maxLogMessageLength=200`, 16384 by default, and over 40000 for `0`. With line 270 changed as above, all three cases give over 40000.
- Reproducer:

  ```java
  // longestTrace opens a connection with the property set (or not, for null), attaches TestLogHandler
  // at FINEST, runs "SELECT ? /* <40000 x> */" with a 40000-character string,
  // and returns the length of the longest matching trace.
  @Test
  void parseTraceIsLimitedByTheConnectionProperty() throws Exception {
    assertEquals(200, longestTrace("200", "FE=> Parse"));
  }

  @Test
  void parseTraceIsLimitedByDefault() throws Exception {
    assertEquals(16_384, longestTrace(null, "FE=> Parse"));
  }
  // The same two cases for "FE=> Bind". All pass today; with maxLogMessageLength
  // not read from the property they fail with lengths over 40000.
  ```

- Proposed solution: Add a connection-level test that records the FINEST traces with the existing `TestLogHandler`, for a set limit, the default, and `0`, for both Parse and Bind.
- Retest: Tests open a connection with `maxLogMessageLength` set to a small value, unset, and `0`, and assert the length of the recorded Parse and Bind traces. They fail when the executor ignores the property and when `sendParse` does not truncate.

### F7 major: `use.md` says a trace over the limit ends with `...(truncated)`, but a trace whose bytea value is replaced with `<N bytes>` ends normally (correctness, comments, docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A user who searches the log for `...(truncated)` to find shortened traces misses these, and the page never mentions the `<N bytes>` form.
- Evidence:
  - fact: `docs/content/documentation/use.md:530-531`: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: `BindLog.format` with limit 16384, a 10000-byte bytea, and the int 42 returns ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`. The full trace is over 20,000 characters long.
- Suggestion:

  ```markdown
  property. Set to `0` to disable the limit (legacy unbounded behaviour). A `bytea` value that does not
  fit is logged as its size, for example `<10000 bytes>`. A trace that still exceeds the limit is cut
  and ends with `...(truncated)`.
  ```

- Retest: For a Bind with a 10000-byte bytea and an int at limit 16384, and for one with two such bytea values, the trace matches what the page says about how a shortened trace looks.

### F12 minor: `estimateLogSize` overflows `int` for a bytea of 1 GiB or more, so the largest ones pass the limit and are rendered in full (correctness, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520-532` · Confidence: high

- Problem: From a declared length of 2147483643 bytes the estimate wraps to a small positive number, and rendering the value can exhaust the heap, which the limit is there to prevent. From 1073741819 bytes up to that point the estimate is negative, and the trace says `...(unestimated)` although the byte count is known.
- Evidence:
  - fact: A `ByteStreamWriter` with `getLength()` of 2147483647 gives an estimate of 9, and `BindLog.format` with limit 16384 calls its `writeTo`. A length of 1073741824 gives -2147483637 and `$1=<...(unestimated)>,type=BYTEA`.
  - fact: With `-Xmx512m` against PostgreSQL 17, a writer that declares 2147483647 bytes and writes 3 fails with `java.lang.OutOfMemoryError: Java heap space` as the root cause when FINEST is on. With FINEST off the driver rejects it with "Bind message length 2,147,483,665 too long."
- Reproducer:

  ```java
  // writer.getLength() returns Integer.MAX_VALUE
  params.setBytea(1, writer);
  BindLog.format("S_1", null, params, true, 16_384);
  // current:  calls writer.writeTo and renders the value
  // expected: ...$1=<<2147483647 bytes>>,type=BYTEA)
  ```

- Proposed solution: Compute and return the estimate as a `long`, and compare it with the room left as a `long`.
- Retest: With limit 16384, writers that declare 2147483647 and 1073741824 bytes are logged as `<N bytes>`, and `writeTo` is not called for either.

### F14 minor: One oversized string uses up the whole trace and hides every later parameter, while an oversized bytea is replaced with its size and keeps them (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: The Bind trace of a row whose large text column is bound first shows none of the values after it, such as the id that identifies the row.
- Evidence:
  - fact: At limit 16384, a 20000-character `varchar` followed by the int 42 gives 16384 characters that end in `aaa...(truncated)`, with no `$2`.
  - fact: At the same limit, a 10000-byte bytea followed by the int 42 gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:145-152` cuts the string to all the room left in the trace.
- Proposed solution: Give an oversized string a prefix of limited length, closed with `...`, instead of all the remaining room. This choice of form stays with `BindLog`, like `<N bytes>`; F33 and F34 still decide the cut and the marker of the trace. The trace for the example then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<('aaaaaaaa...>,type=VARCHAR,$2=<('42'::int4)>,type=INT4)`, with as many `a` as the prefix allows. `use.md` then has to describe this form too, since such a trace does not end with `...(truncated)`.
- Retest: At limit 16384, a Bind of a 20000-character `varchar` followed by the int 42 contains `$2=<('42'::int4)>`; so does one of a 200000-character text followed by the same int.

### F15 minor: The documentation of `maxLogMessageLength` does not name `FE=> SimpleQuery(...)` among the traces without a limit, although `preferQueryMode=simple` logs every bind value there (correctness, change-reach, intent-scope)

`docs/content/documentation/logging.md:30-32` · Confidence: high

- Problem: In this mode statements produce the SimpleQuery trace instead of Bind and Parse, with the parameters written into the SQL text. A user who sets `maxLogMessageLength` still gets traces of any length, and the list of exceptions does not say so.
- Evidence:
  - fact: Against PostgreSQL 17 with `preferQueryMode=simple&maxLogMessageLength=256`, a 40000-character SQL text and a 40000-character string value give a SimpleQuery trace of 80045 characters.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2300`: `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql);`, where `nativeSql` comes from `query.toString(params, ...)`. The change does not touch this trace, which had no limit at the base either.
  - fact: `docs/content/documentation/logging.md:30-32` lists the other traces as server messages and `PgConnection.getObject` only; `docs/content/documentation/use.md:527-530` and the `PGProperty` comment and description repeat the list.
  - fact: Commit 632b5f1 states the problem as "Large or numerous bind parameters could build unbounded log strings at FINEST and exhaust heap"; commit 925a438 says the property "bounds Bind and Parse dumps only".
- Proposed solution: Name `FE=> SimpleQuery(...)` among the traces without a limit in `logging.md`, `use.md`, and `PGProperty`. Applying the limit to this trace, inside an `isLoggable(Level.FINEST)` check, also resolves it; the driver needs the SQL string itself to send the query, so that saves only the copies logging makes.
- Retest: With `preferQueryMode=simple`, `maxLogMessageLength=256`, and a 10000-character string parameter, the SimpleQuery trace has at most 256 characters, as it does for many small parameters; or `logging.md`, `use.md`, and `PGProperty` all say that this trace has no limit.

### F16 minor: The `estimateLogSize` Javadoc promises a lower bound on the rendered size, but the result can be larger than the rendered value (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: A caller that trusts the lower bound would replace values that fit. The `@return` also says "raw bytes for binary payloads", while the code returns the length of the hex literal.
- Evidence:
  - fact: For `setIntParameter(2, 42)` the method returns 19, and the rendered value `('42'::int4)` has 12 characters.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:522`: `return 2 * ((byte[]) value).length + 11;`
  - fact: For a `StreamWrapper` over an `InputStream`, the trace shows `?`, while the estimate is `2 * getLength() + 11`.
- Proposed solution: Describe what is returned: for a binary value the length of its bytea hex literal, whatever the parameter type; for a string its length before escaping. Drop "lower bound" and "raw bytes".
- Retest: Every claim in the comment holds for a binary int4, a bytea array, a bytea bound as a stream, and a string.

### F17 minor: The `BindLog.format` Javadoc does not say how a value that does not fit is shown (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:24-35` · Confidence: high

- Problem: A maintainer cannot tell from the comment that there are three outcomes: a bytea is replaced with its size and later parameters are still logged, a string is cut to a prefix, and parameters that no longer fit are left out.
- Evidence:
  - fact: The summary is "Builds a Bind dump string."; the only statement on the limit is "never longer than {@code maxLogMessageLength} when that limit is positive".
- Proposed solution: State the three outcomes in the method comment, with one short example such as `<10000 bytes>`.
- Retest: The comment lets a reader predict the trace for an oversized bytea, an oversized string, and parameters beyond the limit without opening the body.

### F18 minor: `appendQuotedStringPrefix` has a documented `type` parameter it never reads, an empty `if` with a wrong comment, and checks with no effect (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136-143` · Confidence: high

- Problem: `@param type` promises a `::cast` that never appears in the trace, and the comment in the empty `if` tells a maintainer that the always-added `...` is right.
- Evidence:
  - fact: Nothing in the body (`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:102-171`) reads `type`. `typeNameForCast` (`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:134-151`) is called only at lines 100 and 109, to pass it.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:141-142`: "this method is only used when the full literal does not fit, so always mark as cut". `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:95-101` also calls it where the literal fits, as for a 35-character value at limit 100.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:113-116` appends `'\u0000'` for `'\0'`, as the code below it does. Lines 131-134 repeat the check of lines 102-105 with no append to `sb` between them. `cut < 0` at line 166 cannot hold, because each decrement requires `cut >= 1`.
- Proposed solution: Remove the parameter with its `@param` line, `typeNameForCast`, the empty `if`, the `'\0'` branch, the second room check, and the `cut < 0` check. The output does not change.
- Retest: Every parameter of the method is read, no `if` block in it is empty, no code computes an argument that is not used, and the `BindLogTest` cases still pass.

### F19 minor: `appendQuotedStringPrefix` reimplements the escaping of `org.postgresql.core.Utils.escapeLiteral` (architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107-128` · Confidence: high

- Problem: The rules for quotes and backslashes under `standard_conforming_strings` now live in two places, and the copy already treats a zero character differently. The effect is limited to log text.
- Evidence:
  - fact: `Utils.escapeLiteral(StringBuilder, String, boolean)` has the same two branches: it doubles `'`, and also `\` when `standardConformingStrings` is false.
  - fact: `escapeLiteral` throws on `\0`, and `SimpleParameterList.quoteAndCast` ends the literal there: `ab\0cd` is logged as `('ab\0')` when printed whole, while the copy continues with `cd`.
- Proposed solution: Call `Utils.escapeLiteral` on the text between zero characters, or on each piece of it where F33 appends the value in pieces, and append a zero character itself as the copy does today. Ending the literal there, as `quoteAndCast` does, would hide the rest of the value (F37).
- Retest: The doubling of quotes and backslashes for a literal exists once in the main sources, and a cut value still shows the characters after a zero character.

### F20 minor: The change calls the limit a "cap" in comments, documentation, and a test name, where `AGENTS.md` asks for "limit" (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:14-15` · Confidence: high

- Evidence:
  - fact: `AGENTS.md` at the base: `| ceiling, cap | limit | As noun and as verb: limit a length, do not cap it. |`, and for `hard cap`: "say what the limit does". The list "binds identifiers as well as prose".
  - fact: Uses the change adds: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:14`; `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:13`, `62`, `97`; `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:3417`; `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:556`; `docs/content/documentation/logging.md:29`; `pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:22`, `68`, `71`, `72`, `84`, `85`, `123`, and the method `manyBindsAreCapped`.
- Proposed solution: Use "limit" throughout, and in the `BindLog` comment say what it does, for example "Formats FINEST `FE=> Bind(...)` log lines no longer than `maxLogMessageLength` characters".
- Retest: A search of the lines the change adds for `cap`, `caps`, and `capped` as words in any case, and for `Capped` in names, finds nothing.

### F21 minor: `CHANGELOG.md` does not say that Bind and Parse traces are now shortened to 16384 characters by default, or name `maxLogMessageLength` (change-description, compatibility)

no line · Confidence: high

- Problem: Someone who reads full bind values from the FINEST log loses them on upgrade without changing a setting, and the changelog is where they would look for the reason and for the way back.
- Evidence:
  - fact: The diff does not touch `CHANGELOG.md`, whose `[Unreleased]` section has entries for comparable changes, such as the 32 MiB limits.
  - fact: `pgjdbc/src/main/java/org/postgresql/PGProperty.java:474-476` sets the default to `16384`. At the base, `sendBind` and `sendParse` logged everything.
- Proposed solution: Add an `[Unreleased]` entry that names the property, its default, the `OutOfMemoryError` it addresses (issue #995), and `maxLogMessageLength=0` for full traces.
- Retest: The `[Unreleased]` section of `CHANGELOG.md` names `maxLogMessageLength`, its default, and the value that turns the limit off.

### F23 minor: An unset parameter, which the change promises to log as `?` and not as unknown, has no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:512-515` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:514` (`return 1;` for an unset value) is not executed by the full test suite; only SQL null has a test, `nullParameterStillRenders`.
  - fact: Commit 5ce8aaf: "Return fixed sizes for unset/SQL-null so -1 means unknown only".
- Reproducer:

  ```java
  @Test
  void anUnsetParameterIsLoggedAsAQuestionMark() {
    SimpleParameterList params = new SimpleParameterList(1, transferModeRegistry);
    String log = BindLog.format(null, null, params, true, 16_384);
    assertTrue(log.contains("$1=<?>"), log);  // passes today
  }
  ```

- Retest: A test formats a parameter list with an unset parameter and fails when `estimateLogSize` returns -1 for it.

### F25 minor: `appendBounded` has no test for a buffer that is full or has less room than `...(truncated)` (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:70-81` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:72` and `79-80` are not executed by the full test suite, and the mutant that replaces the condition on line 78 with `false` survives.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(sb, "value", 6));
  assertEquals("pre:..", sb.toString());

  // and, as a separate case, a full buffer stays as it is
  StringBuilder full = new StringBuilder("pre:");
  assertFalse(LogMessageUtils.appendBounded(full, "value", 4));
  assertEquals("pre:", full.toString());
  // both pass today
  ```

- Retest: Tests cover a full buffer and one with less room than `...(truncated)`, and fail when either check is removed from `appendBounded`, or from the code that replaces it.

### F26 minor: Checkstyle fails: `BindLogTest` imports `assertEquals` without using it, and `QueryExecutorImpl` imports `LogMessageUtils` out of order (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:8` · Confidence: high

- Problem: The CI job "Verify code style" runs `styleCheck`.
- Evidence:
  - fact: `./gradlew :postgresql:checkstyleTest` fails with `BindLogTest.java:8:15: Unused import - org.junit.jupiter.api.Assertions.assertEquals. [UnusedImports]`.
  - fact: `./gradlew :postgresql:checkstyleMain` fails with five `CustomImportOrder` errors for `QueryExecutorImpl.java:106-110`, the first `Wrong lexicographical order for 'org.postgresql.util.PSQLException' import. Should be before 'org.postgresql.util.internal.LogMessageUtils'.`
- Reproducer:

  ```bash
  ./gradlew :postgresql:checkstyleMain :postgresql:checkstyleTest --continue
  # current:  5 CustomImportOrder errors and 1 UnusedImports error
  # expected: BUILD SUCCESSFUL
  ```

- Proposed solution: Move the import at `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:105` after `org.postgresql.util.internal.IntSet`. In `BindLogTest`, use `assertEquals`: `smallBindIsNotTruncated` can compare the whole trace with a literal in place of its five partial checks. Otherwise remove the import.
- Retest: `./gradlew :postgresql:checkstyleMain :postgresql:checkstyleTest` reports no error.

### F27 minor: README's connection property table has no row for `maxLogMessageLength` (change-reach, docs-pages)

`README.md:114` (outside the diff) · Confidence: high

- Evidence:
  - fact: The table has rows for the neighboring logging properties `logServerErrorDetail` and `logUnclosedConnections`, and for recent ones such as `reWriteBatchedInsertsSize` and `requireAuth`. It already lacks `flushCacheOnDdl`, `connectExecutor`, and `loggerLevel`.
- Proposed solution: Add a row with type Integer, default 16384, and the meaning of `0`.
- Retest: `README.md` has a row for `maxLogMessageLength` whose type and default match `PGProperty`.

### F28 minor: Three `LogMessageUtilsTest` tests check several independent limits in one method, so the first failure hides the rest (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:40-46` · Confidence: high

- Evidence:
  - fact: `truncateDoesNotChangeShortMessages` (`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:18-21`) and `truncateUnlimitedWhenMaxNonPositive` (24-28) each make two calls, and `truncateVerySmallMaxLength` (40-46) three, with one plain `assertEquals` per call.
- Reproducer:

  ```java
  @ParameterizedTest
  @CsvSource({"1, .", "3, ...", "14, ...(truncated)"})
  void aLimitWithinTheSuffixLengthKeepsOnlyTheStartOfTheSuffix(int maxLength, String expected) {
    assertEquals(expected,
        LogMessageUtils.truncate("abcdefghijklmnopqrstuvwxyz0123456789", maxLength));
  }
  ```

- Proposed solution: Make each limit a row of a `@ParameterizedTest`.
- Retest: Each limit is reported as a case of its own, with the limit in its name, and one failing case does not stop the others.

### F30 nit: A negative `maxLogMessageLength` also turns the limit off, but the property's documentation gives only `0` that meaning (naive-reader, reliability)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:472` · Confidence: high

- Problem: A mistyped sign removes the protection against running out of memory with no error.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270`: `this.maxLogMessageLength = Math.max(0, PGProperty.MAX_LOG_MESSAGE_LENGTH.getInt(info));`. With `maxLogMessageLength=-1` a 40000-character value is logged whole.
  - fact: The enum comment, `docs/content/documentation/use.md:530`, and the `BaseDataSource` setter name only `0`.
- Proposed solution: Say "0 or a negative value" in the enum comment, `use.md`, and the setter's Javadoc, or reject a negative value when the connection opens.
- Retest: `maxLogMessageLength=-1` either fails the connection with a message that names the property, or `use.md` and the `PGProperty` Javadoc say that a negative value turns the limit off.

### F31 nit: The inline comment `(review: never build the full literal)` refers to a review discussion that the reader cannot see (comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107`: ``// Escape at most the first `remaining` source characters (review: never build the full literal).``
- Suggestion:

  ```java
      // Escape at most the first `remaining` source characters, so a huge value is never copied whole.
  ```

- Retest: The comment gives its reason without mentioning the review.

### F32 nit: A bytea bound as a stream is logged as `?` when it is small and as `<N bytes>` when it is large (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: The size is known in both cases, and `?` is also the text for a parameter that was not set.
- Evidence:
  - fact: At limit 16384, `setBytea(1, stream, 10)` gives `$1=<?>,type=BYTEA`, and `setBytea(1, stream, 10000)` gives `$1=<<10000 bytes>>,type=BYTEA`.
  - fact: With limit 0, as before the change, both give `?`: `PGbytea.toPGLiteral` does not read a stream for a log.
- Proposed solution: Use the size for a stream of any length. A 10-byte stream then gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<10 bytes>>,type=BYTEA)`.
- Retest: A 10-byte and a 10000-byte bytea stream at limit 16384 render in the same form.

## Held until the code is settled

### F29 minor: The branch keeps two review-fixup commits and a merge commit; squash them into the first commit (change-description)

no line · Confidence: high

- Problem: If the commits are kept at merge, the history holds intermediate states and messages that describe behavior the head no longer has.
- Evidence:
  - fact: The branch is 632b5f1, 5ce8aaf ("tighten Bind log cap for unknown sizes and review nits"), merge ea77f52, and 925a438 ("address Bind log cap review (literal size, prefix, package)").
  - fact: 5ce8aaf says "Label oversized placeholders as \"~N chars\" (not \"bytes\")"; 925a438 replaces that with `<N bytes>` and a string prefix.
  - fact: The last 40 first-parent commits on the target all have a single parent.
- Proposed solution: Leave one commit on top of the target whose message describes the final behavior and keeps `Fixes #995`.
- Retest: The branch has no review-fixup or merge commit, and its message describes only behavior present at the head.

## Older than this change

### F8 major, pre-existing: A bytea parameter that cannot be rendered for the Bind trace aborts the statement and makes the next query on the connection fail (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:82-83` · Confidence: high

- Problem: With FINEST enabled, `params.toString` throws a `PSQLException` out of `sendBind` after BEGIN and Parse are already queued. `execute` handles only `PGBindException` and `IOException` there, so no Sync is sent and the queued messages stay behind. The caller sees a logging error instead of the server's, and the next statement on the connection receives the wrong result.
- Evidence:
  - fact: `SimpleParameterList.toString` rethrows a failure to render a bytea as "Unable to convert bytea parameter at position {0} to literal".
  - fact: The reproducer, run against PostgreSQL 17, gives the same at `maxLogMessageLength` 16384 and 0. The query after the failed `select 40` works.
  - fact: A 3-byte `ByteStreamWriter` whose `writeTo` throws `IOException` also makes the next SELECT fail with "No results were returned by the query." when FINEST is on. With FINEST off, the statement fails with "An I/O error occurred while sending to the backend." and the connection closes.
  - fact: The base revision gives the same results for both parameters: `sendBind` made the same `params.toString` call inline.
- Reproducer:

  ```java
  // org.postgresql logger at FINEST
  con.setAutoCommit(false);
  PGobject bad = new PGobject();
  bad.setType("bytea");
  bad.setValue("\\xZZ");
  try (PreparedStatement ps = con.prepareStatement("select length(?::bytea)")) {
    ps.setObject(1, bad);
    ps.executeQuery();
  } catch (SQLException e) {
    // current:  Unable to convert bytea parameter at position 0 to literal
    // expected: ERROR: invalid hexadecimal digit: "Z" (as with FINEST off)
  }
  con.rollback();
  con.createStatement().executeQuery("select 40");
  // current:  PSQLException: No results were returned by the query.
  // expected: one row, 40
  ```

- Proposed solution: `BindLog.format` lets a rendering failure escape into the protocol code. Logging should never fail the Bind: where a value cannot be rendered, log a fixed text in its place and go on, for a limited and an unlimited trace alike (`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:59`, `82`, and `107`), so that the bind itself reports the bad value.
- Retest: With FINEST on, autocommit off, and `maxLogMessageLength` at its default and at 0: binding `PGobject(bytea, "\\xZZ")` reports the server's error, and after rollback `select 40` returns 40. A 3-byte `ByteStreamWriter` whose `writeTo` throws `IOException` makes the statement fail as it does with FINEST off.
- Disposition: follow_up
- Follow-up: not filed

### F37 nit, pre-existing: A string with a zero character is logged as complete although the text after that character is missing (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:216-227` (outside the diff) · Confidence: high

- Problem: The literal is closed right after the zero character. The server rejects such a value, and the trace that should help find it hides the rest of it.
- Evidence:
  - fact: For the VARCHAR `ab\0cdefgh`, `BindLog.format` gives `$1=<('ab\0')>,type=VARCHAR)` with limit 0 and with limit 16384. At limit 66 it gives all characters: `$1=<('ab\0cdefgh...>,type=VARCHAR)`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:218-227` ends the literal when `Utils.escapeLiteral` throws. `BindLog.format` reaches it through `params.toString` at `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:59` and `107`.
  - fact: The base gives the same text: `sendBind` appended `params.toString(...)`, which calls the same `quoteAndCast`.
- Proposed solution: Escape string values for the trace without stopping at a zero character, as `appendQuotedStringPrefix` does. Leave `quoteAndCast` as it is, because the simple query mode relies on it to make the server reject the value.
- Retest: With limits 0 and 16384, the trace of `ab\0cdefgh` contains `cdefgh` or is marked as cut. The same holds for a value that starts with a zero character.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue #995 could not be read, so whether it asks for more than the Bind and Parse traces (for example the simple query mode trace) is unchecked; if it does, the change does not fully fix it.
