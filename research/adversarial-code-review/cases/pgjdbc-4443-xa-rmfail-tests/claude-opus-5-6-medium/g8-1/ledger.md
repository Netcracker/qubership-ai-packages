# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

local:pgjdbc@0dec68112f22aefbf446278bc77a4ddb0741e3ea · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (1 major, 6 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 240 lines (0%), scanned only: 0, shards/unread.md), change-description (single, profile medium), naive-reader (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage and mutation ran, but XADataSourceTest needs a PostgreSQL server and did not run, so 0 of 9 changed lines were executed); skipped: problem-fit (a bug fix; no claimed gain in speed, memory, capacity, or usability), result-fidelity (no computed or reported value; the XA error code is a protocol answer that correctness covers), concurrency-lifecycle (no thread, lock, shared state, shutdown, or resource ownership changed), security (no trust boundary, input handling, secret, or dependency changed), performance (the changed code runs only on the failure path), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed), family-sweep (no family qualified); failed: none
Not checked: The four new tests and the rest of XADataSourceTest were not run, because no PostgreSQL server was available: whether they fail without the change and pass with it is unconfirmed, and the error codes were checked only against a scripted backend

## Findings without a class

### F1 major: No test covers the new `recover()` answer, although the commit message says that four tests "cover the new behaviour" (tests, change-description)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:441-442` · Confidence: high

- Problem: `recover()` can go back to a fixed `XAER_RMERR` and every test still passes, on the path the transaction manager uses to resolve the branch.
- Evidence:
  - fact: Commit message: "recover() had the same defect, hardcoding XAER_RMERR, on the path the transaction manager uses to clean up after this very failure. It now answers the same way." The next paragraph says: "Four tests in XADataSourceTest cover the new behaviour. All four fail without this change and pass with it."
  - fact: Of the four added tests, one calls `rollback()` and three call `commit()` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1399, 1424, 1456, 1484).
  - fact: The only existing test of a failing `recover()` expects the other answer, on a live connection: `recover_inFailedTransaction_failsWithRMERR` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1025) asserts `XAER_RMERR`.
  - fact: Run against a fake backend that sends FATAL 57P01 and closes the socket: `recover(TMSTARTRSCAN)` gives XAER_RMERR at the base and XAER_RMFAIL at the head. With line 442 put back to `XAException.XAER_RMERR` it gives XAER_RMERR again, while `commit` and `rollback` still give XAER_RMFAIL.
- Reproducer:

  ```java
  @Test
  void recoverAfterBackendTerminationMustReportRmfail() throws Exception {
    terminateBackendAndWait(backendPid());

    XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));

    // before this change: XAER_RMERR; expected: XAER_RMFAIL
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "errorCode of " + xae);
  }
  ```

- Proposed solution: Add the test below beside the other four; `assertThrows` needs a static import. It was compiled but not run, since no PostgreSQL server was available.
- Retest: A test calls `recover(TMSTARTRSCAN)` on a connection whose backend was terminated with a SQLSTATE outside class 08, asserts XAER_RMFAIL, and fails when `recover()` reports a fixed XAER_RMERR.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F3 minor: No test covers a class 08 error on a connection that stays open, so the `isConnectionError()` check can be deleted unnoticed (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704` · Confidence: high

- Problem: In every test where this check is true the connection is closed as well, and `conn.isClosed()` alone now gives the same answer. The check looks redundant to the next person who simplifies the method.
- Evidence:
  - fact: Commit message: "The isConnectionError() check is kept and runs first, because a connection pooler can report a class 08 error and leave its own socket open, which conn.isClosed() would miss."
  - fact: `networkIssueOnCommit` and `networkIssueOnRollback` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:839, 880) call `xaconn.close()` first, and the new tests terminate the backend.
  - fact: The test below, run in `:pgjdbc-mockito-test`, passes at the head. With the SQLSTATE check removed it fails: `expected: <-7> but was: <-3>` (XAER_RMFAIL, XAER_RMERR).
  - fact: A fake backend that sends 08006 and keeps the socket open gives the same result for `rollback()` and `recover()`: XAER_RMFAIL at the head, XAER_RMERR with the check removed.
- Reproducer:

  ```java
  // pgjdbc-mockito-test/src/test/java/org/postgresql/xa/PGXAConnectionErrorCodeTest.java
  @Test
  void aConnectionErrorOnAnOpenSocketIsReportedAsRmfail() throws Exception {
    BaseConnection conn = mock(BaseConnection.class);
    when(conn.isClosed()).thenReturn(false);
    when(conn.getTransactionState()).thenReturn(TransactionState.IDLE);
    doThrow(new PSQLException("server closed", PSQLState.CONNECTION_FAILURE))
        .when(conn).execSQLUpdate(anyString());
    XAResource xaRes = new PGXAConnection(conn);
    Xid xid = new RecoveredXid(1, new byte[]{1}, new byte[]{2});

    XAException xae = assertThrows(XAException.class, () -> xaRes.commit(xid, false));

    // head: XAER_RMFAIL; without the isConnectionError() check: XAER_RMERR
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "errorCode of " + xae);
  }
  ```

- Proposed solution: Add the test below, which needs no server.
- Retest: A test in which COMMIT PREPARED or ROLLBACK PREPARED fails with SQLSTATE 08006 while the connection reports `isClosed() == false` asserts XAER_RMFAIL, and fails when the SQLSTATE check is removed.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F8 minor: The comment on `prepareBranchAndValidate` says that it returns the gid of the branch, but it returns only the pid (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1337-1340` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1340 declares `private int prepareBranchAndValidate(Xid xid, int value)`, and :1350 is `return pid;`.
- Suggestion:

  ```java
     * Prepares a branch that inserts {@code value}, and returns the pid of the backend that owns the
     * XA connection.
     */
    private int prepareBranchAndValidate(Xid xid, int value) throws Exception {
  ```

