# Review ledger: Use LazyCleaner instead of finalize() (05b129fe..9e39f461)

 · revision 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

Result: REQUEST_CHANGES (6 major, 19 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 3 of 419 lines (1%, imports), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 234 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage 69/84 changed lines, 28/38 branches; mutation 63 mutants, 42 killed (21 by timeout), 10 survived, 11 unreached; database-dependent tests failed for lack of a server); skipped: problem-fit (the commit messages claim no benefit to users and answer no feature request), result-fidelity (no value read as a result is computed, recorded, or emitted differently), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed), family-sweep (no family qualified: first round, no two findings formed a family); failed: none

## Class C1: The cleaner thread is not set up for running inside a host application

Root cause: The thread's context class loader, name and idle timeout were left at the copied class's defaults and test values.

### F2 major: The cleaner thread inherits the context class loader of whichever application thread first registers an object, which can pin a web application's class loader (concurrency-lifecycle,change-reach,architecture)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55` · Confidence: high

- Problem: The thread lives as long as anything is registered. Where several applications share the driver, a thread started by application A keeps A's class loader reachable after A is undeployed, for as long as application B holds a connection open.
- Evidence:
  - fact: `util/LazyCleaner.java:55-56` creates `new Thread(runnable, threadName)` and only sets the daemon flag.
  - fact: `util/SharedTimer.java:40-53` sets the context class loader to null around `new Timer(...)`, "to avoid TimerThread preventing current contextClassLoader - which may be the ClassLoader of a web application - from being GC:ed".
  - fact: Run at the head: registering from a thread whose context class loader is a fresh URLClassLoader starts a `Cleaner` thread with that loader as its context class loader.
- Reproducer:

  ```java
  ClassLoader app = new URLClassLoader(new URL[0]);
  Thread.currentThread().setContextClassLoader(app);
  new StreamWrapper(new ByteArrayInputStream(new byte[100_000]));
  // thread "Cleaner".getContextClassLoader(): actual app, expected not app
  ```

- Suggestion:

  ```java
          Thread thread = new Thread(runnable, threadName);
          thread.setContextClassLoader(null);
  ```

- Retest: Register an object from a thread with a custom context class loader: the cleaner thread's getContextClassLoader() is not that loader or a child of it, also for a thread started again after the previous one exited.

### F9 minor: With a 10 ms thread TTL the cleaner wakes about 100 times a second for as long as any connection is open (concurrency-lifecycle,reliability,performance)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: An idle application with a connection pool has a permanently polling thread, and one that opens and drops single objects creates a new thread after each gap of 10 ms. A longer timeout does not delay cleanup, because queue.remove returns as soon as a reference is enqueued.
- Evidence:
  - fact: `Driver.java:71`: `new LazyCleaner(10, "Cleaner")`; `LazyCleaner.java:122` calls `queue.remove(threadTtl)`, in milliseconds, and the loop ends only when nothing is registered.
  - fact: 10 is the value `LazyCleanerTest` uses so that the thread exits quickly.
- Proposed solution: Use an idle timeout of seconds, for example 30000 ms. The thread then also outlives the last registered object by up to that long, which delays unloading the driver's class loader by the same time.
- Retest: With one idle open connection the cleaner thread wakes at most about once a second.

### F10 minor: The cleaner thread is named just "Cleaner", so a thread dump or a container leak report does not show that it belongs to the PostgreSQL driver (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Evidence:
  - fact: `Driver.java:71`: `new LazyCleaner(10, "Cleaner")`. `util/SharedTimer.java` names its thread `PostgreSQL-JDBC-SharedTimer-<n>`.
- Suggestion:

  ```java
    private static final LazyCleaner CLEANER = new LazyCleaner(10, "PostgreSQL-JDBC-Cleaner");
  ```

- Retest: The thread's name identifies pgjdbc, for example `PostgreSQL-JDBC-Cleaner`.

## Class C2: The driver's use of the cleaner is untested

