# Review ledger: BlobInputStream: seek-based skip, reset relative to the LargeObject position, server version for 64-bit LO API

 · revision 070636d8653a912265d9d403d959eb659cfecc45

Result: REQUEST_CHANGES (3 major, 12 minor, 7 nit)
Axes run: correctness (single, profile medium), compatibility (single, profile medium), tests (single, profile medium), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium), simplicity (group-2, profile medium), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium), measurements (full pgjdbc suite on PostgreSQL 18: 19167 tests, 0 failures, 59 skipped; 37/43 changed lines and 17/22 branches covered; PIT killed 20 of 37 mutants); skipped: security (no trust boundary, secret or dependency change; the only new input is a skip distance from the calling application), formats (no hand-written configuration format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed), family-sweep (no defect family qualified); failed: none

## Findings without a class

### F1 major: A very large explicit limit such as `Long.MAX_VALUE` overflows when the LargeObject is not at position 0, so the stream reports end of data at once (correctness, compatibility, intent-scope)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:430` · Confidence: high

- Problem: Callers that pass a huge limit to mean "to the end", also through `Blob#getBinaryStream(pos, length)` with `pos > 1`, get -1 from the first `read()` and lose the data without an error.
- Evidence:
  - fact: `BlobInputStream.java:430`: `limit = limit == -1 ? Long.MAX_VALUE : limit + absolutePosition;`. `PgBlob.getBinaryStream(long pos, long length)` seeks a copy to `pos - 1` and passes `length` to `getInputStream(length)`.
  - fact: PostgreSQL 18 and 9.1, `lo.seek(4); lo.getInputStream(Long.MAX_VALUE).read()`: -1 at the head, the byte at offset 4 with the base classes. With the suggestion applied, the head returns that byte for `Long.MAX_VALUE`, `MAX_VALUE - 1`, and `MAX_VALUE - 3`.
- Reproducer:

  ```java
  lo.seek(4);
  InputStream in = lo.getInputStream(Long.MAX_VALUE);
  in.read(); // now: -1; expected: the byte at offset 4
  ```

- Suggestion:

  ```java
        limit = limit == -1 || limit > Long.MAX_VALUE - absolutePosition
            ? Long.MAX_VALUE : limit + absolutePosition;
  ```

- Retest: With the LargeObject at position 4, streams with limits `Long.MAX_VALUE` and `Long.MAX_VALUE - 1` return the byte at offset 4 from the first read, and so does `Blob.getBinaryStream(5, Long.MAX_VALUE)`.

### F2 major: `skip(n)` to a target the server cannot seek to, such as `skip(Long.MAX_VALUE)`, now throws and can abort the transaction instead of skipping to the end (compatibility, reliability, intent-scope, change-reach, change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-398` · Confidence: high

- Problem: On a stream with no limit, a huge count is a common way to skip to the end, and it used to return the remaining length. Now it throws `IOException`; on 9.3 and newer every later statement fails until rollback. Before 9.3 any target past 2 GiB fails, because `skip` calls `lo_lseek64` without checking `supports64BitOffsets()`.
- Evidence:
  - fact: `BlobInputStream.java:381-383` sets `targetPosition = limit`, which is `Long.MAX_VALUE` without a limit; lines 394-398 choose `seek64` by magnitude only.
  - fact: PostgreSQL 18, 100000-byte object: `skip(Long.MAX_VALUE)` returns 100000 with the base classes; at the head it throws (`ERROR: invalid large object seek target: 9223372036854775807`) and the next `select 1` fails with 25P02.
  - fact: PostgreSQL 9.1: `skip(3_000_000_000L)` after one read returns 99999 with the base classes; at the head it throws `The fastpath function lo_lseek64 is unknown.`
  - fact: The Javadoc (`@throws`) and `BlobTest#skipPastMax` describe the failure above the server maximum as intended, so that test has to change with the fix.
- Reproducer:

  ```java
  InputStream in = lo.getInputStream(); // no limit, 100000-byte object
  in.skip(Long.MAX_VALUE); // base: 100000; head: IOException, transaction aborted
  ```

