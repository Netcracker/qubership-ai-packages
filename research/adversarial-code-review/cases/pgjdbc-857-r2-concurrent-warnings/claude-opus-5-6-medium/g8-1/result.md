# Review: fix: Make warnings available as soon as they are received

Result: REQUEST_CHANGES (3 major, 13 minor, 3 nit)
Revision: `9f72201458d1ce0837e9525d947dcea2828b9475...e93883c6f074ce24c2646ee875db8bf2ce070718`
Held until the code is settled: 2 findings, F15 and F16 (in the ledger)

The runs behind these findings used compiled base and head classes with a stub executor or stub server. The project's own test suite did not run, because there is no PostgreSQL server or `mvn` here.

## Main problems

1. **The result set does not own its warning chain as the statement does (major).** The change gave `PgStatement` a volatile chain that each warning is appended to. `PgResultSet` still copies each fetch handler's private chain into a plain field. The fix in F1 is one volatile chain that only `PgResultSet.addWarning` appends to. Findings F1, F2.

## Findings

Paths are shortened: `PgResultSet.java` and `PgStatement.java` are in `pgjdbc/src/main/java/org/postgresql/jdbc/`, `PGSQLWarningWrapper.java` is in `pgjdbc/src/main/java/org/postgresql/util/`, and `StatementTest.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `PgResultSet.java:1775`: `CursorResultHandler.handleWarning` replaces the `ResultSet`'s warning chain instead of appending to it, so a fetch that raises a warning drops the warnings of earlier fetches.
- **F2 major** `PgResultSet.java:1778`: `PgResultSet.warnings` is a plain field, so a thread polling `ResultSet#getWarnings()` during a fetch may never see the warning the change publishes early.
- **F3 major** `StatementTest.java:501`: `testConcurrentWarningReadAndClear` passes on the code before the fix, so it does not guard against the `NullPointerException` it was added with.
- **F4 minor** `PgResultSet.java:1775`: No test reads `ResultSet#getWarnings()`, although the first commit claims early availability for it and rewrites its handler.
- **F5 minor** `PgStatement.java:541`: The message of commit `4fbdf29` says warnings no longer land on an unreachable chain after a concurrent clear, but they still can.
- **F6 minor** `PgStatement.java:572`: The `clearWarnings()` Javadoc leaves out the read order that keeps a concurrent reader from missing warnings.
- **F7 minor** `PgStatement.java:532`: The `addWarning()` Javadoc describes the wrapper and never says that `getWarnings()` can miss the added warning.
- **F8 minor** `PGSQLWarningWrapper.java:13`: The Javadoc promises atomic set and clear, but not that only one thread at a time may call `addWarning()`.
- **F9 minor** `PGSQLWarningWrapper.java:16`: `PGSQLWarningWrapper` adds a public class to `org.postgresql.util` for a detail that only `PgStatement` uses.
- **F10 minor** `StatementTest.java:458`: The test's Javadoc says the reader reaches the end of the chain before clearing, but the reader clears after the first warning.
- **F11 minor** `StatementTest.java:517`: `testConcurrentWarningReadAndClear` never shuts down its executor, and after a failure its reader keeps polling while later tests run.
- **F12 minor** `StatementTest.java:518`: The main failure of each new test prints no message: a bare `AssertionError` in one, a bare `TimeoutException` in the other.
- **F13 minor** `StatementTest.java:452`: The message assertions pass the actual value as the expected one, so a failure reports the wrong message as the expectation.
- **F14 minor** `StatementTest.java:440`: `testWarningsAreAvailableAsap` relies on a one-second delay, and passes on the old behavior if the reader runs after the query has finished.
- **F17 nit** `PGSQLWarningWrapper.java:16`: The class uses a prefix no other class in the driver has; rename it to `PSQLWarningWrapper`, after `PSQLWarning` beside it.
- **F18 nit** `StatementTest.java:507`: `Thread.onSpinWait()` does not avoid high CPU usage, so it is no alternative to the sleep.
- **F19 nit** `PgStatement.java:217`: `StatementResultHandler.getWarning()` now always returns null, although `ResultHandler` promises the first encountered warning.

## Older than this change

- **F20 major, pre-existing** `PgResultSet.java:1382`: `updateRow()`, `insertRow()`, `deleteRow()` and `refreshRow()` drop the warnings their SQL raises: neither the result set, its statement, nor the connection returns them. Follow-up issue: not filed.

F20 does not affect the result. This is a local review with no tracker to file an issue in, so F20 is recorded only here and in the ledger.

## Needed to complete the review

- **Real server:** the two new tests and the rest of the suite have not run against PostgreSQL. A failure or flaky timing there would add a finding.
- **REL9.4.1210:** this clone has no release tags, so I could not check the first commit's claim that the change returns to that behavior. A difference would make the claim a finding.
- **Issue #856:** its text was not available. It decides whether the reporter needs `ResultSet#getWarnings()` during a fetch or only `Statement#getWarnings()`.
- **Merge method:** `CONTRIBUTING.md` names none. Whether the branch's commits survive the merge decides whether the findings about the commit history apply.

Your checkout is unchanged, and the worktrees created for the review are removed. The ledger has the evidence, proposed solution and acceptance check for each finding.

Files are in `/var/tmp/eval-247/tmp/tmp.4rqS3TLi3o/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/`:
- `review.json`
- `ledger.md`