Root cause: The change adds tests for the copied class only, not for the StreamWrapper and PgConnection cleanup that moved onto it.

### F3 major: No test covers the StreamWrapper temp-file cleanup that moved to LazyCleaner, neither on `close()` nor when the wrapper is abandoned (tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76-77` · Confidence: high

- Problem: A test here needs no database and would have shown that a properly closed wrapper is later reported as never closed.
- Evidence:
  - fact: Diff coverage, in a run without a database: none of the 5 changed lines of `StreamWrapper.java` and none of the 4 of `StreamWrapperCleaningAction.java` executed.
  - fact: Mutation run: removing `finalizeAction.onClean(false)` at `StreamWrapper.java:106` and forcing the condition at `StreamWrapperCleaningAction.java:44` either way are reached by no test.
  - fact: No file under `pgjdbc/src/test` mentions StreamWrapper.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[60_000]));
  w.close();
  w = null; // then System.gc()
  // expected: temporary file gone, no warning
  // actual:   temporary file gone, then "Finalizing a StreamWrapper that was never closed:"
  ```

- Proposed solution: Tests over a stream larger than 51200 bytes: close() deletes the temporary file and nothing is logged afterwards; an abandoned wrapper has its file deleted and is reported.
- Retest: Tests exist that fail if close() stops deleting the temporary file, if an abandoned wrapper's file is not deleted, and if a closed wrapper is later reported as leaked (the last fails at the current head).

### F4 major: No test asserts what happens to a PgConnection that is abandoned or closed now that LazyCleaner replaces `finalize()` (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:83-86` · Confidence: high

- Problem: An abandoned connection has to be closed and reported, and a closed one must not be reported. No test observes either.
- Evidence:
  - fact: Diff coverage, in a run without a database: `PgConnectionFinalizeAction.java:85` and `PgConnection.java:371,844` not executed; all four conditional mutants on line 84 are reached by no test.
  - fact: No file under `pgjdbc/src/test` mentions the "never closed" warning or `logUnclosedConnections`.
  - inference: Database tests would execute lines 371 and 844 when they open and close connections, but none observes the leak path.
- Reproducer:

  ```java
  // open a connection with logUnclosedConnections=true, drop every reference without close(), System.gc()
  // expected: the backend session ends and "Finalizing a Connection that was never closed:" is logged
  ```

- Proposed solution: A database-free test of `PgConnectionFinalizeAction.onClean` for `leak` true and false, and a test with a server that abandons a connection and observes that it is closed and reported.
- Retest: A test fails when `PgConnection` does not register its action, and when `onClean` warns for `leak == false` or stays silent for an abandoned connection that has a stack trace.

## Class C3: LazyCleanerTest does not pin the cleaner's behavior

Root cause: The tests were copied with the class and observe it mainly through flags, held references and unbounded waits.

### F5 major: The LazyCleaner tests check the `threadRunning` flag but never the thread itself, so a cleaner thread that never exits, exits while objects are still watched, or is started once per `register` goes unnoticed (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:89-106` · Confidence: high

- Problem: The point of the class is one background thread that lives while something is watched and ends after `threadTtl`. A thread leak in every application that loads the driver would pass the tests.
- Evidence:
  - fact: Mutation run: these survived all tests: `LazyCleaner.java:98` `return true` replaced with `return false` (the thread never exits); the condition at `:125` forced false; the condition at `:111` forced true (a new thread per register).
  - fact: No test reaches the mutant of `LazyCleaner.java:100` (`return false`, the thread exits when the TTL expires while objects are watched).
  - fact: `LazyCleanerTest.java:89-95`: after `setKeepThreadAlive(true)` the only wait is for `isThreadRunning()`, already true when `register` returns; no step lets the 10 ms TTL pass while keep-alive is on.
