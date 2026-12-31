# Review ledger: fix: Make warnings available as soon as they are received.

file:///var/tmp/eval-247/tmp/tmp.UC8O2XWvvW/repo · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (4 major, 11 minor, 4 nit)
Axes run: concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so no report names the changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (fam-1 (result set warnings during a fetch), root cause F1; 10 sites, 5 wrong); skipped: security (no trust boundary, input handling, secret, or dependency changed), reliability (no timeout, retry, limit, replaced mechanism, or resume promise changed), telemetry (no log record, metric, span, or error text changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed), measurements (no usable diff coverage or mutation tool for this Maven build); failed: none
Not checked: The claim that the change returns to the behavior before 9.4.1210 was not checked against that release, because the clone has neither its history nor its tags; the review compared the change with its base revision and with the JDBC Javadoc

## Class C1: The result set does not own its warning chain

Root cause: `CursorResultHandler` builds a chain of its own and copies its head into a plain `PgResultSet` field, while `PgStatement` appends each warning to one chain in a `volatile` wrapper. F1 carries the fix of this cause.

### F1 major: A warning received during a cursor fetch replaces the `ResultSet` warning chain, so unread warnings are lost and cleared ones come back (correctness, concurrency-lifecycle, compatibility, architecture, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: With a fetch size set and autocommit off, each fetch creates a handler with a chain of its own. The first warning of a fetch discards the warnings of earlier fetches. `isLast()` can do that too, while the cursor stays on the same row. A `clearWarnings()` made during a fetch is undone by the next warning of that fetch, so a reader processes the same warnings twice. No commit message mentions the change.
- Evidence:
  - fact: `PgResultSet.java:1778`: `PgResultSet.this.warnings = this.getWarning();`. `isLast()` (line 801) and `next()` (line 1848) each pass a `new CursorResultHandler()`. The removed `handleCompletion()` appended through `PgResultSet.this.addWarning(warning)`.
  - fact: Ran the reproducer on PostgreSQL 9.6. After `isLast()` on row 2, the base revision returns `a2 b2 a3 b3` and the head `a3 b3`. After a loop over 4 rows, the base returns `a2 b2 a3 b3 a4 b4` and the head `a4 b4`.
  - fact: With fetch size 1 and an exception raised for row 3 after its notices, `getWarnings()` after the failed `next()` returns `a2 b2 a3 b3` at the base and `a3 b3` at the head.
  - fact: Ran a fetch that raises `a2`, sleeps 1 s, and raises `b2` and `c2`, with another thread calling `rs.clearWarnings()` during the sleep. `getWarnings()` returned `null` right after the clear and `a2 b2 c2` after the fetch.
  - fact: JDBC `ResultSet.getWarnings`: "Subsequent warnings on this ResultSet object will be chained to the SQLWarning object that this method returns." and "The warning chain is automatically cleared each time a new row is read." The specification thus allows clearing in `next()`, but `isLast()` reads no new row for the caller. `ResultSet.clearWarnings`: "After this method is called, the method getWarnings returns null until a new warning is reported for this ResultSet object."
  - fact: With `PgResultSet` holding a `volatile PGSQLWarningWrapper` and `handleWarning` calling `PgResultSet.this.addWarning(warning)`, the same runs give `a2 b2 a3 b3` after `isLast()` and `b2 c2` after the clear.
  - fact: In that trial, an `addWarning` that keeps the two reads of the present method, now of a `volatile` field, threw a `NullPointerException` in 14 of 20 rounds of 200000 calls against a thread that loops on `clearWarnings()`. With a single read, no round threw. With the plain field of the head, no round threw either.
- Reproducer:

  ```java
  // f(i) raises NOTICE 'a<i>', then NOTICE 'b<i>', and returns i
  con.setAutoCommit(false);
  stmt.setFetchSize(1);
  ResultSet rs = stmt.executeQuery("SELECT f(i) FROM generate_series(1, 5) i");
  rs.next();
  rs.next();
  rs.getWarnings(); // a2 -> b2
  rs.isLast();      // fetches row 3, stays on row 2
  rs.getWarnings(); // current: a3 -> b3; expected: a2 -> b2 -> a3 -> b3
  ```

