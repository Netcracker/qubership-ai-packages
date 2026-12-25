# Review ledger: BlobInputStream: seek in skip() and reset relative to the LargeObject position

/var/tmp/eval-247/tmp/tmp.wOrwwPJ76v/repo · revision 070636d8653a912265d9d403d959eb659cfecc45

Result: REQUEST_CHANGES (4 major, 17 minor, 7 nit)
Axes run: correctness (single, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 313 lines (0%), scanned only: 0, shards/unread.md; coverage ran without the tests that need a server, and no mutation run), change-description (single, profile medium), naive-reader (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 127 lines (0%), scanned only: 0, shards/unread.md); skipped: security (the change touches no trust boundary, untrusted input, secret, or dependency), formats (no format a person writes by hand changed), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision record changed), family-sweep (no family qualified: the verified findings form no defect family); failed: measurements (diff coverage ran only on tests that need no server and reached no changed line; mutation testing was not run, because no runnable test reaches the change)
Not checked: The large object tests, the new ones included, were not run, because no PostgreSQL server was available. The findings about stream behavior come from runs of the real classes over an in-memory stand-in for the large object functions, so server errors, transaction aborts, and the lo_tell fallback before 9.3 were judged by reading; Whether the tests would notice a wrong edit of the changed code was checked with a few edits by hand only: automated mutation testing needs tests that run here, and those of the changed code need a server

## Class C1: `skip()` treats the end of the object as no boundary

Root cause: `skip()` bounds its target only by the stream's limit, on the reading that `InputStream.skip` permits counting bytes past the end, and the Javadoc and the commit message repeat that reading.

### F1 major: `skip()` ignores the end of the object: it counts bytes that do not exist, and `skip(Long.MAX_VALUE)` fails and aborts the transaction (correctness, reliability, compatibility, result-fidelity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-398` · Confidence: high

