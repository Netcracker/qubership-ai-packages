# Review ledger: BlobInputStream: seek in skip(), reset relative to the LargeObject position, expose server version

local:repo@070636d8653a912265d9d403d959eb659cfecc45 · revision 070636d8653a912265d9d403d959eb659cfecc45

Result: REQUEST_CHANGES (5 major, 12 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 1 of 313 lines (under 1%), scanned only: 0, shards/unread.md; coverage and mutation reports name no unchecked line because no BlobTest method ran without a server), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), measurements (cribro; no PostgreSQL server, so no BlobTest method executed: 0 of 43 changed lines covered, all 37 mutants unreached), family-sweep (D1 (skip target) swept; root-cause finding F2); skipped: security (no trust boundary, secret, dependency or untrusted input changed), formats (no hand-written format changed), helm-charts (no chart), agent-instructions (no instructions or decision records changed); failed: none
Not checked: No PostgreSQL server was available, so none of the BlobTest methods ran. The server's rejection of an oversized seek target, the aborted transaction that follows, whether a large object position survives ROLLBACK TO SAVEPOINT, and behavior against a real server older than 9.3 are unconfirmed; the runs cited in the findings used stand-ins for the server; The text of issues #3144 and #3149 could not be read, so whether the change does all they ask was not checked

## Class C1: skip() does not bound its target on every side

Root cause: BlobInputStream#skip takes its target from position + n cut only at an unchecked stream limit, with no single computation that bounds it by the current position, the resolved limit and the object's end (F2).

### F1 major: A large stream limit on an already-positioned LargeObject overflows, so the stream reads as empty and skip() rewinds the object and returns a huge count (compatibility,correctness,intent-scope)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:430` · Confidence: high

- Problem: It happens when the limit exceeds Long.MAX_VALUE minus the position, for example getInputStream(Long.MAX_VALUE), or Blob#getBinaryStream(pos, Long.MAX_VALUE) with pos > 1, used to mean "to the end". The sum wraps negative: read() returns -1 with no error, and skip(5) seeks behind the starting position and reports a count near Long.MAX_VALUE. These calls returned data before the change.
- Evidence:
  - fact: BlobInputStream.java:430: `limit = limit == -1 ? Long.MAX_VALUE : limit + absolutePosition;`
  - fact: Run with a stubbed Fastpath (no server), 100-byte object at position 4, getInputStream(Long.MAX_VALUE): at the base read() returns byte 4 and skip(5) returns 5; at the head read() returns -1 and skip(5) returns 9223372036854775807.
  - fact: PgBlob.java:28-33 seeks a copy of the LargeObject to pos - 1 and returns `subLO.getInputStream(length)`, so the JDBC call reaches this line with a non-zero position.
  - fact: Run with a stubbed Fastpath (no server), position 4, getInputStream(Long.MAX_VALUE).skip(5): the negative target takes the `targetPosition <= Integer.MAX_VALUE` branch at BlobInputStream.java:394-395, `(int)` truncates it, and the object is sought to offset 3. `absolutePosition` is left negative, so the next getLo() (line 418) reads the position again and adds the limit a second time.
- Reproducer:

  ```java
  lo.seek(4);
  InputStream in = lo.getInputStream(Long.MAX_VALUE);
  in.read(); // current: -1; expected: byte 4 of the object
  // on a fresh stream at position 4:
  in.skip(5); // current: returns Long.MAX_VALUE and seeks to offset 3; expected: 5
  ```

- Suggestion:

  ```java
        limit = limit == -1 || limit > Long.MAX_VALUE - absolutePosition
            ? Long.MAX_VALUE : limit + absolutePosition;
  ```

- Retest: On a LargeObject positioned at 4, streams created with limit Long.MAX_VALUE and Long.MAX_VALUE - 1 both read the byte at offset 4 first, and skip(5) then returns 5.

### F2 major: skip() bounds its target only by the stream limit, so skip(Long.MAX_VALUE), which used to run to the end of the stream, now throws IOException and aborts the transaction (compatibility,correctness,reliability,intent-scope)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-398` · Confidence: high

