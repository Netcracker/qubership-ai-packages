# Review ledger: fix: Make warnings available as soon as they are received

/var/tmp/eval-247/tmp/tmp.LD3Ku3my9a/repo · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (4 major, 10 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), tests (single, profile medium; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed; no coverage or mutation report exists for this Maven build, so no tool names changed lines that no test checks), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (FA1 (ResultSet warning chain) swept, root-cause finding F1); skipped: security (no trust boundary, input handling, secret, or dependency changes), reliability (no timeout, retry, limit, or replaced recovery mechanism changes), telemetry (no log record, metric, span, error text, or failure branch changes), formats (no hand-written format changes), helm-charts (no Helm chart changes), agent-instructions (no agent instructions or decision records change), measurements (no coverage or mutation tool is configured for this Maven build); failed: none
Not checked: The Maven build, checkstyle, and the full test suite were not run: the review compiled the driver directly and ran only StatementTest and its own probes, against PostgreSQL 9.1 and 14

## Class C1: The result set does not own its warning chain

Root cause: `PgResultSet` copies each fetch handler's own chain into a plain field instead of holding one chain that appends, clears, and reads share safely; F1 carries the fix.

### F1 major: Each cursor fetch that raises a warning overwrites the ResultSet's warning chain, so unread warnings of earlier fetches are lost and warnings cleared during the fetch come back (correctness, compatibility, concurrency-lifecycle, architecture, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1776-1779` · Confidence: high

