# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

local:pgjdbc@0dec68112f22aefbf446278bc77a4ddb0741e3ea · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (2 major, 6 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md; the coverage and mutation reports reach no changed line, because no PostgreSQL server is available), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (ran: coverage and mutation completed, but no changed line was reached: XADataSourceTest fails at class setup without a PostgreSQL server); skipped: problem-fit (a bug fix; claims no speed, memory, capacity, or usability benefit and answers no feature request), concurrency-lifecycle (no threads, locks, shared state, or resource ownership changed), security (no trust boundary, input handling, secret, or dependency changed), performance (only error paths changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed), family-sweep (no defect family qualified); failed: none
Not checked: The XA tests, including the four new ones, did not run because no PostgreSQL server was available, so the claim that they fail without the change and pass with it is not verified, and the server's behaviour on the changed paths was not observed

## Findings without a class

### F1 major: The new termination helper queries pg_stat_activity.pid and .state, which PostgreSQL 9.1 lacks, so the four new tests fail on a server version that CI runs (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1368-1371` · Confidence: high

- Problem: 9.1 names the column procpid and has no state column. The helper has no version check, so each test that calls it ends with an SQLException before it reaches commit() or rollback().
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1370: `"SELECT state FROM pg_stat_activity WHERE pid = " + pid`.
  - fact: testkit/src/main/java/org/postgresql/test/TestUtil.java:1046-1048 uses `pid` only from 9.2: `haveMinimumServerVersion(conn, ServerVersion.v9_2) ? ... WHERE pid = ?)` and otherwise `... WHERE procpid = ?)`.
  - fact: .github/workflows/matrix.mjs lists '9.1' in the `pg_version` axis, requires a job for the first value of that axis, and has an `xa` axis that adds the `xa` test tag.
  - inference: A 9.1 job with XA enabled would fail all four tests. No server was available to run it.
- Proposed solution: Use the shared `TestUtil.terminateBackend(conn)` and assert that it returns true. It handles `procpid`, waits for the backend to exit, and terminates through a privileged connection. `terminateBackendAndWait`, `backendPid`, and the pid that `prepareBranchAndValidate` returns and documents are then unused.
- Retest: Against PostgreSQL 9.1 with max_prepared_transactions > 0, the four backend-termination tests reach commit() or rollback() and pass, as they do against a current server: nothing they run reads pg_stat_activity.pid or .state on a server older than 9.2.

### F2 major: No test calls recover() on a dead connection, although the commit message says the four new tests cover the new behaviour (tests,change-description)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:441-442` · Confidence: high

- Problem: Reverting the recover() change leaves every test as it was.
- Evidence:
  - fact: Commit message: "recover() had the same defect, hardcoding XAER_RMERR ... It now answers the same way." followed by "Four tests in XADataSourceTest cover the new behaviour."
  - fact: The four added tests (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1391-1491) call only rollback() and commit() on the terminated backend.
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java `recover_inFailedTransaction_failsWithRMERR` covers only a live connection, which got XAER_RMERR before the change too.
  - fact: With a proxy BaseConnection whose execSQLQuery throws SQLSTATE 57P01 and whose isClosed() is true, recover() at the head gives -7 (XAER_RMFAIL); no server is needed to reach this path.
- Reproducer:

  ```java
  Xid xid = new CustomXid(4);
  prepareBranchAndValidate(xid, 4);
  assertTrue(TestUtil.terminateBackend(conn));

  XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
  // head: XAER_RMFAIL; with the change to recover() reverted: XAER_RMERR, and no current test notices
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "recover(): " + xae.getCause());
  ```

- Retest: A test calls recover(TMSTARTRSCAN) on a connection whose backend was terminated, asserts XAER_RMFAIL, and fails when recover() reports a hardcoded XAER_RMERR.

### F5 minor: The commit message and CHANGELOG entry limit the change to prepared branches, but rollback() of a branch that was never prepared now also reports XAER_RMFAIL on a dead connection (change-description,compatibility)

