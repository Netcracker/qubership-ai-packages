# Review ledger: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

/var/tmp/eval-247/tmp/tmp.7Ml3OgCdu3/repo · revision 0dec68112f22aefbf446278bc77a4ddb0741e3ea

Result: REQUEST_CHANGES (2 major, 7 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), change-reach (single, profile medium), tests (single, profile medium; not read: 0 of 240 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 24 lines (0%), scanned only: 0, shards/unread.md), measurements (cribro coverage and mutation both ran, but no PostgreSQL server is available, so XADataSourceTest did not start: 0 of 9 changed lines executed, no mutant reached. The zeros are not evidence of missing tests.); skipped: problem-fit (a defect fix; the description claims no speed, capacity, or usability benefit and answers no feature request), result-fidelity (the change computes no measurement, query result, or converted value; the returned error code is checked by correctness), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changes), security (no trust boundary, input handling, secret, or dependency changes), performance (the changed code runs only on a failure path), formats (no hand-written format changes), helm-charts (no Helm chart changes), agent-instructions (no instruction file or decision record changes), family-sweep (no recurring family and none with two members); failed: none
Not checked: The behavior against a real PostgreSQL server, including the four new tests: no server was available, so the error codes were checked only against a loopback server that sends canned protocol messages

## Class C1: The `recover()` change has no test

Root cause: No test calls `recover()` after the backend is terminated, so its new error code is unprotected and the commit message's claim of test coverage is not true for it.

### F2 major: No test covers the change of `recover()` from `XAER_RMERR` to `XAER_RMFAIL` when the backend is gone (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440-443` · Confidence: high

- Problem: The commit message and the changelog both claim this behavior. If `recover()` went back to the hardcoded `XAER_RMERR`, every test would still pass.
- Evidence:
  - fact: Commit message: "recover() had the same defect, hardcoding XAER_RMERR, on the path the transaction manager uses to clean up after this very failure. It now answers the same way."
  - fact: After the backend is terminated, the four new tests call only `rollback` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1399) and `commit` (:1424, :1456, :1484). The one existing test in which `recover()` fails, `recover_inFailedTransaction_failsWithRMERR` (:1025), has a live connection and asserts `XAER_RMERR`.
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): after FATAL 57P01 and a closed socket, `recover(TMSTARTRSCAN)` gives -3 (`XAER_RMERR`) at the base and -7 (`XAER_RMFAIL`) at the head, so a test of this case fails without the change.
- Reproducer:

  ```java
  @Test
  void recoverAfterBackendTerminationMustReportRmfail() throws Exception {
    assertTrue(TestUtil.terminateBackend(conn), "the backend did not terminate");

    XAException xae = assertThrows(XAException.class,
        () -> xaRes.recover(XAResource.TMSTARTRSCAN));
    // base: XAER_RMERR (-3); head: XAER_RMFAIL (-7)
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "recover() failed with " + xae.getCause());
  }
  ```

- Retest: A test calls `recover(TMSTARTRSCAN)` on a connection whose backend was terminated and asserts `XAER_RMFAIL`. It fails when the catch block of `recover()` uses `XAER_RMERR` unconditionally.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F6 minor: The commit message says four tests cover the new behavior, but none of them exercises the `recover()` change it describes just above (change-description)

no line · Confidence: high

- Problem: A reader of the history takes the `recover()` change as tested.
- Evidence:
  - fact: Commit message: "Four tests in XADataSourceTest cover the new behaviour. All four fail without this change and pass with it."
  - fact: After terminating the backend, the four tests call only `xaRes.rollback(xid)` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1399) and `xaRes.commit(xid, false)` (:1424, :1456, :1484). No added line calls `recover(`.
- Proposed solution: The test that F2 asks for makes the claim true, once the number of tests in the message is updated. If that test is deferred, take the claim about test coverage out of the message.
- Retest: The commit message makes no claim of test coverage that includes `recover()`, unless a test terminates the backend and asserts the code `recover()` reports.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Findings without a class

### F1 major: The four new XA tests cannot pass on PostgreSQL 9.1, which the CI matrix still runs: `terminateBackendAndWait` needs `pg_stat_activity.pid` and lets an ordinary user terminate a backend (change-reach, tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358-1371` · Confidence: high