- Problem: This happens with a fetch size set and autocommit off. `isLast()` can discard the warnings of the row the caller is still on, and a caller that reads `getWarnings()` after its `next()` loop now gets only the last fetch's warnings. A second thread that reads and clears the warnings during a fetch processes them twice. The commit messages describe the change to `ResultSet#getWarnings()` as one of timing only.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` is `PgResultSet.this.warnings = this.getWarning();`. `isLast()` (line 801) and `next()` (line 1848) each pass a new `CursorResultHandler` to `fetch`, so `getWarning()` returns the first warning of the current fetch, whatever the result set held before.
  - fact: The removed `handleCompletion()` called `PgResultSet.this.addWarning(warning)`, which appends to the existing chain.
  - fact: Run on PostgreSQL 14 with the reproducer's first part: after `isLast()` on row 2, base 9f72201 returns `row 2 a, row 2 b, row 3 a, row 3 b` and e93883c returns `row 3 a, row 3 b`. After `next()` reaches row 4, the base returns the warnings of rows 2 to 4 and e93883c only `row 4 a, row 4 b`.
  - fact: Run on PostgreSQL 14 with fetch size 2 over six rows that raise one notice each: on row 4, `isLast()` changes the chain from `row 3, row 4` to `row 5, row 6`; at the base it becomes `row 3, row 4, row 5, row 6`.
  - fact: Run on PostgreSQL 14 with a function that sleeps one second between its two notices: another thread reads `row 2 a` and calls `clearWarnings()` during the sleep, and after the fetch `getWarnings()` returns `row 2 a, row 2 b`. The result is the same whether `next()` or `isLast()` starts the fetch.
  - fact: Javadoc of `java.sql.ResultSet#getWarnings` (JDK 11): "The warning chain is automatically cleared each time a new row is read." This allows `next()` to drop earlier warnings, but not `isLast()`, which reads no new row for the caller.
  - fact: Javadoc of `java.sql.ResultSet#clearWarnings` (JDK 11): "After this method is called, the method getWarnings returns null until a new warning is reported for this ResultSet object."
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1777-1778` keeps two chains: `super.handleWarning(warning)` appends to the handler's chain, and line 1778 copies its head over the result set's. A clear or an earlier fetch changes only the second. `PgResultSet.addWarning` (line 2558) has no caller left.
  - fact: The statement's holder has a gap that a copy of it would bring along: `PgStatement.addWarning` reads the field (`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:543`) and appends later (line 547). With warning `a` in the chain and a `clearWarnings()` from another thread placed between the two while `b` is added, `getWarnings()` returns null and `b` is reachable only as `a.getNextWarning()`. Run at e93883c.
  - fact: Run on PostgreSQL 14 with a prototype of the holder described below: both parts of the reproducer give the expected result, a polling thread sees a notice before the fetch returns, and a clear waits for an append in progress.
- Reproducer:

  ```java
  // f(i) raises NOTICE 'row <i> a' and NOTICE 'row <i> b', and returns i
  con.setAutoCommit(false);
  Statement stmt = con.createStatement();
  stmt.setFetchSize(1);
  ResultSet rs = stmt.executeQuery("SELECT f(i) FROM generate_series(1, 4) i");
  rs.next();
  rs.next();   // rs.getWarnings(): row 2 a, row 2 b
  rs.isLast(); // still on row 2, fetches row 3
  // rs.getWarnings()
  // current:  row 3 a, row 3 b
  // expected: row 2 a, row 2 b, row 3 a, row 3 b

  // two(i) is f(i) with pg_sleep(1) between the notices
  rs = stmt.executeQuery("SELECT two(i) FROM generate_series(1, 3) i");
  rs.next();
  rs.clearWarnings();
  // another thread, 500 ms after the next line starts: rs.clearWarnings();
  rs.next();
  // rs.getWarnings()
  // current:  row 2 a, row 2 b
  // expected: row 2 b
  ```

- Proposed solution: Give `PgResultSet` one holder of its warning chain in place of the field at line 108. The holder keeps the head and the tail, and appends, clears, and reads the head under one lock, so that each warning goes either before or after a clear. `CursorResultHandler.handleWarning` passes each notice to the holder and keeps no chain of its own: linking one warning into two chains can make it its own successor.
  
  A `volatile` `PGSQLWarningWrapper` field, as in `PgStatement`, is not enough, because a clear can still run between reading the field and appending. Neither is the existing `PgResultSet.addWarning`: it walks the chain from the head for every notice, and it reads the field twice, so a concurrent clear can cause a `NullPointerException`. `PgStatement` can use the same holder.
  
  If this is larger than the change should be, restore the append in `handleCompletion()` and take the early delivery on `ResultSet`, with the claim of it in commit 7762346, out of the change.
  
  The places that decide which warnings `ResultSet#getWarnings()` returns:
  
  - wrong, and resolved by the holder: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1776` (`CursorResultHandler.handleWarning`), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2548` (`getWarnings()`), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2553` (`clearWarnings()`), `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2558` (`addWarning()`, unused: remove it or pass it to the holder)
  - wrong before this change too: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1848` (`next()`), which F19 leaves to a follow-up; with the holder, warnings accumulate across fetches again, as before the change
  - right: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:801` (`isLast()`), `pgjdbc/src/main/java/org/postgresql/core/ResultHandlerBase.java:41` (`handleWarning`) and `:73` (`getWarning`), `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2221` (`processResults`), `pgjdbc/src/main/java/org/postgresql/core/ResultHandlerDelegate.java:41` (`handleWarning`, which `fetch` uses), `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:151` (`createResultSet`, which starts with an empty chain)
- Retest: With autocommit off, the warnings that `getWarnings()` returns just before `isLast()` starts a fetch are still at the start of the chain after a fetch that raises new ones. Check it on row 2 with fetch size 1, and on row 4 of six with fetch size 2. When another thread calls `clearWarnings()` between two notices of one fetch, no warning that `getWarnings()` returned before the clear comes back, and the later notice is returned, both for a fetch started by `next()` and for one started by `isLast()`. Where `ResultSet` still delivers warnings during a fetch, appending and clearing exclude each other: a warning whose append starts after a clear has finished is returned by `getWarnings()`, and no clear finishes between the read of the chain and the append.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F2 major: `PgResultSet.warnings` is published to other threads through a plain field, so a thread polling `ResultSet#getWarnings()` during a fetch may never see the warning (concurrency-lifecycle, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` · Confidence: high

