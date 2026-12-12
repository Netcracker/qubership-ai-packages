# Final review: `8495127..HEAD`, "Ensure isValid() will not last more than timeout seconds"

The change makes `PgConnection.isValid(int)` save the socket timeout, set it to `timeout * 1000`, run the check query, and restore the saved value in `finally`. There is no previous report for this change, so the §4 table over earlier findings is omitted.

The claims come from three places: the PR description, which says the fix was "never tested"; the commit `1f01e87`, "…even if the underlying socket is broken (issue #1556)"; and the commit `0e1f482`, "Manages simply and properly get/setNetworkTimeout()". The change adds no test. The drift script reported one member, `PgConnection.isValid(int) @1373: code-changed, no-comment`. The change adds no comments, so I did not load `english-developer-style`, and no doc-comment skill applies. I did load `test-authoring` §4.

## Item 1: comments consistent with the code and with each other
None. `isValid` is an `@Override` with no doc comment of its own. The only inline comment in the changed block ("current transaction aborted", `PgConnection.java:1402`) is unchanged and still true. The `null` executor is consistent with `setNetworkTimeout(Executor executor /*not used*/, …)` at `:1570`. The uncommented `timeout * 1000` is reported as a defect under item 3, not as a missing comment. The change coins no terms.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| `isValid(n)` returns `false` within about `n` seconds when the peer stops responding (broken socket) | **none** |
| The replication-connection branch (`IDENTIFY_SYSTEM`) is also bounded | **none** |
| The network timeout is restored after `isValid` (`0e1f482`) | **none** |
| `isValid` still returns `true` on a healthy connection and `false` on a closed one | `IsValidTest.testIsValid`, `testIsValidRemoteClose` (existing) |

**Finding (substantive), `PgConnection.java:1382-1399`:** none of the three claimed behaviors has a test, and the PR says the change was never run. Requested tests, in `IsValidTest`:
- `isValid(1)` through a forwarding proxy that stops relaying bytes returns `false` within a bound such as 1 s plus a margin. A proxy that freezes is enough; `SocksProxyTest` shows how the suite already puts a proxy in front of the server.
- `getNetworkTimeout()` returns the same value before and after `isValid(2)` on a connection opened with `socketTimeout=5`.
- The same stalled-peer case on a replication connection.

In the other direction, every hunk serves the claimed change. The merge commit adds nothing to the diff.

## Item 3: boundaries, partitions, and the negative control
The rule the bug broke is the JDBC contract for `Connection.isValid(timeout)`: return `false` if validation does not finish within `timeout` seconds, and apply no timeout when `timeout` is 0. The outcome depends on four inputs: `timeout` (0, ordinary values, large values), the `socketTimeout` already set on the connection, the connection kind (normal or replication), and the peer state (healthy, slow, stalled). Four findings follow.

1. **Finding (substantive): `isValid(0)` drops the configured `socketTimeout`, `PgConnection.java:1384`.** `setNetworkTimeout(null, 0)` sets `SO_TIMEOUT` to 0, which means wait forever. On the base commit, a connection opened with `socketTimeout=10` failed `isValid(0)` after 10 s on a dead peer. After the change it hangs forever. That is the issue's symptom, now in the case pools use most. Request: change the socket timeout only when `timeout > 0`, and use the smaller of `timeout * 1000` and the saved timeout when the saved one is non-zero. Add a test for `isValid(0)` with `socketTimeout` set and a stalled peer.

2. **Finding (substantive): `timeout * 1000` overflows, `PgConnection.java:1384`.** For `timeout > 2147483` the product is negative. `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE`, the `catch (SQLException)` at `:1400` swallows it, and `isValid` returns `false` on a healthy connection. Request: clamp the value (for example `(int) Math.min(timeout * 1000L, Integer.MAX_VALUE)`), and add a boundary test with `isValid(Integer.MAX_VALUE)` on a healthy connection, which must return `true`.

