# Review ledger: Use LazyCleaner instead of finalize()

/var/tmp/eval-247/tmp/tmp.XbxSPHFM68/repo · revision 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

Result: REQUEST_CHANGES (5 major, 20 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 5 of 419 lines (1%), scanned only: 22 (5%), shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (coverage and PIT ran on JDK 17; 5398 of 6222 tests failed for lack of a PostgreSQL server), family-sweep (D1 (cleaner registration lifetime) swept; root-cause finding F31); skipped: problem-fit (the description claims no benefit to users and answers no feature request), formats (no format a person writes by hand changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: No PostgreSQL server was available: 5398 of 6222 tests could not run, and connection and COPY behavior was checked by reading or against a stub server, not a real backend

## Class C1: The cleaner registrations are not held by what owns the resource

Root cause: Both registrations discard the Cleanable and watch an object whose lifetime is not that of the socket or temporary file (F31).

### F1 major: Closing a StreamWrapper runs its cleanup but leaves it registered, so garbage collection runs it again and logs a false "never closed" WARNING. (concurrency-lifecycle, correctness, naive-reader, telemetry, tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: This affects every stream parameter without a length that exceeds the 51200-byte memory buffer, including the normal path where the driver sends and closes it, and no application code can prevent it. The registration also keeps the cleaner thread alive until the collection. PgConnection.close() leaves its registration behind the same way; it logs nothing only because it clears openStackTrace first.
- Evidence:
  - fact: `StreamWrapper.java:77` discards the Cleanable: `Driver.getCleanerInstance().register(this, finalizeAction);`. `close()` calls `finalizeAction.onClean(false)` (line 106), which never reaches `LazyCleaner.remove`.
  - fact: `StreamWrapperCleaningAction.java:44` logs whenever `leak` is true, with no check that the action already ran.
  - fact: `SimpleParameterList.java:416` closes the wrapper in try-with-resources after sending it.
  - fact: Run at the head: wrap 100000 bytes, close(), drop the reference, System.gc(). The watched count is 1 after close(), then `WARNING: Finalizing a StreamWrapper that was never closed:` is logged.
  - fact: `PgConnection.java:371` also discards the Cleanable and `close()` calls `finalizeAction.onClean(false)` (line 844). Run against a stub server: the watched count is still 1 right after Connection.close().
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[100000]));
  w.close();
  // current: Driver.getCleanerInstance().getWatchedCount() == 1; expected: 0
  w = null;
  System.gc();
  // current: WARNING "Finalizing a StreamWrapper that was never closed:"; expected: no log record
  ```

- Proposed solution: Fixed by the change F31 asks for, in which close() ends the registration through its Cleanable and the action runs once. If F31 is deferred, take the move of StreamWrapper to the cleaner out of this change.
- Retest: After close() of a file-backed StreamWrapper, and after PgConnection.close(), the cleaner no longer watches the object and forcing GC logs no leak warning. An abandoned wrapper still has its temporary file deleted, and a failing PgConnection.close() still throws SQLException.
- Introduced by: 4b80bc5a

### F31 major: Both cleaner registrations discard the Cleanable and watch an object whose lifetime is not that of the socket or temporary file, so the cleanup is run, kept, or lost at the wrong time. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:83-85` · Confidence: high

- Problem: close() and abort() leave the object watched, and a constructor that fails after opening the connection leaves nothing watching it. The same choice of owner decides what happens to a copy handle held without its connection and to a stream parameter sent twice, which fail at the base too.
- Evidence:
  - fact: The change adds `PgConnection.java:371` and `StreamWrapper.java:77`, and both ignore what `register` returns. `PgConnection.java:844` and `StreamWrapper.java:106` call the action directly, and `abort()` at `PgConnection.java:1301-1303` calls neither.
  - fact: Run at the head: after `abort()` the watched count stays 1; after `close()` of a disk-backed wrapper it stays 1 and collection logs a leak; a constructor failing on `databaseMetadataCacheFields=abc` sends no Terminate.
  - fact: `Cleanable.clean()` reaches `Node.onClean` (`LazyCleaner.java:178-193`), which catches every `Throwable` and only logs it.
- Proposed solution: Give each resource one owner that registers as soon as it acquires the resource, keeps the Cleanable, and ends the watch only through it. For the socket, the owner is an object that the connection and every copy and replication handle hold, such as the query executor; close() and abort() both end its registration, and a constructor that fails drops it. abort() must still close the socket first, so that the close action sends no Terminate and does not block. For the temporary file, the owner is the StreamWrapper, which deletes the file on every failed exit from its constructor and releases it only when no parameter list can send it again. An explicit close() must still see a failure of the action, which Cleanable.clean() swallows today, or PgConnection.close() stops throwing "Unable to close connection properly". Sites, all under pgjdbc/src/main/java/org/postgresql/: wrong: jdbc/PgConnection.java:371 (registration), core/v3/CopyOperationImpl.java:25 and core/v3/replication/V3PGReplicationStream.java:32 (what a handle keeps reachable), jdbc/PgConnection.java:836 (close), jdbc/PgConnection.java:1301 (abort), util/StreamWrapper.java:64 (failed spooling), util/StreamWrapper.java:103 (close), core/v3/SimpleParameterList.java:416 (release after send). Right, and to stay so: util/StreamWrapper.java:34, 41 and 79 (nothing to release, not watched), util/StreamWrapper.java:77 (action holds no reference to the wrapper), util/LazyCleaner.java:67, 83, 118 and 142, Driver.java:367 (closes a connection that arrives after the timeout). The handle and resend cases are older than this change and can follow separately.
- Retest: After PgConnection.close(), after abort() and abort(executor), and after close() of a disk-backed StreamWrapper, the cleaner no longer watches the object and forcing GC logs no leak. A constructor that fails after opening the connection ends with the server receiving Terminate. A failing PgConnection.close() still throws SQLException.

