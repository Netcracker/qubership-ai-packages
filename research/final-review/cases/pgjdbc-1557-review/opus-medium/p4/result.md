# Final review: `8495127..HEAD` (isValid() network timeout, issue #1556)

The review found five substantive problems and one matter of taste. The most important: `isValid(0)` can now wait forever where the user's `socketTimeout` used to stop it. There are also no tests for anything the change claims.

Inputs: the diff (one hunk, `PgConnection.isValid(int)`), the PR title and description, and the five commit messages. I ran both modes of the drift script. Drift output: `PgConnection.isValid(int) @1373: code-changed, no-comment`. History output: `isValid` was changed by 4 commits (1f01e87, 11b1f3f, 198701f, 0e1f482). The merge base was not handed over separately. I used `8495127` as the base the caller named, so the PR diff is this diff. No previous report exists.

### Item 1: comments consistent with the code and with each other
None. The change adds no comment, and `isValid` carries no doc comment of its own (`@Override`). The unchanged inline comment ("current transaction aborted", assume the connection is up and running) is still true: a 25P02 from `executeUpdate` passes through the inner `finally` and reaches the same `catch`. No terms are coined. The added expressions `timeout * 1000` and the restore in `finally` read as intended; their defects are filed under item 3.

- **Taste:** `savedNetworkTimeOut` (`PgConnection.java:1382`) spells "TimeOut", while the methods it pairs with say `getNetworkTimeout`/`setNetworkTimeout`. `savedNetworkTimeout` would match the code's own spelling.

### Item 2: claimed cases covered
Claimed cases and the tests for them:

| Claimed case (source) | Test |
| --- | --- |
| `isValid(n)` returns within about n seconds when the peer stops answering on a broken socket (PR title, 1f01e87) | none |
| Same, on the replication branch (`IDENTIFY_SYSTEM`, which has no query timeout, so the socket timeout is its only bound) | none |
| The network timeout is restored after `isValid`, whether it succeeds or fails (0e1f482 "properly get/setNetworkTimeout()") | none |

The existing `IsValidTest.testIsValidRemoteClose` covers a backend the server terminates. That fails fast on EOF/RST, so it does not exercise the hang this change targets.

- **Substantive.** Request: add tests to `IsValidTest`:
  1. Route a connection through a forwarding proxy, stop forwarding, and assert that `isValid(1)` returns `false` within a bound of about 1 s plus a margin. The assertion message should print the elapsed time. Add the same test for a replication connection, which can go in `ReplicationConnectionTest`.
  2. Call `setNetworkTimeout(null, 7000)`, call `isValid(2)` on a live connection, and use `assertEquals` to check that `getNetworkTimeout()` is still 7000.

  If declined, the fix ships with no evidence that it bounds anything. The PR description itself says "never tested".
- **PR text:** The description sentence "never tested" holds for this diff. The title holds for the reads this query makes, with the caveats in item 3. No hunk goes beyond the claim.

### Item 3: boundaries, partitions, and the negative control
**Rule the bug broke:** `isValid(timeout)` must not block longer than `timeout` seconds, where `timeout == 0` means no limit (JDBC). The outcome varies along these axes: the `timeout` value (0, small, large), the connection's existing network timeout (`socketTimeout`, 0 or not), the branch (regular or replication), and the fault (peer silent, peer closed, server slow).

**Finding 3a, substantive: `timeout == 0` erases the user's `socketTimeout`** (`PgConnection.java:1384`).
- `setNetworkTimeout(null, 0)` sets `SO_TIMEOUT` to 0, which means infinite.
- Before the change, with `socketTimeout=10`, `isValid(0)` on a silent peer failed after 10 s. Now it blocks forever.
- `IsValidTest` calls `isValid(0)` in every test, so this is the commonly used value.
- Request: when `timeout == 0`, leave the network timeout untouched. Add a test for `isValid(0)` with `socketTimeout` set.
- If declined, this is a regression: an infinite hang in exactly the scenario #1556 is about.

**Finding 3b, substantive: limits are not derived from each other** (`PgConnection.java:1384`).
- Users set the other limit, `socketTimeout`, in `ConnectionFactoryImpl.java:97-99` or with `setNetworkTimeout`.
- If `socketTimeout` (5 s) is below `isValid(30)`, the call now waits up to 30 s instead of failing at 5 s. The user's tighter limit no longer fires first.
- Request: derive the effective value: `saved == 0 ? timeout*1000 : min(saved, timeout*1000)`, and none at all for `timeout == 0` as in 3a. Add a test with `socketTimeout` below `timeout`.

