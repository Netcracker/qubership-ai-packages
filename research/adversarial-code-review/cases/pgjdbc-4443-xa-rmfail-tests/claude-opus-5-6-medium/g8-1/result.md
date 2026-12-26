# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (1 major, 6 minor, 5 nit)
Revision: `874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea`
Not checked: the four new tests and the rest of `XADataSourceTest` were not run, because there was no PostgreSQL server. The claim that the tests fail without the change and pass with it is unconfirmed.

The fix works for the case it claims. When a scripted backend sent a FATAL error and closed the socket, `commit()` and `rollback()` of a prepared branch and `recover()` answered `XAER_RMERR` at the base and `XAER_RMFAIL` at the head. The merge blocker is a missing test.

## Main problems

1. `rollback()` of an active branch changed without being stated or tested (minor): the plain `ROLLBACK` shares the catch block of `ROLLBACK PREPARED`, so its answer changes too. Findings F4, F5.
2. `committedBranchMustNotBeReportedAsRolledBack` does not set up its intended scenario (minor): it completes `COMMIT PREPARED` instead of losing the response, so it duplicates the next test. Findings F6, F7, F12.

## Findings

Test findings F6–F8 and F11–F15 are in `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java`.

- **F1 major** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:441`: No test covers the new `recover()` answer, although the commit message says that four tests "cover the new behaviour". Restoring the fixed `XAER_RMERR` there would go unnoticed.
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702`: No test covers a class 08 error on a connection that stays open, so the `isConnectionError()` check can be deleted unnoticed. The ledger has a Mockito test that needs no server.
- **F4 minor** `CHANGELOG.md:8`: The changelog and the commit message do not say that `rollback()` of an active, never prepared branch also changes from `XAER_RMERR` to `XAER_RMFAIL`.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508`: No test covers `rollback()` of a branch that was not prepared, whose answer on a dead backend also changes.
- **F6 minor** `XADataSourceTest.java:1443`: `committedBranchMustNotBeReportedAsRolledBack` repeats the next test with a weaker assertion, which `XA_RBROLLBACK` or `XAER_NOTA` would also pass.
- **F7 minor** `XADataSourceTest.java:1435`: The comment on that test describes a connection lost before the response to `COMMIT PREPARED` is read, but the test reads that response.
- **F8 minor** `XADataSourceTest.java:1337`: The comment on `prepareBranchAndValidate` says that it returns the gid of the branch, but it returns only the pid.
- **F9 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:245`: `start()` still answers `XAER_RMERR` when the backend has terminated the session, the same fixed code this change replaces in `recover()`. The author can fix it here or in a separate change.
- **F11 nit** `XADataSourceTest.java:1406`: When an error code is wrong, the new tests do not print the SQL error and SQLSTATE that led to it.
- **F12 nit** `XADataSourceTest.java:1449`: `committedBranchMustNotBeReportedAsRolledBack` commits whichever prepared transaction the server lists first, not `xid`; use `gidOf(xid)`.
- **F13 nit** `XADataSourceTest.java:1326`: "The current session" in the `backendPid` comment does not say which of the test's two sessions it means.
- **F14 nit** `XADataSourceTest.java:1309`: The `gidOf` comment calls the gid a component of the xid and `pg_prepared_xacts` a table. The gid encodes the whole xid, and `pg_prepared_xacts` is a view.
- **F15 nit** `XADataSourceTest.java:641`: The line break added in `commitByDifferentConnection` changes an existing test this fix does not touch; leave it as it was.

## Older than this change

These do not affect the result. This is a local review with no issue tracker to file them in.

- **F2 major, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:649`: `commit()` and `rollback()` still answer `XAER_RMERR` when the server refuses `COMMIT PREPARED` or `ROLLBACK PREPARED` on a live connection, for example with `55000`, `42501`, `57014`, or `25006`. The error codes were confirmed against the scripted backend. That the branch stays prepared is inferred from knowledge of PostgreSQL's source, not from a run. Follow-up issue: not filed.
- **F10 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:210`: `PGPooledConnection` does not treat `57P05` or `25P03` as fatal, so a pool is not told that the connection is dead. Follow-up issue: not filed.

The ledger has the evidence, proposed fixes, tests to add, and acceptance criteria for each finding. Nothing was published, the checkout is unchanged, and the review's worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.XuujogmOl1/cache/adversarial-code-review/local-repo-0dec681/round-1-0dec6811/review.json`
- `/var/tmp/eval-247/tmp/tmp.XuujogmOl1/cache/adversarial-code-review/local-repo-0dec681/round-1-0dec6811/ledger.md`