- Reproducer:

  ```java
  AtomicReference<Thread> started = new AtomicReference<>(); // set by a counting ThreadFactory
  LazyCleaner t = new LazyCleaner(10, factory);
  Object referent = new Object(); // keep it strongly reachable while the thread is checked
  LazyCleaner.Cleanable cleanable = t.register(referent, action);
  // expected after several TTLs: started.get().isAlive(), one thread created
  cleanable.clean();
  // expected: started.get().join(timeout) ends the thread; today no assertion looks at it
  ```

- Proposed solution: Tests that observe the thread (for example through the `ThreadFactory` constructor): it stays alive past several TTLs while an object is watched, only one is created for several registrations, and it terminates once nothing is watched.
- Retest: A test fails when `checkEmpty` returns false after clearing the flag (thread never exits), when `add` starts a thread on every call, and when the thread exits on TTL while an object is still watched.

### F6 major: `testPhantomCleaner` keeps every `Cleanable` in a local list, so it passes even when LazyCleaner does not keep registered references reachable (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:49-59` · Confidence: high

- Problem: `PgConnection` and `StreamWrapper` discard the `Cleanable` that `register` returns, so only the cleaner's linked list keeps the phantom reference alive. If the list drops a node, its cleanup never runs, and the test cannot see it.
- Evidence:
  - fact: `LazyCleanerTest.java:50,53`: `cleaners.add(t.register(...))` holds all three nodes strongly until the test ends.
  - fact: Mutation run: forcing `if (first != null)` at `LazyCleaner.java:104` false (nodes are never linked) survived, as did forcing `if (first == node)` at `:149` true.
  - inference: With line 104 forced false only the newest node is reachable from the cleaner, so older ones would be collected without being enqueued.
- Reproducer:

  ```java
  for (Object o : list) {
    t.register(o, action); // Cleanable discarded, as PgConnection and StreamWrapper do
  }
  list.clear();
  // System.gc(); expected: every action runs with leak == true
  ```

- Proposed solution: A leak case that registers several objects and discards the returned `Cleanable`s, removes one that is not the newest, and asserts that every remaining action runs with `leak == true`.
- Retest: A test that discards the returned `Cleanable`s fails when `add` does not link the previous head into the list.

### F19 minor: `Await.until` waits without a limit, so a failing LazyCleaner test hangs the build instead of failing (tests)

`pgjdbc/src/test/java/org/postgresql/util/Await.java:26-30` · Confidence: high

- Problem: Every expectation about the thread, and in `testGetThread` the only one, is such a wait. When it does not hold (for example `System.gc()` does not clear the reference), there is no failure message and no named test.
- Evidence:
  - fact: `Await.java`: `while (!condition.get()) { Thread.sleep(1); }`; the JUnit 4 tests set no `timeout`.
  - fact: Mutation run: 21 of the 42 killed mutants were killed only by a timeout.
  - inference: The build's `junit.jupiter.execution.timeout.default` is a Jupiter setting and would not bound these `org.junit.Test` methods under the Vintage engine.
- Proposed solution: Give the wait a generous deadline and fail with what it was waiting for and the last state seen.
- Retest: With a condition that never becomes true, the test fails within a bounded time and the message names the condition.

### F20 minor: No test checks that the default cleaner thread is a daemon (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55-57` · Confidence: high

- Problem: A non-daemon thread would delay JVM shutdown while any connection is still registered.
- Evidence:
  - fact: Mutation run: removing `thread.setDaemon(true)` at `LazyCleaner.java:56` survived all three LazyCleaner tests.
- Proposed solution: Assert `isDaemon()` on the thread found by name.
- Retest: A test fails when `setDaemon(true)` is removed.

### F21 minor: No test covers a `ThreadFactory` that returns null or, while `setKeepThreadAlive` stays, the return value of a redundant call to it (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135-139` · Confidence: high

- Evidence:
  - fact: `LazyCleaner.java:139` `return false;` is reached by no test; the mutant forcing `thread != null` true at line 135 survived.
  - fact: Mutation run: `return this` at `LazyCleaner.java:69` replaced with null survived; `LazyCleanerTest.java:97` ignores the result.
