# Review ledger: Check for a closed LargeObject (e3ea9a3b..ec7ce5e9)

 · revision ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

Result: REQUEST_CHANGES (2 major, 6 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), tests (single, profile medium; not read: 0 of 129 lines (0%); no changed line was executed by the coverage or mutation run, which had no PostgreSQL server), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium), simplicity (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (coverage and mutation ran; 0 of 35 changed lines executed, no PostgreSQL server), family-sweep (D1: 11 sites, 2 wrong); skipped: problem-fit (the change claims no benefit to users and answers no feature request), security (no trust boundary, input handling, secret, or dependency is touched), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: Whether the close() Javadoc and the new error message read clearly to someone who has not seen the code: the readability check was done by a reviewer who had already read the diff

## Class C1: close() does not keep the closed state in step with the release of the descriptor

Root cause: LargeObject.close() marks the object closed before the flush and lo_close have succeeded, with no exclusive transition around it; F1 is the root-cause fix.

### F1 major: close() sets closed before flushing, so closing with buffered output throws, never sends lo_close or commits, and a second close() returns success (reliability,correctness,concurrency-lifecycle,compatibility,result-fidelity,tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-180` · Confidence: high

- Problem: This happens when LargeObject.close() runs while the stream from getOutputStream() holds unflushed bytes, including through Blob.free() after writing to setBinaryStream() without closing the stream. The bytes are lost, the descriptor stays open until the transaction ends, a commitOnClose object is not committed, and the caller cannot retry. A failing lo_close also leaves the object marked closed, so the next close() does nothing. The close() methods of both streams and Blob.free() release through this method, so they depend on the same state.
- Evidence:
  - fact: `LargeObject.java:169` sets `closed = true;` before `os.flush();` at :174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition)`, and that `write` now starts with `checkClosed()` (`LargeObject.java:256`).
  - fact: Run with a stub Fastpath (no server), commitOnClose, three bytes written to the stream. Head: close() throws `Exception flushing output stream`, caused by `This large object has been closed.`; only lo_open is sent; the second close() returns. e3ea9a3: lo_open, lowrite, lo_close, commit.
  - fact: Same stub with lo_close throwing once. Head: the second close() returns and sends nothing. e3ea9a3: the second close() sends lo_close again and commits.
  - fact: With `closed = true;` moved to directly after the `lo_close` call, the same stub at the head sends lowrite, lo_close and commit, and resends lo_close after a failed one.
  - inference: `AbstractBlobClob.free()` calls `subLO.close()` on the object behind `setBinaryStream()`, so it would throw the same way and skip the remaining sub-objects.
  - fact: `BlobOutputStream.java:231`, `BlobInputStream.java:256` and `AbstractBlobClob.java:58` and :64 release through `LargeObject.close()`. Stub run at the head: after lo_close fails once in the output stream's close(), its second close() returns and sends nothing; the input stream's close() with buffered output throws, and its second call returns having sent neither lowrite nor lo_close.
  - fact: `LargeObject.java:177-178` sets `os = null` in a `finally`, so a failed flush discards the stream and its buffered bytes. Stub run with `closed = true;` moved after lo_close and lowrite failing once: the first close() throws, the second sends lo_close and commit and returns normally, without lowrite. With `os = null` also moved after a successful flush, the second sends lowrite, lo_close and commit.
  - inference: The `finally` is the same at e3ea9a3, where `closed` also stays false after a failed flush, so the loss on a retry is older than this change. Against a real server the failed lowrite aborts the transaction, so reaching it would need a rollback to a savepoint between the two calls.
- Reproducer:

  ```java
  LargeObject lo = lom.open(lom.createLO(), LargeObjectManager.WRITE);
  lo.getOutputStream().write(new byte[]{1, 2, 3});
  lo.close();
  // current: PSQLException "Exception flushing output stream"; lowrite and lo_close are never sent
  // expected: returns normally and the object holds 1, 2, 3
  ```

- Proposed solution: Let close() keep the state: write the buffered bytes while the object still accepts writes, drop `os` only once that write succeeded (move `os = null` out of the `finally`), and set `closed = true` only once the flush and `lo_close` have succeeded, keeping the early return. Moving the assignment only past the flush block leaves a failed lo_close unretryable, and moving it after `lo_close` while still dropping `os` on failure lets the retry after a failed flush commit without the bytes.
  
  Places that release a descriptor or track it for release:
  - `LargeObject.java:165` close(): wrong, fixed as above
  - `LargeObject.java:83` checkClosed(): right
  - `BlobOutputStream.java:224` close(): right
  - `BlobInputStream.java:250` close(): right
  - `AbstractBlobClob.java:55` free(): right
  - `AbstractBlobClob.java:266` getLo(), which keeps a reopened object's old descriptor for free(): right
  - `AbstractBlobClob.java:124` getBinaryStream(): right
  - `AbstractBlobClob.java:134` setBinaryStream(): right
  - `PgBlob.java:22` getBinaryStream(pos, length): right
  - `PgPreparedStatement.java:1254` createBlob(): right
  - `PgPreparedStatement.java:1348` setClob(): wrong, older than this change and reported in F12
- Retest: A test writes a few bytes through getOutputStream(), calls lo.close() without flushing, and reads the same bytes back; the same through Blob.setBinaryStream(1), write, Blob.free(). With lo_close failing once, through each of lo.close(), the output stream's close(), the input stream's close() and Blob.free(), a second call sends lo_close again or throws; it does not return having done neither. With lowrite failing once during lo.close(), a second close() sends the buffered bytes before lo_close, or throws; it does not commit or return success without them.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F2 major: Does issue 3904 require close() to be safe against a concurrent close()? The first commit claims a lock for that, and the head has none (question) (correctness,concurrency-lifecycle,intent-scope,change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: medium

- Problem: Two threads can both pass `if (closed)` and send lo_close for one descriptor, for example through Blob.free() and close() of a stream from getBinaryStream(), which hold different locks. The second lo_close would fail on the server and abort the transaction. The history would also record issue 3904 as fixed by a guard that a later commit removed.
- Evidence:
  - fact: Commit 374455f: "guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904". Commit ec7ce5e: "Remove ResourceLock, simplify checking for closed".
  - fact: `closed` is a plain non-volatile `boolean` (`LargeObject.java:73`), tested at :166 and set at :169 with no lock or atomic operation.
  - fact: Two threads calling close() on one object against a stub Fastpath sent lo_close twice in some trials both at e3ea9a3 and at the head: the race is narrower at the head, not gone.
  - inference: `BlobInputStream.close()` holds the stream's lock and `AbstractBlobClob.free()` holds the Blob's lock, so they would not exclude each other on a shared object. The text of issue 3904 was not available.
- Proposed solution: If the issue is about concurrent close, fix this together with F1: the close() that F1 asks for also has to exclude a second thread, without losing the flush or the retry after a failure. If F1 is deferred, defer this with it. If the issue is not about concurrent close, drop the concurrency claim and the `Fixes` reference from the history that gets merged, and say what the branch does fix.
- Retest: The answer: what issue 3904 reports. If concurrent close, many trials of two threads calling close() on one object, with and without buffered output, send lo_close exactly once each. If not, no commit message that lands claims protection against concurrent close.

## Findings without a class

### F3 minor: copy() and other calls on a closed LargeObject now throw, and no commit message or changelog entry tells callers (compatibility,change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:138-141` · Confidence: high

