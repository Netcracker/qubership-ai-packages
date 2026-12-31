# Review ledger: Make statement and result set warnings available as soon as they are received

/var/tmp/eval-247/tmp/tmp.BWjwYKkrmo/repo · revision e93883c6f074ce24c2646ee875db8bf2ce070718

Result: REQUEST_CHANGES (2 major, 7 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 173 lines (0%), scanned only: 0, shards/unread.md; no coverage or mutation tool), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 65 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), family-sweep (swept FAM1 (ResultSet warning publication), root-cause finding F1); skipped: security (no trust boundary, input handling, secret, or dependency changes), formats (no hand-written format changes), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changes), measurements (Maven build with no coverage or mutation tool configured, mvn not installed, cribro not available); failed: none
Not checked: Nothing was run against a PostgreSQL server: the two new tests and the rest of StatementTest did not run, so notice timing and cursor fetches against a real backend are unverified; The text of issue #856 and the REL9.4.1210 release were not available, so the claim that the old behavior is restored was compared only with the base commit

## Class C1: ResultSet warnings did not get the streaming, thread-safe chain that Statement got

Root cause: The ResultSet's warning chain has no single owner: each fetch handler builds its own and overwrites the ResultSet's non-volatile field with it, instead of appending to one chain that the ResultSet publishes to other threads.

### F1 major: Each cursor fetch that raises a warning replaces the ResultSet's warning chain, so warnings from earlier fetches are lost and cleared warnings come back. (concurrency-lifecycle,correctness,change-description,compatibility,tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1775-1779` · Confidence: high

- Problem: This affects a ResultSet read with a fetch size. The ResultSet and each fetch's handler both keep a chain, and the handler's replaces the ResultSet's, whether next() or isLast() ran the fetch. A caller who holds an earlier head never reaches the later warnings through getNextWarning(). A clearWarnings() call during a fetch is undone by the next warning of that fetch. No added test reads ResultSet.getWarnings().
- Evidence:
  - fact: `PgResultSet.java:1777-1778`: `super.handleWarning(warning);` then `PgResultSet.this.warnings = this.getWarning();`. `PgResultSet.java:801` (`isLast()`) and `:1848` (`next()`) each pass `new CursorResultHandler()` to `fetch()`. `addWarning` (`:2558`), which appends to the existing chain, has no caller at the head.
  - fact: At the base, `CursorResultHandler.handleCompletion` called `PgResultSet.this.addWarning(warning)`, which appends to the existing chain.
  - fact: Run against a stand-in server speaking the PostgreSQL protocol (autocommit off, fetch size 1, one NOTICE per fetch): after the third row the base gives `[fetch 2] [fetch 3]` and the head `[fetch 3]`.
  - fact: Driving two handlers on one ResultSet: a warning, `clearWarnings()`, then a second warning from the same handler leaves both in `getWarnings()`.
  - fact: Driving `next()` and `isLast()` with a stand-in QueryExecutor that raises one warning per fetch: after the second `next()` fetch `getWarnings()` holds only `fetch2-a`, and `getNextWarning()` on the previously returned head is null; `next()` then `isLast()` also leaves only `fetch2-a`. With `clearWarnings()` between two warnings of one fetch, both remain.
  - fact: `PgStatement.java:102` holds its chain in `volatile PGSQLWarningWrapper warnings`, and `PgStatement.addWarning` is the one place that appends to it.
  - fact: The Javadoc of `java.sql.ResultSet#getWarnings` says: "The warning chain is automatically cleared each time a new row is read." Neither the base nor the head does that, so the accumulation across fetches expected here is the base behavior, not the specification's. The head drops earlier warnings only when a later fetch raises one.