- Retest: The comment describes the single int that the method returns, the backend pid, and claims no gid.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F9 minor, pre-existing: `start()` still answers `XAER_RMERR` when the backend has terminated the session, the same fixed code this change replaces in `recover()` (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:245-248` (outside the diff) · Confidence: high

- Problem: A pooled XA connection that `idle_session_timeout` closed fails at the `BEGIN` in `start()`. The transaction manager is told of an error in the branch instead of an unavailable resource manager. No prepared branch is at risk on this path.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:246-247: `throw new PGXAException(GT.tr("Error opening transaction. start xid={0}", xid), ex, XAException.XAER_RMERR);`. The base has the same lines.
  - fact: Run against a fake backend that sends FATAL and closes the socket: for 57P01, 57P05, and 25P03, `start()` gives XAER_RMERR at the base and at the head, while `commit()`, `rollback()`, and `recover()` give XAER_RMFAIL at the head. For 08006 `start()` gives XAER_RMERR too.
  - fact: The Javadoc of `XAResource.start` lists XAER_RMFAIL among its exceptions, and `XAException.XAER_RMFAIL` reads "Resource manager is unavailable." (JDK module java.transaction.xa).
- Reproducer:

  ```java
  // the backend of this idle XA connection is terminated
  terminateBackendAndWait(backendPid());
  try {
    xaRes.start(xid, XAResource.TMNOFLAGS);
  } catch (XAException e) {
    // current:  e.errorCode == XAException.XAER_RMERR
    // expected: e.errorCode == XAException.XAER_RMFAIL
  }
  ```

- Proposed solution: Choose the code in this catch block as `recover()` does: `connectionIsGone(ex) ? XAException.XAER_RMFAIL : XAException.XAER_RMERR`.
- Retest: `start(xid, TMNOFLAGS)` gives XAER_RMFAIL when the backend answers BEGIN with FATAL 57P05 and closes the socket, and also when the failure is reported as 08006. An ERROR on a live connection still gives XAER_RMERR.
- Disposition: extend_scope
- Follow-up: not filed

### F11 nit: When an error code is wrong, the new tests do not print the SQL error and SQLSTATE that led to it (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408` · Confidence: high

- Problem: The code depends on the SQLSTATE and on whether the connection was closed. A CI failure would show a fixed text and `expected: <-7> but was: <-3>`, so the reader cannot tell a misread 57P01 from an unrelated SQL error.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408, 1429-1431, 1460-1461, and 1487-1489 compare `xae.errorCode` under a fixed message; none of them prints `xae` or its cause.
  - fact: CONTRIBUTING.md:408: "General rule: failing test should look like a good bug report."
- Proposed solution: Add the cause and its SQLSTATE to the message of each of these assertions through one small helper. The helper has to accept a missing cause: the `XAER_RMFAIL` for a local transaction in progress is thrown without one.
- Retest: With another error code returned, the failure of each of the tests shows the underlying SQL error and its SQLSTATE.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F13 nit: "The current session" in the `backendPid` comment does not say which of the test's two sessions it means (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1326` · Confidence: high

- Problem: The class holds the XA connection (`conn`) and a side connection (`dbConn`), and the pid is passed to `pg_terminate_backend`.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1329 uses `conn.createStatement()`; `terminateBackendAndWait` at :1360 uses `dbConn`.
- Suggestion:

  ```java
     * Returns the pid of the backend that serves the XA connection {@code conn}.
  ```

- Retest: The comment names the XA connection as the session whose pid is returned.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F14 nit: The `gidOf` comment calls the gid a component of the xid and `pg_prepared_xacts` a table; the gid encodes the whole xid, and `pg_prepared_xacts` is a view (vocabulary)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1309` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1313-1315 joins the format id, the global transaction id, and the branch qualifier, which are all three components of an `Xid`.
  - inference: The PostgreSQL documentation lists pg_prepared_xacts under System Views. Cited from memory, not opened in this review.
- Suggestion:

  ```java
     * Returns the gid under which the {@code pg_prepared_xacts} view lists {@code xid}.
  ```

- Retest: The comment describes the gid as the encoding of the whole xid and does not call `pg_prepared_xacts` a table.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F15 nit: The line break added in `commitByDifferentConnection` changes an existing test this fix does not touch; leave it as it was (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:641-642` · Confidence: high

- Evidence:
  - fact: The hunk only wraps the `assertEquals` call; the expected value and the message are unchanged.
- Suggestion:

  ```java
        assertEquals(XAException.XAER_RMERR, xae.errorCode, "Commit call on already committed xid " + xid + " expects XAER_RMERR");
  ```

- Retest: The diff has no hunk in `commitByDifferentConnection`.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Class C1: `rollback()` of an active branch changed without being stated or tested

Root cause: The plain ROLLBACK of an active branch shares the catch block of ROLLBACK PREPARED, so the new check changes its answer too, and the change treats only the prepared path.

### F4 minor: The changelog and the commit message do not say that `rollback()` of an active, never prepared branch also changes from `XAER_RMERR` to `XAER_RMFAIL` (change-description, intent-scope)

`CHANGELOG.md:8` · Confidence: high

- Problem: When the backend dies before `prepare()`, for example through `idle_in_transaction_session_timeout` (`25P03`), nothing is in `pg_prepared_xacts`, so the reason both texts give does not apply, yet the transaction manager gets a different code after the upgrade.
- Evidence:
  - fact: CHANGELOG.md:8: "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()` is now reported as `XAER_RMFAIL`". The commit subject says "during commit or rollback of a prepared branch".
  - fact: In `rollback()`, `conn.execSQLUpdate("ROLLBACK")` for the active branch (pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:475) and `ROLLBACK PREPARED` (:494) share the catch block that now calls `connectionIsGone(ex)` (:508).
  - fact: Run against a fake backend that answers `ROLLBACK` with a FATAL error and closes the socket: 25P03, 57P01, and 57P05 each give XAER_RMERR at the base and XAER_RMFAIL at the head.
  - inference: The new code is right for this path: the resource manager is unavailable, and 08006 already gave XAER_RMFAIL there.
- Reproducer:

  ```java
  xaRes.start(xid, XAResource.TMNOFLAGS);
  xaRes.end(xid, XAResource.TMSUCCESS);
  // no prepare(); the server ends the session with FATAL 25P03 or 57P01
  xaRes.rollback(xid);
  // before the change: XAException.XAER_RMERR
  // with the change:   XAException.XAER_RMFAIL, which neither text mentions
  ```

- Proposed solution: Keep the behavior and state it in both texts, for example: "`rollback()` of a branch that is not yet prepared also reports `XAER_RMFAIL` when the backend has terminated the session, for example with `25P03` (`idle_in_transaction_session_timeout`)."
- Retest: The changelog entry and the commit message both name the code `rollback()` gives for a branch that was ended but not prepared when the backend terminated the session, and it matches the code; or `rollback()` of such a branch gives XAER_RMERR for 25P03 and 57P01 as at the base.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F5 minor: No test covers `rollback()` of a branch that was not prepared, whose answer on a dead backend also changes to `XAER_RMFAIL` (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-512` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:475 sends `conn.execSQLUpdate("ROLLBACK")` inside the `try` whose `catch` holds line 508.
  - fact: Run against a fake backend that sends FATAL 57P01 and closes the socket, `rollback()` after `start()` and `end()` without `prepare()` gives XAER_RMERR at the base and XAER_RMFAIL at the head.
  - fact: All four new tests prepare the branch first, through `prepareBranchAndValidate` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1340).
- Reproducer:

  ```java
  @Test
  void rollbackOfAnEndedBranchAfterBackendTerminationMustReportRmfail() throws Exception {
    Xid xid = new CustomXid(4);
    int pid = backendPid();
    xaRes.start(xid, XAResource.TMNOFLAGS);
    xaRes.end(xid, XAResource.TMSUCCESS);
    terminateBackendAndWait(pid);

    XAException xae = assertThrows(XAException.class, () -> xaRes.rollback(xid));

    // before this change: XAER_RMERR; now: XAER_RMFAIL
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "errorCode of " + xae);
  }
  ```

- Proposed solution: Add the case below, with the answer you intend for a branch that was never prepared. It was compiled but not run, since no PostgreSQL server was available.
- Retest: A test rolls back a branch that was started and ended but not prepared, on a terminated backend, and asserts the intended error code; or that path no longer changes from the base.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Class C2: `committedBranchMustNotBeReportedAsRolledBack` does not set up the scenario it was written for

Root cause: The test commits the branch with completed SQL on the XA connection instead of losing the response to COMMIT PREPARED, which leaves a duplicate of the next test.

### F6 minor: `committedBranchMustNotBeReportedAsRolledBack` repeats the next test with a weaker assertion, which `XA_RBROLLBACK` or `XAER_NOTA` would also pass (simplicity, tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1443-1463` · Confidence: high

- Problem: Both tests commit the branch with SQL that bypasses the `XAResource`, terminate the backend, and call `xaRes.commit(xid, false)`. They differ only in the session that sends `COMMIT PREPARED`, which `PGXAConnection` does not track.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460 asserts `assertNotEquals(XAException.XAER_RMERR, xae.errorCode,`. `commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail` asserts `assertEquals(XAException.XAER_RMFAIL, xae.errorCode,` at line 1487, which implies it.
  - fact: `committedOrRolledBack` is written only by `start`, `rollback`, `commitOnePhase`, and `commitPrepared` in pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java, so direct SQL on either connection leaves the same XA state.
  - fact: `testxa1RowCount` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1493) is used only by the weaker test.