- Problem: On a stream without a limit, or with a limit above the server's maximum large object size, a target past the server's maximum large object size is sent to lo_lseek64, which the server rejects. The inherited skip() returned the number of bytes left, so skip(Long.MAX_VALUE) as "discard the rest" worked. Before PostgreSQL 9.3 any target above Integer.MAX_VALUE fails too, since lo_lseek64 does not exist there.
- Evidence:
  - fact: BlobInputStream.java:380-384 sets the target to `limit`, which is Long.MAX_VALUE without a limit, when `position + n` overflows; line 397 passes it to `lo.seek64`.
  - fact: The Javadoc added at BlobInputStream.java:363-364 says skip() throws when the target exceeds the maximum the server accepts, and BlobTest.skipPastMax asserts that skip(Long.MAX_VALUE / 2) throws and leaves the transaction in IN_FAILED_SQL_TRANSACTION.
  - fact: Run with a stubbed Fastpath that rejects offsets above the server maximum: at the base skip(Long.MAX_VALUE) on a 100-byte object returns 100; at the head it throws IOException.
  - fact: Run with a stub reporting server 9.2: the failure is caused by `The fastpath function lo_lseek64 is unknown.`
  - inference: A real server would reject Long.MAX_VALUE as it does Long.MAX_VALUE / 2 in that test; no server was available.
  - fact: BlobInputStream.java:380-386 computes `absolutePosition + n`, replaces it by `limit` only when above it or negative, and derives `skipped` from it. No line reads the size of the object.
  - fact: Run with a stubbed Fastpath (no server): getInputStream(1L << 50).skip(Long.MAX_VALUE) sends a seek to 1125899906842624, far past the end of the 100-byte object; the base returns 100.
  - fact: LargeObject#size64() (LargeObject.java:383) and size() (line 368) return the size of the object and seek back to the position they started from.
- Reproducer:

  ```java
  InputStream in = lo.getInputStream();   // 100-byte object
  in.skip(Long.MAX_VALUE);
  // base: returns 100
  // head: IOException "Can not skip stream for large object ..."; transaction aborted
  ```

- Proposed solution: Compute the target in one private method of BlobInputStream, and take both the seek and the returned count from it: max(position, min(position + n without overflow, resolved limit, end of object)). Ask for the end (lo.size64(), or lo.size() before 9.3, which both restore the server position) only when the target lies beyond the buffered bytes, and resolve the limit without overflow in getLo(). This costs extra round trips and drops the past-end count that commit 070636d states, so the Javadoc, skipPastEnd and skipPastMax change with it. A seek can still fail for other reasons, and the buffer must then survive it (F4).
  
  Places that decide the target or the count:
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:371 (n <= 0, already right)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:424 (initial position, already right)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:430 (limit resolution)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:381 (target)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:386 (count)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388 (move within the buffer, already right)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:394 (32-bit or 64-bit seek)
  - pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:399 (failed seek, F4)
  - pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:287 (seek), :303 (seek64), :355 (supports64BitOffsets), :432, :445, :460 (getInputStream), all already right
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgBlob.java:33 (getBinaryStream(pos, length), already right)
  - pgjdbc/src/main/java/org/postgresql/jdbc/AbstractBlobClob.java:129 (getBinaryStream(), already right)
- Retest: On a small object with no stream limit, skip(Long.MAX_VALUE), and after one read() skip(1L << 43), return without an exception, the next read() returns -1, and SELECT 1 then succeeds in the same transaction. The same holds for a stream created with limit 1L << 50. On a 9.2 server skip(1L << 31) does not throw.

### F3 major: skip() past the end counts bytes that do not exist, so skipNBytes() no longer throws EOFException on a short object (compatibility,result-fidelity,correctness)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:380-386` · Confidence: high

- Problem: On Java 12+, InputStream.skipNBytes relies on skip() to report how far it got, so a caller that uses it to detect truncated data gets no error. A loop such as `while (in.skip(8192) > 0)` on a stream without a limit no longer ends. The commit message states the new count but not these effects.
- Evidence:
  - fact: Run with a stubbed Fastpath, 100-byte object: skip(1000) returns 100 at the base and 1000 at the head; skipNBytes(1000) throws EOFException at the base and returns at the head.
  - fact: JDK 25 InputStream#skipNBytes: "If end of stream is reached before the stream is at the desired position, then an {@code EOFException} is thrown."
  - fact: BlobTest.skipPastEnd asserts that skip(1024 * 1024) on a 96 KiB object returns 1048576, and a further skip(1024) returns 1024.
