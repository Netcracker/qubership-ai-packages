# Final review: `8495127..HEAD` (issue #1556, `PgConnection.isValid`)

**Inputs.** The diff changes one file, `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`. The task statement is the PR text you supplied, and I read it as both the task statement and the PR title and description. You didn't name a merge base, so I used `8495127`; `git merge-base` confirms it is the merge base of this range. The commit messages are the five subjects from `1f01e87` to `0e1f482`. No commit message has a body, and no test class was added. Drift script output: `PgConnection.isValid(int) @1373: code-changed, no-comment`. `--history` output: `isValid` changed in 4 commits. No previous report exists. I loaded `test-authoring` and `english-developer-style`. The change adds no Javadoc or comments, so I didn't use a doc-comment skill.

## Item 1: comments consistent with the code and with each other
None. `isValid(int)` has no doc comment, and the change adds no comment. The one inline comment in the method ("current transaction aborted", at `:1401`) is still true of the new body. The change introduces no terms.

## Item 2: claimed cases covered
The change claims these cases:
- (a) `isValid(timeout)` returns within `timeout` seconds when the socket is broken (title, `1f01e87`).
- (b) The replication path (`IDENTIFY_SYSTEM`), which this change bounds for the first time because that path never had a query timeout.
- (c) The connection's network timeout is restored afterwards (`0e1f482`).

None of them has a test. `IsValidTest` (`testIsValid`, `testTransactionState`, `testIsValidRemoteClose`) only calls `isValid(0)`. No test calls it with a positive timeout, against a peer that stops answering, or while a `socketTimeout` is set and then asserts `getNetworkTimeout()` afterwards. **Substantive.**
- **Request:**
  - A test where the peer stops answering after login: `isValid(1)` returns `false` within about 1 s, and the base commit hangs or overruns.
  - A test with `socketTimeout=5`: after `isValid(1)`, `getNetworkTimeout()` is still 5000.
  - The same broken-peer case on a replication connection, in `ReplicationConnectionTest`.
- **If declined:** nothing shows that the fix fixes #1556, and the restore logic that already took three commits to get right has no test.

**The pull request.** The title says "Ensure isValid() will not last more than timeout seconds". The diff doesn't make that true:
- `SO_TIMEOUT` limits each blocking read, not the whole call.
- Writes are never limited by it: `sendQuery` blocks when the socket send buffer is full.
- `timeout == 0` now removes any user-set `socketTimeout` (see Item 3).

**Substantive.** Request: change the title to "Bound isValid() reads by the timeout" or similar, dropping "will not last more than timeout seconds". If declined, a reader of the title expects a hard limit on the whole call that the code doesn't give.

"never tested" in the description is accurate. In the reverse direction, every hunk falls within the claimed change.

## Item 3: boundaries, partitions, and the negative control
Rule the bug broke: per the JDBC spec, `isValid(timeout)` returns within `timeout` seconds, and `0` means no limit.

1. **`timeout = 0` with a `socketTimeout` set** (`PgConnection.java:1384`). `setNetworkTimeout(null, 0)` sets `SO_TIMEOUT` to infinite. Suppose `socketTimeout=10` (applied in `ConnectionFactoryImpl.java:99`). On the base commit, `isValid(0)` on a dead peer failed after 10 s. Now it blocks forever, so the bug class this change targets gets worse on this partition. **Substantive.** Request: change the network timeout only when `timeout > 0`. Better, use `min(saved, timeout*1000)` when `saved > 0`, so `isValid` can only shorten the existing limit. Add a test for `isValid(0)` and `isValid(t > socketTimeout)` with `socketTimeout` set.
2. **Limit set elsewhere on the same work (`socketTimeout`).** If `isValid(60)` is called with `socketTimeout=5`, the existing 5 s limit becomes 60 s per read for the duration of the call. The connection's own limit, which used to fire first, no longer applies. **Substantive.** The request is the same `min` as in finding 1. Per `test-authoring` §4, *A limit set elsewhere on the same work*, two cases are owed: the defaults, and the call's timeout set just above `socketTimeout`.
3. **Query timeout and network timeout race** (`:1384` vs `:1392`). Both are set to `timeout`.
   - Base: on a slow but healthy server, the query timeout fired a cancel. `isValid` returned `false` and the connection stayed usable.
   - Now: `SO_TIMEOUT` fires at the same moment. The resulting `IOException` reaches `abort()` (`QueryExecutorImpl.java:334-335`) and the connection is closed for good.

   **Substantive.** Request: derive one limit from the other. For example, set the network timeout a margin above the query timeout so the cancel path wins on a live server. Or state in a comment that closing the connection is accepted.
