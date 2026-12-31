# Review ledger: Remove ResourceLock, simplify checking for closed and add check for close in all functions of LargeObject

/var/tmp/eval-247/tmp/tmp.213NAZxEpm/repo · revision ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

Result: REQUEST_CHANGES (2 major, 4 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 129 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage 31/35 changed lines, 7/10 branches; mutation 31 mutants: 11 killed, 17 survived, 3 not reached); skipped: problem-fit (the description claims no user benefit of that kind and answers no feature request), result-fidelity (the change adds guards and an error; it computes no result), security (no trust boundary, input handling, secret, or dependency changes), reliability (no timeout, retry, limit, replaced mechanism, or resume promise changes), formats (no hand-written format changes), helm-charts (no Helm chart), agent-instructions (no instruction or decision record files), family-sweep (first round; no defect family qualified); failed: none

## Findings without a class

### F1 major: close() marks the object closed before flushing its output stream, so the flush is rejected, the buffered bytes are lost and lo_close is never sent (concurrency-lifecycle, correctness, change-reach, compatibility, tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-185` · Confidence: high

- Problem: It happens whenever the stream from getOutputStream() still holds unflushed bytes at close(), including Blob.setBinaryStream(), write, then Blob.free(). close() throws "Exception flushing output stream", the commitOnClose commit is skipped, and a second close() returns silently while the descriptor is still open. These calls worked before this change.
- Evidence:
  - fact: `LargeObject.java:169` sets `closed = true;` before `os.flush()` at line 174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition)` (`BlobOutputStream.java:212`), and that `write` now starts with `checkClosed()` (`LargeObject.java:256`).
  - fact: Run on PostgreSQL 17 at ec7ce5e: writing 3 bytes to getOutputStream() and calling close() throws `Exception flushing output stream`, caused by `This large object has been closed.`; the second close() returns and the object's size is 0. A single os.write(1) and Blob.free() after setBinaryStream(1) fail the same way. With LargeObject.java from e3ea9a3 all of them succeed and the bytes are stored.
  - fact: `AbstractBlobClob.free()` closes its sub-objects in a loop (`AbstractBlobClob.java:61-66`), so the first failure leaves the remaining ones unclosed.
  - fact: No test depends on close() writing buffered data: the mutation run reports removal of the `os.flush()` call at line 174 as survived, and lines 175-176 (flush failure) are not executed.
  - fact: Run with the suggestion applied: the three calls succeed, and after a failed flush a second close() reaches the server instead of returning silently.
- Reproducer:

  ```java
  LargeObject lo = lom.open(oid, LargeObjectManager.WRITE);
  lo.getOutputStream().write(new byte[]{1, 2, 3});
  lo.close(); // current: PSQLException "Exception flushing output stream"; expected: returns
  // lom.open(oid, LargeObjectManager.READ).size(): current 0, expected 3
  ```

- Proposed solution: The suggestion restores the base order. It also widens the window of the concurrent close() race back to what it was before this change, so it does not replace a fix for that. Add tests that call close() with unflushed stream data and read the bytes back, and that make the flush in close() fail and check what a second close() does.
- Suggestion:

  ```java
      // flush any open output streams
      if (os != null) {
        try {
          // we can't call os.close() otherwise we go into an infinite loop!
          os.flush();
        } catch (IOException ioe) {
          throw new PSQLException("Exception flushing output stream", PSQLState.DATA_ERROR, ioe);
        } finally {
          os = null;
        }
      }

      // finally close
      FastpathArg[] args = new FastpathArg[1];
      args[0] = new FastpathArg(fd);
      fp.fastpath("lo_close", args); // true here as we dont care!!
      closed = true;
  ```

- Retest: Tests that write to getOutputStream() without flushing, call LargeObject.close() and read the bytes back, for a 3-byte array write and a single-byte os.write(1); the same through Blob.setBinaryStream(1) then Blob.free(); with commitOnClose the transaction is committed. A test that makes the flush inside close() fail (for example an object opened READ) asserts that a second close() does not silently succeed while the descriptor was never closed.

### F2 major: The first commit claims close() is protected against concurrent calls, but the head has no guard and two threads can both send lo_close (concurrency-lifecycle, correctness, intent-scope, change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: The second lo_close fails with "invalid large-object descriptor" and leaves the transaction aborted. The second commit removes the lock the first one added, while the history still says it fixes issue 3904 by protecting against concurrent close. The race is older than this change, which claims to fix it.
- Evidence:
  - fact: Commit 374455f: "guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904". Commit ec7ce5e: "Remove ResourceLock, ...".
  - fact: `private boolean closed;` is a plain field, and `LargeObject.java:166-169` reads and sets it with no lock or atomic operation.
  - fact: Run on PostgreSQL 17 at ec7ce5e, two threads released together calling close() on one object: 4520 of 20000 iterations threw `ERROR: invalid large-object descriptor: 0`, and the next statement failed in each. With LargeObject.java from e3ea9a3 the race also occurs, more often.
  - inference: The text of issue 3904 was not available, so whether concurrent close() is the reported problem could not be checked.
- Reproducer:

  ```java
  LargeObject lo = lom.open(lom.createLO());
  // two threads, released together
  new Thread(() -> lo.close()).start();
  new Thread(() -> lo.close()).start();
  // current: often "ERROR: invalid large-object descriptor: 0" and an aborted transaction
  // expected: both return and the transaction stays usable
  ```

- Proposed solution: Either exactly one of concurrent close() calls sends lo_close, while close() can still flush its stream and a failed close() can be retried, or the commit messages drop the concurrent-close claim; if issue 3904 reports concurrent close, only the first will do. One LargeObject lock held across os.flush() can deadlock: BlobOutputStream.close() holds the stream lock and then calls LargeObject.close(), which would take the two locks in the opposite order.
- Retest: Either a stress test in which two threads call close() on one LargeObject, and another in which one calls LargeObject.close() while the other closes its output stream, with no failure or hang; or the commit messages that reach main claim no concurrent-close protection (not acceptable if issue 3904 is about concurrent close).

### F3 minor: The new test asserts only some of the added closed checks: nine of them can be removed without any test failing (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:172-189` · Confidence: high

