# Review ledger: BlobInputStream: reset relative to the LargeObject position, and skip by seeking

local:repo@070636d8653a912265d9d403d959eb659cfecc45 · revision 070636d8653a912265d9d403d959eb659cfecc45

Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 313 lines (0%), scanned only: 0, shards/unread.md (counted from a copy of the coverage file with its missing section heading added)), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), measurements (cribro on :postgresql: 37 of 43 changed lines executed by the full suite on PostgreSQL 18; 20 of 37 mutants killed by the large object tests; large object tests also run on 9.1); skipped: security (the change touches no trust boundary, secret, dependency, or parsing of untrusted input), formats (no hand-written configuration format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed), family-sweep (no family qualified: first round, and no two findings share a property and its sites); failed: none

## Class C1: Seek and buffer bookkeeping in `skip()` and `reset()`

Root cause: Each method does its own seek and drops the buffer before it knows that the seek succeeded, so the stream position and the server position can part.

### F1 major: A failed seek in `skip()` or `reset()` drops the buffer but keeps the old position, so the next read silently returns bytes from the wrong offset (correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:391-405` · Confidence: high

- Problem: After a buffered read, the server position is ahead of the stream position by the unread part of the buffer. When the buffer is dropped and the seek fails, those bytes are lost. The caller can read on after `ROLLBACK TO SAVEPOINT`; on servers older than 9.3 a skip past 2 GiB fails in the driver, so no rollback is needed.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:392 (`skip`) and pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:320 (`reset`) run `buffer = null;` before the seek; `absolutePosition` is assigned only after it succeeds (lines 406 and 327).
  - fact: Run on PostgreSQL 18.7 and 9.1.24, with the reproducer's sequence: after a failed `skip(70000)` or a failed `reset()`, the next `read()` returns 64, the byte at offset 65536. For `reset()`, the base 40b6b0718 returns 0, the right byte: it cleared the buffer only after the seek succeeded.
  - fact: Run on PostgreSQL 9.1.24: `read()`, then `skip(3000000000L)` fails with `The fastpath function lo_lseek64 is unknown.`; with no rollback, the next `read()` returns 64.
  - fact: The commit message of 1df1cb85 gives the reason "so a failed seek cannot leave stale buffered data behind", but until the seek succeeds the buffer matches `absolutePosition`.
  - fact: BlobTest passes with the buffer cleared before or after the seek, so no test covers a failed seek followed by a read.
- Reproducer:

  ```java
  // 96 KiB object, 1024-byte block i filled with (byte) i
  InputStream in = blob.getInputStream();
  assertEquals(0, in.read()); // fills the 64 KiB buffer
  Savepoint sp = con.setSavepoint();
  assertThrows(SQLException.class, () -> stmt.execute("SELECT 1/0"));
  assertThrows(IOException.class, () -> in.skip(70000)); // same with in.reset()
  con.rollback(sp);
  assertEquals(0, in.read()); // current: 64 (offset 65536), expected: 0 (offset 1)
  ```

- Proposed solution: In both methods, drop the buffer only after the seek succeeds: a failed `lo_lseek` leaves the server position unchanged, so the kept buffer still matches it. Change the comment at line 319, which gives the opposite reason, and add a regression test for each method.
- Retest: On an object that needs several buffers: `read()`, a savepoint, a failing statement, then `skip(70000)`, which throws, and a rollback to the savepoint; the next `read()` and `read(byte[])` return data from offset 1. The same holds with `reset()` as the failing call. A test covers both methods and fails at the reviewed head.

### F14 minor: `skip()` repeats the choice between `seek` and `seek64`, and the buffer handling around it, that `reset()` already has (simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:392-398` · Confidence: high

- Problem: The two copies must agree on when the 64-bit function is used and on what happens to the buffer when the seek fails.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:322-326 and :394-398 differ only in the target: `markPosition` against `targetPosition`.
  - fact: Both discard the buffer before the seek and set `absolutePosition` after it (lines 320-327 and 392-406), so both have the defect of F1.
- Proposed solution: One private method takes the target position, seeks, and then updates `buffer` and `absolutePosition`; the fix of F1 then has one place. The callers keep their own error messages. If F1 is deferred, this is deferred with it.
- Retest: One place in `BlobInputStream` chooses between `seek` and `seek64`, and both `skip()` and `reset()` use it.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

