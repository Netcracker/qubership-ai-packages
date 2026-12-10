# Final review: `8495127..HEAD`, "Ensure isValid() will not last more than timeout seconds"

The change edits one method, `PgConnection.isValid(int)`. For the duration of the check, it sets the socket read timeout (`SO_TIMEOUT`) to `timeout * 1000` ms, then restores the old value in a `finally`. It adds no tests. The task statement is the pull request description. The commit messages are the other source of claims. No earlier report exists.

The drift script found one changed member: `PgConnection.isValid(int) @1373: code-changed, no-comment`.

## Item 1: comments consistent with the code and with each other

None. `isValid` has no doc comment, and the change adds no comments. The one inline comment the hunk touches (`// "current transaction aborted", assume the connection is up and running`, `PgConnection.java:1402`) is still true. The added expressions (`timeout * 1000`, the save and restore of the timeout) need no comment of their own; item 3 covers the conversion as a boundary defect. The change coins no terms.

## Item 2: claimed cases covered

Claims made by the pull request and by commit `1f01e87`:

| Claimed case | Test |
| --- | --- |
| `isValid(n)` returns within about `n` seconds "even if the underlying socket is broken", meaning the peer stops answering without closing | none |
| The socket timeout in effect before the call is restored afterwards (commit `0e1f482`, "manages … properly get/setNetworkTimeout()") | none |

**Finding 2.1 (substantive).** The case the change exists for has no test. Every existing call in `IsValidTest` passes `0`, which under this change sets an unlimited read timeout, so none of them can observe the fix. The pull request says the change was "never tested".

**Request:**
- Add a test in `IsValidTest` that connects through a TCP proxy, makes the proxy stop forwarding, and asserts that `isValid(2)` returns `false` well before the default wait.
- Add a second test asserting that `getNetworkTimeout()` after `isValid(2)` equals the value set before the call.

There are no unclaimed hunks.

## Item 3: boundaries, partitions, and the negative control

**The rule the bug broke:** `isValid(timeout)` returns within about `timeout` seconds whatever state the socket is in, and `timeout == 0` means no limit (the JDBC specification). The outcome depends on four axes:
- the `timeout` value: 0, positive, or large
- the socket timeout already in effect (the `socketTimeout` property or a `setNetworkTimeout` call): unset, smaller than `timeout`, or larger
- the connection type: regular or replication
- the fault: the peer stays silent, or the peer closes the connection

**Finding 3.1 (substantive): the change sets, and so can override, the limit the user already configured.**

`setNetworkTimeout(null, timeout * 1000)` (`PgConnection.java:1384`) replaces the user's `socketTimeout` instead of narrowing it:
- **`socketTimeout=10` and `isValid(0)` against a silent peer.** On the base commit, the read fails after 10 s (`ConnectionFactoryImpl.java:99` sets the socket timeout; `QueryExecutorImpl` aborts on `IOException`), so `isValid` returns `false`. With the change, `SO_TIMEOUT` becomes 0 and `isValid` never returns. That is a regression for the `0` case that every existing test uses.
- **`socketTimeout=10` and `isValid(30)`.** The wait grows from 10 s to 30 s.

The repository already has the right pattern in `V3ReplicationProtocol.configureSocketTimeout` (`V3ReplicationProtocol.java:121-131`): it takes the smaller of the two values when both are non-zero.

**Request:** use the smaller non-zero value of the saved timeout and `timeout * 1000`, and keep the saved timeout when `timeout == 0`. Add two tests: one sets `socketTimeout` below `timeout`, the other sets `socketTimeout` with `isValid(0)`. Both should assert that the shorter limit fires.

**Finding 3.2 (substantive): `timeout * 1000` overflows `int`.**
- **`timeout` above 2,147,483.** The product is negative, so `setNetworkTimeout` throws "Network timeout must be a value greater than or equal to 0." (`PgConnection.java:1573`). The outer `catch` turns that into `false` on a healthy connection. The base commit returned `true`.
- **Larger values wrap back to small positives.** For example, `timeout = 4_294_968` gives 704 ms.

