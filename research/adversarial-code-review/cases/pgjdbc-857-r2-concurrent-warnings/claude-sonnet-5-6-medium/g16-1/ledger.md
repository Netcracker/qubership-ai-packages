# Review ledger: Make warnings available as soon as received; support concurrent read/clear

 · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (2 major, 8 minor, 2 nit)
Axes run: concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), measurements (JaCoCo coverage of the head: 3744 tests, 0 failures, 5 skipped, 16/18 changed executable lines and 4/4 branches covered; no mutation tool in the build), family-sweep (ResultSet warning chain swept, root-cause finding F1); skipped: security (no trust boundary, input handling, secrets, or dependency changes), formats (no hand-written format changes), helm-charts (no Helm chart), agent-instructions (no instruction or decision record file changes); failed: none

## Class C1: ResultSet warnings lack the statement's concurrent chain holder

Root cause: F1: the cursor-fetch handler publishes its private per-fetch chain into a plain field instead of appending to one thread-safe chain that the result set owns.

### F1 major: `ResultSet.getWarnings()` loses the warnings of earlier cursor fetches and brings back cleared ones, because each `CursorResultHandler` assigns its own chain to `ResultSet.warnings`. (concurrency-lifecycle,correctness,change-reach,compatibility,tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: With autocommit off and a fetch size, the first warning of each fetch replaces what earlier fetches left there. After `clearWarnings()` during a fetch, the next warning of that fetch publishes the handler's old head again, cleared warnings included. No test runs this handler.
- Evidence:
  - fact: `PgResultSet.java:1777-1778`: `super.handleWarning(warning);` `PgResultSet.this.warnings = this.getWarning();`. A new `CursorResultHandler` is built for every fetch (lines 801 and 1848). The removed `handleCompletion` called `PgResultSet.this.addWarning(warning)`, which appends.
  - fact: Run with fetch size 1 over three rows that each raise a notice: `rs.getWarnings()` is [w3] at e93883c6 and [w2, w3] at 9f722014. With fetch size 2 over six rows: [w5, w6] against [w3, w4, w5, w6].
  - fact: Run with a fetch that raises w3, sleeps, then raises w4: another thread reads [w3] and calls `rs.clearWarnings()`; after `next()` returns, `rs.getWarnings()` is [w3, w4].
  - fact: JaCoCo over the full suite (3744 tests) reports lines 1777-1778 as not executed.
  - fact: The JDBC contract of `ResultSet#getWarnings` says "The warning chain is automatically cleared each time a new row is read". The driver does that at neither revision: a later fetch without warnings keeps the old chain. So the loss above is a regression from 9f722014, not the specified clearing.
  - fact: The chain has no single owner: `ResultHandlerBase.handleWarning` (`core/ResultHandlerBase.java:41-48`) builds one per handler, `CursorResultHandler.handleWarning` assigns that chain's head to `warnings` (`jdbc/PgResultSet.java:108`), `getWarnings()` (line 2548) returns the field, and `clearWarnings()` (line 2553) only sets it to null. A new handler is built for each fetch (lines 801 and 1848).
  - fact: `PgResultSet.addWarning` (`PgResultSet.java:2558-2564`), which appends to the field, has no caller in the repository at e93883c6.
  - fact: At 9f722014 `handleCompletion` appended each fetch's chain after the fetch's messages had been read, so chains accumulated across fetches and a later fetch did not restore a cleared chain.
  - fact: Run at e93883c6 with fetch size 1 over four rows that each raise a notice, calling `rs.isLast()` after each `next()` so that `isLast()` does the later fetches: `rs.getWarnings()` is [w4].
- Reproducer:

  ```java
  // function w(i): RAISE NOTICE 'w%', i; RETURN i
  con.setAutoCommit(false);
  Statement s = con.createStatement();
  s.setFetchSize(1);
  ResultSet rs = s.executeQuery("select w(i) from generate_series(1,3) i");
  while (rs.next()) { }
  rs.getWarnings(); // e93883c6: w3; expected: w2, w3
  ```

