# Final review of `8495127..HEAD`: `PgConnection.isValid(int)`

Scope: the change touches one file, `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`, and adds no tests, no docs, and no doc comment. I loaded `final-review`, plus `test-authoring` §4 for the bug-fix rule and the wording rules. I did not run the build or the tests.

The task statement is the PR description: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested." I could not read issue #1556. The commit subjects add that it holds "even if the underlying socket is broken".

The drift script reports one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`.

## Item 1: comments consistent with the code and with each other

**Finding 1 (substantive), `PgConnection.java:1373`.** `isValid` has no doc comment. The change adds behavior a caller needs to know about:
- During the check it temporarily replaces the connection's socket timeout.
- It restores the old value afterwards.
- A `timeout` of 0 (no limit under the JDBC contract) now also changes the socket timeout, which is the first finding under Item 3.

The request is a doc comment whose first sentence states the result (true when the server answers within `timeout` seconds), plus the socket-timeout side effect.

**Finding 2 (substantive), `PgConnection.java:1384`.** `timeout * 1000` is an unexplained `int` multiplication, and a reader would find it arbitrary. The comment must answer two questions: why seconds are converted to milliseconds here, and what happens above `Integer.MAX_VALUE / 1000` (2,147,483 s).
- The overflow gives a negative value.
- `setNetworkTimeout` then throws "Network timeout must be a value greater than or equal to 0."
- The outer `catch` turns that into `false`, so a live connection is reported as invalid.

The request is a clamp to `Integer.MAX_VALUE` or `Math.multiplyExact`, with a comment on the choice.

- Comments that narrate the change: none.
- Added inline comments restating a callee: none, because none were added.
- Terms the change introduces: none. The only new identifier is `savedNetworkTimeOut`. Its capital `O` is inconsistent with `getNetworkTimeout`, which is taste and not reported.

## Item 2: claimed cases covered

Claimed cases:
- C1: `isValid(timeout)` returns within `timeout` seconds when the socket is broken or silent.
- C2: the same for the replication branch (`IDENTIFY_SYSTEM`), which the change also wraps.
- C3: the previous network timeout is restored afterwards.

| Case | Test |
| --- | --- |
| C1 | none |
| C2 | none |
| C3 | none |

The existing tests are `IsValidTest` (only `isValid(0)`), `ReplicationConnectionTest` (`isValid(3)` on a healthy and a failed connection), and `AutoRollbackTestSuite` (`isValid(4)`). None can fail on the old code for the claimed defect, and none observe the socket timeout.

**Finding 3 (substantive), no file.** All three claimed cases have no test. The PR says "never tested". The test that would fail on the base commit makes the server stop answering (or uses a socket that accepts and never replies), then asserts that `isValid(1)` returns `false` in about 1 s, and that `getNetworkTimeout()` afterwards equals the value from before the call. `IsValidTest` is the place for it.

Claims read the other way: the diff has no hunk beyond the claimed one. Commit `0e1f482` ("Manages simply and properly get/setNetworkTimeout()") is part of the same claimed change.

## Item 3: boundaries, partitions, and the negative control

Rule the bug broke: `isValid(t)` returns within about `t` seconds, and leaves the connection's state unchanged. The axes are:
- `t` (0, 1, a large value, negative).
- The user's existing `socketTimeout` (0, smaller than `t`, larger than `t`).
- Healthy versus silent server.
- Plain versus replication connection.
- Restoring the old timeout when the check succeeds and when it fails.

**Finding 4 (substantive), `PgConnection.java:1384`: `timeout == 0` disables the user's socket timeout.**
- The JDBC contract says 0 means no limit.
- `setNetworkTimeout(null, 0)` sets the socket timeout to infinite. A user who configured `socketTimeout=30` now gets a `isValid(0)` that can block forever on a dead socket, where the base commit stopped it after 30 s.
- This is worse than the base for the most common call, `isValid(0)`, which `IsValidTest` uses throughout.
- The request is to touch the socket timeout only when `timeout > 0`, and to add a test with `socketTimeout` set and `isValid(0)`.

**Finding 5 (substantive), `PgConnection.java:1384`: overflow.** This repeats the overflow from Item 1. The request here is a test with `isValid(Integer.MAX_VALUE)` that expects `true` on a healthy connection. Today it returns `false`.

**Finding 6 (substantive), `PgConnection.java:1397-1399`: the `finally` can change the result.**
- If `setNetworkTimeout` throws in the `finally` (the connection was closed or the socket failed), that exception replaces both `return true` and the original exception.
- The outer `catch` then returns `false` for a connection that answered, or hides the `IN_FAILED_SQL_TRANSACTION` branch's `return true`. The `finally` runs before the outer `catch` evaluates the SQLState, so the SQLState it sees may be the restore failure's.
- The request is to restore in a way that cannot mask the result (catch and log the restore failure), with a test of an aborted transaction followed by `isValid`. `AutoRollbackTestSuite` covers the aborted-transaction case only without a network failure.

**Finding 7 (substantive), `PgConnection.java:1384`: `SecurityManager` check.** The public `setNetworkTimeout` calls `checkPermission(SQLPermission("setNetworkTimeout"))`. A caller under a `SecurityManager` without that permission now gets a `SecurityException` from `isValid`. That is an unchecked exception, so the `catch (SQLException)` does not see it. Previously `isValid` needed no such permission. The request is to call `queryExecutor.setNetworkTimeout` directly, as `PGStream.hasMessagePending` does at `PGStream.java:132-139`. That also skips the redundant `checkClosed`.

**Finding 8 (substantive), `PgConnection.java:1384`: concurrency.** The socket timeout is shared with other threads using the connection, and the swap happens outside the query lock.
- A thread running a long query during `isValid(1)` gets its read timeout cut to 1 s.
- The restore can then overwrite a value another thread set in between.
- The request is to state the single-thread assumption in the doc comment, or to do the swap under the same lock the executor uses.
- The failure scenario cannot be shown without a test, so the case with two threads is untested too.

**Finding 9 (substantive), no file: the bound is not total.** The socket timeout is per read. A server sending one byte every `timeout - 1` seconds extends the call past `timeout`. The base commit's `setQueryTimeout(timeout)` is the only total bound, and it relies on a timer thread. The PR claims "will not last more than timeout seconds", so this needs a sentence accepting it, or a deadline.

**Negative control:** missing. There is no test where a healthy connection stays `true`, with the old network timeout unchanged afterwards. No test exercises `timeout < 0` (it throws `PSQLException`); that branch is pre-existing and untouched.

## Item 3a: level, placement, and the environment

**Finding 10 (substantive), no file.** The behavior needs a peer that stops answering, so a server-backed test is acceptable (the behavior exists only across the boundary). It must be in `IsValidTest` with its fixture. The test needs a way to make the server unresponsive, for example `pg_terminate_backend` is not enough because it closes the socket. A `ServerSocket` that accepts and stays silent would be a reproducible in-process alternative. That test does not exist yet. The CI job running it could not be checked.

## Item 4: names by content, not by position

None. The change has no test names, comments, or messages. The identifier `savedNetworkTimeOut` names its content.

## Item 5: the failure report

None. The change adds no assertions. The tests requested above should compare the elapsed time and `getNetworkTimeout()` with `assertEquals` or a bounded `assertTrue` with a message that prints the elapsed time.

## Item 6: what the writer says it verified

The PR description says "never tested". There is no red run on the base commit and no mutation verdict. **Finding 11 (substantive):** the evidence is absent. The request is a test that is red on `8495127` and green on `HEAD`.

## Item 7: siblings of the change

- **`isValid` callers in `pgjdbc/src/main`:** none besides the tests. The tests call `isValid(0)`, `isValid(3)`, and `isValid(4)`. The `isValid(0)` calls are affected by Finding 4.
- **`setNetworkTimeout`/`getNetworkTimeout`:** the same swap-and-restore pattern exists in `PGStream.java:132-139` (`hasMessagePending`), which uses `try/finally` and goes through the stream, not the public method. That site does not apply the same defect, but it is the form to copy.
- **Other paths with the same symptom (hang on a broken socket):**
  - `Connection.createStatement`/`prepareStatement("")`: the first-use `prepareStatement("")` at line 1391 runs with the new socket timeout in effect, so it is bounded.
  - `PgConnection.isValid` for a replication connection: wrapped, as the change does.
  - `getNetworkTimeout()` at line 1382 is read before the new timeout is set, and is a local socket call.
- **Docs:** `docs/documentation/head/connect.md:289` describes `socketTimeout` and says nothing about `isValid` temporarily changing it. This follows Finding 1 and is not a separate finding.
- **Replication branch:** `Statement` is not closed if `execute` throws. This is a pre-existing leak and the change does not touch it.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No doc comment on `isValid`, which now swaps the socket timeout | Substantive | `PgConnection.java:1373` | 1 |
| `timeout * 1000` overflows above 2,147,483 s; live connection reported invalid | Substantive | `PgConnection.java:1384` | 1 |
| Claimed cases (broken socket, replication, restore) have no test | Substantive | none | 2 |
| `isValid(0)` sets an infinite socket timeout, overriding the user's `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| Overflow case needs a test (`isValid(Integer.MAX_VALUE)`) | Substantive | `PgConnection.java:1384` | 3 |
| `finally` restore can mask the result or the original exception | Substantive | `PgConnection.java:1397` | 3 |
| Public `setNetworkTimeout` adds a `SecurityManager` permission requirement to `isValid` | Substantive | `PgConnection.java:1384` | 3 |
| Socket timeout swap races with other threads on the connection | Substantive | `PgConnection.java:1384` | 3 |
| Per-read socket timeout does not bound total time | Substantive | none | 3 |
| No negative control; the silent-server test is missing | Substantive | none | 3 |
| No test in `IsValidTest` with its fixture for the new behavior | Substantive | none | 3a |
| No red-on-base evidence ("never tested") | Substantive | none | 6 |

The drift script parsed this Java change without a problem. I could not read issue #1556, so Item 2 rests on the PR description and the commit subjects.