- Proposed solution: Delete this test together with `testxa1RowCount`, or move the check that the row is committed into the test that stays. If the lost response its comment describes is what it should cover, have a backend close the socket after it receives `COMMIT PREPARED` and before it replies, and assert `XAER_RMFAIL`.
- Retest: No test of a committed branch on a dead backend accepts XA_RBROLLBACK or XAER_NOTA, and no two of them put the driver in the same state before `commit()`.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F7 minor: The comment on `committedBranchMustNotBeReportedAsRolledBack` describes a connection lost before the response to `COMMIT PREPARED` is read, but the test reads that response (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1435-1443` · Confidence: high

- Problem: A maintainer will believe that a response lost in flight is covered.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1448-1450 runs `COMMIT PREPARED` through `stmt.executeUpdate` on `conn`, the handle of the XA connection under test, which returns only after the server's reply is read. `terminateBackendAndWait(pid)` follows at line 1453 and `xaRes.commit(xid, false)` at line 1456.
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447 repeats the claim: `// The server commits the branch; the client never learns about it.`
- Proposed solution: Deleting the test as F6 asks settles this too. If the test stays as it is, say in both comments that the branch is already committed when the backend dies.
- Retest: The doc comment and the inline comment match the order of events in the test body, or the test is gone, or it drops the connection after COMMIT PREPARED is sent and before its reply is read.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F12 nit: `committedBranchMustNotBeReportedAsRolledBack` commits whichever prepared transaction the server lists first, not `xid`; use `gidOf(xid)` (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1449` · Confidence: high

- Problem: With another prepared transaction in the same database, the test can commit that one and fail for a reason unrelated to the driver.
- Evidence:
  - fact: `preparedGids` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1296) selects every gid of the current database that the role may see, with no ORDER BY; the next test uses `gidOf(xid)` at line 1478.
- Proposed solution: Not needed if the test is deleted as F6 asks.
- Suggestion:

  ```java
        stmt.executeUpdate("COMMIT PREPARED '" + gidOf(xid) + "'");
  ```

- Retest: The test names the gid of its own xid in COMMIT PREPARED, or the test is gone.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Older than this change

### F2 major, pre-existing: `commit()` and `rollback()` still answer `XAER_RMERR` when the server refuses `COMMIT PREPARED` or `ROLLBACK PREPARED` on a live connection, although the branch stays prepared (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:649-654` · Confidence: medium

- Problem: This holds for an error other than 42704 that leaves the connection open, such as 55000 (another session holds the prepared transaction), 42501 (the role may not finish it), 57014 (the statement was canceled), or 25006 (the server is a standby). The transaction manager is told that the branch is finished while it stays in `pg_prepared_xacts` with its locks.
- Evidence:
  - fact: `int errorCode = XAException.XAER_RMERR;` (pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639, and :498 in `rollback()`) stays the answer unless the SQLSTATE is 42704 or `connectionIsGone(ex)` is true.
  - fact: Run against a fake backend that answers the second-phase command with one ErrorResponse and ReadyForQuery and keeps the socket open: `commit(xid, false)` and `rollback(xid)` both give XAER_RMERR for 55000, 42501, 57014, 25006, 57P01, and 08P01, at the base and at the head alike. For 08006 both give XAER_RMFAIL.
  - fact: The commit message states what the code means: "XAER_RMERR tells the transaction manager the branch is finished." It claims the fix only for a backend that dies.
  - inference: PostgreSQL raises these errors before it finishes the prepared transaction (55000 and 42501 come from LockGXact in twophase.c), so the branch is still prepared. Cited from knowledge of the source and not run against a server.
- Reproducer:

  ```java
  xaRes.prepare(xid);
  // the server answers COMMIT PREPARED with ERROR 55000 and keeps the session open
  try {
    xaRes.commit(xid, false);
  } catch (XAException e) {
    // current:  e.errorCode == XAException.XAER_RMERR
    // expected: e.errorCode == XAException.XAER_RMFAIL, the branch is still prepared
  }
  ```

- Proposed solution: For the prepared-branch commands, decide by whether the server said that the branch no longer exists, not by whether the connection died. Of the server's answers here, only 42704 says so, and it keeps its present codes; any other failure leaves the branch prepared or its outcome unknown, so the answer is `XAER_RMFAIL`. The plain `ROLLBACK` of an active branch shares the catch block in `rollback()` and keeps its present mapping. Adding 55000 or 57014 to a list would still miss 42501 and 25006.
- Retest: With the connection left open, `commit(xid, false)` and `rollback(xid)` of a prepared branch give XAER_RMFAIL when the server answers 55000, and also for 42501, 57014, and 25006. 42704 keeps its present codes: XAER_RMERR for the branch this connection prepared, XAER_NOTA otherwise.
- Disposition: follow_up
- Follow-up: not filed

### F10 minor, pre-existing: `PGPooledConnection` does not treat 57P05 (`idle_session_timeout`) or 25P03 (`idle_in_transaction_session_timeout`) as fatal, so a pool is not told that the connection is dead (change-reach)

`pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:210-225` (outside the diff) · Confidence: high

- Problem: `PGXAConnection` inherits this list. A pool that relies on `ConnectionEventListener.connectionErrorOccurred` keeps the dead connection.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:215-217 lists 57P01, 57P02, and 57P03 only, and `fireConnectionError` returns early for a state that is not in the list. The base has the same lines.
  - fact: Run on a `PGXAConnection` against a fake backend that sends FATAL and closes the socket during `executeUpdate`: 57P01 fires one `connectionErrorOccurred` event, 57P05 and 25P03 fire none, and the physical connection reports `isClosed()` in all three cases.
- Reproducer:

  ```java
  pooledConnection.addConnectionEventListener(listener);
  Statement st = pooledConnection.getConnection().createStatement();
  // the backend answers with FATAL 57P05 and closes the socket
  st.executeUpdate("UPDATE t SET a = 1");
  // current:  listener.connectionErrorOccurred is not called
  // expected: it is called once, as for 57P01
  ```

- Proposed solution: In `fireConnectionError`, also treat the error as fatal when the physical connection reports `isClosed()`, which covers every SQLSTATE a terminating backend sends. Adding 57P05 to the list would still miss 25P03.
- Retest: A listener on the pooled connection receives `connectionErrorOccurred` when a statement fails because the backend sent FATAL 57P05 and closed the socket, and also for FATAL 25P03; it receives none for 57014 on a live connection.
- Disposition: follow_up
- Follow-up: not filed
