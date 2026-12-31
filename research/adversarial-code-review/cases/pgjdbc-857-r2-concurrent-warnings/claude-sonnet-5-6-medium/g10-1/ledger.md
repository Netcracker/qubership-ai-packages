# Review ledger: fix: Make warnings available as soon as they are received

/var/tmp/eval-247/tmp/tmp.ri4rnXmEbE/repo · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (2 major, 8 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; no coverage or mutation tool, so no report names the changed lines no test checks; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium); skipped: security (no trust boundary, input handling, secret, or dependency change), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision records changed), measurements (no coverage or mutation tool can run: Maven build with no JaCoCo or PIT plugin, Maven not installed); failed: none

## Class C1: ResultSet warnings are not collected the way Statement warnings are

Root cause: CursorResultHandler now assigns its own per-fetch chain to a plain field instead of adding each warning to the ResultSet's chain as the Statement path does.

### F1 major: A warning from a later cursor fetch replaces the ResultSet's warning chain, so unread warnings from earlier fetches are lost (correctness,concurrency-lifecycle,change-reach,compatibility,tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: This happens with a fetch size set, where each fetch gets its own handler. The same assignment also brings back warnings that clearWarnings() removed during a fetch: that fetch's next warning re-installs the handler's whole chain.
- Evidence:
  - fact: PgResultSet.java:1777-1778: `super.handleWarning(warning); PgResultSet.this.warnings = this.getWarning();`. `getWarning()` is the first warning of this handler only, and PgResultSet.java:801 and :1848 pass `new CursorResultHandler()` to every fetch.
  - fact: At 9f72201, handleCompletion() called `PgResultSet.this.addWarning(warning)`, which appends to an existing chain with setNextWarning.
  - fact: Run against a protocol stub server (no PostgreSQL server was available) that sends one notice per Execute, cursor query with fetch size 1: after the third row rs.getWarnings() is [fetch 2; fetch 3] at 9f72201 and [fetch 3] at 7762346 and e93883c.
  - fact: JDBC ResultSet.getWarnings: "Subsequent warnings on this ResultSet object will be chained to the SQLWarning object that this method returns." It also says "The warning chain is automatically cleared each time a new row is read", which the driver did not do before this change and does not do now: an earlier chain is dropped only when a later fetch happens to raise a warning. ResultSet.clearWarnings: "getWarnings returns null until a new warning is reported".
  - fact: Both new tests read only the statement's warnings, so no test covers this path.
- Reproducer:

  ```java
  // f(i) does RAISE NOTICE 'row %', i and returns i
  con.setAutoCommit(false);
  Statement st = con.createStatement();
  st.setFetchSize(2);
  ResultSet rs = st.executeQuery("SELECT f(i) FROM generate_series(1,6) i");
  while (rs.next()) { }
  for (SQLWarning w = rs.getWarnings(); w != null; w = w.getNextWarning()) {
    System.out.println(w.getMessage());
  }
  // rows 1 and 2 arrive with execute and go to the Statement
  // expected on the ResultSet: row 3, row 4, row 5, row 6
  // current: row 5, row 6
  ```

