# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

 · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (4 major, 20 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), reliability (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), tests (single, profile medium; not read: 0 of 706 lines (0%), scanned only: 0), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), formats (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), simplicity (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (coverage and mutation ran on :postgresql against the base; database tests could not run), family-sweep (D1 (what fits in the Bind line), root-cause finding F8); skipped: concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: How the Parse dump and the Bind trace behave on a live connection, including how the maxLogMessageLength property reaches them, was checked by reading the code only: there is no PostgreSQL server, so the tests that need one could not run

## Class C1: The Bind line is rendered and cut apart from the value renderer

Root cause: BindLog and LogMessageUtils quote, size, and cut parameter values themselves and infer the marker afterwards, instead of one bounded rendering by SimpleParameterList that records what was cut (F8).

### F1 major: A string parameter longer than about half the remaining room is logged as truncated even when its whole literal fits within maxLogMessageLength. (correctness, naive-reader, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-104` · Confidence: high

- Problem: The log shows `...` without the closing quote for a value that was not cut, so a reader concludes that the trace is incomplete. With the default 16384, one VARCHAR of 9000 characters and nothing to escape is enough, and the line is one character longer than the unlimited one.
- Evidence:
  - fact: `BindLog.java:95`: `if (2L * estimated + 4 + castExtra > remaining) {` assumes that every character needs escaping.
  - fact: Run of `BindLog.format`: one VARCHAR of 60 `a`, limit 150, gives `$1=<('aaa...aaa...>,type=VARCHAR)`; the unlimited line is 113 characters and ends `aaa')>,type=VARCHAR)`.
  - fact: Run: one VARCHAR of 9000 `a`, limit 16384: the unlimited line is 9053 characters, the limited one 9054 and ends `aaa...>,type=VARCHAR)`.
  - fact: Run with the suggestion applied: both inputs render as with limit 0, and `BindLogTest` passes. The check at `BindLog.java:108` still replaces a rendered literal that is too long.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setStringParameter(1, sixtyAs, Oid.VARCHAR);
  BindLog.format("S", null, p, true, 150);
  // current:  ...$1=<('aaaa...aaaa...>,type=VARCHAR)
  // expected: ...$1=<('aaaa...aaaa')>,type=VARCHAR)
  ```

- Suggestion:

  ```java
          if (estimated > remaining) {
            LogMessageUtils.appendQuotedStringPrefix(sbuf, stringValue, typeNameForCast(oid),
                standardConformingStrings, maxLogMessageLength);
            sbuf.append(">,type=").append(Oid.toString(oid));
            continue;
          }
  ```

- Retest: For a VARCHAR whose unlimited Bind line fits the limit, the limited line equals it: 30 characters at limit 100, 9000 characters at limit 16384, and the same with a value that holds a few quotes.

### F8 major: BindLog quotes, sizes, and cuts values apart from the renderer, `SimpleParameterList.toString`, and infers the cut marker afterwards, so lines that fit are shortened and cut lines can lack `...(truncated)`. (architecture, correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:121-131` · Confidence: high

- Problem: Each branch guesses from an estimate or cuts on its own, and the end of the method infers from the line length and the `omitted` flag whether anything was lost, so a replaced or shortened value is not recorded. A new parameter type or cast also has to be added in several places.
- Evidence:
  - fact: `appendQuotedStringPrefix` repeats the escaping of `Utils.escapeLiteral` and the wrapping of `SimpleParameterList.quoteAndCast`; `BindLog.typeNameForCast` is a second type switch.
  - fact: Run: a 30-character VARCHAR at limit 100 renders `('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...>` where `toString` renders `('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')`, and a value of eight quotes can be cut inside a doubled pair.
  - fact: Wrong results come from `BindLog.java:47-55`, `:68-72`, `:77-80`, `:89-105`, `:107-110`, and `:128-131`, from `LogMessageUtils.java:48` and `:158-161`, and from `SimpleParameterList.java:522-531`.
  - fact: Run: a VARCHAR of 60 `a` at limit 150 is shortened although the line fits; a text-mode double `1.5` at limit 59 gives `$1=<('1.5...>,type=FLOAT8)` with no marker.
- Proposed solution: Let one mechanism decide what fits and whether the line was cut. `SimpleParameterList` renders a value up to a limit, through the same escaping and type switch as `toString`, and reports whether it cut. `BindLog` records every value it shortens or leaves out, and one finishing step adds `...(truncated)` when something was recorded or the line is over the limit, cutting only between code points and escaped pairs and dropping a trailing `,$i=<`. A line that fits is then the unlimited line. A stream is rendered as `?`, as `toString` does; an oversized byte array or writer may keep its documented `<N bytes>` form, with the size computed without `int` overflow; a value of a type that cannot be rendered up to a limit keeps a placeholder and counts as cut.
  
  Sites that change: `BindLog.format` (`BindLog.java:47-55` prefix room, `:68-72` unknown size, `:77-80` bytea placeholder, `:89-105` string prefix, `:107-110` long literal, `:128-131` end of line), `truncate` (`LogMessageUtils.java:37-51`), `appendQuotedStringPrefix` (`LogMessageUtils.java:99-170`), and `estimateLogSize` (`SimpleParameterList.java:510-535`).
  
  Sites that are right today and have to stay consistent with it: `BindLog.java:43-46`, `:57-61`, `:82-85`, `:111-113`, `:121-126`, `typeNameForCast` (`BindLog.java:134-151`), `appendBounded` (`LogMessageUtils.java:65-85`), `byteaPayloadBytes`, `stringValueForLog`, and `toString` (`SimpleParameterList.java:541-565`, `:246-410`), and the limit passed in at `QueryExecutorImpl.java:270` and `:1886-1888`.
- Retest: For every limit from 1 to the full length plus 1, over VARCHAR (ASCII, quotes, surrogate pairs), text-mode FLOAT8, byte[] bytea, and stream bytea parameters: at a limit of at least the full length the line equals the unlimited line; below it the line ends with `...(truncated)` or says in a documented form which value was replaced, holds no half surrogate pair, and ends no value inside an escaped pair.

### F5 minor: A Bind line that reaches the limit just before its closing `)` loses the `)` and carries no truncation marker. (correctness, comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-131` · Confidence: high

- Problem: The line is cut silently, although `use.md` says that a trace over the limit ends with `...(truncated)`. It happens to a full line one character over the limit, and also to a longer one whose values were shortened or replaced.
- Evidence:
  - fact: `BindLog.java:128-131`: `if (sbuf.length() < maxLogMessageLength) { sbuf.append(')'); } return LogMessageUtils.truncate(sbuf, maxLogMessageLength);`.
  - fact: Run: one VARCHAR `x`, full line 54 characters; with limit 53 the result ends `type=VARCHAR`, with no `)` and no marker. With the suggestion applied it ends `...(truncated)`.
  - fact: Run: a text-mode FLOAT8 `1.5`, full line 76 characters, at limit 58 gives ` FE=> Bind(stmt=null,portal=null,$1=<('1.5...>,type=FLOAT8`, with no `)` and no marker.
- Reproducer:

  ```java
  p.setStringParameter(1, "x", Oid.VARCHAR);
  String full = BindLog.format("S", null, p, true, 0);
  BindLog.format("S", null, p, true, full.length() - 1);
  // current:  ...,type=VARCHAR
  // expected: a line that ends with ...(truncated)
  ```

- Suggestion:

  ```java
      sbuf.append(')');
      return LogMessageUtils.truncate(sbuf, maxLogMessageLength);
  ```

- Retest: At limit = full length - 1 the line ends with `...(truncated)`, and at limit = full length it equals the unlimited line, with one and with two parameters; a text-mode double `1.5` at limit 58 ends with `...(truncated)`.

### F6 minor: A cut Bind line can still end in `,$i=<...(truncated)`: the dangling-prefix check does not change the output, and the test named for it passes without it (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:48-55` · Confidence: high

- Problem: Commit 5ce8aaf added the check to avoid such fragments. `truncate()` afterwards takes back 14 characters for the suffix and can cut right after a prefix that the check let through.
- Evidence:
  - fact: Run: parameters VARCHAR `bb`, int4 5, VARCHAR `cc`: at limits 51, 76, and 103 the line ends `$1=<...(truncated)`, `$2=<...(truncated)`, and `$3=<...(truncated)`.
  - fact: With `if (remainingForPrefix <= prefix.length())` replaced by `if (false)`, the lines for every limit from 1 to 199 are identical, and all the new tests pass, `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` included.
  - fact: `BindLogTest.java:152-154` and `:166-168` assert `log.endsWith(SUFFIX) || log.contains(SUFFIX)`, which is `contains`.
- Reproducer:

  ```java
  p.setStringParameter(1, "bb", Oid.VARCHAR);
  BindLog.format(null, null, p, true, 51);
  // current:   FE=> Bind(stmt=null,portal=null,$1=<...(truncated)
  // expected: no ",$1=<" directly before the suffix
  ```

- Proposed solution: Fixed by the bounded rendering of F8, whose finishing step drops a trailing `,$i=<`. If F8 is deferred, this is deferred with it, or the change removes the check and the test's claim.
- Retest: For parameters `bb`, 5, `cc`, no line at limits 51, 76, or 103 ends in `=<...(truncated)` and a line that fits is logged unchanged; or neither the check nor a test claims that it does.

### F7 minor: `appendQuotedStringPrefix` can cut inside a doubled quote when the value has consecutive quotes, which its Javadoc says it never does (correctness, comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:157-162` · Confidence: high

- Problem: The check sees `''` across the cut even when the two characters belong to different pairs, and then moves the cut into the first pair.
- Evidence:
  - fact: `LogMessageUtils.java:90-91`: "without ending inside a surrogate pair or a doubled quote"; lines 158-161 decrement `cut` whenever the characters on both sides of it are quotes.
  - fact: Run: a value of eight quotes with `maxLength` 7, 9, or 11 gives an odd number of quotes after the opening one; `"ab''''''''"` with 9 gives `('ab'...`.
  - fact: Run with standard_conforming_strings off: a value of backslashes is also cut after an odd number of them.
  - fact: The logged line is cut again by `LogMessageUtils.truncate` (`LogMessageUtils.java:48`), so a guard inside `appendQuotedStringPrefix` does not protect it. Run: `a` followed by 100 quotes, limit 61, gives ` FE=> Bind(stmt=null,portal=null,$1=<('a'''''''...(truncated)`, seven quotes after `a`.
- Reproducer:

  ```java
  StringBuilder sb = new StringBuilder();
  LogMessageUtils.appendQuotedStringPrefix(sb, "ab''''''''", null, true, 9);
  // current:  ('ab'...
  // expected: ('ab''... or ('ab...
  ```

- Proposed solution: Fixed by the bounded rendering of F8, which cuts between source characters, also in its final cut. If F8 is deferred, this is deferred with it, or the Javadoc drops the promise.
- Retest: For values with runs of quotes, and of backslashes with standard_conforming_strings off, every limit gives a prefix, and a logged Bind line, that ends between two source characters, or the Javadoc no longer promises it.

### F11 minor: `appendQuotedStringPrefix` never reads its `type` argument, although its Javadoc documents a `::cast` for it (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:99-101` · Confidence: high

- Problem: A caller that passes a type expects a cast in the output that never comes, and `BindLog` carries a type switch only to supply it.
- Evidence:
  - fact: `LogMessageUtils.java:95`: "@param type SQL type name for {@code ::cast}, or {@code null}"; no statement in lines 102-171 reads `type`. `BindLog.typeNameForCast` (lines 134-151) has no other use.
  - fact: `LogMessageUtils.java:138-143` is an `if` whose body holds only comments; at line 166 `cut < 0` cannot be true, since `cutBudget` is positive and the second decrement requires `cut >= 1`.
- Proposed solution: Remove the parameter, its `@param` line, `typeNameForCast` and the arguments that call it, the empty `if` with its comments, and the `cut < 0` check.
- Retest: Every documented parameter of `appendQuotedStringPrefix` affects its output, and the method has no empty `if`.

### F28 minor: A string value whose cast is longer than its type name, such as a text-mode `setDouble`, can be shortened to `('1.5...>,type=FLOAT8)` in a line that ends with `)` and has no `...(truncated)`. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:107-113` · Confidence: high

- Problem: It happens when the line is over the limit by the cast only: the whole value is shown, followed by `...`, so it reads as cut, and a search for `...(truncated)` misses the line.
- Evidence:
  - fact: Run: `setLiteralParameter(1, "1.5", Oid.FLOAT8)` (what `setDouble` binds in text mode, `PgPreparedStatement.java:374`): full line 76 characters; at limits 59, 60, and 61 the result is ` FE=> Bind(stmt=null,portal=null,$1=<('1.5...>,type=FLOAT8)`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:92-93` sizes the cast from `Oid.toString(oid)` (`FLOAT8`), but `SimpleParameterList.toString` writes `::double precision`, so `pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:108` takes the prefix path and nothing records that the line was cut.
  - inference: The same holds for `timestamp with time zone` and `time with time zone` casts on String values.
- Reproducer:

  ```java
  p.setLiteralParameter(1, "1.5", Oid.FLOAT8);
  BindLog.format(null, null, p, true, 60);
  // current:  ... $1=<('1.5...>,type=FLOAT8)
  // expected: a line that ends with ...(truncated)
  ```

- Proposed solution: Fixed by the bounded rendering of F8, which records the shortened value so that the line is marked. If F8 is deferred, this is deferred with it, or the change stops shortening a literal in the branch at lines 107-110 and leaves it to the final cut.
- Retest: For the FLOAT8 literal `1.5`, at every limit below 76 the line ends with `...(truncated)`; the same for a TIMESTAMPTZ string value near its full line length.

### F29 minor: The final cut in `truncate` can split a surrogate pair, leaving half a character before `...(truncated)`. (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:47-50` · Confidence: high

- Problem: `appendQuotedStringPrefix` avoids this, but `BindLog` then appends the type and `truncate` cuts 14 characters back from the limit without that check, so a non-BMP character is logged as a replacement character. `appendBounded` cuts the Parse line's SQL the same way.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:48`: `sb.append(message, 0, maxLength - TRUNCATION_SUFFIX.length());`.
  - fact: Run: a VARCHAR of 100 U+1F600 at limit 100 gives a line that ends `\ud83d\ude00\ud83d...(truncated)`.
  - inference: `pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:82` has no surrogate check either.
- Reproducer:

  ```java
  p.setStringParameter(1, emoji100 /* U+1F600 x 100 */, Oid.VARCHAR);
  BindLog.format(null, null, p, true, 100);
  // current:  ...\ud83d...(truncated)
  // expected: no unpaired surrogate
  ```

- Proposed solution: The final cut and `appendBounded` step back one character when the cut would fall between the two halves of a pair.
- Retest: For that value, no limit from 60 to 140 gives a line with an unpaired surrogate; the same for a Parse line whose SQL holds non-BMP characters.

### F30 nit: A stream-backed bytea that the unlimited line renders as `?` is logged as `<N bytes>` once 2N+11 exceeds the room, although the whole line fits. (result-fidelity)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:77-81` · Confidence: high

- Problem: The same kind of parameter reads `<?>` or `<<N bytes>>` depending on its size and the limit, and `<N bytes>` suggests that the limit removed a value the unlimited line would have shown.
- Evidence:
  - fact: `PGbytea.toPGLiteral` returns `?` for a `StreamWrapper` without a byte array, since `BindLog` renders with an idempotent context; `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:528` estimates it as `2 * length + 11`.
  - fact: Run: `setBytea(1, new ByteArrayInputStream(new byte[100]), 100)`, limit 150: the unlimited line is 51 characters with `$1=<?>`; the limited one is 61 with `$1=<<100 bytes>>`.
- Reproducer:

  ```java
  p.setBytea(1, new ByteArrayInputStream(new byte[100]), 100);
  BindLog.format(null, null, p, true, 150);
  // current:  ...$1=<<100 bytes>>,type=BYTEA)
  // expected: ...$1=<?>,type=BYTEA)  (the unlimited line, 51 characters)
  ```

- Proposed solution: Fixed by the bounded rendering of F8, which writes for a stream what `toString` writes. If F8 is deferred, this is deferred with it, or the change stops replacing stream values with `<N bytes>`.
- Retest: A stream bytea of 100 bytes at limit 150, and one of 10000 bytes at limit 16384, give the unlimited line.

### F31 nit: `estimateLogSize` overflows `int` for a binary value of about 1 GiB or more: the line says `...(unestimated)` instead of the byte count, and near 2 GiB the value is rendered in full. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:521-532` · Confidence: high

- Problem: Such a value is too large to send, so this is the line logged just before the failure. Near 2^31 bytes the wrapped estimate is small and the limit does not stop the hex rendering.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:522`, `:528`, `:531` compute `2 * length + 11` in `int`.
  - fact: Run: a `ByteStreamWriter` with `getLength()` 1<<30 gives estimate -2147483637 and `$1=<...(unestimated)>,type=BYTEA)`; with `Integer.MAX_VALUE - 2` the estimate is 5 and `format` calls `toString`, which throws `PSQLException`.
- Reproducer:

  ```java
  p.setBytea(1, writerWithLength(1 << 30));
  BindLog.format(null, null, p, true, 16384);
  // current:  ...$1=<...(unestimated)>,type=BYTEA)
  // expected: ...$1=<<1073741824 bytes>>,type=BYTEA)
  ```

- Proposed solution: Compute the size as a `long` (and return it as one, or saturate at `Integer.MAX_VALUE`).
- Retest: Writers of length 1<<30 and Integer.MAX_VALUE - 2 (which write nothing) both give `<N bytes>` at limit 16384, without throwing.

## Findings without a class

### F2 major: No test fails if the driver builds a whole string parameter or a whole Bind line first and truncates it afterwards, which is the memory failure this change fixes (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:76-88` · Confidence: high

