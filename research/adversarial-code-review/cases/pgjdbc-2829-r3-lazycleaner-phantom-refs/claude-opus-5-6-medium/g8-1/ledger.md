# Review ledger: fix: use lazycleaner implementation to remove finalizer WIP

/var/tmp/eval-247/tmp/tmp.pqC6PkYzvW/repo · revision 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

Result: REQUEST_CHANGES (5 major, 25 minor, 2 nit)
Axes run: concurrency-lifecycle (single, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 419 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), measurements (cribro on :postgresql with JDK 17 and Gradle 8.14.3: 70 of 84 changed lines executed, 63 mutants, 43 killed, 10 survived, 10 reached by no test; 5398 of 6222 tests failed for lack of a PostgreSQL server); skipped: problem-fit (the commits claim no user benefit in speed, memory, capacity, or usability and answer no feature request), result-fidelity (the change computes no value users read as a result), security (the change touches no trust boundary, input handling, or secrets, and its net diff adds no dependency), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no agent instructions or decision records changed), family-sweep (no family qualifies: the round has no defect family); failed: none
Not checked: The new cleanup of abandoned connections and large streams was not run against a real PostgreSQL server, Java 8, or Windows: none was available, so it ran only against stub servers on Linux with JDK 17 and 25, and 5398 of the module's 6222 tests failed without a server

## Class C1: An explicit close bypasses the cleaner registration

Root cause: `StreamWrapper.close()` and `PgConnection.close()` call the cleaning action directly instead of the `Cleanable` that `register` returned, so the registration outlives the close and the action runs a second time with `leak` true.

### F1 major: Closing a `StreamWrapper` or a `PgConnection` does not unregister it from the cleaner, so every properly closed large stream is later logged as "never closed" (concurrency-lifecycle, correctness, naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:102-109` · Confidence: high

- Problem: A stream parameter of unknown length whose data reaches 51200 bytes is spilled to a file, sent, and closed by the driver itself. An application that does nothing wrong gets one false WARNING for each. A closed connection logs nothing, but it stays registered and keeps the cleaner thread running until it is garbage collected.
- Evidence:
  - fact: `StreamWrapper.java:77` and `PgConnection.java:371` discard the `Cleanable` that `register` returns. `StreamWrapper.java:106` and `PgConnection.java:844` call `finalizeAction.onClean(false)` on the action itself, so `LazyCleaner.remove` does not run, and the cleaner thread later calls `ref.onClean(true)` (`LazyCleaner.java:124`).
  - fact: `StreamWrapperCleaningAction.java:44` logs whenever `leak` is true, without checking whether the action already ran.
  - fact: Run on JDK 17 against a stub server: a `PreparedStatement` with a 100000-byte `setBinaryStream`, executed and closed, logs the warning after `System.gc()`. The base revision logs nothing.
  - fact: `SimpleParameterList.java:416` closes the wrapper with try-with-resources after sending it.
  - fact: Same run: 500 ms after `connection.close()`, with the connection still referenced, `getWatchedCount()` was 1 and the cleaner thread was alive.
- Reproducer:

  ```java
  int before = Driver.getCleanerInstance().getWatchedCount();
  try (StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[100_000]))) {
    w.getStream().read();
  }
  Driver.getCleanerInstance().getWatchedCount(); // current: before + 1, expected: before
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: no log record
  ```

- Proposed solution: Keep the `Cleanable` in both classes and close through it, so that an explicit close removes the registration and the action runs once. `Cleanable.clean()` must then pass the exception of the action on to the caller: today it logs and swallows it, while both `close()` methods report an `IOException`. Only the cleaner thread should log it.
- Retest: A `StreamWrapper` over a 100000-byte stream that is closed and then collected logs no "never closed" record, with and without a `getStream()` call before `close()`, and `getWatchedCount()` drops right after `close()`. The count also drops after `PgConnection.close()` while the connection is still referenced. An `IOException` during either close still reaches the caller.

### F22 minor: The removed implementation note leaves nothing to say that `onClean()` runs twice for every closed connection (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:82-89` · Confidence: high

- Problem: A maintainer who reads `leak` as "was never closed" would add a log line or a counter that also fires for closed connections, as `StreamWrapperCleaningAction` does.
- Evidence:
  - fact: Removed text: `Implementation note: close() might be called multiple times (e.g. by the user, and from finalize()` / `Please keep the implementation safe in those cases`.
  - fact: `PgConnection.close()` calls `onClean(false)`, and the cleaner calls `onClean(true)` when the closed connection is collected.
- Proposed solution: F1 removes the second call. If F1 is deferred, this finding is deferred with it.
- Retest: Either `onClean` cannot run again after `close()`, or a comment on it says that it can and that `leak` is then true.
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

## Findings without a class

