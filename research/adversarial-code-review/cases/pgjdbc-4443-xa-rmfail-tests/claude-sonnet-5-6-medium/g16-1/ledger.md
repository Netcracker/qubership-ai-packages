# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

local:repo 874745258455..0dec68112f22 · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (1 major, 6 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 24 lines, scanned only: 0), reliability (single, profile medium; not read: 0 of 24 lines, scanned only: 0), tests (single, profile medium; not read: 0 of 240 lines, scanned only: 0), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 24 lines, scanned only: 0), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 24 lines, scanned only: 0), result-fidelity (group-2, profile medium), measurements (coverage and mutation ran on :postgresql); skipped: problem-fit (a bug fix with no claimed performance or usability benefit), concurrency-lifecycle (no thread, lock, shared state, or resource ownership change), security (no trust boundary, input handling, secret, or dependency change), performance (only error paths change), formats (no hand-written format), helm-charts (no chart), agent-instructions (no instruction or decision record file), family-sweep (no family qualified); failed: none

## Findings without a class

### F1 major: No test checks that recover() reports XAER_RMFAIL on a dead connection, although the commit message says four tests cover the new behaviour (tests,change-description)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440-443` · Confidence: high

- Problem: The recover() half of the fix can be reverted with every XA test still passing. It is on the path a transaction manager uses to clean up after this failure.
- Evidence:
  - fact: Commit message: "recover() had the same defect, hardcoding XAER_RMERR ... It now answers the same way." followed by "Four tests in XADataSourceTest cover the new behaviour." None of the four calls recover() after a termination.
  - fact: With the recover() error code at PGXAConnection.java:442 put back to XAException.XAER_RMERR, `./gradlew :postgresql:test --tests 'org.postgresql.test.xa.*'` passes all 44 tests.
  - fact: After the backend is terminated, recover(TMSTARTRSCAN) gives -7 (XAER_RMFAIL) at the head and -3 (XAER_RMERR) with the base PGXAConnection.java.
- Reproducer:

  ```java
  @Test
  void recoverAfterBackendTerminationMustReportRmfail() throws Exception {
    terminateBackendAndWait(backendPid());

    XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
    // head: XAER_RMFAIL (passes); base: XAER_RMERR; no existing test asserts it
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, "recover");
  }
  ```

- Proposed solution: Add a test that terminates the backend of the XA connection, calls recover(TMSTARTRSCAN), and asserts XAER_RMFAIL.
- Retest: A test calls recover(TMSTARTRSCAN) on an XAResource whose backend was terminated, asserts XAER_RMFAIL, and fails when recover() reports XAER_RMERR; or the commit message no longer claims that the tests cover recover().
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F3 minor, pre-existing: start() on a terminated backend still reports XAER_RMERR, while rollback(), commit() and recover() report XAER_RMFAIL (correctness,intent-scope,change-reach)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:245-248` (outside the diff) · Confidence: high

- Problem: start() is often the first call to meet a session that the server ended while it sat idle in a pool. XAER_RMERR does not tell the transaction manager that the resource manager is unavailable and the connection should be replaced. No branch exists yet, so nothing is orphaned.
- Evidence:
  - fact: PGXAConnection.java:246-247 throws XAException.XAER_RMERR for any SQLException from BEGIN.
  - fact: After pg_terminate_backend(), start(xid, TMNOFLAGS) gives errorCode -3 (XAER_RMERR, "FATAL: terminating connection due to administrator command"), and a second start() on the now closed connection gives -3 too. Same with the base PGXAConnection.java.
- Reproducer:

  ```java
  int pid = backendPid();
  terminateBackendAndWait(pid);
  XAException e = assertThrows(XAException.class,
      () -> xaRes.start(new CustomXid(1), XAResource.TMNOFLAGS));
  assertEquals(XAException.XAER_RMFAIL, e.errorCode); // currently XAER_RMERR
  ```

- Proposed solution: In the catch around BEGIN, report XAER_RMFAIL when connectionIsGone(ex) is true, and XAER_RMERR otherwise.
- Retest: start(xid, TMNOFLAGS) after the backend is terminated throws XAER_RMFAIL, and so does a second start() on the same, now closed, connection; a BEGIN failure on a live connection still throws XAER_RMERR.
- Disposition: extend_scope
- Follow-up: not filed

### F5 minor: No test covers the SQLSTATE check in connectionIsGone(), the case of a pooler that reports a connection error on an open socket (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704` · Confidence: high

