# Review ledger: LargeObject: check for closed in all functions

/var/tmp/eval-247/tmp/tmp.Re11r4Ke0n/repo · revision ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

Result: REQUEST_CHANGES (3 major, 6 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), measurements (cribro diff coverage and mutation ran, but every large-object test needs a PostgreSQL server, so 0/35 changed lines executed and 31/31 mutants unreached carry no signal about the tests); skipped: problem-fit (the description claims no user benefit such as speed or capacity, and answers no feature request), result-fidelity (no code that computes or emits a value users read as a result changed), security (no trust boundary, input handling, secret, or dependency changed), reliability (no timeout, retry, limit, or resume promise changed; failure paths of close() are held by concurrency-lifecycle and correctness), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no agent instructions or decision records changed), family-sweep (no family qualified: first round, no families); failed: none
Not checked: The large-object tests, including the new `closedLargeObjectThrowsException`, and the server's response to a second `lo_close` were not run, because no PostgreSQL server was available; the behavior of `LargeObject` was run against a fake `Fastpath` instead

## Class C1: Closing a large object with unflushed output

Root cause: `close()` sets `closed` before its own flush, which writes through a method that now rejects a closed object, and no test closes an object in that state.

### F1 major: `LargeObject.close()` throws and loses the buffered data when its output stream holds unflushed bytes, because it sets `closed` before it flushes (correctness, concurrency-lifecycle, comments, compatibility)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-180` · Confidence: high

- Problem: `lo_close` is not sent either, and an object opened with `commitOnClose` does not commit. A second `close()` returns silently, so a retry recovers nothing. `Blob.free()` fails the same way after an unflushed write to a `setBinaryStream()` stream, and leaves its remaining large objects open.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169 runs `closed = true;` before `os.flush();` at line 174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition);` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:212), and that `write` now starts with `checkClosed();` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:256).
  - fact: Run without a server, with a `Fastpath` subclass that records function names, `commitOnClose` set, and 3 buffered bytes. Base e3ea9a3: `lo_open, lowrite, lo_close`, then a commit. Head: only `lo_open`, and the exception shown in the reproducer. With a 600000-byte write, the base sends two `lowrite` calls; the head sends one, drops the rest, and throws the same exception.
  - fact: With the same fake, `setBinaryStream(1).write(1)`, `getBinaryStream()`, then `free()`: the base sends `lowrite` and closes both stream objects. At the head `free()` throws and closes neither, and a second `free()` closes only the later one.
  - fact: With the suggested order, all of these runs send the same calls as the base.
- Reproducer:

  ```java
  con.setAutoCommit(false);
  LargeObjectManager lom = con.getLargeObjectAPI();
  long oid = lom.createLO();
  try (LargeObject lo = lom.open(oid)) {
    lo.getOutputStream().write(new byte[]{1, 2, 3});
  }
  // current:  close() throws PSQLException: Exception flushing output stream
  //             caused by IOException: Can not flush large object ...
  //             caused by PSQLException: This large object has been closed.
  // expected: close() succeeds and the large object holds {1, 2, 3}
  ```

- Proposed solution: The suggested order lets a second thread that calls `close()` during the flush send another `lo_close`, as it could before this change; F2 covers that.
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
      closed = true;
  ```

