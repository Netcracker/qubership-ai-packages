# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

/var/tmp/eval-247/tmp/tmp.X0Iit2SXVy/repo · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (2 major, 6 minor, 4 nit)
Axes run: change-reach (single, profile medium), correctness (single, profile medium; not read: 0 of 24 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 240 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 24 lines, scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 24 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 24 lines, scanned only: 0, shards/unread.md), measurements (diff coverage and mutation both ran with cribro; measure/README.md); skipped: problem-fit (a bug fix with no claimed speed, memory, or usability benefit and no feature request), result-fidelity (no measurement, query result, or converted value is computed), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changes), security (no trust boundary, input handling, secret, or dependency changes), performance (only failure paths change), formats (no hand-written format changes), helm-charts (no Helm chart in the change), agent-instructions (no instructions or decision record changes), family-sweep (no family qualifies); failed: none

## Findings without a class

### F1 major: All four new tests fail on PostgreSQL 9.1, which the CI matrix includes, because the test user may not terminate another backend there; use `TestUtil.terminateBackend` (change-reach,tests,architecture)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358-1371` · Confidence: high

- Problem: A CI job that draws 9.1 with XA enabled goes red. A superuser connection inside the helper would not be enough, because `pg_stat_activity` has no `pid` or `state` column before 9.2.
- Evidence:
  - fact: Run of `./gradlew :postgresql:test --tests '*XADataSourceTest'` at the reviewed head against `postgres:9.1`, with `max_prepared_transactions=64` and a non-superuser `test`: 44 completed, 4 failed. Each new test fails with `ERROR: must be superuser to signal other server processes`.
  - fact: `.github/workflows/matrix.mjs:74` lists `'9.1'`, and line 395 requires a job for it: `{pg_version: matrix.axisByName.pg_version.values[0]},`. No `matrix.exclude` or `matrix.imply` rule ties `xa` to a server version, so that job can have `xa: yes`.
  - fact: `testkit/src/main/java/org/postgresql/test/TestUtil.java:1109` `terminateBackend(Connection conn)` sends the signal over a privileged connection and waits up to 30 seconds for the process to exit. `isPidAlive` (line 1045) queries `procpid` on servers before 9.2. The new loop repeats this with a wait of about 5 seconds.
  - fact: With the four calls replaced by `assertTrue(TestUtil.terminateBackend(conn), "terminateBackend")`, the whole class passes on both 9.1 and 17.
- Proposed solution: Assert in the four tests that `TestUtil.terminateBackend(conn)` returns `true`. Then delete `terminateBackendAndWait()`, `backendPid()`, the pid that `prepareBranchAndValidate()` returns, and the `TimeUnit` import, which nothing else uses.
- Retest: The backend-termination tests of `XADataSourceTest` run and pass, without being skipped, on PostgreSQL 9.1 and on a current version, with `max_prepared_transactions` above zero and a non-superuser `test`.

### F2 major: No test covers the new `XAER_RMFAIL` answer of `recover()`, although the commit message says that four tests cover the new behaviour (tests,change-description)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440-443` · Confidence: high

- Problem: If `recover()` went back to always answering `XAER_RMERR`, the suite would stay green.
- Evidence:
  - fact: Mutation run over the whole test suite, line 442: `survived: removed conditional - replaced equality check with false, in recover`. The only test that reaches the line is `recover_inFailedTransaction_failsWithRMERR`, which expects `XAER_RMERR`.
  - fact: The commit message says: "recover() had the same defect, hardcoding XAER_RMERR" and "Four tests in XADataSourceTest cover the new behaviour." After the backend is terminated, those four call only `rollback(xid)` and `commit(xid, false)`.
  - fact: The test in the reproducer passes at the reviewed head. With the base version of `PGXAConnection.java` it fails: `expected: <-7> but was: <-3>`.
- Reproducer:

  ```java
  @Test
  void recoverAfterBackendTerminationReportsRmfail() throws Exception {
    assertTrue(TestUtil.terminateBackend(conn), "terminateBackend");
    XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
    // base: XAER_RMERR (-3); reviewed head: XAER_RMFAIL (-7), asserted by no test
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "recover() failed with " + xae.getCause());
  }
  ```

- Proposed solution: Add the test from the reproducer, and correct the number of tests in the commit message or drop that paragraph.
- Retest: A test calls `recover(TMSTARTRSCAN)` after the backend was terminated, asserts `XAER_RMFAIL`, and fails when the `catch` block of `recover()` always answers `XAER_RMERR`.

