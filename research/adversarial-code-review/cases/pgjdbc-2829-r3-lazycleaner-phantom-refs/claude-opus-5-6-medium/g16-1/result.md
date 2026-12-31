# Review: fix: use lazycleaner implementation to remove finalizer WIP

Result: REQUEST_CHANGES (5 major, 21 minor, 5 nit)
Revision: `05b129fedd866afc7fd41c6d8a266d231fbca1f4...9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0`
Held until the code is settled: 1 finding (F27, in the ledger)

## Main problems

1. **Ending an object does not end its registration in the cleaner** (major): `StreamWrapper` and `PgConnection` discard the `Cleanable` that `register()` returns. An object that was closed, aborted or dropped by the driver stays registered, and the cleaner treats it as leaked. F33 carries the fix. Findings F1, F5, F15, F33, F34.
2. **The shared cleaner uses the unit test's arguments** (minor): `Driver.CLEANER` is `new LazyCleaner(10, "Cleaner")`, with no timeout or thread name chosen for production. Findings F6, F7.
3. **Text and names still describe a finalizer** (minor): the comments, documentation page and names were not updated with the mechanism. Findings F16, F17, F19, F31.
4. **`LazyCleanerTest` misses what the driver relies on** (minor): the copied tests keep every handle, drop objects at once, and read the thread flag instead of the thread. Findings F23, F24, F25.

## Findings

Main sources are under `pgjdbc/src/main/java/org/postgresql/`, and tests under `pgjdbc/src/test/java/org/postgresql/`.

**Major**
- **F1 major** `util/StreamWrapper.java:103`: A `StreamWrapper` that was closed is still logged as "never closed" once it is garbage collected. Streams of unknown length over 51,200 bytes trigger this even when the statement ran and everything was closed.
- **F2 major** `util/LazyCleaner.java:52`: The cleaner thread pins the class loader of the web application that opens the first connection, a leak `SharedTimer` was written to avoid.
- **F3 major** `util/StreamWrapper.java:76`: No test covers what the cleaner does with a `StreamWrapper`, neither the cleanup of an abandoned one nor the silence for a closed one. The closed case fails today.
- **F4 major** `jdbc/PgConnection.java:371`: No test abandons a `PgConnection`, so nothing fails if the cleaner stops closing or logging leaked connections.
- **F33 major** `util/LazyCleaner.java:178`: Whether the application leaked an object is decided in 17 places, and nine are wrong, because ending an object does not end its registration.

