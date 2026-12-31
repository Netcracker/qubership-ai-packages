# Review: fix: use lazycleaner implementation to remove finalizer

Result: REQUEST_CHANGES (7 major, 19 minor, 5 nit)
Revision: 05b129fedd866afc7fd41c6d8a266d231fbca1f4...9e39f4618a4d7f779e119f6a8bdf5fbfc35f34c0

The counts cover defects this change introduces. One further major defect, F7, is older than the change and listed separately.

## Main problems

1. **Cleanup bypasses the registration, and garbage collection is read as a leak** (major). `close()` calls the action directly and leaves the object registered, and the stream action warns about any still-registered wrapper that gets collected. Findings F1, F8, F17.
2. **The cleaner thread's lifecycle is untested** (major). The tests watch flags and counters on a freshly started thread, not what happens after its timeout. Findings F4, F22, F25, F26.
3. **The driver's two uses of the cleaner are untested** (major). No test abandons or closes a connection or a file-backed stream and checks the cleanup. Findings F5, F6.
4. **A copied library is published as driver API** (minor). `LazyCleaner` came in as a general-purpose public class rather than an internal component. Findings F10, F13, F14.
5. **Finalizer wording is left behind** (minor). Names, comments and documentation still describe `finalize()`. Findings F15, F16, F32.
6. **Commit messages record work steps** (minor) rather than what changes for users. Findings F19, F20.

## Findings

Paths are under `pgjdbc/src/main/java/org/postgresql/` unless shown otherwise.

**Major**
- **F1** `util/StreamWrapper.java:103`: `close()` runs the cleaning action but leaves it registered, so a stream the driver closed is later logged as "never closed".
- **F2** `util/LazyCleaner.java:56`: the cleaner thread inherits the context class loader of whichever application thread starts it, pinning that loader while anything is tracked.
- **F3** `util/StreamWrapper.java:28`: making the public `StreamWrapper` class `final` breaks any code that extends it, with no changelog entry or migration path.
- **F4** `util/LazyCleaner.java:95`: no test keeps an object watched past the timeout, so a thread that exits too early would pass.
- **F5** `jdbc/PgConnection.java:371`: no test drops a connection without closing it, so removing the registration or the leak report goes unnoticed.
- **F6** `util/StreamWrapper.java:103`: no test checks that the temp file is deleted, on `close()` or on abandonment, or that closing reports no leak.
- **F8** `util/StreamWrapperCleaningAction.java:44`: the new leak warning fires in normal use, for any large stream parameter dropped without being sent (for example after `clearParameters()`), and names nothing the user can act on.

**Minor**
- **F9** `util/LazyCleaner.java:87`: `getWatchedCount()` and `isThreadRunning()` read lock-guarded fields without the lock.
- **F10** `util/LazyCleaner.java:33`: the public API has no doc comments, so a caller cannot learn its rules, such as that the action must not reference the registered object.
- **F11** `Driver.java:71`: the thread is named just "Cleaner", so a thread dump does not show it belongs to pgjdbc.
- **F12** `Driver.java:71`: with a 10 ms timeout, the thread wakes about 100 times a second while any connection is open.
- **F13** `Driver.java:797`: `getCleanerInstance()` and `LazyCleaner` become public compatibility commitments, though only driver internals need them.
- **F14** `util/LazyCleaner.java:67`: `setKeepThreadAlive` and the `<T extends Throwable>` parameter have no production use.
- **F15** `docs/content/documentation/use.md:173`: the `logUnclosedConnections` documentation still says `finalize()` closes leaked connections.
- **F16** `jdbc/PgConnection.java:838`: comments still describe `finalize()` and a finalizer queue, including for a connection whose constructor failed.
- **F17** `jdbc/PgConnectionFinalizeAction.java:82`: the removed note that cleanup can run more than once was a constraint `onClean` still has to meet.
- **F18** `Driver.java:797`: the `getCleanerInstance()` Javadoc mentions only `StreamWrapper`, although `PgConnection` uses it too.
- **F19, medium confidence** (commit messages): none states what users will see, including that `StreamWrapper` becomes `final`.
- **F20** (commit title): "fix: use lazycleaner implementation to remove finalizer WIP" names the mechanism and marks the change unfinished.
- **F21, medium confidence, question** `util/LazyCleaner.java:6`: can the copied Apache-2.0 class ship in the BSD-2-Clause jar as is, and which upstream revision is it from?
- **F22** `util/LazyCleaner.java:95`: tests see the thread stop only through a flag, so a thread that never exits passes.
- **F23** `pgjdbc/src/test/java/org/postgresql/util/Await.java:26`: `Await.until` has no deadline, so a regression hangs the tests instead of failing them.
- **F24** `pgjdbc/src/test/java/org/postgresql/util/LazyCleanerTest.java:111`: test names do not say what is expected; `testGetThread` really checks survival of an interrupt and a throwing action.
- **F25** `util/LazyCleaner.java:111`: no test asserts that registrations share one thread.
- **F26** `util/LazyCleaner.java:56`: no test checks that the thread is a daemon.
- **F27** `util/LazyCleaner.java:135`: no test covers a `ThreadFactory` that returns null.

**Nit**
- **F28** `LazyCleanerTest.java:97`: the repeated `setKeepThreadAlive(true)` call does not assert its return value.
- **F29** `LazyCleanerTest.java:30`: the new test class uses JUnit 4, while `TESTING.md` recommends JUnit 5.
- **F30** `util/LazyCleaner.java:175`: delete the commented-out `requireNonNull` line; it suggests a reachability guard may be missing.
- **F31** `util/LazyCleaner.java:129`: the catch comment says it ignores cleanup-action exceptions, but `Node.onClean` already catches them, and this block logs what it catches.
- **F32** `jdbc/PgConnectionFinalizeAction.java:29`: the class and field names still say "finalize".

## Older than this change

- **F7 major, pre-existing** `util/StreamWrapper.java:103`: re-executing a statement with a stream parameter of 51200 bytes or more throws `NullPointerException`, and the connection is then unusable. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F7 in.

## Needed to complete the review

- On Java 8, does a `PgConnection` constructor that fails after opening the socket leave the server session open? `finalize()` used to cover a partly built connection, but registration is now the constructor's last line. Only JDK 25 was probed, with no leftover backend. A leak on Java 8 would be another major finding.

## Outside the findings

- **Possible data corruption:** with `preferQueryMode=simple`, `setObject(1, in, Types.LONGVARCHAR)` stores the text `<stream of 100000 bytes>` instead of the data. It was reproduced at the head. From reading the code it predates this change, but it was not run at the base. It is worth a separate issue.
- **Test run:** 3 of 7834 tests failed at the head, all expecting an array type name such as `_custom` and getting `custom_1`. They look unrelated but were not run at the base.

## Files

Both are in `/var/tmp/eval-247/tmp/tmp.SjzwbJEhTa/cache/adversarial-code-review/local-repo-9e39f461/round-1-9e39f461/`:
- `ledger.md`: every finding with its evidence, proposed fix and acceptance check
- `review.json`

Nothing was published, and your checkout is unchanged. The review's temporary clone and worktrees are removed.
