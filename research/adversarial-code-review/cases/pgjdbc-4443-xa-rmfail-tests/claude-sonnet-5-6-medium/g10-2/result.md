# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (1 major, 8 minor, 3 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea
Not checked: No PostgreSQL server was available, so no XA test ran, the four new ones included. Behavior against a real server, and the claim that those tests fail without the fix and pass with it, are unverified.

The fix itself held up: against a stub backend that sends a FATAL `57P01` or `57P05` and closes the socket, `commit`, `rollback` and `recover` returned `XAER_RMFAIL`. The blocking problem is in the new tests.

## Main problems

1. The `recover()` change has no test (minor): nothing guards it, and the commit message's coverage claim overstates the tests. Findings F3, F7.

## Findings

`XADataSourceTest.java` is `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java`, and `PGXAConnection.java` is `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java`.

- **F1 major** `XADataSourceTest.java:1358`: the new termination tests query `pg_stat_activity.pid` and `state`, which PostgreSQL 9.1, a version in the CI matrix, does not have; use `TestUtil.terminateBackend`.
- **F3 minor** `PGXAConnection.java:440`: no test covers the new `XAER_RMFAIL` answer of `recover()` when the connection is gone.
- **F4 minor** `PGXAConnection.java:701`: no test covers a class 08 error on a connection that still reports itself open, the case the SQLSTATE check is kept for.
- **F6 minor** `CHANGELOG.md:8`: the entry and commit message speak of prepared branches, but `rollback()` of an unprepared branch on a terminated backend now reports `XAER_RMFAIL` too.
- **F7 minor** commit message: it says the added tests cover the new behaviour, but none of them calls `recover()`.
- **F8 minor** `XADataSourceTest.java:1336`: the `prepareBranchAndValidate` Javadoc says it returns the backend pid and the branch gid, but it returns only the pid.
- **F9 minor** `XADataSourceTest.java:1447`: the comment says the client never learns about the commit, but the test sends `COMMIT PREPARED` on the XA connection itself and receives the reply.
- **F10 minor** `XADataSourceTest.java:1442`: `committedBranchMustNotBeReportedAsRolledBack` repeats `commitPreparedAfterBackendTerminationOfACommittedBranchMustReportRmfail` with a weaker assertion.
- **F11 minor** `XADataSourceTest.java:1406`: the `errorCode` assertions drop the `XAException` and its `SQLException` cause from the failure report.
- **F12 nit** `PGXAConnection.java:698`: the `connectionIsGone` Javadoc's "leaves its own socket open" does not say which socket stays open.
- **F13 nit, medium confidence** `XADataSourceTest.java:1435`: the comments above the new tests describe the defect by pointing at sibling tests instead of saying what each test sets up.
- **F14 nit** `XADataSourceTest.java:1309`: the `gidOf` Javadoc calls the result a "component" of the gid, but it is the whole gid.

## Older than this change

- **F2 major, medium confidence, pre-existing** `PGXAConnection.java:639`: a prepared branch still gets `XAER_RMERR` when `COMMIT PREPARED` or `ROLLBACK PREPARED` fails on a live connection, although the branch remains prepared. Follow-up issue: not filed.
- **F5 minor, pre-existing** `PGXAConnection.java:243`: `start()` still reports `XAER_RMERR` when the backend has terminated the connection. Follow-up issue: not filed.

Neither affects the result, but F2 deserves attention. It has the same consequence this change sets out to fix: the transaction manager is told the branch is finished while it still holds its locks. It comes from reading the code, not from a run against a server. This is a local review, so there is no tracker to file these in.

Nothing was published, and the checkout is unchanged. The review worktrees are removed. No JSON Schema validator was installed, so `review.json` was not formally validated; the ledger rendered from it without errors.

Files:
- `/var/tmp/eval-247/tmp/tmp.ltbej46aXw/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/review.json`
- `/var/tmp/eval-247/tmp/tmp.ltbej46aXw/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/ledger.md` (evidence, proposed fixes and acceptance checks for each finding)