**Minor**
- **F5 minor** `util/StreamWrapperCleaningAction.java:44`: Discarding a `PreparedStatement` with a large stream parameter now logs a WARNING by default. It names an internal class, and the application cannot prevent it.
- **F6 minor** `Driver.java:71`: The cleaner thread wakes up about 100 times a second for as long as any connection is open.
- **F7 minor** `Driver.java:71`: The thread is named only "Cleaner", so a thread dump does not show that it belongs to the PostgreSQL driver.
- **F8 minor** `util/LazyCleaner.java:128`: An exception thrown while the cleaner thread logs a failure ends cleanup for good, because `threadRunning` stays true.
- **F9 minor** `util/LazyCleaner.java:135`: A failure to start the cleaner thread now makes opening a connection fail.
- **F10 minor** `util/LazyCleaner.java:87`: `getWatchedCount()` and `isThreadRunning()` read lock-guarded fields without the lock.
- **F11 minor** `util/LazyCleaner.java:33`: `LazyCleaner` is public and has no comment stating its contract: what an action may not reference, what `leak` means, which thread runs an action, and the unit of `threadTtl`.
- **F12 minor, medium confidence** `Driver.java:797`: The shared cleaner is a public method of `Driver` only for internal callers, and it makes `StreamWrapper` in `util` depend on the driver entry point.
- **F13 minor** `Driver.java:797`: The comment on `getCleanerInstance()` explains why the getter was added, not what the cleaner is or who may use it.
- **F14 minor, medium confidence** `util/StreamWrapper.java:28`: Making the public class `StreamWrapper` `final` breaks code that extends it, in a minor release and without a changelog entry.
- **F15 minor** `jdbc/PgConnectionFinalizeAction.java:82`: The note that cleanup may run more than once was removed, although `onClean()` still runs twice for a closed connection.
- **F16 minor** `jdbc/PgConnection.java:139`: The comment on `finalizeAction` still refers to its `.finalize()` method, which no longer exists.
- **F17 minor, pre-existing** `jdbc/PgConnection.java:838`: A comment in `close()` says a connection whose constructor failed is still registered for cleanup, but none is.
- **F18 minor, pre-existing** `jdbc/PgConnectionFinalizeAction.java:26`: The class comment lists two actions and omits the main one, closing the connection to the server.
- **F19 minor** `docs/content/documentation/use.md:173`: The `logUnclosedConnections` documentation still says that `finalize()` closes a leaked connection.
- **F20 minor** `util/LazyCleaner.java:129`: The comment in the cleaner loop says exceptions from the cleanup action are ignored there, but they are caught elsewhere, and this branch logs a warning.
- **F21 minor** `util/LazyCleaner.java:6`: The header names no upstream location or version and says only the package changed, though the copy also changes the API and the thread start.
- **F22 minor, medium confidence, question** `util/LazyCleaner.java:8`: Does the published jar have to carry the Apache License 2.0 text now that `LazyCleaner` is copied into the driver source?
- **F23 minor** `util/LazyCleanerTest.java:50`: The test keeps every `Cleanable` in a list, so it passes even when `LazyCleaner` loses its registered entries.
- **F24 minor** `util/LazyCleanerTest.java:60`: No case keeps an object alive longer than the thread timeout, so the tests pass when the cleaner thread exits while objects are still registered.
- **F25 minor** `util/LazyCleaner.java:111`: No test checks that there is one cleaner thread, that it is a daemon, that it exits when idle, or that a factory returning null is handled.
- **F26 minor** `util/Await.java:26`: `Await.until` has no deadline, so a broken cleaner hangs the test run instead of failing a test.
- **F34 minor, pre-existing** `jdbc/PgConnection.java:1675`: A connection ended with `abort()` is still logged as "never closed" when `logUnclosedConnections` is on.

**Nit**
- **F28 nit** `jdbc/PgConnection.java:371`: A connection whose constructor fails after `finalizeAction` is created is not registered for cleanup. Registering earlier would bring back a false leak warning, so the ledger proposes a different fix.
- **F29 nit** `util/LazyCleaner.java:67`: `setKeepThreadAlive` and `keepAliveCleanable` have no caller in the driver and can be removed.
- **F30 nit** `util/LazyCleaner.java:174`: The commented-out `Objects.requireNonNull(referent)` leaves open whether a reachability fence is needed.
- **F31 nit** `jdbc/PgConnectionFinalizeAction.java:29`: `PgConnectionFinalizeAction` and the `finalizeAction` fields keep the finalizer's name, while the sibling class became `StreamWrapperCleaningAction`.
- **F32 nit** `util/LazyCleanerTest.java:110`: `testGetThread` is named after its lookup helper, not what it checks: the thread survives an interrupt and a failing action.

## What was run

- **Test suite:** the full `:postgresql:test` run on JDK 17 and PostgreSQL 17 had 6,719 tests, with 3 failures and 57 skipped. The failures are `DatabaseMetaDataTest` cases that hit PostgreSQL 17's array type naming. They look unrelated to this change, but the base was not run to confirm it.
- **Test strength:** tests execute 83 of the 84 changed lines measured. Of 63 mutants, 18 survived a run narrowed to 17 test classes.
- **Trial fix for F33:** a trial patch removed the false warnings, and abandoned connections were still reported. It was not run against the test suite or the nullness checker.
- **Not covered:** nothing ran on JDK 8 or Windows. The copy was not compared with the upstream lazy-cleaner source, which was not available.

Nothing was published, and your checkout is unchanged. The temporary worktrees and containers are removed. The ledger has the evidence, proposed fix and acceptance check for each finding.

- Review: `/var/tmp/eval-247/tmp/tmp.Y0bNCxR8Jc/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/review.json`
- Ledger: `/var/tmp/eval-247/tmp/tmp.Y0bNCxR8Jc/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/ledger.md`