- Problem: A CI job that combines PostgreSQL 9.1 with XA fails in this helper before any of the four tests reaches the behavior it checks. The `xa` value of the 9.1 job is drawn at random, so the failure appears in some CI runs and not in others.
- Evidence:
  - fact: `.github/workflows/matrix.mjs:74` lists `'9.1'` in the `pg_version` axis, line 395 requires a job with the lowest version, and no `exclude` or `imply` rule ties `xa` to a server version. `CONTRIBUTING.md:9` gives 9.1 as the oldest supported server.
  - fact: `testkit/src/main/java/org/postgresql/test/TestUtil.java:1046-1048` already selects the column by version: `WHERE pid = ?)" // 9.2+ use pid column`, otherwise `WHERE procpid = ?)"; // Use older procpid`.
  - fact: The helper runs its queries on `dbConn`, which `setUp` opens with `TestUtil.openDB()`. `docker/postgres-server/scripts/post-startup.sh:71` creates that user with `CREATE USER test with password 'test'`, so it is not a superuser.
  - fact: `TestUtil.terminateBackend(Connection)` (`TestUtil.java:1109`) calls `pg_terminate_backend` over a privileged connection and waits up to 30 seconds with the version-aware query; the new helper waits about 5. `ConnectionPoolTest`, `IsValidTest`, `BatchExecuteTest`, `CopyTest`, and `ReplicationConnectionTest` already use it.
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): the calls that `TestUtil.terminateBackend` makes on its argument (`unwrap(PGConnection.class).getBackendPID()`, `getMetaData().getURL()`, `getClientInfo()`) succeed on the connection that `XAConnection.getConnection()` returns.
  - inference: PostgreSQL 9.2 was the first version to let a user terminate that user's own sessions and to name the columns `pid` and `state`. On 9.1 the helper would therefore fail at `pg_terminate_backend`, and a superuser would fail next at the missing columns. Not run.
- Proposed solution: Terminate the backend with `TestUtil.terminateBackend(conn)` and assert that it returns `true`. `terminateBackendAndWait` and `backendPid` can then be removed, and `prepareBranchAndValidate` has no pid to return.
- Retest: With PostgreSQL 9.1, `max_prepared_transactions` above zero, and an ordinary `test` user, the four new tests in `XADataSourceTest` pass. They also pass on 9.2 and on a current version.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F3 minor, pre-existing: `start()` still reports `XAER_RMERR` when the backend has terminated the session, the same hardcoded code this change replaces in `recover()` (correctness, change-reach, intent-scope, architecture)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243-248` (outside the diff) · Confidence: high

- Problem: `BEGIN` is often the first statement after an idle period, so a session ended by `idle_session_timeout` often fails here first. The transaction manager then receives the code for an error in the branch, not the code for an unavailable resource manager. No prepared branch is at risk on this path.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:244-247`: the `catch (SQLException ex)` around `conn.execSQLUpdate("BEGIN")` always throws with `XAException.XAER_RMERR`. The base has the same lines.
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): `start()` gives `XAER_RMERR` at the base and at the head for FATAL 57P01, 57P04, and 57P05, for an ERROR with SQLSTATE 08006, and for a second `start()` on the connection the driver has already closed (SQLSTATE 08003). `rollback()`, two-phase `commit()`, and `recover()` give `XAER_RMFAIL` at the head for the same FATAL errors.
  - fact: The commit message says "recover() had the same defect, hardcoding XAER_RMERR". It does not mention `start()`, either as fixed or as left out.
  - fact: JDK Javadoc: `XAResource.start` lists both `XAER_RMERR` and `XAER_RMFAIL`. `XAException` documents `XAER_RMFAIL` as "Resource manager is unavailable." and `XAER_RMERR` as "A resource manager error has occurred in the transaction branch."
  - inference: How a given transaction manager treats the two codes from `start()` differs by product and was not checked.
- Reproducer:

  ```java
  assertTrue(TestUtil.terminateBackend(conn), "the backend did not terminate");
  XAException xae = assertThrows(XAException.class,
      () -> xaRes.start(new CustomXid(4), XAResource.TMNOFLAGS));
  // current: XAER_RMERR (-3); expected: XAER_RMFAIL (-7)
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode);
  ```

- Proposed solution: Select the code in this `catch` as `recover()` does: `XAER_RMFAIL` when `connectionIsGone(ex)` returns `true`, otherwise `XAER_RMERR`.
- Retest: `start(xid, TMNOFLAGS)` gives `XAER_RMFAIL` on a connection whose backend was terminated with 57P01 or 57P05, and on a connection the driver has already closed (SQLSTATE 08003). A `BEGIN` that fails on a live connection still gives `XAER_RMERR`.
- Disposition: extend_scope
- Follow-up: not filed

### F5 minor: The commit message and the changelog do not say that `rollback()` of a branch that was never prepared also changes from `XAER_RMERR` to `XAER_RMFAIL` (intent-scope, change-description)