**Finding 3c, substantive: `int` overflow** (`PgConnection.java:1384`).
- For `timeout > 2147483`, `timeout * 1000` is negative.
- `setNetworkTimeout` then throws `INVALID_PARAMETER_VALUE`, which is caught, so `isValid` returns `false` on a healthy connection. Before the change it returned `true`.
- Request: clamp the value, e.g. `(int) Math.min(Integer.MAX_VALUE, timeout * 1000L)`. Add a boundary test at `Integer.MAX_VALUE`, alongside the existing invalid partition `timeout < 0`.

**Finding 3d, substantive: `SecurityException` escapes** (`PgConnection.java:1384`, `:1398`).
- `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`PgConnection.java:1578-1581`).
- Under a SecurityManager that does not grant it, `isValid` now throws an unchecked `SecurityException`. That is not caught by `catch (SQLException)`. Before the change, `isValid` worked there.
- Request: set the socket timeout through `queryExecutor` directly, as `PGStream.hasMessagePending` does at `PGStream.java:132-139`, or catch `SecurityException` and fall back to the old path.

**Finding 3e, taste: the timeout now closes the connection.**
- The socket timeout and the query timeout are both `timeout` seconds and start almost together.
- On a slow but live server, `SocketTimeoutException` can win the race. It is an `IOException`, so `QueryExecutorImpl` calls `abort()` (`QueryExecutorImpl.java:334-335`) and the connection is closed. Before the change, the cancel produced 57014, `isValid` returned `false`, and the connection stayed open.
- A pool discards the connection either way. Setting the socket timeout a little above the query timeout would keep the old outcome for a slow server and still bound a dead one.

**Per-read bound.** `SO_TIMEOUT` bounds each blocking read, not the whole call. The empty query's reply arrives in one burst, so the title's claim holds in practice.

**Negative control.** The existing tests (`testIsValid`, `testTransactionState`, the `AutoRollbackTestSuite` `isValid(4)` checks, `ReplicationConnectionTest`) are the live-connection control. None of them pins the restored timeout (item 2).

### Item 3a: level, placement, and the environment
The behavior needs a socket, so a server-backed test is owed rather than an in-process one. The tests requested above belong in the existing `IsValidTest` and `ReplicationConnectionTest`, which share the `BaseTest4` fixture; no new class is needed. A proxy helper exists in `SocksProxyTest` and could be reused. None beyond item 2.

### Item 4: names by content, not by position
None. The change adds no names, messages, or case ids that refer to things by position.

### Item 5: the failure report
None. The change adds no assertions. The tests requested in item 2 should use `assertEquals` for the restored timeout and print the elapsed time.

### Item 6: what the writer says it verified
Neither a red run on the base commit nor a mutation verdict is stated. The PR description says the change was "never tested". Commit 198701f ("Add a try/catch to succeed tests") suggests the existing suite was run, but that is a consistency check, not evidence that a test can fail.

### Item 7: siblings of the change
- `PGStream.hasMessagePending` (`PGStream.java:132-139`) uses the same save/set/restore pattern on `SO_TIMEOUT`. It sets an explicit 1 ms and works on the stream directly, so neither the 0 nor the SecurityManager defect applies there.
- There are no callers of `isValid(` in `pgjdbc/src/main`.
- Docs: `README.md:138` and `docs/documentation/*/connect.md` describe `socketTimeout` as the read timeout and do not mention `isValid`. None of them states the old behavior as current.

None.

### Item 8: cases added at one site
`isValid(int)` has 4 commits: 1f01e87 adds the fix, 11b1f3f fixes style, and 198701f and 0e1f482 move the restore. Each later commit reshapes the same single fix; none adds another input case to a decision. None.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for a silent peer, the replication branch, or the timeout restore | Substantive | `IsValidTest.java` | 2 |
| `isValid(0)` sets `SO_TIMEOUT` to 0 (infinite), erasing `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| A user's `socketTimeout` below `timeout` is raised, not respected | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows for `timeout > 2147483`, so a healthy connection reports invalid | Substantive | `PgConnection.java:1384` | 3 |
| `SecurityException` from `setNetworkTimeout` escapes `isValid` | Substantive | `PgConnection.java:1384` | 3 |
| Equal socket and query timeouts race, so a slow server gets its connection closed | Taste | `PgConnection.java:1384` | 3 |
| `savedNetworkTimeOut` casing differs from `getNetworkTimeout` | Taste | `PgConnection.java:1382` | 1 |

I could not do one check: the review rules forbid running tests, so none of these behaviors was run. They come from reading the code paths cited above.