- Proposed solution: Give the result set's chain one owner: a `volatile PGSQLWarningWrapper` field in `PgResultSet`, with `addWarning` as its only writer apart from `clearWarnings()`. `addWarning` reads the field into a local once, then creates the holder or appends to it in constant time. `CursorResultHandler.handleWarning` only calls `addWarning`, without `super.handleWarning`, so no per-fetch chain exists. `getWarnings()` returns the holder's first warning, and `clearWarnings()` drops the holder.
  
  Calling the current `addWarning` for every warning is not enough: `setNextWarning` on the head walks the whole chain each time (quadratic for a notice per row), and the method reads the field again after its null check, so a concurrent clear can cause a `NullPointerException`. The field is `protected` today and can become private: the constructor of `PgResultSet` is package-private and no class in the repository extends it. Add a test that fetches in several round trips, each raising a notice.
  
  Sites, under `pgjdbc/src/main/java/org/postgresql/`:
  - Change: `jdbc/PgResultSet.java:108` (field), `:1776` (`CursorResultHandler.handleWarning`), `:2548` (`getWarnings`), `:2553` (`clearWarnings`), `:2558` (`addWarning`).
  - Callers that keep building a handler per fetch: `jdbc/PgResultSet.java:801` (`isLast`), `:1848` (`next`).
  - Right as they are: `core/v3/QueryExecutorImpl.java:2219` (notice dispatch), `core/ResultHandlerDelegate.java:41` (wrapper used by `fetch`), `core/ResultHandlerBase.java:41` (no longer used for this chain), `jdbc/PgStatement.java:151` (a new result set starts with no warnings), `jdbc/PgStatement.java:218` and `jdbc/BatchResultHandler.java:128` (execution warnings go to the statement), `jdbc/PgConnection.java:426` (refcursor execution warnings go to the connection).
- Retest: A test with autocommit off and fetch size 1 over three rows that each raise a notice asserts that `rs.getWarnings()` holds the notices of rows 2 and 3, in order, after the last row; it fails at e93883c6. Neighbors: the same when `rs.isLast()` triggers the fetches; a chain obtained from `getWarnings()` between two `next()` calls gains the later notice; with a fetch that raises w3, sleeps, then raises w4, `clearWarnings()` between them leaves only w4. The field that carries the chain to readers is `volatile` or locked on both sides.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F3 minor: `ResultSet.warnings` is written by the fetching thread and read by other threads without `volatile` or a lock, so a warning is not guaranteed to be visible during a long fetch. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` · Confidence: high

- Problem: A thread polling `rs.getWarnings()` during a fetch may keep seeing `null` or a stale head.
- Evidence:
  - fact: `PgResultSet.java:108` is `protected SQLWarning warnings = null;`, read by `getWarnings()` and set to null by `clearWarnings()` with no synchronization. `PgStatement.warnings` became `volatile` in this change.
  - inference: The Java memory model gives no happens-before edge between the write at line 1778 and a concurrent `getWarnings()`.
- Proposed solution: F1's fix covers this: the field that holds the chain there is `volatile`. If F1's fix is deferred, this is deferred with it.
- Retest: Every field that carries the ResultSet warning chain from the fetching thread to a reader is `volatile`, or guarded by one lock on both sides.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

## Findings without a class

### F2 major: `testConcurrentWarningReadAndClear` passes without the thread-safety fix it is meant to check. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:491-511` · Confidence: high

- Problem: A regression of the concurrent read/clear fix would leave the test green.
- Evidence:
  - fact: With `PgStatement` and `PgResultSet` as at 7762346 (before the concurrency fix) the test passed 500 of 500 runs; with those of 9f722014, 50 of 50; at e93883c6, 200 of 200.
  - fact: Calling `addWarning` in a loop while another thread calls `clearWarnings()` threw `NullPointerException` in 5 of 20 runs with the 7762346 code and in none of 20 at e93883c6.
  - inference: The test makes `clearWarnings()` run only from the reader, and nothing orders or repeats the window between the null check and the append in `addWarning` often enough to hit it.
