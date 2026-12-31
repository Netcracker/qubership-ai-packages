# Review ledger: fix: use lazycleaner implementation to remove finalizer

/var/tmp/eval-247/tmp/tmp.SjzwbJEhTa/repo · revision 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

Result: REQUEST_CHANGES (7 major, 19 minor, 5 nit)
Axes run: correctness (single, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium, not read: 0 of 419 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium, not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage 83/84 changed lines; mutation narrowed to seven test classes, measure/README.md), family-sweep (swept D1 (stream leak warning); root-cause finding F8); skipped: problem-fit (the commit messages claim no benefit to users and name no feature request), result-fidelity (no code computes a value users read as a result), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision record changed); failed: none

## Class C1: Cleanup bypasses the registration, and collection is read as a leak

Root cause: The owners call the action's `onClean` directly instead of releasing the `Cleanable`, and the stream action reports every collection of a still-registered wrapper as a leak, a decision that belongs in `StreamWrapperCleaningAction.onClean` (F8).

### F1 major: `close()` runs the cleaning action but leaves it registered, so a `StreamWrapper` that the driver closed is later logged as "never closed" (correctness,concurrency-lifecycle,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: Every stream parameter of unknown length, of 51200 bytes or more, logs a false WARNING once the wrapper is garbage collected, including those the driver closes after sending. The registration also stays in the cleaner's list, which keeps the cleaner thread running until then. `PgConnection.close()` bypasses its registration the same way.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:77` discards the `Cleanable` that `register` returns, and `:106` calls `finalizeAction.onClean(false)` on the action. Only `Node.onClean` calls `remove` (`LazyCleaner.java:182-185`).
  - fact: `StreamWrapperCleaningAction.java:44-46` logs whenever `leak` is true, with no record that the action already ran.
  - fact: `core/v3/SimpleParameterList.java:416` closes the wrapper after streaming it, so this is the normal path.
  - fact: Run at the head: after `close()` of a 100000-byte wrapper the cleaner's watched count is still 1, and `System.gc()` logs `WARNING: Finalizing a StreamWrapper that was never closed:`.
  - fact: `jdbc/PgConnection.java:371` discards the `Cleanable` too, and `:844` calls `finalizeAction.onClean(false)` directly. The second run on collection is quiet only because `openStackTrace` is null by then.
  - fact: Run at the head: a 51199-byte parameter executed once logs no warning, and a 51200-byte one logs one; `util/StreamWrapper.java:135` returns -1 at `totalLength >= limit`.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[100_000]));
  w.close();
  w = null;
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: nothing logged
  ```

- Proposed solution: The false warning is decided in `StreamWrapperCleaningAction.onClean`, as F8 says; a change in `close()` would not stop it for wrappers dropped without `close()`, so if F8 is deferred, the warning part of this finding is deferred with it. Deregistration is needed either way: keep the `Cleanable` in both owners and release through it, so that `close()` deregisters and the action runs once. `Node.onClean` catches and logs every `Throwable` (`LazyCleaner.java:186-193`), while `PgConnection.close()` must still report an `IOException`, so the release path has to pass the exception on.
- Retest: Closing a file-backed `StreamWrapper`, then forcing GC, logs no leak warning, and the cleaner's watched count is back to its previous value right after `close()`. A parameter the driver sends with `executeQuery()` logs no leak warning after GC either, and the watched count drops right after `Connection.close()`.

### F8 major: The new `StreamWrapper` leak warning fires in normal use, for any large stream parameter that was dropped without being sent, and names nothing the user can act on (naive-reader,least-surprise,correctness)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-48` · Confidence: high

