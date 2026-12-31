# Review: fix: Make warnings available as soon as they are received.

Result: REQUEST_CHANGES (4 major, 11 minor, 4 nit)
Revision: 9f72201458d1ce0837e9525d947dcea2828b9475...e93883c6f074ce24c2646ee875db8bf2ce070718
Not checked: The claim that the change returns to the behavior before 9.4.1210 was not checked against that release, because the clone has neither its history nor its tags. The review compared the change with its base revision and with the JDBC Javadoc.
Held until the code is settled: 2 findings (in the ledger)

## Main problems

1. The result set does not own its warning chain (major). `CursorResultHandler` builds a chain of its own and copies its head into a plain `PgResultSet` field. `PgStatement` instead appends each warning to one chain in a `volatile` wrapper. The fix described in F1 covers all three. Findings F1, F2, F14.

## Findings

Paths are shortened to file names: `PgResultSet.java` and `PgStatement.java` are in `pgjdbc/src/main/java/org/postgresql/jdbc/`, `PGSQLWarningWrapper.java` is in `pgjdbc/src/main/java/org/postgresql/util/`, and `StatementTest.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `PgResultSet.java:1775`: A warning received during a cursor fetch replaces the `ResultSet` warning chain, so unread warnings are lost and cleared ones come back.
- **F2 major** `PgResultSet.java:1775`: `PgResultSet.warnings` is a plain field, so a thread that polls `ResultSet#getWarnings()` during a fetch may never see the warning.
- **F3 major** `StatementTest.java:484`: `testConcurrentWarningReadAndClear` passes on the code whose race it is meant to catch.
- **F4 major** `PgResultSet.java:1775`: No test covers `ResultSet#getWarnings()`, which the first commit claims to change.
- **F5 minor** `PgStatement.java:541`: A warning added while `clearWarnings()` runs can still land on a chain that `getWarnings()` no longer returns, which the second commit says it fixes.
- **F6 minor** `PgStatement.java:576`: The Javadoc of `clearWarnings()` omits that a reader must call `getWarnings()` before it checks the old tail; in the other order a warning is lost.
- **F7 minor** `PGSQLWarningWrapper.java:14`: The Javadoc of the new public class `PGSQLWarningWrapper` does not say that `addWarning` supports only one writer at a time.
- **F8 minor** `StatementTest.java:440`: `testWarningsAreAvailableAsap` depends on a fixed one-second delay and never checks that the query is still running.
- **F9 minor** `StatementTest.java:517`: Two failures of the new tests report nothing about what went wrong.
- **F10 minor** `StatementTest.java:470`: The new tests leave two functions in the database and, after a failure, a polling thread in the JVM.
- **F11 minor** `StatementTest.java:462`: The Javadoc of `testConcurrentWarningReadAndClear` says the reader must reach the end of the chain before it clears the chain, but the test clears it at the first warning.
- **F12 minor** `StatementTest.java:492`: No comment says that `getWarnings()` must be read before `lastProcessed.getNextWarning()`.
- **F13 minor** `StatementTest.java:452`: The new `assertEquals` calls pass the actual value as the expected one.
- **F14 minor** `PgResultSet.java:2558`: `PgResultSet.addWarning` has no callers after this change.
- **F17 nit** `PgStatement.java:217`: `StatementResultHandler.getWarning()` now always returns `null`, against the `ResultHandler` contract.
- **F18 nit** `PGSQLWarningWrapper.java:16`: `PGSQLWarningWrapper` uses a prefix no other class has, next to `PSQLWarning`, `PSQLException`, and `PSQLState`.
- **F19 nit** `StatementTest.java:499`: Two commented-out `System.out.println` calls are left in the test.

## Older than this change

- **F15 minor, pre-existing** `PgStatement.java:579`: `PgStatement.clearWarnings()` does not throw on a closed statement. Follow-up issue: not filed.
- **F21 minor, pre-existing** `PgResultSet.java:1847`: `ResultSet.next()` does not clear the warning chain, so a row keeps the warnings of an earlier row unless its own fetch raises a notice. Follow-up issue: not filed.

This review targets a local clone, so there is no tracker in which to file follow-up issues for F15 and F21.

The problem, evidence, and proposed fix for each finding are in the ledger. Nothing was published, and the checkout is unchanged.

- `/var/tmp/eval-247/tmp/tmp.UC8O2XWvvW/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/review.json`
- `/var/tmp/eval-247/tmp/tmp.UC8O2XWvvW/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/ledger.md`