- Reproducer:

  ```java
  // final PgStatement s; thread 2: while (!stop) s.clearWarnings();
  for (int i = 0; i < 200000; i++) {
    s.addWarning(new SQLWarning("x")); // 7762346: NullPointerException in some runs; expected: never
  }
  ```

- Proposed solution: Add coverage that hits the race without depending on server timing, such as many repetitions of `addWarning` on one thread against `clearWarnings()` on another.
- Retest: A test fails (NullPointerException or a lost warning) in a recorded share of runs with `addWarning`/`clearWarnings` as in 7762346, and passes in as many runs on the fix.

### F4 minor: The `clearWarnings()` Javadoc does not say when to re-check the old chain, so a caller who follows it can still lose warnings. (concurrency-lifecycle,naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:572-579` · Confidence: high

- Problem: The executing thread may append to the old chain after a single check made right after the clear. The text also has `value is holds`, and `#clearWarnings()` renders literally.
- Evidence:
  - fact: `PgStatement.java:543-547` copies `this.warnings` to a local and then appends to it, so an append can follow `warnings = null`.
  - fact: Commit e93883c fixes this ordering in the test: the reader calls `statement.getWarnings()` before `lastProcessed.getNextWarning()`.
  - inference: A caller that sees a null `getNextWarning()` right after clearing and drops the reference misses a warning appended just after.
- Suggestion:

  ```java
    /**
     * Clears the warning chain.<p>
     * Clearing warnings while the query is executing is safe, but a warning that arrives around this
     * call may be linked to the old chain, which {@link #getWarnings()} no longer returns. To see it,
     * keep the last warning you processed, and on each poll call {@code getWarnings()} first and only
     * then {@link SQLWarning#getNextWarning()} on the kept warning. Keep doing so until
     * {@code getWarnings()} returns a new chain or the execution has finished.
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The Javadoc says that the old chain is read after `getWarnings()`, and is re-read until a new chain appears or execution ends.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F5 minor: `PGSQLWarningWrapper` is added as a public class in `org.postgresql.util`, although only `PgStatement` uses it. (intent-scope)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Problem: Once released, this implementation detail is API that the driver has to keep; the package also holds types applications use, such as `PGobject` and `PSQLException`.
- Evidence:
  - fact: `public class PGSQLWarningWrapper` has a public constructor and public methods; in `pgjdbc/src/main/java` its only user is `org/postgresql/jdbc/PgStatement.java`.
  - fact: `PgStatement`'s only constructor is package-private, so the `protected volatile PGSQLWarningWrapper warnings` field needs no public type.
- Proposed solution: Make the class package-private in `org.postgresql.jdbc`, next to `PgStatement`.
- Retest: No public class holds the warning chain, in `org.postgresql.util` or elsewhere.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F6 minor: `PGSQLWarningWrapper` does not document that only one thread may call `addWarning` while others read. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:10-16` · Confidence: high

- Problem: The object is shared between the executing thread and readers, and a second writer would lose warnings.
- Evidence:
  - fact: `PGSQLWarningWrapper.java:19` `private SQLWarning lastWarning;` is neither volatile nor locked; the class comment (lines 11-14) speaks only of setting and clearing the chain atomically.
- Proposed solution: Say in the class comment that `addWarning` is confined to one writing thread and that `getFirstWarning` may be called from any thread.
- Retest: The class comment names which methods may be called from which threads.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F7 minor: The test's Javadoc says the reader must reach the end of the warning chain before clearing it, but the code clears as soon as it has processed the head. (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467` · Confidence: high