- Reproducer:

  ```java
  InputStream in = lo.getInputStream();   // 100-byte object
  in.skipNBytes(1000); // base: EOFException; head: returns normally
  ```

- Proposed solution: The change proposed in F2, stopping skip() at the end of the object, resolves this. If F2 is deferred, this is deferred with it. If the past-end count is meant to stay, CHANGELOG.md has to announce it as a break, with what it does to skipNBytes() and how a caller detects the end of data.
- Retest: Either skipNBytes(1000) on a 100-byte object throws EOFException, without a limit and with a limit above 1000, or CHANGELOG.md states the new results of skip() and skipNBytes() and how to detect the end of data.

### F21 minor: skip() on a stream with a negative limit other than -1 moves backwards and returns a negative count, or seeks to a negative offset and throws (correctness)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:383` · Confidence: high

- Problem: getInputStream(long) and Blob#getBinaryStream(pos, length) pass a negative value through unchecked. Such a stream reads as empty, and skip() returned 0 before the change; now the large object moves backwards, or the server is sent a negative offset, which would abort the transaction.
- Evidence:
  - fact: BlobInputStream.java:430 computes `limit + absolutePosition` for any limit other than -1; lines 381-383 then set `targetPosition = limit` without comparing it with `absolutePosition`.
  - fact: PgBlob.java:33 returns `subLO.getInputStream(length)` with no check of `length`.
  - fact: Run with a stubbed Fastpath that rejects negative offsets (no server): at position 4, limit -3, skip(10) returns -3 and seeks to 1; at position 0, limit -5, skip(1) seeks to -5 and throws IOException. With the base BlobInputStream each such skip() returns 0 and sends no seek. With the suggested line each returns 0 and the position stays.
  - inference: A real server rejects a negative lo_lseek target with an error that aborts the transaction.
- Reproducer:

  ```java
  lo.seek(4);
  InputStream in = lo.getInputStream(-3);
  in.skip(10); // base: 0; head: -3, and lo is moved to offset 1
  ```

- Suggestion:

  ```java
          targetPosition = Math.max(limit, absolutePosition);
  ```

- Retest: skip(10) returns 0 and does not move the LargeObject backwards on getInputStream(-3) with the object positioned at 4, and skip(1) returns 0 without an exception on getInputStream(-5) at position 0.

## Findings without a class

### F4 major: A failed seek in skip() or reset() drops the read buffer, so later reads silently jump over the buffered bytes (reliability,intent-scope,correctness)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:391-406` · Confidence: high

- Problem: The server position is already past the buffered bytes, while the stream still counts from the old position. It matters where the stream stays usable after the failure: before PostgreSQL 9.3, where the driver rejects lo_lseek64 without reaching the server, or after a rollback to a savepoint. Up to a whole buffer (512 KiB by default) is skipped. reset() did not do this before this change.
- Evidence:
  - fact: BlobInputStream.java:392 sets `buffer = null` before the seek, and `absolutePosition` changes only on success. Line 320 does the same in reset(); at the base, reset() cleared the buffer after the seek.
  - fact: Run with a stub reporting server 9.2: after one read(), a failed skip() was followed by a read() that returned the byte at offset 65536 instead of offset 1.
  - inference: After a server-side seek error and ROLLBACK TO SAVEPOINT the descriptor would keep its position, with the same result; not run against a server.
- Reproducer:

  ```java
  // server older than 9.3, 200000-byte object
  in.read();                  // byte 0; buffers 64 KiB
  in.skip(3_000_000_000L);    // IOException: lo_lseek64 is unknown
  in.read();                  // current: byte at offset 65536; expected: byte at offset 1
  ```

- Proposed solution: Drop the buffer only after the seek succeeds, in both skip() and reset() (lines 319-327), so that a failed seek leaves the stream as it was. The buffered bytes still match the position the stream reports. The comment at line 319 and the sentence about it in the message of commit 1df1cb8 change with it.
- Retest: With a LargeObject whose seek throws without moving, after read() and then a failing skip() past the buffer, the next read() returns the byte at offset 1; the same after a failing reset().

### F5 major: No test combines a stream limit with a seeked LargeObject, so making the limit relative to the initial position is unverified (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:429-430` · Confidence: high