- Reproducer:

  ```java
  PgResultSet.CursorResultHandler fetch1 = rs.new CursorResultHandler();
  fetch1.handleWarning(new SQLWarning("fetch1-a"));
  PgResultSet.CursorResultHandler fetch2 = rs.new CursorResultHandler();
  fetch2.handleWarning(new SQLWarning("fetch2-a"));
  rs.getWarnings(); // current: fetch2-a; expected: fetch1-a, fetch2-a
  // a head returned after fetch1: getNextWarning() is null; expected: fetch2-a
  rs.clearWarnings();
  fetch2.handleWarning(new SQLWarning("fetch2-b"));
  rs.getWarnings(); // current: fetch2-a, fetch2-b; expected: fetch2-b
  ```

- Proposed solution: Give the ResultSet's chain one owner, as PgStatement's has: a volatile holder of head and tail (such as PGSQLWarningWrapper) in PgResultSet, appended to only by PgResultSet.addWarning, which reads the field once. CursorResultHandler.handleWarning only passes each warning to it, getWarnings() returns the holder's head, and clearWarnings() drops the holder, so that a later warning starts a chain without the cleared ones. As with Statement, a warning appended while another thread clears may go to the cleared chain. Calling the current addWarning per warning is not enough: it reads the field twice, so a concurrent clearWarnings() can cause a NullPointerException, and it walks the chain on each call. The type of the protected field changes, which subclasses can see. Add a test that reads ResultSet.getWarnings() across cursor fetches.
  
  Sites that take part:
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:108 (field)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:801 (isLast fetch)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1848 (next fetch)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1776 (CursorResultHandler.handleWarning)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2548 (getWarnings)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2553 (clearWarnings)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2558 (addWarning, no caller at the head)
  - pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:151 (createResultSet, empty initial chain)
  - pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2219 (NoticeResponse)
  - pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2395 (fetch delegate)
  - pgjdbc/src/main/java/org/postgresql/core/ResultHandlerDelegate.java:41 (forwarding)
  - pgjdbc/src/main/java/org/postgresql/core/ResultHandlerBase.java:41 (per-handler chain)
- Retest: With autocommit off, fetch size 1, and a query raising one NOTICE per row, iterated to the end, ResultSet.getWarnings() holds the notices of every cursor fetch in order, whether next() or isLast() ran the fetch, and a head obtained earlier reaches the later ones through getNextWarning(). A fix that instead clears the chain on each new row, as the ResultSet Javadoc describes, passes if each row's chain holds the notices received while reading that row. With fetch size 3, a clearWarnings() between two notices of one fetch leaves only the later one.

### F3 minor: PgResultSet.warnings is not volatile, so a thread polling ResultSet.getWarnings() during a fetch may not see the warnings the change means to expose early. (concurrency-lifecycle,correctness,change-reach,least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1778` · Confidence: medium

- Problem: The fetching thread writes the field and the polling thread reads it with no happens-before edge.
- Evidence:
  - fact: `PgResultSet.java:108`: `protected SQLWarning warnings = null;`, while `PgStatement.java:102` declares its counterpart `volatile`. `getWarnings()` reads it with no lock.
  - fact: Commit 7762346: "warnings were available via Statement#getWarnings() and ResultSet#getWarnings() as soon as they were received from the server. This commit returns to that behavior."
  - inference: The Java memory model then does not require the polling thread to see the write before the fetch ends.
- Proposed solution: Fixed with F1, whose chain has to be published to reading threads. If F1 is deferred, this is deferred with it.
- Retest: Every field through which ResultSet.getWarnings() reaches a warning set during a fetch, and clearWarnings() writes, is volatile or accessed under a lock that is not held for the whole fetch.

## Findings without a class

### F2 major: testConcurrentWarningReadAndClear passes without the concurrent read/clear fix. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:466-468` · Confidence: medium

- Problem: Removing the fix of commit 4fbdf29 (the NullPointerException and the unreachable chain) would go unnoticed.
- Evidence:
  - fact: Run against a stand-in server speaking the PostgreSQL protocol (no PostgreSQL available): the test passes at the head, at the base, and at 7762346 (streamed warnings without the wrapper); 40 further runs at 7762346 had no failure.
  - fact: At 4fbdf29 the test called `statement.addWarning(...)` in a loop; e93883c replaced that loop with notices raised by a server function.
  - inference: The failure needs clearWarnings() to fall between the null check and the append in addWarning, which one burst of server notices would rarely or never hit.
  - inference: The final check looks only at the last message after counting 1000 reads, so a lost warning paired with a repeated one would also pass.