4. **Upper boundary of `timeout`.** For `timeout > 2_147_483`, `timeout * 1000` overflows to a negative value. `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE` (`:1573-1575`), the outer catch swallows it, and a healthy connection reports `false`. On the base commit it returned `true`. **Substantive.** Request: compute in `long` and clamp to `Integer.MAX_VALUE`. Add a test with `isValid(Integer.MAX_VALUE)` on a live connection.
5. **SecurityManager partition.** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1578-1581`). Under a SecurityManager without that permission, `isValid` now throws an uncaught `SecurityException` on a healthy connection. The base commit didn't need the permission. **Substantive.** Request: call `queryExecutor.setNetworkTimeout`/`getNetworkTimeout` directly, as `PGStream.java:132-139` already does internally. The internal call also avoids `checkClosed()` (see finding 6).
6. **Replaced mechanism: what is printed on failure.** On a dead peer, the read times out, `abort()` closes the connection, and then the `finally` block's `setNetworkTimeout` calls `checkClosed()` and throws "This connection has been closed." That exception replaces the original I/O error, so the FINE log at `:1404` records the wrong cause. The same happens in the existing `testIsValidRemoteClose` scenario. The base commit logged the actual I/O error. **Substantive.** Request: restore the timeout without `checkClosed()` (internal call, see finding 5), or attach the restore failure with `addSuppressed` so the original exception is the one logged.
7. **Negative control.** A healthy connection with a positive timeout should return `true` and keep its network timeout. No test covers it (it is part of the Item 2 request).

## Item 3a: level, placement, and the environment
The behavior only exists across the socket, so no in-process test is owed. The tests should go in `IsValidTest`, which shares `BaseTest4`, instead of a new class. A broken-peer test needs a way to stop the peer from answering (a proxy, or `pg_terminate_backend` can't do it). If the test infrastructure has no such proxy, the test should skip with `assume*` and a stated reason, not error. I found no finding on placement, because there are no tests to place.

## Item 4: names by content, not by position
None. The change adds no names, case ids, or messages that refer to a position. The local variable `savedNetworkTimeOut` uses content, not position (its spelling with `TimeOut` differs from the API's `Timeout`; that is taste and not reported).

## Item 5: the failure report
None. The change adds no assertions.

## Item 6: what the writer says it verified
The description says "never tested". No red run on the base commit and no mutation result is given. Commit `198701f` ("Add a try/catch to succeed tests") shows that the existing suite was run, but that shows it passes, not that any test can fail on #1556.

## Item 7: siblings of the change
- `setNetworkTimeout`/`getNetworkTimeout` call sites in `pgjdbc/src/main/java`, 6 in total:
  - `PGStream.java:132-139` (`hasMessagePending`) saves and restores through the internal call. It doesn't have the defects of findings 5 and 6, and it is the pattern to follow.
  - `QueryExecutorBase.java:174`, `QueryExecutorImpl.java:773`, `V3ReplicationProtocol.java:131` and `ConnectionFactoryImpl.java:99` set their own timeouts and don't go through `isValid`. The defect doesn't apply to them.
- The same rule on another path: the replication path now gets the network timeout too, so it is covered.
- Docs: searching `isValid` in `docs/` finds only past changelog entries (history, not siblings).

None.

## Item 8: cases added at one site
`isValid(int)` was changed by 4 commits: `1f01e87` adds the timeout, `11b1f3f` fixes checkstyle, `198701f` adds a try/catch in `finally`, and `0e1f482` restructures the try/finally. None of them adds a case to a decision. They are a single fix and two rewrites of how the timeout is restored. None.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for any claimed case (broken peer with a positive timeout, replication path, timeout restored) | Substantive | `PgConnection.java:1382-1398` | 2 |
| PR title promises a limit on the whole call; the change only limits each read | Substantive | PR title | 2 |
| `isValid(0)` removes the user's `socketTimeout` and can now block forever | Substantive | `PgConnection.java:1384` | 3 |
| `isValid(t)` raises the limit above a shorter `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| Network timeout equals query timeout, so a slow server's connection is aborted instead of cancelled | Substantive | `PgConnection.java:1384`, `:1392` | 3 |
| `timeout * 1000` overflows for `timeout > 2_147_483` and a healthy connection reports `false` | Substantive | `PgConnection.java:1384` | 3 |
| `SQLPermission` check makes `isValid` throw `SecurityException` under a SecurityManager | Substantive | `PgConnection.java:1384`, `:1578` | 3 |
| Restore in `finally` throws "connection closed" and replaces the original I/O error in the log | Substantive | `PgConnection.java:1398` | 3 |

`comment-drift.py` ran on both modes. I ran no build or tests, as you instructed. That means finding 3's race and finding 6's replaced exception come from reading the code (`QueryExecutorImpl.java:334-335`, `PgConnection.java:1571`), not from a run.