- Problem: Commit 1df1cb8 claims that the limit is now relative to the LargeObject position, which Blob#getBinaryStream(pos, length) depends on. Dropping `+ absolutePosition` would cut such a stream short, and no test would fail.
- Evidence:
  - fact: The tests that seek before opening the stream (markResetWithInitialOffset, skipWithInitialOffset) pass no limit; skipWithLimit passes one and starts at offset 0.
  - fact: BlobTest scenarios replayed against the head classes with an in-memory Fastpath (no server) all passed with `limit + absolutePosition` replaced by `limit`.
- Reproducer:

  ```java
  blob.seek(1024);
  InputStream bis = blob.getInputStream(2048);
  assertEquals(2048, bis.skip(4096)); // without '+ absolutePosition': 1024
  assertEquals(-1, bis.read());
  ```

- Retest: A test with a non-zero initial position and a limit exists, and fails when the limit is treated as an absolute position.

### F6 minor: CHANGELOG.md has no entry for the mark/reset fix, the new skip() behavior, or the public Fastpath#getServerVersionNum (change-description,docs-pages)

no line · Confidence: high

- Evidence:
  - fact: `git diff 40b6b07...070636d` changes four Java files and not CHANGELOG.md.
  - fact: The [42.7.12] section of CHANGELOG.md is open, and commits such as 9506e54 and 7c981cd add their entry in the same commit.
- Proposed solution: Add entries under [42.7.12]: Added for Fastpath#getServerVersionNum, Changed for skip() (it seeks; its behavior past the end and its errors), Fixed for mark/reset on an already-positioned LargeObject (#3149).
- Retest: The [42.7.12] section describes the skip() behavior change, the mark/reset fix, and the new public method.

### F7 minor: mark() on a closed stream now logs a SEVERE record with a stack trace, although its Javadoc says it has no effect (correctness,compatibility,telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:298-303` · Confidence: high

- Problem: A harmless call that was silent now writes an error-level record to the host's log. For a real failure to read the position, SEVERE is too high for a call that continues, and the record names no large object.
- Evidence:
  - fact: BlobInputStream.java:287: "Marking a closed stream should not have any effect on the stream."
  - fact: BlobInputStream.java:302: `LOGGER.log(Level.SEVERE, "Failed to set mark position", e);`
  - fact: Run at the head: close(); mark(1) logs SEVERE "Failed to set mark position" with `java.io.IOException: BlobInputStream is closed`; at the base it logs nothing.
- Reproducer:

  ```java
  in.close();
  in.mark(1); // base: silent; head: SEVERE record with stack trace
  ```

- Proposed solution: Return without logging when the stream is closed. For a failed position read, log below SEVERE with the message `Failed to set the mark position of large object 16401` and the exception attached.
- Retest: close() followed by mark(1) emits no log record; a mark() whose position read fails emits a record below SEVERE that names the large object OID.

### F8 minor: Every BlobInputStream now makes an extra lo_tell round trip before its first read, even if mark, reset and skip are never used (performance,simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:418-432` · Confidence: high

- Problem: Reading one small large object per row goes from four fastpath calls per object (lo_open, loread, the empty loread, lo_close) to five.
- Evidence:
  - fact: read() calls getLo(), which on first use runs `lo.tell64()` or `lo.tell()` (BlobInputStream.java:424).
  - fact: Run with a subclassed in-memory LargeObject: one read() on a new stream called tell64 once.
  - inference: The count of four calls before the change follows from read() stopping on an empty loread.
- Proposed solution: Do not query the position on the read path: count bytes from where the stream started, and convert to object positions, or seek with SEEK_CUR, only when mark, reset or skip needs it. The limit then has to be checked against the relative count.
- Retest: Reading a new BlobInputStream to the end without mark, reset or skip sends no lo_tell or lo_tell64, and markResetWithInitialOffset and the skip tests still pass.

### F9 minor: The error for a failed initial position read names no large object and is not translated (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:425-427` · Confidence: high

- Problem: With several large objects open, the user cannot tell which one failed.
- Evidence:
  - fact: BlobInputStream.java:426: `throw new IOException("Failed to initialize BlobInputStream position", e);`
  - fact: The read, reset, skip and close errors of the class use `GT.tr(... large object {0} ...)` with the OID.
