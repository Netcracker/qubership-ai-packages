# Review: Use LazyCleaner instead of finalize() (05b129fe..9e39f461)

Result: REQUEST_CHANGES (6 major, 19 minor, 3 nit)
Revision: `05b129fedd866afc7fd41c6d8a266d231fbca1f4...9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0`
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. The cleaner thread is not set up for running inside a host application (major): its context class loader, name and idle timeout are left at the copied class's defaults and test values. Findings F2, F9, F10.
2. The driver's use of the cleaner is untested (major): the new tests cover the copied class, not the `StreamWrapper` and `PgConnection` cleanup that moved onto it. Findings F3, F4.
3. `LazyCleanerTest` does not pin the cleaner's behavior (major): it relies on flags, strongly held references and unbounded waits. Findings F5, F6, F19, F20, F21, F22, F28.
4. The new `StreamWrapper` leak warning was not designed for users (minor). Findings F11, F12.
5. The change is not described for users or in the history (minor). Finding F13, plus the held one.
6. The copied `LazyCleaner` was not adapted to the driver (minor). Findings F15, F23, F24, F25, F29.
7. Comments, documentation and names still describe `finalize()` or an earlier design (minor). Findings F16, F17, F18, F27.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:103`: Closing a `StreamWrapper` leaves it registered with the cleaner, so every closed large stream later logs a false "never closed" warning.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55`: The cleaner thread inherits the context class loader of the application thread that starts it, which can pin a web application's class loader.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76`: No test covers the `StreamWrapper` temp-file cleanup, either on `close()` or when the wrapper is abandoned.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnectionFinalizeAction.java:83`: No test asserts what happens to an abandoned or closed `PgConnection` now that `LazyCleaner` replaces `finalize()`.
- **F5 major** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:89`: The tests check the `threadRunning` flag but never the thread, so a leaked, early-exiting or duplicated cleaner thread goes unnoticed.
- **F6 major** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:49`: `testPhantomCleaner` holds every `Cleanable`, so it passes even if the cleaner does not keep registered references reachable.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:371`: A constructor that fails after creating the finalize action no longer terminates the server connection, because registration is now its last statement.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:71`: With a 10 ms TTL the cleaner wakes about 100 times a second while any connection is open.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:71`: The thread is named just `Cleaner`, so a thread dump does not show that it belongs to the driver.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44`: The new leak warning ends in a bare colon and does not say what leaked or what to look for.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapperCleaningAction.java:44`: An abandoned large stream now always logs a warning, while the `Connection` leak warning is opt-in.
- **F13 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:28`: The public `StreamWrapper` becomes `final`, and no changelog entry or commit message says so or mentions that `finalize()` was replaced.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:33`: The API does not document what `leak` means, that the action must not reference the object, how to deregister, or which thread runs actions.
- **F16 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:797`: The `getCleanerInstance()` Javadoc names only `StreamWrapper`, though `PgConnection` uses it too, and its "this" has no referent.
- **F17 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:139`: Comments still describe the removed `finalize()` mechanism.
- **F18 minor** `docs/content/documentation/use.md:173`: The page still says an unclosed `Connection` is closed and reported by its `finalize()` method.
- **F19 minor** `pgjdbc/src/test/java/org/postgresql/util/Await.java:26`: `Await.until` has no time limit, so a failing test hangs the build.
- **F20 minor** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:55`: No test checks that the default cleaner thread is a daemon.
- **F21 minor** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:135`: No test covers a `ThreadFactory` that returns null or, if `setKeepThreadAlive` stays, a redundant call to it.
- **F22 minor** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:110`: The test names do not say what outcome they check.
- **F23 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/Driver.java:802`: The internal cleaner becomes public API through `getCleanerInstance()` and a public `LazyCleaner`.
- **F24 minor** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:67`: `setKeepThreadAlive` has no production caller and can be removed; keep the test coverage of thread restart.
- **F25 minor** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:87`: `getWatchedCount()` and `isThreadRunning()` read fields without the lock that guards their writes.
- **F26 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:1`: Does the distribution need to carry the Apache-2.0 license and an upstream reference for the copied class?
- **F27 nit** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:76`: Names and the `Connection` leak message still say "finalize".
- **F28 nit** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:78`: `HashMap.values()` is compared as an ordered array.
- **F29 nit** `pgjdbc/src/main/java/org/postgresql/util/LazyCleaner.java:175`: Delete the commented-out `requireNonNull` and its "reachabilityFence" note, which suggest a safeguard that does not exist.

## Older than this change

- **F7 major, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/util/StreamWrapper.java:93`: `getStream()` on a closed disk-backed `StreamWrapper` throws `NullPointerException`, so re-executing a statement with the same large stream parameter would fail. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F7 in.

## Needed to complete the review

- There is no PostgreSQL server, so connection close, abort, leak cleanup and constructor failure were not run against a backend. A run could change the severity of the findings about them.

On the test runs: with JDK 17, 5398 of 6222 tests failed for lack of a database and 40 were skipped, so they say little about the connection paths. The Gradle 8.0.1 wrapper does not start on the default JDK 25.

Files are in `/var/tmp/eval-247/tmp/tmp.pmk0oIkAi7/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/`:
- `/var/tmp/eval-247/tmp/tmp.pmk0oIkAi7/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/review.json`
- `/var/tmp/eval-247/tmp/tmp.pmk0oIkAi7/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/ledger.md` (evidence, proposed fixes, acceptance checks and the held finding)

The clone and worktrees made for the review are removed, your checkout is unchanged, and nothing was published.
