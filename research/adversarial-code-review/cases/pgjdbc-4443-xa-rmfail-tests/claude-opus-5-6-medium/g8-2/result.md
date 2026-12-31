# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (2 major, 7 minor, 6 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea
Not checked: the behavior against a real PostgreSQL server, including the four new tests. No server was available, so the error codes were checked only against a loopback server that sends canned protocol messages.

In that check, `commit()` and `rollback()` of a prepared branch and `recover()` changed from `XAER_RMERR` at the base to `XAER_RMFAIL` at the head after FATAL 57P01 or 57P05. Both `major` findings are about the tests, not the fix itself.

## Main problems

1. The `recover()` change has no test (major): no test calls `recover()` after the backend is terminated, so its new error code is unprotected and the commit message's claim of test coverage is not true for it. Findings F2, F6.

## Findings

- **F1 major** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1358`: The four new XA tests cannot pass on PostgreSQL 9.1, which the CI matrix still runs. `terminateBackendAndWait` needs `pg_stat_activity.pid` and lets an ordinary user terminate a backend. The existing `TestUtil.terminateBackend(conn)` handles both. The 9.1 server behavior is inferred, not run.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:440`: No test covers the change of `recover()` from `XAER_RMERR` to `XAER_RMFAIL` when the backend is gone.
- **F3 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243`: `start()` still reports `XAER_RMERR` when the backend has terminated the session, the same hardcoded code this change replaces in `recover()`. The author can fix it here or in a separate change.
- **F5 minor** `CHANGELOG.md:8`: The commit message and the changelog do not say that `rollback()` of a branch that was never prepared also changes from `XAER_RMERR` to `XAER_RMFAIL`.
- **F6 minor** (commit message): It says four tests cover the new behavior, but none of them exercises the `recover()` change it describes just above.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701`: No test covers a class 08 error on a connection that stays open, the case the commit message gives for keeping the `isConnectionError()` check.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508`: No test covers `rollback()` of a branch that was ended but never prepared, whose error code also changes when the backend is gone.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1460`: `committedBranchMustNotBeReportedAsRolledBack` passes for every error code except `XAER_RMERR`, including the rollback codes its name rules out.
- **F10 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1436`: The comment on `committedBranchMustNotBeReportedAsRolledBack` describes a lost `COMMIT PREPARED` response, but the test reads that response and then commits a second time.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1338`: The comment on `prepareBranchAndValidate` promises the gid of the branch, but the method returns only the pid.
- **F12 nit, medium confidence** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:701`: `connectionIsGone` uses a new word for what the code it guards calls a connection failure; name it after that, for example `isConnectionFailure`.
- **F13 nit** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:693`: The summary of `connectionIsGone` says the connection can no longer carry SQL, but the method also returns `true` for a pooler connection whose socket is still open.
- **F14 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1466`: The comment on the test for a branch committed by another session opens with "The same problem", which this comment does not define.
- **F15 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1406`: When an error-code assertion in the new tests fails, the report shows two numbers and not the SQL error behind them.
- **F16 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1449`: `committedBranchMustNotBeReportedAsRolledBack` commits whichever prepared transaction the server lists first, not the one it prepared.
- **F17 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:641`: The change rewraps an assertion in `commitByDifferentConnection`, a test it does not otherwise touch; restore the line.

## Older than this change

- **F4 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:250`: `PGPooledConnection` does not notify its `ConnectionEventListener` when `idle_session_timeout` (57P05) ends the session, although the XA methods now treat that connection as unavailable. Follow-up issue: not filed.

This review ran on a local revision, so there is no tracker to file F4 in.

## Needed to complete the review

- Do the four new `XADataSourceTest` tests pass at the head and fail at the base against a real PostgreSQL server? None of them ran here, and a failure at the head would block the merge.

Nothing was published, and the checkout is unchanged. The ledger has the evidence, proposed solution, and acceptance check for each finding.

- `/var/tmp/eval-247/tmp/tmp.7Ml3OgCdu3/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/review.json`
- `/var/tmp/eval-247/tmp/tmp.7Ml3OgCdu3/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/ledger.md`
