Checks are done; writing the report.

# Final review: `8495127..HEAD` (issue #1556, `isValid()` bounded by `timeout`)

**Inputs used.** The diff is one hunk in `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`, `isValid(int)` at lines 1371–1406. The merge commit `dd4d98f` adds nothing to the net diff. The task statement is the PR description. The commit messages are "Ensure isValid() will not last more than timeout seconds even if the underlying socket is broken (issue #1556)" plus three follow-up commits. No test class was changed. There is no previous report. Drift script output: `PgConnection.isValid(int) @1373: code-changed, no-comment`.

## Item 1: comments consistent with the code and with each other

- **No comments were added or changed.** `isValid(int)` has no doc comment of its own (`@Override`), so no existing sentence went stale.
- **Expressions with no comment that a reader would misread (substantive).**
  - Line 1384: `setNetworkTimeout(null, timeout * 1000)` sits next to the existing `setQueryTimeout(timeout)` at line 1392. Nothing says why a socket timeout is needed on top of the query timeout. The reason is that the query timeout works by sending a cancel request, and that does nothing on a broken socket. A reader will take one of the two as redundant and delete it.
  - The same line also silently relies on `timeout == 0` meaning "infinite" in both APIs.
  - **Request:** a comment at line 1384 saying that the socket timeout bounds the read when a cancel request cannot reach the server, and what `0` means.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| `isValid(t)` returns within about `t` seconds when the socket is broken or the server does not answer (commit `1f01e87`, PR title) | **none** |
| `isValid(0)` still waits with no limit (JDBC contract, unchanged) | `IsValidTest.testIsValid` calls `isValid(0)` only on a healthy connection and a closed one |
| The network timeout the caller set before `isValid` is restored afterwards (commit `0e1f482`, "manages … properly get/setNetworkTimeout()") | **none** |

- **The central claim has no test (substantive).** `IsValidTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc4/IsValidTest.java`) has `testIsValid`, `testTransactionState` and `testIsValidRemoteClose`. None of them makes the server stop answering. **Request:** a test in `IsValidTest` that:
  - stalls the backend, for example with `pg_sleep` in another session holding a lock that the check needs, or with a TCP proxy that stops forwarding;
  - asserts that `isValid(1)` returns `false` within a bound, using `assertTrue("elapsed " + ms, ms < …)` or similar;
  - checks with a second `assertEquals(saved, con.getNetworkTimeout())` that the earlier network timeout survives a successful call.
- **No out-of-scope hunks, and no commands added.**

## Item 3: boundaries, partitions, and the negative control

1. **Overflow on large `timeout` (substantive).** `timeout * 1000` (line 1384) overflows when `timeout > 2_147_483`. A negative product makes `setNetworkTimeout` throw `INVALID_PARAMETER_VALUE` (line 1573). The outer `catch (SQLException)` turns that into `return false`, so a healthy connection is reported as invalid. On the base commit the same call returned `true`.
   - **Request:** clamp the product, for example `(int) Math.min((long) timeout * 1000, Integer.MAX_VALUE)`, and add a boundary test with `isValid(Integer.MAX_VALUE)`.
2. **The caller's existing network timeout is overridden (substantive).** `isValid` replaces whatever network timeout the caller set:
   - With `setNetworkTimeout(x, 5000)` followed by `isValid(0)`, the socket timeout becomes 0 (infinite) for the duration of the check. On the base commit the caller's 5 s bounded that hang, so the change makes `isValid(0)` *less* bounded than before.
   - `isValid(60)` likewise widens a 5 s user limit to 60 s.

   **Request:** derive one limit from the other. Use the smaller of the caller's timeout and `timeout * 1000`, with 0 treated as infinity, and add a test for `isValid(0)` with a preset network timeout. This is the limits check in item 3: the outer limit fixed elsewhere (the caller's `setNetworkTimeout` / `socketTimeout`) and the new one.
3. **The query timeout and the socket timeout are set to the same value (substantive).** `setQueryTimeout(timeout)` (line 1392) and the socket timeout (line 1384) fire at the same instant.
   - When the server is slow but reachable, the outcome is a race. If the cancel arrives first, the result is `57014` and the connection stays open. If `SocketTimeoutException` comes first, `QueryExecutorImpl` calls `abort()` (`QueryExecutorImpl.java:334`, `:2428`) and the connection is closed.
   - On the base commit a slow server cost only the statement; now it can cost the connection.

   **Request:** say in the code which limit is meant to fire first and set the other from it (for example, socket timeout = query timeout + a margin), or accept the closure in a sentence.
4. **Time to fail and what is printed, old mechanism against new (substantive).**
   - **Broken socket.** The old code blocks in `receiveChar` with no limit and prints nothing. The new code fails after about `timeout`.
   - **Overrun.** `SO_TIMEOUT` bounds each read, not the whole call, so a server that trickles bytes can stretch the call to a multiple of `timeout`. Writes are not bounded at all. The PR's "will not last more than timeout seconds" therefore holds only for a peer that stops answering completely.
   - **Lost cause in the log.** After the timeout, `abort()` has closed the connection. The `finally` at line 1398 then calls `setNetworkTimeout`, which calls `checkClosed()` and throws "This connection has been closed". That exception replaces the `SocketTimeoutException`, so the FINE log at line 1404 records the closure, not the timeout.

   **Requests:**
   - Restore the timeout only when the connection is still open, or suppress the restore failure (`addSuppressed`) so that the original cause is the one logged.
   - Narrow the PR's claim to the case that holds.