- Problem: Every string and many-parameter test asserts only on the returned text, which the final `truncate()` guarantees whatever was allocated before it, so the protection the change adds can regress unnoticed.
- Evidence:
  - fact: Commit 632b5f1: "skip materializing values that already exceed the remaining budget".
  - fact: With both `appendQuotedStringPrefix` branches of `BindLog.format` disabled, so that every string is rendered in full, `BindLogTest` and `LogMessageUtilsTest` pass.
  - fact: With the omission checks at `BindLog.java:43` and `:51` disabled, so that every parameter is visited, they pass too.
  - fact: With `format` rewritten to build the unlimited line and truncate it, only the bytea and unknown-type tests fail.
- Proposed solution: Make rendering observable to a test, for example with a `SimpleParameterList` subclass that counts the calls of `toString(index, ...)`.
- Retest: A test fails when `BindLog.format` calls the full rendering of a 200,000-character string under maxLogMessageLength=256, and also when it renders parameter 500 of 500 under maxLogMessageLength=512.

### F3 major: The Parse dump limit and the connection-to-BindLog wiring have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1831-1843` · Confidence: high

- Problem: The change claims that FINEST Bind and Parse dumps are limited by maxLogMessageLength. Reverting sendParse, sendBind, or the constructor assignment to the old behavior would leave every test green, with or without a server.
- Evidence:
  - fact: `grep -rn 'maxLogMessageLength\|MAX_LOG_MESSAGE' pgjdbc/src/test` finds only direct calls to `BindLog.format`; nothing sets the connection property or reads a Parse dump.
  - fact: Diff coverage: QueryExecutorImpl.java 1/7 changed lines executed, 0/4 branches (no server here). PIT: all six mutants at line 1834 are reached by no test.