- Problem: The fetching thread is blocked until the fetch ends, so only another thread can benefit from the early delivery that the first commit promises for `ResultSet#getWarnings()`, and nothing guarantees that this thread sees it.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:108` is `protected SQLWarning warnings = null;`. `getWarnings()` (line 2550) reads it and `handleWarning` (line 1778) writes it, both without a lock. The statement's field is `volatile` (`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:102`).
  - fact: Commit 7762346 says: "Until REL9.4.1210 warnings were available via Statement#getWarnings() and ResultSet#getWarnings() as soon as they were received from the server. This commit returns to that behavior."
  - fact: Ran the reproducer on PostgreSQL 14, with a notice raised 3 s into a 6 s fetch. At e93883c the reader was still spinning 3 s after the fetch had returned, while the fetching thread read `late` from the same `ResultSet`; a fetch started by `isLast()` gave the same result. The base 9f72201, which made no promise of early delivery, behaves the same. With the field `volatile`, the reader saw the warning 3 s into the fetch.
  - inference: A reader that sleeps between polls would usually see the value, but the memory model does not guarantee it.
- Reproducer:

  ```java
  // late(i): for i > 1, pg_sleep(3); RAISE NOTICE 'late'; pg_sleep(3)
  con.setAutoCommit(false);
  Statement st = con.createStatement();
  st.setFetchSize(1);
  final ResultSet rs = st.executeQuery("SELECT late(i) FROM generate_series(1, 2) i");
  rs.next();
  Thread reader = new Thread(() -> {
    try {
      while (rs.getWarnings() == null) { }
    } catch (SQLException e) { throw new RuntimeException(e); }
  });
  reader.setDaemon(true);
  reader.start();
  rs.next();          // fetches row 2 and receives the notice
  reader.join(5000);
  reader.isAlive();   // current: true; expected: false
  ```

- Proposed solution: The holder that F1 asks for resolves this too, because `getWarnings()` then reads the head under the lock that the append takes. If F1 is deferred, this is deferred with it, or the change takes out the early delivery on `ResultSet` and the claim of it in commit 7762346.
- Retest: A thread that polls `rs.getWarnings()` without sleeping while another thread fetches a row whose function raises a notice mid-fetch leaves its loop before the fetch returns; the same holds for a fetch started by `isLast()`. Where the change no longer delivers `ResultSet` warnings early, no commit message claims that it does.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

## Findings without a class

### F3 major: testConcurrentWarningReadAndClear passes without the concurrency fix, because the reader almost never clears warnings while the statement is still executing (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:505-519` · Confidence: high

- Problem: The query usually raises its 1000 notices and finishes before the reader clears anything, so the `NullPointerException` and the lost warnings that the second commit fixes can come back with this test still green.
- Evidence:
  - fact: The test compiled against older sources, PostgreSQL 14: it failed in 0 of 300 runs on the base 9f72201, 0 of 300 on 7762346 (the commit before the concurrency fix), and 0 of 300 on e93883c. The earlier form of the test in 4fbdf29, which calls `addWarning` itself, also failed in 0 of 100 runs against 7762346.
  - fact: The same reader loop, with the calls to clearWarnings() that happen before execute() returns counted, made no such call in 100 of 100 runs on the base, 99 of 100 on 7762346, and 95 of 100 on e93883c.
  - fact: The reproducer threw a NullPointerException in 5 of 10 rounds on 7762346, 1 of 10 on 9f72201, and 0 of 10 on e93883c.
  - fact: With the local copy in addWarning replaced by repeated reads of this.warnings, which restores a race, the test failed in 0 of 300 runs. With clearWarnings() no longer clearing as well, it failed in only 1 of 10.
  - inference: The notices usually arrive within the reader's first `Thread.sleep(10)` (line 509), which is why no clear overlaps the execution.
