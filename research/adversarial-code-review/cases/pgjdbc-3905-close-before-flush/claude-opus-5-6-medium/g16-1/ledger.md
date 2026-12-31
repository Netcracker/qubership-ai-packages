# Review ledger: Closed-state checks and close() rewrite in LargeObject

/var/tmp/eval-247/tmp/tmp.lLWMwugST8/repo · revision ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

Result: REQUEST_CHANGES (3 major, 5 minor, 0 nit)
Axes run: correctness (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 129 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage and diff mutation coverage of :postgresql: 31 of 35 changed lines executed; 31 mutants, 11 killed, 17 survived, 3 not reached); skipped: problem-fit (the change claims no speed, memory, capacity, or usability benefit and answers no feature request), result-fidelity (the change computes and converts no value users read as a result), security (no trust boundary, input handling, secret, or dependency changes), reliability (no timeout, retry, limit, or resumed work changes; the failure paths of close() are covered by concurrency-lifecycle), formats (no hand-written format changes), helm-charts (no Helm chart changes), agent-instructions (no instructions or decision records change), family-sweep (no family qualified: families is empty); failed: none

## Class C1: The closed-object test is a hand-written chain of calls

Root cause: The test repeats one block per method in a single test method, so each further method costs another copy and one failure hides the rest.

### F3 major: `closedLargeObjectThrowsException` calls 8 of the 19 methods that check for a closed object, so the check can be removed from 9 of the others without a test failing (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:185-191` · Confidence: high

- Problem: The second commit claims a `check for close in all functions of LargeObject`.
- Evidence:
  - fact: The test calls `read(int)`, `write(byte[])`, `seek(int)`, `tell()`, `size()`, `truncate(int)`, `getInputStream()`, and `getOutputStream()`.
  - fact: In the mutation run on the changed lines, removing `checkClosed()` fails no test at pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java lines 139 (`copy`), 223 (`read(byte[], int, int)`), 256 and 270 (`write`), 288 (`seek(int, int)`), 304 (`seek64`), 342 (`tell64`), 373 (`size64`), 406 (`truncate64`), 435 and 450 (`getInputStream`).
  - fact: Each of these 11 methods throws SQLState 55000 on a closed object at the head. At e3ea9a3 none does: `copy()` and the two `getInputStream` overloads throw nothing, and the other eight throw 42704 from the server. A case for each can therefore fail.
  - inference: Lines 223 and 373 are not observable on their own, because the first method that `read(byte[], int, int)` and `size64()` call makes the same check.
- Reproducer:

  ```java
  // cases to add, each on its own closed object; expected: PSQLException with SQLState 55000
  lo.copy();
  lo.read(new byte[1], 0, 1);
  lo.write(new byte[1], 0, 1);
  lo.write(ByteStreamWriter.of(ByteBuffer.wrap(new byte[1])));
  lo.seek(0, LargeObject.SEEK_SET);
  lo.seek64(0, LargeObject.SEEK_SET);
  lo.tell64();
  lo.size64();
  lo.truncate64(0);
  lo.getInputStream(1L);
  lo.getInputStream(1024, 1L);
  ```

- Proposed solution: Cover every method that makes the check. In the parameterized form that F7 proposes, each is one row.
- Retest: A test calls each of the 11 methods on a closed object and asserts SQLState 55000. Removing `checkClosed()` from any one of `copy`, `write(byte[], int, int)`, `write(ByteStreamWriter)`, `seek(int, int)`, `seek64`, `tell64`, `truncate64`, `getInputStream(long)`, or `getInputStream(int, long)` fails a test.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F7 minor: `closedLargeObjectThrowsException` chains eight copies of one try/fail/catch block, so the first missing check hides the others, and the failure names neither the method nor the error (tests,simplicity)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-198` · Confidence: high

- Evidence:
  - fact: With `checkClosed()` removed from both `read(int)` and `tell()`, the run reports one failure, `AssertionFailedError: expected: <55000> but was: <42704>` at pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:190, and does not mention `tell()`.
  - fact: The eight blocks (pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-240) differ only in the call and in the method name in the `fail` message. `assertEquals(PSQLState.OBJECT_NOT_IN_STATE.getState(), e.getSQLState());` has no message and drops `e`.
  - fact: `assertThrows` and `@ParameterizedTest` are already used in the test sources of this module.
- Proposed solution: Make each method a named row of one `@ParameterizedTest` that closes the object, calls the method in `assertThrows(PSQLException.class, ...)`, and compares the SQLState with the caught exception in the assertion message.
- Retest: With `checkClosed()` removed from both `read(int)` and `tell()`, the report names both methods and shows the exception each one threw.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

## Findings without a class

### F1 major: `LargeObject.close()` sets `closed` before it flushes the output stream, so with unflushed bytes in `getOutputStream()` it throws and the data is lost (concurrency-lifecycle,correctness,comments,compatibility,tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-180` · Confidence: high