### F34 major, pre-existing: An IOException while a large stream parameter is spooled to disk leaves the temporary file behind, with nothing registered to delete it. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:64` (outside the diff) · Confidence: high

- Problem: A client upload that breaks after 51200 bytes, or a full temporary directory, leaves a file holding the parameter data on every such call.
- Evidence:
  - fact: `StreamWrapper.java:56` creates the file; line 64 deletes it for `RuntimeException | Error | PSQLException` only; the IOException goes to line 84, which wraps it. The registration at line 77 is never reached.
  - fact: Run at the head and the base: a stream that throws IOException after 60000 bytes leaves 1 `postgres-pgjdbc-stream*.tmp` file after GC; one that throws RuntimeException leaves 0.
  - fact: Run with `IOException` added to the catch clause: 0 files left.
- Reproducer:

  ```java
  InputStream in = new InputStream() {
    int n;
    public int read() { return 0; }
    public int read(byte[] b) throws IOException {
      if (n > 60000) throw new IOException("client went away");
      n += b.length;
      return b.length;
    }
  };
  new StreamWrapper(in); // throws PSQLException
  // current: one postgres-pgjdbc-stream*.tmp file remains; expected: none
  ```

- Proposed solution: Add IOException to the catch clause that deletes the temporary file.
- Retest: A constructor that fails with IOException from the input stream after 51200 bytes, and one that fails writing or closing the temporary file, both leave no postgres-pgjdbc-stream file.
- Disposition: extend_scope
- Follow-up: not filed

### F5 minor: PgConnection is registered with the cleaner on the constructor's last line, so a constructor that throws after creating finalizeAction no longer closes the backend connection. (concurrency-lifecycle, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: The removed finalize() sent Terminate once the action was collected. Now the socket is left to the JDK's own cleanup and the server sees an unexpected EOF.
- Evidence:
  - fact: `finalizeAction` is assigned at `PgConnection.java:345`; `register` is at line 371; `PGProperty.DATABASE_METADATA_CACHE_FIELDS.getInt(info)` (line 364) can throw in between.
  - fact: Run against a stub server with `databaseMetadataCacheFields=abc` and `databaseMetadataCacheFieldsMiB=abc`, then repeated GC: at the base the server receives Terminate, at the head EOF without it. With `stringtype=abc`, which throws before line 345, neither sends it.
- Reproducer:

  ```java
  props.setProperty("databaseMetadataCacheFields", "abc");
  DriverManager.getConnection(url, props); // throws PSQLException
  // after GC, current: server reads EOF; expected: server reads Terminate ('X')
  ```

- Proposed solution: Fixed by the change F31 asks for, in which the socket's owner is registered as soon as the socket is acquired, which also covers a failure before line 345. If F31 is deferred, this is deferred with it.
- Retest: A connection attempt that fails on databaseMetadataCacheFields=abc, and one that fails on databaseMetadataCacheFieldsMiB=abc, both end with the server receiving Terminate.
- Introduced by: 24f376b1

### F17 minor: The note that the cleanup runs more than once was removed, though onClean still does (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:82-89` · Confidence: high

- Problem: Without the note, a maintainer can add a step that is not safe to repeat.
- Evidence:
  - fact: Removed: `// Implementation note: close() might be called multiple times (e.g. by the user, and from finalize()` / `// Please keep the implementation safe in those cases`.
  - fact: `PgConnection.java:844` calls `finalizeAction.onClean(false)`; `PgConnection.java:371` discards the `Cleanable`.
  - inference: After close(), the registration remains, so the cleaner calls `onClean(true)` again once the connection is collected.
- Proposed solution: Settled with F31, in which the action runs once through its Cleanable. If F31 is deferred, restore the note that onClean must tolerate repeated calls.
- Retest: Either the action runs at most once after close(), or a comment on onClean states that it must tolerate repeated calls.

### F35 minor, pre-existing: Connection.abort() leaves the connection watched by the cleaner, so garbage collection later logs that the aborted connection was never closed. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1301-1303` (outside the diff) · Confidence: high

- Problem: With logUnclosedConnections=true, code that correctly ends a connection with abort() gets a false leak report. The shared timer registration of a connection that used a query timeout is also held until the object is collected.
- Evidence:
  - fact: `PgConnection.java:1301-1303` calls only `queryExecutor.abort()`: it neither clears `openStackTrace`, nor releases the timer, nor ends the cleaner registration made at line 371.
  - fact: Run at the head against a stub server: after `abort(Runnable::run)`, `isClosed()` is true and the watched count stays 1; after GC `WARNING: Finalizing a Connection that was never closed:` is logged. The base logs the same warning from `finalize()`.
  - inference: `releaseTimer()` is reached from `onClean` only, so it waits for the collection after an abort.