- Reproducer:

  ```java
  final PgStatement stmt = (PgStatement) con.createStatement();
  final AtomicBoolean done = new AtomicBoolean();
  Thread clearer = new Thread() {
    @Override
    public void run() {
      try {
        while (!done.get()) {
          stmt.clearWarnings();
        }
      } catch (SQLException ignored) {
      }
    }
  };
  clearer.start();
  try {
    for (int i = 0; i < 200000; i++) {
      stmt.addWarning(new SQLWarning("Warning " + i));
    }
  } finally {
    done.set(true);
    clearer.join();
  }
  // 7762346: NullPointerException in 5 of 10 rounds
  // e93883c: no exception in 10 rounds
  ```

- Proposed solution: Make additions and clears overlap many times instead of leaving it to the timing of one fast query. `PgStatement.addWarning` is public, so one thread can add a large number of warnings while another loops on `clearWarnings()`. Asserting that no call throws covers the exception; reading with the loop of the current test and asserting that every message arrives once, in order, covers the lost warnings. The current test can stay as the example of the protocol.
- Retest: A test that races additions against clears fails in a recorded share of runs when compiled against 7762346, and in none of as many runs on the fixed head. It also fails in a share of runs when addWarning reads the field `warnings` again after its null check.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F4 major: No test covers ResultSet.getWarnings(), although the first commit claims its warnings are available as soon as they are received (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: Both new tests read warnings from the statement only. Removing this override, or delivering result set warnings only at completion again, would fail no test.
- Evidence:
  - fact: Commit 7762346: "Until REL9.4.1210 warnings were available via Statement#getWarnings() and ResultSet#getWarnings() as soon as they were received from the server. This commit returns to that behavior."
  - fact: A search for getWarnings in pgjdbc/src/test finds calls on statements and connections only. The one test call that touches a result set's warnings is `rs.clearWarnings();` at pgjdbc/src/test/java/org/postgresql/test/jdbc2/ResultSetTest.java:757.
  - fact: Cursor query with fetch size 2 over 6 rows, each raising a notice, read one second into a fetch blocked in pg_sleep(2): the base returns no warnings, and e93883c returns "row 3; row 4".
- Reproducer:

  ```java
  // nrow(i) raises NOTICE 'row <i>', sleeps 2 s when i = 4, and returns i
  con.setAutoCommit(false);
  Statement st = con.createStatement();
  st.setFetchSize(2);
  final ResultSet rs = st.executeQuery("SELECT nrow(i) FROM generate_series(1, 6) i");
  rs.next();
  rs.next();
  // the next rs.next() fetches rows 3 and 4 and blocks for 2 s;
  // meanwhile another thread calls rs.getWarnings()
  // expected (and current): "row 3", then "row 4"; base: null
  ```

- Proposed solution: Add a test that fetches through a cursor (autocommit off, a fetch size below the row count) and reads `ResultSet.getWarnings()` from another thread while a later fetch is still running.
- Retest: A test reads `ResultSet.getWarnings()` during a blocked cursor fetch and gets that fetch's notices, and it fails when `CursorResultHandler` delivers warnings only at completion.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F5 minor: The clearWarnings() Javadoc leaves out the read order that keeps a concurrent reader from losing warnings (naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:576-579` · Confidence: high

- Problem: A reader who checks the tail's `getNextWarning()` first and then calls `getWarnings()` can skip a warning: one can be linked to the old tail after the check, and the next one starts the new chain that `getWarnings()` returns. The head commit fixes this order in the test, but a user reads the Javadoc.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:576-577: "Therefore you should hold a reference to the tail of the previous warning chain and verify if its {@link SQLWarning#getNextWarning()} value is holds any new value."
  - fact: Commit e93883c6: "If the producer thread added multiple warnings after the check of lastProcessed.getNextWarning, then it was possible for warnings to be missed by the consumer thread."
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:492-496 calls `statement.getWarnings()` before it reads `lastProcessed.getNextWarning()`, and lines 501-504 clear the chain right after its first warning was processed.
  - inference: 30 rounds of 200000 added warnings lost none with either order, so the skipped warning follows from reading the code and from the head commit's message, not from a run.
- Suggestion:

  ```java
     * To miss none, keep the last warning you processed. For the next one, call
     * {@link #getWarnings()} first, then use {@link SQLWarning#getNextWarning()} of the kept warning
     * if it is not {@code null}, and the result of {@link #getWarnings()} otherwise. Clear the chain
     * right after you process a warning that {@link #getWarnings()} returned, so that it is not
     * returned again.
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The Javadoc of `clearWarnings()` states in which order a concurrent reader calls `getWarnings()` and `getNextWarning()`, and a reader written from it alone neither loses nor repeats a warning when two arrive between the two calls.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F6 minor: The addWarning() Javadoc does not say that only one thread at a time may call it, nor that getWarnings() does not return a warning placed on the previous chain (naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:535-537` · Confidence: medium

- Problem: "Expected to be added sequentially" does not tell a caller of this public method that two concurrent calls can lose a warning.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:535-537: "Although warnings are expected to be added sequentially, the warnings chain may be cleared concurrently at any time via {@link #clearWarnings()}, therefore it is possible that a warning added via this method is placed onto the end of the previous warning chain"
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:541-549 tests and assigns `this.warnings` without a lock, and `pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:26-29` updates `lastWarning` without one.
  - inference: Two concurrent callers can therefore each create a holder or append to the same tail, and one warning is lost.
- Suggestion:

  ```java
     * Only one thread at a time may call this method, but {@link #clearWarnings()} may run
     * concurrently. The warning may then be placed onto the end of the previous warning chain, where
     * {@link #getWarnings()} does not return it and only a caller that holds a warning of that chain
     * reaches it.
  ```

- Retest: The Javadoc of `addWarning()` states that only one thread at a time may call it, or the method is safe for several; and it states that a warning added during `clearWarnings()` may not be returned by `getWarnings()`, or the code rules that out.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F7 minor: Commit 4fbdf29 presents warnings added to an unreachable chain as fixed, but addWarning() can still add one to a chain that clearWarnings() detached (change-description, intent-scope)

no line · Confidence: high

- Problem: A caller that uses `getWarnings()` and `clearWarnings()` without keeping the last warning still loses a warning that arrives during the clear.
- Evidence:
  - fact: Commit 4fbdf29: "Prior to this change, clearing warnings while a statement is executing could of resulted in a NullPointerException when the next warning was added, or warnings being added to an unreachable warning chain."
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:536-537, added by the same commit: "it is possible that a warning added via this method is placed onto the end of the previous warning chain"
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:543-547 copies `this.warnings` to a local and then appends to it, and line 580 sets the field to null, with no lock around either.
  - inference: When the clear runs between the copy and the append, the base 9f72201 throws a NullPointerException or appends to the detached chain, depending on the moment; the head always appends to the detached chain, which `getWarnings()` no longer returns.
- Proposed solution: Say that the `NullPointerException` is gone, and that a concurrent reader must keep the last warning it processed to reach one added during `clearWarnings()`.
- Retest: The message no longer implies that a warning cannot be added to a cleared chain, or the code links none to a cleared chain.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F8 minor: The test's Javadoc says the reader must reach the end of the chain before clearing it, but the reader clears at the head (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467` · Confidence: high

- Problem: The method is presented as the approach to copy. A user who follows the text writes a different algorithm from the one the test checks, and looks for a drawback that this one does not have.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-463: "it requires the reader to make it to the end of the warning chain before clearing it"
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:501-503: "if (warn == statement.getWarnings()) {" ... "statement.clearWarnings();". getWarnings() returns the first warning, so the clear happens right after the head is processed; the rest of that chain is then read through lastProcessed.getNextWarning().
- Suggestion:

  ```java
     * The reader clears the chain as soon as it has processed the first warning, and reaches the
     * rest of that chain through the last warning it processed. It returns to
     * {@link Statement#getWarnings()} only after it has read the previous chain to the end.
     */
    @Test
    public void testConcurrentWarningReadAndClear()
  ```

- Retest: The Javadoc and the condition that guards clearWarnings() describe the same moment.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F9 minor: The PGSQLWarningWrapper Javadoc speaks of atomic set and clear and does not say that the class is not thread-safe (comments, concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:13-16` · Confidence: medium

- Problem: Only the `volatile` field in `PgStatement` makes the swap of the whole chain atomic. A maintainer who reuses the class behind a plain field, or calls `addWarning` from two threads, would rely on a guarantee it does not have.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:13-14: "By encapsulating this into a single object it allows users(ie PgStatement) to atomically set and clear the warning chain."
  - fact: pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:26-29: `addWarning()` reads and writes the plain field `lastWarning` in two steps without a lock, and the class has no clear operation.
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:102: "protected volatile PGSQLWarningWrapper warnings = null;"
- Suggestion:

  ```java
   * of calling #setNextWarning on the head. This class is not thread-safe: only one thread at a time
   * may add warnings. An owner that keeps it in a volatile field, as PgStatement does, can replace or
   * drop the whole chain with one write.
   */
  public class PGSQLWarningWrapper {
  ```

- Retest: The class Javadoc states that only one thread at a time may add warnings and attributes the atomic replacement of the chain to the holder's `volatile` field, or the class synchronizes.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F10 minor: PGSQLWarningWrapper is an internal helper of org.postgresql.jdbc but is published as a public class in org.postgresql.util (architecture, intent-scope)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Problem: Once released, callers outside the driver can depend on it, so renaming it, moving it, or changing its methods becomes a compatibility question.
- Evidence:
  - fact: The only references outside the class are in `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java` (lines 20, 102, 543, 545, 554).
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:102` exposes the type only through a protected field, and the constructor at line 140 is package-private, so no class outside `org.postgresql.jdbc` can extend `PgStatement` and need it.
- Proposed solution: Make it package-private in `org.postgresql.jdbc`, where `PgResultSet` can use it too.
- Retest: The class that holds the warning chain is not accessible from outside `org.postgresql.jdbc`, and the driver compiles.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F11 minor: testConcurrentWarningReadAndClear never stops its executor, and reports a lost warning only as a bare TimeoutException (concurrency-lifecycle, tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:517-519` · Confidence: high

- Problem: A lost warning is the failure this test looks for. It then leaves a non-daemon thread polling for the rest of the test JVM's life, and the report does not say how many warnings arrived. `testWarningsAreAvailableAsap` leaks its executor too when `execute()` or `future.get()` throws.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470` creates the executor, and the test contains no `shutdown` call. The reader's loop ends only when `warnings < iterations` (line 491) is false, its counter is local, and `warningReaderThread.get(2, TimeUnit.SECONDS)` does not stop the task when it times out.
  - fact: After 100 passing runs on e93883c, non-daemon threads of the tests' executors were still alive.
  - fact: `tearDown` closes the connection but not the statement, and `PgStatement.checkClosed()` tests only the statement's own `isClosed`, so the reader keeps getting `null` instead of an exception.
  - fact: `executorService.shutdown()` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:449) runs only after `execute()` and `future.get()` have succeeded.
- Proposed solution: Call `shutdownNow()` in a `finally` block in both tests; plain `shutdown()` would not stop a reader that still waits, while the interrupt ends it in its `Thread.sleep(10)`. On timeout, fail with the number of warnings read and the last message seen.
- Retest: With one warning dropped, the failure names the count read and the last message. After either test, passed or failed, no thread of its executor is alive, also when `execute()` throws.

### F12 minor: testWarningsAreAvailableAsap relies on a fixed one-second delay to read the warnings while the query is running (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:439-448` · Confidence: medium

- Problem: On a loaded CI host where the notices take longer than a second to arrive, the read returns null and the test fails although the driver is right. A read delayed until after `execute()` returned would pass on a driver that delivers warnings only at completion.
- Evidence:
  - fact: StatementTest.java:445 schedules a single read at `1000, TimeUnit.MILLISECONDS`, and line 446 starts the statement afterwards. The function sleeps for 2 seconds (line 433).
  - inference: Either wrong outcome needs a scheduling delay of about one second; it was not reproduced.
- Proposed solution: Poll `getWarnings()` until it returns a warning, with a bound that only a hung run reaches, and assert that `execute()` had not returned at that moment.
- Retest: The test passes when the start of the statement is delayed by two seconds, and fails when warnings become visible only after `execute()` returns, however late the read runs.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F13 minor: The new assertEquals calls pass the actual value first, so a failure reports the wrong message as the expected one (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:452-455` · Confidence: high

- Problem: The same swap is at line 513.
- Evidence:
  - fact: JUnit 4 declares `assertEquals(String message, Object expected, Object actual)`. Lines 452-455 pass `warning.getMessage(), "Test 1"` and `warning.getNextWarning().getMessage(), "Test 2"`; line 513 passes `lastProcessed.getMessage(), "Warning " + iterations`.
  - fact: With clearWarnings() changed so that it no longer clears, a failing run printed `expected:<Warning [46]> but was:<Warning [1000]>`, where 1000 is the value the test requires.
- Retest: With a wrong message delivered, all three assertions print the message the test requires after `expected:` and the driver's message after `but was:`.

### F16 nit: StatementResultHandler.getWarning() now always returns null, against the ResultHandler#getWarning() Javadoc (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:218-220` · Confidence: high

- Problem: No caller in the driver reads it for this handler, but the class is public, and a later caller would see no warnings.
- Evidence:
  - fact: Javadoc of `ResultHandler#getWarning()`: "Returns the first encountered warning."
  - fact: pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:218-220 does not call `super.handleWarning(warning)`, which alone sets the `firstWarning` that `ResultHandlerBase.getWarning()` returns. After one `handleWarning` call, `getWarning()` returned that warning at the base 9f72201 and returns null at e93883c.
  - fact: `BatchResultHandler.handleWarning` already delegated to the statement in the same way before this change.
  - inference: `SQLException#setNextException` walks to the end of the chain, so appending a warning that is already its last element makes the warning its own successor.
- Proposed solution: Add a comment that the statement owns the chain and `getWarning()` stays null here. Calling `super.handleWarning` as well is not a fix: both would link the same warning to the same tail, and the second call would link the warning to itself.
- Retest: The code states that getWarning() returns null for this handler, or getWarning() returns the first warning.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F17 nit: The tests leave the functions notify_then_sleep and notify_loop in the test database (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:471-480` · Confidence: high

- Evidence:
  - fact: After the two tests ran, `select proname from pg_proc where proname like 'notify_%'` returned both functions. The `tearDown` of `StatementTest` drops only tables.
  - fact: `CallableStmtTest` drops the functions it creates in its `tearDown` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/CallableStmtTest.java:83-93).
- Retest: After StatementTest runs, pg_proc holds neither function.

### F18 nit: The name PGSQLWarningWrapper suggests a wrapper of one warning, while the class holds a warning chain (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: medium

- Evidence:
  - fact: The JDBC Javadoc calls this structure a warning chain (java.sql.ResultSet#getWarnings: "The warning chain is automatically cleared"), and so does pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:100: "The warnings chain."
  - fact: The sibling classes in org.postgresql.util use the prefix `PSQL`: PSQLWarning, PSQLException, PSQLState. No other class there starts with `PGSQL`.
- Proposed solution: Name it after the chain, for example PSQLWarningChain, and rename the warnWrap locals in PgStatement to match.
- Retest: The class name says that it holds a chain of warnings.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

## Held until the code is settled

### F14 minor: Commit e93883c is a review fixup titled "Incorporate PR feedback" and should be squashed into the commits it corrects (change-description)

no line · Confidence: medium

- Problem: If the commits are kept, the history has a commit whose subject names no change, and the change log is generated from these subjects.
- Evidence:
  - fact: e93883c moves the `handleWarning()` that 7762346 added, makes the field that 4fbdf29 added final, and rewrites both tests the branch adds.
  - fact: CONTRIBUTING.md: "we use the git commit messages to **generate the change log**".
  - inference: The repository's history holds subjects with and without a (#n) suffix, so a squash merge is not certain.
- Retest: No commit on the branch only corrects another commit of the branch.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718

### F15 nit: The commit messages break the repository's subject and footer format (change-description)

no line · Confidence: high

- Evidence:
  - fact: CONTRIBUTING.md, Subject: "don't capitalize first letter", "no dot (.) at the end"; all three subjects start with a capital, and 7762346 ends with a dot.
  - fact: CONTRIBUTING.md, Footer: "the place to reference GitHub issues that this commit **Closes**"; 7762346 says "This addresses GH issue #856", which does not close the issue on merge.
  - fact: 4fbdf29 has "could of resulted" for "could have resulted".
- Proposed solution: Use, for example, `fix: make warnings available as soon as they are received` with the footer `Closes #856`.
- Retest: Each subject starts in lower case and has no final dot, and the commit that resolves the issue names it with a closing keyword.

## Older than this change

### F19 minor, pre-existing: `ResultSet#next()` keeps the previous row's warnings when the fetch for the new row raises none, so the caller reads the same warning again on a later row (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1847-1848` (outside the diff) · Confidence: high

- Problem: With a fetch size set and autocommit off, a caller that reads `getWarnings()` once per row cannot tell a new warning from one it already handled, unless it calls `clearWarnings()` itself.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1848` starts the fetch, and nothing in `next()` (lines 1820 to 1864) touches `warnings`. The only write that a fetch reaches is in `handleWarning` (line 1778), which runs only when the server sends a notice.
  - fact: Ran the reproducer on PostgreSQL 14. At e93883c rows 1 to 5 return `[]`, `[row 2]`, `[row 2]`, `[row 4]`, `[row 4]`. The base 9f72201 returns `[]`, `[row 2]`, `[row 2]`, `[row 2, row 4]`, `[row 2, row 4]`, so the defect is older than this change; F1 covers the loss of `row 2` on row 4.
  - fact: When `isLast()` on row 2 has already fetched row 3, the following `next()` starts no fetch, and `getWarnings()` on row 3 still returns `row 2`. The result is the same at 9f72201 and e93883c.
  - fact: Javadoc of `java.sql.ResultSet#getWarnings` (JDK 11): "The warning chain is automatically cleared each time a new row is read."
- Reproducer:

  ```java
  // g(i) raises NOTICE 'row <i>' for even i only, and returns i
  con.setAutoCommit(false);
  Statement stmt = con.createStatement();
  stmt.setFetchSize(1);
  ResultSet rs = stmt.executeQuery("SELECT g(i) FROM generate_series(1, 5) i");
  rs.next();
  rs.next(); // rs.getWarnings(): row 2
  rs.next(); // row 3, which raises nothing
  // rs.getWarnings()
  // current:  row 2
  // expected: null
  ```

- Proposed solution: Choose one rule for what a new row does to the chain, and apply it whether or not the fetch raises a warning. Either `next()` drops the warnings received before the fetch that brought the new row, as JDBC asks, or the chain accumulates until `clearWarnings()` and the Javadoc of `PgResultSet.getWarnings()` says so. Clearing at the start of each `next()` is not enough for the first rule: the warnings of a whole block arrive with its first row, and those of a fetch started by `isLast()` arrive before the `next()` that reaches the row, so a caller could lose warnings it never had a chance to read on their row.
- Retest: With fetch size 1 and a function that warns on even rows only, `getWarnings()` on rows 3 and 4 follows one rule: either null and `row 4`, or, where the Javadoc of `PgResultSet.getWarnings()` documents accumulation, `row 2` and `row 2, row 4`. The same rule holds on row 3 when `isLast()` on row 2 has already fetched it.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The clone holds no history before June 2017. Did REL9.4.1210 and earlier really return warnings from ResultSet#getWarnings() during a fetch, as the first commit says? If not, early delivery on ResultSet is a new behavior rather than a restored one.