## Class C2: `skip()` past the end of the large object

Root cause: `skip()` bounds its target by the stream's limit only, never by the end of the object, and the Javadoc and the commit message justify the result with a contract that does not permit it.

### F3 major: `skip` no longer stops at the end of the large object: it reports bytes that do not exist, and `skip(Long.MAX_VALUE)` throws and aborts the transaction (correctness, compatibility, reliability, result-fidelity, least-surprise)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-386` · Confidence: high

- Problem: Callers that skip to the end with a large count, loop until `skip` returns 0, or detect a truncated object from a short count worked before and now break. `InputStream.skipNBytes` past the end returns normally instead of throwing `EOFException`.
- Evidence:
  - fact: The target is bounded only by `limit` (line 381), which is `Long.MAX_VALUE` for a stream without a limit.
  - fact: Run on a 98304-byte object on PostgreSQL 18.7: `skip(Long.MAX_VALUE)` returns 98304 at the base; at the head it throws, caused by `ERROR: invalid large object seek target: 9223372036854775807`, and the next statement fails with SQLState 25P02.
  - fact: Same object, on 18.7 and 9.1.24: `skip(1 << 20)` returns 98304 at the base and 1048576 at the head; `skipNBytes(1 << 20)` throws `EOFException` at the base and returns normally at the head.
  - fact: Same object, on both servers: `while (in.skip(8192) > 0)` ends after 12 calls at the base; at the head it was still running when stopped after 1000 calls. With `skip(1 << 30)` the loop ends in an `IOException`.
  - fact: On PostgreSQL 9.1.24, `skip(3L << 30)` returns 98304 at the base and fails at the head with `The fastpath function lo_lseek64 is unknown.`
  - fact: `InputStream.skip` Javadoc, JDK 27: "reaching end of file before {@code n} bytes have been skipped is only one possibility. The actual number of bytes skipped is returned."
  - fact: With the target bounded by the position after a seek to `SEEK_END`, all these calls give the base's results on both servers; in BlobTest only `skipPastEnd` and `skipPastMax`, which assert the current behavior, fail.
- Reproducer:

  ```java
  // 96 KiB object, a new stream for each call
  in.skip(Long.MAX_VALUE); // current: IOException, transaction aborted; expected: 98304
  in.skip(1 << 20);        // current: 1048576; expected: 98304
  in.skipNBytes(1 << 20);  // current: returns normally; expected: EOFException
  ```