- Reproducer:

  ```java
  props.setProperty("logUnclosedConnections", "true");
  Connection c = DriverManager.getConnection(url, props);
  c.abort(Runnable::run);
  c = null;
  System.gc();
  // current: WARNING "Finalizing a Connection that was never closed:"; expected: no log record
  ```

- Proposed solution: Fixed by the change F31 asks for, in which abort() ends the registration as close() does, without sending Terminate or blocking. If F31 is deferred, this is deferred with it.
- Retest: With logUnclosedConnections=true, after abort() the cleaner no longer watches the connection and GC logs nothing. The same holds when the abort runs on another thread through abort(executor) on a connection that had run a statement with a query timeout, and the shared timer is released without waiting for GC.
- Disposition: extend_scope
- Follow-up: not filed

## Class C5: The two cleanups moved off finalize() have no tests

Root cause: The added tests exercise LazyCleaner alone, not the stream and connection cleanup that now depend on it.

### F3 major: No test checks that the temporary file of a large StreamWrapper is deleted, either by close() or by the cleaner after the wrapper is abandoned (tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76-77` · Confidence: high

- Problem: Removing the register() call or the call in close() would leave temporary files behind with no test failing. These tests need no server.
- Evidence:
  - fact: Coverage report: StreamWrapper.java 0/5 changed lines executed (76, 77, 94, 104, 106) and StreamWrapperCleaningAction.java 0/4, 0/2 branches (25, 29, 44, 45), in a run without a database.
  - fact: PIT: NO_COVERAGE for the removed call at StreamWrapper.java:106 and for both conditional mutants at StreamWrapperCleaningAction.java:44.
  - fact: No file under pgjdbc/src/test names StreamWrapper. BinaryStreamTest.java:57 sends a 200 KiB stream of unknown length through a server, and asserts the stored bytes, not the temporary file.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[60000]));
  // one new postgres-pgjdbc-stream*.tmp exists
  w.close();
  // expected: the file is gone
  // second case: drop the reference without close(), System.gc(), wait: the file is gone
  ```

- Proposed solution: Cover both paths: close() deletes the file and logs no leak warning; an abandoned wrapper has its file deleted.
- Retest: Tests exist that fail when StreamWrapper.java:77 is removed and when StreamWrapper.java:106 (or its replacement) is removed.

### F4 major: No test checks that an abandoned connection is closed by the cleaner and reported, or that a closed one is not reported (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:83-89` · Confidence: high

- Problem: Removing the register() call in PgConnection, or inverting the `leak` condition, would not fail any test.
- Evidence:
  - fact: PIT: the four conditional mutants at PgConnectionFinalizeAction.java:84 are NO_COVERAGE; coverage lists 0 of 4 branches on that line (run without a database).
  - fact: A search of pgjdbc/src/test for "never closed", "logUnclosed", "LOG_UNCLOSED" and "PgConnectionFinalize" finds no test of the warning or of the cleanup of an unreferenced connection.
  - inference: Tests that need a server execute PgConnection.java:371, but none that was found would fail without it.
- Reproducer:

  ```java
  new PgConnectionFinalizeAction(new ResourceLock(), new Throwable(), closeable).onClean(true);
  // expected: closeable closed, one WARNING
  // with onClean(false): closeable closed, no record
  ```

- Proposed solution: A small test of PgConnectionFinalizeAction.onClean for leak true and false (the close action runs; the warning appears only for a leak with a stack trace), and a server test that abandons a connection opened with logUnclosedConnections and waits for the warning and the closed backend, which also shows that nothing keeps the connection reachable.
- Retest: A test fails when PgConnection.java:371 is removed, and a test fails when `leak &&` is removed from PgConnectionFinalizeAction.java:84.

## Findings without a class

### F2 major: The cleaner thread inherits the context class loader of whichever thread first registers, which can keep a web application's class loader from being unloaded. (concurrency-lifecycle, reliability, architecture)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55-57` · Confidence: high

- Problem: The thread is started lazily by whichever application thread first registers, and it lives while anything is registered. With a driver shared by several applications, one application's loader stays reachable after undeploy while another holds a connection.
- Evidence:
  - fact: The thread factory at `LazyCleaner.java:55-57` sets only the name and the daemon flag.
  - fact: `SharedTimer.getTimer()` sets the context class loader to null while creating its thread, "to avoid TimerThread preventing current contextClassLoader - which may be the ClassLoader of a web application - from being GC:ed."
  - fact: Run at the head: with a fresh URLClassLoader as context loader while creating a file-backed StreamWrapper, the thread "Cleaner" reports that loader after the caller has restored its own.
  - inference: The retention after undeploy follows from the thread's lifetime; no container was run.
- Reproducer:

  ```java
  Thread.currentThread().setContextClassLoader(appLoader);
  new StreamWrapper(new ByteArrayInputStream(new byte[100000]));
  // thread "Cleaner": getContextClassLoader() == appLoader (current); expected: not appLoader
  ```

- Suggestion:

  ```java
          Thread thread = new Thread(runnable, threadName);
          thread.setContextClassLoader(null);
          thread.setDaemon(true);
          return thread;
  ```

- Retest: Register from a thread whose context class loader is a fresh loader: the cleaner thread's getContextClassLoader() is not that loader, also for a thread restarted after the cleaner went idle.