### F3 minor: Class 08 errors such as `08P01` and `08000` on a socket that stays open are still reported as `XAER_RMERR`, although the commit message says the SQLSTATE check covers this case (correctness,architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704` · Confidence: medium

- Problem: When a connection pooler answers `COMMIT PREPARED` or `ROLLBACK PREPARED` this way, the transaction manager is told that the branch is finished while it is still prepared and holds its locks.
- Evidence:
  - fact: The commit message says: "a connection pooler can report a class 08 error and leave its own socket open, which conn.isClosed() would miss".
  - fact: `pgjdbc/src/main/java/org/postgresql/util/PSQLState.java:121` (`isConnectionError`) compares with `08001`, `08003`, `08004`, `08006`, and `08007` only.
  - fact: Run at the reviewed head on PostgreSQL 17 through a test proxy that answers `COMMIT PREPARED` and `ROLLBACK PREPARED` with an ErrorResponse and ReadyForQuery and keeps the socket open: `08006` gives -7 (`XAER_RMFAIL`); `08000`, `08P01`, `08S01`, `57P01`, and `57P05` give -3 (`XAER_RMERR`). In every case `isClosed()` is false and the branch is still prepared.
  - fact: For `08000`, `08P01`, and `08S01`, `recover()` gives -3 at the base as well as at the reviewed head (the reproducer's setup), so the change claims this case without changing it.
  - fact: With the condition replaced by a test for the prefix `08`, the three class 08 states give -7 for `commit()`, `rollback()`, and `recover()`, `42704` still gives -3, and `XADataSourceTest` passes.
  - inference: The proxy stands in for a pooler. No real pooler was run, so which products send these states and keep the socket open is not established.
- Reproducer:

  ```java
  try (Statement st = conn.createStatement()) {
    // stands in for a pooler: the server reports 08P01 and the connection stays open
    st.execute("CREATE FUNCTION pg_temp.report_connection_failure() RETURNS text LANGUAGE plpgsql AS "
        + "$$ BEGIN RAISE EXCEPTION 'pooler lost its server' USING ERRCODE = '08P01'; END $$");
    st.execute("CREATE TEMP VIEW pg_prepared_xacts AS SELECT pg_temp.report_connection_failure() AS gid,"
        + " current_database() AS database, current_user AS owner");
    st.execute("SET search_path = pg_temp, pg_catalog, public");
  }
  XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
  // current: XAER_RMERR (-3); expected: XAER_RMFAIL (-7), as for 08006
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode);
  ```

- Proposed solution: Test for the whole class in `connectionIsGone`: `sqlState != null && sqlState.startsWith("08")`. Adding `08P01` to the list would still miss `08000`. This does not cover a pooler that passes on `57P01` and keeps its socket open, so also narrow "covers every terminating SQLSTATE" in the changelog and the commit message to a session whose socket is closed. Handling that case needs the severity of the server error, which is a separate decision.
- Retest: With the connection still open, `commit(xid, false)`, `rollback(xid)`, and `recover(TMSTARTRSCAN)` answer `XAER_RMFAIL` for SQLSTATE `08P01`, and also for `08000`; `42704` for an xid prepared on this connection still answers `XAER_RMERR`. For `57P01` on an open connection, either the answer is `XAER_RMFAIL`, or the changelog and the commit message do not claim that case.

### F4 minor, pre-existing: `start()` still reports `XAER_RMERR` when the backend is gone, while `recover()`, `commit()`, and `rollback()` now report `XAER_RMFAIL` (change-reach,correctness,architecture,intent-scope)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243-248` (outside the diff) · Confidence: high

- Problem: A session that `idle_session_timeout` or an administrator ends between two transactions fails at the `BEGIN` of the next `start()`. The transaction manager is then told of an error in the resource manager, not that it is unavailable. No prepared branch is at risk on this path.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:246-247` throws `XAException.XAER_RMERR` for every `SQLException` from `BEGIN`.
  - fact: Run on PostgreSQL 17: after `pg_terminate_backend`, and also after `idle_session_timeout`, `start(xid, TMNOFLAGS)` gives -3 (`XAER_RMERR`) with SQLSTATE `57P01` or `57P05`. A second `start()` on the connection, by then closed, gives -3 with `08003`. The base gives the same codes.
  - fact: In the same run at the reviewed head, `recover()`, `commit(xid, false)`, and `rollback(xid)` give -7 (`XAER_RMFAIL`) after either cause, and so do `prepare()` and `commit(xid, true)` after `pg_terminate_backend`.
  - fact: With the proposed check, all these `start()` calls give -7, and a `BEGIN` that fails with `25P02` on a live connection still gives -3.
  - inference: How a transaction manager reacts to the two codes from `start()` differs between products; none was run.
- Reproducer:

  ```java
  assertTrue(TestUtil.terminateBackend(conn), "terminateBackend");
  XAException xae = assertThrows(XAException.class,
      () -> xaRes.start(new CustomXid(9), XAResource.TMNOFLAGS));
  // current: XAER_RMERR (-3); expected: XAER_RMFAIL (-7)
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode);
  ```

- Proposed solution: Choose the code in this `catch` with `connectionIsGone(ex)`, as `recover()` does.
- Retest: `start(xid, TMNOFLAGS)` answers `XAER_RMFAIL` after `pg_terminate_backend`, after `idle_session_timeout` ends the session, and for a second `start()` on the connection that is by then closed. A `BEGIN` that fails on a live connection still answers `XAER_RMERR`.
- Disposition: extend_scope
- Follow-up: not filed

### F6 minor: The changelog and the commit message limit the change to prepared branches, but `rollback()` of a branch that was never prepared also changes from `XAER_RMERR` to `XAER_RMFAIL` (change-description,intent-scope)

`CHANGELOG.md:8` · Confidence: high

- Problem: When the backend dies before `prepare()`, the server has already discarded the work, yet the transaction manager now gets "unavailable, retry" where it got a final error. A user who meets the new code for such a branch finds no mention of it.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:475` sends `ROLLBACK` for the active branch inside the same `try` whose `catch` calls `connectionIsGone(ex)` at line 508.
  - fact: Run on PostgreSQL 17: `start`, `end`, terminate the backend, `rollback(xid)` gives -3 (`XAER_RMERR`) at the base and -7 (`XAER_RMFAIL`) at the reviewed head, with SQLSTATE `57P01` in both.
  - fact: `CHANGELOG.md:8` names "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()`" and `recover()`; the commit subject says "commit or rollback of a prepared branch".
  - inference: The base already answered `XAER_RMFAIL` on this path for the class 08 states it lists, so the new code is consistent and only the description is incomplete.