- Proposed solution: Force or repeat the interleaving of addWarning and clearWarnings, for example by calling addWarning from a test thread in a tight loop, as the version of this test in 4fbdf29 called it directly, and check every message in sequence.
- Retest: A test fails on the addWarning of 7762346 (in all runs, or in a recorded share of them), passes with the fix, and asserts that each message received is the next in sequence.

### F4 minor: The clearWarnings() Javadoc does not let a reader work out how to recover warnings that race with the clear. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:572-579` · Confidence: high

- Problem: "the tail of the previous warning chain" and "is holds any new value" do not say which reference to keep or when to check it. The order matters: checking the kept warning before calling getWarnings() can skip warnings.
- Evidence:
  - fact: `PgStatement.java:574-577`: "warnings that are added between calls to {@link #getWarnings()} and #clearWarnings() may be missed. Therefore you should hold a reference to the tail of the previous warning chain and verify if its {@link SQLWarning#getNextWarning()} value is holds any new value."
  - fact: Commit e93883c moved the test reader's `getWarnings()` call before the `getNextWarning()` check because warnings could be missed in the other order.
- Suggestion:

  ```java
    /**
     * Clears the warning chain.<p>
     * It is safe to call this method while the query is executing. A warning added after you last
     * read the chain, including one that arrives while this method runs, can stay on the cleared
     * chain, which {@link #getWarnings()} no longer returns. To read such a warning, keep a reference
     * to the last warning you processed. On each later read, call {@link #getWarnings()} first, then
     * follow {@link SQLWarning#getNextWarning()} of the kept warning, and use the result of
     * getWarnings() only when that is null.
     */
    public void clearWarnings() throws SQLException {
  ```

- Retest: The Javadoc names the reference a caller keeps, says to call getWarnings() before following that reference's getNextWarning(), and states that getWarnings() no longer returns a warning left on the cleared chain.

### F5 minor: Neither addWarning() nor the new public PGSQLWarningWrapper says that only one thread at a time may add warnings. (concurrency-lifecycle,naive-reader)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:535-537` · Confidence: high

- Problem: "expected to be added sequentially" can be read as "in order", and the wrapper's "atomically set and clear" can be read as "safe to share". Two threads adding at once can lose a warning.
- Evidence:
  - fact: `PgStatement.java:541-549` is an unsynchronized check-then-act, and `PGSQLWarningWrapper.addWarning` (`PGSQLWarningWrapper.java:26-29`) updates the non-volatile `lastWarning` without a lock.
  - fact: `PGSQLWarningWrapper.java:13-14`: "allows users(ie PgStatement) to atomically set and clear the warning chain".
- Proposed solution: Say on addWarning and on the wrapper class that only one thread at a time may add, while clearWarnings() and getWarnings() may run concurrently with it.
- Retest: The documentation of addWarning, and of any type that stays public and appends warnings, states the single-writer precondition, or the methods are safe for concurrent callers.

### F6 minor: The test Javadoc says the reader must reach the end of the warning chain before clearing, but the code clears right after processing the head of the chain. (comments)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:462-467` · Confidence: high

- Problem: The test is presented as the safe pattern to copy.
- Evidence:
  - fact: The clear is guarded by `if (warn == statement.getWarnings())` (`StatementTest.java:501`), and `getWarnings()` returns the first warning of the chain (`PgStatement.java:555`).
- Proposed solution: Describe what the loop does: it clears once it has processed the head of the current chain, and keeps following getNextWarning() of the last processed warning, also on a chain already cleared.
- Retest: The comment's description of when the reader clears matches the condition under which the loop calls clearWarnings().