- Retest: Write 3 bytes to `getOutputStream()` and call `LargeObject.close()` without flushing: `close()` returns normally, reopening the object reads the 3 bytes, and with `commitOnClose` the transaction is committed. Neighbors: a 600000-byte write stores every byte, and `Blob.setBinaryStream(1).write(1)` followed by `Blob.free()` stores the byte and closes every large object. Methods called after `close()` still throw SQLState 55000.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F4 minor: No test closes a `LargeObject` whose output stream still holds buffered bytes, so the suite does not report that `close()` fails there (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-174` · Confidence: high

- Evidence:
  - fact: The tests that write through a large object's stream all empty it before the object is closed: `fs.flush();` in `objectWriteThenRead` (pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:118), `os.close();` in `BlobTest.uploadFile`, and `out.flush();` then `out.close();` in `Jdbc3BlobTest.readWriteStream`.
- Reproducer:

  ```java
  LargeObject lo = lom.open(loId);
  lo.getOutputStream().write(new byte[]{1, 2, 3});
  lo.close(); // current: PSQLException "Exception flushing output stream"; expected: no exception

  try (LargeObject reopened = lom.open(loId)) {
    assertArrayEquals(new byte[]{1, 2, 3}, reopened.read(10));
  }
  ```

- Proposed solution: Add the test with the fix of F1; it fails until then. If F1 is deferred, it is deferred with it.
- Retest: A test writes to `getOutputStream()`, calls `LargeObject.close()` without a flush, and asserts the stored bytes. It fails when `closed` is set before the flush. No such test exists at the reviewed head.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

## Class C2: The claimed protection against concurrent `close()`

Root cause: The second commit removes the lock on which the first commit's claim rests, so neither the code nor a test backs the claim.

### F2 major: Two threads that call `LargeObject.close()` at the same time can still both send `lo_close`, although the first commit message says a lock protects against concurrent close (correctness, concurrency-lifecycle, intent-scope, change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: The second commit removes that lock, and no message says that the protection went with it. A reader who looks up issue 3904 would conclude that concurrent `close()` calls are safe.
- Evidence:
  - fact: Commit 374455f: `guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904`. Commit ec7ce5e: `Remove ResourceLock, simplify checking for closed and add check for close in all functions of LargeObject`.
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:73 declares `private boolean closed;`, and lines 166-169 read it and then set it with no lock or atomic operation.
  - fact: Run without a server: two threads close each of 3000000 objects over a `Fastpath` subclass that counts calls. `lo_close` was sent twice for 1789780 objects at base e3ea9a3, for none at 374455f, and for 14934 at the head.
  - fact: The lock of 374455f has a defect of its own. With one thread in `LargeObject.close()` and another in `close()` of its output stream, the same setup deadlocked after 89 objects: each thread holds one of the two locks (`LargeObject`, `BlobOutputStream`) and waits for the other.
  - fact: docs/content/documentation/thread.md: `The PostgreSQL® JDBC driver is not thread safe.` and `It will be up to the caller to synchronize calls to the driver.`
  - inference: On the server, the second `lo_close` would name a descriptor that is no longer valid and fail, or one that another large object has since reused, and close that object. This was not run against a server.
  - inference: The text of issue 3904 was not available, so whether it reports overlapping `close()` calls is unknown.
- Reproducer:

  ```java
  // Repeat with a new LargeObject whose Fastpath counts the "lo_close" calls
  CyclicBarrier start = new CyclicBarrier(2);
  Callable<Void> close = () -> {
    start.await();
    lo.close();
    return null;
  };
  executor.invokeAll(Arrays.asList(close, close));
  // current:  some iterations send lo_close twice
  // expected: every iteration sends lo_close once
  ```

- Proposed solution: If issue 3904 reports overlapping `close()` calls, exactly one caller has to write the pending output and send `lo_close`, and the flush inside `close()` still has to pass `checkClosed()`. Restoring the lock of the first commit is not enough, because it can deadlock with `BlobOutputStream.close()`. If the issue reports something else, leave synchronization to the caller, as the driver's documentation does, and drop the lock and the protection against concurrent close from the message that lands.
- Retest: Either two threads that close the same object at the same time send exactly one `lo_close` in every iteration of a stress run, with buffered bytes still written, and neither that run nor one that pairs `LargeObject.close()` with `close()` of its output stream deadlocks or leaves the descriptor open. Or no message that lands claims a lock or protection against concurrent close, and the author states that issue 3904 does not report overlapping `close()` calls.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F3 major: No test covers the fix for concurrent close that the first commit claims: a second `close()` while the first is still running (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: Moving `closed = true` back after the `lo_close` call would bring back the second `lo_close`, and no test would fail.
- Evidence:
  - fact: Commit 374455f: `guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904`.
  - fact: Run with a fake `Fastpath` whose `lo_close` blocks while a second thread calls `close()`: base e3ea9a3 sends `lo_open, lo_close, lo_close`; the head sends `lo_open, lo_close`.
  - fact: `closedLargeObjectThrowsException`, the only test the change adds, calls `lo.close()` once, on one thread (pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:172-246).
  - fact: CONTRIBUTING.md:236-237: `In the case of bug fixes, where possible include a new unit test that failed before the fix and passes after it.`
- Reproducer:

  ```java
  // fp: a Fastpath subclass that records function names; its "lo_close" counts down
  // `entered` and then waits for `release`
  LargeObject lo = new LargeObject(fp, 1, LargeObjectManager.READWRITE);
  Future<?> first = executor.submit(() -> { lo.close(); return null; });
  entered.await();
  Future<?> second = executor.submit(() -> { lo.close(); return null; });
  // give the second call time to reach lo_close or return, then:
  release.countDown();
  first.get();
  second.get();
  assertEquals(Arrays.asList("lo_open", "lo_close"), fp.calls);
  // before the change: lo_open, lo_close, lo_close
  ```

- Proposed solution: Add the test with the outcome of F2. If F2 is settled by dropping the claim, this test is not needed; if F2 is deferred, it is deferred with it.
- Retest: A test calls `close()` from a second thread while the first is inside `lo_close`, another does so while the first is flushing buffered output, and each asserts one `lo_close`. The first fails when `closed` is set only after `lo_close`. No such test exists at the reviewed head. If the claim of protection against concurrent close is dropped under F2, no test is needed.

## Findings without a class

### F5 minor: The new test leaves eight of the added closed checks untested, although the commit claims a check "in all functions of LargeObject" (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:172-184` · Confidence: high

- Problem: Each of these eight checks can be deleted without failing a test.
- Evidence:
  - fact: Commit ec7ce5e: `add check for close in all functions of LargeObject`.
  - fact: pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-240 calls only `read(int)`, `write(byte[])`, `seek(int)`, `tell()`, `size()`, `truncate(int)`, `getInputStream()`, and `getOutputStream()`.
  - fact: Run with a fake `Fastpath` on a copy of the head without the `checkClosed()` calls of the eight methods in the reproducer: the calls the test makes still throw SQLState 55000, while the eight methods throw nothing.
  - inference: The checks in `read(byte[], int, int)`, `seek(int)`, `size()`, and `size64()` need no case of their own, because each method first calls another checked method.
- Reproducer:

  ```java
  lo.close();

  // No test calls these on a closed object; expected for each: PSQLException, SQLState 55000
  lo.copy();
  lo.write(new byte[]{1, 2, 3}, 0, 3);
  lo.write(ByteStreamWriter.of(ByteBuffer.wrap(new byte[]{1, 2, 3})));
  lo.seek64(0, LargeObject.SEEK_SET);
  lo.tell64();
  lo.truncate64(0);
  lo.getInputStream(1L);
  lo.getInputStream(1024, 1L);
  ```

- Proposed solution: Add one case for each method in the reproducer.
- Retest: Deleting the `checkClosed()` call from any one of `copy()`, `write(byte[], int, int)`, `write(ByteStreamWriter)`, `seek64`, `tell64`, `truncate64`, `getInputStream(long)`, and `getInputStream(int, long)` makes a test fail. At the reviewed head no test fails.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F6 minor: `closedLargeObjectThrowsException` chains eight copies of the same try/fail/catch block, so the first failure hides the methods after it (tests, simplicity)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-198` · Confidence: high

- Problem: When a method throws another SQLState, the message also names neither the method nor the exception that was thrown.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-240 holds eight blocks that differ only in the call and in the method name inside the `fail` message. Each ends in `assertEquals(PSQLState.OBJECT_NOT_IN_STATE.getState(), e.getSQLState());`, with no message and without `e`.
  - fact: JUnit's `fail` and `assertEquals` throw `AssertionFailedError`, which `catch (PSQLException e)` does not catch, so the test ends at the first mismatch.
  - fact: `assertThrows` is already used in 20 files under pgjdbc/src/test/java.
- Reproducer:

  ```java
  private static void assertClosed(String call, Executable action) {
    PSQLException e = assertThrows(PSQLException.class, action, call);
    assertEquals(PSQLState.OBJECT_NOT_IN_STATE.getState(), e.getSQLState(), () -> call + " threw " + e);
  }

  assertAll(
      () -> assertClosed("read(int)", () -> lo.read(10)),
      () -> assertClosed("tell()", lo::tell));
  // current: only the first broken method is reported; expected: every broken method, by name
  ```

- Proposed solution: Write the check once, in a helper or a `@ParameterizedTest`, and let each method fail under its own name.
- Retest: With the `checkClosed()` calls of `getInputStream()` and `getOutputStream()` both deleted, one test run reports both failures and names both methods. At the reviewed head it reports only the first. Every method the test covers now is still covered.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F7 minor: Neither commit message says what callers now get after `close()`, including that `copy()` stops working (change-description)

no line · Confidence: high

- Problem: Someone who meets the new exception after an upgrade finds no text to search for. `in all functions` is also too broad.
- Evidence:
  - fact: Run with a fake `Fastpath`, `lo.close(); lo.copy();`: base e3ea9a3 sends a second `lo_open` and returns a new object; the head throws `PSQLException: This large object has been closed.` with SQLState 55000.
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:148 and 155: `getOID()` and `getLongOID()` return `oid` without `checkClosed()`. `BlobInputStream` and `BlobOutputStream` use `getLongOID()` in their error messages.
- Proposed solution: State the outcome: after `close()`, every public method except `getOID()`, `getLongOID()`, and `close()` itself throws a `PSQLException` with `This large object has been closed.` (SQLState 55000), and `copy()` used to succeed there.
- Retest: The message that lands quotes `This large object has been closed.` with its SQLState, names the `copy()` change, and does not claim that every method has the check.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F8 minor: `Fixes #Issue 3904` does not reference the issue; write `Fixes #3904` (change-description)

no line · Confidence: high

- Evidence:
  - fact: Commit 374455f ends with `Fixes #Issue 3904`; the second commit names no issue.
  - inference: GitHub links and closes an issue only where the number directly follows `#`, so this text would do neither.
- Proposed solution: Use the closing keyword only if the change fixes the issue, which F2 decides.
- Retest: The commit message or description that lands contains `#3904` as one token, with a closing keyword only if the change fixes the issue.
- Introduced by: 374455ffe788b75d1ca10d7b32f5aeab6da7db8e

### F9 minor: The Javadoc of `close()` does not say that later calls now throw an `SQLException` (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160` (outside the diff) · Confidence: high

- Problem: The change gives use after `close()` a defined result, but a caller cannot learn it from the documentation: the `@throws` lines of the checked methods name only a database-access error or `something goes wrong`.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160: `This method closes the object. You must not call methods in this object after this is called.`
  - fact: A second `close()` returns at lines 166-168, `getOID()` and `getLongOID()` (lines 148-157) have no check, and every other public method starts with `checkClosed()`.
- Proposed solution: State the contract once, on `close()`: `Closes the object. Calling this method again has no effect. On a closed object, {@link #getOID()} and {@link #getLongOID()} still return the OID, and every other method of this class throws an {@link SQLException}.`
- Retest: The Javadoc of `close()` states what a second `close()`, `getLongOID()`, and the other methods do on a closed object, and matches the code.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F10 nit: Deleting the `finalize` comment also deletes the package's only explanation of why a large object must not be closed during garbage collection (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:132-135` (removed line) · Confidence: medium

- Problem: A maintainer who adds leak cleanup through the driver's `LazyCleaner` could send `lo_close` after a commit or rollback, which is the failure the comment records.
- Evidence:
  - fact: The removed text: `the scope of the fd is a transaction, thus if commit or rollback was called before garbage collection ran then the call to close would error out with an invalid large object handle`.
  - fact: A search for `finalize`, `garbage`, and `transaction` in pgjdbc/src/main/java/org/postgresql/largeobject at the head finds only the `commitOnClose` descriptions and the checks that reject auto-commit mode. Neither says that the descriptor ends with the transaction.
- Proposed solution: Drop the commented-out method, and keep the constraint on the `fd` field, for example `the descriptor of the open large object; valid until the transaction ends`.
- Retest: The class still states that the descriptor is valid only within its transaction.
- Introduced by: 374455ffe788b75d1ca10d7b32f5aeab6da7db8e

## Needed to complete the review

- The text of issue 3904 was not available. Whether it reports two threads closing the same object decides whether removing the lock leaves the reported defect unfixed.
- No PostgreSQL server was available, so the new test and the existing large-object tests were not run at the head; a failure there would add a finding.