- Proposed solution: A case with a factory that returns null (registration succeeds, `isThreadRunning()` is false, a later registration asks the factory again). The return value needs a test only while the method exists: if it stays, `assertSame` on the second `setKeepThreadAlive(true)`; if it is removed as F24 asks, nothing for this part.
- Retest: Tests fail when a null thread is started or marked running. If `setKeepThreadAlive` still exists, they also fail when its no-op call returns null.

### F22 minor: The test names `testPhantomCleaner`, `testForceThreadAlive` and `testGetThread` do not say what outcome they check (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:110-111` · Confidence: high

- Problem: `testGetThread` actually checks that the cleaner survives an interrupt and a throwing action; a failure report with these names does not say what broke.
- Evidence:
  - fact: `LazyCleanerTest.java:111-139`: the method interrupts the thread and registers an action that throws `RuntimeException("abc")`; `getThreadByName` is only a helper.
- Proposed solution: Name each test by scenario and outcome, for example `cleanerThreadSurvivesInterruptAndThrowingAction`. If `testForceThreadAlive` is removed with `setKeepThreadAlive` (F24), this applies to the other tests.
- Retest: Each test name states the scenario and the expected result.

### F28 nit: `testPhantomCleaner` compares `HashMap.values()` as an ordered array (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:78` · Confidence: high

- Problem: The expectation depends on an iteration order `HashMap` does not specify, and a mismatch is reported by array position or length rather than by which object was cleaned how.
- Evidence:
  - fact: `LazyCleanerTest.java:78`: `assertArrayEquals(new Object[]{true, false, true},  collected.values().toArray());`
- Proposed solution: Compare the map itself with the expected index-to-`leak` entries.
- Retest: The assertion compares keyed entries and a mismatch prints which index had which `leak` value.

## Findings without a class

### F1 major: Closing a StreamWrapper leaves it registered with the cleaner, so every closed large stream later logs a false "never closed" WARNING (correctness,concurrency-lifecycle,telemetry,naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: It happens for each stream of unknown length of 51200 bytes or more, also on the normal path where the driver closes the wrapper after sending it. PgConnection bypasses its Cleanable the same way: no warning there, but a closed connection stays registered, and keeps the cleaner thread alive, until it is garbage collected.
- Evidence:
  - fact: `util/StreamWrapper.java:77` discards the Cleanable that `register` returns, and `:106` calls `finalizeAction.onClean(false)` on the action, which does not remove the node from the LazyCleaner. `jdbc/PgConnection.java:371` and `:844` do the same.
  - fact: `util/StreamWrapperCleaningAction.java:44-45` logs at WARNING whenever `leak` is true.
  - fact: `core/v3/SimpleParameterList.java:416` closes the wrapper with try-with-resources after sending it.
  - fact: Run at the head on JDK 17: after close() of a wrapper over 100000 bytes the watched count is still 1; after the reference is dropped and System.gc(), `WARNING: Finalizing a StreamWrapper that was never closed:` is logged.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[100_000]));
  w.close();
  // Driver.getCleanerInstance().getWatchedCount(): actual 1, expected 0
  w = null;
  System.gc(); // then give the Cleaner thread time to run
  // actual:   WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: no log record
  ```

- Proposed solution: close() deregisters the object, and the action runs once with leak=false, in both StreamWrapper and PgConnection. Calling `clean()` on the Cleanable kept from `register` does this, but `Node.clean()` catches and only logs what the action throws (`LazyCleaner.java:178-193`), so close() would stop throwing IOException (and PgConnection.close() its PSQLException) unless `Cleanable` lets the exception through.
- Retest: A StreamWrapper over 100000 bytes, closed and then garbage collected, logs nothing, and the cleaner's watched count returns to its earlier value at close(), before any GC. The watched count also returns at PgConnection.close(). A wrapper collected without close() still has its temporary file deleted.

### F8 minor: A PgConnection constructor that fails after creating the finalize action no longer terminates the server connection, because registration is now its last statement (correctness,concurrency-lifecycle,reliability,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: The driver sends no Terminate message and leaves the socket to the JDK's own cleanup at some later collection. Before this change the action's finalize() called close() in this case.
- Evidence:
  - fact: `jdbc/PgConnection.java:345` creates `finalizeAction` and `register` is at `:371`; in between, `PGProperty.DATABASE_METADATA_CACHE_FIELDS.getInt(info)` (`:364`) throws PSQLException on a non-integer.
  - fact: At the base, `PgConnectionFinalizeAction.finalize()` called `close()`, which runs `queryExecutorCloseAction.close()`; it needed no registration.
  - fact: Run at the head against a stub server with `databaseMetadataCacheFields=abc`: the constructor threw, and after repeated System.gc() the server saw EOF but no Terminate message.
- Reproducer:

  ```java
  props.setProperty("databaseMetadataCacheFields", "abc");
  DriverManager.getConnection(url, props); // throws SQLException
  // actual:   no Terminate message; the socket is closed only by the JDK's cleanup
  // expected: the driver terminates the server connection
  ```

- Proposed solution: A constructor that throws after the connection is open terminates it, either by closing the query executor on the failure path or by registering the action as soon as it exists.
- Retest: With `databaseMetadataCacheFields=abc`, and also with `databaseMetadataCacheFieldsMiB=abc`, the server receives Terminate after the failed attempt, at the latest after garbage collection.

### F26 minor: Does the driver's distribution need to carry the Apache-2.0 license and the upstream reference for the copied LazyCleaner? (question) (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:1-21` · Confidence: medium