- Reproducer:

  ```java
  // Connection opened with maxLogMessageLength=100, a handler recording FINEST records of QueryExecutorImpl.
  // Execute a 10,000-character SELECT with a 10,000-character parameter.
  // Expected: the Parse and Bind records are at most 100 characters.
  // Current: no test checks either.
  ```

- Proposed solution: Cover the Parse line (long native SQL, many OIDs, limit 0) through a formatter that runs without a server, as BindLog does, or through a server test that records the FINEST records; add one test that sets maxLogMessageLength on a connection and checks the emitted Bind and Parse records.
- Retest: A test fails when line 1831 is reverted to `sbuf.append(nativeSql)` or when QueryExecutorImpl ignores the connection property.

### F4 minor, pre-existing: With `preferQueryMode=simple`, parameter values are still logged without a limit in `FE=> SimpleQuery(query=...)` (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2300` (outside the diff) · Confidence: high

- Problem: In simple query mode the parameters are inlined into the SQL text, which is logged whole, so large or numerous bind values still give an unlimited log record, and formatting it can copy the string again.
- Evidence:
  - fact: `QueryExecutorImpl.java:2296-2300` builds `nativeSql` with `query.toString(params, ...)` and calls `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql);`. The merge base has the same call.
  - fact: Commit 925a4385 says "Document that maxLogMessageLength bounds Bind and Parse dumps only"; `docs/content/documentation/logging.md:29-32` lists the unlimited traces without SimpleQuery.
  - inference: The SQL string is already in memory to be sent, so the added heap cost is the copy made for logging.