- Problem: The driver creates these wrappers from the application's stream, so the application has nothing to close, yet gets a WARNING about an internal class: after a statement closed without execution, an overwritten or cleared parameter, `clearBatch()`, an execute that fails on an unset parameter, or `getParameterMetaData()`, and in `preferQueryMode=simple`, which never sends the wrapper. The message ends in a colon with nothing after it: no file, size, or stack trace.
- Evidence:
  - fact: `LOGGER.log(Level.WARNING, GT.tr("Finalizing a StreamWrapper that was never closed:"));` passes no argument and no throwable.
  - fact: The base `StreamWrapperFinalizeAction.finalize()` deleted the file and logged nothing.
  - fact: The connection leak warning is opt-in through `logUnclosedConnections` (`jdbc/PgConnection.java:342-343`).
  - fact: Three places decide the outcome: `util/StreamWrapper.java:106` `close()` calls `finalizeAction.onClean(false)` and leaves the registration of line 77 in place, `util/LazyCleaner.java:124` later calls `onClean(true)` on collection, and `util/StreamWrapperCleaningAction.java:44-45` warns on that flag alone.
  - fact: Run at the head against PostgreSQL 17 with a 100000-byte stream and `System.gc()`: one WARNING each for a statement closed without execution, an overwritten parameter, `clearParameters()`, `addBatch()` then `clearBatch()`, an execute failing with "No value specified for parameter 2.", `getParameterMetaData()` only, an executed statement, and, in `preferQueryMode=simple`, `setBinaryStream` and `setObject(1, in, Types.LONGVARCHAR)`. A 51199-byte stream, which gets no temporary file, logs none. With the suggestion applied, none of these logs a WARNING.
  - fact: The class Javadoc at `util/StreamWrapperCleaningAction.java:19-20` calls abandoning the statement the case the action exists to handle: "The action deletes temporary file in case the user submits a large input stream, and then abandons the statement."
- Reproducer:

  ```java
  try (PreparedStatement ps = con.prepareStatement("insert into t(b) values (?)")) {
    ps.setBinaryStream(1, new ByteArrayInputStream(new byte[100_000]));
    ps.clearParameters();
  }
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: nothing at WARNING, temporary file deleted
  ```