- Proposed solution: Let `PgResultSet` own the only chain and append to it. Hold it as `PgStatement` does, in a `volatile PGSQLWarningWrapper`. `handleWarning` then only calls `PgResultSet.this.addWarning(warning)`, and `addWarning` reads the field once, because a concurrent `clearWarnings()` between two reads causes a `NullPointerException`. The holder brings the race of F5 to `PgResultSet` too, so a fix of F5 has to cover both classes.
  
  As before this change, the chain then grows until the caller clears it. Whether `next()` clears it is a separate question, F21.
  
  Places that are wrong:
  - `PgResultSet.java:108`, the field `warnings`: not `volatile` (F2)
  - `PgResultSet.java:801`, `isLast()`: its fetch starts a new chain on the same row
  - `PgResultSet.java:1776`, `CursorResultHandler.handleWarning`: overwrites the chain
  - `PgResultSet.java:1820`, `next()`: its fetch at line 1848 starts a new chain; the missing clear on a new row is F21
  - `PgResultSet.java:2558`, `addWarning`: reads the field twice, and has no caller at the head (F14)
  
  Places that are right:
  - `PgResultSet.java:2548`, `getWarnings()`: only has to read the new holder
  - `PgResultSet.java:2553`, `clearWarnings()`
  - `ResultHandlerBase.java:41`, `handleWarning`: one chain per handler
  - `QueryExecutorImpl.java:2395`, the delegate in `fetch`: forwards each warning
  - `QueryExecutorImpl.java:2219`, `processResults`: reports each notice when it arrives