- Reproducer:

  ```java
  // preferQueryMode=simple, maxLogMessageLength=100, logger level FINEST
  ps = con.prepareStatement("SELECT ?");
  ps.setString(1, oneMillionChars);
  ps.executeQuery();
  // current:  a record that holds all 1000000 characters
  // expected: a record of at most 100 characters
  ```

- Proposed solution: Limit the `SimpleQuery` record as the Parse record is limited, without first building the full line, leave the SQL sent to the server whole, and name SimpleQuery beside Bind and Parse in the property's documentation. At limit 100 the record for `SELECT ?` with a long string reads:
  
  ` FE=> SimpleQuery(query="SELECT ('xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx...(truncated)`
- Retest: With preferQueryMode=simple and a limit of 100, every `FE=> SimpleQuery` record is at most 100 characters and marked as truncated, both for one 100000-character parameter and for a statement with 10000 short parameters; the server receives the whole SQL.
- Disposition: extend_scope
- Follow-up: not filed

### F9 minor: One oversized string parameter drops every later parameter from the Bind trace, while an oversized bytea keeps them (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: The line ends inside that value, so its type and all later `$n` are lost, and a reader who debugs `$2` sees nothing of it.
- Evidence:
  - fact: Run: a 20000-character VARCHAR then an int4, limit 16384: the line is 16384 characters and ends `aaa...(truncated)`, with no `type=` and no `$2`.
  - fact: Run: a 10000-byte bytea then an int4 keeps `$2`, and `BindLogTest.oversizedByteaUsesBytesPlaceholderAndKeepsLaterParam` asserts it.