- Proposed solution: The message becomes `Can not read the current position of large object 16401`.
- Suggestion:

  ```java
        } catch (SQLException e) {
          throw new IOException(
              GT.tr("Can not read the current position of large object {0}",
                  String.valueOf(lo.getLongOID())), e);
        }
  ```

- Retest: The message of the exception thrown when the initial position cannot be read contains the large object OID.

### F10 minor: The new skip error writes the position as "(currently @16)", a notation users do not know (vocabulary)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:401-402` · Confidence: high

- Evidence:
  - fact: Run with a subclassed in-memory LargeObject: the message renders as `Can not skip stream for large object 1 by 4,611,686,018,427,387,903 (currently @16)`.
  - fact: The sibling messages write `to position {1}` (BlobInputStream.java:330) and `position: {1}` (line 143).
- Proposed solution: The message becomes, for example, `Can not skip 4,611,686,018,427,387,903 bytes from position 16 in large object 1`.
- Suggestion:

  ```java
                GT.tr("Can not skip {1} bytes from position {2} in large object {0}",
                    loId, n, currentPosition),
  ```

- Retest: The rendered message names the position in words and contains no `@`.

### F11 minor: The skip() Javadoc does not say that a stream with a limit stops at the limit and returns less than n (naive-reader)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:359` · Confidence: high

- Problem: A caller of getInputStream(limit) or Blob#getBinaryStream(pos, length) can read "the skipped count still reflects the requested distance" as skip(n) == n, which does not hold past the limit.
- Evidence:
  - fact: BlobInputStream.java:381-383 sets `targetPosition = limit` when `targetPosition > limit`.
  - fact: BlobTest.skipWithLimit asserts `assertEquals(1022L, bis.skip(1024));`.
- Suggestion:

  ```java
     * distance, as the {@link InputStream#skip(long)} contract permits. A stream created with a limit
     * skips no further than that limit, and returns the smaller count.</p>
  ```

- Retest: The skip() Javadoc states what skip(n) does and returns when n reaches past the stream's limit.

### F12 minor: The createMediumLargeObject Javadoc says byte i of every block equals the block index, but every byte of block i equals i (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:652-654` · Confidence: high

- Evidence:
  - fact: BlobTest.java:664-666 runs `for (byte i = 0; i < 96; i++)` with `Arrays.fill(buf, i); blob.write(buf);`.
- Suggestion:

  ```java
     * Creates a large object big enough to require several read buffers, filled so that every byte
     * of the {@code i}-th 1024-byte block (counting from 0) equals {@code i}. This lets the skip
     * tests assert the exact byte they land on.
  ```

- Retest: The Javadoc says that all bytes of a block hold that block's index.

### F13 minor: The overflow guard in skip() has no test: removing `targetPosition < 0` leaves every skip test passing (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:381-384` · Confidence: high

- Problem: Without the guard, a limited stream past position 0 wraps the target negative and returns a bogus huge count.
- Evidence:
  - fact: skipPastMax skips Long.MAX_VALUE / 2 from position 1, which does not overflow.
  - fact: BlobTest scenarios replayed against the head classes with an in-memory Fastpath (no server) all passed with `|| targetPosition < 0` removed.
- Reproducer:

  ```java
  InputStream bis = blob.getInputStream(2048);
  assertEquals(0, bis.read());
  assertEquals(2047, bis.skip(Long.MAX_VALUE)); // without the guard: 9223372036854775807
  assertEquals(-1, bis.read());
  ```

- Retest: A test where position + n overflows a long exists, and fails without the overflow handling.

### F14 minor: No test covers a failure to read the initial position: neither the IOException nor the non-throwing mark() (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:423-427` · Confidence: high

- Problem: Commit 1df1cb8 claims the failure surfaces as a checked IOException. A change that lets mark() throw here would pass the suite.
- Evidence:
  - fact: BlobInputStream.java:301-302 catches the IOException in mark(); line 426 throws it from getLo().
  - fact: BlobTest scenarios replayed against the head classes with an in-memory Fastpath (no server) all passed with the catch in mark() replaced by a rethrow.
- Reproducer:

  ```java
  InputStream bis = blob.getInputStream();
  assertThrows(SQLException.class, () -> stmt.execute("SELECT 1/0")); // abort the transaction
  bis.mark(1);                               // must not throw
  assertThrows(IOException.class, bis::read);
  ```