- Problem: Callers that worked with the inherited `skip()` break. `InputStream.skipNBytes` takes a truncated object for a complete one, a loop that skips until the result is 0 no longer ends at the end of the data, and draining a stream with `skip(Long.MAX_VALUE)` throws an `IOException`. Streams from `Blob.getBinaryStream()` are affected too.
- Evidence:
  - fact: BlobInputStream.java:381-384 clamps the target only to `limit`, which is `Long.MAX_VALUE` for a stream without a limit; line 397 then seeks there.
  - fact: On a 96 KiB object, `skip(1 << 20)` returns 98304 at the base and 1048576 at the head. `skip(Long.MAX_VALUE)` returns 98304 at the base and throws at the head. `skipNBytes(1 << 20)` throws `EOFException` at the base and returns normally at the head. `while (in.skip(1 << 20) > 0)` ends after 1 step at the base and was still running at a cap of 5000 at the head. With a limit of 200 KiB, `skip(1 << 20)` returns 204800 at the head. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: `java.io.InputStream.skip` Javadoc, JDK 21 and 25: "reaching end of file before {@code n} bytes have been skipped is only one possibility. The actual number of bytes skipped is returned." It allows a smaller count, not one that includes bytes past the end.
  - fact: The comment in `BlobTest.skipPastMax` (BlobTest.java:415) says: "seeking beyond the server maximum fails and aborts the transaction".
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". The open changelog section is 42.7.12.
  - fact: On a server older than 9.3, `skip(3L << 30)` on a 96 KiB object also fails, with `The fastpath function lo_lseek64 is unknown.` (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
- Reproducer:

  ```java
  // lo holds 96 KiB
  lo.getInputStream().skip(1 << 20);        // current: 1048576, expected: 98304
  lo.getInputStream().skipNBytes(1 << 20);  // current: returns, expected: EOFException
  lo.getInputStream().skip(Long.MAX_VALUE); // current: IOException, transaction aborted; expected: 98304
  ```

- Proposed solution: Bound the target by the end of the object as well as by the limit, and return the distance actually moved. When the target lies outside the buffer, a seek to `SEEK_END` and a tell find the end, with the 32-bit functions on servers before 9.3, so the number of round trips stays constant. The seek to the end moves the server position, so a failure after it must not leave the stream reading from there (see F3). `skipPastEnd` and `skipPastMax` assert the current behavior and need the new expected values.
- Retest: On a 96 KiB object, `skip(98305)`, `skip(1 << 20)`, `skip(Long.MAX_VALUE / 2)`, and `skip(Long.MAX_VALUE)` on a new stream each return 98304, a second `skip(1)` returns 0, and `SELECT 1` still succeeds in the same transaction. The same holds with a limit of 200 KiB. On a LargeObject positioned at 1024, `skip(Long.MAX_VALUE)` after one read returns 97279.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F4 major: The message of 070636d8 says the `InputStream.skip` contract permits counting bytes past the end, which it does not, and does not mention the callers this breaks (change-description)

no line · Confidence: high

- Problem: A reviewer or a later reader of the history takes a behavior break for a pure speedup.
- Evidence:
  - fact: Commit 070636d8: "later reads return -1 and the returned count still reflects the requested distance, as the InputStream.skip contract permits."
  - fact: `java.io.InputStream.skip` Javadoc, JDK 21 and 25: "The actual number of bytes skipped is returned." Only `java.io.FileInputStream.skip` says that the count "may include some number of bytes that were beyond the EOF of the backing file".
  - fact: The message mentions neither the smaller count that `skip` returned before nor the `IOException` that `skip(Long.MAX_VALUE)` now throws.
- Proposed solution: This paragraph describes the behavior that F1 asks to change, so rewrite it with F1 to say where `skip()` stops and what it returns. If F1 is deferred, this finding is deferred with it.
- Retest: The message states what `skip` returns when `n` exceeds the remaining bytes, as the code does it, and claims no permission that the `InputStream.skip` Javadoc does not give.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F5 minor: The `skip` Javadoc says the count reflects the requested distance, as `InputStream.skip` permits; that contract does not permit it, and a stream with a limit returns less (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:357-359` · Confidence: high

- Problem: A caller who follows the sentence and ignores the result computes a wrong position on a stream from `getInputStream(limit)` or `Blob.getBinaryStream(pos, length)`. The Javadoc never mentions the limit.
- Evidence:
  - fact: `java.io.InputStream.skip` Javadoc, JDK 21 and 25: "The actual number of bytes skipped is returned." The permission to count bytes past the end is in `java.io.FileInputStream.skip`.
  - fact: BlobInputStream.java:381-384 sets `targetPosition = limit` when the target is past the limit, and `skipWithLimit` asserts `assertEquals(1022L, bis.skip(1024));`.
- Proposed solution: Rewrite the paragraph, and the `@throws` clause about the maximum size, with F1: the text then says that `skip` stops at the end of the object or at the limit of the stream, whichever comes first. If F1 is deferred, this finding is deferred with it.
- Retest: The Javadoc states what `skip` does at the limit of the stream and at the end of the object, both as the code does it, and attributes no permission to `InputStream.skip` that its Javadoc does not give.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

## Findings without a class

### F2 major: A very large limit overflows when the stream starts past offset 0, so the stream is empty (correctness, compatibility, tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:429-430` · Confidence: high

- Problem: Any limit above `Long.MAX_VALUE - absolutePosition` becomes negative. `Blob.getBinaryStream(2, Long.MAX_VALUE)`, a usual way to ask for everything from a position, silently returns no data where it used to return the rest of the object.
- Evidence:
  - fact: With the LargeObject at 4096 of a 96 KiB object, the first `read()` with a limit of `Long.MAX_VALUE` or `Long.MAX_VALUE - 3` returns the byte there at the base and -1 at the head; with a limit of 10 both return the byte. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: PgBlob.java:28-33 seeks to `pos - 1` and passes `length` unchecked to `subLO.getInputStream(length)`.
  - fact: The tests that combine an offset and a limit, `getBinaryStreamWithBoundaries` and `getBinaryStreamWithBoundaries2` in jdbc4/BlobTest.java, use only a limit of 10.
- Reproducer:

  ```java
  // blob holds more than one byte
  InputStream is = blob.getBinaryStream(2, Long.MAX_VALUE);
  is.read(); // current: -1, expected: the second byte of the blob
  ```

- Proposed solution: Add the reproducer as a test with the fix.
- Suggestion:

  ```java
        // The constructor limit is relative to the initial position; -1, or a limit that would
        // overflow, means no limit
        limit = limit == -1 || limit > Long.MAX_VALUE - absolutePosition
            ? Long.MAX_VALUE : limit + absolutePosition;
  ```

- Retest: On a LargeObject positioned at 4096 of a 96 KiB object, `getInputStream(Long.MAX_VALUE)` and `getInputStream(Long.MAX_VALUE - 3)` both return the bytes from there to the end. `Blob.getBinaryStream(2, Long.MAX_VALUE)` returns everything from the second byte.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F3 major: A failed seek in `reset()` or `skip()` drops the read-ahead buffer, so the next read silently returns bytes from the wrong position (intent-scope, correctness, reliability, tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:319-327` · Confidence: medium

- Problem: The server position is already past the buffered bytes, while `absolutePosition` still names the first unread one. A caller that recovers with `ROLLBACK TO SAVEPOINT` and goes on reading loses the rest of the buffer, up to 512 KiB, without an error. For `reset()` this is a regression: the base kept the buffer until the seek had succeeded.
- Evidence:
  - fact: BlobInputStream.java:320 (commit 1df1cb85) and :392 (commit 070636d8) set `buffer = null;` before the seek, and neither catch block restores the position.
  - fact: 96 KiB object, one `read()`, then a `reset()` whose seek fails, then `read()`: the base returns the byte at offset 1, the head the byte at offset 65536. After a failed `skip(1000000)` the head also returns the byte at offset 65536. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: The comment at line 319 and the message of 1df1cb85 justify the order: "so a failed seek cannot leave stale buffered data behind". The buffered bytes are not stale: they are the bytes at `absolutePosition`, which a failed seek does not change.
  - fact: No test makes the seek in `reset()` fail; with the buffer dropped after the seek instead, the bodies of the new tests still pass on the stub.
  - inference: PostgreSQL keeps a descriptor opened before the savepoint, with its position, after a rollback to that savepoint. This was not run, since no server was available.
- Reproducer:

  ```java
  // con.setAutoCommit(false); lo holds 96 KiB, the byte at offset p is p / 1024
  InputStream is = lo.getInputStream();
  is.read();
  Savepoint sp = con.setSavepoint();
  assertThrows(SQLException.class, () -> con.createStatement().execute("SELECT 1/0"));
  assertThrows(IOException.class, is::reset); // or () -> is.skip(80_000)
  con.rollback(sp);
  is.read(); // current: 64 (offset 65536), expected: 0 (offset 1)
  ```

- Proposed solution: Drop the buffer only once the seek has succeeded, next to the assignment of `absolutePosition`, in both methods. Remove the comment at line 319 and the last paragraph of the message of 1df1cb85, and cover the case with a test.
- Retest: A test reads one byte, makes the seek of `reset()` fail, and reads again: the read returns the byte at offset 1 or throws, and never returns a later byte. The same holds for a `skip()` out of the buffer whose seek fails, and after two reads instead of one (offset 2).

### F6 minor: The Javadoc of `skip` does not say what a zero or negative `n` does (naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:361-362` · Confidence: high

- Problem: `InputStream.skip` leaves negative values to the subclass, so a caller cannot tell whether this stream goes back, throws, or ignores the call.
- Evidence:
  - fact: BlobInputStream.java:371-374 returns 0 for `n <= 0`; only the inline comment there says so.
  - fact: `java.io.InputStream.skip` Javadoc, JDK 21 and 25: "Subclasses may handle the negative value differently."
- Proposed solution: Say in `@param n` or `@return` that a zero or negative `n` skips nothing and returns 0.
- Retest: The Javadoc of `skip` states the result for `n <= 0`.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F7 minor: The `reset()` Javadoc still says that an unmarked stream moves "to the beginning", but it now returns to where the stream started in the LargeObject (comments, least-surprise)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:308-309` (outside the diff) · Confidence: high

- Problem: For a LargeObject that was seeked before the stream was opened, this reads as offset 0, the behavior the change removes.
- Evidence:
  - fact: BlobInputStream.java:309: `called on this input stream. NB: If mark is not called we move to the beginning.`
  - fact: BlobInputStream.java:424-431 sets `markPosition` to the position the LargeObject has at the first use of the stream, and `markResetWithInitialOffset` expects `reset()` after `blob.seek(4)` to return to offset 4.
- Proposed solution: Replace the sentence with: `If mark was not called, the stream returns to the position the LargeObject had when the stream was first used.`
- Retest: The Javadoc of `reset()` names the starting position of the stream, not the beginning of the object, for a stream without a mark.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F8 minor: "byte i of every 1024-byte block equals the block index" describes a different fill from the one `createMediumLargeObject` writes (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:652-654` · Confidence: high

- Problem: Every byte of a block holds the block index, so a test that reads one byte learns the block it is in, not the exact byte. A reader who checks an expected value such as 65 has to open the loop to find the rule.
- Evidence:
  - fact: BlobTest.java:664-667: `for (byte i = 0; i < 96; i++) { Arrays.fill(buf, i); blob.write(buf); }`
- Suggestion:

  ```java
     * Creates a large object big enough to require several read buffers, filled so that every byte
     * of the 1024-byte block number {@code i}, counted from 0, equals {@code i}. This lets the skip
     * tests assert the block they land in.
  ```

- Retest: The comment describes the bytes that the helper writes, and claims no more precision than they give.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F9 minor: The skip error gives the distance without a unit and marks the position with an invented `@`, where the read error says `position: {1}` (vocabulary, naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:401-402` · Confidence: high

- Evidence:
  - fact: Rendered for `skip(1000000)` after one read of large object 16409: `Can not skip stream for large object 16,409 by 1,000,000 (currently @1)`.
  - fact: BlobInputStream.java:143 and :236: `Can not read data from large object {0}, position: {1}, buffer size: {2}`.
- Proposed solution: For the same input the message becomes: `Can not skip 1,000,000 bytes in large object 16,409, position: 1`.
- Suggestion:

  ```java
                GT.tr("Can not skip {0} bytes in large object {1}, position: {2}",
                    n, loId, currentPosition),
  ```

- Retest: The rendered message of a failed skip names the distance in bytes and labels the position in words, with no `@`.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F10 minor: The error for a failed position lookup does not name the large object, unlike the read, skip, reset, and close errors (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:426` · Confidence: high

- Problem: An application that streams several large objects cannot tell from the message which one failed. At the base, a first read that failed for the same reason named the OID.
- Evidence:
  - fact: BlobInputStream.java:426: `throw new IOException("Failed to initialize BlobInputStream position", e);`
  - fact: BlobInputStream.java:143, :236, :266, :330, and :401 pass the OID to `GT.tr`.
- Proposed solution: For OID 16409 the message, formatted like its siblings, becomes: `Can not determine the position of large object 16,409`.
- Suggestion:

  ```java
          throw new IOException(
              GT.tr("Can not determine the position of large object {0}", lo.getLongOID()),
              e);
  ```

- Retest: When `tell64()` or `tell()` fails, the message of the resulting `IOException` contains the OID of the large object.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F11 minor: `mark()` on a closed stream now logs a SEVERE record with a stack trace, where it used to do nothing (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:294-305` · Confidence: high

- Problem: `java.util.logging` prints SEVERE by default, so a harmless call puts an error in the application's log. The record names no large object. For the other cause, a failed position lookup, the next operation on the stream reports the error to the caller anyway.
- Evidence:
  - fact: BlobInputStream.java:287: `<p>Marking a closed stream should not have any effect on the stream.</p>`
  - fact: `close()` followed by `mark(1)`: the base prints nothing; the head prints `SEVERE: Failed to set mark position` and `java.io.IOException: BlobInputStream is closed` with a stack trace. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: The other log calls in the `largeobject` and `fastpath` packages use FINE and FINEST (LargeObjectManager.java:134, Fastpath.java:138 and :160).
- Reproducer:

  ```java
  InputStream is = lo.getInputStream();
  is.close();
  is.mark(1); // current: SEVERE record with a stack trace, expected: no effect
  ```

- Proposed solution: Return without logging when the stream is closed. For a failed position lookup, log no higher than FINE and include the OID, or drop the record.
- Retest: `mark()` after `close()` emits no log record. A failed position lookup in `mark()` emits nothing above FINE, and the next `read()` throws an `IOException`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F12 minor: Every stream now makes an extra round trip for `lo_tell64` before its first read, even if it is only read (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:418-424` · Confidence: high

- Problem: The cost falls on every reader of small large objects, also on those that never call `mark`, `reset`, or `skip`, and for streams from `Blob` the driver has just set the position itself.
- Evidence:
  - fact: Calls made by one `read()` on a new stream: `loread` at the base, `lo_tell64` and `loread` at the head. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: AbstractBlobClob.java:129-130 calls `subLO.seek(0, LargeObject.SEEK_SET)` and then `subLO.getInputStream()`; PgBlob.java:28-33 does the same with `pos - 1`.
  - inference: Each fastpath call waits for its response, so 10000 small objects over a link with 1 ms latency take about 10 s longer.
- Proposed solution: A stream that is only read must not look the position up. Reading and the limit need only the distance from the start, so the lookup can wait until `reset()` or `skip()` needs an absolute target, where the start is the position the server reports minus the bytes already fetched. Passing the known position in from `Blob` also works for those streams, but `PgBlob` is in another package, so it would need a new public member.
- Retest: Reading a stream from `Blob.getBinaryStream()` and from `Blob.getBinaryStream(pos, length)` to the end, without `mark`, `reset`, or `skip`, issues no `lo_tell` or `lo_tell64` call, and `markResetWithInitialOffset` still passes.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F13 minor: `skip()` repeats the choice between the 32-bit and the 64-bit seek that `reset()` already has (simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:392-398` · Confidence: high

- Problem: The two copies must agree on which function to call and on when the buffer and the position change; both have the defect of F3 today.
- Evidence:
  - fact: BlobInputStream.java:320-327 and :392-398 both clear the buffer and call `lo.seek` up to `Integer.MAX_VALUE` and `lo.seek64` above it; they differ only in the target variable.
- Proposed solution: Move the choice and the state update into one private method that takes the target position, and keep the two error messages at the callers.
- Retest: `BlobInputStream` chooses between `seek` and `seek64` for an absolute target in one place, used by both `reset()` and `skip()`.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F14 minor: `CHANGELOG.md` has no entry for the `reset()` fix or for the new `skip()` (change-description, change-reach)

no line · Confidence: high

- Problem: A user who hit the wrong `reset()` position finds nothing in the release notes. `Blob.getBinaryStream(pos, length)` seeks before it creates the stream, so the fix also reaches users of the plain JDBC API.
- Evidence:
  - fact: The diff changes four files, and `CHANGELOG.md` is not one of them. Its open section `## [42.7.12] (2026-xx-xx)` has `### Added`, `### Changed`, and `### Fixed`.
  - fact: Earlier commits on the branch, such as 9506e54 and 7c981cd, add their entry in the same commit.
- Proposed solution: Add to 42.7.12 a *Fixed* entry for issue #3149 and a *Changed* entry for issue #3144. The second describes `skip()` as merged, so write it after F1 is settled.
- Retest: The 42.7.12 section has an entry for the `reset()` fix and one for the `skip()` change, and both match the code.

### F15 minor: The tests of a skip inside the read buffer pass when the skip lands on the wrong byte (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:350-357` · Confidence: high

- Problem: All 1024 bytes of a block hold the same value, so an off-by-one in the branch that advances `bufferPosition` would return wrong data to callers with the tests green.
- Evidence:
  - fact: Only `skip(1024)` in `skip` and in `skipWithInitialOffset`, and the last skip in `skipWithLimit`, stay in the buffer. The first two read one byte of a uniform block; the last one lands on the limit, where any position reads -1.
  - fact: With `bufferPosition += (int) skipped - 1;` at BlobInputStream.java:390, the bodies of all new skip and mark/reset tests still pass; a case with distinct neighboring bytes fails with `expected: <11> but was: <10>`. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
- Reproducer:

  ```java
  // '/test-file.xml' starts with "<?xml version"
  InputStream bis = blob.getInputStream();
  assertEquals('<', bis.read());
  assertEquals(2L, bis.skip(2));
  assertEquals('m', bis.read()); // passes at the head; fails when the skip is off by one
  ```

- Proposed solution: Add a case for this branch on data whose neighboring bytes differ.
- Retest: A test fails when the branch of `skip()` that stays in the buffer advances `bufferPosition` by `skipped - 1`, and also when it advances by `skipped + 1`.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F16 minor: No test makes the lookup of the initial position fail, the case the lazy initialization and the catch in `mark()` exist for (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:296-303` · Confidence: high

- Problem: If `mark()` started to throw, or a read continued from offset 0 after the failure, no test would notice.
- Evidence:
  - fact: Commit 1df1cb85: "The initialisation is deferred out of the constructor so the failure surfaces as a checked IOException."
  - fact: No test calls `mark()` before the first read, and none closes the LargeObject under a stream (searched pgjdbc/src/test).
  - fact: `tell64()` calls `checkClosed()` first (LargeObject.java:342), so a LargeObject closed before the first use makes the lookup fail without a fake.
- Reproducer:

  ```java
  InputStream bis = blob.getInputStream();
  blob.close();
  bis.mark(4); // must not throw
  assertThrows(IOException.class, bis::read);
  ```

- Retest: A test closes the LargeObject before the first use of its stream and asserts that `mark()` returns normally and that the following `read()` throws an `IOException`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F17 minor: No test covers the overflow guard in `skip()`, such as `skip(Long.MAX_VALUE)` on a limited stream (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-384` · Confidence: high

- Problem: Without `targetPosition < 0`, that call returns a wrong count and moves the stream back to offset 0.
- Evidence:
  - fact: With `|| targetPosition < 0` removed, the bodies of all new skip and mark/reset tests still pass, and the reproducer's skip returns 9223372036854775807. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: `skipPastMax` uses `Long.MAX_VALUE / 2` from position 1, which does not overflow.
- Reproducer:

  ```java
  InputStream bis = blob.getInputStream(100); // the object is longer than 100 bytes
  assertEquals(0, bis.read());
  assertEquals(99L, bis.skip(Long.MAX_VALUE)); // passes at the head, fails without the guard
  assertEquals(-1, bis.read());
  ```

- Retest: A test skips `Long.MAX_VALUE` from a non-zero position on a limited stream and asserts the remaining count; it fails when the sum of position and distance is allowed to overflow.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F18 minor: No test skips successfully to a position above `Integer.MAX_VALUE` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:409-420` · Confidence: high

- Problem: The only test that reaches `seek64` expects it to fail, so the boundary between the 32-bit and the 64-bit seek is unchecked.
- Evidence:
  - fact: With the condition at BlobInputStream.java:394 changed to `targetPosition <= Integer.MAX_VALUE + 1L`, the bodies of all new skip and mark/reset tests still pass, and `skip(1L << 31)` throws an `IOException`. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
  - fact: `largeLargeObject` (BlobTest.java:536) already creates an object of `Integer.MAX_VALUE + 1024` bytes with `truncate`, without writing the data.
- Reproducer:

  ```java
  blob.truncate64((1L << 31) + 1024); // opened READWRITE
  InputStream bis = blob.getInputStream();
  assertEquals(1L << 31, bis.skip(1L << 31));
  assertEquals(1L << 31, blob.tell64());
  ```

- Proposed solution: Use an object that is really longer than 2^31 bytes, so that the case also holds once `skip()` stops at the end of the object (F1).
- Retest: A test on 9.3 or newer skips to position 2^31 inside a longer object and asserts where the LargeObject is; it fails when that position goes through the `int` seek.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F19 minor: No test calls `reset()` after a `skip()` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:345-358` · Confidence: high

- Problem: `skip()` is a new way to move between `mark()` and `reset()`, in the buffer and by a seek, and no test shows that the mark survives either.
- Evidence:
  - fact: The only `reset()` calls on a large object stream are in `markResetStream` and `markResetWithInitialOffset`, which move with `read()` only (searched pgjdbc/src/test).
  - fact: Both forms of the case pass at the head. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
- Reproducer:

  ```java
  assertEquals(0, bis.read());
  bis.mark(1);
  bis.skip(10);               // in the buffer; repeat with 64 * 1024, which leaves it
  bis.reset();
  assertEquals(1, blob.tell());
  assertEquals(0, bis.read());
  ```

- Retest: Tests mark, skip, reset, and check the position for a skip that stays in the buffer and for one that leaves it.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F20 minor: No test checks that `skip()` transfers no data, which is the purpose of the change (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:382-392` · Confidence: high

- Problem: A later change that reads the skipped bytes and returns the same count would leave the tests green, and the commit gives no measurement.
- Evidence:
  - fact: Commit 070636d8: "Override skip(long) to seek with lo_lseek/lo_lseek64, making the cost independent of the distance."
  - fact: The bodies of `skip`, `skipToEnd`, `skipWithInitialOffset`, and `skipWithLimit` also pass with the base `BlobInputStream`, which reads and discards. For `skip(90000)` the base fetches 98304 bytes and the head 0. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
- Reproducer:

  ```java
  InputStream bis = blob.getInputStream(); // a 96 KiB object
  assertEquals(80_000L, bis.skip(80_000));
  assertEquals(80_000, blob.tell()); // 98304 when the bytes are read and discarded
  ```

- Proposed solution: Assert the position of the LargeObject right after a skip that leaves the buffer, before any read.
- Retest: A test fails when `skip()` fetches the skipped bytes, or the pull request states the measured transfer or time before and after.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F21 minor: Five of the new tests leave a 96 KiB large object in the test database on every run (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:659-670` · Confidence: high

- Evidence:
  - fact: The helper returns the OID and inserts no row into `testblob`, the only place `tearDown` looks for objects to unlink: `SELECT lo_unlink(lo) FROM testblob where id != 'l1'` (BlobTest.java:113).
  - fact: `tearDown` first calls `con.setAutoCommit(true)`, which commits the open transaction (PgConnection.java, `setAutoCommit`). `skip`, `skipToEnd`, `skipPastEnd`, `skipWithInitialOffset`, and `skipWithLimit` do not roll back; `skipPastMax` does.
- Proposed solution: Insert the OID into `testblob` in the helper, as `uploadFile` does, so that the existing cleanup removes it.
- Retest: After `BlobTest` runs, `pg_largeobject_metadata` holds no more rows than before.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F22 nit: `markResetWithInitialOffset` checks two independent cases, so a failure of the first hides the second (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:331-339` · Confidence: high

- Problem: `reset()` without a mark and `reset()` to a mark can break separately, and the name does not say which did.
- Evidence:
  - fact: With the base `BlobInputStream` the body stops at line 333 with `expected: <108> but was: <60>` and never reaches the case with a mark, which starts at line 335. (Run with the real `BlobInputStream` over an in-memory stub of the large object functions; no PostgreSQL server was available.)
- Proposed solution: Make them two tests, each on a LargeObject positioned at 4.
- Retest: The reset without a mark and the reset to a mark each have a test of their own that fails on the base commit.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F23 nit: The names `skip`, `skipBackwards`, `skipToEnd`, `skipPastEnd`, and `skipPastMax` do not say what the stream should do (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:360-361` · Confidence: high

- Problem: The failure report shows only the name and two numbers, and for a negative distance or one past the end the expected outcome is not obvious.
- Evidence:
  - fact: BlobTest.java:346, 361, 383, 395, and 411. The assertions carry no message.
- Proposed solution: Put the outcome in the name, such as `skipOfNegativeCountDoesNotMove`. Once F1 is settled, `skipPastEndStopsAtEnd` fits the test of a skip past the end.
- Retest: The name of each skip test states the scenario and its expected result, as the test asserts it.
- Introduced by: 070636d8653a912265d9d403d959eb659cfecc45

### F24 nit: The comment on the `lo_tell` fallback repeats the Javadoc of `supports64BitOffsets` (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:423-424` · Confidence: high

- Evidence:
  - fact: BlobInputStream.java:423: `// lo_tell64 requires PostgreSQL 9.3+, so fall back to lo_tell on older servers`
  - fact: LargeObject.java:349-350: `Reports whether the server supports the 64-bit large object functions {@code lo_tell64} and {@code lo_lseek64}, added in PostgreSQL 9.3.`
- Suggestion:

  ```java
          this.absolutePosition = lo.supports64BitOffsets() ? lo.tell64() : lo.tell();
  ```

- Retest: The version rule for `lo_tell64` is stated once, at `supports64BitOffsets`.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

### F25 nit: The Javadoc of `Fastpath.getServerVersionNum` omits that the result is 0 when the version cannot be parsed (comments)

`pgjdbc/src/main/java/org/postgresql/fastpath/Fastpath.java:61-63` · Confidence: high

- Problem: The method is public and recommended for choosing functions by version, and with 0 every such check selects the old function.
- Evidence:
  - fact: Fastpath.java:64 returns `executor.getServerVersionNum()`, whose Javadoc (QueryExecutor.java:513-514) says: "If the version could not be parsed, zero is returned."
- Proposed solution: Add the zero case to `@return`, or link `QueryExecutor#getServerVersionNum()` for it.
- Retest: The Javadoc states or links the result for an unknown version.
- Introduced by: 6b8ead354887381df6c2339da6bc29ecaa4300f1

### F26 nit: The server version is reported by the server at startup, not "negotiated" (vocabulary)

`pgjdbc/src/main/java/org/postgresql/fastpath/Fastpath.java:58-59` · Confidence: high

- Problem: In the PostgreSQL protocol, negotiation concerns the protocol version, so the sentence suggests that the value may be lower than the actual server version.
- Evidence:
  - fact: Fastpath.java:58: `<p>The value is negotiated at connection startup, so reading it costs no round-trip. Use it to`
  - fact: QueryExecutorImpl.java:3201-3202 stores the value the server sends for the `server_version` parameter: `} else if ("server_version".equals(name)) {` / `setServerVersion(value);`.
- Suggestion:

  ```java
     * <p>The server reports the value at connection startup, so reading it costs no round-trip. Use
     * it to pick between fastpath functions that exist only on newer servers, such as
     * {@code lo_tell64}.</p>
  ```

- Retest: The Javadoc does not describe the server version as negotiated.
- Introduced by: 6b8ead354887381df6c2339da6bc29ecaa4300f1

### F27 nit: `supports64BitOffsets` compares with the literal 90300 instead of `ServerVersion.v9_3` (architecture)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:356` · Confidence: high

- Evidence:
  - fact: ServerVersion.java:29 declares `v9_3("9.3.0")`, and ConnectionFactoryImpl.java:1085 compares the same way with it: `if (dbVersion < ServerVersion.v12.getVersionNum()) {`.
  - fact: AbstractBlobClob.java:52 has the same literal: `support64bit = conn.haveMinimumServerVersion(90300);`.
- Retest: `supports64BitOffsets` takes the 9.3 version number from `ServerVersion`.
- Introduced by: 6b8ead354887381df6c2339da6bc29ecaa4300f1

### F28 nit: The lock assertion in `getLo()` also passes when another thread holds the lock (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:416` · Confidence: high

- Problem: The assertion misses an unguarded call exactly when two threads use the stream. All current callers hold the lock.
- Evidence:
  - fact: BlobInputStream.java:416: `assert lock.isLocked();`. `ResourceLock` extends `ReentrantLock`, which provides `isHeldByCurrentThread()`.
- Suggestion:

  ```java
      assert lock.isHeldByCurrentThread();
  ```

- Retest: The assertion fails when the calling thread does not hold the lock, also while another thread holds it.
- Introduced by: 1df1cb85ec1394d3d737096901a6d8a635a4ce4a

## Needed to complete the review

- How a real PostgreSQL server behaves after a rejected seek (transaction abort, descriptor and position after ROLLBACK TO SAVEPOINT) was not observed, since no server was available; it can change the reach of the failed-seek and skip-past-the-end findings.
- The text of issues #3144 and #3149 was not available; it can show whether the change does everything they ask.