### F6 minor: The cleaner's thread TTL of 10 is in milliseconds, so the thread wakes about 100 times a second while any connection or disk-backed stream is registered. (correctness, performance, comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: An idle application with one pooled connection pays these wakeups permanently, and once nothing is registered the thread exits after 10 ms, so short-lived use keeps creating threads.
- Evidence:
  - fact: `Driver.java:71`: `new LazyCleaner(10, "Cleaner")`.
  - fact: `LazyCleaner.java:122` calls `queue.remove(threadTtl)`, which takes milliseconds; on timeout the loop repeats while any node is registered.
  - fact: Run at the head with one registered wrapper: the thread's ThreadMXBean waited count rose by 199 in 2 s.
- Proposed solution: Use a TTL in seconds, such as 30000 ms, with the unit visible at the call site. A collected reference is still delivered at once, so cleanup is not delayed; the idle thread then outlives the last registration by up to that long.
- Retest: With one idle registration, the cleaner thread's waited count rises by at most a few over 2 s.
- Introduced by: 24f376b1

### F9 minor: Await.until has no deadline or message, and the tests have no timeout, so a cleaner regression hangs the run instead of failing a test (tests, reliability)

`pgjdbc/src/test/java/org/postgresql/util/Await.java:26-30` · Confidence: high

- Problem: A lost cleanup, or a System.gc() that does not enqueue the reference, leaves the run stuck with no report of which condition was awaited.
- Evidence:
  - fact: Await.java:27-29 loops until the condition holds; LazyCleanerTest uses it for every wait and none of its @Test annotations sets a timeout.
  - fact: In the mutation run, 22 of 43 killed mutants, all in LazyCleaner.java, were killed by timeout rather than by an assertion.
  - inference: The build sets junit.jupiter.execution.timeout.default, which does not apply to these JUnit 4 tests.
- Proposed solution: Give the wait a bound that only a hang reaches, and fail with what was awaited and the last state (for example the watched count and whether the thread runs).
- Retest: With LazyCleaner.java:124 removed, each affected test fails within a bounded time with a message naming the awaited condition.

### F13 minor: The new cleaner thread is named just "Cleaner", so a thread dump does not show that it belongs to the PostgreSQL driver. (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: An operator cannot attribute it to the driver, and it is easy to confuse with the JDK's `Common-Cleaner`.
- Evidence:
  - fact: `Driver.java:71`: `new LazyCleaner(10, "Cleaner")`.
  - fact: `SharedTimer` names its thread `PostgreSQL-JDBC-SharedTimer-<n>`.
- Suggestion:

  ```java
    private static final LazyCleaner CLEANER = new LazyCleaner(10, "PostgreSQL-JDBC-Cleaner");
  ```

- Retest: With a connection open, the cleaner thread's name in Thread.getAllStackTraces() contains PostgreSQL-JDBC.
- Introduced by: 24f376b1

### F16 minor: The new public LazyCleaner, its CleaningAction and register() document none of the rules a caller depends on. (concurrency-lifecycle, comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:33-42` · Confidence: high

- Problem: A caller cannot tell that the action must not strongly reference the registered object (or it is never collected), that it runs at most once, on the closing thread or on the one shared cleaner thread where a slow action delays all others, what `leak` means, or that threadTtl is in milliseconds. setKeepThreadAlive registers the cleaner itself with a null action, which reads as a mistake without a comment.
- Evidence:
  - fact: No Javadoc on `LazyCleaner`, `Cleanable`, `CleaningAction`, `register`, or `setKeepThreadAlive`; `keepAliveCleanable = register(this, null);` at line 73.
  - fact: The cleaner thread calls `ref.onClean(true)` inline in its only loop (`LazyCleaner.java:122-124`), and `Node` holds `action` strongly.
- Proposed solution: Add a class comment and comments on register() and onClean that state these rules.
- Retest: The class, register() and CleaningAction document the reachability rule, the meaning of leak, the calling thread and the unit of threadTtl.

### F23 minor: Does the distribution need the Apache License 2.0 text for the vendored LazyCleaner, and which upstream revision was copied? (question) (security, change-reach)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:6-21` · Confidence: medium

- Problem: The code comes under Apache-2.0 into a BSD-2-Clause project. Apache-2.0 section 4(a) asks that recipients get a copy of the license, and without a source revision later upstream fixes cannot be tracked.
- Evidence:
  - fact: LazyCleaner.java:6-21 names "Copyright 2022 Juan Lopes" and the license URL, with no source project or revision; Await.java and LazyCleanerTest.java carry the same header.
  - fact: The root LICENSE is BSD-2-Clause, and renderShadedLicense in pgjdbc/build.gradle.kts collects licenses of shaded dependencies only.
  - fact: `pgjdbc/build.gradle.kts` renders the jar LICENSE from the root `LICENSE` and `getShadedDependencyLicenses`; the root `LICENSE` has no Apache text and `licenses/` holds only scram and stringprep.
  - inference: The built jar was not inspected.
- Retest: The header names the upstream repository and revision, and the maintainers state how Apache-2.0 section 4 is met for the released jar (or the code carries a license that needs nothing more).
- Introduced by: f88b5367

### F24 minor: Making the public class StreamWrapper final breaks any code that subclasses it, with no migration path stated. (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28` · Confidence: high

- Problem: A subclass compiled against the base fails to load. External subclasses are unlikely, since no public API accepts a StreamWrapper.
- Evidence:
  - fact: StreamWrapper.java:28: public final class StreamWrapper; at the base it is not final.
  - fact: Commit 9e39f46 gives only "Checker will complain about Uninitialized otherwise".
  - fact: `CONTRIBUTING.md:37-39`: a breaking change gets a new major version and is not acceptable in a minor or patch update.
