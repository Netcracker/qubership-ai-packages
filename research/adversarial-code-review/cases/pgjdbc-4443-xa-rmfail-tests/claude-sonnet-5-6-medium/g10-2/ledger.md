# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

/var/tmp/eval-247/tmp/tmp.ltbej46aXw/repo · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (1 major, 8 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of added lines (0%), scanned only: 0, shards/unread.md), change-reach (single, profile medium), tests (single, profile medium; not read: 0 of added lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of added lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of added lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of added lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (coverage and mutation ran; no PostgreSQL server, so 0/9 changed lines executed and no mutant reached); skipped: problem-fit (bug fix; no claimed speed, memory, capacity or usability benefit and no feature request), concurrency-lifecycle (no threads, locks, shared state or ownership change), security (no trust boundary, input handling, secret or dependency change), performance (changed paths are error handling only), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision record changed); failed: none
Not checked: No PostgreSQL server was available, so no XA test ran, the four new ones included: the behavior against a real server and the claim that those tests fail without the fix and pass with it are unverified

## Findings without a class

### F1 major: The new termination tests query `pg_stat_activity.pid` and `state`, which PostgreSQL 9.1, a version in the CI matrix, does not have; use `TestUtil.terminateBackend`. (tests,architecture)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358-1366` · Confidence: high

- Problem: On a 9.1 job with XA enabled, all four new tests would fail in the wait helper before they reach the driver code under test. The new helpers also duplicate shared ones, with their own wait limit.
- Evidence:
  - fact: XADataSourceTest.java:1370: `"SELECT state FROM pg_stat_activity WHERE pid = " + pid`.
  - fact: testkit/src/main/java/org/postgresql/test/TestUtil.java:1046-1048 queries `procpid` instead of `pid` below 9.2 ("Use older procpid").
  - fact: .github/workflows/matrix.mjs requires a row with the first `pg_version`, '9.1', and fills the `xa` axis with 'yes' or 'no'. The added tests have no server-version assumption.
  - fact: TestUtil.java:1040 `getBackendPid`, 1058 `waitForBackendTermination`, and 1109 `terminateBackend` (terminates through a privileged connection and waits) already do what `backendPid` and `terminateBackendAndWait` do.
  - inference: `state` was also added in 9.2 (recalled from the release notes). The tests were not run: no PostgreSQL server was available.
- Proposed solution: Replace `backendPid` and `terminateBackendAndWait` with `assertTrue(TestUtil.terminateBackend(conn))`, which picks the column by server version.
- Retest: On PostgreSQL 9.1 with max_prepared_transactions > 0, the termination tests in XADataSourceTest pass or are skipped.

### F4 minor: No test covers a class 08 error on a connection that still reports itself open, the case the SQLSTATE check is kept for. (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701-709` · Confidence: high

- Problem: Reducing `connectionIsGone()` to `conn.isClosed()` would break the pooler case and no test would fail.
- Evidence:
  - fact: PGXAConnection.java:698-699: "The SQLSTATE check stays for a connection pooler that reports a connection error and leaves its own socket open."
  - fact: `networkIssueOnCommit` and `networkIssueOnRollback` close the connection first, and the four new tests terminate the backend.
  - inference: `conn.isClosed()` is true in all of them, so the `isConnectionError()` branch never decides the result on its own. At the merge base it was the only route to `XAER_RMFAIL`, so the close-first tests covered it there.
- Reproducer:

  ```java
  // BaseConnection stub: execSQLUpdate("COMMIT PREPARED ...") throws new SQLException("x", "08006"),
  // isClosed() returns false, getTransactionState() returns IDLE
  // expected: commit(xid, false) fails with XAER_RMFAIL
  // no test fails today if the isConnectionError() branch (lines 702-704) is removed
  ```

- Proposed solution: Add a test that gives `PGXAConnection` a wrapping or proxy `BaseConnection` whose XA SQL throws a class 08 `SQLException` while `isClosed()` returns false. It needs no server.
- Retest: A test with a class 08 failure on a connection whose isClosed() is false expects XAER_RMFAIL and fails when connectionIsGone() returns only conn.isClosed().