- Problem: It happens when a caller closes the `LargeObject` rather than the stream, and in `Blob.free()` after `Blob.setBinaryStream(pos)`. The exception also skips `lo_close` and, for an object opened with `commitOnClose`, the commit. A second `close()` returns silently, so a caller that retries and commits stores an object without the data.
- Evidence:
  - fact: `closed = true;` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169) runs before `os.flush();` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:174). `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition);` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:212), and that method now starts with `checkClosed();` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:256).
  - fact: The reproducer on PostgreSQL 17 stores 3 bytes at e3ea9a3 and at 374455f. At the head it throws `PSQLException: Exception flushing output stream`, caused by `IOException: Can not flush large object`, caused by `PSQLException: This large object has been closed.`; the second `close()` throws nothing, and the object holds 0 bytes.
  - fact: The same exception occurs at the head, and not at e3ea9a3, for a single `OutputStream.write(int)`, for `Blob.setBinaryStream(1).write(new byte[]{1, 2, 3})` followed by `Blob.free()`, and for an object opened with `commitOnClose`, whose transaction stays `OPEN` instead of `IDLE`.
  - fact: No test covers the case: in the mutation run on the changed lines, removing the `os.flush()` call from `close()` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:174) fails no test.
  - fact: With the suggested change, all these cases store their data, and LargeObjectManagerTest, the BlobTest classes, BlobTransactionTest, and Jdbc3BlobTest pass.
- Reproducer:

  ```java
  con.setAutoCommit(false);
  LargeObjectManager lom = con.getLargeObjectAPI();
  long loId = lom.createLO();
  LargeObject lo = lom.open(loId);
  lo.getOutputStream().write(new byte[]{1, 2, 3});
  lo.close();
  // current: PSQLException: Exception flushing output stream
  // expected: no exception
  try (LargeObject reopened = lom.open(loId)) {
    assertArrayEquals(new byte[]{1, 2, 3}, reopened.read(10));
  }
  ```

- Proposed solution: Add the reproducer to `LargeObjectManagerTest` along with the suggested change. That change does not make concurrent `close()` calls safe: it widens the gap between the check and the assignment, which F2 is about.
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

- Retest: Write 3 bytes to `getOutputStream()` and call `LargeObject.close()` without flushing: it does not throw, and the reopened object holds the 3 bytes. The same holds for one byte written with `OutputStream.write(int)`, for `Blob.setBinaryStream(1).write(...)` followed by `Blob.free()`, and for an object opened with `commitOnClose`, whose transaction is committed after `close()`. After `close()`, `write` still throws SQLState 55000. A test covers the unflushed case and fails when the flush is removed from `close()`.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F2 major: The first commit claims to protect against concurrent `close()`, but the second removes the lock, and two threads can still both run `lo_close` (change-description,concurrency-lifecycle,intent-scope,tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: When both threads pass the check, the second `lo_close` fails on the server and aborts the caller's transaction. The history, or a squash that joins both messages, says that issue 3904 was fixed by a lock the merged code does not have.
- Evidence:
  - fact: Commit 374455f: `guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904`. Commit ec7ce5e: `Remove ResourceLock, simplify checking for closed [...]`.
  - fact: `private boolean closed;` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:73) is neither volatile nor guarded, and `close()` reads it at line 166 and sets it at line 169.
  - fact: Two threads released together, each closing the same object, on PostgreSQL 17: 5000 of 5000 rounds fail at e3ea9a3, none at 374455f, and 1177 of 5000 at the head, with `ERROR: invalid large-object descriptor: 0` and the transaction in state `FAILED`. The race is older than this change; the change narrows it but does not remove it.
  - fact: `The PostgreSQL® JDBC driver is not thread safe.` and `It will be up to the caller to synchronize calls to the driver.` (docs/content/documentation/thread.md:9-11), so leaving `close()` unguarded is consistent with the documentation.
  - inference: Whether issue 3904 reports this race was not checked: its text was not available to the review.