5. **`SecurityManager` (substantive).** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (line 1580). Under a security manager without that permission, `isValid` now throws `SecurityException`, which is a runtime exception the `catch (SQLException)` does not catch. That behavior is new. **Request:** set the timeout through `queryExecutor.setNetworkTimeout` directly, bypassing the permission check for this internal use, or state and test the new requirement.
6. **Rule the bug broke (`test-authoring` §4).** The rule is "`isValid(t)` returns within `t`". Its axes are:
   - timeout `0` / positive / overflow-large;
   - peer healthy / slow / silent;
   - replication or regular connection;
   - caller's network timeout preset or not.

   Only "healthy, `t = 0`, regular" and "closed" are tested. The untested cases are the ones in points 1–3 above, plus a silent peer on a replication connection (`IDENTIFY_SYSTEM` path, which has no query timeout). No place records them as left untested.

## Item 3a: level, placement, and the environment

- **No new test exists, so the level and placement questions have nothing to apply to.**
- **Overflow and restore can be tested in the existing `IsValidTest`.** Points 1 and 2 above (overflow, preset timeout restored) are observable against the normal test server already used by `IsValidTest` and need no special infrastructure. They belong in that class.
- **The silent-peer test needs a stalled backend or a proxy.** If it uses a proxy that is not always available, it should skip with `assumeTrue` and a stated reason.

## Item 4: names by content, not by position

None. The change adds one local name, `savedNetworkTimeOut`, and no case ids or messages. Its spelling, `TimeOut`, differs from the code's `NetworkTimeout`; that is taste.

## Item 5: the failure report

None. No assertions were added. The existing `assertTrue(con.isValid(0))` in `IsValidTest` has no message, but it is unchanged.

## Item 6: what the writer says it verified

- **No evidence was given.** There is no red run on the base commit and no mutation verdict. The PR says "never tested". Commit `198701f` "Add a try/catch to succeed tests" suggests the existing suite was run, but no run is recorded that shows a test failing without the fix.

## Item 7: siblings of the change

- **Other save/set/restore sites of the socket timeout** (`git grep setSoTimeout|setNetworkTimeout`, 6 sites in `src/main`):
  - `PGStream.hasMessagePending` (`PGStream.java:132–139`), `QueryExecutorImpl.processNotifies` (`:716`, `:773`) and `V3ReplicationProtocol` (`:122–131`) each restore inside `finally` and check `isClosed()` before restoring (`setSocketTimeout`, `:771`). So the restore-after-abort problem from item 3, point 4 is specific to this change.
  - `ConnectionFactoryImpl:99` and `QueryExecutorBase:174` set the timeout once, on a new or cancel socket; the defect does not apply.
- **Same rule, other path:** the replication branch (`IDENTIFY_SYSTEM`, line 1385) never had a query timeout. The new socket timeout now covers it, but no test does (item 3, point 6).
- **Other `isValid` callers in tests:** `ReplicationConnectionTest` and `AutoRollbackTestSuite` call it on healthy connections only. Their behavior is unaffected unless a network timeout was preset.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No comment on why the socket timeout is set on top of the query timeout, or on what `0` means | Substantive | `PgConnection.java:1384` | 1 |
| No test that `isValid(t)` returns within `t` on a silent peer, or that the preset network timeout is restored | Substantive | `IsValidTest.java` | 2 |
| `timeout * 1000` overflows when `timeout > 2_147_483`, so a healthy connection is reported invalid | Substantive | `PgConnection.java:1384` | 3 |
| The caller's network timeout is overridden; `isValid(0)` becomes unbounded even where the caller had set a limit | Substantive | `PgConnection.java:1384` | 3 |
| Query timeout and socket timeout are equal, so a slow server can now get the connection closed | Substantive | `PgConnection.java:1384`, `:1392` | 3 |
| Restore in `finally` after `abort()` throws "connection closed", which replaces the timeout cause in the log; `SO_TIMEOUT` bounds each read, not the whole call | Substantive | `PgConnection.java:1398` | 3 |
| `isValid` now requires `SQLPermission("setNetworkTimeout")` and can throw an uncaught `SecurityException` | Substantive | `PgConnection.java:1384`, `:1580` | 3 |
| Untested axes of the rule: overflow, preset timeout, slow peer, silent replication connection | Substantive | `IsValidTest.java` | 3 |
| No red run or mutation evidence; the PR says "never tested" | Substantive | the PR description | 6 |
| `savedNetworkTimeOut` is spelled differently from the code's `NetworkTimeout` | Taste | `PgConnection.java:1382` | 4 |

I did not build the project or run its tests, as instructed, so the timing and race findings in item 3 come from reading `PgConnection`, `QueryExecutorImpl` and `PGStream`, not from a run.