### F6 minor: The changelog entry and commit message describe the change for prepared branches, but `rollback()` of an unprepared branch on a terminated backend now reports `XAER_RMFAIL` too. (intent-scope,change-description)

`CHANGELOG.md:8` · Confidence: high

- Problem: A transaction manager that rolls back an active or ended branch after a 57P01 or 57P05 sees a different error code that neither text announces.
- Evidence:
  - fact: PGXAConnection.java:475 sends plain `ROLLBACK` for the current branch inside the same `try` whose `catch` now calls `connectionIsGone(ex)` at line 508.
  - fact: CHANGELOG.md:8 says "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()`"; the commit subject says "of a prepared branch".
  - inference: 57P01 is outside `PSQLState.isConnectionError`, so the merge base reported `XAER_RMERR` for this path.
- Reproducer:

  ```java
  xaRes.start(xid, XAResource.TMNOFLAGS);
  xaRes.end(xid, XAResource.TMSUCCESS);
  TestUtil.terminateBackend(conn);
  xaRes.rollback(xid); // merge base: XAER_RMERR, head: XAER_RMFAIL
  ```

- Proposed solution: Name the unprepared-branch `rollback()` outcome in the changelog entry and the commit body.
- Retest: The changelog entry states the result of rollback() on an unprepared branch whose backend was terminated, or that path reports the same code as at the merge base.

### F8 minor: The `prepareBranchAndValidate` Javadoc says it returns the backend pid and the branch gid, but it returns only the pid. (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340` · Confidence: high

- Evidence:
  - fact: XADataSourceTest.java:1337-1338 promises "the pid ... and the gid of the branch"; the method is declared `private int` and returns `pid`.
- Proposed solution: If the F1 fix removes `backendPid`, make the method `void` and drop the return clause instead.
- Suggestion:

  ```java
    /**
     * Prepares a branch that inserts {@code value}, and returns the pid of the backend that owns the
     * XA connection.
     */
    private int prepareBranchAndValidate(Xid xid, int value) throws Exception {
  ```

- Retest: The comment's return description matches what the method returns.

### F9 minor: The inline comment says the client never learns about the commit, but the test sends `COMMIT PREPARED` on the XA connection itself and receives the reply. (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447` · Confidence: high

- Problem: Only the `XAResource` is unaware of the commit. A maintainer would read this as a simulated lost response, which the test does not do.
- Evidence:
  - fact: XADataSourceTest.java:1447-1450: the comment is followed by `conn.createStatement()` and `executeUpdate("COMMIT PREPARED ...")`, which returns normally.
- Proposed solution: Moot if the test is removed (F10).
- Suggestion:

  ```java
      // Commit through plain SQL on the XA connection, so that xaRes does not know about it.
  ```

- Retest: No comment says the client connection is unaware of a commit that it sent; removing the test also satisfies this.

### F10 minor: `committedBranchMustNotBeReportedAsRolledBack` repeats `commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail` with a weaker assertion. (tests,simplicity)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1442-1443` · Confidence: high

- Evidence:
  - fact: Both prepare a branch, commit it outside the XAResource, terminate the backend, and call `commit(xid, false)`.
  - fact: Line 1460 asserts `assertNotEquals(XAException.XAER_RMERR, ...)`, which also accepts `XAER_NOTA` or `XAER_PROTO`; line 1487 asserts `assertEquals(XAException.XAER_RMFAIL, ...)`.
  - fact: The setup differs in which session runs `COMMIT PREPARED` and in how the gid is obtained: `preparedGids(dbConn).get(0)` (first row returned) against `gidOf(xid)`. `testxa1RowCount()` has no other caller.
- Proposed solution: Delete `committedBranchMustNotBeReportedAsRolledBack` and `testxa1RowCount()`, moving the row-count assertion to the other test if it is wanted.
- Retest: The committed-branch scenario is tested once, asserting XAER_RMFAIL and naming its own gid.