- Problem: The driver ships under BSD-2-Clause and bundles the license text of other third-party code. The new header first points to the project LICENSE and then states Apache-2.0, and names no upstream repository or version to compare the copy with.
- Evidence:
  - fact: util/LazyCleaner.java:1-21 carries both `See the LICENSE file in the project root` and the Apache License 2.0 notice of Juan Lopes; Await.java and LazyCleanerTest.java do the same.
  - fact: licenses/ holds only scram/ and stringprep/; pgjdbc/build.gradle.kts:192 sets `extraLicenseDir` to it.
- Retest: An answer that gives the upstream URL and revision and says that the Apache-2.0 text ships with the jar (for example under licenses/), or why it need not.

## Class C4: The new StreamWrapper leak warning was not designed for users

Root cause: The warning was copied from the Connection one without its argument or its opt-in.

### F11 minor: The new StreamWrapper leak warning ends in a colon with nothing after it and does not say which resource leaked or what to look for (correctness,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-46` · Confidence: high

- Problem: A user reads it as a truncated message about a class their application never uses, with nothing to act on.
- Evidence:
  - fact: `util/StreamWrapperCleaningAction.java:45`: `GT.tr("Finalizing a StreamWrapper that was never closed:")` passes no argument and no throwable. The Connection message it copies ends in a colon because it passes `openStackTrace` (`jdbc/PgConnectionFinalizeAction.java:85`).
- Proposed solution: Pass the temporary file's path as an argument, so that the record reads: `A stream parameter was bound but never sent to the server; removing its temporary file /tmp/postgres-pgjdbc-stream1234567.tmp. Look for a statement that is given a large stream and is never executed.` This is true only once close() deregisters the wrapper; until then closed wrappers reach this line too.
- Retest: The record for an abandoned large stream is a complete sentence that identifies the temporary file and says what to look for.

### F12 minor: An abandoned large stream now logs a WARNING unconditionally, while the Connection leak warning is opt-in through logUnclosedConnections (least-surprise)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-46` · Confidence: high

- Problem: The previous version deleted the temporary file of an abandoned stream silently, so users now get a new warning they did not ask for, and no commit message announces it.
- Evidence:
  - fact: At the base, `StreamWrapperFinalizeAction.finalize()` only calls `close()` and logs nothing.
  - fact: `jdbc/PgConnection.java:341-343` creates `openStackTrace`, without which the Connection warning is not logged, only if `LOG_UNCLOSED_CONNECTIONS` is set.