- Proposed solution: Decide it in one place, `StreamWrapperCleaningAction.onClean`: collecting a wrapper is not an application leak, so `leak` raises no WARNING there, whether or not `close()` or a discard path ran. Log below the default level and name the file. The record then reads:
  
  `FINE: Deleting the temporary file of an abandoned stream parameter: /tmp/postgres-pgjdbc-stream4654930896814101562.tmp`
  
  The suggestion also skips the record where `close()` has already deleted the file. `close()` still has to release through the `Cleanable` to drop the registration (F1).
  
  Sites of the decision:
  - `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:77` registers only file-backed wrappers (right)
  - `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:106` `close()` bypasses the registration (wrong, F1)
  - `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:124` passes `leak = true` for a registered, collected object (right as a generic contract)
  - `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:179` `clean()` passes `leak = false` (right; `StreamWrapper` does not use it)
  - `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:182` runs an action released through the registration once (right)
  - `pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44` warns when `leak` is true (wrong)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:416` the driver's close after sending (right to close; affected by line 106)
- Suggestion:

  ```java
      Path tempFile = this.tempFile;
      if (tempFile != null) {
        if (leak) {
          LOGGER.log(Level.FINE, "Deleting the temporary file of an abandoned stream parameter: {0}",
              tempFile);
        }
  ```

- Retest: With default logging, forcing GC logs no WARNING for a stream parameter of 51200 bytes or more after each of: execute, close without execute, overwrite of the parameter, `clearParameters()`, `clearBatch()`, an execute that fails on an unset parameter, and `setObject(1, in, Types.LONGVARCHAR)` executed in `preferQueryMode=simple`; the temporary file is gone in each case.

### F17 minor: Removing the note that cleanup can run more than once drops a constraint onClean still has to satisfy (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:82-90` · Confidence: high

- Problem: A maintainer adding a step that is not idempotent, such as a counter or an unguarded `releaseTimer()` of the shared timer, would break the second call.
- Evidence:
  - fact: The base `close()` carried "Implementation note: close() might be called multiple times (e.g. by the user, and from finalize() Please keep the implementation safe in those cases".
  - fact: `jdbc/PgConnection.java:844` calls `onClean` directly on every `close()`, bypassing the once-only removal, and the cleaner calls it again after collection.
- Proposed solution: Releasing through the registration, as F1 asks, makes `onClean` run once, and then no note is needed. If that is deferred, restore a note that `onClean` is called by each `close()` and once more by the cleaner.
- Retest: Either `onClean` runs at most once per connection across repeated `close()` calls and collection, or its comment says it is called repeatedly and must stay safe for that.

## Class C2: Cleaner thread lifecycle is untested

Root cause: `LazyCleanerTest` observes flags and counters of a just-started thread, not the thread or objects that outlive its timeout.

### F4 major: No test keeps an object watched longer than the TTL, so a cleaner thread that exits while objects are still watched passes (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:95-101` · Confidence: high

- Problem: Objects dropped after the thread has exited are never cleaned, so connections and temp files would leak with the suite green. The same gap covers `setKeepThreadAlive(true)`, which is only checked on a thread that has just started.
- Evidence:
  - fact: With `if (first == null)` at `LazyCleaner.java:96` replaced by `if (true)`, or `return false;` at `:100` by `return true;`, all of `LazyCleanerTest` passes.
  - fact: A probe that registers one object, sleeps 200 ms, drops it and calls `System.gc()` sees the action run at the head, and not under either edit.
  - inference: PIT also reports survivors at `LazyCleaner.java:104` (`add`) and `:149` (`remove`), which would drop nodes from the list once one object outlives others.
- Reproducer:

  ```java
  LazyCleaner t = new LazyCleaner(10, "Cleaner");
  CountDownLatch cleaned = new CountDownLatch(1);
  Object obj = new Object();
  t.register(obj, leak -> cleaned.countDown());
  Thread.sleep(200);            // several TTLs while obj is strongly reachable
  assertNotNull(obj);
  obj = null;
  // call System.gc() until cleaned, with a deadline
  // expected: the action runs; with checkEmpty() broken as above it never does, yet the current tests pass
  ```

- Proposed solution: Add tests in which a watched object (and, separately, the keep-alive) outlives several TTLs before its action is expected, including one object that outlives others cleaned before it.
- Retest: A test fails when `checkEmpty` stops the thread while the list is non-empty, and another fails when removing a middle node unlinks the other nodes: register three objects, clean the middle one, release one more, keep the last one past several TTLs, then release it and expect its action.

### F22 minor: Tests see the cleaner thread stop only through the `threadRunning` flag, so a thread that never exits passes (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:95-101` · Confidence: high

- Problem: A thread that keeps looping after clearing the flag stays alive, and the next `register` starts one more.
- Evidence:
  - fact: With `return true;` at `LazyCleaner.java:98` replaced by `return false;`, all of `LazyCleanerTest` passes.
  - fact: `isThreadRunning()` returns the field `threadRunning` (`LazyCleaner.java:91-92`); no test looks at the `Thread` after it becomes false.
- Proposed solution: Assert that the thread object itself terminates, for example by capturing it through the `ThreadFactory` constructor and joining it with a timeout.
- Retest: A test fails when the cleaner thread is still alive a few seconds after the last watched object is cleaned, with the `break` in `run()` never reached.

### F25 minor: No test asserts that registrations share one cleaner thread (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:111-113` · Confidence: high

- Problem: Starting a thread per `register` would pass, at one extra thread per connection.
- Evidence:
  - fact: With `if (!threadRunning)` at `LazyCleaner.java:111` replaced by `if (true)`, all of `LazyCleanerTest` passes.
- Retest: A test counting `ThreadFactory.newThread` calls over several registrations expects one.

### F26 minor: No test checks that the cleaner thread is a daemon (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:56` · Confidence: high

- Problem: A non-daemon thread would keep the JVM from exiting while any connection is still watched.
- Evidence:
  - fact: With `thread.setDaemon(true);` at `LazyCleaner.java:56` removed, all of `LazyCleanerTest` passes.
- Retest: A test asserts `isDaemon()` on the thread created by the name-based constructor.

## Class C3: The driver's two uses of the cleaner are untested

Root cause: No test abandons or closes a connection or a file-backed stream and observes the cleanup.

### F5 major: No test drops a `PgConnection` without closing it, so removing the cleaner registration or the leak report goes unnoticed (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: Replacing `finalize()` with this registration is the point of the change. Without a test, a lost registration, or an action that keeps the connection reachable, silently ends leak cleanup and the `logUnclosedConnections` warning.
- Evidence:
  - fact: With `Driver.getCleanerInstance().register(this, finalizeAction);` deleted, `LazyCleanerTest`, `jdbc2.ConnectionTest` and `jdbc2.DriverTest` pass.
  - fact: In the full test run the leak warning at `PgConnectionFinalizeAction.java:85` is never executed.
  - fact: A probe that opens a connection with `logUnclosedConnections=true`, drops it and calls `System.gc()` gets the warning at the head and none with the registration deleted.
- Reproducer:

  ```java
  // handler added to Logger.getLogger("org.postgresql.jdbc.PgConnection") collects messages
  props.setProperty("logUnclosedConnections", "true");
  TestUtil.openDB(props);       // dropped, never closed
  // System.gc() until a message arrives, with a deadline
  // head: "Finalizing a Connection that was never closed:"
  // without the register() call: no message, and the existing tests still pass
  ```

- Proposed solution: Add a test that abandons a connection and asserts the leak report (or that the close action ran), with a closed connection as the control that reports nothing.
- Retest: A test fails when the `register` call in the constructor is deleted; it or a second test fails when `close()` on a connection logs the never-closed warning.

### F6 major: No test checks that `StreamWrapper` deletes its temp file, on `close()` or on abandonment, or that closing it reports no leak (tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: A wrapper of 51200 bytes or more could leave its temp file on disk, or log a false "never closed" warning, with the suite green.
- Evidence:
  - fact: PIT: removing the call `finalizeAction.onClean(false);` at `StreamWrapper.java:106` survives, and so does `if (leak )` at `StreamWrapperCleaningAction.java:44` replaced with true or false.
  - fact: No file under `pgjdbc/src/test` names `StreamWrapper` or `StreamWrapperCleaningAction`.
- Proposed solution: Add tests for a wrapper built from a stream of 51200 bytes or more: after `close()` the temp file is gone and nothing is logged, even after GC; dropped without `close()`, the file is deleted after GC and nothing is logged at WARNING (F8).
- Retest: Tests fail when `close()` no longer deletes the file, when an abandoned wrapper's file survives GC, and when a closed wrapper is reported as never closed.

## Findings without a class

### F2 major: The cleaner thread inherits the context class loader of whichever application thread starts it, pinning that loader while anything is tracked (concurrency-lifecycle,reliability,architecture)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:56` · Confidence: high

- Problem: The thread is started by whichever application thread first registers a connection or large stream, and lives while anything is registered. With the driver in a shared class loader, that web application cannot be unloaded on redeploy while any application holds a connection.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:54-57` creates the thread and sets only the daemon flag; `add` calls `startThread` on the registering thread (`:111-112`).
  - fact: `util/SharedTimer.java:39-53` sets the context class loader to null around `new Timer`, with a comment that this keeps the timer thread from preventing a web application's class loader from being collected.
  - fact: Run at the head: with a fresh `URLClassLoader` as context class loader, opening a connection starts thread `Cleaner` whose `getContextClassLoader()` is that loader. With the suggested line it is not.
  - inference: The retention across an undeploy follows from the thread being live; a redeploy was not run.
- Reproducer:

  ```java
  ClassLoader app = new URLClassLoader(new URL[0]);
  Thread.currentThread().setContextClassLoader(app);
  Connection c = DriverManager.getConnection(url);
  // thread named "Cleaner":
  // current:  getContextClassLoader() == app
  // expected: getContextClassLoader() != app
  ```

- Suggestion:

  ```java
          thread.setDaemon(true);
          thread.setContextClassLoader(null);
  ```

- Retest: With a custom context class loader set, opening a connection leaves the cleaner thread's context class loader different from it. The same when the thread is first started by a large `setBinaryStream` under another custom loader.

### F3 major: Making the public class `StreamWrapper` `final` breaks any code that extends it, with no changelog entry or migration path. (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28` · Confidence: high

- Problem: `org.postgresql.util.StreamWrapper` is a released public class with public constructors in an exported package: a subclass no longer compiles, and one compiled against the earlier release fails to load. The reason given for `final`, a nullness checker complaint, is internal.
- Evidence:
  - fact: At the base: `public class StreamWrapper implements Closeable`.
  - fact: `pgjdbc/build.gradle.kts:247` exports `org.postgresql.*` from the OSGi bundle.
  - fact: Commit 9e39f46: "Make StreamWrapper final. Checker will complain about Uninitialized otherwise". The `[Unreleased]` section of `CHANGELOG.md` is empty.
  - inference: Whether any application subclasses this class is not known; it is probably rare.
- Reproducer:

  ```java
  class X extends StreamWrapper {   // compiles at base, "cannot inherit from final" at head
    X(byte[] b) { super(b, 0, b.length); }
  }
  ```

- Proposed solution: Keep the class non-final and satisfy the checker another way (such as a narrowly scoped suppression at the `register` call), or state the break and its migration in the changelog.
- Retest: Either `class X extends StreamWrapper` compiles against the head, or `CHANGELOG.md` states that the class is now final and what to use instead.

### F9 minor: `getWatchedCount()` and `isThreadRunning()` read lock-guarded fields without the lock (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87-93` · Confidence: high

- Problem: A caller on another thread may see stale values; the tests spin on `isThreadRunning()` and then assert on `getWatchedCount()` with no happens-before guarantee.
- Evidence:
  - fact: `watchedCount` and `threadRunning` are written only inside `synchronized` methods (`LazyCleaner.java:95-165`) and are not volatile; the getters at `:87-93` are not synchronized.
- Suggestion:

  ```java
    public synchronized int getWatchedCount() {
      return watchedCount;
    }

    public synchronized boolean isThreadRunning() {
      return threadRunning;
    }
  ```

- Retest: Both fields are read under the monitor that guards their writes, or are volatile.

### F11 minor: The cleanup thread is named just "Cleaner", so a thread dump does not show that it belongs to pgjdbc (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Evidence:
  - fact: `new LazyCleaner(10, "Cleaner")`.
  - fact: The driver's other threads are `PostgreSQL-JDBC-SharedTimer-N` (`util/SharedTimer.java:50`) and `PostgreSQL JDBC driver connection thread` (`Driver.java:304`).
- Suggestion:

  ```java
    private static final LazyCleaner CLEANER = new LazyCleaner(10, "PostgreSQL-JDBC-Cleaner");
  ```

- Retest: The name of the thread started by a registration in the driver contains `PostgreSQL`.

### F12 minor: With a 10 ms `threadTtl`, the cleaner thread wakes about 100 times a second for as long as any connection is open. (performance)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: The thread exits only once nothing is registered, so an idle application with one pooled connection is woken continuously. The finalizers cost nothing while idle.
- Evidence:
  - fact: `LazyCleaner.java:122-125` calls `queue.remove(threadTtl)`, in milliseconds, then `checkEmpty()`.
  - fact: Run at the head with one open connection: the `Cleaner` thread's waited count grows by 99 per second.
- Proposed solution: Pass a timeout in seconds, such as 30000 ms; an enqueued reference still wakes `remove` at once. The idle thread then outlives the last `close()` by up to that long, which also delays unloading the driver's class loader, so choose the value with that in mind.
- Retest: With one live registered object, the cleaner thread's waited count grows by at most a few per second.

### F18 minor: The getCleanerInstance() Javadoc says StreamWrapper needs it, but PgConnection registers through it too, and it does not say what the instance is for (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-802` · Confidence: high

- Evidence:
  - fact: `jdbc/PgConnection.java:371` calls `Driver.getCleanerInstance().register(this, finalizeAction)`.
- Suggestion:

  ```java
    /**
     * Returns the driver-wide cleaner that releases connections and stream temporary files that were
     * not closed.
     *
     * @return the shared {@code LazyCleaner} instance
     */
    public static LazyCleaner getCleanerInstance() {
  ```

- Retest: The Javadoc of `getCleanerInstance()` says what the instance cleans up and does not tie it to `StreamWrapper` alone.

### F21 minor: Can the copied Apache-2.0 `LazyCleaner` ship in the BSD-2-Clause jar as is, and which upstream revision is it from? (question) (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:6-21` · Confidence: medium

- Problem: Apache 2.0 section 4(a) asks a redistributor to give recipients a copy of the license, and the header names no source URL or revision to compare the copy with.
- Evidence:
  - fact: The header says "Copyright 2022 Juan Lopes ... Licensed under the Apache License, Version 2.0"; `Await.java` and `LazyCleanerTest.java` carry the same.
  - fact: `licenses/` holds no copy of the Apache license, and the shaded jar's LICENSE is generated from dependencies only (`pgjdbc/build.gradle.kts:185-216`).
- Retest: An answer that names the upstream URL and revision and says how the Apache license text reaches recipients of the jar, or that the author relicensed the code.

### F23 minor: `Await.until` has no deadline, so a cleaner regression hangs the new tests instead of failing them (tests)

`pgjdbc/src/test/java/org/postgresql/util/Await.java:26-30` · Confidence: high

- Problem: The build reports neither the test nor the condition it waited for.
- Evidence:
  - fact: With `ref.onClean(true);` in the cleaner loop replaced by a no-op, `LazyCleanerTest` does not finish and has to be killed.
  - fact: The tests are JUnit 4 `@Test` without `timeout`; `build-logic.test-junit5.gradle.kts:38` sets `junit.jupiter.execution.timeout.default`, which applies to Jupiter tests only.
- Proposed solution: Bound the wait and fail with what was awaited and the state last seen.
- Retest: With the cleaner never running actions, each LazyCleanerTest test fails in bounded time and names the condition it waited for.

### F24 minor: The test names do not say what is expected, and `testGetThread` in fact checks that the thread survives an interrupt and a throwing action (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:111` · Confidence: high

- Problem: A failure of `testGetThread`, `testPhantomCleaner` or `testForceThreadAlive` does not tell the reader which behavior broke; `testGetThread` also joins two scenarios, so one hides the other.
- Evidence:
  - fact: LazyCleanerTest.java:117 throws from the action and :126 interrupts the thread; the test has no assertion, only waits.
  - fact: The names are `testPhantomCleaner` (:41), `testForceThreadAlive` (:82), `testGetThread` (:111).
- Proposed solution: Name each test for its scenario and outcome, and split the interrupt case from the throwing-action case.
- Retest: Each test name in `LazyCleanerTest` states its scenario and expected outcome, and the interrupted thread and the throwing action are checked so that one failure does not hide the other.

### F27 minor: No test covers a `ThreadFactory` that returns null (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135-139` · Confidence: high

- Problem: The public constructor accepts any factory, and this branch decides whether a later `register` retries starting the thread.
- Evidence:
  - fact: Coverage: LazyCleaner.java:139 `return false;` is not executed, and the branch at :135 is half covered.
- Retest: A test whose factory returns null first expects `isThreadRunning()` false and a second `register` to ask the factory again.

### F28 nit: The repeated `setKeepThreadAlive(true)` call does not assert that it returns the cleaner (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:97` · Confidence: high

- Evidence:
  - fact: With the early `return this;` at `LazyCleaner.java:69` replaced by `return null;`, all of `LazyCleanerTest` passes.
- Proposed solution: Moot if `setKeepThreadAlive` is removed (F14).
- Suggestion:

  ```java
        assertSame(t, t.setKeepThreadAlive(true));
  ```

- Retest: Returning null from the early return of `setKeepThreadAlive` fails a test.

### F29 nit: The new test class uses JUnit 4, while TESTING.md recommends JUnit 5 for new tests (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:30` · Confidence: high

- Evidence:
  - fact: TESTING.md:111: "Most of the tests are written with JUnit4, however it is recommended to create new tests with JUnit5."
- Retest: `LazyCleanerTest` uses `org.junit.jupiter` annotations and assertions.

### F30 nit: The commented-out `Objects.requireNonNull(referent)` line with "poor man`s reachabilityFence" leaves the reader unable to tell whether a reachability guard is missing; delete it (naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:175` · Confidence: high

- Evidence:
  - fact: `LazyCleaner.java:175`: `//Objects.requireNonNull(referent); // poor man`s reachabilityFence`.
- Suggestion:

  ```java
  ```

- Retest: `LazyCleaner` has no commented-out statement in the `Node` constructor.

### F31 nit: The catch comment in the cleaner loop says it ignores exceptions from cleanup actions, but Node.onClean already catches them and this block logs what it catches (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:129` · Confidence: high

- Evidence:
  - fact: `LazyCleaner.java:186-193` catches `Throwable` around `action.onClean`, and `:130` logs what this block catches.
- Suggestion:

  ```java
              // Keep the thread alive after an interrupt or any other unexpected error
  ```

- Retest: The comment on this catch block no longer says that exceptions from cleanup actions are ignored here.

## Class C4: Finalizer wording left behind

Root cause: The replacement of `finalize()` was not carried through to names, comments and documentation.

### F15 minor: The `logUnclosedConnections` documentation still says a `finalize()` method closes leaked connections, which this change removes (change-reach,docs-pages)

`docs/content/documentation/use.md:173-175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `docs/content/documentation/use.md:173-175`: "the `finalize()` method will be called which will close the `Connection` ... The usage of a finalizer is just a stopgap solution ... if the `finalize()` method is reached without having been closed the stacktrace is printed".
  - fact: `PgConnectionFinalizeAction.finalize()` is removed; cleanup runs from `LazyCleaner` once the connection is garbage collected.
- Proposed solution: Say that the driver's cleaner thread closes a `Connection` that was garbage collected without `close()`, and logs the opening stack trace then.
- Retest: `grep -n finalize docs/content/documentation/use.md` finds no claim that the driver uses a finalizer.

### F16 minor: `PgConnection` comments still describe `finalize()` and a finalizer queue, and `close()` claims that a connection whose constructor failed gets finalized (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:838-839` (outside the diff) · Confidence: high

- Problem: Registration is now the last statement of the constructor, so a constructor that throws registers nothing. A maintainer relying on the comment would think such a failure is cleaned up by the driver.
- Evidence:
  - fact: `jdbc/PgConnection.java:839`: "the connection is still registered in the finalizer queue, so it gets finalized"; the only `register()` call is at `:371`.
  - fact: The field comment at `:139-143` names `.finalize()`, which `PgConnectionFinalizeAction` no longer has.
- Proposed solution: Make the `close()` comment say only why `queryExecutor` can be null, and word the `finalizeAction` field comment in terms of the cleaner registration.
- Retest: No comment in `PgConnection` mentions `finalize()` or a finalizer queue, or says that a failed constructor is cleaned up later unless the code registers it.

### F32 nit: `PgConnectionFinalizeAction` and the `finalizeAction` fields keep "finalize" for what is now a cleaning action run without finalizers (vocabulary)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:29` · Confidence: high

- Evidence:
  - fact: The sibling class was renamed to `StreamWrapperCleaningAction` and both implement `LazyCleaner.CleaningAction`, the word `java.lang.ref.Cleaner` uses.
- Proposed solution: Rename to `PgConnectionCleaningAction` and `cleaningAction`.
- Retest: No new or renamed code pairs `CleaningAction` with the name `finalizeAction`.

## Class C5: Copied library published as driver API

Root cause: `LazyCleaner` was taken over as a general-purpose public library rather than as an internal driver component.

### F10 minor: The public `LazyCleaner` API has no doc comment, so a caller cannot learn that the action must not reference the registered object, which thread runs it, what `leak` means, or the unit of `threadTtl` (naive-reader,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:33-42` · Confidence: high

- Problem: An action that holds a strong reference to `obj`, such as an anonymous or inner class of it, keeps it reachable, so it is never cleaned, with no error.
- Evidence:
  - fact: `LazyCleaner`, `Cleanable`, `CleaningAction` and `register()` are public in the exported package `org.postgresql.util`, and `LazyCleaner.java` has no doc comment.
  - fact: `LazyCleaner.java:122` passes `threadTtl` to `queue.remove(long)`, which takes milliseconds.
- Proposed solution: Document on `register()` that `action` must not reference `obj`; on `onClean` that `leak` is true when the call follows garbage collection and false from `Cleanable.clean()`, and that it runs at most once through the `Cleanable`, on the cleaner thread or the thread calling `clean()`; on the class that it is safe to use from several threads; on the constructors that `threadTtl` is in milliseconds.
- Retest: The doc comments of `LazyCleaner` state the reference restriction, the meaning of `leak`, the thread that runs an action, thread safety, and the unit of `threadTtl`.

### F13 minor: The change publishes `Driver.getCleanerInstance()` and a public `LazyCleaner` API that only driver internals need, which becomes a compatibility commitment once released. (intent-scope)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-804` · Confidence: high

- Problem: Any application can register objects on the driver's single cleaner thread, or call `setKeepThreadAlive(true)` on it, and removing these later is a break. Neither is what replacing finalizers needs.
- Evidence:
  - fact: `public static LazyCleaner getCleanerInstance()`; `public class LazyCleaner` in `org.postgresql.util`, exported by the OSGi bundle (`pgjdbc/build.gradle.kts:247`).
  - fact: Its only production callers are `jdbc/PgConnection.java:371` and `util/StreamWrapper.java:77`.
- Proposed solution: Keep the cleaner out of the supported API: hold the instance where it needs no new public method on `Driver`, or mark the accessor and the class as internal (the repository has an `org.postgresql.util.internal` package). A visibility that still lets `jdbc` and `util` reach it needs an explicit internal marker.
- Retest: No new public member of `Driver` exposes the cleaner, or the exposed types are marked as internal API.

### F14 minor: `LazyCleaner` carries members that no production code uses: `setKeepThreadAlive` with `keepAliveCleanable`, and the `<T extends Throwable>` parameter that every implementation leaves raw. (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67-81` · Confidence: high

- Evidence:
  - fact: A search finds `setKeepThreadAlive` called only in `LazyCleanerTest.testForceThreadAlive`.
  - fact: `PgConnectionFinalizeAction`, `StreamWrapperCleaningAction`, `Node`, and `register` all use `CleaningAction` without a type argument.
- Proposed solution: Remove `setKeepThreadAlive`, `keepAliveCleanable`, and their test; either bind the type parameter or declare `onClean` with `throws Exception` and drop it.
- Retest: `setKeepThreadAlive` and `keepAliveCleanable` are gone or have a production caller, and no use of `CleaningAction` is raw.

## Class C6: Commit messages record work steps

Root cause: The commit messages narrate the branch's steps instead of what changes for users.

### F19 minor: No commit message states what users will see, including that the public class StreamWrapper becomes final (change-description)

no line · Confidence: medium

- Problem: Code that subclasses `StreamWrapper` breaks on upgrade. The messages also omit that `finalize()` is replaced by a background thread, that `LazyCleaner` and `Driver.getCleanerInstance()` are new public API, and that abandoned large streams now log a warning. None of this reaches release notes generated from commit messages.
- Evidence:
  - fact: The only mention is the subject `Make StreamWrapper final. Checker will complain about Uninitialized otherwise`, which gives a tooling reason and no effect on callers.
  - fact: `CONTRIBUTING.md`, Git Commit Guidelines: "we use the git commit messages to **generate the change log**".
  - inference: Whether any external code subclasses `StreamWrapper` is unknown.
- Proposed solution: Open the description and the squash message with the break, if `StreamWrapper` stays final, then list the other user-visible changes.
- Retest: The description or squash message states each user-visible change the diff still makes, including a `final` `StreamWrapper` if it stays.

## Held until the code is settled

### F20 minor: The title "fix: use lazycleaner implementation to remove finalizer WIP" names the mechanism and marks the change as unfinished (change-description)

no line · Confidence: high

- Problem: Under a squash merge it becomes the history and changelog line; a reader cannot tell what is affected or whether the work is complete.
- Evidence:
  - fact: Commit 24f376b1 subject; later commits are titled `nullness`, `checker`, `checkstyle`, `fix checkstyle`.
- Proposed solution: For example `fix: clean up abandoned connections and large stream parameters with a cleaner thread instead of finalize()`, and drop the branch messages `nullness`, `checker`, `checkstyle` from the squash body.
- Retest: The subject of the merged commit names what changes for users and has no `WIP`.

## Older than this change

### F7 major, pre-existing: Executing a statement again with a stream parameter of 51200 bytes or more throws `NullPointerException`, because `close()` after the first send drops the temp file (correctness,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: JDBC keeps parameter values until they are cleared, so re-executing without binding again is valid, and it works for smaller streams. The exception is thrown while the message is being sent, and the connection is then unusable.
- Evidence:
  - fact: `core/v3/SimpleParameterList.java:416-417` closes the wrapper after every send. `StreamWrapper.java:107` sets `finalizeAction = null`, and `:99` then reads `castNonNull(rawData)`, which is null for a disk-backed wrapper.
  - fact: Run at the head and at the base on PostgreSQL 17: the first `executeQuery()` returns 100000, the second throws `NullPointerException: Cannot read the array length because "buf" is null`, and a later statement on the same connection hung until the run was killed.
  - fact: Run at the head on a fresh connection: `addBatch()` twice after one `setBinaryStream`, then `executeBatch()`, throws the same `NullPointerException`.
- Reproducer:

  ```java
  PreparedStatement ps = con.prepareStatement("select length(?::bytea)");
  ps.setBinaryStream(1, new ByteArrayInputStream(new byte[100_000]));
  ps.executeQuery();   // 100000
  ps.executeQuery();   // current: NullPointerException, expected: 100000
  ```

- Proposed solution: The data of a bound parameter has to stay readable while it is bound: sending must not release the temp file, whose lifetime then ends with the parameter and the cleaner, and each send has to read the file from its start.
- Retest: Bind a stream of more than 51200 bytes without a length and execute three times without binding again: each returns the full length and content. `addBatch()` twice after one bind, then `executeBatch()`, succeeds too.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- On Java 8, does a PgConnection constructor that fails after opening the socket leave the server session open? Registration with the cleaner is now the constructor's last line, where finalize() used to cover a partly built connection. Only JDK 25 was probed, with no leftover backend; a leak on Java 8 would add a major finding.
