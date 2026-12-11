# Final review of `8495127..HEAD` (4 commits, one file: `PgConnection.java`)

The task statement is the PR description: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested". No PR title, merge base or earlier report was handed over, so the base of this review is `8495127`. I did not run the build or the tests. The drift script ran, and so did its `--history` mode. I loaded `test-authoring` (lines 1–538 of 987 only; the remainder was not read, and nothing in this review depends on it) and `english-developer-style`.

## Item 1: comments consistent with the code and with each other

The drift script lists one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`. It has no doc comment, so no sentence can have gone stale. The change adds no comments, so there is nothing to check for narration, coined terms or over-compressed wording.

**Finding (substantive), `PgConnection.java:1384`.** The added `setNetworkTimeout(null, timeout * 1000)` carries no comment, and a reader would find it arbitrary in three ways:
- Why does a socket read timeout appear next to `setQueryTimeout`?
- Why is the old value restored in `finally`?
- Why does `0` have to mean "no limit" in both calls?

The comment should answer the first question: the query timeout does not fire when the peer stops answering, so the socket read timeout bounds that case.

## Item 2: claimed cases covered

The claimed cases are:
- `isValid(t)` returns within `t` seconds when the underlying socket is broken (issue #1556).
- The previous network timeout is restored afterwards.
- The existing behavior holds for a replication connection.
- The existing behavior holds for `IN_FAILED_SQL_TRANSACTION`.

**Finding (substantive), no test file changed.** The diff touches no test file. `IsValidTest` calls `isValid(0)` only. The replication tests call `isValid(3)` but cannot show the new behavior. No test makes the socket stop answering, so none covers the claim in the title. The PR text says "never tested". The request is a test that stalls the peer, for example a local `ServerSocket` that accepts and stays silent, or a proxy. It would assert both that `isValid(1)` returns `false` in about one second and that `getNetworkTimeout()` equals the earlier value afterwards.

**Finding (substantive), `PgConnection.java:1384`, hunks beyond the claim.** The patch does two things the PR text does not claim, and both change what `isValid` returns:
- With `timeout == 0`, the socket timeout the user configured through `socketTimeout` is replaced by "infinite" for the duration of the check.
- A `timeout` above 2147483 overflows `timeout * 1000` to a negative value. `setNetworkTimeout` then throws `PSQLException` (`INVALID_PARAMETER_VALUE`), the outer `catch` swallows it, and `isValid` returns `false` on a healthy connection.

The request is to either state and test these two behaviors or avoid them. One way to avoid them is to skip the override when `timeout == 0` and to cap the value at `Integer.MAX_VALUE`. If the writer declines, `isValid(0)` can block forever on a connection that `socketTimeout` used to bound, and large timeouts report valid connections as invalid.

## Item 3: boundaries, partitions, and the negative control

None of this is tested (see Item 2). The inputs the form asks for are:
- **`timeout` values:** `0` (no limit), `1`, a value just below the overflow boundary (2147483), the first overflowing value (2147484), and `Integer.MAX_VALUE`. `-1` already has a test path in the existing validation.
- **Prior state:** a connection created with `socketTimeout` > 0, and one with the default 0. The restore is checked for each.
- **Control:** a healthy connection. It must still return `true`, and `getNetworkTimeout()` must be unchanged afterwards.

**Finding (substantive), `PgConnection.java:1382–1399`, the other limits on the same work.** Besides the socket read timeout, the same work has `socketTimeout` (the setting the patch overrides), `setQueryTimeout(timeout)`, and the cancel the query timer sends over a new connection. Nothing is derived from anything else. The request is a case where `socketTimeout` is smaller than `timeout`: the user's smaller limit is now silently lengthened to `timeout * 1000`. Another case checks that the query timeout still fires first on a slow server that is still answering.

**Finding (substantive), `PgConnection.java:1398`, the `finally` block changes the outcome.** `setNetworkTimeout` calls `checkClosed()` and the security manager check, and can throw:
- If the connection closed itself during a failed check, the restore throws `PSQLException`. That exception replaces `return true` or the in-flight exception, so `IN_FAILED_SQL_TRANSACTION` is no longer reached, and a successful check can turn into `false`.
- Under a security manager without `SQLPermission("setNetworkTimeout")`, `SecurityException` is unchecked. It escapes `isValid`, which the JDBC contract never lets it do. Before the change, `isValid` needed no such permission. The request is a test with a security manager, or restoring through `queryExecutor.setNetworkTimeout` directly (as `PGStream` line 132 does) without the permission check.

## Item 3a: level, placement, and the environment

No test was added at any level. The smallest observable level is an in-process test with a local silent `ServerSocket`, or an existing in-process fixture, so a server-dependent test would not be enough on its own. The finding is covered under Item 2.

## Item 4: names by content, not by position

None. The patch adds no test, case id or comment. The new local `savedNetworkTimeOut` is named by content.

## Item 5: the failure report

None. No assertion was added.

## Item 6: what the writer says it verified

None stated. The PR text says "never tested", and no red run or mutation verdict is in the change. No test exists that could fail on the base commit.

## Item 7: siblings of the change

- **Helper sites.** The `isValid` callers are `IsValidTest`, `AutoRollbackTestSuite` and `ReplicationConnectionTest` (11 call sites). The new `timeout * 1000` applies to every one of them. All pass `0`, `3` or `4`, so none is affected by the overflow; `isValid(0)` in `IsValidTest` now runs with the socket timeout forced to 0.
- **Other users of the same timeout.** `PGStream` line 132 saves `getNetworkTimeout()`, sets 1 ms, and restores it in `finally`, through `PGStream` directly without `checkClosed()` or a security manager check. That is the safer pattern the new code could follow, as noted in Item 3.
- **Docs and other text stating the old behavior.** I found no documentation text for `isValid` or `socketTimeout` that states the old behavior.
- **Thread safety.** `setNetworkTimeout` changes a socket that another thread may be reading in a running query. I did not read how pgjdbc locks around that, so I make no finding on it.

## Item 8: cases added at one site

`--history` lists `isValid` with 4 commits: the fix, `Fix check style`, `Add a try/catch to succeed tests`, and `Manages simply and properly get/setNetworkTimeout()`. They are the same mechanism being iterated, not cases added to one decision. There is no pattern of an added branch or an added kind, so the entry is `none`.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| The `timeout * 1000` / `setNetworkTimeout` / `finally` restore has no comment saying why a socket timeout sits beside `setQueryTimeout` | Substantive | `PgConnection.java:1384` | 1 |
| No test covers the claimed case, a silent socket, or the restore | Substantive | `PgConnection.java:1373` | 2 |
| `isValid(0)` overrides the user's `socketTimeout`, and `timeout > 2147483` overflows to a negative value, so a healthy connection returns `false` | Substantive | `PgConnection.java:1384` | 2, 3 |
| A user-set `socketTimeout` smaller than `timeout` is lengthened, and the query-timeout versus socket-timeout ordering is untested | Substantive | `PgConnection.java:1382` | 3 |
| The `finally` restore can throw (`checkClosed`, `SecurityException`), replacing the result or escaping `isValid` | Substantive | `PgConnection.java:1398` | 3 |
| No red run or mutation evidence stated ("never tested") | Substantive | `PgConnection.java:1373` | 6 |

Checks not done: the final 449 lines of `test-authoring` (539–987) were not read; I ran no build or test; and I did not run `sb`, so I made no semantic code search for callers beyond `git grep`.