- Proposed solution: Either log it below WARNING, or state in the commit message or changelog why this leak warrants an unconditional warning.
- Retest: An abandoned large stream in a default configuration logs below WARNING, or the change states that the warning is intended.

## Class C5: The change is not described for users or for history

Root cause: Neither the commit messages nor the changelog were written to state what the change does.

### F13 minor: StreamWrapper, a public class with public constructors, becomes final, and neither a changelog entry nor a commit message tells users about that or about the finalize() replacement (change-description,compatibility)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28` · Confidence: medium

- Problem: A subclass of StreamWrapper no longer compiles, or fails to load if already compiled. The new leak warning and the new driver thread are not announced either.
- Evidence:
  - fact: At the base `StreamWrapper` is not final. Commit 9e39f46 says only: "Make StreamWrapper final. Checker will complain about Uninitialized otherwise".
  - fact: CHANGELOG.md is unchanged; its [Unreleased] headings are empty.
  - fact: CONTRIBUTING.md: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver", and "we use the git commit messages to **generate the change log**".
  - inference: The driver constructs StreamWrapper itself, so external subclasses are unlikely.
- Proposed solution: Add an [Unreleased] entry, and say in the merged commit message, that cleanup moved from finalize() to a driver thread and that StreamWrapper is now final; or keep the class non-final and satisfy the checker with a narrowly scoped suppression.
- Retest: CHANGELOG.md or the merged commit message names the finalize() replacement, and either names StreamWrapper becoming final or the class is not final.

## Class C6: The copied LazyCleaner was not adapted to the driver

Root cause: The upstream class came in as is, with its public surface, unused features, unsynchronized getters and no documentation.

### F15 minor: The LazyCleaner API does not document its contract: what leak means, that the action must not reference the registered object, that only Cleanable.clean() deregisters, and which thread runs actions (comments,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:33-42` · Confidence: high

- Problem: A caller who breaks the second rule gets an object that is never collected; one who breaks the third, as both new callers do, gets a second run with leak=true.
- Evidence:
  - fact: `LazyCleaner.java:33-45` and `:83`: the class, `Cleanable`, `CleaningAction.onClean(boolean leak)` and `register` have no doc comment.
  - fact: `StreamWrapper.java:106` and `PgConnection.java:844` call `onClean(false)` on the action instead of `Cleanable.clean()`.
- Proposed solution: Add Javadoc to the class (thread safety, and that actions run on the cleaner thread or on the thread that calls clean()), to `onClean` (leak is true when the object became unreachable without clean()), and to `register` (the action must not strongly reach obj; keep the returned Cleanable and call clean()).
- Retest: The Javadoc of LazyCleaner, register and onClean states these points.

### F23 minor: The driver-internal cleaner becomes public API: Driver.getCleanerInstance() and a public LazyCleaner in org.postgresql.util (architecture)

`pgjdbc/src/main/java/org/postgresql/Driver.java:802-804` · Confidence: medium

- Problem: Once released, application code can register its own objects on the driver's single cleaner thread and, while the method exists, call `setKeepThreadAlive`; removing or changing what they use is then a compatibility break.
- Evidence:
  - fact: Driver.java:802 is `public static LazyCleaner getCleanerInstance()`; util/LazyCleaner.java:33 is `public class LazyCleaner` with public constructors and `setKeepThreadAlive`.
  - fact: The only production callers are jdbc/PgConnection.java:371 and util/StreamWrapper.java:77.
- Proposed solution: Keep the shared instance and the class out of the supported API, for example in `org.postgresql.util.internal`, or mark both as internal in their Javadoc.
- Retest: No new supported public member or type exposes the cleaner, or each is documented as internal.

### F24 minor: setKeepThreadAlive and keepAliveCleanable have no production caller and can be removed from the copied class (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67-81` · Confidence: high

