# Final review: `8495127..HEAD` (`PgConnection.isValid(int)`)

**Inputs.**
- The diff is read whole. It is one hunk in `PgConnection.java`, over 4 commits and a merge.
- The task statement is the pull request description: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested."
- The drift script reports one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`. `--history` lists `isValid` with 4 commits.
- No pull request title, merge base, or previous report was handed over. The pull request text is read as the task statement only.
- Skills loaded: `final-review`, `test-authoring` (lines 1–538 of 987), and `english-developer-style`.

## Item 1: comments consistent with the code and with each other

- **Missing comment (substantive).** `PgConnection.java:1382-1398` adds three non-obvious things with no comment.
  - `timeout * 1000` converts seconds to milliseconds. `setNetworkTimeout(null, …)` passes a null executor that the method ignores.
  - A socket timeout is added on top of `setQueryTimeout(timeout)`.
  - The saved value is restored in `finally`.
  - A reader will ask why both timeouts are needed. The answer is that the query timeout is enforced by a cancel request, which cannot unblock a read on a dead socket. The comment should state that reason in one or two sentences.
  - If the writer declines, the next maintainer removes either the redundant-looking socket timeout or the restore.
- No doc comment exists on `isValid`, and no other comment in the file states a different fact about it. None of the added code narrates the change. The inline comment and doc comment checks are `none`, and no comment restates a callee.
- Terms the change coins: none. No new comment words and no new member names, except `savedNetworkTimeOut` below.
- **Taste.** `savedNetworkTimeOut` (`:1382`, `:1398`) spells "timeout" with a capital O, while the file writes `NetworkTimeout`. The alternative is `savedNetworkTimeout`.

## Item 2: claimed cases covered

Claims and their tests:

| Claim | Test |
| --- | --- |
| `isValid(t)` returns within `t` seconds when the socket is broken or silent | none |
| `isValid(0)` | existing `IsValidTest` only; it does not check timeouts |
| The prior network timeout is restored after a success | none |
| The prior network timeout is restored after a failure | none |
| The replication path (`IDENTIFY_SYSTEM`) is bounded | none |

- **Substantive.** There is no test for the claimed behavior. The diff touches no test file, and the pull request says "never tested". No test exercises a silent peer, the restore, or the replication branch. `IsValidTest`, `AutoRollbackTestSuite` and `ReplicationConnectionTest` call `isValid(0/3/4)` on healthy connections. If the writer declines, the change ships unproven. Item 6 explains why a red run matters here.
- The request is a test that connects through a local `ServerSocket` which accepts and never replies, calls `isValid(1)`, and asserts `false`. The test must run in-process, so it needs no server and no sleep beyond the bound. The test also asserts that `getNetworkTimeout()` equals the value it had before the call.
- **Claims read the other way.** Every hunk belongs to the claimed fix. There is no unclaimed hunk.
- The pull request title and description (the same text as the task statement) are not contradicted by the diff.

## Item 3: boundaries, partitions, and the negative control

The rule the bug broke is this: `isValid(t)` returns within `t` seconds, and `t == 0` means no limit. The axes are the value of `t`, the state of the socket (silent, closed, healthy), the prior network timeout, and the connection kind (replication or not). No test varies any of them.

- **Substantive: overflow at `timeout * 1000`.**
  - `:1384` computes `timeout * 1000` in `int`. For `timeout > 2147483` it overflows to a negative value.
  - `setNetworkTimeout` then throws `PSQLException` ("Network timeout must be a value greater than or equal to 0.").
  - The `catch (SQLException)` at `:1400` swallows it, so `isValid(Integer.MAX_VALUE)` returns `false` on a healthy connection. It returned `true` before.
  - The request is to clamp or use `long` arithmetic (`Math.min`), and to add a test at `Integer.MAX_VALUE`, the boundary just below (`2147483`), and just above (`2147484`).
- **Substantive: `isValid(0)` drops the user's socket timeout.**
  - JDBC defines `0` as no limit. The code calls `setNetworkTimeout(null, 0)`, which clears the user's `socketTimeout`.
  - On a connection configured with `socketTimeout=30`, `isValid(0)` against a dead peer now blocks without bound. The base commit stopped after 30 seconds.
  - The request is to skip the override when `timeout == 0`, and to add that case as a control with a nonzero prior timeout.
- **Substantive: concurrent callers corrupt the saved timeout.**
  - The save at `:1382` and the restore at `:1398` sit outside the `queryExecutor` lock.
  - Thread A saves `S` and sets `t*1000`. Thread B then calls `isValid` and saves `t*1000`. A restores `S`, and B later restores `t*1000` permanently.
  - The connection then keeps a socket timeout the user never set.
  - The request is to do the save, set, and restore under the same lock as the query, or to document that `isValid` must not run concurrently. Add a two-thread test.
- **Substantive: `isValid` can now throw a `SecurityException`.**
  - `setNetworkTimeout` calls `checkPermission(SQL_PERMISSION_NETWORK_TIMEOUT)` when a `SecurityManager` is installed.
  - A `SecurityException` is not an `SQLException`, so it escapes `isValid`. The method now throws on a check that never needed the permission.
  - The request is to set the timeout on `queryExecutor` directly, as `PGStream` does at `:132-139`, or to catch the exception and return false.
- **Mechanism replaced: the faults are not run.**
  - The fault the old code met most often, a half-dead TCP peer, blocked for the OS timeout or forever, because the cancel request goes through a new connection. The new code fails after `timeout` seconds. That is the intended gain, and it is not demonstrated by any run.
  - The socket timeout applies per read, so a peer that trickles bytes can still keep `isValid` running past `timeout`. The claim "will not last more than timeout seconds" is therefore not fully true. The request is a run on a silent peer with the duration printed, and either a deadline that bounds the whole call or a sentence that accepts the per-read bound.
- **Limits on the same work.** The query timeout and the socket timeout are both `timeout` seconds. They race at the same instant, and either one makes `isValid` return `false`. Nothing derives one from the other, but they are equal by construction, so this is `none`. The user's `socketTimeout` is covered by the `isValid(0)` finding above. A user `socketTimeout` shorter than `timeout` is overridden upward by this change. That is a behavior change nobody claims. A control with `socketTimeout=1` and `isValid(5)` is owed.
- **Pre-existing state.** The pre-existing state is the user's `socketTimeout`, handled above.

## Item 3a: level, placement, and the environment

- The behavior is observable in one process with a local `ServerSocket` peer, so an in-process test is owed. That is the request under Item 2.
- No test was added, so there is no copied fixture. `IsValidTest` is the neighbor the new test should join.
- No skip logic is involved.

## Item 4: names by content, not by position

`none`. The change adds no names, comments, or case ids that refer to something by position.

## Item 5: the failure report

`none`. The change adds no assertions. The test requested under Item 2 should use `assertFalse(…, message)` carrying the timeout value, and `assertEquals` on the restored timeout.

## Item 6: what the writer says it verified

- No red run and no mutation verdict is stated. The pull request says "never tested".
- The change carries no test that could fail.
- Commit `198701f` ("Add a try/catch to succeed tests") suggests the failing tests were adjusted rather than fixed. Those tests are not in the branch, and I did not run anything.

## Item 7: siblings of the change

- `isValid(` has one definition in main and no other main callers (`git grep`). Tests call it 11 times, all on healthy connections or on one closed connection.
- `PGStream.java:132-139` is the existing save, set, and restore pattern for the socket timeout. It sets the value on the stream and restores it in `finally`, without the security check. That is the sibling the `SecurityException` finding points to.
- No documentation or Javadoc states the old `isValid` behavior as current. `docs/documentation/changelog.md:874` is history.
- **Restore failure masks the original exception.** A throw from the `finally` restore replaces the original exception, which the `catch` at `:1400` then classifies. It only matters if the restore itself fails, which implies the connection is closed. This is a taste item. A nested try in the `finally` that preserves the first exception would be the alternative.

## Item 8: cases added at one site

- `isValid` has 4 commits: the initial fix, a checkstyle fix, a try/catch added to succeed tests, and a rewrite of the get/set handling.
- The step 1 pattern needs two or more changes that each add a case to one decision. These commits rework one mechanism and add no input case. The result is `none`. No list of inputs exists to extend.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the claimed bound, the restore, or the replication branch | Substantive | `PgConnection.java:1373` | 2 |
| `timeout * 1000` overflows above 2147483, so a valid connection reports `false` | Substantive | `PgConnection.java:1384` | 3 |
| `isValid(0)` clears the user's `socketTimeout`, so a dead peer can block without bound | Substantive | `PgConnection.java:1384` | 3 |
| Concurrent calls corrupt the saved and restored network timeout | Substantive | `PgConnection.java:1382` | 3 |
| `isValid` can throw `SecurityException` through `setNetworkTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| A trickling peer defeats the bound, and no run measures the fault | Substantive | `PgConnection.java:1384` | 3 |
| The user's `socketTimeout` shorter than `timeout` is raised, with no control | Substantive | `PgConnection.java:1384` | 3 |
| No red run or mutation verdict is stated | Substantive | `PgConnection.java:1373` | 6 |
| The socket timeout, the unit conversion, and the restore have no explaining comment | Substantive | `PgConnection.java:1382-1398` | 1 |
| `savedNetworkTimeOut` spelling differs from `NetworkTimeout` | Taste | `PgConnection.java:1382` | 1 |
| A restore failure masks the original exception | Taste | `PgConnection.java:1398` | 7 |

I did not build the project or run any test. The drift script's parse was approximate, and it found only the one member.