- Proposed solution: State in the changelog entry and the commit message that `rollback()` of a branch that is not prepared reports `XAER_RMFAIL` too.
- Retest: The changelog entry and the commit message agree with what `rollback(xid)` reports for a branch that was ended but not prepared when its backend is terminated.

### F7 minor: No test covers `rollback()` of a branch that was never prepared after the backend has died, although its error code changes too (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:505-513` · Confidence: high

- Problem: The `catch` block serves both the active and the prepared branch, and the new tests reach it only through `ROLLBACK PREPARED`. A later change that limits the check to prepared branches would go unnoticed.
- Evidence:
  - fact: The one new test that calls `rollback()` on a dead backend first calls `prepareBranchAndValidate()` (`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1394`).
  - fact: The test in the reproducer passes at the reviewed head and fails with the base version of `PGXAConnection.java`: `expected: <-7> but was: <-3>`.
- Reproducer:

  ```java
  Xid xid = new CustomXid(3);
  xaRes.start(xid, XAResource.TMNOFLAGS);
  xaRes.end(xid, XAResource.TMSUCCESS);
  assertTrue(TestUtil.terminateBackend(conn), "terminateBackend");
  XAException xae = assertThrows(XAException.class, () -> xaRes.rollback(xid));
  // base: XAER_RMERR (-3); reviewed head: XAER_RMFAIL (-7)
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "rollback() failed with " + xae.getCause());
  ```

- Retest: A test rolls back a branch that was started and ended but not prepared, after its backend was terminated, and asserts the error code the change intends for it.

### F8 minor: No test covers a class 08 error on a connection that is still open, the only reason `connectionIsGone()` keeps the SQLSTATE check (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701-706` · Confidence: high

- Problem: Someone could delete the check as redundant with `conn.isClosed()`, and no test would fail.
- Evidence:
  - fact: Mutation run over the whole test suite, line 702: `survived: removed conditional - replaced equality check with false, in connectionIsGone`.
  - fact: The Javadoc says: "The SQLSTATE check stays for a connection pooler that reports a connection error and leaves its own socket open."
  - fact: The test in the reproducer passes at the reviewed head on PostgreSQL 17. With the `isConnectionError` check removed it fails with `expected: <-7> but was: <-3>`, and every other test of `XADataSourceTest` still passes.