- Proposed solution: `skip` should never send a target the server cannot accept (2 GiB - 1 before 9.3, the large object maximum after): bound it, for example to the object's end, return the count up to that bound, and leave the transaction usable.
- Retest: On a stream with no limit, `skip(Long.MAX_VALUE)` and `skip(Long.MAX_VALUE / 2)` return without an exception, the next `read()` returns -1, and `SELECT 1` succeeds on the same transaction. On a server older than 9.3, `skip(3_000_000_000L)` does not throw.

### F3 major: A failed seek in `skip` or `reset` drops the read buffer but keeps the old position, so later reads silently return bytes from the wrong offset (correctness, reliability, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:319-320` · Confidence: high

- Problem: The server offset is at the end of the read-ahead chunk, ahead of `absolutePosition`. A caller that recovers (rollback to a savepoint, or before 9.3 the client-side `lo_lseek64` failure in `skip`, which aborts nothing) continues about 64 KiB further on. `skip` has the same order at line 392.
- Evidence:
  - fact: `BlobInputStream.java:320` (`reset`) and `:392` (`skip`) set `buffer = null` before the seek, and neither `catch` restores it.
  - fact: PostgreSQL 18, byte i = i % 251: read one byte, set a savepoint, fail a statement, `reset()` throws, roll back to the savepoint: the next `read()` returns 25 (offset 65536) at the head and 1 (offset 1) with the base classes.
  - fact: Same wrong byte after a failed `skip(Long.MAX_VALUE / 2)` and savepoint rollback (18), and after a failed `skip(3_000_000_000L)` with no rollback (9.1).
  - fact: With `buffer = null` moved after the successful seek in both methods, the next read returns the byte at offset 1.
  - fact: No test reaches this: on PostgreSQL 18, `BlobTest`, `Jdbc3BlobTest`, and `LargeObjectManagerTest` pass with `buffer = null` in `reset` on either side of the seek.
- Reproducer:

  ```java
  in.read();
  in.mark(10);
  Savepoint sp = con.setSavepoint();
  try (Statement s = con.createStatement()) { s.execute("select 1/0"); } catch (SQLException e) {}
  assertThrows(IOException.class, in::reset);
  con.rollback(sp);
  in.read(); // head: byte at offset 65536; expected: byte at offset 1
  ```

- Proposed solution: In both methods discard the buffer only after the seek succeeds, and reword the comment at line 319.
- Retest: After a failed `reset()`, and after a failed seek in `skip()`, followed by a rollback to a savepoint, the next read returns the byte that followed the last one read, or throws. A test covers the failed `reset()` with data buffered.

### F4 minor: The `skip` Javadoc says the returned count still reflects the requested distance, but a stream with a limit clamps it (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:357-359` · Confidence: high

- Problem: A caller of `getInputStream(limit)` who relies on the sentence miscounts its position. The closing appeal to `InputStream.skip` is also unsupported: that contract speaks of skipping fewer bytes and of the actual number skipped, not of counting bytes past the end.
- Evidence:
  - fact: `BlobInputStream.java:381-383`: `if (targetPosition > limit || targetPosition < 0) { ... targetPosition = limit; }`.
  - fact: Run: `getInputStream(10L).skip(1000)` returns 10.
  - fact: `java.io.InputStream#skip` (JDK): `may, for a variety of reasons, end up skipping over some smaller number of bytes` and returns `the actual number of bytes skipped`.
- Proposed solution: State that a skip stops at the stream's limit and returns the distance to it, that without a limit the count may run past the end of the object, and drop the appeal to the `InputStream` contract.

### F5 minor: The `reset` Javadoc still says that without `mark` the stream moves to the beginning, but it now returns to the position the `LargeObject` had at first use (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:309` (outside the diff) · Confidence: high