- Problem: The checks in copy(), write(byte[],int,int), write(ByteStreamWriter), seek(int,int), seek64, tell64, truncate64, getInputStream(long) and getInputStream(int,long) are unprotected against regression. seek(int,int) looks covered through seek(0), but seek(int) throws first.
- Evidence:
  - fact: The mutation run reports removal of the `checkClosed()` call at `LargeObject.java` lines 139, 256, 270, 288, 304, 342, 406, 435 and 450 as survived.
  - inference: The checks in read(byte[],int,int), seek(int), size() and size64() are not counted: each delegates to a method that runs the same check.
- Reproducer:

  ```java
  // after lo.close(); each must throw with OBJECT_NOT_IN_STATE
  lo.copy();
  lo.write(new byte[]{1}, 0, 1);
  lo.write(ByteStreamWriter.of(ByteBuffer.wrap(new byte[]{1})));
  lo.seek(0, LargeObject.SEEK_SET);
  lo.seek64(0, LargeObject.SEEK_SET);
  lo.tell64();
  lo.truncate64(0);
  lo.getInputStream(10);
  lo.getInputStream(16, 10);
  ```

- Proposed solution: Call each of these methods on a closed object and assert OBJECT_NOT_IN_STATE.
- Retest: Removing the closed check from any one of those methods that still has it (copy() may deliberately lose its check) makes a test fail.

### F4 minor: copy() on a closed LargeObject now throws, although it used to open a new working descriptor (compatibility)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:138-141` · Confidence: high

- Problem: copy() does not use the closed descriptor: it opens the same OID again, so code that called it after close() to reopen the object worked and now fails with SQLState 55000. The close() Javadoc forbids such calls, but nothing tells an upgrading user that this one stopped working.
- Evidence:
  - fact: `LargeObject.java:139-140`: `checkClosed();` then `return new LargeObject(fp, oid, mode);`.
  - fact: Run on PostgreSQL 17: copy() after close() succeeds with LargeObject.java from e3ea9a3 and throws at ec7ce5e.
  - fact: CONTRIBUTING.md: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver".
- Reproducer:

  ```java
  lo.close();
  LargeObject again = lo.copy(); // before: a new open LargeObject; now: "This large object has been closed."
  ```

- Proposed solution: Keep copy() usable after close() by dropping its check, or, if rejecting it is intended, say so in the commit message and name the replacement, LargeObjectManager.open with the same OID.
- Retest: Either copy() after close() returns a readable LargeObject, or the change states that it now throws and what to call instead.

### F5 minor: The close() Javadoc does not say that later calls now throw, and "You must not call methods" is wrong for close(), getOID() and getLongOID() (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:159-165` · Confidence: high