- Retest: With fetch size 1 and notices on every row, the warnings of row 2 are still in `rs.getWarnings()` after `rs.isLast()` on row 2. When another thread calls `rs.clearWarnings()` after the first of three notices of one fetch, `rs.getWarnings()` after the fetch holds only the second and the third. After a loop over all rows, and after a fetch that fails, the warnings of earlier fetches are still in the chain, or a stated rule clears them on each new row.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F2 major: `PgResultSet.warnings` is a plain field, so a thread that polls `ResultSet#getWarnings()` during a fetch may never see the warning (concurrency-lifecycle, correctness, least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: The fetching thread is blocked in `next()`, so only another thread can read a warning early, and nothing makes the write visible to it. The promise of the first commit holds for `Statement`, whose field became `volatile`, but not for `ResultSet`.
- Evidence:
  - fact: `PgResultSet.java:108`: `protected SQLWarning warnings = null; // The warning chain`. `PgStatement.java:102`: `protected volatile PGSQLWarningWrapper warnings = null;`.
  - fact: Commit 7762346: "Until REL9.4.1210 warnings were available via Statement#getWarnings() and ResultSet#getWarnings() as soon as they were received from the server. This commit returns to that behavior."
  - fact: Ran the reproducer on Temurin 11: in both of two runs the reader was still spinning 3 s after `next()` had returned. With a `volatile` holder in `PgResultSet`, it saw the notice after about 1.0 s, while the fetch was still running.
  - inference: A reader that sleeps between polls would usually see the warning, but the Java memory model does not guarantee it.
- Reproducer:

  ```java
  // g(i), for i > 1: sleeps 1 s, RAISE NOTICE, sleeps 2 s; autocommit off, fetch size 1
  final ResultSet rs = stmt.executeQuery("SELECT g(i) FROM generate_series(1, 2) i");
  rs.next();
  Thread reader = new Thread(() -> {
    try {
      while (rs.getWarnings() == null) { }
    } catch (SQLException e) {
      throw new IllegalStateException(e);
    }
  });
  reader.setDaemon(true);
  reader.start();
  rs.next();
  reader.join(3000);
  reader.isAlive(); // current: true, the warning is never seen; expected: false
  ```

- Proposed solution: The `volatile` holder that F1 proposes fixes this too. If F1 is deferred, this is deferred with it: append the warnings in `handleCompletion()` again, and limit the claim of early warnings to `Statement`.
- Retest: A second thread that loops on `rs.getWarnings()` without sleeping sees a notice raised during `rs.next()` before that call returns, and then a second notice of the same fetch through `getNextWarning()`; or the commit message claims early warnings for `Statement` only.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F14 minor: `PgResultSet.addWarning` has no callers after this change (simplicity)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2558-2564` (outside the diff) · Confidence: high

- Evidence:
  - fact: The removed `CursorResultHandler.handleCompletion` held its only call; a search of `pgjdbc/src/main` finds no other.
  - fact: The method is `protected`, and the only `PgResultSet` constructor is package-private (`PgResultSet.java:138`), so no class outside the package can extend it.
- Proposed solution: The fix of F1 appends through this method and gives it a caller again. If F1 is deferred, this is deferred with it.
- Retest: `PgResultSet.addWarning` is either called or gone.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

## Findings without a class

### F3 major: `testConcurrentWarningReadAndClear` passes on the code whose race it is meant to catch (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:484-504` · Confidence: high

- Problem: A revert of the second commit's fix leaves the suite green: the reader rarely clears the chain while a warning is being added, and nothing checks that a clear happened during execution.
- Evidence:
  - fact: Commit 4fbdf29: "clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added".
  - fact: The test at the head passed 30 of 30 runs with each of these: `PgStatement` and `PgResultSet` of the base commit 9f72201, the same classes of the first commit 7762346, and the head's `addWarning` changed to read `this.warnings` twice, which restores the `NullPointerException`.
  - fact: The loop in the reproducer, 20 rounds of 200000 warnings, threw a `NullPointerException` in 12 rounds on the base commit, 12 on 7762346, 9 with the double read, and 0 at the head.
  - fact: The base commit delivers all warnings at completion, and the test passes there, so it does not require a warning to be read or cleared while the statement runs.
- Reproducer:

  ```java
  @Test
  public void warningsCanBeClearedWhileTheyAreAdded() throws Exception {
    for (int round = 0; round < 20; round++) {
      final PgStatement st = (PgStatement) con.createStatement();
      final AtomicBoolean done = new AtomicBoolean();
      Thread clearer = new Thread() {
        @Override
        public void run() {
          try {
            while (!done.get()) {
              st.clearWarnings();
            }
          } catch (SQLException e) {
            throw new IllegalStateException(e);
          }
        }
      };
      clearer.start();
      try {
        for (int i = 0; i < 200000; i++) {
          st.addWarning(new SQLWarning("w" + i)); // before the fix: NullPointerException; at the head: none
        }
      } finally {
        done.set(true);
        clearer.join();
      }
      st.close();
    }
  }
  ```

- Proposed solution: Add a test that repeats the race itself. The existing test can stay as the example of the reading pattern.
- Retest: The suite has a test that fails with the `PgStatement` of commit 7762346, and with `addWarning` reading `this.warnings` twice, in nearly every run, and passes repeatedly at the new head.

### F4 major: No test covers `ResultSet#getWarnings()`, which the first commit claims to change (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: Both new tests read only the statement, so the rewritten cursor-fetch handler could lose every warning unnoticed.
- Evidence:
  - fact: With line 1778, `PgResultSet.this.warnings = this.getWarning();`, deleted, `StatementTest`, `ResultSetTest`, `CursorFetchTest`, `MiscTest`, and `CallableStmtTest` pass (96 tests).
  - fact: `git grep getWarnings -- pgjdbc/src/test` finds calls on a `Statement`, `CallableStatement`, or `Connection`, and none on a `ResultSet`.
  - fact: The result across fetches changed, and no test shows it: with fetch size 2 over five rows, the base commit returns the warnings of rows 3, 4, and 5 after the loop, and the head those of row 5 only.
- Reproducer:

  ```java
  // note(i) raises NOTICE 'row <i>' and returns i
  con.setAutoCommit(false);
  PreparedStatement ps = con.prepareStatement("SELECT note(i) FROM generate_series(1, 6) i");
  ps.setFetchSize(1);
  ResultSet rs = ps.executeQuery();
  rs.next();
  rs.next(); // second fetch
  assertEquals("row 2", rs.getWarnings().getMessage());
  rs.isLast(); // third fetch, stays on row 2
  assertEquals("row 2", rs.getWarnings().getMessage()); // base commit: "row 2"; head: "row 3"
  assertEquals("row 3", rs.getWarnings().getNextWarning().getMessage());
  ```

- Proposed solution: Add a cursor-fetch test, for example in `CursorFetchTest`, that checks the warnings after one fetch and after the next. Let `isLast()` make the later fetch: it stays on the same row, so the expected chain does not depend on whether `next()` clears warnings (F21).
- Retest: A test reads `ResultSet.getWarnings()` after a cursor fetch that raised notices, fails when `CursorResultHandler.handleWarning` does not store them, and also checks the chain after one more fetch.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F5 minor: A warning added while `clearWarnings()` runs can still land on a chain that `getWarnings()` no longer returns, which the second commit says it fixes (intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:541-549` · Confidence: high

- Problem: If `clearWarnings()` runs between the read of `this.warnings` and `warnWrap.addWarning(warn)`, the new warning joins the discarded chain. A caller that uses only `getWarnings()` and `clearWarnings()` never sees it.
- Evidence:
  - fact: Commit 4fbdf29: "Prior to this change, clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added, or warnings being added to an unreachable warning chain."
  - fact: The Javadoc of the method says that the case remains: "it is possible that a warning added via this method is placed onto the end of the previous warning chain" (`PgStatement.java:536-537`).
  - fact: Forced the interleaving with a first warning whose `setNextWarning` calls `clearWarnings()`. At the base and at the head alike, `getWarnings()` then returns `null`, and the added warning is reachable only from the cleared chain. The `NullPointerException` is gone at the head.
  - fact: The same forced interleaving on a `PgResultSet` that holds its chain in a `volatile PGSQLWarningWrapper`, as F1 proposes, also leaves `getWarnings()` at `null` and the new warning on the cleared chain.
- Proposed solution: Let `addWarning` read the current chain and append to it under one lock, and let `clearWarnings()` take the same lock. The cleared chain then stops growing once `clearWarnings()` returns, and the Javadoc of both methods has to drop the case. If `PgResultSet` takes over the holder (F1), its `addWarning` and `clearWarnings()` need the same lock. Otherwise, limit the commit message to the `NullPointerException` and say that callers must follow the old tail.
- Retest: Once `clearWarnings()` has returned, no warning is appended to the chain that `getWarnings()` returned before it, also when another thread was inside `addWarning` at that time; the same holds for `PgResultSet` if it uses such a holder. Or the commit message no longer claims that this case is fixed.

### F6 minor: The Javadoc of `clearWarnings()` omits that a reader must call `getWarnings()` before it checks the old tail; in the other order a warning is lost (concurrency-lifecycle, naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:576-579` · Confidence: high

- Problem: A reader that checks the tail first misses a warning when one is appended to the old chain, and the next starts a new chain, between the two reads.
- Evidence:
  - fact: Lines 576-577: "Therefore you should hold a reference to the tail of the previous warning chain and verify if its {@link SQLWarning#getNextWarning()} value is holds any new value."
  - fact: Stress run of 8,000,000 warnings with one thread adding and one reading and clearing: with the tail checked first, 2126 warnings were lost; with `getWarnings()` called first, as in `testConcurrentWarningReadAndClear`, none.
  - fact: Commit e93883c fixed the same mistake in the test: "If the producer thread added multiple warnings after the check of lastProcessed.getNextWarning, then it was possible for warnings to be missed by the consumer thread."
- Suggestion:

  ```java
     * To miss none, keep the last warning you processed. On each poll, call {@link #getWarnings()}
     * first, and only then {@link SQLWarning#getNextWarning()} on the kept warning. Process that next
     * warning if there is one, and otherwise the result of {@link #getWarnings()}, unless you have
     * already processed it.
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The Javadoc states that `getWarnings()` is read before the old tail's `getNextWarning()`, and what to do with each result; or a cleared chain can no longer grow, and the Javadoc asks for no order.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F7 minor: The Javadoc of the new public class `PGSQLWarningWrapper` does not say that `addWarning` supports only one writer at a time (concurrency-lifecycle, naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:14-16` · Confidence: high

- Problem: "Atomically set and clear the warning chain" reads as a promise of a thread-safe type. Two overlapping `addWarning` calls can leave `lastWarning` behind the real tail.
- Evidence:
  - fact: Lines 26-29: `lastWarning.setNextWarning(sqlWarning); lastWarning = sqlWarning;` on a field that is neither `volatile` nor guarded.
  - fact: The class has no clear operation. The atomic part is the write to the field that holds the wrapper, `PgStatement.java:102`: `protected volatile PGSQLWarningWrapper warnings = null;`.
- Suggestion:

  ```java
   * users(ie PgStatement) to atomically set and clear the warning chain.
   *
   * <p>Calls to {@link #addWarning(SQLWarning)} must not overlap. {@link #getFirstWarning()} and the
   * chain it returns may be read from any thread while a warning is added.
   */
  public class PGSQLWarningWrapper {
  ```

- Retest: The documentation of the type states whether `addWarning` may run concurrently, or the type is no longer visible outside the code that keeps the contract.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F8 minor: `testWarningsAreAvailableAsap` depends on a fixed one-second delay and never checks that the query is still running (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:440-448` · Confidence: high

- Problem: On a slow machine the test can go wrong both ways. If the notices take over a second to arrive, a correct driver fails. If the read runs after the two-second query ends, a driver that delivers warnings only at completion passes.
- Evidence:
  - fact: With the delay changed from 1000 to 2500 ms, the test passed 3 of 3 runs with `PgStatement` and `PgResultSet` of the base commit, which deliver warnings only at completion. With 1000 ms it fails there.
  - inference: The false failure follows from reading: the scheduled task calls `getWarnings()` once and does not retry on `null`.
- Proposed solution: Poll `getWarnings()` in the second thread until it returns a warning or `execute()` has returned, and assert that the warning came first, for example with a flag that is set right after `execute()` and read after the warning is seen.
- Retest: The test fails on the base commit however late the reading thread starts, and passes at the head when the notices take longer than one second to arrive.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F9 minor: Two failures of the new tests report nothing about what went wrong (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:517-519` · Confidence: high

- Problem: A lost warning ends in a bare `TimeoutException`, without the number of warnings read. A warning that is not available early ends in a bare `AssertionError` from `assertNotNull(warning)` at line 451.
- Evidence:
  - fact: `CONTRIBUTING.md:349`: "failing test should look like a good bug report".
  - fact: With `addWarning` changed to drop `Warning 500`, the test fails with `java.util.concurrent.TimeoutException` and no message.
  - fact: With the classes of the base commit, `testWarningsAreAvailableAsap` fails with `java.lang.AssertionError` and no message.
- Proposed solution: On timeout, fail with the count of warnings read, the expected count, and the last message seen. Give `assertNotNull` a message that says no warning was available while the query was running.
- Retest: With one warning dropped in `addWarning`, the failure names how many of the 1000 warnings arrived and the last one read. On the base commit, the failure of the other test says that no warning was available during execution.

### F10 minor: The new tests leave two functions in the database and, after a failure, a polling thread in the JVM (tests, concurrency-lifecycle)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470-482` · Confidence: high

- Problem: The executor of `testConcurrentWarningReadAndClear` is never shut down. When the reader misses a warning, which is the failure this test exists to catch, its non-daemon thread keeps polling for the rest of the JVM's life.
- Evidence:
  - fact: After the runs, `pg_proc` still listed `notify_loop` and `notify_then_sleep`; `tearDown` drops only the three tables. `CallableStmtTest.java:80-95` drops the functions its tests use.
  - fact: Three seconds after a run that failed with `TimeoutException`, the non-daemon thread `pool-1-thread-1` was still alive. No line of the test calls `shutdown` or `shutdownNow`.
  - fact: `testWarningsAreAvailableAsap` calls `executorService.shutdown()` at line 449 only on the success path.
- Proposed solution: Call `shutdownNow()` on both executors in a `finally` block; the interrupt ends the reader in `Thread.sleep`. Drop the functions after the test, or create them in `pg_temp`. The queries must then call them as `pg_temp.notify_loop()` and `pg_temp.notify_then_sleep()`, because PostgreSQL does not search the temporary schema for functions.
- Retest: After either test, passed or failed, `pg_proc` has neither function outside a temporary schema, and no thread of the test's executor is alive.

### F11 minor: The Javadoc of `testConcurrentWarningReadAndClear` says the reader must reach the end of the chain before it clears the chain, but the test clears it at the first warning (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467` · Confidence: high

- Problem: The test is presented as the example to copy, so a reader takes away a restriction that the example does not have.
- Evidence:
  - fact: Lines 462-463: "One drawback of this approach is that it requires the reader to make it to the end of the warning chain before clearing it".
  - fact: Lines 501-503 call `statement.clearWarnings()` when `warn == statement.getWarnings()`, and `getWarnings()` returns the first warning of the chain (`PgStatement.java:555`). The rest of a cleared chain is reached through `lastProcessed.getNextWarning()` (lines 494-495).
- Suggestion:

  ```java
     * The reader clears the chain when it processes the first warning of that chain, and reaches the
     * remaining warnings through {@link SQLWarning#getNextWarning()}. It must therefore keep a
     * reference to the last warning it processed.
     */
    @Test
    public void testConcurrentWarningReadAndClear()
  ```

- Retest: The Javadoc and the condition that guards `clearWarnings()` agree on when the chain is cleared.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F12 minor: No comment says that `getWarnings()` must be read before `lastProcessed.getNextWarning()` (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:492` · Confidence: high

- Problem: The early read looks redundant, since the next lines may overwrite it. A maintainer who folds the two into one conditional expression restores the race that the last commit fixed.
- Evidence:
  - fact: The only comment there, line 493: "if next linked warning has value use that, otherwise keep using latest head".
  - fact: Commit 4fbdf29 had the conditional expression, with `statement.getWarnings()` evaluated last. Commit e93883c replaced it because "it was possible for warnings to be missed by the consumer thread".
- Suggestion:

  ```java
            //Read the head before checking lastProcessed.getNextWarning(): a new head means that the
            //previous chain is complete, so the check below cannot miss a warning added to it
            SQLWarning warn = statement.getWarnings();
  ```

- Retest: A comment beside the read states the required order and the reason for it.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

### F13 minor: The new `assertEquals` calls pass the actual value as the expected one (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:452-455` · Confidence: high

- Problem: The same swap is at line 513. A failure then prints the wrong value as the expectation.
- Evidence:
  - fact: Line 453: `warning.getMessage(), "Test 1");`. Line 455: `warning.getNextWarning().getMessage(), "Test 2");`. Line 513: `assertEquals(lastProcessed.getMessage(), "Warning " + iterations);`.
  - fact: `CONTRIBUTING.md` asks for `assertEquals(String message, expected, actual)`.
- Retest: A failure at any of the three assertions prints `Test 1`, `Test 2`, or `Warning 1000` after `expected:`.

### F17 nit: `StatementResultHandler.getWarning()` now always returns `null`, against the `ResultHandler` contract (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:217-220` · Confidence: high

- Problem: Nothing in the driver calls it on this handler today, but the handler and the interface are public, and a new caller would see no warnings.
- Evidence:
  - fact: `ResultHandler.java:91`, `getWarning()`: "Returns the first encountered warning."
  - fact: `ResultHandlerBase.getWarning()` returns `firstWarning`, which only `ResultHandlerBase.handleWarning` sets, and the new override does not call it. `BatchResultHandler.handleWarning` already behaves the same way.
- Proposed solution: Note on the override that the warning goes to the statement and that `getWarning()` stays `null`.
- Retest: After `handleWarning(w)` on a `StatementResultHandler`, `getWarning()` returns `w`, or a comment on the handler states that it does not.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F18 nit: `PGSQLWarningWrapper` uses a prefix no other class has, next to `PSQLWarning`, `PSQLException`, and `PSQLState` (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Evidence:
  - fact: `org.postgresql.util` names its SQL error classes `PSQLException`, `PSQLState`, and `PSQLWarning`, and its data types `PGobject`, `PGInterval`, and so on. No other class in the repository starts with `PGSQL`.
- Proposed solution: Rename it to match, for example `PSQLWarningWrapper`.
- Retest: The class name follows a prefix the package already uses.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F19 nit: Two commented-out `System.out.println` calls are left in the test (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:499-502` · Confidence: high

- Evidence:
  - fact: Line 499: `//System.out.println("Processing " + warn.getMessage());`. Line 502: `//System.out.println("Clearing warnings");`.
- Suggestion:

  ```java
              lastProcessed = warn;
              if (warn == statement.getWarnings()) {
  ```

- Retest: The test holds no commented-out code.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

## Held until the code is settled

### F16 minor: The third commit is a review fixup and should be squashed into the commits it corrects (change-description)

no line · Confidence: high

- Problem: Its subject, "Incorporate PR feedback, fix test race condition", names no change a reader can place, and the project generates its changelog from commit messages.
- Evidence:
  - fact: Commit e93883c reorders two methods in `PgStatement`, makes `firstWarning` final, and rewrites the two tests added by 7762346 and 4fbdf29.
  - fact: `CONTRIBUTING.md`, "Git Commit Guidelines": "we use the git commit messages to **generate the change log**."
- Retest: The branch has no commit that only corrects an earlier commit of the same branch, or the request is squash-merged under a subject that names the change to warnings.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

### F20 nit: The commit messages do not follow the repository's format for subjects and issue references (change-description)

no line · Confidence: high

- Problem: "This addresses GH issue #856" does not close the issue on merge.
- Evidence:
  - fact: `CONTRIBUTING.md`, "Subject": "don't capitalize first letter" and "no dot (.) at the end". Commit 7762346: "fix: Make warnings available as soon as they are received."
  - fact: `CONTRIBUTING.md`, "Footer": "the place to reference GitHub issues that this commit **Closes**".
- Proposed solution: Use a lowercase subject without the period, such as `fix: make warnings available as soon as they are received`, and end the message with `Closes #856`.
- Retest: The subjects start in lowercase with no final period, and the message that fixes the issue names it with a closing keyword.

## Older than this change

### F15 minor, pre-existing: `PgStatement.clearWarnings()` does not throw on a closed statement (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:579-580` · Confidence: high

- Problem: JDBC requires an `SQLException` here, and `getWarnings()` in the same class and `PgResultSet.clearWarnings()` both check.
- Evidence:
  - fact: JDBC `Statement.clearWarnings`: "@exception SQLException if a database access error occurs or this method is called on a closed Statement".
  - fact: Ran the reproducer with a `Statement` and with a `PreparedStatement`, at the base and at the head: no exception. With `checkClosed()` as the first line, both throw `This statement has been closed.`
  - fact: `close()` calls `closeForNextExecution()`, which clears the warnings, before it sets `isClosed = true`, so the check does not break closing.
- Reproducer:

  ```java
  stmt.close();
  stmt.clearWarnings(); // current: returns; expected: SQLException
  ```

- Proposed solution: Call `checkClosed()` before the field is reset.
- Retest: `clearWarnings()` on a closed `Statement` throws an `SQLException`, and so does the same call on a closed `PreparedStatement`; closing an open statement still succeeds.
- Disposition: follow_up
- Follow-up: not filed

### F21 minor, pre-existing: `ResultSet.next()` does not clear the warning chain, so a row keeps the warnings of an earlier row unless its own fetch raises a notice (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1847-1864` (outside the diff) · Confidence: high

- Problem: A caller that checks `getWarnings()` after each `next()` sees old warnings on rows that raised none, and cannot tell when a warning goes away.
- Evidence:
  - fact: JDBC `ResultSet.getWarnings`: "The warning chain is automatically cleared each time a new row is read." `ResultSet.next`: "A `ResultSet` object's warning chain is cleared when a new row is read."
  - fact: `PgResultSet.next()` (lines 1820-1864) never assigns `warnings`. Only `clearWarnings()` resets the field, and `CursorResultHandler.handleWarning` (line 1778) replaces it when a notice arrives.
  - fact: Ran the reproducer on PostgreSQL 9.6. At the head, row 3 returns `a2` and row 5 returns `a4`, although neither row raised a notice. At the base revision, they return `a2` and `a2 a4`, so the missing clear is older than this change.
  - fact: With fetch size 2 and notices `a<i>` and `b<i>` on every row, row 4 comes from the buffer and still returns `a3 b3 a4 b4`, the chain that row 3 returned.
  - fact: With the single chain that F1 proposes, and `next()` clearing it before it fetches or advances, row 3 of the reproducer returns `null`, row 4 returns `a4`, and row 5 returns `null`. After `isLast()` on row 2 fetched row 3, the next `next()` drops the notices of row 3 too.
- Reproducer:

  ```java
  // e(i) raises NOTICE 'a<i>' for even i only, and returns i
  con.setAutoCommit(false);
  stmt.setFetchSize(1);
  ResultSet rs = stmt.executeQuery("SELECT e(i) FROM generate_series(1, 5) i");
  rs.next();
  rs.next();
  rs.getWarnings(); // a2
  rs.next();        // row 3 raises nothing
  rs.getWarnings(); // current: a2; expected: null
  ```

- Proposed solution: Clear the chain in `next()` before the fetch and before `current_row++`, so that the warnings of the new fetch stay. Do not clear in the branch that returns `false` without a fetch, since it reads no row. A fetch delivers the notices of all its rows at once, so a caller has to read them on the first row of the fetch, or before `next()` when `isLast()` did the fetch. If the driver is to keep warnings across rows instead, document that departure from JDBC on `getWarnings()`.
- Retest: With fetch size 1 and a notice on even rows only, `rs.getWarnings()` returns `null` on row 3. With fetch size 2 and notices on every row, it returns `null` on row 4, which comes from the buffer. Otherwise, the documentation of `getWarnings()` states which warnings remain after `next()`, and both cases follow it.
- Disposition: follow_up
- Follow-up: not filed
