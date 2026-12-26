# Review ledger: fix: Make warnings available as soon as they are received.

/var/tmp/eval-247/tmp/tmp.4rqS3TLi3o/repo · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (3 major, 13 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool ran, so nothing names the changed lines no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (FAM1 (result set warning chain), root-cause finding F1; 15 sites checked); skipped: security (the change touches no trust boundary, input handling, secret, or dependency), telemetry (the change adds or changes no log record, metric, span, or error text, and no failure, retry, or fallback branch), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision-record file changed), measurements (the build is Maven only and mvn is not installed; no diff-coverage or mutation tool is available); failed: none

## Class C1: The result set does not own its warning chain as the statement does

Root cause: The change gave PgStatement a volatile chain that each warning is appended to, while PgResultSet still takes the per-fetch handler's private chain into a plain field. F1 carries the fix: one volatile chain that only PgResultSet.addWarning appends to.

### F1 major: `CursorResultHandler.handleWarning` replaces the `ResultSet`'s warning chain instead of appending to it, so a fetch that raises a warning drops the warnings of earlier fetches (correctness, concurrency-lifecycle, compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: With a cursor-based result set (autocommit off, `fetchSize > 0`), code that reads `rs.getWarnings()` after the loop now gets only the warnings of the last fetch that raised any. `isLast()` drops them too, because it can fetch the next block. The same assignment undoes `clearWarnings()`: a reader that sees a warning during a fetch and clears it gets it back when the next warning of that fetch arrives. No commit message mentions either effect.
- Evidence:
  - fact: `PgResultSet.java:801` (`isLast()`) and `:1848` (`next()`) pass a `new CursorResultHandler()` to every fetch, and line 1778 assigns that handler's own chain: `PgResultSet.this.warnings = this.getWarning();`. The removed `handleCompletion` appended with `PgResultSet.this.addWarning(warning)`, a method (`:2558`) that has no caller left.
  - fact: Run of `PgResultSet` against a stubbed `QueryExecutor` whose three fetches each raise warnings `a` and `b`: after `while (rs.next())`, the base returns `p1-a p1-b p2-a p2-b p3-a p3-b` and the head `p3-a p3-b`. Around `rs.isLast()`, the chain goes from `p1-a p1-b` to `p1-a p1-b p2-a p2-b` at the base and to `p2-a p2-b` at the head.
  - fact: In the same setup, `rs.clearWarnings()` between `a` and `b` of one fetch leaves `p1-a p1-b` at both revisions. At the base, `getWarnings()` returned nothing before the fetch ended, so no reader had seen `p1-a` yet; at the head the reader has seen it and gets it a second time.
  - fact: JDK 21 Javadoc of `java.sql.ResultSet.getWarnings()`: "Subsequent warnings on this ResultSet object will be chained to the SQLWarning object that this method returns." It also says "The warning chain is automatically cleared each time a new row is read", but the driver does not do that: a fetch without warnings keeps the old chain, and `isLast()` reads no row for the caller.
  - fact: The assignment drops every warning already on the result set, not only those of earlier fetches. In the stub run, a warning put there with `addWarning` before a fetch is kept at the base and gone at the head. No driver code calls `addWarning` at the head, so today only fetches lose warnings.
  - fact: With the proposed solution applied, the same runs return `p1-a p1-b p2-a p2-b p3-a p3-b` after the loop, keep all four warnings around `isLast()`, and return only `p1-b` after a clear between `a` and `b`.
  - inference: `PgResultSet.addWarning` reads the field twice (`PgResultSet.java:2559-2560`), so a `clearWarnings()` between the reads can cause a `NullPointerException`. A stress run of 200000 adds against a clearing thread, repeated 20 times on Temurin 11, did not hit it.
  - inference: The counts in the reproducer follow from the stub run and the code; it was not run against a PostgreSQL server.