- Reproducer:

  ```java
  // repeat a few thousand times, each with a new LargeObject, and con.rollback() after each
  AtomicInteger ready = new AtomicInteger(2);
  Runnable close = () -> {
    ready.decrementAndGet();
    while (ready.get() != 0) { }
    lo.close(); // record the SQLException
  };
  // run `close` in two threads and join both
  // current: some rounds fail with "ERROR: invalid large-object descriptor: 0"
  // expected by the commit message: no round fails
  ```

- Proposed solution: Drop the claim from the message that is merged, and refer to issue 3904 without closing it unless the final code fixes what it reports. If the issue reports this race, the code has to handle it: only one caller may flush and send `lo_close`, and the flush must still be able to write through the object. Holding a lock in `close()` across the flush, as 374455f did, can deadlock: `BlobOutputStream.close()` takes the stream's lock before it calls `LargeObject.close()`, the opposite order.
- Retest: Either no commit message or description that is merged claims protection against concurrent `close()` or closes issue 3904 on that ground, or two threads that call `close()` on one `LargeObject` at once send `lo_close` exactly once and neither call throws. In the second case the same holds with unflushed output, a test covers it, and closing the stream in one thread and the `LargeObject` in the other does not deadlock. If issue 3904 reports this race, only the second outcome settles it.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F4 minor: Neither commit message says that calls which used to succeed on a closed `LargeObject` now throw (change-description)

no line · Confidence: high

- Problem: An application that calls `copy()` on a closed object to reopen it breaks on upgrade. Calls that already failed on the server now fail with another message and SQLState, which matters to code that matches either.
- Evidence:
  - fact: Commit ec7ce5e says only `add check for close in all functions of LargeObject`.
  - fact: On PostgreSQL 17, `copy()`, `getInputStream()` with its two overloads, and `getOutputStream()` return normally on a closed object at e3ea9a3; at the head they throw `PSQLException: This large object has been closed.`
  - fact: `read(1)` after `close()` fails with `ERROR: invalid large-object descriptor: 0`, SQLState 42704, at e3ea9a3, and with `This large object has been closed.`, SQLState 55000, at the head.
  - fact: CONTRIBUTING.md, Git Commit Guidelines: `The body should include the motivation for the change and contrast this with previous behavior.` and `The footer should contain any information about **Breaking Changes**`.
- Proposed solution: State in the commit body that every method except `getOID()`, `getLongOID()`, and `close()` now throws `This large object has been closed.` with SQLState 55000 after `close()`, and name `copy()`, `getInputStream()`, and `getOutputStream()` as calls that used to succeed.
- Retest: The message that is merged names the exception and SQLState a caller gets after `close()`, and names `copy()` and the stream getters as calls that used to succeed.

### F6 minor: The `close()` Javadoc still only forbids later calls and does not say that they now throw (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160` (outside the diff) · Confidence: high

- Problem: Callers see the new contract nowhere: it is documented only on the private `checkClosed()`.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160: `This method closes the object. You must not call methods in this object after this is called.`
  - fact: `getOID()` and `getLongOID()` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:148-157) make no check, and a repeated `close()` returns at once (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-168).