- Retest: A test in which the position cannot be read exists: mark() returns normally and the next read() throws IOException.

### F15 minor: No test performs a successful skip beyond 2 GiB, so the lo_lseek64 path of skip() is only exercised by a call that must fail (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:394-398` · Confidence: high

- Problem: skipPastMax only requires an IOException, so a wrong argument to seek64, such as SEEK_CUR for SEEK_SET, passes it.
- Evidence:
  - fact: BlobTest scenarios replayed against the head classes with an in-memory Fastpath (no server) all passed, skipPastMax included, with SEEK_SET changed to SEEK_CUR at BlobInputStream.java:397.
- Reproducer:

  ```java
  // with a marker byte 7 written at offset 3L << 30 via seek64 and write
  assertEquals(0, bis.read());
  assertEquals((3L << 30) - 1, bis.skip((3L << 30) - 1));
  assertEquals(7, bis.read());
  ```

- Proposed solution: Add a 9.3+ test that skips successfully past Integer.MAX_VALUE from a non-zero position and checks the byte reached.
- Retest: A test skips to an offset above Integer.MAX_VALUE from a non-zero position and verifies the byte reached; it fails if seek64 is given SEEK_CUR.

### F16 minor: Each use of createMediumLargeObject() outside skipPastMax leaves an orphaned 96 KiB large object in the test database (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:659-669` · Confidence: high

- Problem: tearDown commits the open transaction but unlinks only objects referenced from testblob, and the helper inserts no row, so five of the new tests leak an object on every run.
- Evidence:
  - fact: tearDown calls `con.setAutoCommit(true)`, then `SELECT lo_unlink(lo) FROM testblob where id != 'l1'`.
  - inference: skip, skipToEnd, skipPastEnd, skipWithInitialOffset and skipWithLimit would each commit an unreferenced object; skipPastMax rolls back.
- Proposed solution: Insert the OID into testblob inside the helper so that tearDown unlinks it, or unlink it explicitly.
- Retest: After the skip tests run, pg_largeobject_metadata holds no more objects than before.

### F17 nit: supports64BitOffsets compares with a literal 90300 instead of ServerVersion.v9_3 (architecture)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:356` · Confidence: high

- Evidence:
  - fact: LargeObject.java:356: `return fp.getServerVersionNum() >= 90300;`; `ServerVersion.v9_3` exists in org.postgresql.core.
- Proposed solution: Compare with `ServerVersion.v9_3.getVersionNum()`.
- Retest: The 9.3 threshold in LargeObject is named through ServerVersion.

### F18 nit: skip() of exactly the bytes left in the buffer makes a needless lo_lseek round trip (performance)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:388` · Confidence: high

- Evidence:
  - fact: BlobInputStream.java:388 requires `buffer.length - bufferPosition > skipped`; when the two are equal the server position already is the target, and read() refills an exhausted buffer (line 115).
- Suggestion:

  ```java
        if (buffer != null && buffer.length - bufferPosition >= skipped) {
  ```

- Retest: A skip() equal to the unread buffered byte count calls no seek, and the next read() returns the following byte.

### F19 nit: skip() and reset() repeat the same seek-or-seek64 dispatch (simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobInputStream.java:393-398` · Confidence: high

- Evidence:
  - fact: BlobInputStream.java:322-326 and 394-398 both choose `seek` or `seek64` by `pos <= Integer.MAX_VALUE`.
- Proposed solution: Extract one `seekTo(LargeObject, long)` helper.
- Retest: The dispatch on Integer.MAX_VALUE appears once in BlobInputStream.

### F20 nit: The SQLState check in skipPastMax drops the exception message from the failure report (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/BlobTest.java:425` · Confidence: high

- Problem: If another error arrives, the report shows two SQLState codes and not the message of the error.
- Evidence:
  - fact: BlobTest.java:425: `assertEquals(PSQLState.IN_FAILED_SQL_TRANSACTION.getState(), ex.getSQLState());`
- Suggestion:

  ```java
        assertEquals(PSQLState.IN_FAILED_SQL_TRANSACTION.getState(), ex.getSQLState(),
            ex.getMessage());
  ```

- Retest: With a different SQLException, the failure output includes its message.
