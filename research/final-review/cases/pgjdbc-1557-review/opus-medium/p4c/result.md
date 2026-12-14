# Final review: `8495127..HEAD`: "Ensure isValid() will not last more than timeout seconds"

The change adds no tests, has never been run, and four of its own lines cause regressions on paths that worked before. As it stands it is not ready to merge, which fits the description's "never tested".

**Inputs used:** the diff (one file, `PgConnection.isValid(int)`), the five commit messages, the PR title and description as the task statement, both modes of `comment-drift.py`, and the skills `final-review`, `test-authoring` (§3, §4, §5) and `english-developer-style` (§4 and §4a, for item 1 only). Javadoc does not apply because the change touches no doc comment. You did not say that `8495127` is the PR's merge base, so the PR's own diff is unknown. I read the title and description only for claims this tree contradicts, and did not read them the other way.

## Item 1: comments consistent with the code and with each other

The drift script tags `PgConnection.isValid(int) @1373` as `code-changed, no-comment`. No comment was added or changed, so there are no sentences or terms to check.

**Finding 1a (substantive): unexplained second timeout, `PgConnection.java:1383-1384`.**
- `setNetworkTimeout(null, timeout * 1000)` sits right next to the existing `checkConnectionQuery.setQueryTimeout(timeout)`. A competent reader will ask why there are two timeouts and may delete one as redundant.
- **Request:** a comment that answers why the query timeout is not enough. The query timeout works by sending a cancel request to the server and then waiting for its reply on this socket. When the socket is broken, that reply never arrives. The socket timeout bounds that wait.
- **If declined:** the next cleanup removes one of the two timeouts, and the bug from issue #1556 comes back with no test to catch it (see item 2).

**Finding 1b (taste): variable name, `:1382`.**
- `savedNetworkTimeOut` spells "TimeOut", while every other identifier in the file uses `Timeout` (`getNetworkTimeout`, `SQL_PERMISSION_NETWORK_TIMEOUT`).
- `savedNetworkTimeout` would make the name greppable alongside its siblings.

## Item 2: claimed cases covered

| Claimed case | Source | Test |
| --- | --- | --- |
| `isValid(timeout)` returns within about `timeout` seconds when the socket is broken (the peer sends nothing) | commit `1f01e87`, PR title | **none** |
| The network timeout that was set before the call is restored after it, on success | commit `0e1f482` ("properly get/setNetworkTimeout") | **none** (no test reads `getNetworkTimeout()` after `isValid`) |
| Same restore, on failure | same | **none** |
| "Add a try/catch to succeed tests" | commit `198701f` | nothing to cover: `0e1f482` removed that try/catch |

**Finding 2a (substantive): the fix has no test, `IsValidTest.java`.**
- Every existing call goes through a healthy or cleanly closed socket:
  - `IsValidTest` calls `isValid(0)` only, and 0 now sets the socket timeout to infinite, so the new code path is never bounded.
  - `ReplicationConnectionTest` calls `isValid(3)` and `AutoRollbackTestSuite` calls `isValid(4)`.
- **Request:** in `IsValidTest`, a case that puts a connection behind a TCP forwarder the test controls, stops forwarding, and asserts two things:
  - `isValid(1)` returns `false` within a bound well under the old behavior (infinite with `socketTimeout=0`).
  - The control: the same connection without the forwarder stopped returns `true`.

  It also needs a case that sets `setNetworkTimeout(null, 7000)`, calls `isValid(2)`, and asserts `getNetworkTimeout() == 7000` afterwards.
- **If declined:** nothing shows that the fix works, and nothing catches the restore breaking.

**PR title and description:**
- The description ("give an idea … never tested") is true of this tree.
- The title holds for the broken-socket case with `timeout > 0`. Note that `SO_TIMEOUT` bounds each read, not the whole call, and never bounds a socket write. I checked this under item 3 and it is not a finding.

## Item 3: boundaries, partitions, and the negative control

**The rule the bug broke:** `isValid(t)` returns within about `t` seconds, and for `t == 0` it waits without a JDBC-imposed limit. It returns `true` exactly when the connection is usable, and it leaves the connection's state as it found it.

The axes this rule depends on are:
- `timeout`: 0, 1 to 2147483, and more than 2147483.
- The `socketTimeout` already configured: 0 or greater than 0.
- Whether a security manager is installed.
- The mode: regular or replication.
- The fault: a healthy socket, a silent peer, or a server that is alive but slow.

**Finding 3a (substantive, regression): `isValid(0)` removes the user's `socketTimeout`, `:1384`.**
- When `timeout == 0`, the code calls `setNetworkTimeout(null, 0)`, which means no timeout.
- A connection opened with `socketTimeout=30` used to return `false` from `isValid(0)` after 30 seconds on a broken socket. Now it blocks forever, which is the very hang the issue reports, reached through the default argument that pools commonly pass.
- **Request:** when `timeout == 0`, leave the network timeout unchanged. When `timeout > 0` and the saved value is not 0, consider using the smaller of the two values. Add a test with `socketTimeout=1`, a stopped forwarder, and `isValid(0)`.