- Proposed solution: Say that methods which access the object throw an `SQLException` after it is closed, that `getOID()` and `getLongOID()` still work, and that closing again has no effect.
- Retest: The published Javadoc of `LargeObject` states what a call after `close()` does, and which methods stay usable.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F8 minor: No test covers a second `close()` after `lo_close` failed, which the change turns from an error into a no-op (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: A later edit that moves the assignment of `closed` behind `lo_close` again would undo this without a test failing.
- Evidence:
  - fact: The reproducer passes at the head. At e3ea9a3 the second `close()` throws `ERROR: current transaction is aborted, commands ignored until end of transaction block`.
  - fact: At e3ea9a3 `closed = true;` follows `fp.fastpath("lo_close", args);`. At the head it comes first (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169).
- Reproducer:

  ```java
  @Test
  void closeAfterAFailedCloseDoesNothing() throws Exception {
    try (PgConnection con = (PgConnection) TestUtil.openDB()) {
      con.setAutoCommit(false);
      LargeObjectManager lom = con.getLargeObjectAPI();
      LargeObject lo = lom.open(lom.createLO());
      // abort the transaction, so that lo_close fails
      assertThrows(PSQLException.class, () -> con.execSQLUpdate("select broken syntax from"));
      assertThrows(PSQLException.class, lo::close);
      lo.close(); // base: throws again; head: no-op
    }
  }
  ```

- Proposed solution: If the no-op is intended, add the case; it also passes with the change suggested in F1. Otherwise decide what `close()` promises after a failure, and test that.
- Retest: A test makes the first `close()` fail in an aborted transaction and asserts the promised outcome of the second. For the no-op, it fails when the assignment of `closed` moves after the `lo_close` call.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F9 minor, pre-existing: No test closes an object opened with `commitOnClose`, so the rewritten `close()` could drop the commit unnoticed (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:186-189` · Confidence: high

- Evidence:
  - fact: No test executes `conn.commit();` (pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:188), so no test fails when the call is removed.
  - fact: The only test that passes `commitOnClose` passes `false`: `loManager.open(0, false);` (pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:57), a line older than this change.
  - fact: Without unflushed stream output, the commit still happens at the head: after `write`, `close()`, and `rollback()`, the reopened object holds the byte.
- Reproducer:

  ```java
  @Test
  void closeCommitsWhenOpenedWithCommitOnClose() throws Exception {
    try (PgConnection con = (PgConnection) TestUtil.openDB()) {
      con.setAutoCommit(false);
      LargeObjectManager lom = con.getLargeObjectAPI();
      long loId = lom.createLO();
      LargeObject lo = lom.open(loId, true);
      lo.write(new byte[]{1});
      lo.close();
      con.rollback(); // must have nothing left to undo
      try (LargeObject reopened = lom.open(loId)) {
        assertEquals(1, reopened.size());
      }
      lom.delete(loId);
      con.commit();
    }
  }
  ```

- Proposed solution: Add the case to `LargeObjectManagerTest`.
- Retest: A test opens an object with commitOnClose = true, writes, closes, rolls back, and still finds the data. It fails when conn.commit() is removed from close().
- Disposition: extend_scope
- Follow-up: not filed

## Held until the code is settled

### F5 minor: `Fixes #Issue 3904` does not link or close the issue, and neither commit has the `<type>: <subject>` header that CONTRIBUTING.md requires (change-description)

no line · Confidence: high

- Problem: GitHub recognizes a closing keyword only when the number directly follows the `#`.
- Evidence:
  - fact: Commit 374455f ends its 129-character subject with `Fixes #Issue 3904`. Both commits consist of a subject only.
  - fact: CONTRIBUTING.md, Commit Message Format: `<type>: <subject>`, and `Any line of the commit message cannot be longer 100 characters!`
- Proposed solution: Use a `fix:` subject that names the effect, such as `fix: reject calls on a closed LargeObject`, and refer to the issue in the footer: `Fixes #3904` if the final code fixes what it reports, and a plain `#3904` otherwise.
- Retest: Each commit that is merged has a `<type>: <subject>` header and no line over 100 characters, and refers to the issue as `#3904`, with a closing keyword only if the code fixes it.

## Needed to complete the review

- The text of issue 3904 was not available, so whether the final code fixes what the issue reports is unchecked.