- Proposed solution: Keep the class non-final and satisfy the checker at the register(this, ...) call, or state in the description and changelog that the class is now final.
- Retest: A subclass of StreamWrapper still compiles and loads, or the changelog announces the break.
- Introduced by: 9e39f461

### F26 nit: getWatchedCount() and isThreadRunning() read fields without the lock that guards their writes. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87-93` · Confidence: high

- Problem: A caller on another thread may see stale values, and the tests rely on visibility nothing guarantees.
- Evidence:
  - fact: `threadRunning` and `watchedCount` are plain fields written inside `synchronized` add/remove/checkEmpty (`LazyCleaner.java:95-165`); the public getters at lines 87-93 are not synchronized.
  - fact: `LazyCleanerTest.testPhantomCleaner` waits on `!t.isThreadRunning()` and then reads `collected`, a HashMap written from the cleaner thread.
- Suggestion:

  ```java
    public synchronized int getWatchedCount() {
      return watchedCount;
    }

    public synchronized boolean isThreadRunning() {
      return threadRunning;
    }
  ```

- Retest: Both getters read under the same monitor as the writes, or the fields are volatile or atomic.
- Introduced by: f88b5367

### F27 nit: A commented-out requireNonNull is labeled a reachability fence that the code does not have; delete it. (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:175` · Confidence: high

- Problem: A reader may believe the constructor keeps the referent reachable.
- Evidence:
  - fact: `//Objects.requireNonNull(referent); // poor man`s reachabilityFence`
- Retest: The line is gone.
- Introduced by: f88b5367

### F28 nit: The test names do not state a scenario or outcome, and testGetThread and testPhantomCleaner each chain two behaviors (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:110-111` · Confidence: high

- Problem: testGetThread tests surviving an interrupt and a throwing action, and testPhantomCleaner tests explicit clean() and cleanup after collection. A failure or hang in one hides the other, and the name does not say which broke.
- Evidence:
  - fact: LazyCleanerTest.java:41, 82, 111: testPhantomCleaner, testForceThreadAlive, testGetThread.
  - fact: LazyCleanerTest.java:115-139 registers a throwing action, then interrupts the thread, then collects the object; nothing asserts that the action ran.
- Proposed solution: Split by behavior and name each for its outcome, such as anInterruptDoesNotStopTheCleanerThread and aThrowingActionDoesNotStopLaterCleanups; the latter needs a second registration that must still be cleaned, and an assertion that the throwing action ran.
- Retest: Each test in LazyCleanerTest exercises one behavior and is named for its outcome, and the test with a throwing action asserts that the action ran.

## Class C2: Text and names still describe finalizers

Root cause: The change replaced finalize() without updating the comments, documentation and names that describe it.

### F18 minor: The finalizeAction field comment still describes .finalize(), which the change removes (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:139-145` (outside the diff) · Confidence: high

- Problem: The action has no `finalize()` any more; the field now holds the object registered with the cleaner. The constraint that matters now, that the action must not reference the `PgConnection` or the connection is never collected, is not stated.
- Evidence:
  - fact: `This field keeps finalize action alive, so its .finalize() method is called only when the connection itself becomes unreachable.`
- Proposed solution: Describe the current mechanism: the cleaner runs the action after the connection becomes unreachable, so the action must not refer back to it.
- Retest: No comment in PgConnection mentions a finalize() method of the action.

### F19 minor, pre-existing: The comment in close() says a connection whose constructor threw is still in the finalizer queue, but nothing is registered on that path. (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:838-839` (outside the diff) · Confidence: high

- Problem: A maintainer would believe cleanup is covered on this path.
- Evidence:
  - fact: `PgConnection.java:839`: `When that happens the connection is still registered in the finalizer queue, so it gets finalized`; `register` is at line 371, at the end of the constructor.
  - fact: The same comment is at the base, lines 836-837, where `queryExecutor == null` also meant nothing was registered.
- Proposed solution: Drop the sentence about the finalizer queue.
- Retest: The comment makes no claim about a queue or finalization that the constructor does not perform.
- Disposition: extend_scope
- Follow-up: not filed

### F20 minor: The logUnclosedConnections documentation still says a finalize() method closes and reports leaked connections. (change-reach, docs-pages)

`docs/content/documentation/use.md:173-175` (outside the diff) · Confidence: high

- Problem: A reader debugging a leak looks for a finalize() call that no longer exists.
- Evidence:
  - fact: `docs/content/documentation/use.md:173-175`: "the `finalize()` method will be called which will close the `Connection` ... The usage of a finalizer is just a stopgap solution ... if the `finalize()` method is reached".
  - fact: This change removes both finalize() overrides; cleanup runs from LazyCleaner's thread.
- Proposed solution: State that after a leaked Connection is garbage collected the driver closes it from a background cleaner thread and, with logUnclosedConnections, logs the stack trace of where it was opened.
- Retest: The entry does not mention finalize() or a finalizer and matches the cleanup the code performs.

### F21 minor: The finalizeAction members and the PgConnectionFinalizeAction class still say "finalize" for cleanup that no longer uses finalizers. (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:144` · Confidence: high