`CHANGELOG.md:8` · Confidence: high

- Problem: A user who sees the new code from rolling back an unprepared branch does not find the change described.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java: rollback() sends plain `ROLLBACK` for the active branch inside the same try, so its failure reaches `if (connectionIsGone(ex))` at line 508.
  - inference: At the merge base a 57P01 on that ROLLBACK gave XAER_RMERR, since it is outside isConnectionError; at the head it gives XAER_RMFAIL.
  - fact: CHANGELOG.md:8: "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()`"; commit subject: "during commit or rollback of a prepared branch".
- Proposed solution: Name the unprepared-branch rollback() in the entry and in the commit message among the calls that now report XAER_RMFAIL.
- Retest: The CHANGELOG entry covers rollback() of a branch that was not prepared, or that path reports XAER_RMERR again.

### F6 minor: No test covers a class 08 error on a connection that stays open, the case the retained isConnectionError() check exists for (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704` · Confidence: high

- Problem: Deleting the SQLSTATE check would leave the tests green and report XAER_RMERR for a pooler's connection error.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java: `networkIssueOnCommit` and `networkIssueOnRollback` call `xaconn.close()` before the act, so isClosed() is true there.
  - fact: With a proxy BaseConnection, commit, rollback, and recover at the head give -7 for SQLSTATE 08006 with isClosed() false, and -3 for 57P01 with isClosed() false.
  - inference: Every class 08 case in the suite also has a closed connection, so isClosed() alone satisfies it. Before this change those closed-connection tests depended on the SQLSTATE check.
- Reproducer:

  ```java
  BaseConnection conn = (BaseConnection) Proxy.newProxyInstance(getClass().getClassLoader(),
      new Class<?>[]{BaseConnection.class}, (proxy, method, args) -> {
        switch (method.getName()) {
          case "getTransactionState": return TransactionState.IDLE;
          case "isClosed": return false;
          case "execSQLUpdate": throw new SQLException("pooler lost the server", "08006");
          default: return null;
        }
      });
  XAResource xa = new PGXAConnection(conn);

  XAException xae = assertThrows(XAException.class, () -> xa.commit(new CustomXid(1), false));
  // head: XAER_RMFAIL; without the isConnectionError() branch: XAER_RMERR
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "commit(): " + xae.getCause());
  ```

- Proposed solution: A BaseConnection double is enough, since PGXAConnection's constructor is public; no server or pooler is needed.
- Retest: A test drives commit(xid, false) or rollback(xid) with a connection that throws SQLSTATE 08006 while isClosed() is false, asserts XAER_RMFAIL, and fails when the isConnectionError branch is removed.

### F7 minor: rollback() of an active branch on a terminated backend now returns XAER_RMFAIL, and no test covers it (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-512` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java rollback(): the active branch's `ROLLBACK` and `ROLLBACK PREPARED` share one catch block, whose condition changed from `PSQLState.isConnectionError(ex.getSQLState())` to `connectionIsGone(ex)`.
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java: `rollbackPreparedAfterBackendTerminationMustReportRmfail` prepares the branch before it terminates the backend, as the other new tests do.
- Reproducer:

  ```java
  xaRes.start(xid, XAResource.TMNOFLAGS);
  assertTrue(TestUtil.terminateBackend(conn));

  XAException xae = assertThrows(XAException.class, () -> xaRes.rollback(xid));
  // base: XAER_RMERR; head: XAER_RMFAIL
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "rollback(): " + xae.getCause());
  ```

- Retest: A test starts a branch, terminates the backend before end() or prepare(), calls rollback(xid), and asserts the intended error code.

### F10 minor: The Javadoc of prepareBranchAndValidate says it returns the pid and the gid of the branch, but it returns only the pid (comments,tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1340 `private int prepareBranchAndValidate(Xid xid, int value)`; the body ends with `return pid;`.
- Suggestion:

  ```java
    /**
     * Prepares a branch that inserts {@code value}, and returns the pid of the backend that owns the
     * XA connection.
     */
    private int prepareBranchAndValidate(Xid xid, int value) throws Exception {
  ```