- Reproducer:

  ```java
  try (Statement st = conn.createStatement()) {
    st.execute("CREATE FUNCTION pg_temp.report_connection_failure() RETURNS text LANGUAGE plpgsql AS "
        + "$$ BEGIN RAISE EXCEPTION 'pooler lost its server' USING ERRCODE = '08006'; END $$");
    st.execute("CREATE TEMP VIEW pg_prepared_xacts AS SELECT pg_temp.report_connection_failure() AS gid,"
        + " current_database() AS database, current_user AS owner");
    st.execute("SET search_path = pg_temp, pg_catalog, public");
  }
  XAException xae = assertThrows(XAException.class, () -> xaRes.recover(XAResource.TMSTARTRSCAN));
  assertFalse(conn.isClosed(), "conn.isClosed()");
  // head: XAER_RMFAIL (-7); without the isConnectionError check: XAER_RMERR (-3)
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "recover() failed with " + xae.getCause());
  ```

- Proposed solution: Add the case. A temporary view that shadows `pg_prepared_xacts` produces the error without a pooler.
- Retest: A test in which the server reports a class 08 SQLSTATE while `conn.isClosed()` is `false` asserts `XAER_RMFAIL`, and it fails when `connectionIsGone()` relies on `conn.isClosed()` alone.

### F9 minor: `committedBranchMustNotBeReportedAsRolledBack` repeats the test after it with a weaker assertion, and passes when the driver reports the committed branch as rolled back (tests,simplicity,comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1443-1463` · Confidence: high

- Problem: It excludes only `XAER_RMERR`, so it accepts the `XA_RB*` codes its name rules out. Its comments also promise a case it does not set up: they describe a `COMMIT PREPARED` whose response is lost, but the test reads that response before it terminates the backend.
- Evidence:
  - fact: With `commitPrepared()` changed to answer `XA_RBROLLBACK` for a lost connection, this test still passes, while the other two new commit tests fail with `expected: <-7> but was: <100>`.
  - fact: `commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail` (`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1472-1491`) sets up the same state, a committed branch and a dead backend, and asserts `XAER_RMFAIL`. Only the session that runs `COMMIT PREPARED` differs, which the code under test does not see.
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1436-1437`: "the connection can drop after the server has received and committed COMMIT PREPARED, but before the driver reads the response". Line 1449 runs `COMMIT PREPARED` with `stmt.executeUpdate` on `conn`, which returns after the driver has read the response; the backend is terminated at line 1453.
- Proposed solution: Remove this test and its Javadoc. If the row count matters, move that assertion to the next test. The commit message then counts one test fewer.
- Retest: No test of a committed branch on a dead backend passes when `commit(xid, false)` answers `XA_RBROLLBACK`, and no comment describes a lost `COMMIT PREPARED` response unless its test drops the connection before the driver reads that response.

### F10 minor: The Javadoc of `prepareBranchAndValidate()` says it returns the gid of the branch as well, but it returns only the pid (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1340` declares `private int prepareBranchAndValidate(Xid xid, int value)`, and line 1350 is `return pid;`.
- Proposed solution: If the tests stop needing the pid because they use `TestUtil.terminateBackend(conn)`, make the method `void` and drop the whole clause about the return value instead.
- Suggestion:

  ```java
    /**
     * Prepares a branch that inserts {@code value}, and returns the pid of the backend that owns the
     * XA connection.
     */
    private int prepareBranchAndValidate(Xid xid, int value) throws Exception {
  ```

- Retest: The comment names only what the method returns.

### F11 nit: When one of the new error-code assertions fails, the report does not show the exception that carried the code (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408` · Confidence: high

- Problem: The SQLSTATE and the server error decide the code, so a red build has to be rerun to learn why it differs. The same holds for the assertions at lines 1429, 1460, and 1487.
- Evidence:
  - fact: Failure output with the base version of `PGXAConnection.java`: `the branch is still in pg_prepared_xacts, so the driver must report XAER_RMFAIL and let recovery retry it ==> expected: <-7> but was: <-3>`. The cause, `FATAL: terminating connection due to administrator command`, is not in the message.