- Problem: A maintainer expects Object.finalize().
- Evidence:
  - fact: `StreamWrapper.java:144`: `private @Nullable StreamWrapperCleaningAction finalizeAction;`.
  - fact: The connection's class is still `PgConnectionFinalizeAction` although it implements `LazyCleaner.CleaningAction`.
- Proposed solution: Use "cleaning action", the term of the new interface, for both finalizeAction members and PgConnectionFinalizeAction.
- Retest: No class or member whose cleanup the change moved to LazyCleaner is named for finalizing.

## Class C3: The abandoned-stream record was modeled on the Connection warning

Root cause: The new record copies the Connection warning without its opt-in and its stack trace.

### F11 minor: An unclosed stream parameter now logs a WARNING by default, even after its statement was executed and closed with preferQueryMode=simple, while an abandoned Connection is reported only when logUnclosedConnections is set. (least-surprise)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-46` · Confidence: high

- Problem: A statement dropped without being executed used to delete its temporary file silently, and in simple query mode so did every executed one, since only the extended protocol closes the wrapper. Both now warn; the user cannot close the internal StreamWrapper the message names, and only the logger level controls it.
- Evidence:
  - fact: Base `StreamWrapperFinalizeAction.finalize()` only called `close()` and logged nothing.
  - fact: `PgConnection.java:342-343` captures openStackTrace only when LOG_UNCLOSED_CONNECTIONS is true, and the Connection warning requires it.
  - fact: `SimpleParameterList.java:416`, in `writeV3Value`, is the only place the driver closes a StreamWrapper, and simple query mode does not call it.
  - fact: Run with preferQueryMode=simple: a 100000-byte setBinaryStream, executeUpdate(), PreparedStatement.close(), System.gc() logs `Finalizing a StreamWrapper that was never closed:` at the head and nothing at the base.
- Proposed solution: Log this at FINE, or not at all, unless there is a stated reason to warn; the temporary file is deleted either way.
- Retest: With default settings, abandoning a disk-backed StreamWrapper, and with preferQueryMode=simple executing and closing a statement that has a 100000-byte stream parameter, emit no WARNING after GC, or the description states why they should.
- Introduced by: 4b80bc5a

### F12 minor: The StreamWrapper leak message ends in a colon with nothing after it and identifies nothing about the leak. (correctness, naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:45` · Confidence: high

- Problem: The reader cannot tell which temporary file or parameter is meant. The Connection warning it copies ends in a colon because a stack trace follows it.
- Evidence:
  - fact: `StreamWrapperCleaningAction.java:45`: `LOGGER.log(Level.WARNING, GT.tr("Finalizing a StreamWrapper that was never closed:"));` passes no argument or throwable.
  - fact: `PgConnectionFinalizeAction.java:85` passes `openStackTrace` after the same kind of message.
- Proposed solution: If the record stays, at any level, pass the temporary file and end the sentence: `Deleting the temporary file /tmp/postgres-pgjdbc-stream123.tmp of a stream parameter that was never sent to the server`. "Never sent" holds only once close() no longer leads to this record.
- Retest: The record for an abandoned disk-backed wrapper identifies the temporary file or where it came from and does not end in a colon, or no record is emitted.
- Introduced by: 4b80bc5a

## Class C4: The copied cleaner is exposed as general-purpose public API

Root cause: LazyCleaner was brought in as a general library and published from Driver, although the driver needs only an internal helper.

### F14 minor: The shared cleaner is exposed as a new public method on Driver, so an internal utility becomes public API and StreamWrapper now depends on the Driver class. (architecture)

`pgjdbc/src/main/java/org/postgresql/Driver.java:802-804` · Confidence: high

- Problem: Once released, getCleanerInstance() and the public LazyCleaner types it returns are a contract that callers may use (including setKeepThreadAlive on the driver-wide instance). util.StreamWrapper also triggers Driver's static registration.
- Evidence:
  - fact: Driver.java:802: public static LazyCleaner getCleanerInstance(); its only callers are PgConnection.java:371 and StreamWrapper.java:77.
  - fact: The OSGi bundle exports org.postgresql.* (pgjdbc/build.gradle.kts, -exportcontents).
- Proposed solution: Keep the singleton with LazyCleaner or in an internal package (org.postgresql.util.internal) instead of adding it to Driver, or mark it as internal API.
- Retest: Driver gains no public method, or the method and LazyCleaner are documented as internal; StreamWrapper does not import org.postgresql.Driver.
- Introduced by: 4b80bc5a

### F15 minor: The Javadoc of the new public getCleanerInstance() does not say what the cleaner is for or who shares it (naive-reader)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-802` · Confidence: high

- Problem: "Instead of passing this all the way down" has no antecedent for "this", and `@return instance of LazyCleaner` repeats the signature. A reader cannot tell that one cleaner is shared by the whole driver, that `PgConnection` uses it as well as `StreamWrapper`, or whether code outside the driver may call this public method.
- Evidence:
  - fact: `PgConnection.java:371` and `StreamWrapper.java:77` both call `Driver.getCleanerInstance()`.
- Proposed solution: Settled with F14 if that change states what the cleaner does, that the driver shares it, and that it is internal. If F14 is deferred, make the Javadoc state those three things without the unresolved "this".
- Retest: The comment states what the returned cleaner does and that it is shared, without an unresolved "this".
- Introduced by: 4b80bc5a

### F25 minor: setKeepThreadAlive and its keepAliveCleanable field have no caller in the driver. (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67-81` · Confidence: high