- Retest: The comment names only what the method returns.

### F11 nit: The new errorCode assertions drop the XAException cause, so a failure shows two numbers and not which SQL error produced them (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1429-1431` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406, :1429, :1460, and :1487 compare `xae.errorCode` with a text-only message; neither `xae` nor its cause reaches the report.
- Proposed solution: Put the cause in the failure message at all four assertions, for example with a message supplier that includes `xae.getCause()`.
- Retest: Forcing a different error code in each new test prints the underlying SQLException in the failure report.

### F13 nit: connectionIsGone can ask the QueryExecutor whether it is closed and drop the try/catch, whose catch branch PgConnection never reaches (simplicity)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-709` · Confidence: high

- Evidence:
  - fact: PgConnection.java:1251-1253: `isClosed()` is declared `throws SQLException` but only returns `queryExecutor.isClosed()`.
  - fact: BaseConnection.java:64 declares `QueryExecutor getQueryExecutor();`, and QueryExecutor.isClosed() declares no checked exception.
- Suggestion:

  ```java
      return PSQLState.isConnectionError(ex.getSQLState()) || conn.getQueryExecutor().isClosed();
  ```

- Retest: connectionIsGone has no catch branch for an exception that the call it makes cannot throw.

## Class C1: committedBranchMustNotBeReportedAsRolledBack is a weaker copy of its sibling test

Root cause: The change keeps two tests of one scenario, and the weaker one also carries the inaccurate and hard-to-read comments.

### F8 minor: committedBranchMustNotBeReportedAsRolledBack repeats the scenario of the next test with a weaker assertion that also accepts wrong codes (tests,simplicity)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1443-1462` · Confidence: high

- Problem: assertNotEquals(XAER_RMERR) also passes for XAER_NOTA, which tells the transaction manager the resource manager does not know the branch. The test adds only a row count of the server's state to what commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail checks.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460 `assertNotEquals(XAException.XAER_RMERR, xae.errorCode, ...)`; :1487 `assertEquals(XAException.XAER_RMFAIL, xae.errorCode, ...)` after the same steps. The setup differs in which session runs COMMIT PREPARED (`conn` at :1448, `dbConn` at :1477), and the driver's XA state is the same either way.
  - fact: Line 1449 takes the gid as `preparedGids(dbConn).get(0)`, where the sibling names its own branch with `gidOf(xid)`.
- Proposed solution: Remove this test. Move the row-count assertion to the sibling if it matters; otherwise testxa1RowCount() goes too.
- Retest: Every test of commit(xid, false) on a terminated backend for an already committed branch asserts exactly XAER_RMFAIL, and no two of them cover the same scenario.

### F9 minor: The comment "the client never learns about it" is false: the test sends COMMIT PREPARED through the client's own connection, which reads the response (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1448-1449 runs `stmt.executeUpdate("COMMIT PREPARED ...")` on `conn`, the handle of the XA connection, and executeUpdate returns only after the response is read.
- Proposed solution: F8 removes this test and the comment with it. If F8 is deferred, the comment should say that it is the XAResource that never learns about the commit.
- Retest: No comment on a COMMIT PREPARED that the test sends through `conn` and reads the response of says that the client or driver did not see its outcome.

### F12 nit: The Javadoc of committedBranchMustNotBeReportedAsRolledBack cannot be read in one pass: it points at "the same problem" and "the previous case" and runs two clauses together (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1435-1443` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1436 "The same problem may also impact data-integrity"; :1438-1440 "The client cannot distinguish this case from the previous case, {@link #commitPreparedAfterBackendTerminationMustReportRmfail}, where nothing was committed which is why it must not report a definitive XAER_RMERR error."
- Proposed solution: F8 removes this test and its Javadoc. If F8 is deferred, the comment should state its own rule: when the connection dies after the server has committed the branch, commit() must not report XAER_RMERR, because the XAResource cannot tell this from a commit that never reached the server.
- Retest: No comment in the new tests needs "the same problem" or "the previous case" resolved, or a sentence with two joined clauses re-read, to give the rule under test and its reason.