- Proposed solution: When the target lies outside the buffer, bound it by the end of the object as well as by `limit`: seek to `SEEK_END`, read the position (with the 64-bit functions where `supports64BitOffsets()`), seek to the smaller of the two, and return the distance moved, which is 0 where the stream is already at or past the end. The cost still does not grow with `n`. The first seek moves the server position, so if a later step fails, the stream has to seek back to its own position before it next reads from the server; otherwise F1 returns. `skipPastEnd` and `skipPastMax` change with this.
- Retest: On a 98304-byte object without a stream limit, `skip(Long.MAX_VALUE)` returns 98304, the next `skip(1)` returns 0, `read()` returns -1, and `SELECT 1` in the same transaction succeeds, on 9.3+ and on an older server. After one `read()`, `skip(1 << 20)` returns 98303. `getInputStream(5000000).skip(Long.MAX_VALUE)` returns 98304. `skipNBytes(1 << 20)` on a new stream throws `EOFException`. On a stream created at offset 200000, past the end, `skip(10)` returns 0.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F4 major: The `skip` Javadoc and the commit message say the `InputStream.skip` contract permits counting bytes past the end, but it does not (comments, change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:357-362` · Confidence: high

- Problem: A caller who trusts `@return the actual number of bytes skipped` counts bytes that do not exist, and an upgrading user reads a changed result as an optimization the contract allows.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:358-359: "the skipped count still reflects the requested distance, as the {@link InputStream#skip(long)} contract permits."
  - fact: Commit 070636d8: "later reads return -1 and the returned count still reflects the requested distance, as the InputStream.skip contract permits". It names no changed result for `skip(Long.MAX_VALUE)` or `skipNBytes`.
  - fact: `InputStream.skip` Javadoc, JDK 27, permits only "some smaller number of bytes" and says "The actual number of bytes skipped is returned."
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java, `skipPastEnd`: `skip(1024 * 1024)` on a 96 KiB object returns 1048576.
- Proposed solution: The text follows F3: once `skip` stops at the end, the paragraph and the commit message state that rule. If F3 is deferred, the claim about the contract comes out of both, and the commit message lists the changed results as a break.
- Retest: The Javadoc paragraph, `@return`, and the commit message give the value `skip` returns when `n` exceeds the bytes left, that value matches a run on a 96 KiB object, and neither text attributes a count larger than the bytes left to the `InputStream` contract.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

## Findings without a class

### F2 major: A large `limit` overflows when the large object is not at position 0, so the stream is empty (correctness, compatibility, comments, intent-scope)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:430` · Confidence: high

- Problem: `Blob.getBinaryStream(pos, Long.MAX_VALUE)` with `pos > 1`, a natural way to ask for the rest of a blob, worked before. The caller now gets the end of the stream on the first read, with no error, so the data is silently lost.
- Evidence:
  - fact: `limit + absolutePosition` becomes negative, and `read()` returns -1 where `absolutePosition >= limit` (line 109).
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgBlob.java:28-33 seeks to `pos - 1` and passes `length` unchecked as the limit.
  - fact: Run on PostgreSQL 18.7 and 9.1.24, at the base and at the head: the first `read()` of `getBinaryStream(2049, Long.MAX_VALUE)` returns 2, the right byte, and now -1. `seek(2048)` followed by `getInputStream(limit)` gives the same for the limits `Long.MAX_VALUE`, `Long.MAX_VALUE - 1`, and `Long.MAX_VALUE - 1000`.
  - fact: Run on both servers: `skip(10)` on such a stream returns 10 at the base and 9223372036854775807 at the head.
  - fact: benchmarks/src/jmh/java/org/postgresql/benchmark/largeobject/LargeObjectRead.java:123 passes `Long.MAX_VALUE` as "no limit".
- Reproducer:

  ```java
  // 96 KiB object, 1024-byte block i filled with (byte) i
  InputStream in = blob.getBinaryStream(2049, Long.MAX_VALUE);
  in.read(); // current: -1, expected: 2
  ```

- Suggestion:

  ```java
        limit = limit == -1 || limit > Long.MAX_VALUE - absolutePosition
            ? Long.MAX_VALUE : limit + absolutePosition;
  ```

- Retest: On an object whose byte at offset 2048 is 2, `getBinaryStream(2049, Long.MAX_VALUE).read()` and `getBinaryStream(2049, Long.MAX_VALUE - 1000).read()` return 2, and `skip(10)` on a new stream of each kind returns 10.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F5 major: No test fails if `skip()` reads and discards the bytes, or seeks when the target is already in the buffer (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388-398` · Confidence: high

- Problem: The cost of `skip()` is the purpose of the override, and the tests assert only the returned count and the next byte.
- Evidence:
  - fact: Commit 070636d8 claims "making the cost independent of the distance" and "Skips that stay within the current buffer advance the buffer pointer without a round-trip."
  - fact: With a loop before the seek that calls `lo.read(65536)` over the whole skipped distance, BlobTest passes: `./gradlew :postgresql:test --tests '*jdbc2.BlobTest'` on PostgreSQL 18.
  - fact: With the condition at line 388 replaced by `false`, so that every skip seeks, BlobTest passes, and the reproducer fails with `expected: <65536> but was: <1025>`.
- Reproducer:

  ```java
  @Test
  void skipWithinTheBufferDoesNotSeek() throws Exception {
    LargeObjectManager lom = ((PGConnection) con).getLargeObjectAPI();
    long loid = createMediumLargeObject();

    try (LargeObject blob = lom.open(loid, LargeObjectManager.READ)) {
      InputStream bis = blob.getInputStream();
      assertEquals(0, bis.read()); // fetches the first 64 KiB
      assertEquals(1024L, bis.skip(1024));
      // passes at head; if line 388 always seeks, the position is 1025
      assertEquals(64 * 1024, blob.tell(), "server position after an in-buffer skip");
    }
  }
  ```

- Proposed solution: For a skip past the buffer, count the read calls, for example with a `LargeObject` subclass in a test of the `org.postgresql.largeobject` package that overrides `read(int)`.
- Retest: One test fails when an in-buffer skip issues a seek, and one fails when a skip past the buffer reads the skipped bytes.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F6 major: No test positions or skips a stream successfully beyond 2 GiB, so the `lo_tell64` and `lo_lseek64` paths are unverified (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:394-398` · Confidence: high

- Problem: The only test that goes there, `skipPastMax`, expects the seek to fail, so it also passes when the 64-bit seek is wrong.
- Evidence:
  - fact: Commit 070636d8 claims a seek "with lo_lseek/lo_lseek64", and 1df1cb85 an initial position from "lo_tell64, or lo_tell on servers older than 9.3".
  - fact: With `SEEK_SET` changed to `SEEK_CUR` at line 397, BlobTest passes on PostgreSQL 18, and the reproducer fails with `expected: <42> but was: <-1>`.
  - fact: With line 424 changed to call `lo.tell()` always, BlobTest passes. A test that calls `blob.seek64(3L << 30, SEEK_SET)` before `getInputStream()`, reads, resets, and reads again passes at the head and fails with that change.
  - fact: Large objects are sparse, so neither test writes 3 GiB.
- Reproducer:

  ```java
  @Test
  @EnabledForServerVersionRange(gte = "9.3")
  void skipReachesAByteBeyond2GiB() throws Exception {
    LargeObjectManager lom = ((PGConnection) con).getLargeObjectAPI();
    long loid = createMediumLargeObject();
    long far = 3L << 30;
    try (LargeObject blob = lom.open(loid, LargeObjectManager.WRITE)) {
      blob.seek64(far, LargeObject.SEEK_SET);
      blob.write(new byte[]{42});
    }

    try (LargeObject blob = lom.open(loid, LargeObjectManager.READ)) {
      InputStream bis = blob.getInputStream();
      assertEquals(0, bis.read());
      assertEquals(far - 1, bis.skip(far - 1));
      // passes at head; fails if line 397 uses SEEK_CUR
      assertEquals(42, bis.read());
    }
  }
  ```

- Proposed solution: Add the reproducer, and a read, reset, read sequence on a stream whose `LargeObject` starts beyond 2 GiB, both for 9.3 and newer.
- Retest: A skip to a written byte beyond 2 GiB is tested and fails with `SEEK_CUR` at the 64-bit seek; a stream created beyond 2 GiB is tested through `reset()` and fails when the initial position is read with `lo_tell`.

### F7 major: No test makes the first use of the stream fail on the server, so neither the checked `IOException` nor the non-throwing `mark()` is verified (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:422-427` · Confidence: high

- Problem: The commit moves the position lookup out of the constructor for this failure alone, and `mark()` has a catch block written for it.
- Evidence:
  - fact: Commit 1df1cb85: "The initialisation is deferred out of the constructor so the failure surfaces as a checked IOException."
  - fact: JaCoCo coverage of the full `:postgresql:test` run lists BlobInputStream.java lines 301, 302, 414, 425, and 426 as not executed.
  - fact: With line 426 changed to throw `IllegalStateException`, BlobTest passes on PostgreSQL 18, and the reproducer fails.
- Reproducer:

  ```java
  @Test
  void aFailedPositionLookupIsReportedByReadAndNotByMark() throws Exception {
    LargeObjectManager lom = ((PGConnection) con).getLargeObjectAPI();
    long loid = createMediumLargeObject();

    LargeObject blob = lom.open(loid, LargeObjectManager.READ);
    InputStream bis = blob.getInputStream();
    try (Statement stmt = con.createStatement()) {
      // aborts the transaction, so lo_tell64 fails
      assertThrows(SQLException.class, () -> stmt.execute("SELECT 1/0"));
    }
    bis.mark(1); // must not throw
    assertThrows(IOException.class, bis::read);
    con.rollback();
  }
  ```

- Proposed solution: Line 414, the closed stream, is not executed either; `mark()` and `skip()` on a closed stream belong beside the reproducer.
- Retest: In a transaction aborted before the stream is first used, a test asserts that `mark()` returns normally and that `read()` throws `IOException`; a test covers `mark()` and `skip()` on a closed stream.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F8 minor: The `skip` Javadoc does not say that a skip stops at the stream's limit, or that a zero or negative `n` returns 0 (naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:361-362` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:362: "@return the actual number of bytes skipped, which may be zero"; the comment never mentions the limit.
  - fact: Lines 371-374 return 0 for `n <= 0`, and lines 381-384 stop at `limit`. `BlobTest.skipWithLimit` asserts that `skip(1024)` returns 1022 at the limit.
- Retest: The Javadoc of `skip` states the result for a zero or negative `n` and for a skip that would cross the stream's limit.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F9 minor: The `reset` Javadoc still says an unmarked stream moves "to the beginning", but it now returns to where the stream started (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:308-309` (outside the diff) · Confidence: high

- Problem: For a stream created from a `LargeObject` that was already positioned, a reader takes "the beginning" for the start of the object, the behavior this change removes.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:309: "NB: If mark is not called we move to the beginning."
  - fact: Line 431 sets `markPosition` to the initial position. `BlobTest.markResetWithInitialOffset` seeks to 4, and `reset()` without a mark returns to offset 4; at the base it went to offset 0, as the text says.
- Proposed solution: Say that without a mark the stream returns to the position the `LargeObject` had when the stream was first used.
- Retest: The Javadoc of `reset` names the initial position of the stream, not the beginning, as the target without a mark.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F10 minor: `mark()` logs a SEVERE record with a stack trace for a closed stream, and for errors the caller gets anyway (compatibility, telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:296-303` · Confidence: high

- Problem: An application gets an error in its default log output for a harmless call. For a failed position lookup, the next `read()` or `reset()` throws, so the record is a second report, and it does not name the large object.
- Evidence:
  - fact: Run: `mark(1)` after `close()` logs `SEVERE: Failed to set mark position` with `java.io.IOException: BlobInputStream is closed` and its stack trace; at the base it logs nothing.
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:287: "Marking a closed stream should not have any effect on the stream."
  - fact: Run: `mark(1)` in an aborted transaction logs the same SEVERE record, and the next `read()` throws `Failed to initialize BlobInputStream position`.
- Reproducer:

  ```java
  in.close();
  in.mark(1); // current: SEVERE "Failed to set mark position" with a stack trace; expected: no record
  ```

- Proposed solution: Return silently when the stream is closed, and leave a failed lookup to the next `read()` or `reset()`. If a record is kept for diagnosis, log it at `FINE` with the large object's OID.
- Retest: `mark()` on a closed stream, whether or not it was read before, and `mark()` in an aborted transaction emit no record at WARNING or above and throw nothing; the `read()` after the latter still throws `IOException`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F11 minor: Every stream now costs an extra `lo_tell` round trip, even if it is only read from start to end (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:418-427` · Confidence: high

- Problem: Code that reads one small blob per row pays one more network round trip per row, and the commit message does not state this cost.
- Evidence:
  - fact: Run with a `LargeObject` that counts calls: reading a stream to its end sends one `lo_tell64` at the head and none at the base, and one `lo_tell` on PostgreSQL 9.1.
  - inference: With 1 ms of network latency, reading 10000 small blobs takes about 10 s longer.
- Proposed solution: A plain read needs no absolute position. Count positions and the limit from the start of the stream, and look up the server position only before the first seek: that position minus the bytes received so far is the origin.
- Retest: Reading a `LargeObject` stream to its end without `mark`, `reset`, or `skip` sends no `lo_tell` or `lo_tell64`, with and without a limit, and `markResetWithInitialOffset` still passes.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F12 minor: "Failed to initialize BlobInputStream position" does not name the large object that failed (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:426` · Confidence: high

- Problem: The first `read()` now fails with this message where it used to name the object, so a reader with several open objects cannot tell which one failed.
- Evidence:
  - fact: In an aborted transaction, the first `read()` fails at the base with `Can not read data from large object 16,575, position: 0, buffer size: 65,536`, and at the head with `Failed to initialize BlobInputStream position`.
  - fact: The other messages of this class that wrap a server error use `GT.tr` and include the OID (lines 143, 236, 266, 330, 401).
- Proposed solution: For large object 16,575 the message then reads `Can not read the current position of large object 16,575`.
- Suggestion:

  ```java
          throw new IOException(
              GT.tr("Can not read the current position of large object {0}", lo.getLongOID()),
              e);
  ```

- Retest: When the server rejects the first `read()` of a stream, the message of the `IOException` contains the large object's OID; so does the message when the first call is `reset()` or `skip()`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F13 minor: The `skip` error message writes the position as `(currently @0)`, a notation no other driver message uses (vocabulary, naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:400-403` · Confidence: high

- Evidence:
  - fact: Rendered for `skip(70000)` after one `read()` in an aborted transaction: `Can not skip stream for large object 17,185 by 70,000 (currently @1)`.
  - fact: The read message in the same class spells the position out: `Can not read data from large object {0}, position: {1}, buffer size: {2}` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:143).
- Proposed solution: The message then reads `Can not skip 70,000 bytes in large object 17,185, position: 1`.
- Suggestion:

  ```java
            throw new IOException(
                GT.tr("Can not skip {0} bytes in large object {1}, position: {2}",
                    n, loId, currentPosition),
                e);
  ```

- Retest: The message of a failed `skip()` names both the current position and the requested distance in words.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F15 minor: No test covers the overflow guard in `skip()`, such as `skip(Long.MAX_VALUE)` on a limited stream (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-384` · Confidence: high

- Problem: After at least one byte is read, the sum overflows, and without the guard the call seeks to a negative position.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:382 claims the case: "guard against overflow when n is close to Long.MAX_VALUE".
  - fact: With `|| targetPosition < 0` removed, BlobTest passes on PostgreSQL 18, and the reproducer fails with `expected: <2047> but was: <9223372036854775807>`.
- Reproducer:

  ```java
  @Test
  void skipOfLongMaxValueStopsAtTheLimit() throws Exception {
    LargeObjectManager lom = ((PGConnection) con).getLargeObjectAPI();
    long loid = createMediumLargeObject();

    try (LargeObject blob = lom.open(loid, LargeObjectManager.READ)) {
      InputStream bis = blob.getInputStream(2048);
      assertEquals(0, bis.read());
      // passes at head; throws IOException without the guard
      assertEquals(2047L, bis.skip(Long.MAX_VALUE));
      assertEquals(-1, bis.read());
    }
  }
  ```

- Retest: A test skips `Long.MAX_VALUE` from a non-zero position on a limited stream and fails when the overflow check is removed.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F16 minor: `createMediumLargeObject()` leaves a 96 KiB large object in the test database for each test that commits (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:659-670` · Confidence: high

- Problem: Repeated runs against one database accumulate orphans.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:111-113: `tearDown()` runs `con.setAutoCommit(true)`, which commits, and then `SELECT lo_unlink(lo) FROM testblob where id != 'l1'`; the helper adds no row to `testblob`.
  - fact: One rerun of BlobTest on PostgreSQL 18 raised `select count(*) from pg_largeobject_metadata` from 51 to 56. Five tests use the helper and commit; `skipPastMax` rolls back.
- Proposed solution: Insert the new OID into `testblob`, where `tearDown()` already looks, or roll the transaction back in these tests.
- Retest: The row count of `pg_largeobject_metadata` is the same before and after a BlobTest run.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F17 minor: `skip()` and `skipWithLimit()` in BlobTest each chain two scenarios under a name that states no outcome (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:345-358` · Confidence: high

- Problem: A failure of the first skip hides the result of the second, and the report `BlobTest > skip()` does not say whether the skip inside the buffer or the one past it broke.
- Evidence:
  - fact: `skip()` checks a skip inside the 64 KiB buffer (line 353) and then one past it (line 355). `skipWithLimit()` (lines 447-460) checks a skip that ends before the limit and then one clamped to it. Each takes its own branch in `BlobInputStream.skip`.
- Proposed solution: Give each scenario its own test, named for its outcome, such as `skipWithinTheBufferLandsOnTheTargetByte` and `skipPastTheLimitReturnsTheRemainingCount`.
- Retest: With the in-buffer and the past-buffer branches both broken, the report shows two failed tests whose names tell the branches apart; the same holds for the skips before and past the limit.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F18 minor: The `createMediumLargeObject` comment says tests can assert the exact byte they land on, but the data identifies only the 1024-byte block (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:652-654` · Confidence: high

- Problem: A skip that lands a few bytes off inside a block still passes, and the comment tells a maintainer that such an error is caught.
- Evidence:
  - fact: The helper calls `Arrays.fill(buf, i)` for each block `i`, so all 1024 bytes of a block are equal, and `i` is the block index, not a byte offset.
- Suggestion:

  ```java
     * Creates a large object big enough to require several read buffers. Every byte of the
     * 1024-byte block with index {@code i} equals {@code i}, so the skip tests can assert which
     * block they land in.
  ```

- Retest: The comment claims no more precision than the data gives, or the data distinguishes neighboring bytes.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F19 minor: CHANGELOG.md has no entry for the `reset()` fix and the new `skip()` behavior (change-description, docs-pages)

no line · Confidence: medium

- Problem: Users who hit #3144 or #3149 will not find the change in the release notes.
- Evidence:
  - fact: `git diff --stat 40b6b071...070636d8` lists four Java files and no `CHANGELOG.md`.
  - fact: CHANGELOG.md:5 has an open `## [42.7.12] (2026-xx-xx)` section with hand-written entries, and commits 9506e54 and 7c981cd changed the file together with their code.
  - fact: CONTRIBUTING.md says release notes "are created manually"; it does not require an entry per change.
- Proposed solution: Add an entry under `### Fixed` for #3149 and one under `### Added` or `### Changed` for #3144 that states what `skip()` returns at the end of the object.
- Retest: The 42.7.12 section of CHANGELOG.md describes both changes and cites #3149 and #3144.

### F20 nit: A skip that ends exactly at the end of the buffer sends a seek the server does not need (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388` · Confidence: high

- Evidence:
  - fact: After `loread`, the server position is already at the end of the buffer, and both read methods handle a fully consumed buffer (lines 115 and 192).
  - fact: Run on PostgreSQL 18.7 and 9.1.24: `read()` then `skip(65535)` sends one seek at the head and none with `>=`; the next read returns the byte at offset 65536 in both cases, and BlobTest passes with `>=`.
- Suggestion:

  ```java
        if (buffer != null && buffer.length - bufferPosition >= skipped) {
  ```

- Retest: With a 65536-byte buffer loaded, `read()` followed by `skip(65535)` sends no `lo_lseek`, and the next read returns the byte at offset 65536.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F21 nit: The lock assertion in `getLo()` passes when another thread holds the lock (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:416` · Confidence: high

- Problem: It misses a caller that forgot to take the lock exactly when there is contention.
- Evidence:
  - fact: `ResourceLock` extends `ReentrantLock`, whose `isLocked()` reports whether any thread holds the lock; `isHeldByCurrentThread()` reports the calling thread.
  - fact: Every current caller of `getLo()` takes the lock first, so no path fails today.
- Suggestion:

  ```java
      assert lock.isHeldByCurrentThread();
  ```

- Retest: The assertion fails for a thread that does not hold the lock while another thread holds it.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F22 nit: The comment on `absolutePosition` does not say that it differs from the server position of the `LargeObject` it is read from (naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:33-37` · Confidence: high

- Problem: While a buffer is held, the server position is ahead of this field. A maintainer who takes the two for the same can drop the buffer without a seek and lose data.
- Evidence:
  - fact: The base comment was only "The absolute position."; the change adds that `getLo()` "reads it lazily from the LargeObject on first use", which suggests that the two are the same.
  - fact: Lines 120-132: `lo.read(nextBufferSize)` moves the server position by a whole buffer, while `absolutePosition++` moves by one byte.
- Proposed solution: Define the field as the offset, from the start of the large object, of the next byte the stream returns, and say that the server position is ahead of it while `buffer` holds unread bytes.
- Retest: The comment on the field distinguishes the stream's position from the server-side position of the `LargeObject`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

## Needed to complete the review

- The text of issues #3144 and #3149 was not available, so the change was judged against its commit messages. If #3144 records a decision that skipping past the end of the object is wanted, F3 and F4 need to be weighed against it.