- Proposed solution: Give a string prefix less than the whole remaining room, so that the type and later parameters still fit. The line for that input then reads, with the run of `a` shortened here:
  
  ` FE=> Bind(stmt=S_1,portal=null,$1=<('aaaaaaaa...>,type=VARCHAR,$2=<('42'::int4)>,type=INT4)`
  
  Such a line does not end with `...(truncated)`, so the property documentation has to describe this form too.
- Retest: A line with an oversized string followed by an int4 shows the string's type and `$2`, within the limit.

### F10 minor: `use.md` says a trace over the limit ends with `...(truncated)`, but a Bind line whose bytea value was replaced by `<N bytes>` ends with `)` (correctness, comments, docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A reader who searches the log for `...(truncated)` to find shortened dumps misses these, and the documentation does not say what `<N bytes>` stands for.
- Evidence:
  - fact: `docs/content/documentation/use.md:530-531`: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
  - fact: Run: a 10000-byte `setBytea` value and an int4, limit 200, give ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`.
  - fact: Commit 925a4385 states that the form is intended ("show oversized values as <N bytes>"), so the documentation is what departs.
  - fact: Run: a shortened string value can also sit in a line that ends with `)`: a text-mode double `1.5` at limit 59 gives `$1=<('1.5...>,type=FLOAT8)`.
- Proposed solution: Describe the replacement of an oversized bytea value by `<N bytes>`, and say that `...(truncated)` ends a line only when the line itself was cut or parameters were left out.
- Retest: The documentation of maxLogMessageLength describes the line that one oversized bytea parameter produces.

### F12 minor: estimateLogSize's Javadoc says it returns a lower bound on the rendered size, but binary parameters are over-estimated (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: A maintainer who relies on the bound (a value does not fit if the estimate does not) would replace values that fit.
- Evidence:
  - fact: `SimpleParameterList.java:502` "return a non-negative lower bound on rendered log size", `:507-508` "raw bytes for binary payloads"; line 522 returns `2 * length + 11` for `byte[]`.
  - fact: Run: after `setIntParameter(1, 1)`, `estimateLogSize(1)` is 19 and the rendered `('1'::int4)` is 11 characters.
- Proposed solution: Say that the byte[], StreamWrapper, and ByteStreamWriter results are the size of a hex bytea literal, valid only for bytea parameters, and that only String lengths are a lower bound.
- Retest: The documented guarantee holds for a binary int4 parameter.

### F13 minor: A negative `maxLogMessageLength` silently turns the length limit off, although only `0` is documented as unlimited (formats, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270` · Confidence: high

- Problem: A mistyped value such as `-16384` is accepted and removes the protection against unlimited Bind and Parse dumps without any signal.
- Evidence:
  - fact: `QueryExecutorImpl.java:270`: `this.maxLogMessageLength = Math.max(0, PGProperty.MAX_LOG_MESSAGE_LENGTH.getInt(info));`
  - fact: `PGProperty.java:472` and `use.md:530` document only `0` as disabling the limit.
- Reproducer:

  ```java
  props.setProperty("maxLogMessageLength", "-16384");
  // current: the connection opens and FINEST Bind/Parse dumps are unlimited
  // expected: the value is rejected, or the default 16384 applies, or the docs say negative means unlimited
  ```

- Proposed solution: Keep the default limit for a negative value, or document that a negative value also disables the limit.
- Retest: With maxLogMessageLength=-1 the connection is rejected, or a Bind record for a 1000000-character string is at most 16384 characters, or the public documentation states that negative values mean unlimited.

### F14 minor: The name `maxLogMessageLength` promises a limit on every log message, but it limits only the FINEST Bind and Parse dumps (formats)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:475-477` · Confidence: high

- Problem: A user who sets it to protect the heap or the log volume will expect the other lines, some of which carry query text and values, to be limited too. A connection property name cannot be changed after release without deprecation.
- Evidence:
  - fact: `PGProperty.java:469-471`: "Does not bound other driver log lines such as server {@code ErrorMessage}/{@code NoticeResponse}/{@code AsyncNotify}/{@code ParameterStatus} traces".
  - fact: `sendSimpleQuery` logs `FE=> SimpleQuery(query=...)` without using the value.
- Proposed solution: Before release, either give the property a name that says which lines it limits, or make it apply to the other driver lines that carry query text or values.
- Retest: Either the property name says which dumps it limits, or every driver log line that carries query text or parameter values honors it.

### F15 minor: `CHANGELOG.md` has no entry, although FINEST Parse and Bind traces are now truncated at 16384 characters by default (change-description, compatibility)

no line · Confidence: high

- Problem: Someone who upgrades finds SQL and parameter values cut without having set anything, and no release note says how to restore them.
- Evidence:
  - fact: `PGProperty.java:476` sets the default `"16384"`; at the merge base the dumps were unlimited.
  - fact: The diff does not touch `CHANGELOG.md`, whose `[Unreleased]` section records fixes and behavior changes.
- Proposed solution: Add an `[Unreleased]` entry that names `maxLogMessageLength`, its default, and `0` to restore full dumps.
- Retest: CHANGELOG.md [Unreleased] names maxLogMessageLength, its default, and how to get full dumps.

### F16 minor: The connection property table in `README.md` has no `maxLogMessageLength` row (change-reach, docs-pages)

`README.md:116` (outside the diff) · Confidence: high

- Problem: Users who look up connection properties there do not learn that Bind and Parse dumps are now limited by default, or how to turn that off.
- Evidence:
  - fact: `README.md` lists the connection properties, such as `logServerErrorDetail` (line 114) and `logUnclosedConnections` (line 116); it has no `maxLogMessageLength`.
- Proposed solution: Give the row the default 16384 and say that `0` means unlimited.
- Retest: The connection property table in `README.md` has a `maxLogMessageLength` row with its default.

### F17 minor: The change writes `cap` for a limit in docs, comments, and test names, which `AGENTS.md` asks to write as `limit` (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:14` · Confidence: high

- Evidence:
  - fact: `AGENTS.md` word table: "ceiling, cap | limit | As noun and as verb: limit a length, do not cap it."; "hard cap, soft cap | say what the limit does".
  - fact: Uses: `BindLog.java:14` ("hard length cap"); `LogMessageUtils.java:13,62,97`; `SimpleParameterList.java:556`; `QueryExecutorImpl.java:3417`; `docs/content/documentation/logging.md:29`; `BindLogTest.java` (class comment, `manyBindsAreCapped`, assertion messages).
  - fact: The commit subjects of 632b5f1, 5ce8aaf, and 925a438 use it too.
- Proposed solution: Say what the limit does at `BindLog.java:14`, write `limit` elsewhere (for example `manyBindsAreTruncatedAtTheLimit`), and do the same in the commit message that reaches the main branch.
- Retest: The added lines and the final commit message use no `cap` or `capped` for a limit.

### F19 minor: No test covers the 16384 default or that the DataSource setter stores maxLogMessageLength (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1857-1868` · Confidence: high

- Problem: The default could become 0 (unlimited, the reported OOM) or the setter could do nothing, and the tests stay green.
- Evidence:
  - fact: With the default in `PGProperty` changed from "16384" to "0", `BindLogTest`, `LogMessageUtilsTest`, and `PGPropertyTest` pass.
  - fact: PIT: "removed call to org/postgresql/PGProperty::set" at `BaseDataSource.java:1867` and "replaced int return with 0" at line 1858 survived.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  assertEquals(16384, ds.getMaxLogMessageLength()); // no such assertion today
  ds.setMaxLogMessageLength(100);
  assertEquals(100, ds.getMaxLogMessageLength());
  ```

- Retest: A test fails when the default changes from 16384 and when setMaxLogMessageLength is emptied.

### F20 minor: The quoting, escaping, and cut rules of the string prefix have no test (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:152-162` · Confidence: high

- Problem: standard_conforming_strings=off, quote doubling, NUL, both cut adjustments, and the cast names other than varchar can break with the suite green.
- Evidence:
  - fact: Deleting `LogMessageUtils.java:153-162` passes all the new tests; so does replacing `if (standardConformingStrings)` with `if (true)`.
  - fact: Diff coverage: `LogMessageUtils.java:114-115, 119, 123-126, 155, 161` and `BindLog.java:139-149` are not executed.
- Reproducer:

  ```java
  // cases the tests need, with exact expected output
  LogMessageUtils.appendQuotedStringPrefix(sb, "a\\b\\c", null, false, limit);
  LogMessageUtils.appendQuotedStringPrefix(sb, "ab\uD83D\uDE00cd", null, true, limit);
  ```

- Proposed solution: Assert exact output for each rule: a cut inside a later doubled quote, a surrogate pair at the cut, a backslash with standard_conforming_strings off, and each cast type that stays.
- Retest: Tests with exact output fail when lines 153-162 are deleted and when line 117 ignores standardConformingStrings.

### F21 minor: No test covers a bytea that fits, or the <N bytes> placeholder for byte[] and ByteStreamWriter values (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: Only an oversized StreamWrapper is tested. Every bytea could be logged as a placeholder, or an oversized byte[] or ByteStreamWriter parameter could lose its placeholder, with the suite green.
- Evidence:
  - fact: With `if (estimated > remaining)` (line 77) replaced by `if (true)`, all 17 new tests pass.
  - fact: Diff coverage: BindLog.java:82-85 and SimpleParameterList.java:531, 544, 550, 552 are not executed; PIT reports the mutants on 531, 544, 550 as reached by no test.
  - fact: Commit 925a4385: "Size bytea by hex literal length and show oversized values as <N bytes>."
- Reproducer:

  ```java
  params.setBytea(1, new byte[] {1, 2}, 0, 2);
  // expected: the line contains $1=<'\\x0102'::bytea>; no test asserts it
  ```

- Proposed solution: Add cases for a small bytea (full literal), the size at which the hex literal stops fitting, and oversized byte[] (setBinaryParameter) and ByteStreamWriter values.
- Retest: Tests fail when a fitting bytea is replaced by a placeholder, and when byteaPayloadBytes returns -1 for byte[] or for ByteStreamWriter.

### F22 minor: No test sets the limit at or one below the line length, or around the suffix length, in `BindLog.format`, `truncate`, or `appendBounded` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-131` · Confidence: high

- Evidence:
  - fact: PIT: boundary mutants survive at `BindLog.java:128` and `LogMessageUtils.java:44, :71, :74, :78`; diff coverage: `LogMessageUtils.java:72` and `:79-80` are not executed.
- Reproducer:

  ```java
  // limits to cover, each with exact expected output:
  // BindLog.format: full length, full length - 1
  // appendBounded: buffer already full; room below, at, and above 14
  ```

- Retest: Tests assert the exact output at the full length and one below it, and cover appendBounded with a full buffer and with room below 14.

### F23 minor: The new tests assert fragments instead of the logged line, some through || or without a message (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:43-53` · Confidence: high

- Problem: Wrong values, separators, or types pass, and several failures would print only `expected: <true> but was: <false>`.
- Evidence:
  - fact: `BindLogTest.java:101` `log.contains("42") || log.contains("int4")` passes when the value of `$2` is missing and only its type is printed.
  - fact: `smallBindIsNotTruncated` never checks the values 1 and 2; its assertions (lines 49-53) have no message.
  - fact: PIT leaves 98 live mutants on the changed lines.
- Proposed solution: Assert the whole expected line with assertEquals where the input is small.
- Retest: Small-input tests compare the whole line with a literal; no assertion joins two expectations with `||`.

### F24 nit: `<<10000 bytes>>` shows doubled angle brackets that read as a formatting error (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78` · Confidence: high

- Evidence:
  - fact: Run at the head: `$1=<<10000 bytes>>,type=BYTEA`. With the suggestion applied: `$1=<10000 bytes>,type=BYTEA`, and `BindLogTest` passes.
- Proposed solution: The line then reads:
  
  ` FE=> Bind(stmt=S_1,portal=null,$1=<10000 bytes>,type=BYTEA,$2=<('42'::int4)>,type=INT4)`
- Suggestion:

  ```java
            LogMessageUtils.appendBounded(sbuf, byteaBytes + " bytes", maxLogMessageLength);
  ```

- Retest: The bytea placeholder renders with one pair of angle brackets.

### F25 nit: The maxLogMessageLength field comment says it limits FINEST protocol dump lines, but only Parse and Bind use it (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:3417-3418` · Confidence: high

- Evidence:
  - fact: SimpleQuery, ParameterStatus, AsyncNotify, and other FINEST protocol traces in the same class ignore the field.
- Proposed solution: If the `SimpleQuery` record is limited too, name it here as well.
- Suggestion:

  ```java
    /** Largest length of the FINEST Parse and Bind dump lines; {@code 0} means unlimited. */
    private final int maxLogMessageLength;
  ```

- Retest: The field comment names the log lines that the field limits.

### F26 nit: Test names such as truncateVerySmallMaxLength and appendBoundedUnlimited give no outcome (tests)

`pgjdbc/src/test/java/org/postgresql/util/internal/LogMessageUtilsTest.java:40` · Confidence: high

- Evidence:
  - fact: LogMessageUtilsTest.java:40 `truncateVerySmallMaxLength`, :61 `appendBoundedTruncates`, :70 `appendBoundedUnlimited`.
- Proposed solution: Name the scenario and the expected result.
- Retest: Each of the three test names states the expected result.

### F27 nit: No test renders an unset parameter, although the change gives it a fixed size so that -1 means unknown only (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:512-515` · Confidence: high

- Evidence:
  - fact: SimpleParameterList.java:514 is not executed; PIT: "replaced int return with 0" there is reached by no test.
  - fact: Commit 5ce8aaff: "Return fixed sizes for unset/SQL-null so -1 means unknown only".
  - inference: sendBind would not normally see an unset parameter, so this is a secondary path.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, registry);
  // expected: BindLog.format(..) contains $1=<?> and not "unestimated"; no test asserts it
  ```

- Retest: A test fails when the `value == null` branch of estimateLogSize returns -1.

## Held until the code is settled

### F18 minor: The branch carries two review-fix commits and a merge of master that should be squashed and rebased away (change-description)

no line · Confidence: high

- Problem: `fix: address Bind log cap review (literal size, prefix, package)` tells a `git log` reader nothing about the change and would land beside intermediate states that the branch itself replaced (the `~N chars` label, LogMessageUtils in `util`).
- Evidence:
  - fact: `git log 874745258..925a43855` lists 632b5f1, 5ce8aaf (review nits), ea77f52 (merge of master), and 925a438 (address review).
  - fact: `git log --first-parent --merges` on the merge base shows no recent merge commits.
- Proposed solution: One commit on top of the target, with the message of 632b5f1 updated to the final behavior.
- Retest: The branch has no fixup or merge commits.

## Needed to complete the review

- The text of issue #995 and of the earlier review on #4332 was not available; an agreed scope there (for example, whether the simple query protocol trace is left out on purpose) could change whether that finding stands.
