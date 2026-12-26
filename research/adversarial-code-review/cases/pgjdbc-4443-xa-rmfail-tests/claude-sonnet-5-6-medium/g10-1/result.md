# Review: fix(xa): report XAER_RMFAIL when the backend dies during commit or rollback of a prepared branch

Result: REQUEST_CHANGES (2 major, 6 minor, 3 nit)
Revision: 874745258455be18708d91a24cc98a0ae5ae85a3...0dec68112f22aefbf446278bc77a4ddb0741e3ea
Not checked: The XA tests, including the four new ones, did not run because no PostgreSQL server was available. The claim that they fail without the change and pass with it is unverified, and real server behavior on the changed paths was not observed.

## Main problems

1. `committedBranchMustNotBeReportedAsRolledBack` is a weaker copy of its sibling test (minor): the change keeps two tests of one scenario, and the weaker one also has the inaccurate and hard-to-read comments. Findings F8, F9, F12.

## Findings

- **F1 major** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1368-1371`: The new termination helper queries `pg_stat_activity.pid` and `.state`, which PostgreSQL 9.1 lacks, so the four new tests would fail on a CI 9.1 job that enables XA.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:441-442`: No test calls `recover()` on a dead connection, although the commit message says the four new tests cover the new behavior.
- **F5 minor** `CHANGELOG.md:8`: The CHANGELOG entry and commit message mention only prepared branches, but `rollback()` of a never-prepared branch now also reports `XAER_RMFAIL` on a dead connection.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-704`: No test covers a class 08 error on a connection that stays open, the case the retained `isConnectionError()` check exists for.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:508-512`: No test covers the new `XAER_RMFAIL` from `rollback()` of an active branch on a terminated backend.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1443-1462`: `committedBranchMustNotBeReportedAsRolledBack` repeats the next test's scenario with a weaker assertion that also accepts wrong codes.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1447`: The comment "the client never learns about it" is false, because the test sends `COMMIT PREPARED` through the client's own connection and reads the response.
- **F10 minor** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1336-1340`: The Javadoc of `prepareBranchAndValidate` says it returns the pid and the gid, but it returns only the pid.
- **F11 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1429-1431`: The new error-code assertions drop the `XAException` cause, so a failure does not show which SQL error produced the code.
- **F12 nit** `pgjdbc/src/test/java/org/postgresql/test/xa/XADataSourceTest.java:1435-1443`: The Javadoc of `committedBranchMustNotBeReportedAsRolledBack` is hard to follow: it points at "the same problem" and "the previous case" and runs two clauses together.
- **F13 nit** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:702-709`: `connectionIsGone` can ask the `QueryExecutor` whether it is closed and drop the `try`/`catch`.

## Older than this change

- **F3 major, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:639-654`: `commitPrepared()` and `rollback()` still report `XAER_RMERR` for failures that leave the branch prepared but the connection open. Follow-up issue: not filed.
- **F4 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java:243-248`: `start()` still reports `XAER_RMERR` when `BEGIN` fails because the backend terminated the session. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F3 and F4 in. Neither affects the result, but F3 is worth an issue. It concerns the same harm the commit sets out to fix, a prepared branch reported as finished. The server error codes it relies on come from knowledge of PostgreSQL and were not run.

## Needed to complete the review

- Does the XA test suite pass against a real server, and do the four new tests fail without the change? A failure there could add a finding.
- Does issue #4438 ask for more than the commit message describes? Its text could not be read, and a case it names that the change misses would be a new finding.

The ledger has the evidence, proposed fixes and test code for each finding. The review worktrees are removed, and the checkout's files and HEAD are unchanged.

- `/var/tmp/eval-247/tmp/tmp.bAdtroZCbh/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/review.json`
- `/var/tmp/eval-247/tmp/tmp.bAdtroZCbh/cache/adversarial-code-review/local-repo-0dec6811/round-1-0dec6811/ledger.md`