- Evidence:
  - fact: `BlobInputStream.java:309`: `NB: If mark is not called we move to the beginning.`
  - fact: `getLo()` sets `markPosition = absolutePosition` from `lo.tell64()`; `markResetWithInitialOffset` asserts that `reset()` after `seek(4)` returns to offset 4, not 0.
- Proposed solution: Say that without `mark`, `reset` returns to the position of the `LargeObject` when the stream first used it.

### F6 minor: `skip` past the end now returns the requested distance instead of the bytes left, and no changelog entry says so (compatibility, change-description, result-fidelity)

no line · Confidence: high

- Problem: A caller that used the count to measure or verify the data now gets a larger number, and `skipNBytes` (Java 12+) no longer throws `EOFException` on a short object. The `reset()` fix and the public `Fastpath#getServerVersionNum` are also missing from the changelog.
- Evidence:
  - fact: PostgreSQL 18, 100000-byte object: `skip(1000000)` returns 100000, then 0, and `skipNBytes(10)` throws `EOFException` with the base classes; at the head it returns 1000000 twice and `skipNBytes(10)` returns.
  - fact: Commit 070636d states the new behavior ("the returned count still reflects the requested distance") but not that it differs from before; `CHANGELOG.md`, which has an open `[42.7.12]` section, is not changed.
  - fact: `CONTRIBUTING.md`: "You can consider a bug: some behaviour that worked before and now it does not".
- Reproducer:

  ```java
  InputStream in = lo.getInputStream(); // 100000-byte object
  in.skip(1000000); // base: 100000; head: 1000000
  ```

- Proposed solution: Add 42.7.12 entries for both fixes and the new method, with the `skip` result before and after and what a caller that relied on the count should do; or keep the old count.
- Retest: Either `skip(1000000)` on a 100000-byte object returns 100000, or `CHANGELOG.md` states the old and new results. `CHANGELOG.md` names the `reset()` fix.

### F8 minor: The new skip error groups the digits of the OID and offsets (`16,384`) and writes the position as `(currently @1)` (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:400-403` · Confidence: high

- Problem: A user cannot search logs or the catalog for the OID as printed, and `@1` does not say it is a position.
- Evidence:
  - fact: Rendered at the head: `Can not skip stream for large object 16,384 by 4,611,686,018,427,387,903 (currently @1)`.
  - fact: The read error in this class writes `position: {1}`.
  - inference: `GT.tr` formats numeric arguments through `MessageFormat`, which groups digits by locale.
- Proposed solution: Rendered: `Can not skip stream for large object 16384 by 4611686018427387903, position: 1`.
- Suggestion:

  ```java
            throw new IOException(
                GT.tr("Can not skip stream for large object {0} by {1}, position: {2}",
                    Long.toString(loId), Long.toString(n), Long.toString(currentPosition)),
                e);
  ```

- Retest: The message names the position in words and prints the OID and offsets without grouping separators.

### F9 minor: `Failed to initialize BlobInputStream position` does not name the large object and is not translated like the neighboring errors (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:425-427` · Confidence: high

- Problem: A reader of the exception cannot tell which object failed, and `read`, `reset`, and `skip` all surface this same text.
- Evidence:
  - fact: BlobInputStream.java:426: `throw new IOException("Failed to initialize BlobInputStream position", e);`; the other `SQLException` wrappers in this class use `GT.tr` with the large object id (lines 330-331, 401-402).
- Proposed solution: The message should read, for object 16385: `Can not get the current position of large object 16385`, built with `GT.tr` and the OID passed as text.
- Retest: Make the position query fail (for example, in an aborted transaction) and call `read()`: the `IOException` message contains the OID.

### F10 minor: The `getServerVersionNum` Javadoc gives only `90300` for 9.3, so a caller cannot tell how minor releases and versions 10+ are encoded (naive-reader)

`pgjdbc/src/main/java/org/postgresql/fastpath/Fastpath.java:55-63` · Confidence: high

