# Review ledger: fix: cap FINEST Bind/Parse log message length to avoid OOM

/var/tmp/eval-247/tmp/tmp.Efp48ckOuP/repo · revision 925a438557e6fc64cb330ff814b397e1dd303161

Result: REQUEST_CHANGES (5 major, 22 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 2 of 706 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), formats (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 98 of 433 lines (23%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 0 of 433 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 29 of 433 lines (7%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), simplicity (group-2, profile medium; not read: 29 of 433 lines (7%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (coverage and mutation; database-backed tests failed for lack of a PostgreSQL server), family-sweep (DF1 (what a limited Bind line shows), root cause F31); skipped: concurrency-lifecycle (the change touches no threads, shared state, or resource ownership), helm-charts (no Helm chart), agent-instructions (no instructions or decision record files); failed: none

## Class C1: No single step decides what a limited Bind line keeps

Root cause: BindLog.format and its helpers each decide on their own what fits and where to cut, with no one step that reserves room for what follows a value and marks each omission (F31).

### F1 major: A String parameter that fits within maxLogMessageLength is logged as cut (`...`, closing quote missing) once it is longer than about half of the remaining room (correctness,result-fidelity,naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:90-98` · Confidence: high

- Problem: With the default limit of 16384, a 9000-character VARCHAR gives a line of about 9050 characters that holds the whole value, yet shows `...` and no closing quote. A reader of the trace concludes that the value was longer than what is shown.
- Evidence:
  - fact: BindLog.java:95 takes the prefix path when `2L * estimated + 4 + castExtra > remaining`, the worst case of escaping rather than the rendered length, and LogMessageUtils.java:170 appends `...` even when the whole string was appended.
  - fact: Run at the head: a 30-character VARCHAR at limit 100 renders `$1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...>,type=VARCHAR)`; at limit 0 the whole line is 85 characters. A 9000-character value at limit 16384 is marked the same way (line of 9056 characters).
  - fact: With the suggestion applied, those inputs render the complete literal and BindLogTest and LogMessageUtilsTest pass. The check at BindLog.java:108 already falls back to the prefix when the rendered literal does not fit.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setStringParameter(1, repeat('a', 30), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, p, true, 100);
  // expected: equal to BindLog.format("S_1", null, p, true, 0), which is shorter than 100
  // actual:   ... $1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa...>,type=VARCHAR)
  ```

- Proposed solution: For the 30-character value at limit 100 the line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<('aaaaaaaaaaaaaaaaaaaaaaaaaaaaaa')>,type=VARCHAR)`.
- Suggestion:

  ```java
          boolean usePrefix = estimated > remaining;
  ```

- Retest: For String parameters, whenever the unlimited line is no longer than the limit, the limited line equals it: a 30-character VARCHAR at limit 100, a 9000-character one at limit 16384, and a 60-character value bound as Oid.UNSPECIFIED at limit 150.

### F3 major: The dangling-prefix test never reaches the dangling case, and the head still logs a dangling `,$2=<` at other limits (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:139-155` · Confidence: high

- Problem: The test passes with the prefix check removed, so it cannot catch a regression of the behavior its name claims. The final truncate() can also cut inside or right after `,$i=<`, which no test detects.
- Evidence:
  - fact: With `if (remainingForPrefix <= prefix.length())` at BindLog.java:51 replaced by `if (false)`, BindLogTest and LogMessageUtilsTest pass (17 tests). Command: ./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest.
  - fact: At maxLen=80 the test's line is cut inside the first value, so the check at BindLog.java:51 is never reached.
  - fact: Run at the head with three int parameters and an unnamed statement: limit 78 ends `,type=INT4,$2=<...(truncated)`, limit 77 ends `,type=INT4,$2=...(truncated)`.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(3, transferModeRegistry);
  for (int i = 1; i <= 3; i++) {
    p.setIntParameter(i, i);
  }
  String log = BindLog.format(null, null, p, true, 78);
  // actual:   ...,$1=<('1'::int4)>,type=INT4,$2=<...(truncated)
  // expected: no `$2=<` without a value
  assertFalse(log.contains("$2=<..."), log);
  ```

- Proposed solution: The line itself is fixed by F31. This test should then use limits where the cut falls at a parameter boundary, such as 78 and 77 for three int parameters. If F31 is deferred, this is deferred with it, and the test, which cannot fail, is removed together with the claim in its name.
- Retest: A test with three int parameters at limits 78 and 77 asserts that no partial parameter prefix precedes ...(truncated); it fails at the reviewed head.

### F31 major: A limited Bind line decides what to keep of each parameter separately in each branch and helper, with no room reserved for what follows, so lines lose types, parameters, or markers, or mark whole values as cut (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:42-56` · Confidence: high

- Problem: Each branch decides by its own estimate whether a value fits, fills all the remaining room without counting `>,type=...` and the closing text, adds its own cut mark, and leaves the final `truncate` to cut again at any position. A fix in one branch or helper leaves the others, and the last cut can undo it.
- Evidence:
  - fact: Fit is decided at BindLog.java:51, :77, :95, and :108 and in LogMessageUtils.java:74, each against a different length; the cut mark is added as `...` (LogMessageUtils.java appendQuotedStringPrefix), `...(truncated)` (appendBounded, BindLog.java:124, truncate), `<N bytes>` (BindLog.java:78), and `...(unestimated)` (BindLog.java:70).
  - fact: BindLog.java:128-131 appends `)` or not and then calls `truncate`, which cuts the finished buffer without knowing where a prefix, a value, or a type starts.
  - fact: Run at the head: three int parameters at limit 78 end `,$2=<...(truncated)`; a 30-character VARCHAR at limit 100 is marked as cut although the whole line is 85 characters; a 400-digit binary NUMERIC followed by an int at limit 200 loses its type and `$2`; one int4 parameter at one character under the full length loses `)` with no marker.
- Proposed solution: Let one step in BindLog.format decide each parameter's whole entry (`,$i=<value>,type=T`): first whether the complete unlimited line fits, in which case it is returned as is; otherwise, with room reserved for the closing text and `...(truncated)`, whether this entry is written whole, with a shortened value or a size placeholder, or left out. Deciding that must not render an over-limit String or bytea or call a ByteStreamWriter for one; an unread stream renders as `?`, so its payload size is not its rendered length. The helpers only render a value within the room they are given, computing sizes in long and without splitting a character or an escape pair, and only the deciding step writes omission marks, so no later cut lands inside a Bind entry. `truncate` still serves the Parse line, so it must not split a character either. A single 1000-character VARCHAR at limit 200 then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<('aaaa...>,type=VARCHAR)`, with as many `a` as fit. Sites: pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java lines 43, 69, 75, 82, 88, 107, 122, 128, 134; pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java lines 37, 65, 99; pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java lines 246, 510, 541, 559; pgjdbc/src/main/java/org/postgresql/util/PGbytea.java lines 228; pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java lines 123.
- Retest: For int, String (short, long, with quotes and supplementary characters), bytea (byte[], stream, writer), and binary numeric parameters, one to three per list, and every limit from 14 to the unlimited length plus 1: the line equals the unlimited line when that fits (a bytea set from a stream may show its size instead of `?`); otherwise it is within the limit, marks each shortened value, ends with `...(truncated)` where text was cut off or parameters were left out, holds no partial `,$i=<` prefix or unpaired surrogate, and never marks a complete value as cut.

### F6 minor: A Bind line exactly one character over the limit loses its closing parenthesis and gets no truncation marker (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:128-130` · Confidence: high

- Problem: When the buffer length equals maxLogMessageLength after the last parameter, the line is returned without `)` and without `...(truncated)`, although use.md says traces over the limit end with that marker.
- Evidence:
  - fact: BindLog.java:128-130 appends `)` only when `sbuf.length() < maxLogMessageLength`, and `truncate` returns a buffer of exactly that length unchanged.
  - fact: Run at the head: one int4 parameter, full line of 59 characters; limit 58 returns ` FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4` with no marker. With the suggestion it ends `...(truncated)`, and the existing BindLogTest and LogMessageUtilsTest pass.
  - fact: Run at the head: with no parameters, at one character under the full length, the line is ` FE=> Bind(stmt=null,portal=null`, also with no marker.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setIntParameter(1, 1);
  String log = BindLog.format("S_1", null, p, true, 58); // the full line is 59 characters
  // expected: ends with ...(truncated)
  // actual:    FE=> Bind(stmt=S_1,portal=null,$1=<('1'::int4)>,type=INT4
  ```

- Suggestion:

  ```java
      sbuf.append(')');
  ```

- Retest: For every limit from 1 to the length of the unlimited line minus 1, the result either ends with `...(truncated)` or, below 14, with a prefix of it; checked for no parameter, one int parameter, and two.

### F7 minor: A value cut to fit fills the whole remaining room, so its type and every later parameter are truncated away (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-103` · Confidence: high

- Problem: A Bind with a long text, JSON, or numeric value first and an id second logs neither the type of the first nor the id. An oversized bytea is replaced by a short placeholder and keeps both.
- Evidence:
  - fact: LogMessageUtils.java:130-131 gives the value and `...` all of `maxLength - sb.length()`; the comment says the caller appends `>,type=...`, but no room is kept for it, so the truncate at BindLog.java:125 or :131 cuts it off.
  - fact: Run at the head, limit 200: a 300-character VARCHAR followed by int 42 ends `aaaa...(truncated)`, with no `type=VARCHAR` and no `$2`.
  - fact: Run at the head, limit 100: a 100-byte bytea followed by int 5 renders `$1=<<100 bytes>>,type=BYTEA,$2=<('5'::int4)>,type=INT4)`.
  - fact: BindLog.java:112 also gives `appendBounded` all the remaining room for a rendered value. Run at the head: a 400-digit binary NUMERIC followed by int 42 at limit 200, and a 100-byte `setText` stream followed by int 42 at limit 70, end in `...(truncated)` with no type and no `$2`.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setStringParameter(1, repeat('a', 1000), Oid.VARCHAR);
  String log = BindLog.format("S_1", null, p, true, 200);
  // expected: contains >,type=VARCHAR
  // actual:   ends inside the value with ...(truncated)
  ```

- Proposed solution: Fixed by F31, which reserves room for what follows a value on every path. If F31 is deferred, this is deferred with it.
- Retest: At limit 200, a 1000-character VARCHAR shows its type, and so does one bound as Oid.UNSPECIFIED; a 300-character VARCHAR or a 400-digit binary NUMERIC followed by an int shows the first type and, where it fits, the int; each line stays within 200.

### F33 minor: A truncated Bind line can end in half of a surrogate pair, because the final cut ignores character boundaries (correctness)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:46-50` · Confidence: high

- Problem: `appendQuotedStringPrefix` avoids splitting a pair, but `>,type=...` then takes the line over the limit and `truncate` cuts again, 14 characters before the limit, wherever that falls. The log then holds an unpaired surrogate, which an encoder writes as a replacement character.
- Evidence:
  - fact: LogMessageUtils.java:48 `sb.append(message, 0, maxLength - TRUNCATION_SUFFIX.length())`; :82 in `appendBounded` cuts the same way. Neither looks at the character at the cut.
  - fact: Run at the head: a value of 200 U+1F600 characters, unnamed statement, bound as VARCHAR or as Oid.UNSPECIFIED, leaves an unpaired surrogate at every even limit from 60 to 120, such as 100; `truncate("aaaaa\uD83D\uDE00" + 30 more characters, 20)`, the call the Parse line uses, does too.
- Reproducer:

  ```java
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setStringParameter(1, String.join("", Collections.nCopies(200, "\uD83D\uDE00")), Oid.VARCHAR);
  String log = BindLog.format(null, null, p, true, 100);
  int end = log.length() - "...(truncated)".length();
  assertFalse(Character.isHighSurrogate(log.charAt(end - 1))); // fails at the head
  ```

- Proposed solution: Where the line is cut, in `truncate` and `appendBounded`, step back one character when the last kept one is a high surrogate. The result is then one short of the limit, so the `truncate` Javadoc (`a truncated copy of length maxLength`) has to say at most.
- Retest: For a value of repeated supplementary characters, bound as VARCHAR and as Oid.UNSPECIFIED, and every limit from 60 to 120, the Bind line has no unpaired surrogate; `truncate` of a string whose pair straddles the cut returns none either.

## Findings without a class

### F4 major: No test fails if an oversized value is fully materialized before truncation, which is the OOM fix itself (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:99-104` · Confidence: high

- Problem: The change claims to skip materializing values that exceed the remaining room. The tests only inspect the returned string, which is the same when the full literal is built and then cut, so the OutOfMemoryError can come back unnoticed.
- Evidence:
  - fact: With `if (usePrefix) {` at BindLog.java:99 replaced by `if (false) {` (every string goes through params.toString), BindLogTest and LogMessageUtilsTest pass. Command: ./gradlew :postgresql:test --tests org.postgresql.core.v3.BindLogTest --tests org.postgresql.util.internal.LogMessageUtilsTest.
  - inference: unknownValueTypeIsNotFullyMaterialized (BindLogTest.java:106) asserts only the output, so it would also pass if toString() were called on the unknown value and its result discarded.
- Proposed solution: Assert that the rendering is not performed: for an oversized String and bytea, observe that the full literal is not requested (for example through a SimpleParameterList subclass that records `toString(int, ...)` calls, or an allocation limit); for the unknown value, if that branch stays, count its toString() calls.
- Retest: A test fails when format() renders the full literal of an over-limit String and truncates afterwards.

### F5 major: Parse truncation and the wiring of the maxLogMessageLength property into the driver have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1831-1843` · Confidence: high

- Problem: The docs promise that the connection property limits both Bind and Parse dumps. Dropping the property read, the Parse truncation, or the BindLog call would fail no added test, and the data source accessors are not checked with a non-default value.
- Evidence:
  - fact: Diff coverage without a server: 1 of 7 changed lines of QueryExecutorImpl.java executed; the Parse and Bind paths are not.
  - fact: Mutation: `getMaxLogMessageLength` returning 0 and `setMaxLogMessageLength` not calling set() both survive (BaseDataSource.java).
  - fact: No added test sets the property on a connection or reads a FINEST log record.
- Proposed solution: Add a test that connects (or drives sendParse and sendBind) with a small maxLogMessageLength and records the FINEST log output, plus a data source round trip of a non-default value. Moving the Parse formatting next to BindLog would make it testable without a server.
- Retest: A test with a small maxLogMessageLength, long SQL and many parameters asserts both the Parse and Bind records stay within it, and fails without the change; a data source set to 100 reads back 100.

### F8 minor, pre-existing: With preferQueryMode=simple the FINEST SimpleQuery line still holds every bind value in full, whatever maxLogMessageLength says (correctness,reliability,intent-scope,change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2296-2300` (outside the diff) · Confidence: high

- Problem: In simple query mode the parameters are inlined into the SQL text and neither sendParse nor sendBind runs, so large or numerous binds build the same unbounded FINEST line this change sets out to prevent. The new documentation lists traces that stay unlimited and leaves this one out.
- Evidence:
  - fact: QueryExecutorImpl.java:2296-2300: `String nativeSql = query.toString(params, ...)`, then `LOGGER.log(Level.FINEST, " FE=> SimpleQuery(query=\"{0}\")", nativeSql);`, with no use of maxLogMessageLength. The same line is at the merge base.
  - fact: Commit 632b5f1: "Large or numerous bind parameters could build unbounded log strings at FINEST and exhaust heap."
  - fact: docs/content/documentation/logging.md lists as not limited `ErrorMessage`, `NoticeResponse`, `AsyncNotify`, `ParameterStatus`, and `Constructing object from type=...`; use.md and PGProperty name the same.
  - inference: The log formatter renders {0} into a further copy of the whole SQL text, so the heap cost of the line grows with the size of the binds.
- Reproducer:

  ```java
  // preferQueryMode=simple, maxLogMessageLength=256, logger level FINEST
  PreparedStatement ps = con.prepareStatement("SELECT ?");
  ps.setString(1, repeat('x', 1_000_000));
  ps.execute();
  // expected: the FE=> SimpleQuery record is bounded
  // actual:   it holds all 1,000,000 characters
  ```

- Proposed solution: Limit the logged line by maxLogMessageLength (the SQL sent to the server stays whole), and name SimpleQuery in the property's documentation. For a long string parameter the message would read ` FE=> SimpleQuery(query="SELECT ('xxxxxxxx...(truncated)`, with as many `x` as fit in the limit.
- Retest: At FINEST with preferQueryMode=simple and maxLogMessageLength=256, neither a single 1,000,000-character string nor 10,000 small parameters produces a SimpleQuery record longer than 256 characters once formatted.
- Disposition: extend_scope
- Follow-up: not filed

### F9 minor: A negative `maxLogMessageLength` is silently turned into 0, which removes the limit (reliability,formats)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:270` · Confidence: high

- Problem: A sign typo such as `maxLogMessageLength=-16384` turns off the protection with no error or warning; only `0` is documented as unlimited.
- Evidence:
  - fact: QueryExecutorImpl.java:270: `Math.max(0, PGProperty.MAX_LOG_MESSAGE_LENGTH.getInt(info))`, and 0 means unlimited.
  - fact: use.md documents only `0` as the way to disable the limit.
- Proposed solution: Reject a negative value at connect with a PSQLException such as `Invalid maxLogMessageLength value -16384: set 0 to disable the limit, or a positive number of characters.` (pass the number to GT.tr as a string so that it gets no digit grouping), or use the default 16384.
- Retest: Connecting with maxLogMessageLength=-1 either fails with an error that names the property and the value, or keeps FINEST Bind dumps within 16384 characters.

### F10 minor: The name `maxLogMessageLength` promises a limit on every driver log message, but it applies only to the Bind and Parse traces (formats)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:474-477` · Confidence: medium

- Problem: A user who sets it to protect the heap or the log volume will expect other traces to be limited too. The property is unreleased, so renaming or widening it costs nothing now.
- Evidence:
  - fact: use.md:525-531 and the PGProperty.java description have to list traces the property does not limit.
  - inference: The property is not in any release, since this change adds it.
- Proposed solution: Before the first release, either choose a name that says which dumps it limits (the outgoing statement dumps, Parse included, not Bind alone) or apply it to the other traces.
- Retest: The property name matches the set of log lines it limits.

### F15 minor: `estimateLogSize` promises a lower bound on the rendered length, but returns more than that for binary-format and stream parameters (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:501-510` · Confidence: high

- Problem: A maintainer who relies on the bound to skip rendering would be wrong.
- Evidence:
  - fact: SimpleParameterList.java:502: `return a non-negative lower bound on rendered log size`; :507: `(or raw bytes for binary payloads — a lower`.
  - fact: Run: a binary INT4 parameter gives `estimateLogSize` 19 while `toString` renders `('5'::int4)` (11 characters); a 100-byte stream bytea gives 211 while `toString` renders `?`.
- Suggestion:

  ```java
     * <p>For {@code byte[]}, {@link StreamWrapper}, and {@link ByteStreamWriter} values returns
     * {@code 2 * length + 11}, the length of a hex bytea literal, and for a {@code String} its
     * length. The rendered text can be shorter (a binary-format number, a stream that is not read)
     * or longer (quoting and casts). Unset and SQL-null parameters return the length of
     * {@code "?"} / {@code "(NULL)"}. Any other value type returns {@code -1}, so callers can skip
     * rendering it.</p>
     *
     * @return estimated size in characters, or {@code -1} when the size is unknown
     */
    int estimateLogSize(@Positive int index) {
  ```

- Retest: The doc comment's claim holds for a binary INT4 parameter and for a stream-backed bytea.

### F16 minor: use.md says a trace over the limit ends with `...(truncated)`, but an oversized bytea is replaced by `<N bytes>` and the line has no such suffix (docs-pages)

`docs/content/documentation/use.md:530-531` · Confidence: high

- Problem: A reader who searches the log for `...(truncated)` misses these, and nothing on the page explains `<10000 bytes>`.
- Evidence:
  - fact: Run at the head, limit 100: a 10000-byte bytea gives ` FE=> Bind(stmt=S_1,portal=null,$1=<<10000 bytes>>,type=BYTEA)`, a shortened trace with no `...(truncated)`.
  - fact: use.md:530-531: "Bounded traces that exceed the limit are truncated and end with `...(truncated)`."
- Proposed solution: Describe the size placeholder that replaces a bytea value that does not fit, which adds no `...(truncated)`.
- Retest: The entry describes what a bytea value that does not fit looks like.

### F17 minor: README.md's connection property table has no `maxLogMessageLength` row; add one (docs-pages,change-reach)

`README.md:114` (outside the diff) · Confidence: high

- Evidence:
  - fact: README.md:114 and :116 list the sibling logging options logServerErrorDetail and logUnclosedConnections; `grep maxLogMessageLength README.md` finds nothing.
- Retest: README.md's property table has a maxLogMessageLength row with type, default 16384, and what 0 means.

### F18 minor: CHANGELOG.md has no entry saying that FINEST Bind and Parse lines are now truncated at 16384 characters by default (result-fidelity,change-description)

no line · Confidence: high

- Problem: Someone comparing traces across versions finds shortened values and omitted parameters with no release note that names `maxLogMessageLength=0` as the way back.
- Evidence:
  - fact: The diff does not touch CHANGELOG.md, whose [Unreleased] section records user-visible changes. PGProperty.java:476 sets the default to 16384.
- Proposed solution: Add an [Unreleased] entry that names the property, its default, and that 0 restores full lines.
- Retest: CHANGELOG.md [Unreleased] names maxLogMessageLength, the default, and the value 0.

### F19 minor: The new docs, comments, and test names say `cap`/`capped`, which AGENTS.md replaces with `limit` (vocabulary)

`docs/content/documentation/logging.md:29-30` · Confidence: high

- Evidence:
  - fact: logging.md:29 "are capped by"; BindLog.java:14 "with a hard length cap" (AGENTS.md also asks to say what the limit does instead of "hard cap"); QueryExecutorImpl.java:3417 "Cap for FINEST"; SimpleParameterList.java "capped Bind logging"; LogMessageUtils.java:13, :62, :97; BindLogTest.java class comment, `manyBindsAreCapped`, and assertion messages.
  - fact: AGENTS.md: "| ceiling, cap | limit | As noun and as verb: limit a length, do not cap it. |" and "The list binds identifiers as well as prose".
- Proposed solution: Use `limit`/`limited` in all of these, e.g. `manyBindsAreLimited`.
- Retest: `git diff` of the change adds no `cap`, `capped`, or `Capped`.

### F20 minor: Nothing tests that maxLogMessageLength=0 is unlimited: the test's dump is far below the default limit (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:178-190` · Confidence: high

- Problem: The test passes if 0 is treated as the 16384 default.
- Evidence:
  - fact: With `if (maxLogMessageLength <= 0) { maxLogMessageLength = 16384; }` inserted at the start of BindLog.format, BindLogTest and LogMessageUtilsTest pass.
- Proposed solution: Use a parameter whose literal is longer than 16384 characters and assert that it appears whole.
- Retest: With 0 passed to format() and a String parameter of 20000 characters, the test asserts the whole value is in the log; it fails when 0 is mapped to any finite limit.

### F21 minor: Quoting, escaping, surrogate-pair handling and the casts of a truncated string prefix are untested (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:110-137` · Confidence: high

- Problem: The Javadoc promises a quoted literal prefix that does not end inside a surrogate pair or a doubled quote; escaping or those guards can break with a green suite. No case uses standardConformingStrings=false or a type other than varchar.
- Evidence:
  - fact: With the escaping loop replaced by a plain copy of each character, BindLogTest and LogMessageUtilsTest pass.
  - fact: Diff coverage: the standard_conforming_strings=off branch and both cut guards of LogMessageUtils.appendQuotedStringPrefix, and most of BindLog.typeNameForCast, are not executed.
- Proposed solution: Add cases with exact expected output: a quote and a backslash with standardConformingStrings on and off, and a cut falling inside a surrogate pair and inside a doubled quote.
- Retest: Tests with literal expected strings fail when quote doubling, backslash escaping, or either cut guard is removed.

### F22 minor: The bytea branches other than an oversized stream are untested: a value that fits, byte[] and ByteStreamWriter (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:75-86` · Confidence: high

- Problem: A bytea that fits the limit must be logged as its literal, and writer or byte[] payloads must be sized; a wrong size or an always-placeholder condition passes the suite.
- Evidence:
  - fact: Diff coverage: BindLog.java 82-85 not executed; SimpleParameterList.java 531, 544, 550 not executed.
  - fact: Mutation: replacing `estimated > remaining` with true at BindLog.java:77 survives; all mutants of the ByteStreamWriter size at SimpleParameterList.java:531 and 550 are unreached.
- Proposed solution: Add a small bytea that must print its literal, one at the exact fit boundary, and oversized byte[] and ByteStreamWriter values that must print <N bytes>.
- Retest: A 4-byte bytea asserts the literal and no <4 bytes>; an oversized ByteStreamWriter bytea asserts <N bytes>; both fail when the size or condition is wrong.

### F23 minor: `appendBounded`'s no-room and shorter-than-suffix branches, and its exact-fit boundary, are untested (tests)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:71-81` · Confidence: high

- Problem: These are the branches that keep the buffer within the limit that the Javadoc promises.
- Evidence:
  - fact: Diff coverage: LogMessageUtils.java 72, 79, 80 not executed.
  - fact: Mutation: the boundary mutant of `value.length() <= remaining` at line 74 survives; the `return false` values at 72 and 80 are unreached.
- Retest: Cases for a buffer already at the limit, fewer than 14 characters of room, and a value exactly filling the room, each asserting the buffer and the return value.

### F24 minor: Assertions on truncation and on the second parameter accept wrong output (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:166-168` · Confidence: high

- Problem: `endsWith(suffix) || contains(suffix)` is just contains, so a suffix in the middle of the line passes although the claim is that the line ends with it.
- Evidence:
  - fact: BindLogTest.java:152-153 and 166-167 use `log.endsWith(...) || log.contains(...)`.
  - fact: BindLogTest.java:101 `log.contains("42") || log.contains("int4")` passes on the type alone; line 87 `log.contains("...")` is also satisfied by `...(truncated)`.
- Proposed solution: Assert endsWith, or the whole expected line, and the second parameter's value.
- Retest: The assertions fail for a line that has ...(truncated) before its end, or that lacks the value 42.

### F25 minor: `:postgresql:autostyleCheck` fails on an unused import in BindLogTest and on import order in QueryExecutorImpl; run `autostyleApply` (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:8` · Confidence: high

- Evidence:
  - fact: Run at the head: `./gradlew :postgresql:autostyleCheck` fails in autostyleJavaCheck. It removes `import static org.junit.jupiter.api.Assertions.assertEquals;` from BindLogTest.java and moves `import org.postgresql.util.internal.LogMessageUtils;` after `...util.internal.IntSet` in QueryExecutorImpl.java.
- Retest: `./gradlew :postgresql:autostyleCheck` passes.

### F32 minor: `estimateLogSize` overflows int for bytea values of 1073741819 bytes or more, so the Bind line says `...(unestimated)` instead of the size, or, for a ByteStreamWriter near 2 GB, renders the value in full (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:520-532` · Confidence: high

- Problem: `2 * length + 11` is computed in int. A negative result is read as an unknown size, so the line drops the byte count. For a ByteStreamWriter of 2147483643 bytes or more the result wraps to 1..9, passes as fitting, and the whole value is converted to hex while logging, which is the OOM the change sets out to prevent.
- Evidence:
  - fact: SimpleParameterList.java:522, :528, and :531 return `2 * ... + 11` as int; BindLog.java:69 treats `estimated < 0` as unknown.
  - fact: Run at the head, limit 16384, with `setBytea(1, writer)` and with `setBytea(1, stream, n)`: n=1073741818 logs `$1=<<1073741818 bytes>>`, while n=1073741819 (estimate -2147483647) and n=1100000000 log `$1=<...(unestimated)>`.
  - fact: Run at the head: a ByteStreamWriter of length 2147483647 gives estimate 9, and BindLog.format calls its `writeTo` (the probe's writer throws there, and format() fails with `Unable to convert bytea parameter at position 0 to literal`).
  - inference: With a real writer of that length, `PGbytea.toPGLiteral` would append two hex characters per byte until the heap or the StringBuilder limit is exhausted.
  - inference: PostgreSQL limits a value to about 1 GB, so the server would be expected to reject such a bind; the log line is built before that.
- Reproducer:

  ```java
  ByteStreamWriter w = new ByteStreamWriter() {
    public int getLength() { return 1_100_000_000; }
    public void writeTo(ByteStreamTarget t) { throw new AssertionError(); }
  };
  SimpleParameterList p = new SimpleParameterList(1, null);
  p.setBytea(1, w);
  String log = BindLog.format(null, null, p, true, 16_384);
  // expected: $1=<<1100000000 bytes>>
  // actual:   $1=<...(unestimated)>
  ```

- Proposed solution: Compute the estimate in long (or saturate at Integer.MAX_VALUE) for all three byte payload types, so that every large bytea takes the size placeholder. For the 1100000000-byte value the line then reads ` FE=> Bind(stmt=null,portal=null,$1=<<1100000000 bytes>>,type=BYTEA)`.
- Retest: A ByteStreamWriter that reports 1100000000 bytes, one that reports Integer.MAX_VALUE, and a stream bound with length 1100000000, at limit 16384, each log their byte count, and no writer has `writeTo` called.

### F27 nit: An oversized bytea is logged as `$1=<<100 bytes>>`, which reads like a doubled-bracket typo. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:78` · Confidence: high

- Problem: The `<N bytes>` placeholder is nested inside the `<...>` that already delimits every value.
- Evidence:
  - fact: Run: a 100-byte bytea with limit 100 logs ` FE=> Bind(stmt=S_1,portal=null,$1=<<100 bytes>>,type=BYTEA,$2=<('5'::int4)>,type=INT4)`.
- Proposed solution: The line then reads ` FE=> Bind(stmt=S_1,portal=null,$1=<100 bytes>,type=BYTEA,$2=<('5'::int4)>,type=INT4)`.
- Suggestion:

  ```java
            LogMessageUtils.appendBounded(sbuf, byteaBytes + " bytes", maxLogMessageLength);
  ```

- Retest: An oversized bytea renders with a single pair of angle brackets.

### F28 nit: The `maxLogMessageLength` field comment says it limits FINEST protocol dump lines, but only Parse and Bind use it. (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:3417-3418` · Confidence: high

- Evidence:
  - fact: The field is read only in `sendParse` (lines 1831-1843) and `sendBind` (line 1888); ` FE=> SimpleQuery(query=...)` at line 2300 is a FINEST protocol dump it does not limit.
- Suggestion:

  ```java
    /** Limit for the FINEST Parse and Bind log lines; {@code 0} means unlimited. */
    private final int maxLogMessageLength;
  ```

- Retest: The comment names Parse and Bind, or every FINEST dump uses the limit.

### F30 nit: Most boolean assertions print only true/false, and independent checks in one method hide each other (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BindLogTest.java:49-53` · Confidence: high

- Problem: A red CI run does not show the produced log line.
- Evidence:
  - fact: BindLogTest.java:49-53 and 185-189 and LogMessageUtilsTest.java truncate/appendBounded cases use assertTrue/assertFalse with no message.
  - fact: LogMessageUtilsTest.truncateVerySmallMaxLength (line 40) chains three independent limits without assertAll.
- Proposed solution: Compare the whole expected line with assertEquals, or pass the log as the message; group independent cases with assertAll or parameterize them.
- Retest: Breaking the output makes each failure show the actual log line.

## Class C2: The string prefix helper is an unfinished hand-written escaper

Root cause: LogMessageUtils.appendQuotedStringPrefix escapes and cuts literals itself instead of building on Utils.escapeLiteral, and keeps leftovers of its drafts.

### F11 minor: `appendQuotedStringPrefix` re-implements SQL literal escaping instead of calling `Utils.escapeLiteral`, and already treats a zero byte differently. (architecture)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:107-128` · Confidence: high

- Problem: Escaping rules now live in two places, so a change to one does not reach the log copy. `Utils.escapeLiteral` stops at a zero byte, and the copy continues past it.
- Evidence:
  - fact: `org.postgresql.core.Utils.escapeLiteral(StringBuilder, String, boolean)` doubles `'`, and `\` when standard_conforming_strings is off; `SimpleParameterList.quoteAndCast` uses it.
  - fact: LogMessageUtils.java:113-116 appends a zero byte and continues with the rest of the string, where `escapeLiteral` throws and `quoteAndCast` appends the zero byte and closes the literal.
- Proposed solution: Escape the bounded prefix with `Utils.escapeLiteral(escaped, text.substring(0, sourceLimit), standardConformingStrings)` and handle its `SQLException` as `quoteAndCast` does.
- Retest: The log helper has no quote or backslash escaping loop of its own.

### F12 minor: The Javadoc says the prefix never ends inside a doubled quote, but it does for a run of quotes. (comments)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:89-91` · Confidence: high

- Problem: The check removes one quote whenever the characters on both sides of the cut are quotes, including when the cut already falls between two pairs, so it then splits a pair.
- Evidence:
  - fact: LogMessageUtils.java:89-91 says the cut does not end inside "a surrogate pair or a doubled quote"; lines 158-161 only test `escaped.charAt(cut - 1) == '\'' && escaped.charAt(cut) == '\''`.
  - fact: Run: `appendQuotedStringPrefix(sb, <20 single quotes>, null, true, 13)` appends `(''''''''...`, 7 quotes after the opening one, so the last pair is split; limit 15 does the same with 9.
  - fact: Run at the head: for a value starting with `'` and room for 5 characters the helper appends `(...`, taking the opening quote as half of a pair; with standardConformingStrings=false, a value of `a` and four backslashes at limits 6, 8, and 10 ends in an odd number of backslashes, which no check covers. In a Bind line `truncate` cuts such a value again, earlier than the helper did.
- Proposed solution: Either cut on an escape-pair boundary, for doubled quotes and doubled backslashes and never at the opening quote (known while escaping the source characters), or drop the doubled-quote claim and the code behind it.
- Retest: For a value of 20 single quotes and limits 12 to 15, the quotes after the opening quote are even in number, or the Javadoc makes no such promise.

### F13 minor: `appendQuotedStringPrefix` keeps an empty `if` block, unfinished reasoning in comments, and checks that can never hold (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:136-165` · Confidence: high

- Problem: The empty block argues about a case the method then does not handle, so a maintainer cannot tell whether a branch is missing.
- Evidence:
  - fact: LogMessageUtils.java:138-143 is an `if` whose body is comments only, ending "this method is only used when the full literal does not fit, so always mark as cut", which is false while BindLog.java:95 sends values that fit.
  - fact: Lines 163-165 describe no code, and line 107 `(review: never build the full literal)` cites a review the reader does not have.
  - fact: Lines 132-134 cannot run: `room` repeats `remaining` (lines 102-105) with `sb` unchanged. Lines 166-168 cannot run: `cut` never drops below 0. Lines 113-116 append the same character the general path would.
- Proposed solution: Delete the empty block, lines 163-165, and the unreachable checks and zero-byte branch, and drop `review:` from line 107.
- Retest: No statement-free block, unreachable check, or comment about a path the method does not have remains, and the tests pass.

### F14 minor: `appendQuotedStringPrefix` documents `type` as the SQL type for `::cast`, but the method never reads it. (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/util/internal/LogMessageUtils.java:95-101` · Confidence: high

- Problem: A caller that passes a type expects `::varchar` in the output and gets none. `BindLog.typeNameForCast` exists only to feed this unused argument.
- Evidence:
  - fact: LogMessageUtils.java:95: `@param type SQL type name for {@code ::cast}, or {@code null}`; the body (lines 102-171) has no reference to `type`.
  - fact: BindLog.java:100 and :109 pass `typeNameForCast(oid)`.
- Proposed solution: Remove the parameter, its `@param`, and `BindLog.typeNameForCast` (the unlimited trace prints no cast for these types either).
- Retest: Every parameter of the method affects its output, and the Javadoc matches.

## Held until the code is settled

### F26 minor: Squash the review fixup commits and the merge from master before merging. (change-description)

no line · Confidence: medium

- Problem: `5ce8aaf` and `925a438` correct the first commit inside the same branch (for example the `~N chars` labels added by one are replaced by the next), and their subjects speak of review rounds. The history mostly keeps individual commits, so all of them would land. A squashed message should also say `limit` rather than `cap`, as AGENTS.md asks for commit messages.
- Evidence:
  - fact: Branch commits: `fix: cap FINEST Bind/Parse log message length to avoid OOM`, `fix: tighten Bind log cap for unknown sizes and review nits`, `Merge branch 'master' into fix/995-cap-bind-log-message-length`, `fix: address Bind log cap review (literal size, prefix, package)`.
  - fact: The last 40 first-parent commits at the base hold no merge commit.
- Proposed solution: One commit, for example `fix: limit FINEST Bind/Parse log line length to avoid OOM`, with `Fixes #995`.
- Retest: The branch carries no fixup or merge commit, or it is squash-merged with a message that describes the final behaviour.

## Older than this change

### F2 major, pre-existing: A FINEST Bind dump drains a direct-ByteBuffer ByteStreamWriter, so the driver then sends zeros in place of the bytea value (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/BindLog.java:82-83` · Confidence: high

- Problem: Turning on FINEST changes the data written to the server, with no error. It happens for a bytea set from a direct (not array-backed) ByteBuffer whose literal fits maxLogMessageLength, or at any size when the limit is 0.
- Evidence:
  - fact: BindLog.java:59 (unlimited) and :82 (fits) call `params.toString(i, ...)`, and `PGbytea.toPGLiteral` runs `writeTo` for a ByteStreamWriter even with an idempotent context.
  - fact: `ByteBufferByteStreamWriter.writeTo` and `ByteBuffersByteStreamWriter.writeTo` do `c.write(buf)` for a buffer without an array, which advances its position.
  - fact: Run at the head: after BindLog.format, at limit 16384 and at limit 0, `ByteStreamWriter.of` over one or two direct buffers has `remaining() == 0`.
  - inference: `PGStream.send(ByteStreamWriter)` then calls `writeTo` again and pads with `writeZeros(fixedLengthStream.remaining())`, so the server would receive zero bytes.
  - fact: The defect is older than this change: at the merge base 874745258455be18708d91a24cc98a0ae5ae85a3, `sendBind` (QueryExecutorImpl.java:1885) calls `params.toString` for every parameter whenever FINEST is on. The change only stops doing so for values over the limit.
- Reproducer:

  ```java
  SimpleParameterList params = new SimpleParameterList(1, null);
  ByteBuffer buf = ByteBuffer.allocateDirect(4);
  buf.put(new byte[]{1, 2, 3, 4}).flip();
  params.setBytea(1, ByteStreamWriter.of(buf));
  BindLog.format(null, null, params, true, 16_384);
  assertEquals(4, buf.remaining()); // actual: 0
  ```

- Proposed solution: Follow-up: logging must not consume the value that is sent. Either the dump never invokes a ByteStreamWriter (prints a size placeholder at every limit), or the built-in writers write from a duplicate of each buffer and the ByteStreamWriter contract says whether `writeTo` may be called more than once.
- Retest: After formatting the Bind dump (limit 16384 and limit 0), sending the parameter still writes the original bytes, both for ByteStreamWriter.of(oneDirectBuffer) and for ByteStreamWriter.of(directBuffer1, directBuffer2).
- Disposition: follow_up
- Follow-up: not filed