### F2 major: The cleaner thread wakes about 100 times a second for as long as any connection is open (performance, concurrency-lifecycle, comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: The 10 is in milliseconds, and `threadTtl` is also the poll interval while anything is registered. An application with one idle pooled connection pays for this during its whole lifetime; the finalizer had no periodic wakeup.
- Evidence:
  - fact: `LazyCleaner.java:122`: `Node ref = (Node) queue.remove(threadTtl);` returns `null` after `threadTtl` ms, and the loop repeats while `first != null`.
  - fact: Run on JDK 17 with one idle open connection to a stub server: `ThreadInfo.getWaitedCount()` of the cleaner thread rose by 457 in 5 seconds, for 28 ms of CPU time.
  - fact: Nothing at the constant or at the `LazyCleaner` constructor states the unit or that the value is a poll interval.
- Proposed solution: Use a value in seconds, and state its unit and both of its roles at the constant. A longer value does not delay cleanup, because `queue.remove` returns as soon as a reference is enqueued. It does keep the thread, and with it the class loader of the driver, alive that much longer after the last object is cleaned, which matters when a web application that bundles the driver is undeployed.
- Retest: With one idle open connection, the cleaner thread wakes at most about once a second, and an abandoned connection is still cleaned promptly after garbage collection. The code states the unit of the value and what it controls.
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

### F3 major: The cleaner thread inherits the context class loader of the thread that opens the first connection, so it can keep an undeployed web application in memory (compatibility, concurrency-lifecycle, correctness)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:56` · Confidence: high

- Problem: With the driver in a container's shared class path, the thread lives as long as any application has a connection open, and until then the class loader of the application that started it cannot be collected.
- Evidence:
  - fact: `SharedTimer.java:40-48` sets the context class loader to null around the start of the driver's other thread: "Temporarily switch contextClassLoader to the one that loaded this driver to avoid TimerThread preventing current contextClassLoader - which may be the ClassLoader of a web application - from being GC:ed."
  - fact: Run on JDK 17: with a `URLClassLoader` as the context class loader when the connection was opened, `getContextClassLoader()` of the "Cleaner" thread returned that loader.
- Reproducer:

  ```java
  Thread.currentThread().setContextClassLoader(appLoader);
  Connection c = DriverManager.getConnection(url); // starts the cleaner thread
  cleanerThread.getContextClassLoader(); // current: appLoader, expected: null or the driver's loader
  ```

- Suggestion:

  ```java
          thread.setDaemon(true);
          thread.setContextClassLoader(null);
  ```