- Problem: A caller cannot learn from the public docs which calls are rejected, with what SQLState, or that a repeated close() is safe.
- Evidence:
  - fact: `LargeObject.java:160`: "This method closes the object. You must not call methods in this object after this is called."
  - fact: close() returns silently when already closed (`:166-168`); getOID() and getLongOID() have no check; the other public methods call `checkClosed()`, which throws `PSQLState.OBJECT_NOT_IN_STATE`.
- Proposed solution: State on close() that closing again does nothing, that getOID() and getLongOID() stay usable, and that the other methods then throw SQLException with SQLState 55000.
- Retest: The Javadoc of LargeObject or close() states the closed-state contract as the code implements it.

### F7 minor, pre-existing: No test closes a large object opened with commitOnClose, so the commit in close() never runs (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:186-189` · Confidence: high

- Problem: Removing conn.commit() from the restructured close() would go unnoticed.
- Evidence:
  - fact: The coverage run reports `conn.commit();` (line 188) as not executed, and the mutation run reports its removal as reached by no test.
  - fact: No test at e3ea9a3 opens a large object with commitOnClose true, so the gap is older than this change.
- Proposed solution: Add a test that closes an object opened with commitOnClose and checks that the transaction was committed.
- Retest: A test fails when conn.commit() is removed from LargeObject.close().
- Disposition: extend_scope
- Follow-up: not filed

### F8 nit: closedLargeObjectThrowsException chains eight independent checks in try/fail/catch blocks, so the first failure hides the rest (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-191` · Confidence: high

- Problem: A run reports one broken method at most.
- Evidence:
  - fact: Run against LargeObject.java from e3ea9a3, the test reports only `expected: <55000> but was: <42704>` for the read() case; the other seven calls never run.
- Proposed solution: One assertThrows per method under assertAll, each named after its method.
- Retest: With the checks of two methods broken, one run reports both methods.

### F9 nit: "This large object has been closed." does not say which large object (telemetry)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:83-88` · Confidence: high

- Problem: A caller can hold several LargeObjects, including those Blob and Clob open internally.
- Evidence:
  - fact: `LargeObject.java:85`: `GT.tr("This large object has been closed.")`; the class holds `oid`.
  - fact: `BlobOutputStream.java:217` names the OID: `GT.tr("Can not flush large object {0}", loId)`.
- Proposed solution: The message for OID 17118 would read: `Large object 17118 has been closed.`
- Suggestion:

  ```java
    private void checkClosed() throws SQLException {
      if (closed) {
        throw new PSQLException(GT.tr("Large object {0} has been closed.", Long.toString(oid)),
            PSQLState.OBJECT_NOT_IN_STATE);
      }
    }
  ```

- Retest: The exception thrown by read() on a closed LargeObject contains its OID, without digit grouping.

### F10 nit, pre-existing: The comment "true here as we dont care!!" refers to an argument the lo_close call does not have (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:185` · Confidence: high

- Evidence:
  - fact: `LargeObject.java:185`: `fp.fastpath("lo_close", args); // true here as we dont care!!`; the call takes only a name and the arguments. The same comment is at e3ea9a3.
- Suggestion:

  ```java
      fp.fastpath("lo_close", args);
  ```

- Retest: The comment is gone or describes the call.
- Disposition: extend_scope
- Follow-up: not filed

## Held until the code is settled

### F6 minor: The commit messages do not say why the change is made or that calls on a closed LargeObject now throw, and "Fixes #Issue 3904" is not a closing reference (change-description)

no line · Confidence: high

- Problem: A git blame reader or upgrading user cannot learn of the new error, and merging will neither link nor close issue 3904.
- Evidence:
  - fact: `git log e3ea9a3..ec7ce5e` shows two subjects of 129 and 105 characters and no bodies.
  - fact: CONTRIBUTING.md, Git Commit Guidelines: `<type>: <subject>`, no line longer than 100 characters, "The body should include the motivation for the change and contrast this with previous behavior."
  - fact: Commit 374455f ends in `Fixes #Issue 3904`; GitHub's keyword syntax is `Fixes #<number>`.
- Proposed solution: A `fix:` subject within 100 characters naming LargeObject and the effect, a body with the problem and the new error ("This large object has been closed.", SQLState 55000), and `Fixes #3904`.
- Retest: The landed message has a typed subject of at most 100 characters, a body stating that methods of a closed LargeObject throw SQLState 55000 (and what copy() does), and `Fixes #3904` or the correct issue number.

## Needed to complete the review

- The text of issue 3904, which the first commit says it fixes, was not available; it decides whether the change fixes the reported problem and whether concurrent close() is part of it.
