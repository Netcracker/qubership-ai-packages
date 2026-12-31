# Review ledger: fix: use lazycleaner implementation to remove finalizer WIP

local: pgjdbc/pgjdbc 05b129f..9e39f46 · revision 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

Result: REQUEST_CHANGES (5 major, 21 minor, 5 nit)
Axes run: concurrency-lifecycle (single, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 419 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 234 lines, scanned only: 0, shards/unread.md), result-fidelity (group-2, profile medium), measurements (diff coverage and mutation both ran; measure/README.md), family-sweep (FAM1 (leak detection) swept, root-cause finding F33); skipped: problem-fit (the commit messages claim no benefit to users and answer no feature request), formats (no hand-written format changed), helm-charts (no chart changed), agent-instructions (no instructions or decision record changed); failed: none

## Class C1: Ending an object does not end its registration in the cleaner

Root cause: F33: StreamWrapper and PgConnection discard the Cleanable, so an object that was closed, aborted, or dropped by the driver stays registered, and the cleaner runs its action as if the application had leaked it.

### F1 major: A StreamWrapper that was closed is still logged as "never closed" once it is garbage collected, because close() leaves it registered in the cleaner (concurrency-lifecycle,correctness,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103-109` · Confidence: high

- Problem: Every stream of unknown length above 51200 bytes, such as one bound with `setBinaryStream(int, InputStream)`, produces a false WARNING even when the statement ran and everything was closed. A `PgConnection` ended with `close()` stays registered in the same way: it logs nothing false, but it keeps the cleaner thread running until a garbage collection.
- Evidence:
  - fact: `StreamWrapper.java:77` discards the `Cleanable` that `register` returns, and `close()` calls `finalizeAction.onClean(false)` directly (`StreamWrapper.java:106`). Only `LazyCleaner.Node.onClean` removes the registration (`LazyCleaner.java:183`).
  - fact: `LazyCleaner.java:124` calls `ref.onClean(true)` for every node still registered when its object is collected, and `StreamWrapperCleaningAction.java:44` checks only `leak`.
  - fact: `SimpleParameterList.java:416` closes the wrapper with try-with-resources after sending it, so ordinary execution takes this path. Run on JDK 17 with PostgreSQL 17: a 60000-byte `setBinaryStream` parameter that was executed and closed logs `Finalizing a StreamWrapper that was never closed:` after `System.gc()`. With the base classes the same steps log nothing.
  - fact: Same setup, also logged after execution and `close()`: a 60000-character `setCharacterStream(int, Reader)` parameter, a statement that was sent and then failed on the server with "division by zero", and a batch of two rows, which logs the warning twice. With the base classes none of them logs anything.
  - fact: `PgConnection.java:371` and `PgConnection.java:844` follow the same pattern: opening and closing 20 connections raised `getWatchedCount()` by 20. No warning follows because `onClean` has already set `openStackTrace` to null.
- Reproducer:

  ```java
  StreamWrapper w = new StreamWrapper(new ByteArrayInputStream(new byte[60000]));
  w.close();
  Driver.getCleanerInstance().getWatchedCount();
  // current: 1, expected: 0
  w = null;
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: nothing is logged
  ```

- Proposed solution: F33 resolves this: `close()` ends the registration and runs the cleaning action once. If F33 is deferred, this finding is deferred with it.
- Retest: After `StreamWrapper.close()` and after `PgConnection.close()`, `getWatchedCount()` is back to its earlier value without a garbage collection. A garbage collection then logs no leak warning, both for a wrapper closed directly and for a 60000-byte `setBinaryStream` parameter and a 60000-character `setCharacterStream(int, Reader)` parameter whose statements were executed and closed. An `IOException` from the cleanup still reaches the caller of `close()`, and an abandoned wrapper still has its temporary file deleted.

### F33 major: Whether the application leaked an object is decided in 17 places, and nine of them are wrong, because ending an object does not end its registration in the cleaner (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:178-194` · Confidence: high

- Problem: `LazyCleaner` passes `leak = true` for every object that is still registered when it is collected. That is correct only if every way of ending an object removes its registration, and none in the driver does. Each class therefore keeps its own substitute, such as a stack trace set to null or no check at all, and each further way of ending an object can be missed, as `abort()` was.
- Evidence:
  - fact: `Node.clean()` (`LazyCleaner.java:178`) removes the registration and passes `leak = false`, but no driver object calls it: `StreamWrapper.java:77` and `PgConnection.java:371` discard the `Cleanable` that `register` returns.
  - fact: At the reviewed head, JDK 17 and PostgreSQL 17: the warning is logged after a garbage collection for a stream parameter that was executed, for one dropped by `clearBatch()`, and, with `logUnclosedConnections=true`, for a connection ended by `abort()`. The base logs only the last of these.
  - fact: Run with a trial patch that does what is proposed here: `getWatchedCount()` is back to its earlier value right after `StreamWrapper.close()`, `PgConnection.close()`, and `abort`, no wrong site logs a warning any more, an abandoned connection still logs one, and the temporary files are deleted. An `IOException` from the action reaches the caller of `clean()`; at the head it is only logged.
  - fact: In the same run, a parameter that was never sent stays registered until it is collected, so the cleaner still passes `leak = true` for it. Ending the registration in `close()` alone therefore does not silence that warning.
  - fact: `SimpleParameterList.copy()` copies the references (`SimpleParameterList.java:437`), and `addBatch()` stores such a copy (`PgPreparedStatement.java:1129`), so a batch row shares its `StreamWrapper` with the current parameters.