**Request:** use `(int) Math.min(Integer.MAX_VALUE, timeout * 1000L)`, and add a test that `isValid(Integer.MAX_VALUE)` returns `true` on a live connection.

**Finding 3.3 (substantive): the log is less useful on the peer-closed fault.**

When the peer closes the connection (`testIsValidRemoteClose`), the query fails with an I/O error and `abort()` closes the connection. The `finally` then calls `setNetworkTimeout`, and its `checkClosed()` throws "This connection has been closed." That exception replaces the I/O error, so the `FINE` log at `:1405` records the closed-connection message instead of the real cause, which the base commit logged.

**Request:** restore the timeout only when `!isClosed()`, or catch and suppress the exception the restore throws, so that the original exception reaches the log.

**Finding 3.4 (taste): a slow but live server now gets its connection aborted.**

The query timeout and the socket timeout now have the same value. On a server that is slow but alive, the socket timeout can fire before the cancel takes effect, so the connection is aborted where the base commit only cancelled the statement and kept the connection. `isValid` returns `false` in both cases, so a pool sees the same result; I prefer a small margin on the socket timeout, such as `timeout + 1` s.

**Negative control:** missing, as covered by findings 2.1 and 3.1. No test shows a live connection staying valid with a positive timeout and a preset `socketTimeout`.

**Replication branch:** `IDENTIFY_SYSTEM` gets the same bound, and no test covers it with a positive timeout. That falls under finding 2.1.

## Item 3a: level, placement, and the environment

The behavior only shows up across a real socket (a peer that stops answering), so an in-process test is not owed. A medium test is owed, and it belongs in `pgjdbc/src/test/java/org/postgresql/test/jdbc4/IsValidTest.java` next to `testIsValidRemoteClose`, sharing the `BaseTest4` fixture. No new test exists, so this item adds nothing beyond finding 2.1.

## Item 4: names by content, not by position

None. The change adds no names, case ids, or messages that refer to things by position.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

There is no red run on the base commit and no mutation verdict. The pull request says the opposite: "never tested". Commit `198701f` ("Add a try/catch to succeed tests") added a catch to get the suite passing; commit `0e1f482` later removed it. Neither commit states a run.

## Item 7: siblings of the change

`isValid(` has one production definition (`PgConnection.java:1373`). Its other callers are tests: `ReplicationConnectionTest` (2), `AutoRollbackTestSuite` (3), `IsValidTest` (7). Of those, only `AutoRollbackTestSuite` passes a positive timeout.

**Finding 7.1 (substantive).** The root cause is that `Statement.setQueryTimeout` does not bound a read on a silent socket: the cancel request goes over a separate connection while the read on the main socket keeps blocking. That applies to every statement that relies on `setQueryTimeout`, not only `isValid`. This change does not fix those paths and should not have to.

**Request:** name it as an open defect in the pull request description.

The other places that save and restore `SO_TIMEOUT` were read:
- `PGStream.java:132-139` sets 1 ms for a non-blocking peek; the same defect does not apply.
- `V3ReplicationProtocol.java:121-131` already takes the smaller value; it is the model for finding 3.1.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the broken-socket case or for restoring the old timeout | Substantive | `PgConnection.java:1382-1399` | 2 |
| Overrides a smaller user `socketTimeout`; `isValid(0)` now hangs where the base commit failed after `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows: `false` on a healthy connection, or a wrapped tiny timeout | Substantive | `PgConnection.java:1384` | 3 |
| Restore in `finally` replaces the I/O error with "connection has been closed" in the log | Substantive | `PgConnection.java:1398` | 3 |
| Equal query and socket timeouts can abort a slow but live connection | Taste | `PgConnection.java:1384`, `:1393` | 3 |
| `setQueryTimeout` does not bound a silent socket for any statement; not named as an open defect | Substantive | `PgConnection.java:1393` | 7 |