- Problem: copy() is the sharpest case: it opens a new descriptor from the OID, so it worked after close() before. Someone upgrading finds neither the new error text nor the SQLState in the history.
- Evidence:
  - fact: copy() is `checkClosed(); return new LargeObject(fp, oid, mode);`, which does not read `fd`. With a stub Fastpath, `lo.close(); lo.copy();` opens a new descriptor at e3ea9a3 and throws SQLState 55000 at the head.
  - fact: The only statement of the change is "add check for close in all functions of LargeObject" (ec7ce5e).
  - fact: The close() Javadoc already said "You must not call methods in this object after this is called."
- Reproducer:

  ```java
  lo.close();
  LargeObject other = lo.copy(); // head: PSQLException 55000; before: a newly opened object
  ```

- Proposed solution: State it in the commit body or description, for example: "Calling copy, read, write, seek, tell, size, truncate, getInputStream or getOutputStream on a closed LargeObject now throws PSQLException `This large object has been closed.` (SQLState 55000). copy() on a closed object used to open a new one." If rejecting copy() is not intended, remove its check instead.
- Retest: The commit that lands, the description, or the changelog names the exception text or SQLState 55000 and the copy() change, or copy() works on a closed object again.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F4 minor: The close() Javadoc does not say what the change now enforces: later calls throw, and a second close() does nothing (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:163-165` · Confidence: high

- Problem: A caller cannot tell from the public docs which members stay usable (getOID, getLongOID), that the others now throw, or that closing twice is safe.
- Evidence:
  - fact: `LargeObject.java:160`: "This method closes the object. You must not call methods in this object after this is called." Read literally it forbids a second close() and getLongOID(), which both work.
  - fact: `checkClosed()` was added to the public methods; the only doc that mentions the new exception is on the private helper (lines 78-82).
- Proposed solution: Replace the "You must not call" sentence, for example: "Closes this large object. Once it has succeeded, calling {@code close()} again has no effect. After a successful call, {@link #getLongOID()} and {@code getOID()} still work, and the methods that read, write, position, resize, copy, or open a stream throw an {@link SQLException}."
- Retest: The public Javadoc of close() states that later operations throw and that a repeated close after a successful one is a no-op.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F6 minor: No test checks the closed-object guard of copy(), two write overloads, seek(int, int), seek64, tell64, truncate64, or the bounded getInputStream overloads (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:183-201` · Confidence: high

- Problem: Removing checkClosed() from any of these nine methods leaves the test green.
- Evidence:
  - fact: The test calls only read(int), write(byte[]), seek(int), tell(), size(), truncate(int), getInputStream() and getOutputStream().
  - fact: The unexercised checks are at `LargeObject.java:139, 256, 270, 288, 304, 342, 406, 435, 450`. seek(int) has its own check at :322, so it does not cover the one at :288.
  - inference: read(byte[], int, int) and size64() call a guarded method before doing anything else, so they need no case of their own once tell64() is tested.
- Reproducer:

  ```java
  lo.close();
  // each must throw PSQLException with OBJECT_NOT_IN_STATE; none is called by a test today
  lo.copy();
  lo.write(new byte[]{1}, 0, 1);
  lo.write(ByteStreamWriter.of(ByteBuffer.wrap(new byte[]{1})));
  lo.seek(0, LargeObject.SEEK_SET);
  lo.seek64(0, LargeObject.SEEK_SET);
  lo.tell64();
  lo.truncate64(0);
  lo.getInputStream(1L);
  lo.getInputStream(1, 1L);
  ```

- Retest: Deleting checkClosed() from any one of copy, write(byte[],int,int), write(ByteStreamWriter), seek(int,int), seek64, tell64, truncate64, getInputStream(long) or getInputStream(int,long) makes a test fail.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F7 minor: The new test chains eight copies of one try/fail/catch block, so the first failure hides the rest; one assertThrows per method inside assertAll reports each (tests,simplicity)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-191` · Confidence: high

- Problem: A wrong SQLState is also reported without the method or the caught error.
- Evidence:
  - fact: `LargeObjectManagerTest.java:186-240`: the eight blocks differ only in the call and the message, and each ends in `assertEquals(PSQLState.OBJECT_NOT_IN_STATE.getState(), e.getSQLState());` with no message.
- Proposed solution: A local helper that takes the call, runs assertThrows(PSQLException.class, ...) and compares the SQLState with the caught error in the message.
- Retest: With the checks of two tested methods removed, one test run names both methods, and a wrong SQLState shows the caught error's text.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F8 minor: No test calls close() twice or makes close() fail, although the change rewrites when close() does nothing (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-170` · Confidence: high

- Problem: Neither the repeated-close no-op nor the state after a failed close is pinned by a test.
- Evidence:
  - fact: `LargeObject.java:166-169`: `if (closed) { return; } closed = true;`.
  - fact: The only new test, closedLargeObjectThrowsException, calls lo.close() once (`LargeObjectManagerTest.java:183`).
- Reproducer:

  ```java
  lo.close();
  lo.close(); // expected: returns, sends nothing
  // and: after a close() whose lo_close threw, the next close() sends lo_close again
  ```

- Proposed solution: Add a case that closes twice and expects no error, and one where lo_close fails once that asserts the second close() sends it again.
- Retest: A test fails if a second close() after a successful one sends lo_close again, and a test fails if close() after a failed lo_close returns without sending it.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F10 nit: read(byte[], int, int), seek(int), size() and size64() call checkClosed() although the method they call first already does; drop the four outer checks (simplicity)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:321-324` · Confidence: high

- Evidence:
  - fact: `LargeObject.java:223` is followed by read(len), :322 by seek(pos, SEEK_SET), :358 by tell(), :373 by tell64(), each of which starts with checkClosed().
- Retest: Those four methods still throw on a closed object, with one check on each call path.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F11 nit: Removing the finalizer comment drops the only note on why the driver does not close large objects automatically (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:129-138` (removed line) · Confidence: medium

- Problem: The constraint still holds: a descriptor lives only as long as its transaction, so a maintainer who adds a cleaner that calls close() would get errors after commit or rollback.
- Evidence:
  - fact: Removed text: "the scope of the fd is a transaction, thus if commit or rollback was called before garbage collection ran then the call to close would error out with an invalid large object handle". No remaining comment in the class says this.
- Proposed solution: Keep that reason, for example in the class Javadoc, without the commented-out finalize().
- Retest: The class states that descriptors end with the transaction and are deliberately not closed on garbage collection.
- Introduced by: 374455ffe788b75d1ca10d7b32f5aeab6da7db8e

## Held until the code is settled

### F5 minor: Squash the two commits into one `fix:` commit: the second removes the first one's lock, and neither message follows CONTRIBUTING.md's format (change-description)

no line · Confidence: high

- Evidence:
  - fact: ec7ce5e removes the `ResourceLock` that 374455f adds.
  - fact: CONTRIBUTING.md, "Git Commit Guidelines": header `<type>: <subject>`, and no line longer than 100 characters. The two subjects have no type and are 129 and 105 characters long.
  - fact: `Fixes #Issue 3904` is not GitHub's closing syntax (`Fixes #3904`), so it would not close the issue.
- Proposed solution: One commit, for example `fix: reject calls on a closed LargeObject`, with the reason and outcome in the body, and `Fixes #3904` only if the result does fix that issue.
- Retest: The branch holds no commit that a later one reverts, and each subject has a type and fits 100 characters.

## Older than this change

### F9 minor, pre-existing: A stream obtained before close() still accepts write() silently afterwards, while lo.write() now throws (least-surprise)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:462-463` · Confidence: high

- Problem: The caller learns of the closed object only at flush() or close() of the stream; a stream that gets neither loses the bytes without an error.
- Evidence:
  - fact: `BlobOutputStream.write(int)` and the buffered path of `write(byte[], int, int)` only copy into the buffer and do not consult the LargeObject.
  - fact: With a stub Fastpath, `os = lo.getOutputStream(); lo.close(); os.write(1);` returns at both e3ea9a3 and the head. A following flush() sends lowrite on the closed descriptor at e3ea9a3 and throws `Can not flush large object` at the head.
- Reproducer:

  ```java
  OutputStream os = lo.getOutputStream();
  lo.close();
  os.write(1); // current: returns normally; expected: IOException
  ```

- Proposed solution: In a follow-up, make writes through an earlier stream fail once the object is closed, or document that the error appears only at flush or close.
- Retest: After lo.close(), write(int) and a short write(byte[]) on a stream obtained earlier throw IOException, or the documented contract says when the error appears.
- Disposition: follow_up
- Follow-up: not filed

### F12 minor, pre-existing: setClob() leaves the large object's descriptor open when reading the Clob fails, because only the success path closes the stream (reliability)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgPreparedStatement.java:1366-1383` (outside the diff) · Confidence: high

- Problem: A Reader that throws is a client-side failure, so the transaction stays usable and the descriptor stays open until it ends. createBlob() closes on every path.
- Evidence:
  - fact: `PgPreparedStatement.java:1366` takes `lob.getOutputStream()` outside any try-with-resources; the only close is `lw.close();` at :1379, inside the `try` after the copy loop, and the `catch (IOException se)` closes nothing. An IOException or RuntimeException from `inStream.read()` skips it.
  - fact: `createBlob` uses `try (OutputStream outputStream = lob.getOutputStream())` (`PgPreparedStatement.java:1259`).
  - inference: No `lo_close` is sent for this descriptor after such a failure; this follows from the code path and was not run.
  - fact: The change does not touch `PgPreparedStatement.java`; e3ea9a3 has the same `lob.getOutputStream()` at :1366 and `lw.close()` at :1379.
- Reproducer:

  ```java
  Clob clob = /* a Clob whose getCharacterStream() returns a Reader that throws IOException on read() */;
  ps.setClob(1, clob);
  // current: PSQLException, no lo_close is sent for the descriptor opened by setClob
  // expected: PSQLException, and lo_close is sent
  ```

- Proposed solution: Close the writer on every path, for example with try-with-resources, as createBlob() does.
- Retest: setClob() with a Clob whose Reader throws IOException, and again with one that throws a RuntimeException, sends lo_close for every descriptor it opened.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue 3904 is not available: it decides whether close() must be safe against a concurrent close(), and whether the change fixes what the issue reports.
- No PostgreSQL server was available: no database test ran, including the new one, and the server's behavior on a second lo_close was not observed.