- Problem: This is new public API. A caller who reads the example as the value for every 9.3 server may compare with `== 90300`, or guess the wrong number for 10.4.
- Evidence:
  - fact: `Fastpath.java:56`: `Returns the numeric version of the connected server, for example {@code 90300} for 9.3.`
  - fact: The value comes from `Utils.parseServerVersionStr`, which encodes the minor release too (`QueryExecutorBase.getServerVersionNum`).
- Proposed solution: State the encoding with two examples, such as `90305` for 9.3.5 and `100004` for 10.4.
- Retest: The Javadoc states the encoding so that a caller derives the values for 9.3.5 (`90305`) and 10.4 (`100004`).

### F11 minor: Every `BlobInputStream` now makes an extra `lo_tell64` round trip on first use, even when it is only read (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:418-431` · Confidence: high

- Problem: This includes every `Blob#getBinaryStream()`. For a small object it adds one round trip to the open, read, and close sequence; only `mark`/`reset` and `skip` need the absolute position, and over a network the cost is one full latency per LOB.
- Evidence:
  - fact: FINEST log while reading a 100000-byte object to the end: base sends three function calls (952, 954, 954); head sends four (952, 3171, 954, 954), the extra 3171 returning the 8-byte `lo_tell64` result.
  - fact: Loopback, 100-byte object, open+read+close over 3 rounds of 3000: base 173-268 us, head 297-366 us (noisy).
- Proposed solution: Query the position only when `mark`, `reset`, or `skip` first needs it (derived then from `tell` minus the bytes consumed and buffered, with the limit kept relative until then).
- Retest: Reading a stream to the end without `mark`, `reset`, or `skip` issues no `lo_tell`/`lo_tell64` call.

### F12 minor: No test fails if a skip inside the current buffer goes back to the server (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388-390` · Confidence: high

- Problem: The commit message claims such skips advance the buffer pointer without a round-trip. Seeking every time returns the same bytes, so the existing assertions cannot tell the two apart.
- Evidence:
  - fact: With the condition at BlobInputStream.java:388 changed so that the buffer branch is never taken, all 47 tests of BlobTest (jdbc2, jdbc4), Jdbc3BlobTest and LargeObjectManagerTest on PostgreSQL 18 pass.
  - fact: PIT leaves 'removed conditional - replaced comparison check with false' and 'replaced equality check with false' alive on line 388.
- Reproducer:

  ```java
  // con has autocommit off; blob is a new large object of 4096 bytes, opened READWRITE and positioned at 0
  InputStream in = blob.getInputStream();
  in.read();
  try (Statement st = con.createStatement()) {
    assertThrows(SQLException.class, () -> st.execute("SELECT 1/0")); // every later server call now fails
  }
  assertEquals(10, in.skip(10)); // head: passes; always seeking: IOException 'Can not skip stream'
  assertEquals(0, in.read());
  ```

- Proposed solution: Add a test that observes the absence of the server call, for example by aborting the transaction after the first read and then skipping within the buffer.
- Retest: A test that fails when an in-buffer skip issues lo_lseek.

### F13 minor: No test covers the overflow guard in skip(): removing `targetPosition < 0` leaves the suite green (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-384` · Confidence: high

- Problem: The comment claims a guard against overflow when n is close to Long.MAX_VALUE. No test skips that far. Without the guard, a limited stream reports 9223372036854775807 bytes skipped where 9 remain.
- Evidence:
  - fact: With `|| targetPosition < 0` removed, all 47 tests of BlobTest (jdbc2, jdbc4), Jdbc3BlobTest and LargeObjectManagerTest on PostgreSQL 18 pass. PIT also leaves 'replaced comparison check with false' alive for this operand on line 381.
  - fact: The test below passes at the head and, with the operand removed, fails with `expected: <9> but was: <9223372036854775807>`.
- Reproducer:

  ```java
  // con has autocommit off; blob is a new large object of 4096 bytes, opened READWRITE and positioned at 0
  InputStream in = blob.getInputStream(10);
  in.read();
  assertEquals(9, in.skip(Long.MAX_VALUE));
  assertEquals(-1, in.read());
  ```

- Retest: A test that skips Long.MAX_VALUE from a non-zero position on a limited stream, expects the remaining count, and fails without the overflow guard.

