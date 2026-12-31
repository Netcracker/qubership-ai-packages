# Review: fix: Make warnings available as soon as they are received

Result: REQUEST_CHANGES (4 major, 10 minor, 4 nit)
Revision: `9f72201458d1ce0837e9525d947dcea2828b9475...e93883c6f074ce24c2646ee875db8bf2ce070718`
Not checked: the Maven build, checkstyle, and the full test suite were not run. The review compiled the driver directly and ran only `StatementTest` and its own probes, against PostgreSQL 9.1 and 14.
Held until the code is settled: 2 findings (F14 and F15, on commit history and message format; in the ledger)

The `Statement` side holds up: in 100 concurrent read-and-clear runs of 20,000 notices each, no warning was lost or repeated. The two code defects that block the merge are on the `ResultSet` side.

## Main problems

1. The result set does not own its warning chain (major): `PgResultSet` copies each fetch handler's own chain into a plain field, instead of holding one chain that appends, clears, and reads share safely. F1 carries the fix. Findings F1, F2.

## Findings

Files are under `pgjdbc/src/main/java/org/postgresql/`, except `StatementTest.java`, which is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `jdbc/PgResultSet.java:1776`: Each cursor fetch that raises a warning overwrites the `ResultSet`'s warning chain. Unread warnings of earlier fetches are lost, and warnings cleared during the fetch come back. Reproduced against the base.
- **F2 major** `jdbc/PgResultSet.java:1778`: `PgResultSet.warnings` is a plain field, so a thread polling `ResultSet#getWarnings()` during a fetch may never see the warning. Reproduced.
- **F3 major** `StatementTest.java:505`: `testConcurrentWarningReadAndClear` passes without the concurrency fix, because the reader almost never clears warnings while the statement is still executing. It failed in 0 of 300 runs on the unfixed code.
- **F4 major** `jdbc/PgResultSet.java:1775`: No test covers `ResultSet.getWarnings()`, although the first commit claims its warnings are available as soon as they are received.
- **F5 minor** `jdbc/PgStatement.java:576`: The `clearWarnings()` Javadoc leaves out the read order that keeps a concurrent reader from losing warnings.
- **F6 minor, medium confidence** `jdbc/PgStatement.java:535`: The `addWarning()` Javadoc does not say that only one thread at a time may call it, nor that `getWarnings()` does not return a warning placed on the previous chain.
- **F7 minor** commit message of 4fbdf29: It presents warnings added to an unreachable chain as fixed, but `addWarning()` can still add one to a chain that `clearWarnings()` detached.
- **F8 minor** `StatementTest.java:462`: The test's Javadoc says the reader must reach the end of the chain before clearing it, but the reader clears at the head.
- **F9 minor, medium confidence** `util/PGSQLWarningWrapper.java:13`: The class Javadoc speaks of atomic set and clear and does not say that the class is not thread-safe.
- **F10 minor** `util/PGSQLWarningWrapper.java:16`: `PGSQLWarningWrapper` is an internal helper of `org.postgresql.jdbc` but is published as a public class in `org.postgresql.util`.
- **F11 minor** `StatementTest.java:517`: `testConcurrentWarningReadAndClear` never stops its executor, and reports a lost warning only as a bare `TimeoutException`.
- **F12 minor, medium confidence** `StatementTest.java:439`: `testWarningsAreAvailableAsap` relies on a fixed one-second delay to read the warnings while the query is running.
- **F13 minor** `StatementTest.java:452`: The new `assertEquals` calls pass the actual value first, so a failure reports the wrong message as the expected one.
- **F16 nit** `jdbc/PgStatement.java:218`: `StatementResultHandler.getWarning()` now always returns null, against the `ResultHandler#getWarning()` Javadoc.
- **F17 nit** `StatementTest.java:471`: The tests leave the functions `notify_then_sleep` and `notify_loop` in the test database.
- **F18 nit, medium confidence** `util/PGSQLWarningWrapper.java:16`: The name `PGSQLWarningWrapper` suggests a wrapper of one warning, while the class holds a warning chain.

## Older than this change

- **F19 minor, pre-existing** `jdbc/PgResultSet.java:1847`: `ResultSet#next()` keeps the previous row's warnings when the fetch for the new row raises none, so the caller reads the same warning again on a later row. Follow-up issue: not filed; this is a local target with no tracker to file in.

## Needed to complete the review

- Did REL9.4.1210 and earlier really return warnings from `ResultSet#getWarnings()` during a fetch, as the first commit says? The clone holds no history before June 2017. If they did not, early delivery on `ResultSet` is a new behavior, not a restored one.

## Left on this machine

The tests reviewer's cleanup command was denied without a specific reason, so I did not remove these items another way:

- the running container `review-e93883c6-tests` (`docker rm -fv review-e93883c6-tests`)
- the worktrees `tests-wt`, `tests-wt-base`, and `tests-wt-mid` in `axes/` of the review directory (`git worktree remove --force <path>`)
- the scratch directory `axes/run`

Probe files also remain in `verify-run/` and `merge-run/`. The checkout is unchanged at the reviewed head, and nothing was published.

## Files

The ledger has the evidence, reproducers, proposed fixes, and acceptance checks for every finding. Both files are in `/var/tmp/eval-247/tmp/tmp.LD3Ku3my9a/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/`:

- `review.json`
- `ledger.md`
