# Final review of `8495127..HEAD` (`PgConnection.isValid(int)`)

I loaded `test-authoring` (read through line 539 of 985) and `english-developer-style`. I did not load `javadoc-authoring`, because the change adds or edits no doc comment. The drift script ran. It reports one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`. There is no previous report, so there is no table of earlier findings.

The task statement is "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested". The diff touches one file and contains no test.

## Item 1: comments consistent with the code and with each other

Finding 1. `isValid` has no doc comment, and no comment was added or changed (`PgConnection.java:1373`).

- **Drift tag `code-changed, no-comment`:** no comment exists that could now be false. The `@Override` method inherits `java.sql.Connection#isValid`.
- **New expressions:** `timeout * 1000` (`:1385`) is an unexplained seconds-to-milliseconds conversion. The save, override and restore of the network timeout is also uncommented.
  - **Taste, no request:** a competent reader would not read it wrongly.
  - **Comment that does bear on the overflow:** the arithmetic is the substantive defect below (item 3). A one-line comment on why the network timeout is overridden would help, and it goes with that fix.
- **Narration and terms:** no added comment narrates the change. No terms are coined.
- **Name (taste):** `savedNetworkTimeOut` has a stray capital `O` against the accessor `getNetworkTimeout`.

## Item 2: claimed cases covered

Claims come from the PR description, the commit subject "Ensure isValid() will not last more than timeout seconds even if the underlying socket is broken (issue #1556)", and the other commit subjects. There are no test class comments.

| Claimed case | Test |
| --- | --- |
| `isValid(t)` returns within `t` seconds when the socket is broken or the server is unresponsive | **none** |
| Replication connection path (`IDENTIFY_SYSTEM`) is bounded too | **none** (`ReplicationConnectionTest` calls `isValid(3)` only on a healthy connection and after a failure) |
| The previous network timeout is restored afterwards | **none** (`NetworkTimeoutTest` does not call `isValid`) |

- **Finding 2 (substantive), `PgConnection.java:1373`:** the headline claim is untested. The PR says "never tested", and the diff carries no test. Request: an in-process or `IsValidTest`-level test where the backend stops answering, for example a server socket that accepts and never replies. It should assert that `isValid(1)` returns `false` in bounded time. The test must also fail on the base commit, where it hangs.
- **Commit messages that name tests:** `198701f "Add a try/catch to succeed tests"` and `11b1f3f "Fix check style"` name tests, but the combined diff contains none. Whatever those commits changed is not in this range, so the history and the diff disagree.
- **Claims the other way:** the only hunk is the claimed one. Nothing extra is bundled.

## Item 3: boundaries, partitions, and the negative control

- **Finding 3 (substantive), `PgConnection.java:1385`: `timeout * 1000` overflows.** `int` arithmetic overflows for `timeout > 2147483` (about 24.8 days).
  - **Effect:** `setNetworkTimeout` then receives a negative value and throws `INVALID_PARAMETER_VALUE`. The outer `catch (SQLException)` swallows it, so a healthy connection reports `false`.
  - **Base behavior:** `isValid(Integer.MAX_VALUE)` previously returned `true` on a healthy connection.
  - **Request:** clamp the value, for example with `Math.min`/`TimeUnit.SECONDS.toMillis` saturation to `Integer.MAX_VALUE`. Test `isValid(2147483)`, `isValid(2147484)` and `isValid(Integer.MAX_VALUE)` on a healthy connection.
- **Finding 4 (substantive), `PgConnection.java:1385`: a lower user limit is silently raised.** `setNetworkTimeout(null, timeout * 1000)` replaces the user's `socketTimeout`/network timeout, including a smaller one.
  - **Example:** a connection with a 5 s network timeout and `isValid(30)` now waits up to 30 s where it used to fail at 5 s.
  - **The limits on this work are:**
    - the query timeout set on the next line (`setQueryTimeout(timeout)`);
    - the user's network timeout;
    - the cancel and the socket timeout, which fire at the same instant.
  - **Request:** derive one from the other, for example `min` of the existing nonzero network timeout and `timeout * 1000`. Add a test that sets a network timeout below the `isValid` timeout and checks which one fires.