- Retest: Set a custom context class loader, then open the first connection, and separately register the first large `StreamWrapper`: in both cases `getContextClassLoader()` of the cleaner thread does not return that loader.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F4 major: No test checks what the cleaner does to a `StreamWrapper`: that an abandoned one deletes its temporary file, and that a closed one is not reported as never closed (tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76-77` · Confidence: high

- Problem: If the registration breaks, the temporary files of abandoned streams stay on disk and every test still passes. The second case fails at this revision.
- Evidence:
  - fact: No file under `pgjdbc/src/test` contains `StreamWrapper`, `51200`, `pgjdbc-stream`, or `never closed`.
  - fact: `BinaryStreamTest.testUnknownLength100Kb` and `testUnknownLength200Kb` send streams above the limit, but compare only the stored bytes, and they need a PostgreSQL server.
  - fact: Run on JDK 17: closing a wrapper over 100000 bytes and collecting it logs "Finalizing a StreamWrapper that was never closed:".
- Reproducer:

  ```java
  // in package org.postgresql.util; `warnings` collects the records of the StreamWrapper logger
  @Test
  void aClosedStreamIsNotReportedAsLeaked() throws Exception {
    new StreamWrapper(new ByteArrayInputStream(new byte[60_000])).close();
    collectGarbageUntilCleanerIsIdle();
    // current: "Finalizing a StreamWrapper that was never closed:", expected: no records
    assertEquals(Collections.emptyList(), warnings);
  }

  @Test
  void anAbandonedStreamDeletesItsTemporaryFile() throws Exception {
    new StreamWrapper(new ByteArrayInputStream(new byte[60_000]));
    collectGarbageUntilCleanerIsIdle();
    assertEquals(Collections.emptyList(), temporaryStreamFiles());
  }
  ```

- Proposed solution: Add one test per case; neither needs a server. The closed case passes only once F1 is fixed.
- Retest: A test abandons a `StreamWrapper` over more than 51200 bytes and asserts that its temporary file is deleted; it fails with the registration removed. Another closes such a wrapper, forces a collection, and asserts that no warning is logged, with and without a `getStream()` call before `close()`.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F5 major: No test checks that an abandoned `PgConnection` is still closed and reported now that `finalize()` is gone (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:83-86` · Confidence: high

- Problem: This is the behavior the change replaces. A lost registration or an inverted `leak` condition would leave sockets open or drop the `logUnclosedConnections` warning, and every test would still pass.
- Evidence:
  - fact: No file under `pgjdbc/src/test` contains `never closed`, `LOG_UNCLOSED`, or `PgConnectionFinalizeAction`.
  - fact: In a coverage run without a PostgreSQL server, no test executed `if (leak && openStackTrace != null) {` (`PgConnectionFinalizeAction.java:84`).
  - inference: With a server, tests that open and close connections would run `PgConnection.java:371` and `:844`, but none asserts what happens to a connection that is never closed.
- Reproducer:

  ```java
  // in package org.postgresql.jdbc; `records` collects the records of the PgConnection logger
  @Test
  void aLeakedConnectionIsReportedAndClosed() throws Exception {
    Throwable openedAt = new Throwable("opened here");
    AtomicInteger closes = new AtomicInteger();
    new PgConnectionFinalizeAction(new ResourceLock(), openedAt, closes::incrementAndGet)
        .onClean(true);
    assertEquals(1, closes.get());
    assertSame(openedAt, records.get(0).getThrown());
  }
  ```

- Proposed solution: The action can be tested without a server, as below. The registration in the `PgConnection` constructor also needs a test that abandons a connection opened with `logUnclosedConnections=true`, against a PostgreSQL server or a stub that answers the startup messages.
- Retest: A test abandons a connection opened with `logUnclosedConnections=true` and asserts that the warning is logged and the session is terminated; it fails with the `register` call in the `PgConnection` constructor removed. A test also asserts that a connection closed explicitly logs no such warning.

### F6 major, pre-existing: The `StreamWrapper` constructor leaves its temporary file on disk when reading the source stream or writing the file throws `IOException` (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:69-70` · Confidence: high

- Problem: No cleaning action exists on this path, so nothing ever deletes the file. Each failed upload can leave a file as large as the data copied so far.
- Evidence:
  - fact: `StreamWrapper.java:64`: `} catch (RuntimeException | Error | PSQLException e) {` is the only handler that deletes `tempFile`. The outer `catch (IOException e)` at line 84 only wraps the exception.
  - fact: Run on JDK 17: a source stream that throws `IOException` after 200000 bytes leaves one `postgres-pgjdbc-stream*.tmp` file after garbage collection, at this revision and at the base.
  - inference: A failing write to the file, such as on a full disk, takes the same path.
- Reproducer:

  ```java
  InputStream failing = new InputStream() {
    int n;
    @Override public int read() { return 0; }
    @Override public int read(byte[] b, int off, int len) throws IOException {
      if ((n += len) > 200_000) {
        throw new IOException("source failed");
      }
      return len;
    }
  };
  assertThrows(PSQLException.class, () -> new StreamWrapper(failing));
  // current:  postgres-pgjdbc-stream*.tmp remains in java.io.tmpdir
  // expected: no such file
  ```

- Proposed solution: Catch `Throwable` at line 64. The compiler still accepts `throw e`, and the outer handler still wraps the `IOException`.
- Retest: A source stream that throws `IOException` after 200000 bytes makes the constructor throw `PSQLException` and leaves no `postgres-pgjdbc-stream*.tmp` file. The same holds when the write to the temporary file throws.
- Disposition: extend_scope
- Follow-up: not filed

### F7 minor: A `PgConnection` whose constructor fails after creating `finalizeAction` no longer sends Terminate, because the action is registered only on the last line (concurrency-lifecycle, correctness, reliability, compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: The finalizer covered the action from its creation at line 345. An invalid property read in between now abandons an open session: the socket closes only when the JDK reclaims it, and the server sees an unexpected end of stream.
- Evidence:
  - fact: `PgConnection.java:363-366` parse `databaseMetadataCacheFields` and `databaseMetadataCacheFieldsMiB` with `getInt(info)`, which throws `PSQLException` for a value that is not an integer.
  - fact: Run on JDK 17 against a stub server, then garbage collection: for either property set to `abc`, the server received Terminate (`X`) at the base and end of stream without it at this revision.
  - fact: Same run with `stringtype=bad`, which fails before line 345: no Terminate at either revision.
- Reproducer:

  ```java
  DriverManager.getConnection(url + "&databaseMetadataCacheFields=abc"); // throws PSQLException
  System.gc();
  // current:  the server sees end of stream, no Terminate message
  // expected: the server receives 'X' (Terminate), as before this change
  ```

- Proposed solution: Register the action directly after it is created at line 345. That restores the earlier behavior. Failures before that line, such as `stringtype=bad`, are older than this change; closing the query executor whenever the constructor fails after `openConnection` would cover them too.
- Retest: A connection attempt with `databaseMetadataCacheFields=abc`, and one with `databaseMetadataCacheFieldsMiB=abc`, each throw `PSQLException`, and the server receives Terminate, at the latest once the failed connection is garbage collected.

### F8 minor: A log handler that throws ends the cleaner thread but leaves `threadRunning` true, so nothing is ever cleaned again (concurrency-lifecycle, reliability)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:128-133` · Confidence: high

- Problem: The `catch` block of the loop itself logs, and that call is unprotected. Afterwards abandoned connections and temporary files stay, and the list keeps an entry for every object registered later. The JVM's finalizer thread ignored whatever `finalize()` threw and went on.
- Evidence:
  - fact: Outside its initializer, `threadRunning = false` occurs only in `checkEmpty` (`LazyCleaner.java:97`), and `add` starts a thread only `if (!threadRunning)` (line 111).
  - fact: Run on JDK 17 with the code below: the thread died, and three objects registered and collected after the handler was removed were not cleaned (`isThreadRunning()` true, `getWatchedCount()` 3). A handler that throws an `Error` gives the same result.
  - inference: Objects already registered when the thread dies are not cleaned either, since nothing starts a new thread.
- Reproducer:

  ```java
  // a java.util.logging handler on "org.postgresql" throws IllegalStateException
  cleaner.register(new Object(), leak -> { throw new IOException("x"); });
  System.gc();                       // the cleaner thread dies
  // the handler is removed
  cleaner.register(new Object(), leak -> System.out.println("cleaned"));
  System.gc();
  // current:  nothing printed, isThreadRunning() == true
  // expected: cleaned
  ```

- Proposed solution: Tie `threadRunning` to the life of the thread: whichever way `run` exits, reset the flag, and start a new thread if objects are still registered.
- Retest: With a log handler that throws a `RuntimeException`, and with one that throws an `Error`, objects registered after the failure are still cleaned once collected. So are objects that were registered before the failure, without a further `register` call.

### F9 minor: `getWatchedCount()` and `isThreadRunning()` read fields without the lock that guards their writes (concurrency-lifecycle, correctness)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87-91` · Confidence: high

- Problem: A caller on another thread may see a stale value; `LazyCleanerTest` polls `isThreadRunning()` in a loop.
- Evidence:
  - fact: `watchedCount` and `threadRunning` are plain fields, written only in the `synchronized` methods `add`, `remove`, and `checkEmpty`.
  - inference: Without a happens-before edge, the Java memory model does not guarantee that a polling thread ever sees the new value. No stale read was reproduced.
- Suggestion:

  ```java
    public synchronized int getWatchedCount() {
      return watchedCount;
    }

    public synchronized boolean isThreadRunning() {
  ```

- Retest: Both getters read under the lock that guards the writes, or the fields are `volatile`.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F10 minor: A large stream parameter that is set but never sent logs a WARNING that the application can neither prevent nor trace (correctness, naive-reader, least-surprise)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-46` · Confidence: high

- Problem: Closing the statement without executing it, calling `clearParameters()`, or setting the parameter again drops the wrapper unclosed. The application never sees a `StreamWrapper`, the text does not lead to the parameter, and its final colon announces something that does not follow. The replaced finalizer deleted the file silently.
- Evidence:
  - fact: `SimpleParameterList.clear()` and `bind()` overwrite the old value without closing it.
  - fact: Run on JDK 17 against a stub server, one run for each of the three cases: this revision logs `WARNING: Finalizing a StreamWrapper that was never closed:` after garbage collection, the base logs nothing.
  - fact: The connection message it copies logs only with `logUnclosedConnections=true` and passes a stack trace after its colon (`PgConnectionFinalizeAction.java:84-85`).
- Reproducer:

  ```java
  try (PreparedStatement ps = con.prepareStatement("select ?")) {
    ps.setBinaryStream(1, new ByteArrayInputStream(new byte[100_000]));
  }
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: no WARNING
  ```

- Proposed solution: Delete the file without a record, or log at `FINE`: the cleaner is the intended cleanup for this case. If a record stays, it could read:
  
  `Deleting the temporary file of a stream parameter that was set but never sent to the server`
  
  That text is true only once F1 is fixed, because until then closed wrappers reach this line too.
- Retest: With default settings, setting a 100000-byte stream and closing the statement without executing it, setting the same parameter twice, and calling `clearParameters()` each log nothing at WARNING after garbage collection, and the temporary file is deleted. Any record that remains names no internal class and is a complete sentence.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F11 minor: An abandoned connection whose socket is already broken now logs "Unexpected exception in cleaner thread" at WARNING (telemetry)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:190-193` · Confidence: high

- Problem: A server or firewall that has dropped an abandoned connection is an expected state. The record appears with `logUnclosedConnections` off, names no connection, and points at the cleaner instead of the leak.
- Evidence:
  - fact: `PgConnectionFinalizeAction.onClean` calls `queryExecutorCloseAction.close()`, which sends Terminate and declares `IOException`. At the base the same call ran in `finalize()`, whose exceptions the JVM ignores.
  - fact: Run on JDK 17: a connection is abandoned after a stub server resets its socket. This revision logs the warning with `java.net.SocketException: Connection reset by peer`; the base logs nothing.
- Proposed solution: Have the connection action handle an `IOException` itself when `leak` is true, and log it at `FINE` with the exception attached: `Could not close an abandoned connection cleanly`. An explicit close still has to pass the exception to its caller.
- Retest: An abandoned connection whose socket the peer has reset logs no WARNING when it is cleaned with default settings. An action that throws a `RuntimeException` on the cleaner thread still does.

### F12 minor: Making the public class `StreamWrapper` final breaks subclasses outside the driver, and nothing tells users (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28` · Confidence: high

- Problem: A subclass compiled against an earlier release fails to load with the new one.
- Evidence:
  - fact: The base declares `public class StreamWrapper implements Closeable`, and the OSGi bundle exports `org.postgresql.*` (`pgjdbc/build.gradle.kts`).
  - fact: Commit 9e39f46 gives only a tool reason: "Make StreamWrapper final. Checker will complain about Uninitialized otherwise". No class in the repository extends `StreamWrapper`.
- Proposed solution: Leave the class open and suppress the initialization warning, as the `PgConnection` constructor does with `@SuppressWarnings`, or state the break in the changelog.
- Retest: A class that extends `StreamWrapper` still compiles and loads, or the changelog names the break.
- Introduced by: 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

### F13 minor: The Apache-2.0 copy of LazyCleaner is missing from the third-party licenses that the jar ships (change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:6-21` · Confidence: medium

- Problem: The build gathers licenses only for dependencies in the `shaded` configuration, and a copied source file is not one.
- Evidence:
  - fact: Apache License 2.0, section 4(a): "You must give any other recipients of the Work or Derivative Works a copy of this License". https://www.apache.org/licenses/LICENSE-2.0
  - fact: `pgjdbc/build.gradle.kts`: `getShadedDependencyLicenses` reads `configuration(shaded)`, and `renderShadedLicense` adds the root `LICENSE`, which holds the BSD text.
  - fact: `licenses/` holds only `scram` and `stringprep`. Neither these files nor `LICENSE` mention LazyCleaner. Commit 24f376b added the library to `shaded`, and f88b536 removed it again.
  - inference: The `LICENSE` in the published jar therefore lacks the Apache text; the jar was not built.
- Proposed solution: Add the Apache-2.0 text and the attribution to Juan Lopes to the license files that the binary and source distributions carry.
- Retest: The built driver jar contains the text of the Apache License 2.0 and names LazyCleaner as the component it covers.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F14 minor: The driver's background thread is named "Cleaner", so a thread dump does not show that it belongs to pgjdbc (telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Evidence:
  - fact: `SharedTimer.java:50` names the driver's other background thread `"PostgreSQL-JDBC-SharedTimer-" + index`.
- Proposed solution: Use the same prefix, for example `PostgreSQL-JDBC-Cleaner`.
- Retest: The name of the cleaner thread in a thread dump starts with `PostgreSQL-JDBC-`.
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

### F15 minor: Holding the shared cleaner on `Driver` makes `StreamWrapper` depend on the entry-point class (architecture)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-804` · Confidence: high

- Problem: It also adds a public method to the class that applications use, which cannot be removed after a release without a break.
- Evidence:
  - fact: `StreamWrapper.java:11` imports `org.postgresql.Driver` only for this call. At the base, the only class of `org.postgresql.util` that imports it is `PGJDBCMain`, the main class of the jar.
  - fact: `Driver.getSharedTimer()` is an existing accessor of the same kind, so the change extends a pattern rather than starting one.
- Proposed solution: Hold the shared instance in `LazyCleaner`, behind a static accessor there, and drop the field and the method from `Driver`.
- Retest: `StreamWrapper` does not reference `Driver`, and `Driver` has no public member that returns the cleaner.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F16 minor: The Javadoc of `getCleanerInstance()` explains why the method was added, not what it returns (naive-reader)

`pgjdbc/src/main/java/org/postgresql/Driver.java:798-802` · Confidence: high

- Problem: "Needs this" and "this way" refer to nothing a reader of the generated page can see, and `StreamWrapper` is not the only user.
- Evidence:
  - fact: `PgConnection.java:371` also calls `Driver.getCleanerInstance().register(this, finalizeAction);`.
- Proposed solution: The same text fits if the accessor moves to `LazyCleaner` (F15).
- Suggestion:

  ```java
     * Returns the cleaner shared by the driver objects that release resources when they become
     * unreachable without having been closed.
     *
     * @return the shared cleaner
     */
    public static LazyCleaner getCleanerInstance() {
  ```

- Retest: The Javadoc of the accessor states what the returned cleaner is for and that it is shared, without depending on one caller.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F17 minor: `LazyCleaner` has no Javadoc for the rules a caller has to follow (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:83-85` · Confidence: high

- Problem: The signatures do not show that an action that references the registered object prevents its collection, that an owner that closes explicitly has to go through the returned `Cleanable`, or that `action` may be null. Both callers in this change miss the second rule.
- Evidence:
  - fact: The class, `Cleanable`, `CleaningAction`, and `register` (`LazyCleaner.java:33-85`) have no doc comment.
  - fact: `StreamWrapper.java:77` and `PgConnection.java:371` discard the return value of `register`.
- Proposed solution: Document `register` and `CleaningAction.onClean`: when each value of `leak` is passed, on which thread, what the action may not reference, and how an owner cleans up explicitly.
- Retest: The Javadoc of `register` and `onClean` answers when `leak` is true, what an action may not reference, and how an owner cleans up explicitly.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F18 minor: `setKeepThreadAlive` and its `keepAliveCleanable` field are used only by the copied test (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67-81` · Confidence: high

- Problem: The driver has to maintain, and once released support, a mode it never switches on.
- Evidence:
  - fact: Under `pgjdbc/src`, only the declaration and `LazyCleanerTest` name `setKeepThreadAlive`.
  - fact: It is also the only caller that passes a null action to `register`.
- Proposed solution: Remove the method, the field, `testForceThreadAlive`, and the null handling of the action. No release contains `LazyCleaner` yet.
- Retest: `LazyCleaner` has no `setKeepThreadAlive`, or main code calls it.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F19 minor: `CleaningAction` declares a type parameter for its exception, but every use in main code is the raw type (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:40-42` · Confidence: high

- Problem: The parameter adds raw-type warnings and gives no caller a typed exception.
- Evidence:
  - fact: `javac -Xlint:rawtypes` reports `LazyCleaner.java:83`, `:167`, `:168`, and `:172`, `PgConnectionFinalizeAction.java:29`, and `StreamWrapperCleaningAction.java:23`.
- Proposed solution: Parameterize the uses, with `CleaningAction<IOException>` for the two actions. The parameter can then carry the exception through `clean()` to `close()`, which F1 needs. If F1 is solved without it, remove the parameter instead.
- Retest: `javac -Xlint:rawtypes` reports nothing for `CleaningAction` in the main sources.
- Introduced by: eea88f40b59a4967a4135fd6e629cfc8e3dde72d

### F20 minor: The change removes the finalizers but keeps "finalize" in the names of the new cleanup (vocabulary)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:71-76` · Confidence: high

- Problem: Finalization is the Java term for `Object.finalize()`, and a reader who looks for a finalizer because of these names finds none.
- Evidence:
  - fact: The names kept are the `finalizeAction` fields of `StreamWrapper` and `PgConnection`, the class `PgConnectionFinalizeAction` beside the renamed `StreamWrapperCleaningAction`, and the comment "The finalize action is not created if the above code throws" (`StreamWrapper.java:71`).
  - fact: `LazyCleaner` calls the interface `CleaningAction`, as `java.lang.ref.Cleaner` in the JDK calls the concept.
- Proposed solution: Use "cleaning action" throughout: `PgConnectionCleaningAction`, `cleaningAction`, and the comment. The translated message "Finalizing a Connection that was never closed:" can stay.
- Retest: No class, field, or comment in the changed classes says "finalize" for what `LazyCleaner` runs. The existing connection message is exempt.

### F21 minor: The Javadoc of `finalizeAction` still says that its `.finalize()` method is called when the connection becomes unreachable (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:139-145` (outside the diff) · Confidence: high

- Problem: The field no longer keeps the action alive either: the cleaner holds a strong reference to it. A maintainer who trusts the comment misses the new rule that the action must never reference the `PgConnection`, which could then never be collected.
- Evidence:
  - fact: `LazyCleaner.java:168` stores the action in the registered node: `private final @Nullable CleaningAction action;`.
- Proposed solution: Describe the action as what the cleaner runs once the connection is unreachable, and state that it must not hold a reference to the connection.
- Retest: The comment mentions no `finalize()` and states that the action must not reference the connection.
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

### F23 minor, pre-existing: The comment in `close()` says that a connection whose constructor failed is still finalized, but nothing is registered for it (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:838-839` (outside the diff) · Confidence: high

- Evidence:
  - fact: `PgConnection.java:839`: `When that happens the connection is still registered in the finalizer queue, so it gets finalized`.
  - fact: The branch runs when `queryExecutor == null`, that is, before `openConnection` returned. The action is created at line 345 and registered at line 371, both later. The base has the same comment, and there too the action with the finalizer did not exist yet at that point.
- Proposed solution: Say that there is nothing to close, because no connection was opened.
- Retest: The comment matches what happens to a connection whose constructor threw before `openConnection` returned, and names no finalizer queue.
- Disposition: extend_scope
- Follow-up: not filed

### F24 minor: The "poor man`s reachabilityFence" in the `Node` constructor is commented out, so the guard it names does not exist (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:175` · Confidence: high

- Problem: A reader takes the referent to be kept reachable during registration when it is not.
- Evidence:
  - fact: `LazyCleaner.java:175`: `//Objects.requireNonNull(referent); // poor man`s reachabilityFence`.
- Proposed solution: Delete the line. If the referent has to stay reachable until the node is in the list, the guard belongs in `register`, after `add` returns; restored here, it would end too early.
- Retest: `LazyCleaner` either has a working guard that covers `add`, with its reason, or no line that claims one.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F25 minor: The user guide still says that `finalize()` closes a leaked connection and prints its stack trace (change-reach, docs-pages)

`docs/content/documentation/use.md:173-175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `use.md:173-175`: "the `finalize()` method will be called which will close the `Connection`", "The usage of a finalizer is just a stopgap solution", "if the `finalize()` method is reached without having been closed the stacktrace is printed to the log".
  - fact: The `logUnclosedConnections` entry of `README.md` and the `PGProperty` description say only "garbage collected" and stay correct.
- Proposed solution: Describe the outcome without the mechanism: after a leaked connection is garbage collected, the driver closes it and, with `logUnclosedConnections=true`, logs the stack trace captured when it was opened.
- Retest: The `logUnclosedConnections` entry in `use.md` mentions neither `finalize()` nor a finalizer, and still says that the stack trace is logged after garbage collection.
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

### F26 minor: No message says why the finalizers are replaced or what users will observe (change-description)

no line · Confidence: high

- Problem: Someone who meets the new thread or a new log record, or whose subclass of `StreamWrapper` no longer compiles, finds no explanation in the history, and a reviewer cannot tell which effects are intended.
- Evidence:
  - fact: None of the 14 commit messages gives a reason for removing `finalize()`.
  - fact: No message mentions the new WARNING (`StreamWrapperCleaningAction.java:45`) or the new daemon thread (`Driver.java:71`). Commit 9e39f46 makes a public class final and does not say that this breaks subclasses.
- Proposed solution: State the reason for the replacement, then the effects a user can see that remain in the final version, such as the daemon thread, new log records, and `StreamWrapper` being final.
- Retest: The description, or the message that survives the merge, gives the reason and names each effect of the final diff that a user can see.

### F28 minor: `testPhantomCleaner` keeps every `Cleanable`, so it passes even when `LazyCleaner` loses its registrations (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:50-58` · Confidence: high

- Problem: `LazyCleaner`'s linked list exists to keep each phantom reference reachable until its object is collected. The driver discards the `Cleanable`, so a defect in the list would silently stop its cleanup.
- Evidence:
  - fact: Two mutants of `LazyCleaner` survive all three tests: line 104 `if (first != null) {` replaced with false, so that `add` drops the earlier registrations, and line 149 `if (first == node) {` replaced with true, so that removing any node moves the head of the list.
  - fact: Run on JDK 17: with the first mutant, the test below cleans only object 2. With the second, cleaning the older of two registrations explicitly means that the newer object is never cleaned. Unchanged code passes both.
  - fact: `testGetThread`, the only test that drops the `Cleanable`, registers a single object.
- Reproducer:

  ```java
  @Test
  public void everyObjectIsCleanedWhenTheCallerDropsTheCleanable() throws Exception {
    LazyCleaner cleaner = new LazyCleaner(10, "Cleaner");
    Set<Integer> cleaned = ConcurrentHashMap.newKeySet();
    List<Object> objects = new ArrayList<>(Arrays.asList(new Object(), new Object(), new Object()));
    for (int i = 0; i < 3; i++) {
      int id = i;
      cleaner.register(objects.get(i), leak -> cleaned.add(id)); // the Cleanable is dropped
    }
    objects.clear();
    System.gc();
    // wait, with a limit, until the cleaner thread is idle
    assertEquals(new HashSet<>(Arrays.asList(0, 1, 2)), cleaned);
  }
  ```

- Proposed solution: Also clean an older registration explicitly while a newer one stays, and assert that the newer object is still cleaned after its collection.
- Retest: A test fails when `LazyCleaner.add` does not link the new node to the existing ones, and a test fails when `LazyCleaner.remove` moves the head for a node that is not the head, such as the older of two registrations.
- Introduced by: ef7dc09114a4195c51201000b7244b2a5a4e54c6

### F29 minor: `LazyCleanerTest` checks only the `threadRunning` flag, so a cleaner thread that never ends, or one thread per registration, passes (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:71-77` · Confidence: high

- Problem: A cleaner thread that outlives its work, or that is not a daemon, is a leak in the user's application.
- Evidence:
  - fact: These mutants of `LazyCleaner` survive all three tests: line 98 `return true;` replaced with false and line 125 `checkEmpty()` replaced with false (the thread clears the flag but keeps looping), line 111 `if (!threadRunning) {` replaced with true (a thread per registration), and line 56 `thread.setDaemon(true);` removed.
- Proposed solution: Pass a `ThreadFactory` that records the threads it creates. Assert that several registrations create one thread and that it terminates once nothing is registered. For the constructor that takes a name, assert that the thread is a daemon.
- Retest: Tests fail when the cleaner thread keeps running after the last registration is removed, when a second registration starts a second thread, and when the default thread is not a daemon.
- Introduced by: ef7dc09114a4195c51201000b7244b2a5a4e54c6

### F30 minor: `Await.until` has no time limit, so a broken cleaner hangs the build instead of failing a test (tests)

`pgjdbc/src/test/java/org/postgresql/util/Await.java:26-30` · Confidence: high

- Problem: The run then reports neither the condition nor the last state. The tests also call `System.gc()` only once before waiting, so a collection that misses one object hangs them too.
- Evidence:
  - fact: The loop `while (!condition.get())` has no other exit than an interrupt, and none of the seven calls in `LazyCleanerTest` runs under a `@Test(timeout = …)`.
  - fact: The build sets `junit.jupiter.execution.timeout.default` to 5 minutes, which applies only to JUnit 5 tests; this class uses JUnit 4.
  - fact: In a mutation run, 22 of the 43 mutants killed were killed by the timeout of the tool, not by a failed assertion.
- Proposed solution: Give `until` a description and a limit that only a hung cleaner reaches, and fail with both the description and the last state. Repeat `System.gc()` inside the waits that depend on a collection.
- Retest: Waiting on a condition that never holds fails the test within the limit, and the message names the condition and the last state.
- Introduced by: ef7dc09114a4195c51201000b7244b2a5a4e54c6

### F31 minor: `testGetThread` asserts nothing about the throwing action or the interrupt it sets up (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:111-131` · Confidence: high

- Problem: The test covers two scenarios under a name that states neither, and it would pass if the action never ran.
- Evidence:
  - fact: The test has no assertion: it holds three `Await.until` calls, and nothing records that the action `throw new RuntimeException("abc")` (`LazyCleanerTest.java:117`) ran.
  - fact: `Node.onClean` calls `remove(this)` before the action (`LazyCleaner.java:183-188`), so the thread stops and the last wait ends whether or not the action runs.
- Proposed solution: Split it into two named tests: one in which an action throws, and one in which the thread is interrupted. Each asserts that an object collected afterwards is still cleaned.
- Retest: One test fails if an exception from an action prevents later cleanups, and it asserts that the throwing action ran. One fails if an interrupt prevents later cleanups.
- Introduced by: ef7dc09114a4195c51201000b7244b2a5a4e54c6

### F32 minor: No test covers a `ThreadFactory` that returns null, the case `startThread` handles by leaving the cleaner stopped (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135-139` · Confidence: high

- Evidence:
  - fact: No test executes line 139 `return false;`, and the mutant that replaces `thread != null` on line 135 with true survives.
  - fact: Run on JDK 17 with a factory that returns null first and a thread afterwards: the code handles the case as the proposed test expects.
- Proposed solution: Test a factory that returns null first and a thread afterwards: after the first `register`, `isThreadRunning()` is false; after the second it is true, and both objects are cleaned once collected.
- Retest: A test with a factory that returns null fails when the null check in `startThread` is removed.

### F33 nit, pre-existing: The class Javadoc counts two actions, but `onClean()` also closes the query executor (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:26-29` · Confidence: high

- Problem: The missing action is the most important one: it sends Terminate to the server and closes the socket.
- Evidence:
  - fact: `PgConnectionFinalizeAction.java:23`: `For now, it has two actions:`, followed by the stack trace and the timer. The base has the same text, and its `close()` closed the query executor too.
  - fact: `PgConnectionFinalizeAction.java:89`: `queryExecutorCloseAction.close();`.
- Proposed solution: Drop the count and add the closing of the backend connection to the list.
- Retest: The Javadoc names closing the backend connection.
- Disposition: extend_scope
- Follow-up: not filed

### F34 nit: The catch comment says that it ignores exceptions from the cleanup action, but those never reach it (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:129` · Confidence: high

- Evidence:
  - fact: `Node.onClean` already catches every `Throwable` of the action (`LazyCleaner.java:190`).
  - fact: Line 130 logs the exception at WARNING, so it is not ignored either.
- Suggestion:

  ```java
              // Node.onClean handles exceptions of the action. This catches an interrupt of queue.remove
              // and a failure of the logging in Node.onClean
  ```

- Retest: The comment names only exceptions that can reach this catch block.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F35 nit: `LazyCleanerTest` is a new JUnit 4 class, while `TESTING.md` recommends JUnit 5 for new tests (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:25-30` · Confidence: high

- Evidence:
  - fact: `TESTING.md:111`: "Most of the tests are written with JUnit4, however it is recommended to create new tests with JUnit5." `OSUtilTest`, `PGPropertyUtilTest`, and `PGtokenizerTest` in the same package use JUnit 5.
- Retest: `LazyCleanerTest` uses `org.junit.jupiter.api` and imports nothing from JUnit 4.
- Introduced by: ef7dc09114a4195c51201000b7244b2a5a4e54c6

## Held until the code is settled

### F27 minor: The title says "finalizer WIP" and does not name the classes that stop using `finalize()` (change-description)

no line · Confidence: high

- Evidence:
  - fact: Subject of 24f376b: `fix: use lazycleaner implementation to remove finalizer WIP`. `lazycleaner` is a library that f88b536 replaced with a copy in the source tree.
- Proposed solution: For example: `fix: replace finalize() with a cleaner for PgConnection and StreamWrapper`.
- Retest: The title names the affected classes and the replacement of `finalize()`, and carries no "WIP".
- Introduced by: 24f376b1e8c53b1197c9f1dbc0034307d7fed6ea

## Needed to complete the review

- There was no PostgreSQL server: cleanup of an abandoned connection during real query traffic, SSL or GSS connections, and cancel timers was read, not run; a failure there could add a finding.
- The source of net.juanlopes.lazycleaner:lazycleaner:1.1.0 was not available: a comparison would show which LazyCleaner defects the copy inherited and which the change introduced while copying.
- The probes ran on JDK 17 and 25 on Linux: behavior on Java 8 and on Windows, where an open stream can block the deletion of the temporary file, was not run.
