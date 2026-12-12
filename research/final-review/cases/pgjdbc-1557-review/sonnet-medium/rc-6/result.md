# Final review: `8495127..HEAD`, `PgConnection.isValid(int)`

**Inputs.**
- The diff changes one hunk in `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`. That is the net diff of five commits.
- The task statement is the PR description: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested."
- The commit messages are the sources of claims.
- I read all of `final-review`, `test-authoring` §0–§4 and part of §5–§7, and `english-developer-style`. I did not read the rest of `test-authoring` (the second page).
- I did not load the `javadoc-authoring` skill. It is not among the three skills I was given, and the change adds no doc comment.
- The drift script reports one entry: `PgConnection.isValid(int) @1373: code-changed, no-comment`.
- I ran no build or tests.

## Item 1: comments consistent with the code and with each other

`isValid(int)` has no doc comment and the diff adds none. No comment narrates the change, so the wording and term checks have nothing to apply to. There are two findings.

**F1 (substantive), `PgConnection.java:1383`: `setNetworkTimeout(null, timeout * 1000)` is an arbitrary expression with no comment.** A reader cannot tell three things:
- why the seconds value is converted to milliseconds;
- what `timeout == 0` does here (see F3);
- that `int` overflow is possible for `timeout` above 2147483 (see F4).

