# Review ledger: Remove ResourceLock, simplify checking for closed and add check for close in all functions of LargeObject

git range e3ea9a3bfce6..ec7ce5e9f3bc · revision ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

Result: REQUEST_CHANGES (3 major, 6 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 129 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 53 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage 31 of 35 changed lines, 7 of 10 branches; mutation 11 of 31 killed; full :postgresql suite passed on PostgreSQL 17), family-sweep (closed-state swept over 13 sites, 11 right and 2 wrong; root-cause finding F12); skipped: problem-fit (no claim of a user benefit such as speed or capacity, and no feature request), result-fidelity (no computed value that users read as a result), security (no trust boundary, input handling, secret, or dependency changed), reliability (no timeout, retry, limit, or replaced mechanism; failure paths of close() are covered by correctness and concurrency-lifecycle), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: none

## Class C1: `close()` uses one flag for two decisions

Root cause: The single `closed` flag decides both which call performs the close and whether other calls are refused, but the first has to be decided atomically at the start of `close()` and the second only after its final flush; F12 separates the two.

### F1 major: `LargeObject.close()` sets `closed` before it flushes the output stream, so the flush is refused and the buffered bytes are lost (concurrency-lifecycle, correctness, comments, compatibility, tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-180` · Confidence: high

- Problem: This happens whenever the object is closed while the stream from `getOutputStream()` still holds unflushed bytes: directly, by try-with-resources on the `LargeObject` alone, through the input stream of the same object, or by `Blob.free()` after `setBinaryStream()`. The exception also skips `lo_close` and, with `commitOnClose`, the commit. A second `close()` returns silently, so the caller cannot retry.
- Evidence:
  - fact: `closed = true;` (LargeObject.java:169) runs before `os.flush();` (LargeObject.java:174). `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition);` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:212), and `write(byte[], int, int)` now starts with `checkClosed();` (LargeObject.java:256).
  - fact: The reproducer on PostgreSQL 17 at ec7ce5e throws `PSQLException: Exception flushing output stream`, caused by `IOException: Can not flush large object`, caused by `PSQLException: This large object has been closed.`, and the object has 0 bytes. It passes at e3ea9a3 and at 374455f.
  - fact: Closing through `Blob.free()` or `lo.getInputStream().close()` with bytes pending also stores 0 bytes at ec7ce5e and 3 at e3ea9a3. With `lom.open(oid, READWRITE, true)`, the transaction is still `OPEN` after two `close()` calls at ec7ce5e and `IDLE` after the first at e3ea9a3.
  - fact: With one byte pending in each of two streams from `Blob.setBinaryStream()` (positions 1 and 3), the first and the second `Blob.free()` each throw for one stream, the third returns, and the blob is empty after the commit. At e3ea9a3 the first `free()` stores both bytes.
  - fact: The whole suite stays green: removing the `os.flush()` call from `close()` fails no test, and lines 175-176, the failed flush, are never executed.
  - fact: With `closed = true` only moved below the flush block, the reproducer passes, but after a failed flush and a rollback a second `close()` sends `lo_close` for the old descriptor. That closes another large object opened in the new transaction under the same number, whose next `write` fails with `invalid large-object descriptor: 0`; with no such object, the new transaction is aborted. e3ea9a3 does the same; at ec7ce5e the second `close()` does nothing.
- Reproducer:

  ```java
  con.setAutoCommit(false);
  LargeObjectManager lom = con.getLargeObjectAPI();
  long loId = lom.createLO();
  LargeObject lo = lom.open(loId);
  lo.getOutputStream().write(new byte[]{7, 7, 7});
  lo.close();
  // current:  PSQLException: Exception flushing output stream
  // expected: no exception
  try (LargeObject reopened = lom.open(loId)) {
    assertArrayEquals(new byte[]{7, 7, 7}, reopened.read(4));
  }
  ```