### F7 minor: PGSQLWarningWrapper adds a public class to org.postgresql.util for a helper that only PgStatement uses. (architecture)

`pgjdbc/src/main/java/org/postgresql/util/PGSQLWarningWrapper.java:16` · Confidence: high

- Problem: Once released, callers can depend on it, so it can no longer be changed or removed freely.
- Evidence:
  - fact: `public class PGSQLWarningWrapper` has a public constructor, `addWarning`, and `getFirstWarning`; the only references outside its own file are in `PgStatement.java`.
  - fact: CONTRIBUTING.md: "API changes require discussion, use cases, etc. Code comes later."
- Proposed solution: Make it a package-private class in org.postgresql.jdbc, where PgResultSet can use it too, and make the warnings field of PgStatement private.
- Retest: The change adds no public type.

### F8 minor: The new tests leave a polling reader thread, unshut executors, and two server functions behind. (concurrency-lifecycle,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:470` · Confidence: high

- Problem: If a warning is lost, get() times out while the reader keeps polling on a non-daemon thread for the rest of the test JVM.
- Evidence:
  - fact: The executor created at `StatementTest.java:470` is never shut down, and the loop `while (warnings < iterations)` ends early only on an exception or an interrupt. The `shutdown()` at line 449 is skipped when `execute()` or `get()` throws.
  - fact: `notify_then_sleep` and `notify_loop` are created with `CREATE OR REPLACE FUNCTION`; `tearDown` drops only three tables.
- Proposed solution: Shut both executors down with shutdownNow() in a finally block, which also ends the reader's sleep loop, and drop the two functions.
- Retest: Both executors are shut down with interruption on the passing and the failing path, and neither function exists after the test class runs.

### F10 nit: testWarningsAreAvailableAsap relies on a fixed 1 s delay landing inside a 2 s server sleep. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:440-446` · Confidence: high

- Problem: On a loaded host the notices may not have arrived after 1 s, which fails the test on correct code; a read delayed until execute() has returned passes without the change.
- Evidence:
  - fact: `StatementTest.java:433` runs `pg_sleep(2)`; the read is scheduled 1000 ms ahead, before `execute()` is called, and nothing checks that `execute()` is still running when it reads.
- Proposed solution: Poll getWarnings() until both notices are present while execute() runs on another thread, and assert that execute() has not finished at that moment.
- Retest: The test asserts that the warnings were seen while execute() was in progress, with no fixed delay deciding the outcome, and still fails at the base.

### F11 nit: The new warning assertions swap expected and actual, and the null check has no message. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/StatementTest.java:451-455` · Confidence: high

- Problem: A failure would print the received text as the expectation, and a missing warning prints only AssertionError.
- Evidence:
  - fact: `StatementTest.java:452-455` pass `warning.getMessage(), "Test 1"` as (expected, actual); line 513 does the same.
  - fact: Run at the base against a stand-in server, the failure reads only `java.lang.AssertionError`.
- Proposed solution: Put the expected value first here and at line 513, and give assertNotNull a message saying that no warning was visible during execution.
- Retest: Each assertEquals has the expected value first, and the null check's failure says what was missing.

## Held until the code is settled

### F9 minor: Squash e93883c "fix: Incorporate PR feedback, fix test race condition" into the commits it corrects. (change-description)

no line · Confidence: high

- Problem: It is a review fixup of earlier commits of this branch, and release_notes.sh builds the release notes from commit subjects, so it would be listed there as it stands.
- Evidence:
  - fact: e93883c changes only the test added by the two earlier commits, a `final` on a field they added, and method order in PgStatement.
  - fact: `release_notes.sh` runs `git shortlog --format="%s@@@..." ... --no-merges $PREV_VERSION..HEAD`.
  - fact: Not every change is squash-merged: abc3d9d on the first-parent history carries no pull request number.
- Retest: No commit of the branch exists only to apply review feedback or to fix a test added earlier in the branch.