**Finding 3b (substantive, boundary): `timeout * 1000` overflows, `:1384`.**
- For any `timeout > 2147483`, the product is negative.
- `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE`, the catch logs it at FINE, and `isValid` returns `false` on a healthy connection. Before the change it returned `true`.
- **Request:** saturate the value, for example `(int) Math.min(TimeUnit.SECONDS.toMillis(timeout), Integer.MAX_VALUE)`. Add cases for `isValid(2147483)` and `isValid(2147484)` on a healthy connection.

**Finding 3c (substantive, regression): a security manager makes `isValid` throw, `:1382-1398`.**
- The public `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1578-1581`). When that check fails, it throws a `SecurityException`, which the `catch (SQLException)` does not catch.
- Under a security manager without that permission, `isValid` used to return `true`. It now throws.
- **Request:** call `queryExecutor.getNetworkTimeout()` and `queryExecutor.setNetworkTimeout(..)` directly, since the driver changes its own socket internally. Alternatively, wrap the call in `AccessController.doPrivileged` and state the permission. Add a test, or a run, under a security manager.

**Finding 3d (substantive, competing limits): the query timeout no longer fires first, `:1384` against `:1393`.**
- On the same work, the query timeout (`setQueryTimeout(timeout)`) and the new socket timeout have the same length.
- The query timeout only takes effect after a cancel request round-trips through the server. The socket timeout fires after exactly `timeout` seconds of silence.
- On a server that is alive but slow, the socket timeout therefore usually fires first. `QueryExecutorImpl.java:334-335` then calls `abort()`, which closes the connection. Before the change, the connection received `57014` (statement cancelled) and stayed open.
- So `isValid` now closes connections it used to leave usable, and no sentence of the change accepts that.
- **Request:** derive one limit from the other, for example a socket timeout of `timeout` plus a margin so that the cancel normally lands first. Or state in the PR that `isValid` may close a slow connection.

**Finding 3e (substantive, quieter failure): the real cause is lost from the log, `:1397-1398`.**
- After the socket timeout, the connection is aborted, and `setNetworkTimeout` in the `finally` block fails its `checkClosed()`.
- That "This connection has been closed." exception replaces the I/O exception wrapping the `SocketTimeoutException`. The FINE log then records the closed-connection message instead of the real cause.
- **Request:** restore the timeout only when the connection is still open, or attach the original exception as a suppressed one. Add a run on the silent-peer fault that shows the duration and the log line.

**Pre-existing state:** this means the user's `socketTimeout` and network timeout. It is covered by 3a and by the restore test asked for in 2a.

## Item 3a: level, placement, and the environment

- The behavior only exists across a socket, so no in-process test is owed. A test with a TCP forwarder needs only the test database that `BaseTest4` already requires.
- The test asked for in 2a belongs in `IsValidTest` and should use its `BaseTest4` fixture.
- **No finding** beyond 2a.

## Item 4: names by content, not by position

`none`: the change adds no test, case id, message, or comment that refers to anything by position.

## Item 5: the failure report

`none`: the change adds no assertions.

## Item 6: what the writer says it verified

There is no red run on the base commit, no run of the fix on a broken socket, and no mutation verdict. The PR says "never tested". **This is stated, not satisfied.** Item 2 lists the evidence still owed.

## Item 7: siblings of the change

- **`isValid` callers and overrides in `pgjdbc/src/main`:** `git grep 'isValid('` finds only `PgConnection.java:1373`, so there is no wrapper to update.
- **Other places that save and restore the socket timeout:**
  - `PGStream.java:132-139` restores it in a `finally` around a 1 ms timeout.
  - `QueryExecutorImpl.java:716-773` and `V3ReplicationProtocol.java:122-131` change `SoTimeout` directly.

  All three use the internal API, without a permission check or `checkClosed`. That is the pattern 3c and 3e ask `isValid` to follow, not a sibling defect.
- **Docs:** no page or Javadoc describes how long `isValid` waits; the only hits are past changelog entries.
- **Result:** `none`.

## Item 8: cases added at one site

- `--history` shows `isValid` changed by four commits.
- **Step 1:** these commits iterate on one fix (adding the timeout, then checkstyle, then a try/catch, then restructuring the try/finally). None of them adds a case to a decision.
- **Result:** `none`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `isValid(0)` sets an infinite socket timeout and drops the user's `socketTimeout`, so it can hang forever | Substantive | `PgConnection.java:1384` | 3 |
| A security manager without `setNetworkTimeout` permission makes `isValid` throw `SecurityException` | Substantive | `PgConnection.java:1382-1398` | 3 |
| `timeout * 1000` overflows above 2147483, so `isValid` returns `false` on a healthy connection | Substantive | `PgConnection.java:1384` | 3 |
| The socket timeout equals the query timeout, so a slow but alive connection gets aborted instead of cancelled | Substantive | `PgConnection.java:1384`, `:1393` | 3 |
| The `finally` replaces the I/O cause with "connection has been closed" | Substantive | `PgConnection.java:1397-1398` | 3 |
| No test for the broken-socket bound or for restoring the timeout | Substantive | `IsValidTest.java` | 2 |
| No comment says why the socket timeout is needed beside the query timeout | Substantive | `PgConnection.java:1383` | 1 |
| `savedNetworkTimeOut` casing differs from `Timeout` elsewhere | Taste | `PgConnection.java:1382` | 1 |

You did not say whether `8495127` is the PR's merge base, so the pull request's own diff was not computed and its title and description were not read against it.