- Problem: The test is presented as the pattern to copy, and the stated drawback describes a different algorithm.
- Evidence:
  - fact: The loop clears on `if (warn == statement.getWarnings())` (line 501), and `getWarnings()` returns the head of the chain (`warnWrap.getFirstWarning()`).
- Proposed solution: Describe what the loop does: it clears after processing the first warning of a chain, then follows the old chain through `getNextWarning()` while newer warnings start a new one.
- Retest: The comment's account of when the chain is cleared matches the condition in the loop.
- Introduced by: 4fbdf295e9d5fe9ce064a11cf1b77cc88edc86e1

### F8 minor: `testWarningsAreAvailableAsap` decides "during execution" by a fixed 1000 ms delay. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:440-446` · Confidence: medium

- Problem: On a loaded host the read can run before the notices arrive and fail a correct driver, or run after the 2 s statement has finished and pass a driver that delivers warnings only at completion.
- Evidence:
  - fact: `getWarnings()` is read once, 1000 ms after scheduling, against `pg_sleep(2)`; nothing checks that `execute()` is still running.
  - inference: A scheduling delay of about 1 s in either direction would change the verdict.
- Proposed solution: Poll `getWarnings()` with a bounded wait while `execute()` runs, and hold the statement on a server-side step that the test releases only after the read, such as an advisory lock.
- Retest: The test reads the warning while the statement is provably still running, with no fixed delay deciding the result, and fails with the main sources of 9f722014.
- Introduced by: 7762346fdd23b63fb92ba9b8e7055e596484074a

### F9 minor: The new tests do not shut down their executors on every path; a failing concurrent test leaves its reader thread polling for the rest of the test JVM. (concurrency-lifecycle,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470` · Confidence: high

- Evidence:
  - fact: `StatementTest.java:470` creates `Executors.newSingleThreadExecutor()` and the method never shuts it down; `get(2, TimeUnit.SECONDS)` at line 519 does not cancel the task.
  - fact: `testWarningsAreAvailableAsap` calls `executorService.shutdown()` only after `execute()` and `future.get()` succeed.
  - inference: If a warning is lost, `while (warnings < iterations)` never ends, since closing the connection does not mark the statement closed.
- Proposed solution: Call `shutdownNow()` in a `finally` block in both tests.
- Retest: Both tests stop their executor on every exit path, including a timed-out `get`.

### F11 nit: The new warning assertions pass the actual value as `expected`, so a failure reports the two swapped. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:452-455` · Confidence: high

- Evidence:
  - fact: `StatementTest.java:452-455` call `assertEquals(message, warning.getMessage(), "Test 1")` and the same for `"Test 2"`; JUnit 4 takes `(message, expected, actual)`. Line 513 is swapped too.
- Proposed solution: Swap the arguments at line 513 as well.
- Retest: In all three assertions the literal is the expected argument.

### F12 nit: The new tests leave the functions `notify_then_sleep` and `notify_loop` in the test database. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:427-436` · Confidence: high

- Evidence:
  - fact: Both tests run `CREATE OR REPLACE FUNCTION`; neither they nor `tearDown` drop the function.
- Proposed solution: Drop each function after its test, or create it in `pg_temp`.
- Retest: After the two tests, `pg_proc` holds neither function.

## Held until the code is settled

### F10 minor: Squash `fix: Incorporate PR feedback, fix test race condition` into the commit it corrects. (change-description)

no line · Confidence: high

- Problem: The changelog is built from commit subjects, so a review fixup of code added in this branch would appear in the release notes as a fix of its own.
- Evidence:
  - fact: CONTRIBUTING.md: "we use the git commit messages to **generate the change log**"; `release_notes.sh` runs `git shortlog` over every non-merge commit subject.
  - fact: e93883c changes only code and tests that the two earlier commits of this branch added or rewrote.
- Retest: No commit of the branch is only review feedback on another commit of the branch.
- Introduced by: e93883c6f074ce24c2646ee875db8bf2ce070718