### F14 minor: No test covers a failure to initialise the stream position, in read or in mark() (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:420-427` · Confidence: high

- Problem: The commit message claims initialisation is deferred so that the failure surfaces as a checked IOException, and the comment in mark() says mark() must not throw. Neither failure path ever runs in the suite.
- Evidence:
  - fact: Diff coverage of the full suite: BlobInputStream.java:425-426 (the catch that throws IOException) and 301-302 (the catch in mark()) are not executed.
- Reproducer:

  ```java
  // con has autocommit off; blob is a new large object of 4096 bytes, opened READWRITE and positioned at 0
  InputStream in = blob.getInputStream();
  try (Statement st = con.createStatement()) {
    assertThrows(SQLException.class, () -> st.execute("SELECT 1/0")); // every later server call now fails
  }
  in.mark(1);                               // must not throw
  assertThrows(IOException.class, in::read); // passes at head
  ```

- Retest: A test where the position query fails: mark() returns normally and the following read throws IOException; both catch blocks are executed.

### F15 minor: No test skips or positions successfully past 2 GiB, so the lo_lseek64 and lo_tell64 paths are unchecked (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:394-398` · Confidence: high

- Problem: The commits claim skip seeks with lo_lseek/lo_lseek64 and the initial position is read with lo_tell64. The only test beyond Integer.MAX_VALUE expects the seek to fail, so a wrong 64-bit seek or a 32-bit tell passes. Large objects are sparse, so a 3 GiB position costs nothing to test.
- Evidence:
  - fact: Diff coverage: line 397 is never executed to completion (only skipPastMax reaches it, and it throws).
  - fact: With SEEK_SET changed to SEEK_CUR on line 397, all 47 tests of BlobTest (jdbc2, jdbc4), Jdbc3BlobTest and LargeObjectManagerTest on PostgreSQL 18 pass.
  - fact: PIT leaves alive the mutants that always take `lo.tell()` (BlobInputStream.java:424) and that report no 64-bit support (LargeObject.java:356).
  - fact: Both tests below pass at the head. With SEEK_CUR the first fails: `expected: <3221225473> but was: <3221229569>`.
- Reproducer:

  ```java
  // con has autocommit off; blob is a new large object of 4096 bytes, opened READWRITE and positioned at 0
  // 1: skip past 2 GiB
  InputStream in = blob.getInputStream();
  in.read();
  assertEquals(3L << 30, in.skip(3L << 30));
  assertEquals(1 + (3L << 30), blob.tell64());

  // 2: initial position past 2 GiB
  blob.seek64(3L << 30, LargeObject.SEEK_SET);
  InputStream high = blob.getInputStream();
  assertEquals(-1, high.read());
  high.reset();
  assertEquals(3L << 30, blob.tell64());
  ```

- Retest: Tests (server 9.3+) that skip past Integer.MAX_VALUE after a read and check the resulting position, and that reset a stream created at a position past Integer.MAX_VALUE; they fail with SEEK_CUR on the skip path or with lo_tell used for the initial position.

### F16 nit: No test calls skip() or read() on a closed BlobInputStream (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:412-415` · Confidence: high

- Problem: skip() is a new entry point that must reject a closed stream, and the change rewords the message thrown there.
- Evidence:
  - fact: Diff coverage of the full suite: BlobInputStream.java:414 is not executed.
- Reproducer:

  ```java
  InputStream in = blob.getInputStream();
  in.close();
  assertThrows(IOException.class, () -> in.skip(1));
  ```

- Retest: A test asserting that skip(1) on a closed stream throws IOException.

### F18 nit: The `createMediumLargeObject` Javadoc uses `i` for the byte index, while in the body `i` is the block index that fills each block (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:652-654` · Confidence: high

- Evidence:
  - fact: `BlobTest.java`: the Javadoc says "byte {@code i} of every 1024-byte block equals the block index"; the body is `for (byte i = 0; i < 96; i++) { Arrays.fill(buf, i); blob.write(buf); }`.