### F11 minor: The `errorCode` assertions in the new termination tests drop the `XAException` and its `SQLException` cause from the failure report. (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408` · Confidence: high

- Problem: A red CI run would not show which SQLSTATE or failure the driver got, such as 57P01 against a broken pipe.
- Evidence:
  - fact: The assertions at lines 1406-1408, 1429-1431, 1460-1461, and 1487-1489 pass a constant message and `xae.errorCode`; none prints or chains `xae`.
- Proposed solution: Keep the exception in the report, for example by adding `xae.getCause()` to the message through a `Supplier`.
- Retest: With an unexpected error code, the failure report of each new test shows the SQLException text.

### F12 nit: The `connectionIsGone` Javadoc's "leaves its own socket open" does not say which socket stays open. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:698-701` · Confidence: high

- Problem: "its own" can be read as the pooler's socket to the server, while what matters is that the driver's connection to the pooler stays open.
- Evidence:
  - fact: PGXAConnection.java:698-699: "The SQLSTATE check stays for a connection pooler that reports a connection error and leaves its own socket open."
- Proposed solution: Say that the SQLSTATE check covers a pooler that reports a lost connection while the driver's socket to the pooler stays open.
- Retest: The comment says which socket stays open.

### F13 nit: The comments above the new tests tell the defect through sibling tests ("The same problem", "The same defect as") instead of stating what each test sets up. (tests,naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1435-1443` · Confidence: medium

- Evidence:
  - fact: Line 1413: "The same defect as {@link #rollbackPreparedAfterBackendTerminationMustReportRmfail} but on the commit path."
  - fact: Lines 1436 and 1466 open with "The same problem", which has no antecedent in either comment.
- Proposed solution: Cut each comment to the setup fact that the test name and assertion messages do not carry, or drop it (lines 1383-1390, 1412-1415, 1435-1441, 1465-1470).
- Retest: Each comment above the new tests reads on its own, without relying on a sibling test to say which problem it means.

### F14 nit: The `gidOf` Javadoc calls the result "the gid component of xid", but it is the whole gid built from format id, global transaction id, and branch qualifier. (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1309` · Confidence: high

- Evidence:
  - fact: XADataSourceTest.java:1313-1315 returns the format id, the Base64 global transaction id, and the Base64 branch qualifier joined by `_`.
- Suggestion:

  ```java
     * Returns the gid under which {@code xid} is stored in the {@code pg_prepared_xacts} table.
  ```

- Retest: The comment does not call the whole gid a component.

## Class C1: recover() change has no test

Root cause: The recover() hunk was added without a test, so nothing guards it and the commit message's coverage claim overstates the tests.

### F3 minor: No test covers the new `XAER_RMFAIL` answer of `recover()` when the connection is gone. (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440-443` · Confidence: high

- Problem: The commit message and CHANGELOG claim this behavior, but reverting the hunk to a hard-coded `XAER_RMERR` would leave every test green.
- Evidence:
  - fact: The four added tests call only `commit(xid, false)` and `rollback(xid)` on the terminated connection.
  - fact: XADataSourceTest.java:1041 asserts `XAER_RMERR` for `recover()` on a FAILED transaction with a live connection; no test checks the code `recover()` gives on a closed or terminated connection.
- Reproducer:

  ```java
  TestUtil.terminateBackend(conn);
  XAException e = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
  // head: XAER_RMFAIL, merge base: XAER_RMERR; no existing test asserts either
  assertEquals(XAException.XAER_RMFAIL, e.errorCode);
  ```

- Retest: A test calls recover() on an XA connection whose backend was terminated, asserts XAER_RMFAIL, and fails when recover() passes XAER_RMERR unconditionally.

### F7 minor: The commit body says the added tests cover the new behaviour, but none of them calls `recover()`. (change-description)

no line · Confidence: high