- Proposed solution: Let the registration record whether an object was ended, and report a leak only for an object the application has to close.
  
  - `StreamWrapper` and `PgConnection` keep the `Cleanable`, and `close()` ends through `clean()`, which removes the registration and runs the action once. `clean()` has to pass an `IOException` from the action to the caller of `close()`; `Node.onClean` now catches it. `PgConnection.close()` still turns it into "Unable to close connection properly".
  - Aborting a connection ends through `clean()` too, after `queryExecutor.abort()` has closed the socket, so that the action sends no Terminate message. `abort(Executor)` also has to do this before it returns early for a connection that is already closed.
  - The application does not own a `StreamWrapper`, so an unsent one is no leak of the application. `StreamWrapperCleaningAction` deletes its file without a warning whatever `leak` is. A record for debugging, if wanted, goes to a level the default configuration drops: `Deleting temporary file /tmp/postgres-pgjdbc-stream123.tmp of a stream parameter that was never sent to the server`.
  
  The places that drop an unsent parameter then need no change. Closing the wrapper there would break `addBatch()` followed by `clearParameters()`, because the batch row shares it.
  
  The places that take part in the decision now:
  
  Wrong:
  - `StreamWrapper.java:106`: `close()` keeps the registration
  - `PgConnection.java:844`: `close()` keeps the registration; the cleared stack trace hides it
  - `PgConnection.java:1301` and `PgConnection.java:1679`: `abort` keeps the registration and the stack trace
  - `StreamWrapperCleaningAction.java:44`: reports every unsent parameter as a leak
  - `SimpleParameterList.java:78`: drops a replaced parameter, which is then reported
  - `SimpleParameterList.java:445`: `clear()` does the same
  - `PgPreparedStatement.java:208`: closing the statement does the same
  - `PgStatement.java:777`: `clearBatch()` does the same
  - `PgStatement.java:798`: a batch that fails does the same for its unsent rows
  
  Right:
  - `LazyCleaner.java:73`: registration without an action
  - `LazyCleaner.java:124`: the cleaner thread passes `leak = true`
  - `LazyCleaner.java:178`: `clean()` passes `leak = false`, once
  - `PgConnection.java:371`: registers only a fully constructed connection
  - `PgConnectionFinalizeAction.java:84`: warns only when `leak` is true and the stack trace is set
  - `SimpleParameterList.java:416`: closes the wrapper after sending it
  - `PGPooledConnection.java:103`: closes the physical connection
  - `Driver.java:367`: closes a connection that arrives after the login timeout
- Retest: After `StreamWrapper.close()`, `PgConnection.close()`, and `PgConnection.abort(Runnable::run)`, `getWatchedCount()` is back to its earlier value without a garbage collection. After a garbage collection, no WARNING is logged for any of these, for a large stream parameter dropped by `clearBatch()` or by a batch that fails before sending it, or for `abort` on a connection the server had already ended. A connection dropped without `close()` or `abort()` still logs one warning with `logUnclosedConnections=true`. An `IOException` from the cleanup reaches the caller of `close()`. `addBatch()`, `clearParameters()`, and `executeBatch()` with a large stream still insert the row.

### F5 minor: Discarding a PreparedStatement with a large stream parameter now logs a WARNING by default, which names an internal class and which the application cannot prevent (intent-scope,naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44-46` · Confidence: high

- Problem: Closing a statement without executing it, replacing the parameter, clearing the parameters or the batch, or an execution that fails before the parameter is sent is enough. The application passed an `InputStream` and never sees the `StreamWrapper` it is told was "never closed". Before the change the driver deleted the file silently, and no commit message mentions the new warning.
- Evidence:
  - fact: The base `StreamWrapperFinalizeAction.finalize()` only called `close()`, which logs nothing.
  - fact: Run against PostgreSQL 17 with 60000-byte streams, each logs `WARNING: Finalizing a StreamWrapper that was never closed:` after a GC: a statement closed without execution, a replaced parameter, `clearParameters()`, `addBatch()` followed by `clearBatch()`, an execution that fails with "No value specified for parameter 2.", a batch that fails that way before it reaches the row with the stream, and an execution with `preferQueryMode=simple`, which fails with a syntax error. The temporary file is deleted in each case. With the base classes none of them logs anything.
  - fact: Only `SimpleParameterList.writeV3Value` closes a wrapper (`SimpleParameterList.java:415-418`); `SimpleParameterList.bind()` and `clear()`, `PgPreparedStatement.closeImpl()`, and `PgStatement.clearBatch()` drop it open.
  - fact: The message ends in a colon with nothing after it. The connection message it resembles passes a stack trace (`PgConnectionFinalizeAction.java:85`), and is logged only with `logUnclosedConnections=true`.
- Reproducer:

  ```java
  try (PreparedStatement ps = con.prepareStatement("select length(?::bytea)")) {
    ps.setBinaryStream(1, new ByteArrayInputStream(new byte[60000]));
  }
  System.gc();
  // current:  WARNING: Finalizing a StreamWrapper that was never closed:
  // expected: no warning, and the temporary file is deleted
  ```