- Problem: The commit message and the Javadoc give this case as the reason the check stays. Deleting the check, for instance as redundant with conn.isClosed(), would turn such an error back into XAER_RMERR with every test still passing.
- Evidence:
  - fact: PIT: on PGXAConnection.java:702 `if (PSQLState.isConnectionError(ex.getSQLState())) {` the mutant "removed conditional - replaced equality check with false" survived all 15 tests that reach it.
  - fact: With lines 702-704 deleted, all tests of XADataSourceTest at the head pass; only the added case in the reproducer fails: `commit ==> expected: <-7> but was: <-3>`. With the lines present it passes.
  - fact: Commit message: "The isConnectionError() check is kept and runs first, because a connection pooler can report a class 08 error and leave its own socket open, which conn.isClosed() would miss."
  - inference: The networkIssueOn* tests close the connection, so conn.isClosed() answers for them and they cannot tell whether the SQLSTATE check is there.
- Reproducer:

  ```java
  @Test
  void connectionErrorOnAnOpenConnectionReportsRmfail() throws Exception {
    try (Connection physical = TestUtil.openDB()) {
      BaseConnection real = physical.unwrap(BaseConnection.class);
      BaseConnection pooled = (BaseConnection) Proxy.newProxyInstance(
          getClass().getClassLoader(), new Class<?>[]{BaseConnection.class},
          (proxy, method, args) -> {
            if ("execSQLUpdate".equals(method.getName())) {
              throw new PSQLException("pooler lost the server", PSQLState.CONNECTION_FAILURE);
            }
            return method.invoke(real, args);
          });
      XAResource res = new PGXAConnection(pooled).getXAResource();

      XAException xae = assertThrows(XAException.class, () -> res.commit(new CustomXid(5), false));
      // head: XAER_RMFAIL; with the SQLSTATE check removed: XAER_RMERR
      assertEquals(XAException.XAER_RMFAIL, xae.errorCode, "commit");
    }
  }
  ```