`CHANGELOG.md:8` · Confidence: high

- Problem: Both texts limit the change to prepared branches. Their reason, a branch still in `pg_prepared_xacts`, does not hold here: the server discards an unprepared branch when the session ends.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:475` sends `ROLLBACK` for the active branch in the same `try` as `ROLLBACK PREPARED` (:494), so both failures reach the changed condition at line 508.
  - fact: CHANGELOG.md:8: "an XA branch whose backend dies between `prepare()` and `commit()`/`rollback()` is now reported as `XAER_RMFAIL` rather than `XAER_RMERR`". Commit subject: "report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch".
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): after `start` and `end` without `prepare`, then FATAL 57P01 or 57P05 and a closed socket, `rollback(xid)` gives -3 (`XAER_RMERR`) at the base and -7 (`XAER_RMFAIL`) at the head. For SQLSTATE 08006 it gives -7 at both, so the new code is consistent with the old one for connection errors.
- Proposed solution: Add to both texts that `rollback()` of a branch not yet prepared reports `XAER_RMFAIL` as well when the backend has terminated the session.
- Retest: The commit message and the changelog entry both name the rollback of an unprepared branch, or `rollback()` of such a branch after 57P01 gives the same code as before the change.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F7 minor: No test covers a class 08 error on a connection that stays open, the case the commit message gives for keeping the `isConnectionError()` check (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701-706` · Confidence: high

- Problem: In every new test the connection is closed, so `conn.isClosed()` alone gives the asserted result. Someone could remove the SQLSTATE check as redundant, which would break the pooler case, and no test would fail. For `recover()`, the case is also new behavior.
- Evidence:
  - fact: Commit message: "The isConnectionError() check is kept and runs first, because a connection pooler can report a class 08 error and leave its own socket open, which conn.isClosed() would miss."
  - fact: All four new tests reach the failure through `terminateBackendAndWait` (pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1396, :1421, :1453, :1481).
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): with an ERROR of SQLSTATE 08006 and the socket left open, `commit(xid, false)` and `rollback(xid)` give -7 (`XAER_RMFAIL`) at both revisions, and `recover(TMSTARTRSCAN)` gives -3 (`XAER_RMERR`) at the base and -7 at the head. With the `isConnectionError` check removed from the head, all three give -3.
- Reproducer:

  ```java
  // the server answers the statement with ERROR 08006 and keeps the socket open
  XAException xae = assertThrows(XAException.class, () -> xaRes.commit(xid, false));
  // head: XAER_RMFAIL (-7); with the isConnectionError() check removed: XAER_RMERR (-3)
  assertEquals(XAException.XAER_RMFAIL, xae.errorCode);
  ```

- Proposed solution: A loopback server can produce the case without PostgreSQL, as `MaliciousBackendTest` in `org.postgresql.core` does. The backend of that test stops before authentication, so this test needs one that also completes the startup and answers a query.
- Retest: A test in which the server reports SQLSTATE 08006 and keeps the socket open asserts `XAER_RMFAIL` for `recover(TMSTARTRSCAN)` and for `commit(xid, false)`, and fails when the `isConnectionError` check is removed.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F8 minor: No test covers `rollback()` of a branch that was ended but never prepared, whose error code also changes when the backend is gone (tests)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-513` · Confidence: high

- Problem: The catch block serves both the prepared and the active branch, and only the prepared one is tested. A later change of the code for the active branch would go unnoticed.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:471-475` sends `ROLLBACK` for the active branch inside the same `try`. The only new rollback test prepares the branch first (`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1394`).
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): after `start` and `end` without `prepare`, then FATAL 57P01 and a closed socket, `rollback(xid)` gives -3 at the base and -7 at the head.
- Reproducer:

  ```java
  @Test
  void rollbackOfAnUnpreparedBranchAfterBackendTerminationMustReportRmfail() throws Exception {
    Xid xid = new CustomXid(1);
    xaRes.start(xid, XAResource.TMNOFLAGS);
    xaRes.end(xid, XAResource.TMSUCCESS);
    assertTrue(TestUtil.terminateBackend(conn), "the backend did not terminate");

    XAException xae = assertThrows(XAException.class, () -> xaRes.rollback(xid));
    // base: XAER_RMERR (-3); head: XAER_RMFAIL (-7)
    assertEquals(XAException.XAER_RMFAIL, xae.errorCode, () -> "rollback() failed with " + xae.getCause());
  }
  ```

