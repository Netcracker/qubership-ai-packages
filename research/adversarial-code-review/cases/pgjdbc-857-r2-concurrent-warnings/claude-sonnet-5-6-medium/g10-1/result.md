# Review: fix: Make warnings available as soon as they are received

Result: REQUEST_CHANGES (2 major, 8 minor, 5 nit)
Revision: `9f72201458d1ce0837e9525d947dcea2828b9475`...`e93883c6f074ce24c2646ee875db8bf2ce070718`
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **`ResultSet` warnings are not collected the way `Statement` warnings are** (major): the cursor handler assigns each fetch's own warning chain to a plain field instead of appending to the existing chain. Findings F1, F3, F11.
2. **Clearing warnings during execution is described incompletely or wrongly** (minor): `clearWarnings()` only drops the reference, so a concurrent add can land on the cleared chain. The Javadoc, test comment and commit message each get the consequence wrong or leave part of it out. Findings F4, F5, F6.
3. **The new tests do not clean up after themselves** (minor): executor threads and database functions are left behind. Findings F7, F13.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779`: A warning from a later cursor fetch replaces the `ResultSet`'s warning chain, so unread warnings from earlier fetches are lost. It can also bring back warnings cleared during that fetch.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:497-510`: `testConcurrentWarningReadAndClear` passes without the fix it was added for, so no test guards concurrent reading and clearing of warnings.
- **F3 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778`: `PgResultSet.warnings` is not `volatile`, so another thread may not see a warning while the fetch that received it is still running.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:574-579`: The `clearWarnings()` Javadoc does not say to re-check the old tail on later polls, so a caller who follows it can still miss warnings.
- **F5 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467`: The test comment says the reader must reach the end of the chain before clearing it, but the code clears right after processing the head.
- **F6 minor, medium confidence** commit message of `4fbdf29`: It implies that warnings can no longer reach a cleared chain, but one added during `clearWarnings()` still can.
- **F7 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470`: The new tests leave executor threads running, and after a timeout the warning reader keeps looping for the rest of the test JVM.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:439-447`: `testWarningsAreAvailableAsap` relies on a fixed 1000 ms delay to read warnings while the query is still sleeping.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:451-455`: The new `assertEquals` calls swap actual and expected, and a missing warning fails with a bare `AssertionError`.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16-21`: The helper is a new public class in `org.postgresql.util`, although only `PgStatement` uses it.
- **F11 nit** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2558-2564`: `PgResultSet.addWarning` has no caller after this change.
- **F12 nit, medium confidence** no location: No documentation page says that warnings can be read and cleared from another thread while a statement is executing.
- **F13 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:427-436`: The tests create `notify_then_sleep()` and `notify_loop()` and never drop them.
- **F14 nit** `pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16`: The class is not a wrapper in the JDBC sense; it holds the head and tail of a warning chain.

## Needed to complete the review

- **No PostgreSQL server:** notice timing during a running query and the new tests against a real server are unchecked. A failure there would add a finding.
- **Issue #856:** its text was not available, so I could not check that the change does everything the issue asks.
- **Older behavior:** the clone is shallow and has no tags, so the commit message's claim about releases before REL9.4.1210 is unchecked.

F1 and F2 were confirmed by running code against a stand-in protocol server, not real PostgreSQL. In F1, after three fetches the base returns the warnings from fetches 2 and 3, and the head returns only fetch 3. In F2, the new test passed 300 of 300 runs on both `9f72201` and `7762346`, which lack the fix. No coverage or mutation measurement ran, because no tool for it is available for this Maven build.

Nothing was published. Files are in `/var/tmp/eval-247/tmp/tmp.ri4rnXmEbE/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/`:
- `/var/tmp/eval-247/tmp/tmp.ri4rnXmEbE/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/review.json`
- `/var/tmp/eval-247/tmp/tmp.ri4rnXmEbE/cache/adversarial-code-review/local-repo-e93883c6/round-1-e93883c6/ledger.md` (evidence, reproducers, proposed fixes and the held finding)