- Evidence:
  - fact: A search of pgjdbc/src finds `setKeepThreadAlive` only in LazyCleaner.java and LazyCleanerTest.java; Driver.CLEANER never calls it.
  - fact: `LazyCleanerTest.java:85-107` starts and stops the thread five times on one `LazyCleaner`; `testPhantomCleaner` and `testGetThread` never register again after the thread exits.
- Proposed solution: Drop the method, the `keepAliveCleanable` field and `testForceThreadAlive`, and with them the return-value test of F21; this also removes the only caller that passes `register` a null action. `testForceThreadAlive` is also the only test that starts the thread again after it exited, so keep that check, driven by `register` and `Cleanable.clean()`. If the method stays for a production caller, the test stays and F21's `assertSame` applies.
- Retest: Either `setKeepThreadAlive` and `keepAliveCleanable` are gone and a test still sees a thread start again after the previous one exited, or a production caller of `setKeepThreadAlive` exists.

### F25 minor: LazyCleaner.getWatchedCount() and isThreadRunning() read fields without the lock that guards their writes (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87-93` · Confidence: high

- Problem: Both are public and may return stale values to other threads; the tests spin on isThreadRunning() with no timeout, so a hoisted read would hang them.
- Evidence:
  - fact: `threadRunning` and `watchedCount` (`LazyCleaner.java:47-48`) are plain fields written in synchronized `add`, `remove` and `checkEmpty`; the two getters are not synchronized.
  - inference: Under the Java memory model the unsynchronized reads have no happens-before edge to the writes.
- Proposed solution: Guard the reads like the writes, or make the fields volatile.
- Retest: Every read of watchedCount and threadRunning is synchronized or on a volatile or atomic field.

### F29 nit: A commented-out requireNonNull call with the note "poor man`s reachabilityFence" suggests a safeguard that does not exist; delete it (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:175` · Confidence: high

- Evidence:
  - fact: LazyCleaner.java:175: `//Objects.requireNonNull(referent); // poor man`s reachabilityFence`.
- Retest: The commented-out line is gone.

## Class C7: Comments, documentation and names still reflect finalize() or an earlier design

Root cause: The move to a shared cleaner updated the code paths but not the text that describes them.

### F16 minor: The getCleanerInstance() Javadoc names StreamWrapper as the class that needs the cleaner, though PgConnection uses it too, and its "this" has no referent (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-802` · Confidence: high

- Evidence:
  - fact: `Driver.java:798-799`: "StreamWrapper needs this and instead of passing this all the way down, it makes more sense to simply get the one instance this way".
  - fact: `jdbc/PgConnection.java:371` also calls `Driver.getCleanerInstance()`.
- Suggestion:

  ```java
    /**
     * Returns the cleaner shared by the whole driver. It runs the cleanup of connections and
     * stream wrappers that become unreachable.
     *
     * @return the driver-wide LazyCleaner
     */
    public static LazyCleaner getCleanerInstance() {
  ```

- Retest: The Javadoc describes the returned cleaner without naming StreamWrapper as its only user.

### F17 minor: PgConnection comments still describe the finalize() mechanism that this change removes (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:139-145` (outside the diff) · Confidence: high

- Problem: A maintainer would look for a finalize() method, and would believe that a connection whose constructor threw is still queued for cleanup.
- Evidence:
  - fact: `PgConnection.java:140-142`: "so its .finalize() method is called only when the connection itself becomes unreachable. Moving .finalize() to a different object ...". PgConnectionFinalizeAction no longer has finalize().
  - fact: `PgConnection.java:838-839`: "in case constructor throws an exception ... the connection is still registered in the finalizer queue". Registration is now the constructor's last statement (`:371`).
- Proposed solution: Describe the cleaner registration instead, in both comments: the action must not reference the connection, and say what happens when the constructor throws.
- Retest: No comment in PgConnection mentions finalize() or a finalizer queue, and the comment in close() matches what happens when the constructor throws.

### F18 minor: use.md still says an unclosed Connection is closed and reported by its finalize() method, which this change removes (change-reach,docs-pages)