- Proposed solution: F33 resolves this: the driver deletes the file of an unsent parameter without a warning. If F33 is deferred, take the warning out of this change, since the base logged none.
- Retest: After a GC, no WARNING is logged and the temporary file is gone, for a statement closed without execution, for one whose stream parameter was replaced by a second `setBinaryStream` before execution, for `addBatch()` followed by `clearBatch()`, and for an execution that fails because another parameter is not set. A record kept at a lower level is a complete sentence and does not mention `StreamWrapper`.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F15 minor: The note that cleanup may run more than once was removed from PgConnectionFinalizeAction, although onClean() still runs twice for a closed connection (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:82-89` · Confidence: high

- Problem: Without the note, a maintainer can add a step that is wrong on the second call. `StreamWrapperCleaningAction` already has one: it logs.
- Evidence:
  - fact: The change removes the comment "Implementation note: close() might be called multiple times (e.g. by the user, and from finalize()", followed by "Please keep the implementation safe in those cases".
  - fact: `PgConnection.close()` calls `finalizeAction.onClean(false)` (`PgConnection.java:844`) and leaves the registration in place, so the cleaner calls `onClean(true)` later.
- Proposed solution: F33 resolves this: closing goes through a registration that runs its action only once, and the note is then not needed. If F33 is deferred, this finding is deferred with it.
- Retest: Either `onClean()` runs at most once per connection, also when `Connection.close()` is called twice, or its comment says that it may run again and must stay safe.

### F34 minor, pre-existing: A connection ended with abort() is still logged as "never closed" when logUnclosedConnections is on (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1675-1687` (outside the diff) · Confidence: high

- Problem: `isClosed()` already returns true for such a connection, and JDBC defines `abort` as a way to end one. Someone who turns the property on to find leaks is sent, with a stack trace, to code that ended its connection correctly. The same happens when `abort()` is called on a connection the server has already dropped.
- Evidence:
  - fact: `PgConnection.abort()` only calls `queryExecutor.abort()` (`PgConnection.java:1301-1303`). It neither runs the cleaning action nor removes the registration made at `PgConnection.java:371`, so the action still holds `openStackTrace` when the cleaner calls `onClean(true)`. `close()` clears it through `finalizeAction.onClean(false)` (`PgConnection.java:844`).
  - fact: `abort(Executor)` returns at `PgConnection.java:1679-1681` when `isClosed()` is true, so a connection whose socket already failed never reaches `AbortCommand`.
  - fact: Run on JDK 17 with PostgreSQL 17: after `abort(Runnable::run)` and a garbage collection, `Finalizing a Connection that was never closed:` is logged. It is also logged when `pg_terminate_backend` ended the session before `abort` was called. Calling `close()` instead logs nothing in either case.
  - fact: The base revision logs the same warnings in the same two runs. No commit message mentions `abort`.
- Reproducer:

  ```java
  Connection c = DriverManager.getConnection(url + "&logUnclosedConnections=true");
  c.abort(Runnable::run);
  c.isClosed(); // true
  c = null;
  System.gc();
  // current:  WARNING: Finalizing a Connection that was never closed:
  // expected: nothing is logged
  ```

- Proposed solution: F33 resolves this: both `abort` paths end the registration once the socket is closed. If F33 is deferred, this finding is deferred with it.
- Retest: With `logUnclosedConnections=true`, a garbage collection logs no leak warning after `abort(Runnable::run)`, nor after `pg_terminate_backend` on the session, a failed query, and then `abort(Runnable::run)`. A connection dropped with neither `close()` nor `abort()` still logs one warning.
- Disposition: extend_scope
- Follow-up: not filed

## Findings without a class

### F2 major: The cleaner thread pins the class loader of the web application that opens the first connection, a leak SharedTimer was written to avoid (concurrency-lifecycle,correctness,change-reach,architecture)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:52-60` · Confidence: high

- Problem: Where several applications share one driver, the thread lives as long as any of them has a connection open. Until then the application that happened to start the thread cannot be unloaded.
- Evidence:
  - fact: `LazyCleaner.java:55` calls `new Thread(runnable, threadName)` in the thread that calls `register`, and never sets the context class loader, so the new thread inherits it.
  - fact: `SharedTimer.java:43-52` sets the context class loader to null around the creation of its thread, "to avoid TimerThread preventing current contextClassLoader - which may be the ClassLoader of a web application - from being GC:ed".
  - fact: Run on JDK 17 with another object still registered: a `URLClassLoader` that was only the context class loader during the first registration is not collected. With `thread.setContextClassLoader(null)` added, it is.
  - fact: A second reference remains. When a class loaded by that `URLClassLoader` makes the first registration, as application code does, the loader is still not collected with `setContextClassLoader(null)` alone. It is collected once the `Thread` is also created inside `AccessController.doPrivileged`.
  - inference: The second reference is the access control context that a new `Thread` captures from the call stack of its creator.
  - fact: `SharedTimerClassLoaderLeakTest` covers only the timer, and it loads all of `org.postgresql`, itself included, outside the leak-tested class loader (`@PackagesLoadedOutsideClassLoader(packages = "org.postgresql", ...)`), so a copy of it would not see the second reference.
- Reproducer:

  ```java
  // App is loaded by appLoader; its run() opens a connection
  Thread.currentThread().setContextClassLoader(appLoader);
  ((Runnable) appLoader.loadClass("App").getDeclaredConstructor().newInstance()).run();
  Thread.currentThread().setContextClassLoader(old);
  Connection other = DriverManager.getConnection(url); // keeps the "Cleaner" thread alive
  WeakReference<ClassLoader> ref = new WeakReference<>(appLoader);
  appLoader = null;
  System.gc();
  // current: ref.get() != null, expected: null
  ```

- Proposed solution: The thread must hold neither the context class loader nor the protection domains of the code that opened the connection. `setContextClassLoader(null)` removes the first. Creating the thread inside `AccessController.doPrivileged` removes the second; the two together passed the run above.
- Retest: With one object still registered by another thread, a class loader becomes collectable after a GC when it was the context class loader of the first registration, and also when a class it loaded made that registration. A test covers both and fails without the fix.

### F3 major: No test covers what the cleaner does with a StreamWrapper, neither the cleanup of an abandoned one nor the silence for a closed one, and the closed case fails today (tests)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76-77` · Confidence: high

- Problem: The change moves the deletion of the temporary file from `finalize()` to the cleaner. If that stops working, no test fails.
- Evidence:
  - fact: No test names `StreamWrapper`, and the only `System.gc()` calls in `pgjdbc/src/test` are `LazyCleanerTest.java:69` and `LazyCleanerTest.java:134`, which use a private `LazyCleaner`.
  - fact: In a mutation run over 17 related test classes, both conditional mutants of `StreamWrapperCleaningAction.java:44` survive, and so does removing `finalizeAction.onClean(false);` at `StreamWrapper.java:106`.
  - fact: Run at the reviewed head: an abandoned 60000-byte wrapper has its temporary file deleted after `System.gc()`; a closed one is reported as never closed.
- Reproducer:

  ```java
  @Test
  public void closedStreamWrapperIsNotTreatedAsLeaked() throws Exception {
    int before = Driver.getCleanerInstance().getWatchedCount();
    new StreamWrapper(new ByteArrayInputStream(new byte[60000])).close();
    // current: before + 1, expected: before
    assertEquals("watched objects", before, Driver.getCleanerInstance().getWatchedCount());
  }
  ```

- Proposed solution: Add one test that abandons a wrapper over 51200 bytes and expects its file to be deleted, and one that closes a wrapper and expects the cleaner to leave it alone. The second passes only once closing a wrapper ends its registration (F1, F33). If the warning is removed, as F33 asks, the second test has to check the registration, because the absence of a warning then proves nothing.
- Retest: One test abandons a disk-backed `StreamWrapper`, asserts that its temporary file is deleted, and fails when the `register` call is removed. Another closes a wrapper and asserts that no registration is left and that a garbage collection logs no leak warning; it fails at 9e39f46.

### F4 major: No test abandons a PgConnection, so nothing fails if the cleaner stops closing leaked connections or stops logging them (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: Replacing the connection finalizer is the purpose of the change. Without the `register` call a leaked connection would keep its timer registration, and `logUnclosedConnections` would report nothing.
- Evidence:
  - fact: Diff coverage of the full test run: `PgConnectionFinalizeAction.java:85`, the call that logs `Finalizing a Connection that was never closed:`, is never executed.
  - fact: Mutation run: all four conditional mutants of `if (leak && openStackTrace != null)` at `PgConnectionFinalizeAction.java:84` survive.
  - fact: No test under `pgjdbc/src/test` uses `logUnclosedConnections`.
  - fact: Such a test is feasible: against PostgreSQL 17, an abandoned connection left `pg_stat_activity` after `System.gc()` and logged one warning with the stack trace of its creation.
- Reproducer:

  ```java
  // handler collects the records of Logger.getLogger(PgConnection.class.getName())
  @Test
  public void abandonedConnectionIsClosedAndReported() throws Exception {
    openAndAbandon("logUnclosedConnections=true&ApplicationName=leaktest");
    gcUntil(() -> backendsNamed("leaktest") == 0);
    assertEquals("leak warnings", 1,
        handler.getRecordsMatching(Pattern.compile("Connection that was never closed")).size());
  }
  ```

- Proposed solution: Add a test that opens a connection with `logUnclosedConnections=true`, drops it, and asserts that the backend disappears and the warning is logged once. As its counterpart, a closed connection logs nothing.
- Retest: A test abandons a `PgConnection` and asserts that the backend goes away and that one warning is logged. It fails when the connection is not registered with the cleaner, and when the condition at `PgConnectionFinalizeAction.java:84` is always false.

### F8 minor: An exception thrown while the cleaner thread logs a failure ends cleanup for good, because threadRunning stays true (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:128-132` · Confidence: high

- Problem: The logging call in the catch block is itself unprotected. If a log handler throws, the thread dies, `add` never starts another one, and abandoned connections and temporary files are not cleaned until the JVM exits.
- Evidence:
  - fact: `threadRunning` is reset only in `checkEmpty()` (`LazyCleaner.java:97`), and `add` starts a thread only when it is false (`LazyCleaner.java:111`).
  - fact: Run with a `java.util.logging.Handler` that throws a `RuntimeException`: the `Cleaner` thread died while `isThreadRunning()` stayed true. After the handler was repaired, an abandoned connection started no new thread, and its backend was still in `pg_stat_activity` after repeated `System.gc()`.
  - inference: A handler that throws an `Error` ends the thread in the same way, since nothing encloses the logging call.
- Proposed solution: When an exception ends the loop, `threadRunning` has to become false under the lock, so that the next registration starts a thread. The normal exit through `checkEmpty()` must not reset it a second time: a registration in between may already have started a new thread, and the flag would then allow two.
- Retest: After a log handler throws from the cleaner thread, an object registered later and then abandoned is still cleaned after a GC, whether the handler threw a `RuntimeException` or an `Error`.

### F9 minor: A failure to start the cleaner thread now makes opening a connection fail (reliability)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135-139` · Confidence: high

- Problem: Where the process is at its thread limit, `Thread.start()` throws `OutOfMemoryError`. The error leaves the `PgConnection` constructor after the server has accepted the connection, although the cleaner only serves leaked objects.
- Evidence:
  - fact: Nothing between `thread.start()` (`LazyCleaner.java:136`) and the `register` call in the constructor (`PgConnection.java:371`) handles the error.
  - fact: With a `ThreadFactory` that throws `OutOfMemoryError`, `register` throws the same error.
  - fact: A factory that returns null is already tolerated: `startThread()` returns false and the next registration tries again.
- Reproducer:

  ```java
  LazyCleaner c = new LazyCleaner(10, (ThreadFactory) r -> {
    throw new OutOfMemoryError("unable to create native thread");
  });
  c.register(new Object(), null);
  // current:  throws OutOfMemoryError
  // expected: returns, and the next register() tries to start the thread again
  ```

- Proposed solution: Treat a failure to create or start the thread like a null thread: log it and return false.
- Retest: `register()` returns when the factory throws and when `start()` of the created thread throws. A later `register()` with a working factory starts the thread, and both objects are cleaned.

### F10 minor: getWatchedCount() and isThreadRunning() read lock-guarded fields without the lock (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87-93` · Confidence: high

- Problem: A caller on another thread may see a stale value. `LazyCleanerTest` polls `isThreadRunning()` from the test thread and has no guarantee that it sees the change.
- Evidence:
  - fact: `watchedCount` and `threadRunning` are plain fields (`LazyCleaner.java:47-48`), written in the synchronized methods `add`, `remove`, and `checkEmpty`.
  - inference: A stale read was not reproduced; it follows from the Java memory model.
- Suggestion:

  ```java
    public synchronized int getWatchedCount() {
      return watchedCount;
    }

    public synchronized boolean isThreadRunning() {
      return threadRunning;
    }
  ```

- Retest: Every read of `watchedCount` and `threadRunning` happens under the lock that guards the writes, or the fields are volatile.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F11 minor: LazyCleaner is public and has no comment stating its contract: what an action may not reference, what `leak` means, which thread runs an action, and the unit of threadTtl (concurrency-lifecycle,naive-reader)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:33-42` · Confidence: high

- Problem: An action that references the registered object keeps it reachable, so it is never cleaned and nothing reports it. A slow action delays every other cleanup. Neither shows in the declarations, and both callers in this change already ignore the returned `Cleanable`.
- Evidence:
  - fact: No declaration in `LazyCleaner.java` has a doc comment.
  - fact: The cleaner holds every registered node through `first`, and the node holds its action (`LazyCleaner.java:49`, `LazyCleaner.java:168`).
  - fact: `onClean(true)` is called only from the cleaner thread (`LazyCleaner.java:124`); `clean()` passes false on the caller's thread (`LazyCleaner.java:179`).
  - fact: `threadTtl` is passed to `queue.remove(threadTtl)` (`LazyCleaner.java:122`), so it is in milliseconds.
- Proposed solution: Document `register`, `CleaningAction.onClean`, and the constructors: the action must not reference the registered object; registration is thread-safe; the owner calls `clean()` on the returned `Cleanable` when it closes; `leak` is true when the object became unreachable before that; `onClean(true)` runs on the one shared thread; `threadTtl` is in milliseconds.
- Retest: From the comments alone, a reader can state what an action may not reference, which thread runs `onClean` for each value of `leak`, what to do with the result of `register`, and the unit of `threadTtl`.

### F12 minor: The shared cleaner is exposed as a public method of Driver only for internal callers, and makes StreamWrapper in util depend on the driver entry point (architecture)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-804` · Confidence: medium

- Problem: Any application can register objects with the cleaner that all connections share, or change it with `setKeepThreadAlive`. Once released, the method is API to keep.
- Evidence:
  - fact: `StreamWrapper.java:11` imports `org.postgresql.Driver` only for `Driver.getCleanerInstance()`, while `Driver.java:17` imports `org.postgresql.util.LazyCleaner`.
  - fact: `CONTRIBUTING.md`: "API changes require discussion, use cases, etc. Code comes later."
  - fact: `Driver.getSharedTimer()` is an existing public method of the same kind, so the change follows a precedent, though no caller in `util` uses that one.
- Proposed solution: Hold the shared instance where the cleaner lives, for example behind a static accessor on `LazyCleaner`, and leave `Driver` unchanged.
- Retest: `StreamWrapper` does not import `Driver`, and `Driver` has no public method for the cleaner.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F13 minor: The comment on Driver.getCleanerInstance() explains why the getter was added, not what the returned cleaner is or who may use it (naive-reader)

`pgjdbc/src/main/java/org/postgresql/Driver.java:797-802` · Confidence: high

- Problem: "needs this" and "passing this all the way down" refer to nothing a reader of the public `Driver` API can see, and nothing says that the whole driver shares the instance.
- Evidence:
  - fact: The comment names only `StreamWrapper`; `PgConnection.java:371` registers with the same instance.
- Proposed solution: If F12 moves the accessor, this comment goes with it.
- Suggestion:

  ```java
    /**
     * Returns the cleaner shared by all connections and stream parameters of this driver. It releases
     * their resources when they become unreachable without being closed. For internal use only.
     *
     * @return the shared cleaner
     */
    public static LazyCleaner getCleanerInstance() {
  ```

- Retest: The comment on the accessor of the shared cleaner, wherever it is declared, says what the returned object does and that the driver shares it, and does not give the reason the getter was added.
- Introduced by: 4b80bc5a782da5d273323581bc1832b331744e3e

### F14 minor: Making the public class StreamWrapper final breaks code that extends it, in a minor release and without a changelog entry (compatibility)

`pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28` · Confidence: medium

- Problem: A subclass compiled against an earlier version no longer loads.
- Evidence:
  - fact: The base declares `public class StreamWrapper implements Closeable`. The commit message gives only the nullness checker as the reason: "Checker will complain about Uninitialized otherwise".
  - fact: `CONTRIBUTING.md`: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". `gradle.properties` has `pgjdbc.version=42.6.0`.
  - inference: No subclass outside the repository is known.
- Proposed solution: Keep the class open if the checker accepts a suppression at the constructor, as `PgConnection` does with `@SuppressWarnings({"method.invocation", "argument"})`; this was not run against the checker. If the class is meant to be internal, state the break in the changelog instead.
- Retest: A class that extends `StreamWrapper` compiles and loads, or the changelog names the break.
- Introduced by: 9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

### F18 minor, pre-existing: The class comment of PgConnectionFinalizeAction lists two actions and omits the main one: closing the connection to the server (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:26-29` · Confidence: high

- Evidence:
  - fact: "For now, it has two actions:" is followed by the stack trace and the shared timer (`PgConnectionFinalizeAction.java:23-27`).
  - fact: `onClean()` ends with `queryExecutorCloseAction.close();` (`PgConnectionFinalizeAction.java:89`). The base has the same comment and the same call.
- Proposed solution: Add an item for closing the connection to the server, and drop the count.
- Retest: The class comment names every action that `onClean()` performs.
- Disposition: extend_scope
- Follow-up: not filed

### F20 minor: The comment in the cleaner loop says exceptions from the cleanup action are ignored there, but they are caught elsewhere, and this branch logs a warning (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:129` · Confidence: high

- Evidence:
  - fact: `Node.onClean()` catches every `Throwable` of the action itself and logs it (`LazyCleaner.java:186-193`).
  - fact: The next line, `LazyCleaner.java:130`, logs at `WARNING` what the comment calls ignored.
- Suggestion:

  ```java
              // Log and continue: neither a failed cleanup nor an interrupt may stop the cleanup thread
  ```

- Retest: The comment does not say that exceptions are ignored, and what it says about the source of an exception matches the code.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F21 minor: The header of LazyCleaner says only that the package was changed and names no upstream location or version, though the copy also changes the API and the thread start (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:6-8` · Confidence: high

- Problem: A maintainer cannot find the original to compare or to take over fixes, and is told that the copy behaves the same.
- Evidence:
  - fact: `LazyCleaner.java:6`: "changes were made to move it into the org.postgresql.util package".
  - fact: Commit 24f376b used the dependency `net.juanlopes.lazycleaner:lazycleaner:1.1.0` before f88b536 replaced it with this copy.
  - fact: Commit eea88f4 made `CleaningAction` generic, and a17046b made `startThread()` report whether a thread was created.
- Proposed solution: Name the upstream project and the version that was copied (1.1.0, if the copy matches the dependency it replaced), and list the kinds of changes made since.
- Retest: The header identifies the upstream project and version and lists the kinds of changes made.

### F22 minor: Does the published jar have to carry the Apache License 2.0 text now that LazyCleaner is copied into the driver source? (question) (change-reach)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:8-14` · Confidence: medium

- Problem: The code was a dependency at first and is now source of this project, so the license collection for shaded dependencies does not see it.
- Evidence:
  - fact: The root `LICENSE` holds the BSD license text, and `licenses/` has entries only for `scram` and `stringprep`.
  - fact: `pgjdbc/build.gradle.kts:207-214` renders the license of the jar from the root `LICENSE` and the metadata of shaded dependencies.
  - fact: Apache License 2.0, section 4(a): "You must give any other recipients of the Work or Derivative Works a copy of this License". https://www.apache.org/licenses/LICENSE-2.0
- Proposed solution: If it does, add the license text for the copied class to the files packaged in `META-INF` and to the source distribution.
- Retest: The author shows where the published jar and source archive carry the Apache License 2.0 text, or gives the reason it is not needed.

### F26 minor: Await.until has no deadline, so a broken cleaner hangs the test run instead of failing a test (reliability,tests)

`pgjdbc/src/test/java/org/postgresql/util/Await.java:26-30` · Confidence: high

- Problem: The build then stops on an outer limit that does not name the condition.
- Evidence:
  - fact: With `ref.onClean(true);` at `LazyCleaner.java:124` removed, `LazyCleanerTest` was still running with no failure when it was killed after 20 s.
  - fact: The 5-minute default in `build-logic.test-junit5.gradle.kts:38` is `junit.jupiter.execution.timeout.default`, which applies to Jupiter tests. `LazyCleanerTest` uses the JUnit 4 `org.junit.Test` without a timeout.
- Proposed solution: Give `until` a deadline and a description of the condition, and throw an `AssertionError` with that description when the deadline passes.
- Retest: With the `onClean` call at `LazyCleaner.java:124` removed, `LazyCleanerTest` fails with a message that says what it waited for, instead of hanging.

### F28 nit: A connection whose constructor fails after finalizeAction is created is not registered for cleanup (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371` · Confidence: high

- Problem: The connection to the server is already open then, for example when `databaseMetadataCacheFields` is not a number. Closing it now depends on the JDK closing the abandoned socket.
- Evidence:
  - fact: `finalizeAction` is created at `PgConnection.java:345`, and `PGProperty.DATABASE_METADATA_CACHE_FIELDS.getInt(info)` can throw at line 364, before the registration.
  - fact: With `databaseMetadataCacheFields=abc`, and also with `databaseMetadataCacheFieldsMiB=abc`, `getConnection` throws, the backend is running, and `getWatchedCount()` has not grown. The backend disappears after a GC.
  - fact: At the base, the action had its own `finalize()`, which closed the connection from the moment the action was created. With `logUnclosedConnections=true` it also logged `Finalizing a Connection that was never closed:` for this failed `getConnection`, although the application never received a connection; the head logs nothing.
  - fact: Run with a trial patch that calls `finalizeAction.onClean(false)` when the constructor fails: the backend is gone before any GC for both properties, and no warning is logged.
- Proposed solution: When the constructor fails after `finalizeAction` is created, run the cleaning action with `leak = false` and rethrow the original exception. The registration stays at the end of the constructor: moved up, it would close the connection only after a GC and, with `logUnclosedConnections=true`, report a connection that the application never received as leaked.
- Retest: With an invalid `databaseMetadataCacheFields` or `databaseMetadataCacheFieldsMiB`, `getConnection` throws the same exception as before, and the driver closes the server connection itself instead of leaving it to the JDK. With `logUnclosedConnections=true`, a GC afterwards logs no leak warning.

### F29 nit: setKeepThreadAlive and keepAliveCleanable have no caller in the driver and can be removed (simplicity)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67-81` · Confidence: high

- Problem: They add a second way to control the lifetime of the thread, and become public API once released.
- Evidence:
  - fact: The repository uses `setKeepThreadAlive` only in its declaration and in `LazyCleanerTest`.
- Proposed solution: Remove the method, the field, and `testForceThreadAlive`.
- Retest: `setKeepThreadAlive` is gone, or production code calls it.

### F30 nit: The commented-out `Objects.requireNonNull(referent); // poor man`s reachabilityFence` leaves open whether a fence is needed; delete it or enable it with a reason (comments)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:174-175` · Confidence: high

- Evidence:
  - fact: `LazyCleaner.java:175` is disabled code, and nothing says why it was disabled.
- Suggestion:

  ```java
        this.action = action;
  ```

- Retest: The constructor holds no disabled code, or an active fence with its reason.
- Introduced by: f88b5367e0f332cede0d5e73dc4076ddd6166603

### F32 nit: testGetThread is named after its lookup helper, not after what it checks: the cleaner thread survives an interrupt and an exception thrown by an action (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:110-111` · Confidence: high

- Evidence:
  - fact: The test interrupts the thread (`LazyCleanerTest.java:126`), registers an action that throws `RuntimeException` (`LazyCleanerTest.java:117`), and waits for the thread to finish (`LazyCleanerTest.java:135`).
- Proposed solution: Name it for the scenario and the outcome, for example `cleanerThreadSurvivesInterruptAndFailingAction`.
- Retest: The name of the test says that the thread survives an interrupt and a failing action.

## Class C2: The shared cleaner is created with the arguments of the unit test

Root cause: Driver.CLEANER uses `new LazyCleaner(10, "Cleaner")`, the same arguments as LazyCleanerTest, instead of a timeout and a thread name chosen for production.

### F6 minor: The driver's cleaner thread wakes up about 100 times a second for as long as any connection is open (concurrency-lifecycle,correctness,performance)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Problem: The first argument is a timeout in milliseconds after which the thread checks whether it can exit. While a connection is registered it cannot, so an application with an idle connection pool has a permanently polling thread.
- Evidence:
  - fact: `LazyCleaner.java:122` waits in `queue.remove(threadTtl)`, and `LazyCleaner.java:125` ends the loop only when no node is registered.
  - fact: With one idle connection on JDK 17 and Linux, `voluntary_ctxt_switches` of the `Cleaner` thread grew by 98 per second over 3 seconds. The base has no such thread.
  - fact: With 30000 ms the same measurement gives 0, and an abandoned connection is still closed right after a GC, because an enqueued reference ends the wait at once.
- Proposed solution: The cost of the longer timeout is that the idle thread stays for up to 30 seconds after the last connection is gone.
- Suggestion:

  ```java
    private static final LazyCleaner CLEANER = new LazyCleaner(30_000, "Cleaner");
  ```

- Retest: With one idle open connection, the cleaner thread wakes at most once per second, and an abandoned connection is still closed promptly after a GC.

### F7 minor: The cleaner thread is named only "Cleaner", so a thread dump does not show that it belongs to the PostgreSQL driver (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:71` · Confidence: high

- Evidence:
  - fact: The driver's other threads are named `PostgreSQL-JDBC-SharedTimer-<n>` (`SharedTimer.java:50`) and `PostgreSQL JDBC driver connection thread` (`Driver.java:304`).
- Proposed solution: Pass `"PostgreSQL-JDBC-Cleaner"` as the thread name.
- Retest: The name of the running cleaner thread contains `PostgreSQL`.

## Class C3: Text and names still describe a finalizer

Root cause: The mechanism was replaced without updating the comments, the documentation page, and the names that describe finalization.

### F16 minor: The comment on PgConnection.finalizeAction still says the field keeps the action alive for its .finalize() method, which no longer exists (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:139-145` (outside the diff) · Confidence: high

- Problem: A maintainer who follows it misses the rule that applies now: the action must not reference the connection, or the connection is never collected.
- Evidence:
  - fact: `PgConnection.java:140-141`: "This field keeps finalize action alive, so its .finalize() method is called only when the connection itself becomes unreachable."
  - fact: The static cleaner now holds the action through `LazyCleaner.Node.action` (`LazyCleaner.java:168`).
- Proposed solution: Describe the present arrangement, for example: "Releases the resources of the connection, on close() or when the cleaner finds the connection unreachable. It must not reference the PgConnection, otherwise the connection is never collected."
- Retest: No comment in `PgConnection` refers to a `finalize()` method of the action, and the rule against referencing the connection is stated.

### F17 minor, pre-existing: The comment in PgConnection.close() says a connection whose constructor failed is still registered for cleanup, but no such connection is (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:838-839` (outside the diff) · Confidence: high

- Evidence:
  - fact: `PgConnection.java:839`: "When that happens the connection is still registered in the finalizer queue, so it gets finalized".
  - fact: The branch is for `queryExecutor == null`, which means that opening the connection failed (`PgConnection.java:261`). The action is created and registered only after that, at lines 345 and 371.
  - fact: The sentence was already untrue at the base: `PgConnection` had no `finalize()` there, and the finalizable action was created only after `queryExecutor` was set.
- Proposed solution: Remove the sentence, and the branch with it if nothing can call `close()` on a connection whose constructor threw.
- Retest: No comment claims that a connection whose constructor failed before `queryExecutor` was set is registered for cleanup.
- Disposition: extend_scope
- Follow-up: not filed

### F19 minor: The logUnclosedConnections documentation still says that the finalize() method closes a leaked connection, which this change removes (change-reach,docs-pages)

`docs/content/documentation/use.md:173-175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `use.md:173-175`: "the `finalize()` method will be called which will close the `Connection`", "The usage of a finalizer is just a stopgap solution", and "if the `finalize()` method is reached without having been closed the stacktrace is printed to the log".
  - fact: The change deletes `finalize()` from `PgConnectionFinalizeAction` and registers the action with `LazyCleaner` (`PgConnection.java:371`).
- Proposed solution: State what the user can rely on without naming the mechanism: the driver closes a connection that was garbage collected without `close()`, and with this property set it logs the stack trace of the place where the connection was opened.
- Retest: The entry names no finalizer or `finalize()` method and still says what is logged and when.

### F31 nit: PgConnectionFinalizeAction and the finalizeAction fields keep the name of the finalizer this change removes, while the sibling class became StreamWrapperCleaningAction (vocabulary)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:29` · Confidence: high

- Evidence:
  - fact: Both classes implement `LazyCleaner.CleaningAction`, and neither has a `finalize()` method. The fields are `PgConnection.java:145` and `StreamWrapper.java:144`.
- Proposed solution: Name them after the interface, for example `PgConnectionCleaningAction` and `cleaningAction`.
- Retest: No class or field that implements or holds a `CleaningAction` has `finalize` in its name.

## Class C4: LazyCleanerTest does not observe what the driver relies on

Root cause: The copied tests keep every handle, drop objects at once, and read the thread flag instead of the thread, so they miss failures that would affect abandoned connections.

### F23 minor: LazyCleanerTest keeps every Cleanable in a list, so it passes even when LazyCleaner loses its registered entries (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:50-58` · Confidence: high

- Problem: In the driver only the linked list in `LazyCleaner` keeps the entry of an abandoned object reachable. If the list drops an entry, its cleanup never runs, and no test notices.
- Evidence:
  - fact: With `if (first != null)` at `LazyCleaner.java:104` replaced by `if (false)`, `LazyCleanerTest` passes (3 tests), and the case below cleans 1 of 3 objects.
  - fact: With `if (first == node)` at `LazyCleaner.java:149` replaced by `if (true)`, `LazyCleanerTest` passes as well, and the case below cleans 2 of 3 objects.
- Reproducer:

  ```java
  LazyCleaner cleaner = new LazyCleaner(10, "Cleaner");
  AtomicInteger cleaned = new AtomicInteger();
  Object[] objects = {new Object(), new Object(), new Object()};
  for (int i = 0; i < objects.length; i++) {
    cleaner.register(objects[i], leak -> cleaned.incrementAndGet()); // handle discarded
  }
  // clear objects[1], objects[0], objects[2] in turn, with garbage collection after each
  assertEquals(3, cleaned.get()); // passes now; must fail when the list drops an entry
  ```

- Proposed solution: Add a case that registers several objects without keeping the handles, collects a middle entry first, and asserts that every action ran.
- Retest: A `LazyCleanerTest` case that discards the handles fails with `LazyCleaner.java:104` changed to `if (false)`, and one fails with `LazyCleaner.java:149` changed to `if (true)`.

### F24 minor: No LazyCleanerTest case keeps an object alive longer than the thread TTL, so the tests pass when the cleaner thread exits while objects are still registered (tests)

`pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:60-69` · Confidence: high

- Problem: Connections usually live longer than the timeout. If the thread stopped at the first idle timeout, a connection leaked later would not be cleaned up.
- Evidence:
  - fact: With `return false;` at `LazyCleaner.java:100` changed to `return true;`, `LazyCleanerTest` passes (3 tests), while the case below reports 0 instead of 1. The case passes at the reviewed head.
  - fact: `threadRunning` is set synchronously in `add` (`LazyCleaner.java:112`), so the waits for `t.isThreadRunning()` at `LazyCleanerTest.java:60` and `LazyCleanerTest.java:90` return at once.
- Reproducer:

  ```java
  LazyCleaner cleaner = new LazyCleaner(10, "Cleaner");
  AtomicInteger cleaned = new AtomicInteger();
  Object obj = new Object();
  cleaner.register(obj, leak -> cleaned.incrementAndGet());
  Thread.sleep(200); // several TTLs pass with obj still registered
  obj = null;
  gcUntil(() -> cleaned.get() == 1);
  assertEquals(1, cleaned.get()); // passes now; must fail when the thread exits early
  ```

- Proposed solution: Add a case in which the object stays reachable for several TTLs before it is dropped, and assert that its action runs.
- Retest: A `LazyCleanerTest` case fails when `checkEmpty` returns true for a non-empty list (`LazyCleaner.java:100`).

### F25 minor: No test checks the cleaner's thread itself: that there is one, that it is a daemon, that it exits when idle, or that a factory returning null is handled (tests)

`pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:111-113` · Confidence: high

- Problem: The tests read only the `isThreadRunning` flag. An extra thread per connection, or a non-daemon thread that keeps the JVM alive, would pass.
- Evidence:
  - fact: `LazyCleanerTest` passes with `if (!threadRunning)` at `LazyCleaner.java:111` replaced by `if (true)`, with `thread.setDaemon(true)` at `LazyCleaner.java:56` removed, and with `return true;` at `LazyCleaner.java:98` changed to false, after which the thread never exits.
  - fact: Diff coverage: `return false;` at `LazyCleaner.java:139`, for a `ThreadFactory` that returns null, is never executed.
- Proposed solution: Register two objects with a cleaner whose threads the test can observe. Assert one daemon thread, and that it terminates after both objects are cleaned. Cover the null factory result in a separate case.
- Retest: Tests fail when `LazyCleaner.java:111` always starts a thread, when `setDaemon(true)` is removed, and when the thread keeps looping after the flag is cleared. One case uses a factory that returns null.

## Held until the code is settled

### F27 minor: The title is still marked "WIP", and neither it nor the commit messages say why the finalizers are removed or what users will notice (change-description)

no line · Confidence: medium

- Problem: The commit messages are the only description, and the repository generates its changelog from them. A reader has to find in the diff that a public class became final and that a new thread runs.
- Evidence:
  - fact: The first commit is `fix: use lazycleaner implementation to remove finalizer WIP`, with no body. None of the fourteen messages says what is wrong with the finalizers.
  - fact: `CONTRIBUTING.md` on the body: "The body should include the motivation for the change and contrast this with previous behavior." On the messages: "we use the git commit messages to **generate the change log**".
  - inference: The change is squashed on merge: recent commits on the target branch have subjects such as `fix: remove redundant code (#2824)`.
- Proposed solution: Retitle it, for example, "fix: replace finalize() with a reference-queue cleaner for connections and stream parameters". In the body, state the problem with `finalize()` first. Then list whichever of these outcomes the merged code still has: `StreamWrapper` is final, abandoned stream parameters log a warning, `Driver` has a new public method, a daemon thread runs while connections are open.
- Retest: The title has no WIP marker. The description gives the reason for removing the finalizers and names every outcome a user can observe in the final code.
