I've read the diff, the skills, and the neighbouring code, so I'm now writing the final-review report. I haven't changed any files or run any build or tests.

# Final review: `8495127..HEAD` (`PgConnection.isValid(int)`)

Task statement: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested." The net diff touches one file, `PgConnection.java`. The commit subjects name the same goal, "even if the underlying socket is broken". I loaded `test-authoring` (lines 1–539 of 979 only, so §7 onward is unread), `english-developer-style`, and `final-review`. I did not load a Javadoc skill, because none is under the given skills directory.

The drift script ran and listed one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`.

## Item 1: comments consistent with the code and with each other

- **Comments:** `isValid` has no doc comment of its own and the change adds no inline comment. The inherited `Connection.isValid` contract says `timeout == 0` means no time limit. No comment narrates the change.
- **Uncommented expressions (substantive, `PgConnection.java:1384`):** `setNetworkTimeout(null, timeout * 1000)` carries no comment. A reader would ask why a second limit is set when `setQueryTimeout(timeout)` already exists. They would also ask what `0` does and what happens for `timeout > 2147483` (see Item 3). The request is one comment that answers those questions.
- **Terms and wording:** the change coins no terms. `savedNetworkTimeOut` has an odd `TimeOut` capitalization next to `getNetworkTimeout`; that is taste. No dense sentences were added.

## Item 2: claimed cases covered

Claimed cases from the task statement and the commit subject:

1. `isValid(timeout)` returns within about `timeout` seconds.
2. This holds when the socket is broken or stalled (issue #1556).
3. Also implied: `isValid` leaves the connection's network timeout as it found it.

Tests: **none**. The diff adds no test, and the only existing tests of `isValid` (`IsValidTest`, `ReplicationConnectionTest`, `AutoRollbackTestSuite`) predate the change.

- **Claim 1, substantive (`PgConnection.java:1373`):** no test measures or bounds the duration of `isValid`.
- **Claim 2, substantive:** no test makes the socket stall. This is the issue's defect, and it is the case that would fail on the base commit.
- **Claim 3, substantive:** no test reads `getNetworkTimeout()` before and after `isValid`.
- **Test location:** this is observable in-process. A `ServerSocket` that accepts and never answers would make the stall repeatable without a real server (see Item 3a).
- **Unclaimed hunks:** none. The diff is only the claimed fix.

No command line is added, so no command-form check applies.

## Item 3: boundaries, partitions, and the negative control

All of the following are untested, since no test was added.

- **`timeout == 0` (substantive, `PgConnection.java:1384`):** `setNetworkTimeout(null, 0)` means "no socket timeout". The JDBC contract for `isValid(0)` also means no limit, so the bound is acceptable there. The same call also overwrites a nonzero `socketTimeout` or `setNetworkTimeout` value the user configured. With a 30 s socket timeout, `isValid(0)` used to be bounded by 30 s on the base commit and now is unbounded until the `finally` runs. The change makes a bounded case worse. A test is needed with a nonzero network timeout and `isValid(0)`, and the code should leave the existing timeout in place when `timeout == 0`.
- **Overflow (substantive, `PgConnection.java:1384`):** `timeout * 1000` is `int` arithmetic. For `timeout >= 2147484` it wraps. The result can be negative, and `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE`. That `SQLException` is caught below and `isValid` returns `false` for a healthy connection. Boundary cases owed: 2147483 and 2147484, with `Integer.MAX_VALUE` as the extreme. The fix is to clamp the multiplication.
- **Negative timeout (not a finding):** the `timeout < 0` guard before the `try` is unchanged.
- **Replication branch (substantive, `PgConnection.java:1385`):** this branch has its own mode and no test checks it with a stalled socket. The negative control, a healthy connection returning `true` within the timeout, exists only as the older tests. None of them checks that the network timeout was restored.
- **Restore in `finally` (substantive, `PgConnection.java:1397`):** `setNetworkTimeout` calls `checkClosed()` first. If the query failed because the connection died, the `finally` throws a new `PSQLException`. That replaces the original exception and still ends in the `catch` as `false`, so the result is the same. If the query failed with `IN_FAILED_SQL_TRANSACTION` and the restore also fails, the connection is reported invalid instead of valid. If the query succeeded and only the restore throws, a working connection is reported `false`. The restore needs its own `try`/`catch`.
- **SecurityManager (substantive, `PgConnection.java:1384`):** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")`. `isValid` now needs that permission under a security manager. A denial throws `AccessControlException`, which is not caught as `SQLException`, so `isValid` throws where it used to return a boolean. A test or a note is needed.
- **Limits on the same work (substantive):**
  - **Limit one:** `setQueryTimeout(timeout)` makes a timer cancel the query after `timeout` seconds.
  - **Limit two:** the new socket timeout fires after `timeout * 1000` ms of silence on one read.
  - **Same value:** both limits use the same value, so neither is documented as firing first. The socket timeout can close the connection before the clean cancel completes.
  - **Cancel request:** a cancel request opens a second connection, and nothing here bounds it.
  - **Per-read limit:** the socket timeout limits one read, not the whole call, so a server that sends a byte every `timeout - 1` ms is not bounded.
  - **Time before the call:** `isClosed()` and the first `prepareStatement("")` run inside the call, and their time counts toward the limit.
  - **Request:** derive one limit from the other, for example a socket timeout slightly longer than the query timeout. Add a test with a stalled socket that asserts the duration.