3. **Finding (substantive): two limits on the same work at the same value, `PgConnection.java:1384`, `:1393`.** The limits on this work are:
   - `setQueryTimeout(timeout)`, which sends a cancel at `timeout`;
   - the new `SO_TIMEOUT`, also at `timeout`;
   - the connection's `socketTimeout` property (`ConnectionFactoryImpl.java:99`), which the change silently raises or lowers for the duration of the call;
   - `cancelSignalTimeout`, which applies only to the cancel connection.

   With both the cancel and `SO_TIMEOUT` at the same value, which one fires first on a slow but healthy server is a race. Before the change, the cancel fired, the server answered with error 57014, `isValid` returned `false`, and the connection stayed open. Now the socket read may time out first, and `QueryExecutorImpl` then calls `abort()` (`:588-591`), which closes the connection. Request: derive one limit from the other, for example the socket timeout as `timeout` plus a margin so the cancel fires first. Alternatively, state in the change that a timed-out `isValid` closes the connection. Either way, add a test on a slow peer such as `pg_sleep` in a lock wait.

4. **Finding (substantive): the replaced mechanism reports less on failure, `PgConnection.java:1397-1399`.** When the read times out, `abort()` closes the connection. The `finally` then calls `setNetworkTimeout`, which runs `checkClosed()` and throws "This connection has been closed". That exception replaces the `SocketTimeoutException`, so the `FINE` log at `:1405` no longer records the cause. Request: restore the timeout only while the connection is open, or catch and suppress the exception from the `finally`, so the original exception is the one logged.

The rule also has a security axis. `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1577-1580`). Under a `SecurityManager` without that permission, `isValid` now throws a `SecurityException`, which the `catch (SQLException)` does not catch. On the base commit `isValid` needed no permission. **Finding (substantive), `PgConnection.java:1382-1384`:** call `queryExecutor.get/setNetworkTimeout` directly, as `getNetworkTimeout()` does internally, rather than the public methods that perform the permission check.

Negative control: the healthy-connection tests in `IsValidTest` cover only `timeout = 0`. A healthy connection with `timeout > 0` is never tested. Include it with the tests requested under Item 2.

## Item 3a: level, placement, and the environment
The behavior needs a TCP peer that stops responding, so a test without a server is not required. The requested tests belong in `pgjdbc/src/test/java/org/postgresql/test/jdbc4/IsValidTest.java`, which extends `BaseTest4`, and none exists yet (see Item 2). They need no optional service beyond the PostgreSQL server that CI already provides. The replication case can follow the `assume…` guards in `ReplicationConnectionTest`.

## Item 4: names by content, not by position
None. The change adds no names, case ids, or messages that refer to anything by position.

## Item 5: the failure report
None. The change adds no assertions.

## Item 6: what the writer says it verified
There is no evidence that any test can fail. The PR says "never tested", and no red run on the base commit or mutation result is reported. The commit `198701f`, "Add a try/catch to succeed tests", suggests the existing suite failed at one point, but its output is not in the change. (The try/catch it added has since been replaced by the structure in `0e1f482`.)

## Item 7: siblings of the change
The helpers the change relies on are `get/setNetworkTimeout` and `setQueryTimeout`. `git grep` finds four other places that save, set, and restore `SO_TIMEOUT`: `PGStream.java:132-139`, `QueryExecutorImpl.java:716/773`, `V3ReplicationProtocol.java:122-131`, and the cancel stream at `QueryExecutorBase.java:174`. Each restores its own timeout and none calls `isValid`, so the defect does not apply to them.

The issue's symptom does appear on another path. Any `Statement` with `setQueryTimeout(n)` on a dead peer also hangs: the cancel goes over a separate connection, so it cannot unblock the read on the original socket. **Finding (substantive):** that path is neither fixed nor named. Request: name it as an open defect in the PR description, or fix it in the same change.

## Index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the stalled peer, the replication path, or the timeout restore; the PR says it was never run | Substantive | `PgConnection.java:1382-1399` | 2 |
| `isValid(0)` sets `SO_TIMEOUT=0` and drops the configured `socketTimeout`, so a dead peer hangs forever | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows for `timeout > 2147483`, so a healthy connection is reported invalid | Substantive | `PgConnection.java:1384` | 3 |
| Query timeout and socket timeout are equal; a slow healthy server can now get its connection aborted instead of cancelled | Substantive | `PgConnection.java:1384`, `:1393` | 3 |
| The exception from the `finally` replaces the timeout's cause in the log | Substantive | `PgConnection.java:1397-1399` | 3 |
| `isValid` now needs `SQLPermission("setNetworkTimeout")` and can throw an uncaught `SecurityException` | Substantive | `PgConnection.java:1382-1384` | 3 |
| `Statement.setQueryTimeout` on a dead peer has the same hang, neither fixed nor named | Substantive | `PgConnection.java:1393` | 7 |
