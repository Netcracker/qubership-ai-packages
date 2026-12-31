# Review: Make statement and result set warnings available as soon as they are received

Result: REQUEST_CHANGES (2 major, 7 minor, 2 nit)
Revision: 9f72201458d1ce0837e9525d947dcea2828b9475...e93883c6f074ce24c2646ee875db8bf2ce070718
Not checked: Nothing was run against a PostgreSQL server: the two new tests and the rest of `StatementTest` did not run, so notice timing and cursor fetches against a real backend are unverified.
Not checked: The text of issue #856 and the REL9.4.1210 release were not available, so the claim that the old behavior is restored was compared only with the base commit.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **`ResultSet` warnings did not get the streaming, thread-safe chain that `Statement` got** (major). Each cursor fetch builds its own chain and overwrites the `ResultSet`'s non-volatile field with it. Findings F1, F3.

   This is a regression. In a run with a stand-in server and fetch size 1, the third row showed `[fetch 2] [fetch 3]` at the base and only `[fetch 3]` at the head.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775`: Each cursor fetch that raises a warning replaces the `ResultSet`'s warning chain, so warnings from earlier fetches are lost and cleared warnings come back.
- **F2 major, medium confidence** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:466`: `testConcurrentWarningReadAndClear` passes without the concurrent read/clear fix it is meant to test (seen with a stand-in server, not PostgreSQL).
- **F3 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778`: `PgResultSet.warnings` is not `volatile`, so a thread polling `getWarnings()` during a fetch may not see the new warnings.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:572`: The `clearWarnings()` Javadoc does not let a reader work out how to recover warnings that race with the clear.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:535`: Neither `addWarning()` nor the new public `PGSQLWarningWrapper` says that only one thread at a time may add warnings.
- **F6 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462`: The test Javadoc says the reader must reach the end of the warning chain before clearing, but the code clears right after processing the head.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16`: `PGSQLWarningWrapper` adds a public class to `org.postgresql.util` for a helper that only `PgStatement` uses.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470`: The new tests can leave a polling reader thread behind, and they leave executors running and two server functions in the database.
- **F10 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:440`: `testWarningsAreAvailableAsap` relies on a fixed 1 s delay landing inside a 2 s server sleep.
- **F11 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:451`: The new warning assertions swap expected and actual, and the null check has no message.

Nothing was published, and the checkout is unchanged at the reviewed head. The temporary worktrees are removed. Coverage and mutation measurement was skipped because the build has no tool for it.

Files are in `/var/tmp/eval-247/tmp/tmp.BWjwYKkrmo/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/`:
- `/var/tmp/eval-247/tmp/tmp.BWjwYKkrmo/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/review.json`
- `/var/tmp/eval-247/tmp/tmp.BWjwYKkrmo/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/ledger.md` has the proposed fixes, the acceptance checks and the held finding.
