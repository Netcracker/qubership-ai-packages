# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (2 major, 6 minor, 4 nit)
Revision: `874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea`

The core fix works on PostgreSQL 17. `commit()` and `rollback()` of a prepared branch, and `recover()`, answer `XAER_RMFAIL` after `pg_terminate_backend` and after `idle_session_timeout`. The full `:postgresql:test` suite passes there, and the four new tests fail without the change, as the commit message says. Both major findings are about the tests.

## Findings

Test locations are in `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java`, and driver locations are in `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java`.

- **F1 major** `XADataSourceTest.java:1358`: All four new tests fail on PostgreSQL 9.1, which the CI matrix includes, because the test user may not terminate another backend there. With `TestUtil.terminateBackend` instead, the class passes on both 9.1 and 17.
- **F2 major** `PGXAConnection.java:440`: No test covers the new `XAER_RMFAIL` answer of `recover()`, although the commit message says that four tests cover the new behaviour.
- **F3 minor, medium confidence** `PGXAConnection.java:702`: Class 08 errors such as `08P01` and `08000` on a socket that stays open are still reported as `XAER_RMERR`, although the commit message says the SQLSTATE check covers this case. This was reproduced through a test proxy, not a real pooler.
- **F4 minor, pre-existing** `PGXAConnection.java:243`, outside the diff: `start()` still reports `XAER_RMERR` when the backend is gone, while `recover()`, `commit()`, and `rollback()` now report `XAER_RMFAIL`. The author can fix it here or in a separate issue.
- **F6 minor** `CHANGELOG.md:8`: The changelog and the commit message limit the change to prepared branches, but `rollback()` of a branch that was never prepared also changes from `XAER_RMERR` to `XAER_RMFAIL`.
- **F7 minor** `PGXAConnection.java:505`: No test covers `rollback()` of a never-prepared branch after the backend has died, although its error code changes too.
- **F8 minor** `PGXAConnection.java:701`: No test covers a class 08 error on a connection that is still open, the only reason `connectionIsGone()` keeps the SQLSTATE check.
- **F9 minor** `XADataSourceTest.java:1443`: `committedBranchMustNotBeReportedAsRolledBack` repeats the test after it with a weaker assertion, and passes when the driver reports the committed branch as rolled back.
- **F10 minor** `XADataSourceTest.java:1336`: The Javadoc of `prepareBranchAndValidate()` says it returns the gid of the branch as well, but it returns only the pid.
- **F11 nit** `XADataSourceTest.java:1406`: When one of the new error-code assertions fails, the report does not show the exception that carried the code.
- **F12 nit** `XADataSourceTest.java:1412`: The Javadocs of the commit tests open with "The same defect" and "The same problem" without saying what the defect is.
- **F13 nit** `XADataSourceTest.java:1308`: The Javadoc of `gidOf` calls the whole PostgreSQL gid a component of the `Xid`.
- **F14 nit** `XADataSourceTest.java:641`: The change rewraps an assertion in the unrelated test `commitByDifferentConnection`; restore the original line.

## Older than this change

- **F5 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/PGPooledConnection.java:210`: A session ended by `idle_session_timeout` (`57P05`) fires no `connectionErrorOccurred` event, because `PGPooledConnection` keeps its own list of fatal SQLSTATEs. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker to file F5 in.

## Needed to complete the review

None of these blocks the result.

- **What does issue #4438 ask for?** Its text was not available, so the change was compared only with the commit message. The issue may ask for more, such as `start()` (F4) or the pool event (F5).
- **Which connection poolers, if any, report a FATAL or class 08 error and keep their own socket open?** The answer decides how much F3 matters in practice.
- **How does a transaction manager react to the code `start()` returns?** None was run, so the practical effect of F4 is unverified.

Nothing was published, and no file of the checkout was changed. The review's worktrees and containers are removed. The Docker image `postgres:9.1`, pulled to check F1, is still on this machine.

The evidence, reproducers, proposed fixes, and acceptance checks for each finding are in the ledger:

- `/var/tmp/eval-247/tmp/tmp.X0Iit2SXVy/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/review.json`
- `/var/tmp/eval-247/tmp/tmp.X0Iit2SXVy/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/ledger.md`
