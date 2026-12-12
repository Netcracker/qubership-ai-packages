I found four substantive defects. The change adds no tests, the writer states no red run, and in one case it makes the bug worse.

# Final review: `8495127..HEAD`, isValid() bounded by its timeout (#1556)

**Inputs.** The diff touches one file, `PgConnection.isValid(int)`, with +16/−10 lines. The task statement is the PR description. I also read the five commit messages. No previous report exists. The drift script reported one entry: `PgConnection.isValid(int) @1373: code-changed, no-comment`. I loaded `test-authoring` and `english-developer-style`. No javadoc skill copy was provided, and the change adds no doc comment, so none was needed.

The JDBC rule the bug broke (`Connection.isValid`): with `timeout > 0`, the call returns within `timeout` seconds and returns false if the check does not finish in time. With `0`, "a timeout is not applied to the database operation".

## Item 1: comments consistent with the code and with each other

- `isValid` carries `@Override` with no doc comment, and the change adds no comments. No comment can drift.
- **Uncommented expression, `PgConnection.java:1382–1398`.** The pair `setNetworkTimeout(null, timeout * 1000)` / restore in `finally` has no comment.
  - A reader sees `checkConnectionQuery.setQueryTimeout(timeout)` four lines later and will take the socket timeout as redundant.
  - **Request:** a comment answering *why the query timeout alone does not bound the call*: the cancel request cannot interrupt a read on a dead socket. It should also say what `timeout == 0` does to the socket timeout (see the next finding).
- **Coined terms:** none. `savedNetworkTimeOut` uses the code's own word, "network timeout". The capital `O` differs from `getNetworkTimeout`, which is cosmetic and not reported.

## Item 2: claimed cases covered

| Claimed case (source) | Test |
| --- | --- |
| `isValid(t)` returns within ≈`t` s when the socket is broken or the peer is silent (PR title, `1f01e87`) | **none** |
| The previous network timeout is restored after `isValid`, on the success path (`0e1f482`, "properly get/setNetworkTimeout") | **none** |
| The previous network timeout is restored on the failure path (same claim) | **none** |
| Replication connections are bounded the same way (the hunk wraps the `IDENTIFY_SYSTEM` branch too) | **none** |

**Finding (substantive):** no claimed case has a test. The PR description itself says "never tested".

- `IsValidTest` calls only `isValid(0)`. That never takes the path the change adds, because a zero timeout means "no limit", which was the old behavior.
- **Request:**
  - In `IsValidTest`, set `con.setNetworkTimeout(null, 1234)`, then call `isValid(5)`, then `assertEquals(1234, con.getNetworkTimeout())`.
  - A silent-peer case that asserts both elapsed time ≤ `t` plus a margin and `false`. Use a TCP proxy that stops forwarding after the startup exchange, or a socket the test can pause.
  - The same silent-peer case on a replication connection, in `ReplicationConnectionTest`.

Reading the claims the other way: every hunk serves the claimed change. The `198701f` message ("Add a try/catch to succeed tests") describes a block that `0e1f482` later removed, and no hunk at HEAD corresponds to it.

## Item 3: boundaries, partitions, and the negative control

The axes of the rule:

- the `timeout` value: 0, positive, very large
- the network timeout already set: 0, or a positive `socketTimeout`
- the fault: dead or silent peer, slow but alive server, backend terminated
- the connection kind: regular or replication
- whether a SecurityManager is installed

**3.1 `timeout == 0` removes a limit the user configured (substantive), `PgConnection.java:1384`.**
- `isValid(0)` now calls `setNetworkTimeout(null, 0)`, and an `SO_TIMEOUT` of 0 means an infinite wait.
- Before the change, a connection opened with `socketTimeout=30` failed `isValid(0)` on a dead socket after 30 s. Now that call blocks forever, which is the hang #1556 reports, made worse.
- `isValid(0)` is the only form the existing tests and many pools use.
- **Request:** leave the socket timeout alone when `timeout == 0`. Where `saved > 0`, use `min(saved, timeout*1000)`, or keep `saved`, whichever behavior the PR chooses to document. Add a test: set the network timeout to N, call `isValid(0)`, and observe N, not 0, during the call (for example via a silent peer that fails after N).

**3.2 Overflow at the upper boundary (substantive), `PgConnection.java:1384`.**
- For `timeout > 2147483`, `timeout * 1000` wraps to a negative value.
- `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE`. The `catch (SQLException)` swallows it, and `isValid` returns **false on a healthy connection**.
- **Request:** compute the value in `long` and clamp it to `Integer.MAX_VALUE`, plus a test with `isValid(Integer.MAX_VALUE)` on a live connection that asserts `true`.