- Retest: A test asserts the error code of `rollback(xid)` for a branch that was ended but not prepared, after its backend was terminated.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F9 minor: `committedBranchMustNotBeReportedAsRolledBack` passes for every error code except `XAER_RMERR`, including the rollback codes its name rules out (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460-1461` · Confidence: high

- Problem: A driver that reported `XA_RBROLLBACK` for the committed branch would pass this test, although that code says the branch was rolled back.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460`: `assertNotEquals(XAException.XAER_RMERR, xae.errorCode,`
  - fact: The expected value is known: the commit message says "the correct answer is XAER_RMFAIL", and the next test, for a branch committed by another session, asserts `XAER_RMFAIL` (:1487).
- Suggestion:

  ```java
        assertEquals(XAException.XAER_RMFAIL, xae.errorCode,
            "the branch is committed, but the driver cannot learn that on a dead connection");
  ```

- Retest: The test fails when `commit(xid, false)` on the terminated connection reports `XA_RBROLLBACK` or `XAER_NOTA`.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F10 minor: The comment on `committedBranchMustNotBeReportedAsRolledBack` describes a lost `COMMIT PREPARED` response, but the test reads that response and then commits a second time (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1436-1447` · Confidence: high

- Problem: A maintainer would believe that a connection lost between the server's commit and the driver's read is covered. No test creates that case.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1436-1437`: "the connection can drop after the server has received and committed COMMIT PREPARED, but before the driver reads the response". Line 1447: "The server commits the branch; the client never learns about it."
  - fact: Lines 1448-1450 run `COMMIT PREPARED` through `conn.createStatement()` and return normally. The backend is terminated only at line 1453, and `xaRes.commit(xid, false)` follows at line 1456.
- Suggestion:

  ```java
     * The branch is already committed when {@code commit()} runs on a dead connection. The driver
     * gets no response about the branch and cannot distinguish this case from
     * {@link #commitPreparedAfterBackendTerminationMustReportRmfail}, where nothing was committed,
     * so it must not report a definitive {@code XAER_RMERR}.
     */
    @Test
    void committedBranchMustNotBeReportedAsRolledBack() throws Exception {
      Xid xid = new CustomXid(2);
      int pid = prepareBranchAndValidate(xid, 2);

      // Commit the branch with plain SQL, so the XAResource does not record the commit.
  ```

- Retest: The comments describe the sequence the test runs, or the test drops the connection before the driver reads the response to the commit issued by `xaRes.commit`.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F11 minor: The comment on `prepareBranchAndValidate` promises the gid of the branch, but the method returns only the pid (comments)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1338` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1337-1338`: "returns the pid of the backend that owns the XA connection and the gid of the branch".
  - fact: Line 1340 declares `private int prepareBranchAndValidate(Xid xid, int value)`, and line 1350 is `return pid;`.
- Proposed solution: If the fix of F1 leaves the method with nothing to return, remove the whole clause about the return value instead.
- Suggestion:

  ```java
     * XA connection.
  ```

- Retest: The comment names only what the method returns.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F12 nit: `connectionIsGone` uses a new word for what the code it guards calls a connection failure; name it after that, for example `isConnectionFailure` (vocabulary)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701` · Confidence: medium

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:510` and `:651`: the two branches the method guards log `rollback connection failure (sql error code ...` and `commit connection failure (sql error code ...`.
  - fact: `PSQLState` has `CONNECTION_FAILURE("08006")`, documented as "After a connection has been established, it went bad.", and the helper the method extends is `isConnectionError`.
  - fact: A search of `pgjdbc/src/main/java` at the base finds no use of "gone" for a connection.
- Retest: The method name uses a word that the driver or JDBC already uses for this state, such as connection failure or closed, at the declaration and at every call.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F13 nit: The summary of `connectionIsGone` says the connection can no longer carry SQL, but the method also returns `true` for a pooler connection whose socket is still open (naive-reader)

`pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:693` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:693`: "Reports whether the physical connection can no longer carry XA protocol SQL."
  - fact: Lines 698-699: "The SQLSTATE check stays for a connection pooler that reports a connection error and leaves its own socket open."
- Suggestion:

  ```java
     * Reports whether {@code ex} is a connection error or the physical connection is closed.
  ```

- Retest: The first sentence of the comment holds both for a closed connection and for a connection error reported over a socket that stays open.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F14 nit: The comment on the test for a branch committed by another session opens with "The same problem", which this comment does not define (naive-reader)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1466-1467` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1466`: "The same problem, with the branch already committed by someone else."
- Suggestion:

  ```java
     * Another session has already committed the branch when the backend dies. The driver sees only a
     * dead connection, as in {@link #commitPreparedAfterBackendTerminationMustReportRmfail}, and
  ```

- Retest: The comment states the scenario and the expected code without relying on another test's comment to say what the problem is.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F15 nit: When an error-code assertion in the new tests fails, the report shows two numbers and not the SQL error behind them (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408` · Confidence: high

- Problem: `expected: <-7> but was: <-3>` does not show whether the server sent an unexpected SQLSTATE or the driver misclassified the expected one. The same holds for the assertions at lines 1429, 1460, and 1487.
- Evidence:
  - fact: All four assertions compare `xae.errorCode`, an `int`, and no message includes `xae` or its cause.
  - fact: The caught exception carries the cause: `PGXAException` is created with `ex` at `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:514` and `:655`.
- Proposed solution: Add `xae.getCause()` to the message of each of the four assertions.
- Retest: With another SQL error in place of 57P01, the failure report of each of the four tests contains the text of that SQL error.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F16 nit: `committedBranchMustNotBeReportedAsRolledBack` commits whichever prepared transaction the server lists first, not the one it prepared (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1449` · Confidence: high

- Problem: If the database holds a prepared transaction that the driver did not create, this line can commit that one, and the test then fails for an unrelated reason.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1449` uses `preparedGids(dbConn).get(0)`, and the query at :1300 has no `ORDER BY`. The sibling test uses `gidOf(xid)` (:1478).
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:431-434`: `recover()` leaves out a gid for which `RecoveredXid.stringToXid` returns `null`, so `clearAllPrepared()` never rolls it back.
- Suggestion:

  ```java
        stmt.executeUpdate("COMMIT PREPARED '" + gidOf(xid) + "'");
  ```

- Retest: The test commits the gid of its own `xid`, also when `pg_prepared_xacts` lists another transaction first.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

### F17 nit: The change rewraps an assertion in `commitByDifferentConnection`, a test it does not otherwise touch; restore the line (tests)

`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:641-642` · Confidence: high

- Evidence:
  - fact: The hunk changes only the line break. The matching assertion in `rollbackByDifferentConnection` (`pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:674`) stays on one line.
- Suggestion:

  ```java
        assertEquals(XAException.XAER_RMERR, xae.errorCode, "Commit call on already committed xid " + xid + " expects XAER_RMERR");
  ```

- Retest: The diff has no hunk in `commitByDifferentConnection`.
- Introduced by: 0dec68112f22aefbf446278bc77a4ddb0741e3ea

## Older than this change

### F4 minor, pre-existing: `PGPooledConnection` does not notify its `ConnectionEventListener` when `idle_session_timeout` (57P05) ends the session, although the XA methods now treat that connection as unavailable (architecture)

`pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:250-256` (outside the diff) · Confidence: high

- Problem: `PGXAConnection` inherits this check for application statements. When one of them fails with 57P05 or 57P04, the pool gets no `connectionErrorOccurred` event for a connection the driver has already closed.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:210-224`: the list of fatal states has "57P01", "57P02", and "57P03", but neither 57P05 (`idle_session_timeout`) nor 57P04 (`database_dropped`). `fireConnectionError` returns without an event when `isFatalState(e.getSQLState())` is `false`. The change does not touch this file.
  - fact: Run against a loopback server that sends canned protocol messages (no PostgreSQL server was available): an application statement on an XA connection that fails with FATAL 57P01 fires one `connectionErrorOccurred` event. With 57P05 and with 57P04 it fires none, and `isClosed()` returns `true` in all three cases. The base and the head behave the same.
  - fact: `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:706` decides the same property from `conn.isClosed()`.
- Reproducer:

  ```java
  xaconn.addConnectionEventListener(listener);
  // the server sends FATAL 57P05 and closes the socket, for example after idle_session_timeout
  assertThrows(SQLException.class, () -> conn.createStatement().execute("SELECT 1"));
  // current: 0 connectionErrorOccurred events; expected: 1 (as for 57P01)
  ```

- Proposed solution: `fireConnectionError` should also treat an exception as fatal when the physical connection is closed, as `connectionIsGone` does. Adding 57P05 to the list would still miss 57P04 and any later code that ends the session.
- Retest: On a pooled or XA connection, an application statement that fails with 57P05 and one that fails with 57P04 each fire `connectionErrorOccurred` once the driver has closed the connection. A statement that fails on a live connection, for example with 42704, fires none.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Do the four new XADataSourceTest tests pass at the head and fail at the base against a real PostgreSQL server? No server was available, so none of them ran; a failure at the head would block the merge.
