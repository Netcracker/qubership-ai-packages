# Review: Make warnings available as soon as received; support concurrent read/clear

**Result: REQUEST_CHANGES** (2 major, 8 minor, 2 nit)
Revision: `9f72201458d1ce0837e9525d947dcea2828b9475...e93883c6f074ce24c2646ee875db8bf2ce070718`
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **`ResultSet` warnings have no thread-safe shared chain** (major): each cursor fetch writes its own private chain into a plain field instead of appending to the result set's chain. Findings F1 and F3.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775`: `ResultSet.getWarnings()` loses the warnings of earlier cursor fetches and brings back cleared ones, because each `CursorResultHandler` assigns its own chain to `ResultSet.warnings`.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:491`: `testConcurrentWarningReadAndClear` passes without the thread-safety fix it is meant to check.
- **F3 minor** `PgResultSet.java:1778`: `ResultSet.warnings` is written by the fetching thread and read by other threads without `volatile` or a lock, so a warning may not be visible during a long fetch.
- **F4 minor** `PgStatement.java:572`: the `clearWarnings()` Javadoc does not say when to re-check the old chain, so a caller who follows it can still lose warnings.
- **F5 minor** `PGSQLWarningWrapper.java:16`: `PGSQLWarningWrapper` is a new public class in `org.postgresql.util`, although only `PgStatement` uses it.
- **F6 minor** `PGSQLWarningWrapper.java:10`: the class does not document that only one thread may call `addWarning` while others read.
- **F7 minor** `StatementTest.java:462`: the test's Javadoc says the reader must reach the end of the chain before clearing it, but the code clears as soon as it has processed the head.
- **F8 minor, medium confidence** `StatementTest.java:440`: `testWarningsAreAvailableAsap` relies on a fixed 1000 ms delay to decide that the read happens during execution.
- **F9 minor** `StatementTest.java:470`: the new tests do not shut down their executors on every path, and a failing concurrent test leaves its reader thread polling.
- **F11 nit** `StatementTest.java:452`: the new assertions pass the actual value as `expected`.
- **F12 nit** `StatementTest.java:427`: the new tests leave their two SQL functions in the test database.

## What the checks showed

- **F1 is a regression.** With autocommit off and fetch size 1, three rows that each raise a notice leave only `w3` in `rs.getWarnings()`. The base gives `w2, w3`.
- **The test suite doesn't catch it.** All 3744 tests ran with no failures and 5 skipped, but none runs the two changed lines that cause F1 (`PgResultSet.java:1777-1778`).
- **F2:** the concurrent test passed 500 of 500 runs against the code from before the thread-safety fix (`7762346`).
- **Not verified:** GitHub issue #856 was unavailable, and the clone has no history to confirm the claim about REL9.4.1210 behaviour. Neither affects the result.

I published nothing and changed no file in the checkout. The review's worktrees and containers are removed. A running container named `review-e93883c6-tests` (`postgres:14`, created 09:49 UTC) was there before this review's tests reviewer started, so I left it alone; remove it if it is a stale leftover.

Files are in `/var/tmp/eval-247/tmp/tmp.w0wvV4O5BM/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/`:
- `ledger.md`: every finding with its evidence, proposed fix and acceptance check, including the held F10 (squash the follow-up commit)
- `review.json`