- Proposed solution: F12 fixes this. The lost bytes cannot wait for it: if F12 is deferred, restore `close()` as it is at e3ea9a3, with `closed = true` after `lo_close`, and keep the new `checkClosed()` calls in the other methods. Either way, add a test for the buffered bytes.
- Retest: Tests cover these cases. (1) Write a few bytes to `getOutputStream()`, call `LargeObject.close()` without flushing, reopen the object, and read the same bytes back; this fails at ec7ce5e. (2) The same through `Blob.setBinaryStream(1)` and `Blob.free()`, also with a second stream open, and with `commitOnClose`, where the transaction is idle after `close()`; all fail at ec7ce5e. (3) Open with `LargeObjectManager.READ`, write to the output stream, and call `close()`: it throws. After a rollback, open another large object and call `close()` on the first again: it returns, and the other object is still usable. Case (3) does not apply if `close()` is restored as at e3ea9a3, where it fails too. Calls such as `lo.write(...)` after a close still throw SQLState 55000.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F2 major: Two concurrent `close()` calls can still both send `lo_close` and abort the transaction, although the first commit says the change protects against concurrent close (concurrency-lifecycle, correctness, change-description, intent-scope, tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169` · Confidence: high

- Problem: The second commit removes the lock that the first one added for this. When both threads read `closed` as `false`, the server rejects the second `lo_close`, and the uncommitted work of the transaction is lost. No test closes one object from two threads.
- Evidence:
  - fact: 374455f: "guard closed flag with a reentrant lock to protect against concurrent close. Fixes #Issue 3904". ec7ce5e: "Remove ResourceLock, simplify checking for closed", with no reason given.
  - fact: `private boolean closed;` (LargeObject.java:73) is checked at line 166 and set at line 169 in separate steps, under no lock.
  - fact: The reproducer on PostgreSQL 17, 5000 rounds: one call failed with `ERROR: invalid large-object descriptor: 0` and left the transaction failed in 3792 rounds at e3ea9a3, in 0 at 374455f, and in 210 at ec7ce5e. With only F1 fixed, it failed in 3324, because the flag is then set later.
  - fact: The lock of 374455f deadlocks when one thread closes the object and another closes its output stream with bytes pending: `LargeObject.close()` holds its lock and waits for the stream's lock in `os.flush()`, while `BlobOutputStream.close()` holds the stream's lock and calls `lo.close();` (pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:231).
  - fact: With a separate `AtomicBoolean` that picks the closing call, and F1 fixed, the reproducer passes in all rounds. When one thread closes the object and the other its output stream, `LargeObject.close()` still failed in 2886 of 5000 rounds with `BlobOutputStream is closed` and skipped `lo_close`. Skipping the flush of a stream that is already closed brought that to 0, and the large object and `Blob` tests pass.
  - fact: A read during a close is a different case: `lo.read(1)` in one thread against `lo.close()` in another aborted the transaction in 4393 of 5000 rounds at e3ea9a3, in 519 at ec7ce5e, and in 1345 with F12 fixed. The Javadoc of `close()` (LargeObject.java:160) already forbids it: "You must not call methods in this object after this is called." A fix need not cover it, and the commit messages should not claim it.
- Reproducer:

  ```java
  // `pool` has two threads, `con` has autocommit off, the object `loId` exists
  for (int i = 0; i < 5000; i++) {
    LargeObject lo = lom.open(loId);
    AtomicInteger ready = new AtomicInteger();
    Callable<Void> close = () -> {
      ready.incrementAndGet();
      while (ready.get() < 2) {
        // wait until both threads are running
      }
      lo.close();
      return null;
    };
    Future<Void> first = pool.submit(close);
    Future<Void> second = pool.submit(close);
    // current:  in some rounds one call throws ERROR: invalid large-object descriptor: 0
    // expected: neither call throws
    first.get();
    second.get();
    con.rollback();
  }
  ```

- Proposed solution: F12 fixes this; add a test that repeats the concurrent close. If F12 is deferred, drop the claim of protection against concurrent close from the commit messages, and leave issue 3904 open if that is what it reports.
- Retest: Two threads, released together, call `close()` on one `LargeObject` in thousands of rounds: neither call throws, and the transaction stays usable. The same holds, with bytes pending, when one thread closes the object and the other the stream from `getOutputStream()`; neither thread blocks forever, and the bytes are stored. Both fail at ec7ce5e. A test covers the concurrent close. Alternatively, the messages that land no longer claim protection against concurrent close, and they close issue 3904 only if it reports something else that the change fixes.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F12 major: `LargeObject.close()` uses one flag for two decisions, which call performs the close and when other calls are refused, so no place to set the flag is right (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-176` · Confidence: high

- Problem: Which call closes has to be settled when `close()` starts, and refusing calls has to wait until its own flush has ended. Set early, the flag loses buffered bytes (F1); set late, it lets a second thread send `lo_close` again (F2). Of the 13 places that decide or rely on the closed state of a large object, this is the only one the change has to correct.
- Evidence:
  - fact: `closed = true;` (LargeObject.java:169) stands before `os.flush();` (line 174), and it is a separate step from the check `if (closed) {` (line 166).
  - fact: At e3ea9a3, where the flag is set after `lo_close`, the bytes are stored, but two concurrent `lo.close()` calls abort the transaction far more often than at ec7ce5e: in 3792 against 210 of 5000 rounds (F2).
  - fact: With the two decisions separated as proposed, the bytes are stored, also through `Blob.free()` and with `commitOnClose`. In 5000 rounds each, `lo.close()` against `lo.close()` and against `os.close()` had no failure and lost no bytes. After a failed `lo.close()` and a rollback, a second one left another open large object usable. The existing large object and `Blob` tests pass.
- Proposed solution: Separate the two decisions in `LargeObject.close()`:
  
  - The first call claims the close atomically, for example with `AtomicBoolean.compareAndSet`; every later call returns.
  - `checkClosed()` starts to refuse calls when the flush has ended, whether it succeeded, failed, or had nothing to do. `lo_close` follows unless the flush failed.
  
  Hold no `LargeObject` lock across `os.flush()`, and count a stream that its own `close()` has already finished as flushed; F2 shows the deadlock and the `BlobOutputStream is closed` failure that follow otherwise.
  
  If the change gives up the claim about concurrent close, it can do without this: restoring `close()` as at e3ea9a3 and keeping the new `checkClosed()` calls fixes F1.
  
  The places that decide or rely on the closed state:
  
  - `LargeObject.java:165` `close()`: wrong, fixed here
  - `BlobOutputStream.java:224` `close()`: wrong after a failed flush, older than this change; F13 describes the follow-up
  - `LargeObject.java:83` `checkClosed()` and its 19 callers: right
  - `LargeObject.java:148` `getOID()` and `:155` `getLongOID()`: right, they stay usable after a close
  - `BlobOutputStream.java:242` `checkClosed()`: right
  - `BlobInputStream.java:250` `close()` and `:338` `getLo()`: right
  - `AbstractBlobClob.java:55` `free()`, `:259` `checkFreed()`, `:266` `getLo()`: right
  - `PgPreparedStatement.java:1259` `createBlob()`, `:1289` `setBlob()`, `:1379` `setClob()`: right
- Retest: (1) `lo.close()` with bytes pending in its output stream stores them. (2) Two concurrent closes, `lo.close()` with `lo.close()` and, with bytes pending, `lo.close()` with `os.close()`, do not throw over thousands of rounds, and the transaction stays usable. (3) After a failed `lo.close()`, a rollback, and the opening of another large object, a second `lo.close()` returns and leaves the other object usable. (4) Calls such as `lo.write(...)` after a close still throw SQLState 55000. (1) and (2) fail at ec7ce5e. If `close()` is restored as at e3ea9a3 and the messages that land no longer claim protection against concurrent close, (1) and (4) are enough.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

## Class C2: The closed-object test copies a block per method

Root cause: `closedLargeObjectThrowsException` repeats a try/fail/catch block for each method in one test, so further methods are costly to add and the first failure hides the rest.

### F3 minor: Nine of the methods that gained `checkClosed()` are not tested on a closed object, so removing their check fails no test (tests)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:185-191` · Confidence: high

- Problem: The second commit claims a check "in all functions of LargeObject". Untested are `copy()`, `write(byte[], int, int)`, `write(ByteStreamWriter)`, `seek(int, int)`, `seek64`, `tell64`, `truncate64`, `getInputStream(long)`, and `getInputStream(int, long)`.
- Evidence:
  - fact: With the check removed from these nine methods, at LargeObject.java lines 139, 256, 270, 288, 304, 342, 406, 435, and 450 (and from `read(byte[], int, int)` and `size64()`, which call a checked method), `closedLargeObjectThrowsException` still passes, while all nine cases of the reproducer fail. At ec7ce5e all nine pass.
  - fact: PIT, run with all tests of `:postgresql`, reports the removal of `checkClosed` as survived for the same nine lines.
  - fact: At e3ea9a3, `copy()` and the `getInputStream` overloads throw nothing after `close()`; the other six throw `invalid large-object descriptor: 0` with SQLState 42704.
- Reproducer:

  ```java
  static Arguments call(String name, ThrowingConsumer<LargeObject> call) {
    return argumentSet(name, call);
  }

  static Stream<Arguments> callsRefusedAfterClose() {
    return Stream.of(
        call("copy()", lo -> lo.copy()),
        call("write(byte[], int, int)", lo -> lo.write(new byte[1], 0, 1)),
        call("write(ByteStreamWriter)",
            lo -> lo.write(ByteStreamWriter.of(ByteBuffer.wrap(new byte[1])))),
        call("seek(int, int)", lo -> lo.seek(0, LargeObject.SEEK_SET)),
        call("seek64(long, int)", lo -> lo.seek64(0, LargeObject.SEEK_SET)),
        call("tell64()", lo -> lo.tell64()),
        call("truncate64(long)", lo -> lo.truncate64(0)),
        call("getInputStream(long)", lo -> lo.getInputStream(1)),
        call("getInputStream(int, long)", lo -> lo.getInputStream(1, 1)));
  }

  @ParameterizedTest
  @MethodSource("callsRefusedAfterClose")
  void aClosedLargeObjectRefusesTheCall(ThrowingConsumer<LargeObject> call) throws Exception {
    try (PgConnection con = (PgConnection) TestUtil.openDB()) {
      con.setAutoCommit(false);
      LargeObjectManager lom = con.getLargeObjectAPI();
      LargeObject lo = lom.open(lom.createLO());
      lo.close();
      PSQLException e = assertThrows(PSQLException.class, () -> call.accept(lo));
      assertEquals(PSQLState.OBJECT_NOT_IN_STATE.getState(), e.getSQLState(), e::toString);
    }
  }
  ```

- Proposed solution: Cover every method that calls `checkClosed()`, for example as cases of one parameterized test that also takes over the eight calls of the existing test.
- Retest: For each of the nine methods, removing its `checkClosed()` call makes a test fail.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F4 minor: `closedLargeObjectThrowsException` chains eight copies of one try/fail/catch block, so the first failure hides the other calls and does not name the method (tests, simplicity)

`pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:185-198` · Confidence: high

- Problem: A wrong SQLState prints only the two codes, without the exception that carried it.
- Evidence:
  - fact: With `checkClosed()` removed from both `write(byte[])` and `tell()`, the test reports one failure, `expected: <55000> but was: <42704>`, and never reaches `tell()`. The parameterized test of F3 reports both, as `[4] write(byte[])` and `[10] tell()`, each with `ERROR: invalid large-object descriptor: 0`.
  - fact: CONTRIBUTING.md, *Test*: "failing test should look like a good bug report. Thus `Assert.fail()` is bad" and "Consider using "single assertion" per test method".
  - fact: The eight blocks differ only in the method called and its name in the `fail()` message. The package already uses `assertThrows`, for example in ArraysTest.java:23.
- Proposed solution: The parameterized test in F3, with these eight calls as further cases, replaces the blocks. If F3 is deferred, defer this with it.
- Retest: With the `checkClosed()` call removed from both `write(byte[])` and `tell()`, the report shows two failures, each naming its method and including the text of the exception it got.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

## Class C3: The commits do not yet carry the message that should land

Root cause: The two commits record the steps of the work, without a type, a body, or the outcome for callers, instead of one message that describes the final change.

### F5 minor: Neither commit message says that `copy()`, `getInputStream()`, and `getOutputStream()`, which used to work on a closed `LargeObject`, now throw (change-description)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:138-141` · Confidence: high

- Problem: Code that keeps a closed object and calls `copy()` on it fails after the upgrade, and the history gives its owner no hint.
- Evidence:
  - fact: On PostgreSQL 17, after `lo.close()` in the same transaction, `lo.copy()` returns a usable object at e3ea9a3, and `getInputStream()` and `getOutputStream()` return a stream. At ec7ce5e each throws `This large object has been closed.` with SQLState 55000.
  - fact: The only text about it is in the header of ec7ce5e: "add check for close in all functions of LargeObject". Neither commit has a body.
  - fact: CONTRIBUTING.md, *Body*: "The body should include the motivation for the change and contrast this with previous behavior." *Footer*: "The footer should contain any information about **Breaking Changes**".
- Proposed solution: Add a commit body that states the new outcome and names the methods that worked on a closed object before. If breaking `copy()` is not intended, leave the check out of it.
- Retest: The message that lands says that a call on a closed object throws `This large object has been closed.` (SQLState 55000), and that this now includes `copy()` and the stream getters; or those methods work again after `close()`.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

## Findings without a class

### F6 minor: The Javadoc of `close()` says only that other methods must not be called afterwards, not that they now throw (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160` (outside the diff) · Confidence: high

- Problem: The exception is the public contract this change adds, and no public Javadoc states it.
- Evidence:
  - fact: LargeObject.java:160: "This method closes the object. You must not call methods in this object after this is called."
  - fact: After `close()`, the read, write, seek, tell, size, truncate, stream, and `copy()` methods throw SQLState 55000. `getOID()` and `getLongOID()` have no check, and a repeated `close()` returns.
  - fact: The only text that states the exception is on the private `checkClosed()` (LargeObject.java:78-82).
- Proposed solution: State the rule once, in the `close()` comment: methods that access the large object throw an `SQLException` after it is closed, and closing it again has no effect.
- Retest: The public Javadoc of `LargeObject` says what a call after `close()` does, including a repeated `close()`.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F7 minor, pre-existing: No test closes a `LargeObject` opened with `commitOnClose`, so the commit in the rewritten `close()` never runs in the suite (tests)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:186-189` · Confidence: high

- Evidence:
  - fact: JaCoCo, over the full `:postgresql:test` run, lists line 188, `conn.commit();`, as not executed.
  - fact: The reproducer passes at ec7ce5e and fails with `large object ... does not exist` when the `conn.commit()` call is removed. The commit itself works; only the test is missing.
- Reproducer:

  ```java
  @Test
  void closeCommitsWhenOpenedWithCommitOnClose() throws Exception {
    try (PgConnection con = (PgConnection) TestUtil.openDB();
        PgConnection other = (PgConnection) TestUtil.openDB()) {
      con.setAutoCommit(false);
      long loId = con.getLargeObjectAPI().createLO();
      con.getLargeObjectAPI().open(loId, true).close();
      con.rollback();
      other.setAutoCommit(false);
      // throws if the object was not committed
      other.getLargeObjectAPI().open(loId).close();
    }
  }
  ```

- Proposed solution: Add the test in the reproducer beside the existing one.
- Retest: A test opens a large object with `commitOnClose` set to true, closes it, and sees the committed object from another connection; it fails when `conn.commit()` is removed.
- Disposition: extend_scope
- Follow-up: not filed

### F10 nit: Removing the `finalize()` comment also removes the only explanation of why a cleaner must not close an abandoned `LargeObject` (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:129-138` (removed line) · Confidence: medium

- Problem: The constraint still holds: the descriptor belongs to the transaction. A cleaner that calls `close()` would send `lo_close` after the transaction ended, where it fails or closes another object's descriptor.
- Evidence:
  - fact: Removed text: "the scope of the fd is a transaction, thus if commit or rollback was called before garbage collection ran then the call to close would error out with an invalid large object handle".
  - fact: Descriptor numbers are reused: at e3ea9a3, `tell()` on a closed object succeeded after `copy()` had opened a new descriptor in the same transaction.
  - fact: The remaining comment on `fd` (LargeObject.java:69) says only "the descriptor of the open large object". The driver has a cleaner a maintainer could reach for, `org.postgresql.util.LazyCleanerImpl`.
- Proposed solution: Keep the fact, not the dead `finalize()`: one sentence at the `fd` field saying that the descriptor is valid only until the end of the transaction, so a cleaner must not close it.
- Retest: A comment in `LargeObject` states that the descriptor is valid only within its transaction.
- Introduced by: 374455ffe788b75d1ca10d7b32f5aeab6da7db8e

### F11 nit, pre-existing: `// true here as we dont care!!` refers to an argument that the `lo_close` call does not have (comments)

`pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:185` · Confidence: high

- Evidence:
  - fact: LargeObject.java:185 calls `fastpath(String name, FastpathArg[] args)` (pgjdbc/src/main/java/org/postgresql/fastpath/Fastpath.java:147), which takes no boolean.
  - inference: The comment probably dates from the deprecated overload `fastpath(String name, boolean resulttype, FastpathArg[] args)` (Fastpath.java:124).
- Suggestion:

  ```java
      fp.fastpath("lo_close", args);
  ```

- Retest: The `lo_close` line has no comment about a `true` argument.
- Disposition: extend_scope
- Follow-up: not filed

## Held until the code is settled

### F8 minor: The second commit undoes the lock the first one adds; squash them (change-description)

no line · Confidence: high

- Problem: Under a rebase merge, `git log` and `git blame` would keep a `ResourceLock` that never shipped. A squash merge already covers this.
- Evidence:
  - fact: 374455f adds `private final ResourceLock lock` and wraps `close()` in it; ec7ce5e removes both.
  - fact: Recent commits on the target branch come both with and without a `(#n)` suffix, so the merge method is not certain.
- Retest: The branch, or the squash commit, has one commit for this change, with no commit that adds a lock a later one removes.
- Introduced by: ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539

### F9 minor: The commit headers do not follow the repository's format, and `Fixes #Issue 3904` does not link the issue (change-description)

no line · Confidence: high

- Problem: The repository generates its change log from commit messages, and the merge will neither link nor close issue 3904.
- Evidence:
  - fact: CONTRIBUTING.md, *Commit Message Format*: the header is `<type>: <subject>`, and "Any line of the commit message cannot be longer 100 characters!". The headers of 374455f and ec7ce5e have no type and are 129 and 105 characters long.
  - fact: CONTRIBUTING.md: "we use the git commit messages to **generate the change log**".
  - inference: GitHub recognizes a closing keyword followed by `#3904`; `#Issue 3904` is not an issue reference.
- Proposed solution: For example, `fix: reject calls on a closed LargeObject`, with `Fixes #3904` in the footer if the final code does fix that issue.
- Retest: The header has a type from CONTRIBUTING.md and at most 100 characters, and the issue is cited as `#3904`.

## Older than this change

### F13 major, pre-existing: When its flush fails, `BlobOutputStream.close()` leaves the stream and its `LargeObject` open, so a repeated `close()` can write the old bytes into another large object (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:226-233` (outside the diff) · Confidence: high

- Problem: This happens when the first `close()` fails, for example in an aborted transaction, the caller rolls back and opens another large object, and the stream is closed again. The server reuses the descriptor number, so the second `close()` writes to the other object, closes its descriptor, and reports nothing.
- Evidence:
  - fact: `flush();` (BlobOutputStream.java:230) runs before `lo.close();` (line 231) and `this.lo = null;` (line 232), with no `finally`. When the flush throws, both are skipped and `bufferPosition` keeps its value, so the next `close()` flushes the same bytes through the old descriptor.
  - fact: The reproducer on PostgreSQL 17 at ec7ce5e: the first `os.close()` throws `IOException: Can not flush large object`, the second returns normally, and the other object holds `[7, 7, 7]` after the commit. A write to the other object after the second `os.close()` fails with `ERROR: invalid large-object descriptor: 0`.
  - fact: The same happens without a failed statement: with `lom.open(oid, LargeObjectManager.READ)`, the first `os.close()` fails with `large object descriptor 0 was not opened for writing`, and after a rollback the second writes its bytes into the other object.
  - fact: e3ea9a3 gives the same results, and this change does not touch the file.
  - fact: If the second call is `lo.close()` instead, e3ea9a3 writes `[7, 7, 7]` into the other object as well. ec7ce5e refuses that flush, but only because of the early `closed = true` that loses bytes in F1; with F1 fixed, the result is that of e3ea9a3 again.
- Reproducer:

  ```java
  con.setAutoCommit(false);
  // `first` and `second` are the OIDs of two committed large objects, `second` is empty
  LargeObject lo = lom.open(first);
  OutputStream os = lo.getOutputStream();
  os.write(new byte[]{7, 7, 7});
  try (Statement st = con.createStatement()) {
    assertThrows(SQLException.class, () -> st.execute("select 1/0"));
  }
  assertThrows(IOException.class, os::close);
  con.rollback();

  LargeObject other = lom.open(second);
  os.close();
  con.commit();
  try (LargeObject reopened = lom.open(second)) {
    // current:  [7, 7, 7]
    // expected: []
    assertArrayEquals(new byte[0], reopened.read(4));
  }
  ```

- Proposed solution: In a follow-up, let the first `BlobOutputStream.close()` end both the stream and its large object, also when the flush fails: still call `lo.close()`, drop the reference to it, and throw the flush failure. Only setting `this.lo` to `null` is not enough, because a later `lo.close()` would still use the old descriptor. This relies on F12, by which a `LargeObject.close()` whose flush failed counts as closed.
- Retest: (1) In an aborted transaction, `close()` on a `BlobOutputStream` with bytes pending throws; after a rollback another large object is opened, and a second `close()` on the stream returns, leaves the other object's content unchanged, and leaves it usable. (2) The same with a large object opened with `LargeObjectManager.READ`, where the flush itself aborts the transaction. Both fail at ec7ce5e. (3) The same as (1) with `LargeObject.close()` as the second call: it returns, and the other object stays unchanged and usable.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue 3904 was not available: it decides whether close() has to be safe against concurrent calls or only against repeated ones, and so whether the change fixes what the issue reports.