- Problem: A later reader of `git log` would take `recover()` as tested.
- Evidence:
  - fact: Commit 0dec6811 body: "recover() had the same defect ... It now answers the same way." and "Four tests in XADataSourceTest cover the new behaviour."
  - fact: The four added tests call `rollback` or `commit`; none calls `recover`.
- Proposed solution: Adding the `recover()` test of F3 makes the claim true; update the test count with it. If that test is deferred, remove the paragraph "Four tests in XADataSourceTest ... pass with it."
- Retest: The commit message claims no test coverage that the diff lacks.

## Older than this change

### F2 major, pre-existing: A prepared branch still gets `XAER_RMERR` when `COMMIT PREPARED` or `ROLLBACK PREPARED` fails on a live connection, although the branch remains prepared. (architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639-654` · Confidence: medium

- Problem: The transaction manager is told the branch is finished while it stays in `pg_prepared_xacts`, holding its locks.
- Evidence:
  - fact: PGXAConnection.java:498-513 and 639-654 default to `XAER_RMERR`; a failure other than `42704` gets another code only when `connectionIsGone(ex)`. The merge base has the same default, switching on `isConnectionError` alone.
  - fact: The commit message says: "XAER_RMERR tells the transaction manager the branch is finished."
  - inference: A statement cancel or timeout (57014), a busy gid (55000), or a permission error (42501) leaves the session open, so `connectionIsGone` is false.
  - inference: PostgreSQL keeps the prepared transaction when the statement that would finish it fails before committing; these cases were not run, no server was available.
- Reproducer:

  ```java
  // prepare xid, then make COMMIT PREPARED fail without closing the session,
  // for example as a member of the owning role that is not the owner (42501)
  // current: XAER_RMERR while the gid is still in pg_prepared_xacts
  // expected: a code that does not tell the TM the branch is finished
  ```

- Proposed solution: Choose the code for the two prepared-branch paths from whether the branch is known to be finished: treat a failed second-phase statement as retryable unless the server shows that the gid no longer exists, keeping the existing `UNDEFINED_OBJECT` handling and its `XAER_RMERR`/`XAER_NOTA` cases.
- Retest: A second-phase failure that leaves the gid in pg_prepared_xacts on an open connection (permission denied, and also a statement cancel) does not return XAER_RMERR, from both commit and rollback.
- Disposition: follow_up
- Follow-up: not filed

### F5 minor, pre-existing: `start()` still reports `XAER_RMERR` when the backend has terminated the connection, while `commit()`, `rollback()`, and `recover()` report `XAER_RMFAIL`. (correctness,change-reach,least-surprise,architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243-248` (outside the diff) · Confidence: high

- Problem: A session ended while the XAConnection sits idle (`idle_session_timeout`, `pg_terminate_backend`, a server shutdown) is reported by the next `start()`, and every later one, as an error in the branch, so a transaction manager gets no signal to replace the XAResource. No prepared branch is at stake.
- Evidence:
  - fact: PGXAConnection.java:243-248: a failed `conn.execSQLUpdate("BEGIN")` is reported as `XAException.XAER_RMERR` without looking at the connection; the merge base does the same.
  - fact: The `XAResource.start` Javadoc lists `XAER_RMFAIL` among its codes; `XAException` defines it as "Resource manager is unavailable."
  - inference: On a backend terminated while idle, `BEGIN` fails with the connection closed, as the second-phase statements do. Read, not run against a server.
- Reproducer:

  ```java
  TestUtil.terminateBackend(conn);
  XAException e = assertThrows(XAException.class,
      () -> xaRes.start(new CustomXid(1), XAResource.TMNOFLAGS));
  // current: XAER_RMERR, expected: XAER_RMFAIL
  assertEquals(XAException.XAER_RMFAIL, e.errorCode);
  ```

- Proposed solution: Choose the code in this catch with `connectionIsGone(ex)`, as `recover()` does.
- Retest: start(xid, TMNOFLAGS) after the backend of the XA connection was terminated gives XAER_RMFAIL, both on the first call and on a second call on the same XAResource.
- Disposition: follow_up
- Follow-up: not filed