- Proposed solution: Add each warning, as it arrives, to whatever chain the ResultSet holds at that moment, so that earlier fetches' warnings stay and cleared ones stay cleared. Read the field once into a local, since clearWarnings() can run concurrently (addWarning() as written reads it twice), and keep a tail reference as the statement path does, because calling addWarning() for every notice walks the whole chain each time. Add a test that reads the ResultSet's warnings across at least two fetches that each raise a notice.
- Retest: With a fetch size set and notices raised in two and in three later fetches, ResultSet.getWarnings() returns all of them in order; after clearWarnings() between two warnings of one fetch, only the later one is returned.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F3 minor: PgResultSet.warnings is not volatile, so another thread is not guaranteed to see a warning while the fetch that received it is still running (concurrency-lifecycle,least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` · Confidence: medium

- Problem: The change publishes fetch warnings mid-execution, but without a happens-before edge a polling thread may keep reading null or an old chain.
- Evidence:
  - fact: PgResultSet.java:108 declares `protected SQLWarning warnings = null;`, and getWarnings() and clearWarnings() take no lock. PgStatement.java:102 is `protected volatile PGSQLWarningWrapper warnings`.
  - fact: Commit 7762346 says warnings were available through ResultSet#getWarnings() as soon as received, and that it returns to that behavior.
  - inference: The fetching thread holds no monitor that getWarnings() enters, so nothing orders the write before the read until the reader synchronizes with that thread by other means.
- Proposed solution: Declare the field volatile, together with the F1 change to how the handler writes it. If F1 is deferred, this still applies on its own.
- Retest: The field written by the fetch handler and read by ResultSet.getWarnings() is volatile, or guarded by a lock that both sides take.

### F11 nit: `PgResultSet.addWarning` has no caller after this change (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2558-2564` (outside the diff) · Confidence: high

- Evidence:
  - fact: Its only caller was the removed `CursorResultHandler.handleCompletion` (base `PgResultSet.java:1778`); a search of `pgjdbc/src` finds no other call on a `PgResultSet`.
  - fact: The `PgResultSet` constructor is package-private, so no subclass outside `org.postgresql.jdbc` can call it.
- Proposed solution: F1 decides how the handler appends warnings: have it use this method (or a replacement), or remove the method. If F1 is deferred, remove it.
- Retest: `PgResultSet` has no uncalled warning-append method.

## Findings without a class

### F2 major: testConcurrentWarningReadAndClear passes without the fix it was added for, so no test guards concurrent read and clear of warnings (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:497-510` · Confidence: high

- Problem: Commit 4fbdf29 claims to fix a NullPointerException and warnings added to an unreachable chain when clearWarnings() runs during execution. A return of either defect would leave the build green.
- Evidence:
  - fact: With the head's test file over the production code of 9f72201 and of 7762346 (warnings published early, race not yet fixed), the test passed 300 of 300 runs each. The server was a protocol stub that sends the 1000 notices of notify_loop() back to back, since no PostgreSQL server was available.
  - inference: At 9f72201 warnings reach the statement only in handleCompletion(), after the last one has arrived, so no add can overlap a clear there.
  - inference: The race at 7762346 needs clearWarnings() to fall inside addWarning(), between the null check and the writes to the two fields, a window the test does nothing to force or widen.
- Reproducer:

  ```java
  // one thread:   for (...) stmt.addWarning(new SQLWarning("w"));
  // other thread: while (adding) stmt.clearWarnings();
  // expected: no exception, and a warning added after the last clear is returned by getWarnings()
  // current test: passes with and without the fix in 4fbdf29
  ```

- Proposed solution: Make the interleaving deterministic, or repeat it until it fails on the old code, for example by driving PgStatement.addWarning() and clearWarnings() from two threads many times.
- Retest: A test of concurrent add and clear fails, in a recorded share of runs, with PgStatement.addWarning()/clearWarnings() as at 7762346, and passes in as many runs with the fix.

### F8 minor: testWarningsAreAvailableAsap relies on a fixed 1000 ms delay to read warnings while the query is still sleeping (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:439-447` · Confidence: high

- Problem: On a loaded CI host where the two notices have not arrived 1000 ms after scheduling, getWarnings() returns null or a partial chain and the test fails with correct code. The pg_sleep(2) also makes every run take over 2 s.
- Evidence:
  - fact: StatementTest.java:440-447 schedules getWarnings() with `1000, TimeUnit.MILLISECONDS` before preparedStatement.execute(); the function ends with pg_sleep(2).
- Proposed solution: Poll getWarnings() from the second thread, with a bounded timeout, until both notices are there, and keep the query running by a condition the test controls instead of by elapsed time, for example an advisory lock that the function waits on and the test releases in a finally block once it has seen the warnings.
- Retest: The test has no fixed delay that decides its outcome, and still fails on 9f72201.

### F9 minor: The new assertions pass actual and expected to assertEquals in swapped order, and a missing warning fails with a bare AssertionError (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:451-455` · Confidence: high

- Problem: A failure prints the wrong value as the expected one.
- Evidence:
  - fact: StatementTest.java:452-455 and 513 pass the actual value first: `warning.getMessage(), "Test 1"` and `lastProcessed.getMessage(), "Warning " + iterations`.
  - fact: Line 451 is `assertNotNull(warning);`, with no message.
- Proposed solution: Put the expected value first at lines 453, 455 and 513, and give the assertNotNull a message such as "no warning was available while the statement was still executing".
- Retest: Each assertEquals in the new tests passes the expected value first, and the null-warning failure says what was missing.

### F10 minor: The warning-chain helper is added as a new public class in `org.postgresql.util`, although only `PgStatement` uses it (architecture)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16-21` · Confidence: high

- Problem: Once released, applications can depend on the class and its three public methods, so later changes to the driver's internal warning storage become API changes.
- Evidence:
  - fact: `PGSQLWarningWrapper.java:16`: `public class PGSQLWarningWrapper`, with a public constructor, `addWarning`, and `getFirstWarning`.
  - fact: A search of `pgjdbc/src/main/java` finds one user, `PgStatement`.
- Proposed solution: Keep the helper internal to the `jdbc` package, for example a package-private class there, where `PgStatement` (and `PgResultSet`, if it adopts it) can reach it.
- Retest: The helper is not visible outside the package of its users.

### F12 nit: No documentation page tells users that warnings can be read, and cleared, from another thread while a statement is still executing (docs-pages)

no line · Confidence: medium

- Problem: Applications program against java.sql.Statement, so they are unlikely to read the only account, the Javadoc of an implementation class and a test.
- Evidence:
  - fact: A search for `warn` in `docs/documentation/head/*.md` finds nothing.
  - fact: The commit message of 7762346 gives the use: 'useful for long running queries, where it can be beneficial to know about a warning before the query completes'.
  - fact: The concurrency caveat appears at `PgStatement.java:572-578`.
- Proposed solution: Add a short section to `docs/documentation/head/query.md` (or `statement.md`): warnings are visible while the statement runs, and what `clearWarnings()` during execution can miss.
- Retest: A page under `docs/documentation/head` states that warnings are readable during execution and states the caveat for concurrent clearing.

### F14 nit: `PGSQLWarningWrapper` is not a wrapper in the JDBC sense: it holds the head and tail of a warning chain (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Problem: In JDBC, `Wrapper` names `java.sql.Wrapper` (`unwrap`, `isWrapperFor`), and the driver's warning class is `PSQLWarning`, not `PGSQL...`.
- Evidence:
  - fact: `PGSQLWarningWrapper.java:18-19` holds `firstWarning` and `lastWarning`; the class does not implement `java.sql.Wrapper`.
- Proposed solution: Name it for what it holds, using the JDBC term 'warning chain', for example `SQLWarningChain`.
- Retest: The class name says it is a warning chain.

## Class C2: The contract for clearing warnings during execution is described incompletely or wrongly

Root cause: clearWarnings() only drops the reference, so a concurrent add can land on the cleared chain, and the Javadoc, test comment and commit message each describe the consequence inaccurately.

### F4 minor: The clearWarnings() Javadoc leaves out that the old tail must be re-checked on later polls, so a caller who follows it can still miss warnings (comments,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:574-579` · Confidence: high

- Problem: The driver can append to the cleared chain after the caller has checked its tail once. The caller has to read the current head first and only then the tail's getNextWarning(), on every later poll. The text also has `#clearWarnings()` outside a link and "is holds".
- Evidence:
  - fact: PgStatement.java:576-577: "Therefore you should hold a reference to the tail of the previous warning chain and verify if its {@link SQLWarning#getNextWarning()} value is holds any new value."
  - fact: StatementTest.java:492-496 calls statement.getWarnings() before lastProcessed.getNextWarning(); commit e93883c changed to this order because the reverse missed warnings.
  - inference: addWarning() may have read the old wrapper before the clear and append to the old tail after the caller has checked it, so one check does not settle it.
- Suggestion:

  ```java
     * Clearing warnings while the query is executing is safe, but a warning that arrives after your
     * last {@link #getWarnings()} call can be on the cleared chain, which {@code getWarnings()} no
     * longer returns. To catch it, keep the last warning you processed. On each poll, and once more
     * after the execution ends, call {@code getWarnings()} first, then follow that warning's
     * {@link SQLWarning#getNextWarning()}, and move to the new chain only when that returns null.
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The clearWarnings() doc describes a polling procedure that, followed literally while a writer appends to the cleared chain after the first check, still finds that warning.

### F5 minor: The test comment says the reader must reach the end of the chain before clearing it, but the code clears right after processing the head (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467` · Confidence: high

- Problem: The comment presents this test as the safe pattern for callers. A reader who follows the stated rule writes a different loop, and the stated drawback does not exist in this one.
- Evidence:
  - fact: StatementTest.java:501: `if (warn == statement.getWarnings()) {` followed by `statement.clearWarnings();`. getWarnings() returns the first warning of the chain, so the condition is true when `warn` is the head, however many warnings follow it.
- Suggestion:

  ```java
     * The reader clears the chain right after it processes the head. It still finds the warnings
     * left on the cleared chain, because it keeps the last warning it processed and follows
     * {@link SQLWarning#getNextWarning()} from it.
     */
    @Test
    public void testConcurrentWarningReadAndClear()
  ```

- Retest: The comment's description of when the chain is cleared matches the condition that guards `clearWarnings()` in the test.

### F6 minor: The message of commit 4fbdf29 implies that warnings can no longer reach a cleared chain, but one added during clearWarnings() still can (change-description)

no line · Confidence: medium

- Problem: A reader of `git log` concludes that no warning can be lost to a concurrent clear. The NullPointerException is fixed; the late warning remains.
- Evidence:
  - fact: Commit 4fbdf29: "clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added, or warnings being added to an unreachable warning chain."
  - fact: PgStatement.java:536-537: "it is possible that a warning added via this method is placed onto the end of the previous warning chain".
- Proposed solution: Say that the change removes the NullPointerException, and that a warning added during a clear can still go to the previous chain, where a caller holding its tail can read it. Also write "could have" for "could of".
- Retest: The commit message that survives the merge does not claim that warnings can no longer reach a cleared chain.

## Class C3: The new tests do not clean up what they create

Root cause: Neither new test releases its executor or database function in a finally block or teardown.

### F7 minor: The new tests leave executor threads running, and on timeout the warning reader loops for the rest of the test JVM (tests,concurrency-lifecycle)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470` · Confidence: high

- Problem: `executor` is never shut down, so each run leaves a non-daemon thread; when get() times out, that thread keeps polling the statement every 10 ms. `executorService` in testWarningsAreAvailableAsap is shut down only on the success path.
- Evidence:
  - fact: StatementTest.java:470 creates `Executors.newSingleThreadExecutor()` with no shutdown call; the loop at line 491 is `while (warnings < iterations)` with no deadline, and nothing interrupts it.
  - fact: `executorService.shutdown()` (line 449) is skipped when execute() or future.get() throws.
  - fact: tearDown() closes only the connection, and PgConnection.close() does not mark its statements closed, so the reader's getWarnings() keeps succeeding.
- Proposed solution: Shut both executors down in a finally block, with shutdownNow() for the reader so that its sleep is interrupted, and let the loop exit on interruption.
- Retest: Both executors are shut down when the tests fail as well as when they pass; with fewer warnings raised than the reader expects, no reader thread stays alive after the test.

### F13 nit: The new tests create notify_then_sleep() and notify_loop() in the test database and never drop them (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:427-436` · Confidence: high

- Evidence:
  - fact: StatementTest.java:428 and 472 run CREATE OR REPLACE FUNCTION; neither the tests nor tearDown() drops them.
- Proposed solution: Drop both functions after the test, or create them in pg_temp.
- Retest: No function created by these tests remains after StatementTest runs.

## Held until the code is settled

### F15 nit: Commit e93883c only revises what this branch itself adds; squash it into the commits it corrects (change-description)

no line · Confidence: medium

- Problem: If the commits survive the merge, history and the generated change log get a "fix:" entry about review feedback and a race in a test that no release had.
- Evidence:
  - fact: e93883c reorders two methods in PgStatement, makes PGSQLWarningWrapper.firstWarning final, and rewrites both tests that the earlier commits add.
  - fact: CONTRIBUTING.md: "we use the git commit messages to **generate the change log**".
- Retest: No commit of the branch only amends an earlier commit of the branch, or the request is squash-merged with a message that drops the feedback entry.

## Needed to complete the review

- No PostgreSQL server was available, so notice timing during a running query and the new tests against a real server are unchecked; a live failure there would add a finding.
- The text of issue #856 was not available, so whether the change does everything the issue asks is unchecked.
- The clone is shallow with no tags, so the commit message's claim that releases before REL9.4.1210 made warnings available as they arrived could not be checked.