**3.3 Mechanism replaced: the failure report prints less (substantive), `PgConnection.java:1397–1399`.**
- When the socket timeout fires, `QueryExecutorImpl` (`:334`, `:513`, `:2427`) calls `abort()` and the connection closes.
- The `finally` block then calls `setNetworkTimeout`, whose `checkClosed()` throws "This connection has been closed". That exception replaces the original one.
- So the FINE log at `:1404` records the "closed" error instead of "An I/O error occurred … Read timed out", and the cause is lost.
- The `testIsValidRemoteClose` path (backend terminated) goes through the same replacement.
- `QueryExecutorImpl.setSocketTimeout` (`:769`) avoids this by checking `!s.isClosed()` before it restores.
- **Request:** restore the timeout only while the connection is open, or catch the restore failure and add it as suppressed to the original. Add a run that shows the logged cause.

**3.4 Two limits on the same work with equal values (substantive), `:1384` vs `:1392`.**
- `setQueryTimeout(timeout)` bounds the whole query: at `t` it sends a cancel request over a new connection.
- `SO_TIMEOUT = t` bounds each read, and when it fires the connection is aborted.
- For one silent read both fire at `t`, so which one wins is a race. On a slow but alive server, the old code cancelled the query and kept the connection open. The new code often closes it.
- Bound on a dead peer: one read waits up to `t`. The small request does not fill the send buffer, so the write does not block. The total is about `t` plus scheduling slack, which meets the claim apart from the 3.1 and 3.2 boundaries.
- **Request:** derive one limit from the other, for example a socket timeout of `t*1000 + margin` so the cancel path fires first on a live server. Alternatively, add a sentence in the PR accepting that a slow server's connection is closed.

**3.5 New SecurityManager requirement (substantive), `:1384`.**
- `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` at `:1580`.
- Under a SecurityManager without that permission, `isValid` now throws an unchecked `SecurityException` that escapes the method. Before the change it needed no permission.
- **Request:** call `queryExecutor.setNetworkTimeout` directly, since this is an internal use, or claim the new permission requirement in the PR and test it.

**Negative control:** the existing `isValid(0)` tests on a live connection stay green on base and head. Under 3.1, though, they cannot tell the old behavior from the new one.

## Item 3a: level, placement, and the environment

- The behavior exists only across the socket boundary, so a test without a server is not owed. The right home is `IsValidTest`, which extends `BaseTest4`, plus `ReplicationConnectionTest` for the replication branch.
- No test was added, so there is nothing to check for placement or skips beyond the Item 2 finding.

## Item 4: names by content, not by position

None. The change adds no names, case ids, or messages that refer to anything by position.

## Item 5: the failure report

None. The change adds no assertions. The existing `IsValidTest` assertions carry messages or are equality checks.

## Item 6: what the writer says it verified

There is no red run on the base commit and no mutation verdict. The PR states that the change was "never tested". The only test-related commit, `198701f`, was made to get the existing tests passing, not to show the fix.

## Item 7: siblings of the change

- `setNetworkTimeout` / `getNetworkTimeout` are used by `PgConnection` (only `isValid` in this change), `PGStream.hasMessagePending` (`:132–139`), and `QueryExecutorImpl.processNotifies` (`:726–764`). Both siblings already bound their reads with a socket timeout and restore it in `finally`, so the #1556 defect does not apply to them.
- `QueryExecutorImpl.setSocketTimeout` guards the restore with `!s.isClosed()`. That is the pattern 3.3 asks for here.
- `isValid` has no other implementation in `src/main`.

No sibling finding.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No comment says why the socket timeout is set beside the query timeout | Substantive | `PgConnection.java:1382` | 1 |
| No claimed case has a test: bounded time, restore on success and failure, replication | Substantive | `IsValidTest.java` | 2 |
| `isValid(0)` sets an infinite socket timeout, overriding a configured `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows for large timeouts, so a healthy connection is reported invalid | Substantive | `PgConnection.java:1384` | 3 |
| Restore in `finally` throws on the aborted connection and hides the original cause | Substantive | `PgConnection.java:1398` | 3 |
| Query timeout and socket timeout equal: race that closes slow but alive connections | Substantive | `PgConnection.java:1384`, `:1392` | 3 |
| `isValid` now needs `SQLPermission("setNetworkTimeout")` and can throw `SecurityException` | Substantive | `PgConnection.java:1384` | 3 |
| No red run or mutation evidence stated | Substantive | (PR description) | 6 |