- Proposed solution: Add a test where the SQL fails with a class 08 SQLSTATE while conn.isClosed() stays false, for instance through a BaseConnection wrapper passed to new PGXAConnection(...), and assert XAER_RMFAIL.
- Retest: A test fails a commit or rollback of a prepared branch with a class 08 SQLSTATE on a connection that is not closed, asserts XAER_RMFAIL, and fails when the SQLSTATE check is removed.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F9 minor: The Javadoc of prepareBranchAndValidate() says it returns the pid and the gid, but it returns only the pid (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340` · Confidence: high

- Evidence:
  - fact: XADataSourceTest.java:1337-1338: "returns the pid of the backend that owns the XA connection and the gid of the branch"; the method is `private int ...` and ends with `return pid;` at line 1350.
- Suggestion:

  ```java
    /**
     * Prepares a branch that inserts {@code value}, and returns the pid of the backend that owns the
     * XA connection.
     */
    private int prepareBranchAndValidate(Xid xid, int value) throws Exception {
  ```

- Retest: The Javadoc states only what the method returns.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F10 nit: The new errorCode assertions leave the XAException out of the failure report, so a red build shows two numbers and not why the call failed (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408` · Confidence: high

- Problem: The same holds in the three other new tests. A wrong code cannot be traced to its SQLSTATE from the CI report.
- Evidence:
  - fact: Run against the base PGXAConnection.java, the failure reads `the branch is still in pg_prepared_xacts, so the driver must report XAER_RMFAIL and let recovery retry it ==> expected: <-7> but was: <-3>`, with no SQLSTATE or server message in the message.
  - fact: XADataSourceTest.java lines 1406, 1429, 1460 and 1487 assert on xae.errorCode with a fixed message that does not include the exception.
- Proposed solution: Include the exception in the assertion message (for instance append xae and xae.getCause()), or otherwise chain it into the failure.
- Retest: With a different error code forced, the failure report of each new test shows the XAException or its SQLException cause.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F11 nit: The Javadoc of connectionIsGone() says "The SQLSTATE check stays" without saying which SQLSTATEs that check matches (naive-reader)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:692-701` · Confidence: high

- Problem: A reader cannot tell which pooler errors count as "a connection error", and "stays" describes the edit rather than the code.
- Evidence:
  - fact: PGXAConnection.java:698-699: "The SQLSTATE check stays for a connection pooler that reports a connection error and leaves its own socket open."
  - fact: PSQLState.isConnectionError() matches five states; PROTOCOL_VIOLATION("08P01") at PSQLState.java:48 is not among them.
- Proposed solution: Name the check and what it matches: PSQLState.isConnectionError(), which covers 08001, 08003, 08004, 08006, and 08007, not all of class 08.
- Retest: The Javadoc names the SQLSTATE check or the codes it matches, in the present tense.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F12 nit: "The same problem" opens a test Javadoc without saying which problem (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1465-1472` · Confidence: high

- Problem: The comment is read alone; the reader has to search the neighboring tests for the rule.
- Evidence:
  - fact: XADataSourceTest.java:1466: "The same problem, with the branch already committed by someone else."
- Proposed solution: State the rule first: a commit that finds the connection dead reports XAER_RMFAIL even where the branch is already committed.
- Retest: The first sentence of the Javadoc states the behavior under test without referring to another comment.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F13 nit: backendPid() and terminateBackendAndWait() reimplement org.postgresql.test.TestUtil.terminateBackend(Connection), which already terminates and waits (architecture)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358-1381` · Confidence: high

- Evidence:
  - fact: testkit/src/main/java/org/postgresql/test/TestUtil.java:1109-1117: terminateBackend() gets the backend pid, calls pg_terminate_backend on a privileged connection, and returns waitForBackendTermination().
  - fact: TestUtil.terminateBackend(xaconn.getConnection()) returns true when run against the XA connection's logical handle.
- Proposed solution: Call TestUtil.terminateBackend(conn) and assert that it returns true; drop the two helpers if nothing else needs them.
- Retest: The XA tests terminate the backend through TestUtil.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F14 nit: The try/catch in connectionIsGone() can go: conn.getQueryExecutor().isClosed() reads the same flag and throws no checked exception (simplicity)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701-710` · Confidence: high

- Problem: The `catch (SQLException ignore) { return true; }` branch is unreachable with the driver's own connection, yet a reader has to work out when the closed check can fail and why that means the connection is gone.
- Evidence:
  - fact: PgConnection.java:1251-1253: `isClosed()` is `return queryExecutor.isClosed();`. QueryExecutor.java:476 declares `boolean isClosed();` with no throws clause, and BaseConnection exposes `getQueryExecutor()`.
  - fact: With the suggested body, the XA tests (`--tests 'org.postgresql.test.xa.*'`) compile and pass, 44 of 44.
- Suggestion:

  ```java
    private boolean connectionIsGone(SQLException ex) {
      return PSQLState.isConnectionError(ex.getSQLState()) || conn.getQueryExecutor().isClosed();
    }
  ```

- Retest: connectionIsGone() has no branch for a failure of the closed check, and the XA tests pass.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Class C1: committedBranchMustNotBeReportedAsRolledBack does not test what it describes

Root cause: The test sets out to simulate a lost COMMIT PREPARED response but only commits the branch and kills the backend, so its comments claim more than it does and its assertion is weaker than the next test's.

### F7 minor: committedBranchMustNotBeReportedAsRolledBack only asserts that the code is not XAER_RMERR, so it passes when commit() reports XA_RBROLLBACK (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460-1461` · Confidence: high

- Problem: Any other wrong code satisfies it too, including the one that literally says the committed branch was rolled back. The next test, commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail, sets up the same state for the driver (branch already committed, backend terminated, commit) and asserts the exact code.
- Evidence:
  - fact: `assertNotEquals(XAException.XAER_RMERR, xae.errorCode,` at XADataSourceTest.java:1460.
  - fact: With commitPrepared() changed to set XA_RBROLLBACK (100) instead of XAER_RMFAIL, this test passed, while commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail, commitPreparedAfterBackendTerminationMustReportRmfail and networkIssueOnCommit failed.
  - inference: The two tests differ only in which session runs COMMIT PREPARED, which the terminated connection cannot observe at commit() time.
- Proposed solution: Drop this test in favour of the next one, or assert XAER_RMFAIL here.
- Retest: Either the test is gone, or it fails when commit() reports XA_RBROLLBACK, and also when it reports XAER_NOTA, for a committed branch on a terminated backend.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F8 minor: The test says the client never learns that the branch was committed, but it runs COMMIT PREPARED on the XA connection and reads the reply (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447-1450` · Confidence: high

- Problem: The Javadoc describes a connection that drops before the driver reads the response. The test does not produce that: COMMIT PREPARED succeeds on conn, and only the XAResource state is unaware of it. A maintainer would believe the lost-response window is covered.
- Evidence:
  - fact: XADataSourceTest.java:1447-1449: "// The server commits the branch; the client never learns about it." followed by conn.createStatement() and executeUpdate("COMMIT PREPARED ..."); conn is xaconn.getConnection().
- Proposed solution: F7 covers the test itself: if it is dropped, this comment goes with it. If it is kept, the comments say what it does: the client commits the branch with plain SQL, behind the XAResource's back, before the backend is terminated.
- Retest: The comments of the test describe a commit that the client performs and sees, or the test drops the response to a COMMIT PREPARED the XAResource sends.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Class C2: rollback() of an unprepared branch changed without being stated or tested

Root cause: The new check sits in a catch that rollback() shares between the unprepared and the prepared path, and the change accounts only for the prepared one.

### F4 minor: The changelog and commit message do not say that rollback() of an unprepared branch on a terminated backend now reports XAER_RMFAIL too (change-description,intent-scope)

`CHANGELOG.md:8` · Confidence: high

- Problem: Both limit the change to a prepared branch and to recover(), so someone upgrading does not learn that a rollback before prepare() reports a different code.
- Evidence:
  - fact: CHANGELOG.md:8: "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()` is now reported as `XAER_RMFAIL`".
  - fact: rollback() sends a plain ROLLBACK for the active or ended branch (PGXAConnection.java:475) and ends in the same catch, with connectionIsGone(ex) at line 508.
  - fact: start, end, terminate the backend, rollback: errorCode -3 (XAER_RMERR) with the base PGXAConnection.java, -7 (XAER_RMFAIL) at the head.
- Reproducer:

  ```java
  xaRes.start(xid, XAResource.TMNOFLAGS);
  xaRes.end(xid, XAResource.TMSUCCESS);
  // terminate the backend from another session
  xaRes.rollback(xid);
  // base: XAER_RMERR; head: XAER_RMFAIL
  ```

- Proposed solution: Name the unprepared-branch rollback() in the CHANGELOG entry and the commit message.
- Retest: The CHANGELOG entry states what rollback() of an unprepared branch reports when the backend has terminated, and it matches the code.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F6 minor: No test covers rollback() of a not-yet-prepared branch on a terminated backend, which now reports XAER_RMFAIL instead of XAER_RMERR (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-512` · Confidence: high

- Problem: The changed condition is shared by both arms of rollback(), and only the prepared arm is tested with a terminated backend, so the new result on the active-branch arm can change unnoticed (for instance if the check moves into the prepared arm).
- Evidence:
  - fact: rollback() runs `conn.execSQLUpdate("ROLLBACK")` for the active branch and reaches the same `if (connectionIsGone(ex))` in its catch.
  - fact: A test doing start, end, terminate, rollback passes at the head with XAER_RMFAIL and fails with the base PGXAConnection.java: `expected: <-7> but was: <-3>`.
  - fact: The added test rollbackPreparedAfterBackendTerminationMustReportRmfail prepares the branch first.
- Reproducer:

  ```java
  int pid = backendPid();
  Xid xid = new CustomXid(6);
  xaRes.start(xid, XAResource.TMNOFLAGS);
  xaRes.end(xid, XAResource.TMSUCCESS);
  terminateBackendAndWait(pid);

  XAException xae = assertThrows(XAException.class, () -> xaRes.rollback(xid));
  // head: XAER_RMFAIL; base: XAER_RMERR; no existing test asserts either
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, "rollback of an active branch");
  ```

- Proposed solution: Add a test for the active branch: start, end, terminate the backend, rollback, assert the intended code.
- Retest: A test rolls back an unprepared branch whose backend was terminated and asserts the intended error code.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Older than this change

### F2 major, pre-existing: commitPrepared() and rollback() still default to XAER_RMERR for errors that leave the branch prepared, such as 42501 on an open connection (architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639-656` · Confidence: medium

- Problem: XAER_RMERR tells the transaction manager the branch is finished. COMMIT PREPARED and ROLLBACK PREPARED override it only for 42704 and for a lost connection, so other errors still abandon a prepared branch that holds its locks.
- Evidence:
  - fact: PGXAConnection.java:498-515 (rollback) and 639-656 (commitPrepared) start from XAER_RMERR, then handle 42704 and connectionIsGone(ex) only.
  - fact: A branch prepared by one role, then commit(xid, false) or rollback(xid) through an XAResource of another non-superuser role: errorCode -3 (XAER_RMERR), "ERROR: permission denied to finish prepared transaction", and pg_prepared_xacts still holds 1 row. The result is the same with the base PGXAConnection.java.
  - inference: A cancelled statement (57014), "prepared transaction is busy" (55000), or a pooler error 08000 or 08P01 that leaves the socket open would take the same path, since isConnectionError() matches none of them.
  - inference: By the X/Open XA definitions, XAER_RMERR from commit means the branch's work has been rolled back; quoted from memory of the specification, not from a local copy.
- Reproducer:

  ```java
  // xid prepared through xaRes; other = XAResource of a second non-superuser role
  XAException e = assertThrows(XAException.class, () -> other.commit(xid, false));
  assertTrue(isPrepared(xid));
  assertNotEquals(XAException.XAER_RMERR, e.errorCode); // currently XAER_RMERR
  ```

- Proposed solution: After a failed COMMIT PREPARED or ROLLBACK PREPARED, decide the error code from whether the branch may still be prepared, not only from whether the connection is gone. Where it may, report a code that keeps the branch for a later retry, such as XAER_RMFAIL. The answer for a branch that another session already finished (42704, covered by commitByDifferentConnection) needs to be decided separately.
- Retest: commit(xid, false) and rollback(xid) from a second non-superuser role on a prepared branch do not report XAER_RMERR while pg_prepared_xacts still holds the branch.
- Disposition: follow_up
- Follow-up: not filed