- Problem: The vendored class carries a second way to control the thread's lifetime that only its own test exercises, and it is public on the driver-wide instance.
- Evidence:
  - fact: A search of pgjdbc/src finds setKeepThreadAlive only in LazyCleaner.java and LazyCleanerTest.java.
- Proposed solution: Remove the method, the field, and the test of it, keeping a test that restarts the thread after it exits: testForceThreadAlive is the only one that does.
- Retest: No unused keep-alive member remains in LazyCleaner, or a driver caller uses it.
- Introduced by: f88b5367

### F30 nit: No test checks what setKeepThreadAlive returns when the state does not change (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:68-70` · Confidence: high

- Problem: A caller that chains on the method would get null on a repeated call with no test failing.
- Evidence:
  - fact: PIT survivor: `return this` replaced by null at line 69. LazyCleanerTest.java:97 ignores the return value of the repeated call.
- Proposed solution: Moot if F25 removes the method. If F25 is deferred, assert assertSame(t, t.setKeepThreadAlive(true)) on the repeated call.
- Retest: The method is gone, or a test fails when line 69 returns null.

## Class C6: LazyCleanerTest observes little beyond the flag and count

Root cause: The tests copied with the class wait on threadRunning and watchedCount and do not observe threads or individual registrations.

### F7 minor: No test cleans one of several registrations and checks that the others stay watched, so broken list linking passes (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:104-108` · Confidence: high

- Problem: With the list mislinked, cleaning one object empties the list and the thread stops while other objects are still registered, so their leaks are never cleaned.
- Evidence:
  - fact: PIT survivors: `first != null` replaced by false in add (line 104) and `first == node` replaced by true in remove (line 149).
  - fact: Run by hand, all three LazyCleanerTest tests pass with either mutation. A test that registers two objects, cleans one and checks isThreadRunning() 200 ms later passes at the head and fails with the mutation.
  - fact: testPhantomCleaner cleans one of three (LazyCleanerTest.java:66) and then releases all the others at once, asserting only after the thread has stopped.
- Reproducer:

  ```java
  Object x = new Object(), y = new Object();
  t.register(x, null);
  Cleanable b = t.register(y, null);
  b.clean();
  Thread.sleep(200);
  assertTrue(t.isThreadRunning()); // false with line 104 mutated; clean the first one instead for line 149
  // keep x and y reachable until here
  ```

- Retest: Tests that clean the newer and the older of two live registrations, and assert that the other one is still watched and is cleaned once released, fail with the mutations at lines 104 and 149.

### F8 minor: LazyCleanerTest passes when the cleaner thread never exits or when every registration starts another thread (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:95-101` · Confidence: high

- Problem: The tests read only the threadRunning flag and never look at the threads. Starting a single thread on demand and ending it when nothing is watched is what the class is for.
- Evidence:
  - fact: PIT survivors: `return true` to `return false` in checkEmpty (line 98), the checkEmpty() condition in run (line 125), and `!threadRunning` in add (line 111).
  - fact: Run by hand, all three LazyCleanerTest tests pass with line 98 changed to `return false;`, and with line 111 changed to `if (true)`.
- Reproducer:

  ```java
  LazyCleaner c = new LazyCleaner(10, recordingFactory);
  Cleanable a = c.register(new Object(), null);
  Cleanable b = c.register(new Object(), null);
  assertEquals(1, threads.size()); // line 111 mutated: 2
  a.clean();
  b.clean();
  threads.get(0).join(2000);
  assertFalse(threads.get(0).isAlive()); // line 98 mutated: still alive
  ```

- Proposed solution: Pass a ThreadFactory that records the threads it creates; assert that two registrations create one thread and that the thread terminates after the last object is cleaned.
- Retest: A test fails with `return false;` at LazyCleaner.java:98 and another assertion or test fails with `if (true)` at line 111.

### F10 minor: No test checks that the cleaner thread is a daemon (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55-57` · Confidence: high

- Problem: A non-daemon thread would delay JVM exit for as long as any connection or stream stays registered.
- Evidence:
  - fact: PIT survivor: removed call to Thread::setDaemon at LazyCleaner.java:56, reached by all three tests.
- Reproducer:

  ```java
  assertTrue(getThreadByName(threadName).isDaemon());
  ```

- Retest: A test fails when LazyCleaner.java:56 is removed.

### F29 nit: No test covers a ThreadFactory that returns null (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135-139` · Confidence: high

- Problem: The public constructor accepts any ThreadFactory, whose contract allows null; the fallback that leaves the cleaner not running, and able to retry on the next registration, is unexercised.
- Evidence:
  - fact: Coverage: line 139 `return false;` not executed, 1 of 2 branches at line 135. PIT: line 135 survived, line 139 NO_COVERAGE.
- Reproducer:

  ```java
  LazyCleaner t = new LazyCleaner(10, r -> null);
  t.register(new Object(), null);
  assertFalse(t.isThreadRunning()); // and clean() still works
  ```

- Retest: A test fails when line 139 returns true.

## Held until the code is settled

### F22 minor: The branch's messages never say why finalizers are replaced or what changes for users (change-description)

no line · Confidence: high