## Older than this change

### F3 major, pre-existing: commitPrepared() and rollback() still report XAER_RMERR for failures that leave the branch prepared but the connection open (architecture,intent-scope,reliability)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639-654` · Confidence: medium

- Problem: The commit message says XAER_RMERR tells the transaction manager the branch is finished. After such an error the branch is still in pg_prepared_xacts with its locks, and the transaction manager can drop it.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639 `int errorCode = XAException.XAER_RMERR;` (the same at :498 in rollback()); only 42704 and connectionIsGone(ex) change it.
  - fact: PSQLState.isConnectionError (PSQLState.java:121-126) accepts only five class 08 codes, so another one, such as 08P01, on an open connection also gets XAER_RMERR.
  - inference: PostgreSQL would reject COMMIT PREPARED and ROLLBACK PREPARED with 55000 ("prepared transaction with identifier ... is busy") while another backend is finishing it, with 42501 for a role that may not finish it, and with 25006 on a server in recovery. Each keeps the session open and the branch prepared. This comes from knowledge of the server (twophase.c), not from a local copy or a run.
  - inference: A client that lost its connection while the old backend was still finishing the command, for example on socketTimeout, gets XAER_RMFAIL, retries on a new connection, and could then receive 55000 and so XAER_RMERR.
- Proposed solution: For the prepared path, decide from whether the server has established that the branch is gone (42704, handled as now), and report a code that keeps the branch for recovery, such as XAER_RMFAIL, for every other failure, so that no cause has to be listed. A permanent error such as 42501 would then be retried until an operator acts.
- Retest: COMMIT PREPARED and ROLLBACK PREPARED that fail with a non-fatal error and leave the gid in pg_prepared_xacts do not give XAER_RMERR or XAER_NOTA. Check SQLSTATE 55000 (the transaction is busy in another backend) and, as a neighbor, 42501 (the role may not finish it), each on an open connection. The codes for 42704 stay as they are.
- Disposition: follow_up
- Follow-up: not filed

### F4 minor, pre-existing: start() still reports XAER_RMERR when BEGIN fails because the backend has terminated the session (correctness,change-reach,intent-scope)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243-248` (outside the diff) · Confidence: high

- Problem: A session ended while the XA connection sat idle (idle_session_timeout, pg_terminate_backend, a restart) is found by the next start(). The transaction manager gets an error in the branch, so it is not told that the connection is unavailable. No prepared branch is at stake on this path.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:244-247: `conn.execSQLUpdate("BEGIN")` catches SQLException and throws `XAException.XAER_RMERR` without looking at it.
  - fact: Against a fake server that answers BEGIN with a FATAL 57P01 and closes the socket, start() gives -3 (XAER_RMERR) both at the merge base and at the head.
  - fact: The javadoc of javax.transaction.xa.XAResource#start lists XAER_RMFAIL among its possible errors, and XAException describes it as "Resource manager is unavailable."
- Reproducer:

  ```java
  assertTrue(TestUtil.terminateBackend(conn));

  XAException xae = assertThrows(XAException.class,
      () -> xaRes.start(new CustomXid(4), XAResource.TMNOFLAGS));
  // actual: XAER_RMERR; expected: XAER_RMFAIL
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "start(): " + xae.getCause());
  ```

- Proposed solution: Report XAER_RMFAIL from start() when connectionIsGone(ex), and XAER_RMERR otherwise.
- Retest: start(xid, TMNOFLAGS) on an XA connection whose backend was terminated throws XAER_RMFAIL, both on the first call and on a second call on the same, now closed, connection. A BEGIN failure that leaves the connection open may still report XAER_RMERR.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Does the XA test suite pass, and do the four new tests fail without the change, against a real server? A failure there could add a finding.
- Does issue #4438 ask for more than the commit message describes? Its text could not be read, and a case it names that the change misses would be a new finding.