- Proposed solution: Say that every byte of the n-th 1024-byte block equals n, for 96 blocks.
- Retest: The comment does not use `i` for a byte index.

### F19 nit: The Javadoc says the server version is "negotiated at connection startup", but the server reports it and nothing is negotiated (vocabulary)

`pgjdbc/src/main/java/org/postgresql/fastpath/Fastpath.java:58-59` · Confidence: high

- Evidence:
  - fact: Fastpath.java:58: `The value is negotiated at connection startup`; `server_version` arrives as a ParameterStatus message.
- Proposed solution: Say the server reports it at connection startup.
- Retest: The comment does not describe the version as negotiated.

### F20 nit: `supports64BitOffsets()` hard-codes `90300` instead of the repository's `ServerVersion.v9_3` (architecture)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:355-357` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/ServerVersion.java:29 defines `v9_3("9.3.0")`.
- Proposed solution: Compare with `ServerVersion.v9_3.getVersionNum()`.
- Retest: `supports64BitOffsets` refers to `ServerVersion.v9_3`.

### F21 nit: `skip()` repeats the `seek`/`seek64` choice that `reset()` already makes; move it into one private `seekTo(long)` (simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:393-398` · Confidence: high

- Evidence:
  - fact: BlobInputStream.java:322-326 (`reset`) and 394-398 (`skip`) both branch on `<= Integer.MAX_VALUE` to call `seek` or `seek64` with an absolute position.
- Retest: One method in BlobInputStream chooses between `seek` and `seek64`.

### F22 nit: `skip(n)` that ends exactly at the end of the buffer makes a seek round trip to the position the server is already at (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388` · Confidence: high

- Evidence:
  - fact: BlobInputStream.java:388 uses `buffer.length - bufferPosition > skipped`; with equality the else branch seeks to `targetPosition`, which equals the descriptor position.
  - fact: After one `read()` of a 100000-byte object, `skip(65535)` sends one function call at head.
- Suggestion:

  ```java
        if (buffer != null && buffer.length - bufferPosition >= skipped) {
  ```

- Retest: After one `read()`, `skip(65535)` sends no function call and the next `read()` returns the byte at offset 65536.

## Class C1: `mark()` performs a fallible position initialization

Root cause: `mark()` calls `getLo()`, which can throw, and treats every failure, a closed stream included, as a logged error that a later call will report.

### F7 minor: `mark()` on a closed stream now logs a SEVERE record with a stack trace, although its Javadoc says it has no effect (correctness, compatibility, telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:298-303` · Confidence: high

- Problem: An application sees an error record for a call that used to be silent.
- Evidence:
  - fact: `BlobInputStream.java:287`: "Marking a closed stream should not have any effect on the stream."
  - fact: `in.close(); in.mark(1);` logs nothing with the base classes and `SEVERE: Failed to set mark position` / `java.io.IOException: BlobInputStream is closed` at the head.
- Reproducer:

  ```java
  in.close();
  in.mark(1); // head: SEVERE log record; expected: nothing
  ```

- Proposed solution: Return from `mark` without logging when the stream is closed. For a real failure to read the position, log below SEVERE and include the large object OID.
- Retest: `close()` then `mark(1)`, on a stream never read and on one read first, logs nothing above FINE and does not throw.

### F17 nit: The comment in `mark` says the next read or reset surfaces the error and the mark stays unset, which does not hold after a recovery (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:296-297` · Confidence: high

- Evidence:
  - fact: `mark()` in an aborted transaction logs the failure; after a rollback to a savepoint, `read()` and `reset()` succeed and report nothing.
  - fact: `getLo()` sets `markPosition = absolutePosition` on that later successful initialization.
- Proposed solution: Say that the failure is only logged and that the next call retries reading the position.
- Retest: The comment claims neither that a later call must report the error nor that the mark stays unset.

## Needed to complete the review

- The text of issues #3144 and #3149 could not be collected (local review), so whether the change fixes what they report was judged from the commit messages only.