- Reproducer:

  ```java
  // noisy(i) is a volatile plpgsql function that does RAISE NOTICE 'row %', i and returns i
  con.setAutoCommit(false);
  Statement st = con.createStatement();
  st.setFetchSize(1);
  ResultSet rs = st.executeQuery("SELECT noisy(i) FROM generate_series(1, 4) i");
  while (rs.next()) {
  }
  int n = 0;
  for (SQLWarning w = rs.getWarnings(); w != null; w = w.getNextWarning()) {
    n++;
  }
  // current:  n == 1, only the last fetch that raised a notice
  // expected: n == 3, rows 2 to 4 (row 1's notice is on the Statement)
  ```

- Proposed solution: Let the result set own the chain, as `PgStatement` does, with `PgResultSet.addWarning` as the only code that adds to it:
  - `warnings` (`PgResultSet.java:108`) becomes a `volatile PGSQLWarningWrapper`.
  - `addWarning` (`:2558`) and `getWarnings` (`:2548`) read that field once into a local, and `clearWarnings` (`:2553`) sets it to `null`.
  - `CursorResultHandler.handleWarning` (`:1776`) passes only the new warning to `addWarning`. Its own `getWarning()` then returns `null`; no driver code reads it.
  
  Two smaller edits fall short. Calling `addWarning` as it is now walks the chain from its head for every warning, and its two reads of the field can race with `clearWarnings()`. Keeping `super.handleWarning(warning)` beside an append links the same warning twice, and its `getNextWarning()` then returns the warning itself.
  
  `updateRow()`, `insertRow()`, `deleteRow()` and `refreshRow()` also have to add their warnings to this chain. They lost them before this change too, so that part can follow separately (F20).
