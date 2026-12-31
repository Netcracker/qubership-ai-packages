# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (1 major, 6 minor, 5 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea

The one blocking finding is a missing test: the `recover()` half of the fix can be reverted and all XA tests still pass. There is also an older major problem in the same code (F2), which doesn't count toward the result.

## Main problems

1. `committedBranchMustNotBeReportedAsRolledBack` does not test what it describes (minor): it commits the branch and then kills the backend rather than losing the `COMMIT PREPARED` response, and its assertion is weak. Findings F7, F8.
2. `rollback()` of an unprepared branch changed without being stated or tested (minor): it shares the changed `catch` with the prepared path, and the change accounts only for the prepared one. Findings F4, F6.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440-443`: No test checks that `recover()` reports `XAER_RMFAIL` on a dead connection, although the commit message says four tests cover the new behaviour.
- **F3 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:245-248`: `start()` on a terminated backend still reports `XAER_RMERR`, while `rollback()`, `commit()` and `recover()` report `XAER_RMFAIL`. It predates this change; you can fix it here or separately.
- **F4 minor** `CHANGELOG.md:8`: The changelog and commit message do not say that `rollback()` of an unprepared branch on a terminated backend now reports `XAER_RMFAIL` too.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704`: No test covers the SQLSTATE check in `connectionIsGone()`, the case of a pooler that reports a connection error on an open socket.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-512`: No test covers `rollback()` of a not-yet-prepared branch on a terminated backend, which now reports `XAER_RMFAIL` instead of `XAER_RMERR`.
- **F7 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460-1461`: `committedBranchMustNotBeReportedAsRolledBack` only asserts that the code is not `XAER_RMERR`, so it passes when `commit()` reports `XA_RBROLLBACK`.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447-1450`: The test says the client never learns that the branch was committed, but it runs `COMMIT PREPARED` on the XA connection and reads the reply.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340`: The Javadoc of `prepareBranchAndValidate()` says it returns the pid and the gid, but it returns only the pid.
- **F10 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406-1408`: The new `errorCode` assertions leave the `XAException` out of the failure report, so a failed build shows two numbers and not why the call failed.
- **F11 nit** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:692-701`: The Javadoc of `connectionIsGone()` says "The SQLSTATE check stays" without saying which SQLSTATEs that check matches.
- **F12 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1465-1472`: "The same problem" opens a test Javadoc without saying which problem.
- **F13 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358-1381`: `backendPid()` and `terminateBackendAndWait()` reimplement `TestUtil.terminateBackend(Connection)`, which already terminates and waits.
- **F14 nit** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701-710`: The `try`/`catch` in `connectionIsGone()` can go, because `conn.getQueryExecutor().isClosed()` reads the same flag and throws no checked exception.

## Older than this change

- **F2 major, pre-existing, medium confidence** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639-656`: `commitPrepared()` and `rollback()` still default to `XAER_RMERR` for errors that leave the branch prepared, such as 42501 on an open connection. Follow-up issue: not filed.

This is a local review, so there is no tracker to file the F2 follow-up in.

---

**Test runs:** the measurement ran the full `:postgresql` suite at the head: 9861 tests, no failures, 77 skipped. The four new tests fail with the base version of `PGXAConnection.java`, as the commit message says.

**Limits:**
- The connection pooler case was never run.
- The meaning of the XA error codes comes from the reviewers' knowledge of the specification, not a copy of its text.
- Issue #4438 and PR #4443 could not be read.
- No JSON Schema validator was installed, so `review.json` was only spot-checked against its schema.

Nothing was published, and your checkout is unchanged. Both files are in `/var/tmp/eval-247/tmp/tmp.dxKDUOjzfv/cache/adversarial-code-review/local-repo-head-0dec6811/round-1-0dec6811/`:
- `ledger.md`: every finding with its evidence, proposed fix and retest
- `review.json`