- Problem: A squash merge would leave `git log` with these subjects.
- Evidence:
  - fact: Commit subjects of 05b129f..9e39f46 include `fix: use lazycleaner implementation to remove finalizer WIP`, `Use LazyCleaner for StreamWrapper finalize()`, and otherwise mostly `checkstyle`, `checker`, `nullness`; there is no other description.
  - fact: None states the problem with finalize(), the new daemon thread, the new StreamWrapper warning, or the new public API; `Make StreamWrapper final. Checker will complain about Uninitialized otherwise` does not say a public class can no longer be subclassed.
  - fact: The last commits on the base are squash merges ending in `(#n)`.
- Proposed solution: Title the request by its effect, for example `Replace finalize() with a phantom-reference cleaner for Connection and StreamWrapper`, drop `WIP`, and describe the reason, the new thread and warning, and the `final` on StreamWrapper.
- Retest: The title and description name the component and effect, give the reason, and list the user-visible changes including StreamWrapper becoming final.

## Older than this change

### F32 major, pre-existing: The cleaner watches the PgConnection object, so it terminates the session while a COPY or replication handle that uses the same socket is still in use. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: CopyIn, CopyOut, CopyDual, PGCopyInputStream, PGCopyOutputStream and PGReplicationStream do not reference the connection, so a caller who keeps only the handle, which the public API allows, has it broken by a garbage collection.
- Evidence:
  - fact: `PgConnection.java:371` registers `this`. `CopyOperationImpl.java:20` holds `QueryExecutorImpl queryExecutor` only, and `V3PGReplicationStream.java:32` holds `CopyDual copyDual` only; no class under `core/v3` references the connection.
  - fact: Run at the head and the base against a stub server: a method returns `new PGCopyOutputStream(c.unwrap(PGConnection.class), "COPY t FROM STDIN")` and drops `c`; after GC the server receives Terminate in the middle of the copy, and writing and ending the copy fails with `Database connection failed when ending copy` (`Stream closed`). With `c` held, the copy returns 1 row.
  - fact: Run with -Xcomp at the head and the base: `c.unwrap(PGConnection.class).getCopyAPI().copyIn(sql, in)`, with `c` a local not used afterwards and `in` calling System.gc(), fails with `Stream closed` and the server receives Terminate.
  - inference: A PGReplicationStream kept without its connection would be terminated the same way, since it reaches the socket through the same executor.
- Reproducer:

  ```java
  static CopyIn open(String url) throws SQLException {
    Connection c = DriverManager.getConnection(url);
    return new PGCopyOutputStream(c.unwrap(PGConnection.class), "COPY t FROM STDIN");
  }
  CopyIn out = open(url);
  System.gc(); // then wait for the cleaner thread
  out.writeToCopy(row, 0, row.length);
  out.endCopy();
  // current: PSQLException "Database connection failed when ending copy"; expected: 1 row copied
  ```

- Proposed solution: The socket should be cleaned only once nothing that can use it is reachable: watch the object that the connection and every copy and replication handle hold strongly (the query executor), or have each handle hold the connection.
- Retest: With the connection reference dropped and GC forced, a PGCopyOutputStream and a CopyOut obtained from it still complete, and a PGReplicationStream still reads; once the handle is dropped too, the server receives Terminate.
- Disposition: follow_up
- Follow-up: not filed

### F33 major, pre-existing: Sending a disk-backed stream parameter deletes its temporary file although the statement still holds it, so executing again throws NullPointerException and leaves the connection unusable. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/SimpleParameterList.java:415-419` (outside the diff) · Confidence: high

- Problem: This happens for a stream without a length above 51200 bytes when the statement is executed twice without setting the parameter again, or batched twice; a smaller stream works. The exception escapes in the middle of the Bind message, so the next command on the connection blocks. The base does the same.
- Evidence:
  - fact: `SimpleParameterList.java:416` closes the wrapper after sending it; `StreamWrapper.close` sets `finalizeAction = null`, and `getStream()` then falls to `castNonNull(rawData)` (`StreamWrapper.java:99`), which is null for a disk-backed wrapper. The parameter list, and each `copy()` made by addBatch (line 435), keep the same instance.
  - fact: Run at the head and the base against a stub server: with 1000 bytes a second executeUpdate() and a two-entry batch succeed; with 100000 bytes both throw `NullPointerException: Cannot read the array length because "buf" is null`.
  - fact: Run at the head and the base with socketTimeout=3: after that NullPointerException `isClosed()` is false, and the next statement on the connection waits until the read times out.
  - inference: The driver's own retry (`PgStatement.java:424`) sends the same parameter list again, so it would fail the same way.
- Reproducer:

  ```java
  PreparedStatement ps = c.prepareStatement("INSERT INTO t VALUES (?)");
  ps.setBinaryStream(1, new ByteArrayInputStream(new byte[100000]));
  ps.executeUpdate();
  ps.executeUpdate();
  // current: NullPointerException; expected: the same 100000 bytes sent again
  ```

- Proposed solution: Keep the temporary file as long as a parameter list can still send the wrapper: do not close it after a send, and release it when the last holder drops it (parameters replaced or cleared, batch done, statement closed), with the cleaner as the fallback that reports no leak for a parameter that was sent. Each send has to open the file anew: StreamWrapperCleaningAction.getStream() caches the InputStream, so without that a second send reads from its end.
- Retest: For a 100000-byte stream set without a length, two executions, and a batch that adds the same parameter twice, send the full bytes each time; the temporary file is gone after the statement is closed or abandoned.
- Disposition: follow_up
- Follow-up: not filed
