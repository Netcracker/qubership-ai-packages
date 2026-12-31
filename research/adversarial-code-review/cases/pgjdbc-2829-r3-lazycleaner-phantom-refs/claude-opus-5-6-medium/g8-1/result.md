# Review: fix: use lazycleaner implementation to remove finalizer WIP

Result: REQUEST_CHANGES (5 major, 25 minor, 2 nit)
Revision: `05b129fedd866afc7fd41c6d8a266d231fbca1f4...9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0`
Not checked: the new cleanup of abandoned connections and large streams was not run against a real PostgreSQL server, Java 8, or Windows, because none was available. It ran only against stub servers on Linux with JDK 17 and 25. Without a server, 5398 of the module's 6222 tests failed.
Held until the code is settled: 1 finding (F27, in the ledger, counted above)

The counts leave out the three findings marked pre-existing. The base has those defects too, but each is a small fix in code this change already touches.

## Main problems

1. An explicit close bypasses the cleaner registration (major): `StreamWrapper.close()` and `PgConnection.close()` call the cleaning action directly instead of the `Cleanable` that `register` returned. The registration outlives the close, and the action runs a second time with `leak` true. Findings F1, F22.

## Findings

Paths are shortened: `Driver.java` is in `pgjdbc/src/main/java/org/postgresql/`, `PgConnection*.java` in its `jdbc/` directory, and `LazyCleaner.java` and `StreamWrapper*.java` in its `util/` directory. The test files are in `pgjdbc/src/test/java/org/postgresql/util/`.

**Major**

- **F1 major** `StreamWrapper.java:102`: Closing a `StreamWrapper` or a `PgConnection` does not unregister it from the cleaner, so every properly closed large stream is later logged as "never closed".
- **F2 major** `Driver.java:71`: The cleaner thread wakes about 100 times a second for as long as any connection is open.
- **F3 major** `LazyCleaner.java:56`: The cleaner thread inherits the context class loader of the thread that opens the first connection, so it can keep an undeployed web application in memory.
- **F4 major** `StreamWrapper.java:76`: No test checks that an abandoned `StreamWrapper` deletes its temporary file, or that a closed one is not reported as never closed.
- **F5 major** `PgConnectionFinalizeAction.java:83`: No test checks that an abandoned `PgConnection` is still closed and reported now that `finalize()` is gone.
- **F6 major, pre-existing** `StreamWrapper.java:69`: The constructor leaves its temporary file on disk when reading the source stream or writing the file throws `IOException`.

**Minor: behavior and compatibility**

- **F7 minor** `PgConnection.java:371`: A `PgConnection` whose constructor fails after creating `finalizeAction` no longer sends Terminate, because the action is registered only on the last line.
- **F8 minor** `LazyCleaner.java:128`: A log handler that throws ends the cleaner thread but leaves `threadRunning` true, so nothing is ever cleaned again.
- **F9 minor** `LazyCleaner.java:87`: `getWatchedCount()` and `isThreadRunning()` read fields without the lock that guards their writes.
- **F10 minor** `StreamWrapperCleaningAction.java:44`: A large stream parameter that is set but never sent logs a WARNING that the application can neither prevent nor trace.
- **F11 minor** `LazyCleaner.java:190`: An abandoned connection whose socket is already broken now logs "Unexpected exception in cleaner thread" at WARNING.
- **F12 minor** `StreamWrapper.java:28`: Making the public class `StreamWrapper` final breaks subclasses outside the driver, and nothing tells users.
- **F13 minor, medium confidence** `LazyCleaner.java:6`: The Apache-2.0 copy of `LazyCleaner` is missing from the third-party licenses that the jar ships. This comes from reading the build script; the jar's license file could not be built offline.
- **F14 minor** `Driver.java:71`: The driver's background thread is named "Cleaner", so a thread dump does not show that it belongs to pgjdbc.

**Minor: design**

- **F15 minor** `Driver.java:797`: Holding the shared cleaner on `Driver` makes `StreamWrapper` depend on the entry-point class.
- **F18 minor** `LazyCleaner.java:67`: `setKeepThreadAlive` and its `keepAliveCleanable` field are used only by the copied test.
- **F19 minor** `LazyCleaner.java:40`: `CleaningAction` declares a type parameter for its exception, but every use in main code is the raw type.
- **F20 minor** `StreamWrapper.java:71`: The change removes the finalizers but keeps "finalize" in the names of the new cleanup.

**Minor: comments, documentation, and description**

- **F16 minor** `Driver.java:798`: The Javadoc of `getCleanerInstance()` explains why the method was added, not what it returns.
- **F17 minor** `LazyCleaner.java:83`: `LazyCleaner` has no Javadoc for the rules a caller has to follow.
- **F21 minor** `PgConnection.java:139`: The Javadoc of `finalizeAction` still says that its `.finalize()` method is called when the connection becomes unreachable.
- **F22 minor** `PgConnectionFinalizeAction.java:82`: With the implementation note removed, nothing says that `onClean()` runs twice for every closed connection.
- **F23 minor, pre-existing** `PgConnection.java:838`: The comment in `close()` says that a connection whose constructor failed is still finalized, but nothing is registered for it.
- **F24 minor** `LazyCleaner.java:175`: The "poor man's reachabilityFence" in the `Node` constructor is commented out, so the guard it names does not exist.
- **F25 minor** `docs/content/documentation/use.md:173`: The user guide still says that `finalize()` closes a leaked connection and prints its stack trace.
- **F26 minor** commit messages: No message says why the finalizers are replaced or what users will observe.

**Minor: tests**

- **F28 minor** `LazyCleanerTest.java:50`: `testPhantomCleaner` keeps every `Cleanable`, so it passes even when `LazyCleaner` loses its registrations.
- **F29 minor** `LazyCleanerTest.java:71`: The tests check only the `threadRunning` flag, so a cleaner thread that never ends, or one thread per registration, passes.
- **F30 minor** `Await.java:26`: `Await.until` has no time limit, so a broken cleaner hangs the build instead of failing a test.
- **F31 minor** `LazyCleanerTest.java:111`: `testGetThread` asserts nothing about the throwing action or the interrupt it sets up.
- **F32 minor** `LazyCleaner.java:135`: No test covers a `ThreadFactory` that returns null, the case `startThread` handles by leaving the cleaner stopped.

**Nit**

- **F33 nit, pre-existing** `PgConnectionFinalizeAction.java:26`: The class Javadoc counts two actions, but `onClean()` also closes the query executor.
- **F34 nit** `LazyCleaner.java:129`: The catch comment says that it ignores exceptions from the cleanup action, but those never reach it.
- **F35 nit** `LazyCleanerTest.java:25`: `LazyCleanerTest` is a new JUnit 4 class, while `TESTING.md` recommends JUnit 5 for new tests.

## Needed to complete the review

- **Real server:** cleanup of an abandoned connection during query traffic, with SSL or GSS, and with cancel timers was read, not run. A failure there could add a finding.
- **Upstream source:** `net.juanlopes.lazycleaner:lazycleaner:1.1.0` was not available. A comparison would show which `LazyCleaner` defects came with the copy and which the change introduced.
- **Java 8 and Windows:** neither was run. On Windows, an open stream can block the deletion of the temporary file.

Nothing was published, the checkout is unchanged, and the review's worktrees are removed. The ledger has the evidence, proposed fix, and acceptance check for each finding.

Files are in `/var/tmp/eval-247/tmp/tmp.pqC6PkYzvW/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461`:
- review.json
- ledger.md