Request: a one-line comment that gives the reason, which is that the socket read timeout bounds a query timeout that cannot fire on a dead socket (issue #1556). It should also say what 0 means.

**F2 (taste), `PgConnection.java:1382`: `savedNetworkTimeOut`.** The code spells it `NetworkTimeout` everywhere else, so the name is inconsistent. Taste, and expect it to be declined.

## Item 2: claimed cases covered

Claims:
- (a) `isValid(timeout)` returns within `timeout` seconds when the socket is broken or silent (issue #1556).
- (b) The same holds for a replication connection (the `IDENTIFY_SYSTEM` branch).
- (c) The original network timeout is restored afterwards (implied by the save and restore).
- (d) The existing outcomes are unchanged: valid gives true, a closed connection gives false, "transaction aborted" gives true, and a negative timeout throws.

The diff touches no test file.
- (a), (b) and (c) have **no test**. The description says "never tested".
- (d) is covered only by the existing `IsValidTest` and `AutoRollbackTestSuite`. Both need a server, and every call uses `isValid(0)` or `isValid(3/4)`.
- No test exercises the changed path with a non-zero network timeout, or with a socket that does not answer.

**F3 (substantive), `PgConnection.java:1383`: `isValid(0)` now removes a user-configured `socketTimeout`.**
- JDBC defines 0 as "no timeout for the check". `setNetworkTimeout(null, 0)` sets an infinite socket read timeout.
- A connection opened with `socketTimeout=10` previously stopped a dead-socket `isValid(0)` after 10 s. Now it blocks forever for the whole call.
- Request: skip the override when `timeout == 0`, or use the smaller of the configured and requested timeouts. Add a test for it.

**F4 (substantive), `PgConnection.java:1383`: `timeout * 1000` overflows `int` for `timeout > 2147483`.**
- A large timeout becomes a negative value, `setNetworkTimeout` throws "Network timeout must be a value greater than or equal to 0", and `isValid` returns false for a healthy connection.
- Request: clamp, or compute in `long` and cap at `Integer.MAX_VALUE`. Test `isValid(Integer.MAX_VALUE)` against a live connection.

**F5 (substantive), `PgConnection.java:1382–1398`: behavior changes outside the claim.** Nothing claims these changes, and no test covers them:
- `setNetworkTimeout` calls `System.getSecurityManager().checkPermission(...)`. Under a security manager without `SQLPermission("setNetworkTimeout")`, `isValid` now throws an unchecked `SecurityException`, which the `catch (SQLException)` does not catch. Before, it returned true or false.
- The `finally` calls `setNetworkTimeout`, which starts with `checkClosed()`. When the query failed because the socket died, the connection is already closed. The `finally` then throws a `PSQLException` that replaces the original exception. `IN_FAILED_SQL_TRANSACTION` is the case that matters: the original exception is that SQLState, which should return true, but the replacement makes `isValid` return false.
- Request: restore the timeout only while the connection is open, and keep the original exception. Cover the "transaction aborted" case in a test that checks the timeout was restored.

## Item 3: boundaries, partitions, and the negative control

No test exists at all, so the form finds every owed case missing.
- **Boundaries of `timeout`:** 0 (F3), 1, a value past the overflow point (F4), and negative (existing throw).
- **Control that stays green on the base commit:** a healthy connection with a configured `socketTimeout`. After `isValid(n)` the timeout must be back to that value (claim c).
- **Mode axis:** replication connection and ordinary connection, both with a dead socket.
- **Rule the bug broke:** "`isValid(timeout)` returns within about `timeout` seconds". The axes are a socket that never answers, a server that answers slowly, and the 0 case. One test is owed for each.
- **Other limits on the same work:**
  - `setQueryTimeout(timeout)` on the same call now carries the same value as the new socket timeout. A slow but healthy server hits the socket timeout at about the same moment as the query cancel. The socket timeout then kills the connection instead of cancelling the query, so `isValid` returns false where it used to succeed after the cancel. This is **F6 (substantive)**. Request: give the socket timeout a margin over the query timeout, or document that the check closes the connection, and test the slow-server case.
  - `loginTimeout` and `connectTimeout` do not bound this work.
- **State left behind:** the `finally` restores the timeout (see F5). No test asserts it.

## Item 3a: level, placement, and the environment

No test was added. The behavior needs a socket that stops answering, which can be done in one process with a local `ServerSocket` that accepts and never replies. A server-dependent test would not do, because the CI matrix does not always provide a server. Request: such a test beside `IsValidTest`, using its fixture.

## Item 4: names by content, not by position

None. The change adds no test names, case names or comments.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

None stated. The description says "never tested", and no red run on the base commit or mutation verdict is carried. For F3 to F6, that is a missing oracle.

## Item 7: siblings of the change

- `git grep` on `isValid(` finds one implementation, in `PgConnection`. The other hits are test callers.
- The same timeout mechanism exists in `getNetworkTimeout` and `setNetworkTimeout`, which the change now relies on. Their other callers are user code. `setNetworkTimeout` applies to the connection's single socket, so a concurrent statement on another thread would see the shortened timeout during the check. This is a thread-safety sibling, and I did not trace it further. `PgConnection` is documented as thread-safe for use across threads, so this should be named in the PR or fixed.
- `checkConnectionQuery` is cached across calls and has its query timeout set to the new value each time. That behavior is unchanged.
- Callers read: the 7 test callers listed above. None passes a large or negative timeout.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `timeout * 1000` has no comment on why, on 0, or on overflow | Substantive | `PgConnection.java:1383` | 1 |
| `savedNetworkTimeOut` name casing differs from the code's `NetworkTimeout` | Taste | `PgConnection.java:1382` | 1 |
| `isValid(0)` sets an infinite socket timeout and drops a configured `socketTimeout` | Substantive | `PgConnection.java:1383` | 2, 3 |
| `timeout * 1000` overflows `int` and makes `isValid` return false | Substantive | `PgConnection.java:1383` | 2, 3 |
| Unclaimed behavior changes: `SecurityException` escapes, and the `finally` throws on a closed connection and masks "transaction aborted" | Substantive | `PgConnection.java:1382–1398` | 2 |
| The socket timeout equals the query timeout, so a slow server breaks the connection instead of cancelling | Substantive | `PgConnection.java:1383, 1393` | 3 |
| No test for the dead-socket case, restore, 0 or replication mode; no in-process test | Substantive | no test file in the diff | 2, 3, 3a |
| No red-run or mutation evidence | Substantive | PR description | 6 |

I could not check the thread-safety sibling beyond the `setNetworkTimeout` reading above. The drift script parsed only the one changed member.