- **Finding 5 (substantive), `PgConnection.java:1385`: new `SecurityException`.** `setNetworkTimeout` calls `securityManager.checkPermission(SQL_PERMISSION_NETWORK_TIMEOUT)`. Under a `SecurityManager` without that permission, `isValid` now throws an unchecked `SecurityException`. The `catch` handles only `SQLException`, so the exception escapes, and `isValid` must return `false` or `true`. Request: do not go through the public permission-checked setter (use the `queryExecutor` call), or test and document the behavior.
- **Finding 6 (substantive), `PgConnection.java:1397`: the `finally` can replace the result.** `setNetworkTimeout(null, saved)` in `finally` can throw `SQLException`, for instance the "Unable to set network timeout." error on a broken socket. That is exactly the case the change targets.
  - **Effect on the success path:** a successful `return true` becomes `false`, because the exception is caught and logged.
  - **Effect on the exception path:** it replaces the original exception. The IN_FAILED_SQL_TRANSACTION branch (`:1402`) is also lost: that state returns `true`, and a failing restore turns it into `false`.
  - **Request:** restore best-effort so it does not alter the result, and test the restore failing.
- **Negative control:** none. There is no test of `isValid(0)`, which means no timeout. Existing tests use `isValid(0)`, `isValid(3)` and `isValid(4)` on healthy connections. They pass on both versions, so they are the control, but nothing exercises the failing partition. Also untested: the invalid partition `isValid(-1)` (it still throws, unchanged) and the closed connection.
- **Mechanism replaced:** the old code relied on `setQueryTimeout` alone, which never fires when the socket read blocks.
  - **Old code:** it waited without bound on an unresponsive socket.
  - **New code:** it fails after `timeout` seconds, plus up to one more `timeout` where `getNetworkTimeout`/`createStatement` happen. Those happen before the deadline is set, and `prepareStatement("")` on first use is also outside the new bound only in the replication branch's `createStatement`, which runs after the set.
  - **Printed output:** the same FINE log.
  - **Request:** a run on the broken-socket fault with its duration.

## Item 3a: level, placement, and the environment

**Finding 7 (substantive):** the behavior is observable with a local `ServerSocket` and no server. Nothing exists at any level, so the test belongs in `IsValidTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc4/IsValidTest.java`), which already holds the `isValid` tests and its fixture. It is not owed in a new class.

## Item 4: names by content, not by position

None. The change adds no names, comments or case ids that use ordinals or positions.

## Item 5: the failure report

None. The change adds no assertions. For the finding 2 test, require `assertFalse(con.isValid(1), "isValid(1) on a connection whose backend never answers")` and an elapsed-time assertion that prints the measured duration.

## Item 6: what the writer says it verified

None stated, and the PR says "never tested". There is neither a red run on the base commit nor a mutation verdict. This is a finding by default: the claim "will not last more than timeout seconds" is unverified.

## Item 7: siblings of the change

- **`isValid` callers:** `git grep -n isValid` shows no other main-code callers. The test callers use healthy connections: `ReplicationConnectionTest:44,65`, `AutoRollbackTestSuite:227,312,316`, `IsValidTest` (several).
- **Replication branch:** `replicationConnection` is covered by the same hunk.
- **Siblings of the save, override and restore pattern:** `PGStream.java:132–139` does the same with `getNetworkTimeout`/`setNetworkTimeout(1)` and restores in `finally`. It uses the stream-level setter, which has no `SecurityManager` check and no `checkClosed`. That is the form that avoids findings 5 and 6, and the change should follow it.
- **`checkConnectionQuery` reuse:** the cached statement keeps the last `setQueryTimeout`, which the code already resets on each call. No new defect.
- **`QueryExecutorBase`/`PGStream` timeouts elsewhere:** the other readers of the network timeout are the connection setup and `PGStream.hasMessagePending` (`:132`), which are outside this path. I did not read further.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the claimed "not longer than timeout seconds" on a broken socket, plus the replication path | Substantive | `PgConnection.java:1373` | 2 |
| `timeout * 1000` overflows for `timeout > 2147483`, so a healthy connection returns `false` | Substantive | `PgConnection.java:1385` | 3 |
| A smaller user network timeout is raised to `timeout * 1000` | Substantive | `PgConnection.java:1385` | 3 |
| Public setter adds a `SecurityException` path that `isValid` did not have | Substantive | `PgConnection.java:1385` | 3 |
| Restore in `finally` can turn `true` into `false` or replace the exception | Substantive | `PgConnection.java:1397` | 3 |
| No in-process test, and none placed in `IsValidTest` | Substantive | `IsValidTest.java` | 3a |
| No red run or mutation verdict stated | Substantive | change as a whole | 6 |
| `savedNetworkTimeOut` casing, and no comment on `timeout * 1000` | Taste | `PgConnection.java:1382` | 1 |

All checks the form asks for were done. The drift script parsed the file. I did not build the project or run any tests, as instructed. The time-to-fail analysis in item 3 is from reading the code, not from a run.