- Proposed solution: Add `xae.getCause()` to the message of each error-code assertion.
- Retest: With a wrong error code returned, the failure output of each backend-termination test contains the text of the underlying `SQLException`.

### F12 nit: The Javadocs of the commit tests open with "The same defect" and "The same problem" without saying what the defect is (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1412-1417` · Confidence: high

- Problem: A reader who arrives from a failed test has to open another test's comment to learn the rule.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1413`: "The same defect as {@link #rollbackPreparedAfterBackendTerminationMustReportRmfail} but on the commit path."
  - fact: Line 1436: "The same problem may also impact data-integrity"; line 1438: "the previous case"; line 1466: "The same problem, with the branch already committed by someone else."
- Proposed solution: Remove this comment, since the test name states the rule, and let the others state their own case first.
- Retest: No Javadoc of the new tests relies on "the same defect", "the same problem", or "the previous case" for its meaning.

### F13 nit: The Javadoc of `gidOf` calls the whole PostgreSQL gid a component of the `Xid` (vocabulary)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1308-1311` · Confidence: high

- Problem: The components of an `Xid` are the format id, the global transaction id, and the branch qualifier, so "the gid component" reads as the global transaction id alone.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1313-1315` concatenates `getFormatId()`, `getGlobalTransactionId()`, and `getBranchQualifier()`.
- Suggestion:

  ```java
    /**
     * Returns the gid under which {@code xid} is stored in {@code pg_prepared_xacts}.
     */
    private static String gidOf(Xid xid) {
  ```

- Retest: The comment describes the return value as the gid that identifies `xid` in `pg_prepared_xacts`, not as a part of the `Xid`.

### F14 nit: The change rewraps an assertion in the unrelated test `commitByDifferentConnection`; restore the original line (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:641-642` · Confidence: high

- Evidence:
  - fact: The hunk only splits one line in two; the expected value, the actual value, and the message are the same.
- Suggestion:

  ```java
        assertEquals(XAException.XAER_RMERR, xae.errorCode, "Commit call on already committed xid " + xid + " expects XAER_RMERR");
  ```

- Retest: The diff no longer touches `commitByDifferentConnection`.

## Older than this change

### F5 minor, pre-existing: A session ended by `idle_session_timeout` (`57P05`) fires no `connectionErrorOccurred` event, because `PGPooledConnection` keeps its own list of fatal SQLSTATEs (change-reach)

`pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:210-224` (outside the diff) · Confidence: high

- Problem: `PGXAConnection` extends this class. When a statement on the connection's handle is the first to meet the dead session, the pool or application server that listens for the event is not told to discard the physical connection.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:215-217` lists `57P01`, `57P02`, and `57P03` only; `fireConnectionError` (line 250) returns without an event for any other class 57 state.
  - fact: Run on PostgreSQL 17 with a listener on the `XAConnection`: after `pg_terminate_backend`, `SELECT 1` on the handle fails with `57P01` and fires one event; after `idle_session_timeout` it fails with `57P05` and fires none. The base gives the same counts.
  - fact: With `fireConnectionError` also firing when the physical connection is closed, `57P05` fires one event, and a syntax error on a live connection still fires none.
- Reproducer:

  ```java
  // PostgreSQL 14+; the listener on xaconn counts connectionErrorOccurred
  try (Statement st = conn.createStatement()) {
    st.execute("SET idle_session_timeout='300ms'");
  }
  Thread.sleep(1000);
  try (Statement st = conn.createStatement()) {
    st.execute("SELECT 1"); // fails with 57P05
  } catch (SQLException expected) {
  }
  // current: 0 events; expected: 1
  ```

- Proposed solution: Make `fireConnectionError` fire also when the physical connection is closed, and keep the list for errors that leave it open. Adding only `57P05` would still miss `57P04` (`database_dropped`) and later codes.
- Retest: A listener on the pooled or XA connection receives `connectionErrorOccurred` when a statement fails with `57P05`, and also when the server ends the session with a FATAL error whose SQLSTATE is not in the list, such as `57P04`; a statement that fails on a live connection with a syntax error fires none.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The text of issue #4438 was not available, so the review compared the change only with the commit message; the issue may ask for more, such as start() or the pool event.
- Which connection poolers, if any, report a FATAL or class 08 error and keep their own socket open: this decides how often the open-socket case occurs in practice.
- No transaction manager was run, so how one reacts to the code that start() returns is unverified.