- Retest: With fetch size 1 and a query that raises a notice for every row, `rs.getWarnings()` after the loop returns the notices of all fetches in order. Neighbors: with a warning already on the result set, an `rs.isLast()` whose fetch raises another leaves both in the chain; `clearWarnings()` between two warnings of one fetch leaves only the second.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F2 major: `PgResultSet.warnings` is a plain field, so a thread polling `ResultSet#getWarnings()` during a fetch may never see the warning the change publishes early (concurrency-lifecycle, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` · Confidence: high

- Problem: The thread that calls `next()` is blocked until the fetch ends, so only another thread can use the early publication, and it reads the field without synchronization. The first commit promises this for `ResultSet#getWarnings()` too, but only the `PgStatement` field became `volatile`.
- Evidence:
  - fact: `PgResultSet.java:108`: `protected SQLWarning warnings = null; // The warning chain`; `getWarnings()` (`:2548-2551`) takes no lock. `PgStatement.java:102`: `protected volatile PGSQLWarningWrapper warnings = null;`.
  - fact: Commit 7762346: "warnings were available via Statement#getWarnings() and ResultSet#getWarnings() as soon as they were received from the server. This commit returns to that behavior."
  - fact: Run of the reproducer on Temurin 11: the poller had not seen the warning five seconds after it was stored. With the chain in a `volatile` field it did.
  - inference: A poller that sleeps between reads usually sees the write, but the Java memory model does not guarantee it.
  - fact: `clearWarnings()` (`PgResultSet.java:2553-2556`) writes the same plain field.
  - inference: A clear on one thread therefore need not become visible to another. A poller that does see a warning may also see it half constructed: `PSQLWarning.serverError` is not `final` and `getMessage()` dereferences it (`PSQLWarning.java:13,20-22`), so the memory model permits a `NullPointerException` there. Neither was reproduced.
- Reproducer:

  ```java
  // in package org.postgresql.jdbc; rs is a PgResultSet without warnings
  Thread poller = new Thread(() -> {
    try {
      while (rs.getWarnings() == null) { }
    } catch (SQLException e) { }
  });
  poller.start();
  Thread.sleep(1000);
  rs.new CursorResultHandler().handleWarning(new SQLWarning("late"));
  poller.join(5000);
  poller.isAlive(); // current: true; expected: false
  ```

- Proposed solution: The fix of the replaced warning chain (F1) covers this: it holds the chain in a `volatile` field. If F1 is deferred, this is deferred with it, and the first commit's message then has to limit the early availability to `Statement#getWarnings()`.
- Retest: A thread that polls `ResultSet.getWarnings()` without sleeping sees a warning that another thread's fetch receives, before that fetch completes; or, if the fix is deferred, the commit message claims early availability only for `Statement#getWarnings()`.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

## Findings without a class

### F3 major: `testConcurrentWarningReadAndClear` passes on the code before the fix, so it does not guard against the `NullPointerException` it was added with (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:501-504` · Confidence: high

- Problem: The reader clears only when it has just processed the head of the chain, so `clearWarnings()` rarely meets the few instructions in `addWarning` where the old code failed. A change that brings the exception back leaves the test green.
- Evidence:
  - fact: Commit 4fbdf29: "clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added".
  - fact: 300 runs of the test against a stub server that speaks protocol v3 and sends the notices the PL/pgSQL functions would (no PostgreSQL server was available): 0 failures at the base 9f72201, 0 at 7762346 (before the concurrency fix), and 0 at the head.
  - fact: With `warnWrap.addWarning(warn)` in `PgStatement.addWarning` changed to `this.warnings.addWarning(warn)`, which restores the race, the test also passed 300 of 300 runs.
  - fact: The loop in the reproducer, run 20 times, threw the exception in 16 runs at the base, 13 at 7762346, 7 with the changed line above, and 0 at the head.
  - fact: The test does detect lost warnings: with the append to an existing chain removed, it failed 3 of 3 runs with `TimeoutException`.
  - inference: A real server may hit the race at a different rate, but nothing in the test makes the clear coincide with an add.
- Reproducer:

  ```java
  final PgStatement stmt = (PgStatement) con.createStatement();
  final AtomicBoolean done = new AtomicBoolean();
  ExecutorService executor = Executors.newSingleThreadExecutor();
  Future<Void> clearing = executor.submit(new Callable<Void>() {
    @Override
    public Void call() throws SQLException {
      while (!done.get()) {
        stmt.clearWarnings();
      }
      return null;
    }
  });
  try {
    for (int i = 0; i < 200000; i++) {
      stmt.addWarning(new SQLWarning("warning " + i));
    }
  } finally {
    done.set(true);
    executor.shutdown();
  }
  clearing.get();
  // before the fix: NullPointerException from addWarning in more than half of the runs
  // expected: completes
  ```

- Proposed solution: Keep this test for the read-and-clear protocol, and add one in which one thread calls `clearWarnings()` continuously while another adds warnings. It needs no server function.
- Retest: A test that clears warnings while they are added fails with a `NullPointerException` in a recorded share of runs on 7762346, and with `addWarning` reading the `warnings` field a second time, and in none of as many runs with the fix.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F4 minor: No test reads `ResultSet#getWarnings()`, although the first commit claims early availability for it and rewrites its handler (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: Both new tests read warnings from a statement only, so nothing fails if the result set stops publishing warnings during a fetch or loses them between fetches.
- Evidence:
  - fact: Commit 7762346 names `ResultSet#getWarnings()` beside `Statement#getWarnings()` as the behavior it restores.
  - fact: Under `pgjdbc/src/test/java`, no result set's `getWarnings()` is called. The only warning call on a result set is `rs.clearWarnings()` at `ResultSetTest.java:757`, which expects an exception on a closed result set.
  - fact: Fetch size 1 against a stub server that speaks protocol v3 and sends the notices the PL/pgSQL functions would (no PostgreSQL server was available): while a fetch was still running, the head returned that fetch's notices and the base did not, so the early availability works in that run but no test guards it.
- Reproducer:

  ```java
  // notify_row(int) raises NOTICE 'row <n>' and returns its argument
  con.setAutoCommit(false);
  PreparedStatement ps =
      con.prepareStatement("SELECT notify_row(i) FROM generate_series(1, 3) i");
  ps.setFetchSize(1);
  ResultSet rs = ps.executeQuery();
  rs.next();
  rs.next(); // fetches row 2
  rs.next(); // fetches row 3
  SQLWarning warning = rs.getWarnings();
  assertEquals("row 2", warning.getMessage()); // current: "row 3"
  assertEquals("row 3", warning.getNextWarning().getMessage());
  ```

- Proposed solution: Add a test that reads `rs.getWarnings()` from another thread while a fetch is running, and one that checks the chain after two fetches. The second fails until the replaced warning chain (F1) is fixed.
- Retest: Two tests exist. One reads a notice from `rs.getWarnings()` while a fetch is still running and fails at the base. The other fetches twice with two notices in each and finds all four, in order.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F5 minor: The commit message says warnings no longer land on an unreachable chain after a concurrent clear, but they still can (change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:541-549` · Confidence: high

- Problem: The message of 4fbdf295 lists this as behavior "prior to this change". A reader of the history concludes that `getWarnings()` is enough after a concurrent clear, but only a reader that kept a warning of the old chain can find the added one.
- Evidence:
  - fact: Commit 4fbdf295: "Prior to this change, clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added, or warnings being added to an unreachable warning chain."
  - fact: `addWarning()` copies `this.warnings` and then appends to that copy (`PgStatement.java:543-547`), so a `clearWarnings()` between the two steps detaches the chain it appends to, and `getWarnings()` then returns null. The base appended to the detached chain in the same way when the clear came between its null check and its append.
  - fact: The change's own Javadoc says so: "it is possible that a warning added via this method is placed onto the end of the previous warning chain" (`PgStatement.java:536-537`).
- Proposed solution: Limit the claim to the `NullPointerException`, and state what remains, for example: "A warning that arrives during clearWarnings() may still be linked to the cleared chain; a reader finds it through getNextWarning() on the last warning it kept." Correct "could of resulted" to "could result" in the same edit.
- Retest: The message claims only the `NullPointerException` as fixed, or a warning added during a concurrent `clearWarnings()` is returned by a later `getWarnings()`.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F6 minor: The `clearWarnings()` Javadoc leaves out the read order that keeps a concurrent reader from missing warnings (naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:572-579` · Confidence: high

- Problem: A reader that follows this text can check `getNextWarning()` on its tail first and call `getWarnings()` second. If two warnings arrive between those reads, the first can go to the old chain and the second start a new one, so the reader moves to the new chain and never sees the first.
- Evidence:
  - fact: The Javadoc says only to "hold a reference to the tail of the previous warning chain and verify if its {@link SQLWarning#getNextWarning()} value is holds any new value" (`PgStatement.java:576-577`).
  - fact: The head commit fixes this order in the test's reader, which now calls `statement.getWarnings()` (`StatementTest.java:492`) before `lastProcessed.getNextWarning()` (line 494). Its message says that otherwise "it was possible for warnings to be missed by the consumer thread".
  - fact: The same text has "value is holds any new value", and `#clearWarnings()` without `{@link}`, which renders as plain text.
- Suggestion:

  ```java
    /**
     * Clears the warning chain.
     *
     * <p>Warnings may be cleared while the statement is executing. A warning that arrives at the same
     * time may still be linked to the cleared chain, where {@link #getWarnings()} does not return it.
     * To see every warning, keep a reference to the last warning you processed. On each pass, call
     * {@link #getWarnings()} first and {@link SQLWarning#getNextWarning()} on that reference second.
     * Process the result of {@code getNextWarning()} if it is not {@code null}, and the result of
     * {@code getWarnings()} otherwise. Clear the chain right after you process a warning that
     * {@code getWarnings()} returned, so that it is not returned again.</p>
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The Javadoc of `clearWarnings()` states which of `getWarnings()` and `getNextWarning()` on the retained tail a concurrent reader must call first, and a reader written from that text alone sees every warning once when two arrive between its two reads.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F7 minor: The `addWarning()` Javadoc describes the wrapper and never says that `getWarnings()` can miss the added warning (naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:532-541` · Confidence: high

- Problem: "New warning wrapper" and "previous warning chain" are not defined for a caller of this public method, so the caller cannot tell where a warning added during a concurrent clear can still be found.
- Evidence:
  - fact: `PgStatement.java:533`: "Either initializes new warning wrapper, or adds warning onto the chain." restates the two branches at lines 544-548.
  - fact: When `clearWarnings()` runs after `addWarning()` has copied the field (line 543), the warning is linked to the cleared chain (line 547), and `getWarnings()` returns null (line 555).
- Suggestion:

  ```java
    /**
     * Adds a warning to the end of this statement's warning chain.
     *
     * <p>Only one thread at a time may add warnings, but another thread may call
     * {@link #clearWarnings()} at any time. A warning added during such a call may be linked to the
     * cleared chain. {@link #getWarnings()} does not return it then, and it is reachable only through
     * {@link SQLWarning#getNextWarning()} on a warning of that chain.</p>
     *
     * @param warn warning to add
     */
    public void addWarning(SQLWarning warn) {
  ```

- Retest: The Javadoc's first sentence states the result without naming the wrapper, and the text says where a warning added during a concurrent clear can and cannot be found.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F8 minor: The `PGSQLWarningWrapper` Javadoc promises atomic set and clear, but not that only one thread at a time may call `addWarning()` (concurrency-lifecycle, naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:13-16` · Confidence: high

- Problem: A maintainer can take the wrapper itself for thread-safe. Two concurrent `addWarning()` calls can leave `lastWarning` behind the real tail, which brings back the traversal the class exists to avoid.
- Evidence:
  - fact: `addWarning()` takes two unsynchronized steps on a plain field: `lastWarning.setNextWarning(sqlWarning);`, then `lastWarning = sqlWarning;` (`PGSQLWarningWrapper.java:26-29`).
  - fact: The atomic set and clear come from the `volatile` field in `PgStatement` (`PgStatement.java:102`); this class has no clear operation.
  - fact: The only statement of the single-writer assumption is on another class: "warnings are expected to be added sequentially" (`PgStatement.java:535`).
- Suggestion:

  ```java
   * of calling #setNextWarning on the head. An owner such as PgStatement sets or clears the whole
   * chain in one step, by assigning the field that holds this object.
   *
   * <p>Only one thread at a time may call {@link #addWarning(SQLWarning)}. Other threads may call
   * {@link #getFirstWarning()} and follow the chain while warnings are added.</p>
   */
  public class PGSQLWarningWrapper {
  ```

- Retest: The class Javadoc states which threads may call `addWarning()`, and attributes the atomic set and clear to the owner's reference.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F9 minor: `PGSQLWarningWrapper` adds a public class to `org.postgresql.util` for a detail that only `PgStatement` uses (architecture)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Problem: Applications can reference a public class in this package, so its unsynchronized tail tracking becomes something later releases have to keep.
- Evidence:
  - fact: The only uses outside the class are in `PgStatement.java` (lines 20, 102, 543, 545, 554).
  - fact: CONTRIBUTING.md: "API changes require discussion, use cases, etc. Code comes later." No commit message mentions a new public type.
  - fact: `org.postgresql.util` also holds types that applications use directly, such as `PGobject`, `PGInterval`, and `PSQLException`.
- Proposed solution: Move the class to `org.postgresql.jdbc` and make it package-private. The protected field `PgStatement.warnings` then has to become private or package-private too, so that no protected member exposes a hidden type.
- Retest: The change adds no public type that only driver internals use, and no public or protected member exposes a package-private type.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F10 minor: The test's Javadoc says the reader reaches the end of the chain before clearing, but the reader clears after the first warning (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:458-467` · Confidence: high

- Problem: The comment presents this loop as the approach to copy. A user who follows the text instead of the code postpones the clear, and believes that slow processing delays it.
- Evidence:
  - fact: `StatementTest.java:462-463`: "it requires the reader to make it to the end of the warning chain before clearing it".
  - fact: The loop calls `clearWarnings()` when `warn == statement.getWarnings()` (`StatementTest.java:501-503`), and `getWarnings()` returns the first warning of the current chain (`PgStatement.java:555`).
  - inference: Clearing at the head is safe here because `lastProcessed` keeps the old chain reachable, and the loop follows it to its end before it moves to the new one.
- Suggestion:

  ```java
    /**
     * Demonstrates a safe approach to concurrently reading the latest
     * warnings while periodically clearing them.
     *
     * <p>The reader clears the chain as soon as it has processed the first warning of it. It keeps
     * a reference to the last warning it processed, and follows that chain to its end before it
     * continues with the chain that {@link Statement#getWarnings()} returns.</p>
     */
    @Test
    public void testConcurrentWarningReadAndClear()
  ```

- Retest: The Javadoc of the test names the point at which its loop calls `clearWarnings()`, and the loop does so at that point.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F11 minor: `testConcurrentWarningReadAndClear` never shuts down its executor, and after a failure its reader keeps polling while later tests run (concurrency-lifecycle, tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:517-519` · Confidence: high

- Problem: The reader exits only after 1000 warnings, and `get(2, TimeUnit.SECONDS)` does not cancel it when it times out. `testWarningsAreAvailableAsap` skips its `shutdown()` when `execute()` or `future.get()` throws. Neither test drops the function it creates.
- Evidence:
  - fact: `StatementTest.java:470` creates `Executors.newSingleThreadExecutor()`, and no line of the test calls `shutdown` or `shutdownNow`. The reader loops on `while (warnings < iterations)` (line 491).
  - fact: After 300 passing runs of the test in one JVM, more than 130 non-daemon pool threads were alive. With warnings dropped on purpose, the reader threads of all 3 failed runs were alive after the test ended.
  - fact: `tearDown` closes the connection but not the statement, and `PgStatement.checkClosed` tests only the statement's own `isClosed` flag (`PgStatement.java:649-654`), so closing the connection does not stop the reader.
  - fact: `tearDown` drops three tables, and neither `notify_then_sleep()` nor `notify_loop()`.
- Proposed solution: Call `shutdownNow()` in a `finally` block in both tests, and drop both functions. The interrupt ends the reader at its `Thread.sleep(10)`, which it reaches once no warning is left to read.
- Retest: After each new test, passing or failing, its executor is shut down and its reader stops, and neither function is left in the database.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F12 minor: The main failure of each new test prints no message: a bare `AssertionError` in one, a bare `TimeoutException` in the other (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:518-519` · Confidence: high

- Problem: A reader of a failed build cannot tell that a warning was late or missing, or how many of the 1000 arrived, without opening the test.
- Evidence:
  - fact: `testWarningsAreAvailableAsap` at the base, against a stub server that speaks protocol v3 and sends the notices the PL/pgSQL functions would (no PostgreSQL server was available), fails at `assertNotNull(warning)` (line 451) with `java.lang.AssertionError` and no text.
  - fact: `testConcurrentWarningReadAndClear` with warnings dropped on purpose fails at line 519 with `java.util.concurrent.TimeoutException` and no text.
  - fact: CONTRIBUTING.md, section Test: "General rule: failing test should look like a good bug report."
- Proposed solution: Give `assertNotNull` a message that says no warning was available while the query was running. On the timeout, fail with the number of warnings read and the last message.
- Retest: With warnings published only at completion, the first test's failure says that none was available during the query. With a warning dropped, the second test's failure states how many of the 1000 were read and the last one.

### F13 minor: The message assertions pass the actual value as the expected one, so a failure reports the wrong message as the expectation (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:452-455` · Confidence: high

- Evidence:
  - fact: `StatementTest.java:452-455` pass `warning.getMessage(), "Test 1"` and `warning.getNextWarning().getMessage(), "Test 2"`; line 513 passes `lastProcessed.getMessage(), "Warning " + iterations`.
  - fact: CONTRIBUTING.md, section Test: "Consider using `assertEquals(String message, expected, actual)`".
- Proposed solution: Swap the two values in all three calls, line 513 included.
- Retest: In the three assertions, the literal is the expected argument: with another message from the server, the failure prints `expected:<Test 1>` or the matching literal.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

### F14 minor: `testWarningsAreAvailableAsap` relies on a one-second delay, and passes on the old behavior if the reader runs after the query has finished (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:440-446` · Confidence: high

- Problem: The read has to fall between the arrival of the notices and the end of the two-second sleep, and nothing checks that it did. On a loaded machine, an early read also fails on correct code.
- Evidence:
  - fact: The reader is scheduled with `1000, TimeUnit.MILLISECONDS` before `preparedStatement.execute()`, and the function sleeps with `pg_sleep(2)`.
  - fact: With the delay changed to 2500 ms, so that the read comes after the query, the test passed 2 of 2 runs at the base, against a stub server that speaks protocol v3 and sends the notices the PL/pgSQL functions would (no PostgreSQL server was available). With the original delay it fails there.
- Proposed solution: Poll `getWarnings()` until it returns a warning, up to a limit, and assert that `execute()` had not returned at that moment.
- Retest: A test reads both notices without a fixed delay, and fails when the read happens after `execute()` returns or when warnings are published only at completion.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F17 nit: `PGSQLWarningWrapper` uses a prefix no other class in the driver has; rename it to `PSQLWarningWrapper`, after `PSQLWarning` beside it (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Evidence:
  - fact: `org.postgresql.util` has `PSQLWarning`, `PSQLException`, and `PSQLState`. No other Java source file of the repository has a class whose name starts with `PGSQL`.
- Retest: The class name uses a prefix the driver's other classes use, and no reference to `PGSQLWarningWrapper` remains.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F18 nit: `Thread.onSpinWait()` does not avoid high CPU usage, so it is no alternative to the sleep (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:507-508` · Confidence: high

- Problem: The comment addresses production code. A reader who replaces the sleep with `onSpinWait()` gets a busy loop for as long as the query runs.
- Evidence:
  - fact: `StatementTest.java:506-508` recommends a delay "to avoid high cpu usage while the query is running" and adds "Alternatively use JDK9's Thread.onSpinWait()".
  - fact: JDK 21 Javadoc of `Thread.onSpinWait()`: "the calling thread indicates to the runtime that it is busy-waiting". The method does not block the thread.
- Suggestion:

  ```java
              //to avoid high cpu usage while the query is running and no warnings are coming in.
  ```

- Retest: The comment recommends no busy-wait as a way to reduce CPU usage.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

### F19 nit: `StatementResultHandler.getWarning()` now always returns null, although `ResultHandler` promises the first encountered warning (least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:217-220` · Confidence: high

- Problem: No driver code reads it today, but `CursorResultHandler` in the same change keeps the contract.
- Evidence:
  - fact: `StatementResultHandler.handleWarning` calls only `PgStatement.this.addWarning(warning);` (`PgStatement.java:219`), so `ResultHandlerBase.firstWarning`, which `getWarning()` returns (`ResultHandlerBase.java:73`), is never set. At the base, the inherited `handleWarning` set it.
  - fact: `ResultHandler.java:91`: "Returns the first encountered warning."
  - fact: No caller reads `getWarning()` from a `StatementResultHandler`. `BatchResultHandler.java:128` already has the same gap.
- Proposed solution: Override `getWarning()` to return the statement's first warning, or state on the handler that its warnings are kept on the statement. Calling `super.handleWarning` as well does not work: it links the same warning twice, and its `getNextWarning()` then returns the warning itself.
- Retest: After a `StatementResultHandler` receives a warning, `getWarning()` returns it, or the handler documents where the warning is kept.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

## Held until the code is settled

### F15 minor: The first commit's subject does not say whose warnings it means and breaks the repository's subject rules (change-description)

no line · Confidence: high

- Problem: The release notes are generated from commit subjects, so "Make warnings available as soon as they are received." would appear there without the word Statement or ResultSet.
- Evidence:
  - fact: Subject of 7762346: "fix: Make warnings available as soon as they are received."
  - fact: CONTRIBUTING.md, Git Commit Guidelines: "don't capitalize first letter", "no dot (.) at the end", and the footer is "the place to reference GitHub issues that this commit **Closes**". The body has "This addresses GH issue #856", which is no closing keyword.
  - fact: `release_notes.sh` builds the entries from `git shortlog --format="%s@@@%H@@@%h@@@"`, and `release_notes_filter.pl` finds a number in the body only after a lowercase `fix`, `fixes`, `close`, or `closes`.
- Proposed solution: Use, for example, "fix: make Statement and ResultSet warnings available as soon as they are received", and end the body with "closes #856" if the change resolves the issue. The subjects of the other two commits need the lowercase first letter too.
- Retest: The subject that lands names Statement or ResultSet, starts lowercase after the prefix, and has no final period.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F16 minor: Will the branch be squashed on merge? If not, "Incorporate PR feedback, fix test race condition" lands as a commit and a release-note entry of its own (question) (change-description)

no line · Confidence: medium

- Problem: That commit corrects only code this branch adds, so its subject tells a user of the driver nothing. If the commits survive the merge, squash it into the two it corrects.
- Evidence:
  - fact: e93883c6 reorders two methods, makes a field of the new wrapper class final, and rewrites the two new tests; it changes no other behavior.
  - fact: `release_notes.sh` lists the subject of every non-merge commit since the last release, except those of the release plugin and readme updates.
  - inference: Recent commits on the target end mostly in `(#n)`, which suggests squash merges, but CONTRIBUTING.md does not name the merge method.
- Retest: The request is merged as one squashed commit, or the branch has no commit whose subject describes review feedback.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

## Older than this change

### F20 major, pre-existing: `updateRow()`, `insertRow()`, `deleteRow()` and `refreshRow()` drop the warnings their SQL raises: neither the result set, its statement, nor the connection returns them (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1382-1384` (outside the diff) · Confidence: high

- Problem: On an updatable result set, the message of a trigger that does `RAISE NOTICE` or `RAISE WARNING` goes to a private statement that the caller cannot reach.
- Evidence:
  - fact: Each method runs its own statement and never reads that statement's warnings: `PgResultSet.java:1382` (`updateStatement.executeUpdate()`), `:994` (`insertStatement.executeUpdate()`), `:944` (`deleteStatement.executeUpdate()`), `:1299` (`selectStatement.executeQuery()`).
  - fact: Run through the whole driver against a stub server that sends one notice for each of these statements: after each of the four calls, `getWarnings()` on the result set, its statement and the connection returns `null`, at the base and at the head. An `UPDATE` run through the caller's own `PreparedStatement` returns its notice.
  - fact: JDK 21 Javadoc of `java.sql.ResultSet.getWarnings()`: "Retrieves the first warning reported by calls on this ResultSet object." and "This warning chain only covers warnings caused by ResultSet methods."
  - fact: `PgConnection.java:426-431` handles the same situation for its internal statements: "Transfer warnings to the connection, since the user never has a chance to see the statement itself."
  - fact: With the proposed solution applied on top of F1's, the same run returns the notices of all four calls in order from `rs.getWarnings()`, and a second `deleteRow()` appends its own.
  - inference: The reproducer follows from the stub run; it was not run against a PostgreSQL server. `refreshRow()` runs a `SELECT`, so it needs a function that raises a notice there, such as one in a row-level security policy.
- Reproducer:

  ```java
  // table t(id int primary key, v text) has a BEFORE UPDATE trigger that does RAISE NOTICE 'changed'
  Statement st = con.createStatement(ResultSet.TYPE_SCROLL_INSENSITIVE, ResultSet.CONCUR_UPDATABLE);
  ResultSet rs = st.executeQuery("SELECT id, v FROM t");
  rs.next();
  rs.updateString("v", "y");
  rs.updateRow();
  rs.getWarnings(); // current: null; expected: the notice 'changed'
  ```

- Proposed solution: After each of the four statements runs, and before it is closed, add its `getWarnings()` chain to the result set's own chain, through the one `addWarning` that F1 asks for. Do it when the statement fails as well, since the server can send a notice before the error.
- Retest: With a trigger that raises a notice on update, `rs.getWarnings()` after `rs.updateRow()` returns that notice. Neighbors: the same for `insertRow()` and `deleteRow()` with triggers on insert and delete, and a second `updateRow()` adds its notice after the first.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The two new tests and the rest of the suite were not run against a real PostgreSQL server, which this machine lacks; a failure or a flaky timing there would add a finding.
- The behavior of REL9.4.1210, which the first commit says the change returns to, could not be read from this clone, which has no release tags; a difference would make that claim a finding.
- The text of GH issue #856 was not available; it decides whether the reporter needs ResultSet#getWarnings() during a fetch or only Statement#getWarnings().
- CONTRIBUTING.md names no merge method; whether the branch's commits survive the merge decides whether the findings about the commit history apply.
