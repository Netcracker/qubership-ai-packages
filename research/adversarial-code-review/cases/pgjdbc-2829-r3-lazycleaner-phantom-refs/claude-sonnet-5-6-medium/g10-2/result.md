# Review: Use LazyCleaner instead of finalize()

Result: REQUEST_CHANGES (5 major, 20 minor, 5 nit)
Revision: 05b129fedd866afc7fd41c6d8a266d231fbca1f4...9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0
Not checked: No PostgreSQL server was available: 5398 of 6222 tests could not run, and connection and COPY behavior was checked by reading or against a stub server, not a real backend.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. **The cleaner registrations are not held by what owns the resource (major).** Both registrations discard the `Cleanable` and watch an object whose lifetime is not that of the socket or temporary file. Findings F1, F31, F34, F5, F17, F35.
2. **The two cleanups moved off `finalize()` have no tests (major).** The new tests exercise `LazyCleaner` alone. Findings F3, F4.
3. **Text and names still describe finalizers (minor).** Findings F18, F19, F20, F21.
4. **The abandoned-stream warning copies the `Connection` warning (minor)**, without its opt-in or its stack trace. Findings F11, F12.
5. **The copied cleaner is public general-purpose API (minor)**, although the driver only needs an internal helper. Findings F14, F15, F25, F30.
6. **`LazyCleanerTest` observes little beyond the running flag and watch count (minor).** Findings F7, F8, F10, F29.

## Findings

Source paths are relative to `pgjdbc/src/main/java/org/postgresql/` unless they start with `pgjdbc/` or `docs/`.

**Major**

- **F1 major** `util/StreamWrapper.java:103`: Closing a `StreamWrapper` leaves it registered, so garbage collection runs the cleanup again and logs a false "never closed" WARNING.
- **F2 major** `util/LazyCleaner.java:55`: The cleaner thread inherits the context class loader of the first thread that registers, which can keep a web application's class loader from being unloaded.
- **F3 major** `util/StreamWrapper.java:76`: No test checks that a large stream's temporary file is deleted, either by `close()` or after the wrapper is abandoned.
- **F4 major** `jdbc/PgConnectionFinalizeAction.java:83`: No test checks that an abandoned connection is closed and reported, or that a closed one is not reported.
- **F31 major** `util/LazyCleaner.java:83`: Both registrations discard the `Cleanable` and watch the wrong lifetime, so cleanup is run, kept or lost at the wrong time.

**Minor**

- **F5 minor** `jdbc/PgConnection.java:371`: Registration is the constructor's last line, so a constructor that throws late no longer closes the backend connection cleanly.
- **F6 minor** `Driver.java:71`: The thread TTL of 10 is in milliseconds, so the thread wakes about 100 times a second while anything is registered.
- **F7 minor** `util/LazyCleaner.java:104`: No test cleans one of several registrations and checks the others stay watched, so broken list linking passes.
- **F8 minor** `util/LazyCleaner.java:95`: The tests pass if the cleaner thread never exits, or if every registration starts another thread.
- **F9 minor** `pgjdbc/src/test/java/org/postgresql/util/Await.java:26`: `Await.until` has no deadline, so a regression hangs the run instead of failing a test.
- **F10 minor** `util/LazyCleaner.java:55`: No test checks that the cleaner thread is a daemon.
- **F11 minor** `util/StreamWrapperCleaningAction.java:44`: Unclosed streams now log a WARNING by default, even after the statement was closed with `preferQueryMode=simple`. Unclosed connections are reported only on opt-in.
- **F12 minor** `util/StreamWrapperCleaningAction.java:45`: The leak message ends in a colon with nothing after it and identifies nothing.
- **F13 minor** `Driver.java:71`: The thread is named just "Cleaner", so a thread dump does not show that it belongs to the driver.
- **F14 minor** `Driver.java:802`: A new public `Driver.getCleanerInstance()` exposes an internal utility and makes `StreamWrapper` depend on `Driver`.
- **F15 minor** `Driver.java:797`: Its Javadoc does not say what the cleaner is for or who shares it.
- **F16 minor** `util/LazyCleaner.java:33`: `LazyCleaner`, `CleaningAction` and `register()` document none of the rules a caller depends on.
- **F17 minor** `jdbc/PgConnectionFinalizeAction.java:82`: The note that cleanup can run more than once was removed, though it still does.
- **F18 minor** `jdbc/PgConnection.java:139`: The `finalizeAction` field comment still describes `.finalize()`.
- **F19 minor, pre-existing** `jdbc/PgConnection.java:838`: The comment in `close()` says a connection whose constructor threw is still in the finalizer queue, but nothing is registered on that path.
- **F20 minor** `docs/content/documentation/use.md:173`: The `logUnclosedConnections` documentation still says `finalize()` closes and reports leaked connections.
- **F21 minor** `util/StreamWrapper.java:144`: Member and class names still say "finalize".
- **F23 minor, medium confidence, question**, `util/LazyCleaner.java:6`: Does the distribution need the Apache 2.0 license text for the copied `LazyCleaner`, and which upstream revision was copied?
- **F24 minor** `util/StreamWrapper.java:28`: Making the public `StreamWrapper` `final` breaks subclasses, with no migration path stated.
- **F25 minor** `util/LazyCleaner.java:67`: `setKeepThreadAlive` has no caller in the driver.
- **F34 major, pre-existing** `util/StreamWrapper.java:64`: An `IOException` while spooling a large stream leaves the temporary file behind. The fix is to add `IOException` to the catch clause that deletes it.
- **F35 minor, pre-existing** `jdbc/PgConnection.java:1301`: `abort()` leaves the connection watched, so it is later logged as never closed.

**Nit**

- **F26 nit** `util/LazyCleaner.java:87`: `getWatchedCount()` and `isThreadRunning()` read fields without the lock.
- **F27 nit** `util/LazyCleaner.java:175`: Delete the commented-out `requireNonNull` labeled as a reachability fence.
- **F28 nit** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:110`: Test names state no outcome, and two tests each chain two behaviors.
- **F29 nit** `util/LazyCleaner.java:135`: No test covers a `ThreadFactory` that returns null.
- **F30 nit** `util/LazyCleaner.java:68`: No test checks what `setKeepThreadAlive` returns when nothing changes.

## Older than this change

These also fail at the base and do not affect the result, but both are serious.

- **F32 major, pre-existing** `jdbc/PgConnection.java:371`: If a caller keeps only a COPY or replication handle, the connection can be garbage collected and its session terminated while the handle is in use. Follow-up issue: not filed.
- **F33 major, pre-existing** `core/v3/SimpleParameterList.java:415`: A large stream parameter's temporary file is deleted after the first send. Executing again throws `NullPointerException` and leaves the connection unusable. Follow-up issue: not filed.

This is a local review, so there is no tracker to file follow-up issues in.

## Also seen, not reviewed as a finding

With `preferQueryMode=simple`, a run against a stub server sent `INSERT INTO t VALUES (?)` without the stream's data. I did not check this at the base or against PostgreSQL, so it is worth a separate look.

## Files

The full evidence, fixes and acceptance checks are in the ledger. The checkout is unchanged, and the temporary clone and worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.XbxSPHFM68/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.XbxSPHFM68/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/review.json`