- **Concurrency (plausible, substantive):** `setNetworkTimeout` is not taken under the `queryExecutor` lock. A pool thread calling `isValid(1)` on a connection that another thread is using for a long query lowers the shared socket timeout. That thread's next read then gets the shorter timeout. The `finally` restore also races with the other thread. Request: take the executor lock for the whole set, run, restore sequence, or document that `isValid` must not run concurrently with a query.
- **Replaced mechanism:** the old mechanism had no bound on a dead socket. The new one is bounded by the socket timeout, subject to the points above. A run of that fault with its duration is owed.

### Item 3a: level, placement, and the environment

- **Level (substantive):** `IsValidTest` is the sibling class and needs a real server. The stall is observable in-process, so the request is a test with a local `ServerSocket` that never replies. The existing `testIsValid` could not fail on this change.
- **Placement:** the new tests belong in `IsValidTest` with its existing fixture. None were added.
- **Skip policy:** nothing was added, so none applies.

## Item 4: names by content, not by position

none. The change adds no test name, case id, or comment that refers to something by position or ordinal.

## Item 5: the failure report

none. The change adds no assertion. The existing `assertTrue(con.isValid(0))` calls assert on a boolean method result, which the skill allows.

## Item 6: what the writer says it verified

The pull request description says "never tested". There is no red run on the base commit and no mutation verdict. I did not run the suite. This is stated, not a finding beyond Item 2.

## Item 7: siblings of the change

- **Callers of `isValid(`:** `git grep` finds no other main-code caller in `pgjdbc/src/main`. The test callers are `IsValidTest`, `ReplicationConnectionTest` (`isValid(3)`, twice) and `AutoRollbackTestSuite` (`isValid(4)`). None of them can reach the stall case. Those are all the call sites, and I read each.
- **Same pattern in `PGStream.java:132-139`:** `PGStream.hasMessagePending` also gets, sets, and restores the socket timeout around a peek. It restores in `finally` and does not guard the restore either. It has the same masking risk, but it is not part of this change, so it is not a finding.
- **Docs:** `docs/documentation/*/connect.md:191` describes `socketTimeout`. No page says how `isValid` interacts with it. A one-sentence note is owed if the restore and the zero case change.
- **Other readers of the network timeout:** `getNetworkTimeout` and `setNetworkTimeout` appear in `QueryExecutor`, `QueryExecutorBase`, and `PGStream`. Nothing else is affected.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the claimed bound on `isValid` (stalled socket, duration, timeout restored) | Substantive | `PgConnection.java:1373` | 2 |
| `timeout * 1000` has no comment and overflows for `timeout >= 2147484`, so a healthy connection returns `false` | Substantive | `PgConnection.java:1384` | 1, 3 |
| `timeout == 0` overwrites a user's nonzero network timeout with "no timeout" | Substantive | `PgConnection.java:1384` | 3 |
| A failing restore in `finally` replaces the result, so a valid connection can be reported `false` | Substantive | `PgConnection.java:1397` | 3 |
| `isValid` now needs `SQLPermission("setNetworkTimeout")` and throws `AccessControlException` without it | Substantive | `PgConnection.java:1384` | 3 |
| Query timeout and socket timeout use the same value, neither is derived from the other, and the socket limit bounds only one read | Substantive | `PgConnection.java:1384-1391` | 3 |
| Socket timeout is changed outside the executor lock and can lower the timeout of a query on another thread | Substantive | `PgConnection.java:1384` | 3 |
| In-process test with a never-answering `ServerSocket` owed in `IsValidTest`, none added | Substantive | `IsValidTest.java` | 3a |
| No red run or mutation verdict stated | Substantive | change as a whole | 6 |
| `savedNetworkTimeOut` capitalization differs from `NetworkTimeout` | Taste | `PgConnection.java:1382` | 1 |

Not done: I did not run the build, the tests, or the suite, as instructed. I did not read `test-authoring` §7 onward (the failure-report section), because the change adds no assertions. No Javadoc skill was available under the given directory, so the doc-comment checklist of Item 1 was not run. `isValid` has no comment of its own, so little was lost.