`docs/content/documentation/use.md:173-175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `docs/content/documentation/use.md:173-175`: "the `finalize()` method will be called which will close the `Connection`" ... "if the `finalize()` method is reached without having been closed the stacktrace is printed to the log."
  - fact: The diff removes `PgConnectionFinalizeAction.finalize()`.
- Proposed solution: Describe it without the finalizer: when an unclosed `Connection` is garbage collected, a driver thread closes it and, with `logUnclosedConnections=true`, logs the stack trace of where it was opened.
- Retest: The entry names no finalizer and matches what the driver does.

### F27 nit: Names and the Connection leak message still say "finalize" for a cleaning action that has no finalizer (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76-77` · Confidence: high

- Problem: A reader of the code or the log would look for an Object.finalize() that no longer exists.
- Evidence:
  - fact: `util/StreamWrapper.java:76`: `finalizeAction = new StreamWrapperCleaningAction(tempFile);`; the comment at `:71` says "finalize action".
  - fact: `jdbc/PgConnectionFinalizeAction.java:29` implements `LazyCleaner.CleaningAction`, and `:85` logs `Finalizing a Connection that was never closed:`.
- Proposed solution: Use "cleaning" in the `finalizeAction` fields, the class name `PgConnectionFinalizeAction` and the StreamWrapper comment. Let the message read `Closing a Connection that was garbage collected without close(). It was opened here:`, followed by the stack trace as now; the translations of the old message in the .po files then stop matching.
- Retest: No identifier, comment or message of the changed code calls the cleaner-driven cleanup finalization.

## Held until the code is settled

### F14 minor: Will the branch be squashed on merge? As it stands its 14 commits would put a WIP commit and checkstyle, nullness and checker fixups into the history (question) (change-description)

no line · Confidence: medium

- Evidence:
  - fact: `git log 05b129fed..9e39f461`: `24f376b` "fix: use lazycleaner implementation to remove finalizer WIP", then commits such as "fix checkstyle", "checkstyle", "nullness" and "checker".
  - fact: CONTRIBUTING.md requires `<type>: <subject>` commit headers and generates the change log from commit messages.
  - inference: Base commits carry `(#NNNN)` suffixes, which suggests squash merging, but CONTRIBUTING.md does not say so.
- Retest: An answer that the branch is squash merged under a message in the `<type>: <subject>` form, or a history without WIP and fixup commits.

## Older than this change

### F7 major, pre-existing: getStream() on a closed disk-backed StreamWrapper throws NullPointerException, so executing a statement again with the same large stream parameter fails (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:93-100` · Confidence: medium

- Problem: writeV3Value closes the wrapper after the first send while the parameter list still holds it. A stream of unknown length under 51200 bytes stays in memory and can be sent again.
- Evidence:
  - fact: Run at the head: construct over 100000 bytes, close(), getStream(): `NullPointerException: Cannot read the array length because "buf" is null`.
  - fact: `core/v3/SimpleParameterList.java:415-418` sends inside `try (StreamWrapper streamWrapper = (StreamWrapper) paramValue;)`, and `streamBytea` calls `getStream()` when `getBytes()` is null.
  - fact: At the base, close() also drops the action and leaves rawData null, and getStream() has the same fallback.
  - inference: A second execute, or a retry that sends the parameters again, would hit it; not run against a server.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[100_000]));
  w.close();
  w.getStream(); // actual: NullPointerException; expected: the data, or an error that says why
  ```

- Proposed solution: Either the temporary file is kept until the parameter is cleared, so that it can be sent again, or a use after close throws an exception such as: `The stream parameter can no longer be read because the driver deleted its temporary file after using it. Set the parameter again before you execute the statement again.`
- Retest: A second execute() of a statement with a setBinaryStream parameter of more than 51200 bytes and no length either sends the data or fails with an exception that says why the stream cannot be read and what to do; it does not throw NullPointerException.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server: connection close, abort, leak cleanup, and constructor-failure paths were not run against a backend; a run there could change the severity of the findings about them.
