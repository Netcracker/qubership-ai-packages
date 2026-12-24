# Final review: `8495127..HEAD` (`PgConnection.isValid(int)`)

**Inputs.** The diff is one hunk in `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`. It covers five commits: `1f01e87`, `dd4d98f` (a merge), `11b1f3f`, `198701f` and `0e1f482`. The task statement is the PR description: "Ensure isValid() will not last more than timeout seconds ... never tested". No PR title, merge base or previous report was handed over. The drift script reports only `PgConnection.isValid(int) @1373: code-changed, no-comment`.

I loaded `test-authoring` (read through line 538 of 987) and `english-developer-style`. The change adds no doc comments or tests. I did not load `javadoc-authoring`, `change-description-authoring` or `root-cause-fix`, because they are not installed in the skills directory. Findings cite only the text of the skills I did load.

## Item 1: comments consistent with the code and with each other
The drift script lists only `isValid(int) @1373`, tagged `code-changed, no-comment`. The method has no doc comment, and the inline comment `"current transaction aborted"...` is still true. No added comment narrates the change, and the change coins no terms.

**Finding (substantive).** `PgConnection.java:1382-1398` adds expressions that a reader would find arbitrary, and none has a comment.
- `setNetworkTimeout(null, timeout * 1000)`: the comment must say why `null` is passed for the executor (the parameter is unused, see line 1570) and why the socket timeout is set. The reason is that a broken socket blocks the query until the OS gives up, and `setQueryTimeout` does not bound that.
- The `finally` that restores the saved value needs a note on why restoring matters.
- If declined, the next reader will delete the apparently redundant `setNetworkTimeout` call.

**Taste.** `savedNetworkTimeOut` has a stray capital `O`. `savedNetworkTimeout` matches the `getNetworkTimeout` spelling.

## Item 2: claimed cases covered
The claim is: "isValid() will not last more than timeout seconds". Commit `1f01e87` adds "even if the underlying socket is broken".

| Claimed case | Test |
| --- | --- |
| A broken or unresponsive socket makes `isValid(n)` return `false` within about n seconds | none |
| The previous network timeout is restored after success | none |
| The previous network timeout is restored after failure | none |
| `timeout == 0` still means no limit | `IsValidTest:34` (`isValid(0)` is true) covers success only |
| The replication branch (`IDENTIFY_SYSTEM`) is bounded | none; `ReplicationConnectionTest:44,65` calls `isValid(3)` but never stalls the socket |

**Finding (substantive):** the headline claim and the "broken socket" claim have no test. The PR description itself says "never tested". If declined, the only behavior this change adds is unobserved and can regress silently.

The request is a small test in `IsValidTest`. It opens a `ServerSocket` that accepts and never answers, connects to it with the existing connection helpers, and asserts that `isValid(1)` returns `false` in a bounded time. The test name should say so. A second test should assert that `getNetworkTimeout()` is unchanged afterwards.

No hunk goes beyond the claimed change.

## Item 3: boundaries, partitions, and the negative control
The rule the change claims is: the call returns within `timeout` seconds, and the connection setting is unchanged afterwards.

**Finding 1 (substantive): `timeout * 1000` overflows.**
- For `timeout > 2147483` (about 24.8 days), `int` multiplication wraps negative.
- `setNetworkTimeout` then throws `PSQLException` ("Network timeout must be a value greater than or equal to 0", line 1573).
- That exception is caught by `catch (SQLException e)` and `isValid` returns `false` for a healthy connection.
- Before the change, `isValid(Integer.MAX_VALUE)` returned `true`. A caller using a large value as "effectively no limit" now gets `false`.
- The request is to clamp the value (`(int) Math.min(Integer.MAX_VALUE, timeout * 1000L)`) and to add a test with `isValid(Integer.MAX_VALUE)`.

**Finding 2 (substantive): the restore in `finally` can change the result.**
- `setNetworkTimeout` in the `finally` calls `checkClosed()` and can throw an `IOException`-derived `PSQLException`.
- On the success path (`return true`), a throw from the `finally` replaces the result, so a working connection is reported as invalid.
- On the failure path, it replaces the original exception, so the `IN_FAILED_SQL_TRANSACTION` check at line 1401 never sees the original `SQLException`. A connection that should return `true` returns `false`.
- The request is to guard the restore so it cannot replace the result, and to test the aborted-transaction case. `AutoRollbackTestSuite:312-317` is the nearest existing test.

**Finding 3 (substantive): the network timeout equals the query timeout.**
- Both are set to `timeout` seconds. For a slow but alive server, the socket timeout and the cancel-by-query-timeout race.
- When the socket timeout fires first, pgjdbc treats it as a fatal I/O error and the connection is dead. Before the change, the query-timeout cancel left the connection usable and only `isValid` returned `false`.
- The request is a socket timeout slightly above the query timeout, with a test over a server that answers just after `timeout`.

**Other limits on the same work.**
- A user-set `socketTimeout` smaller than `timeout * 1000` is raised for the duration of the call.
- The `finally` restores it.
- **Finding 4 (taste):** use `min(existing nonzero, timeout * 1000)`, if the user's own bound should win.

**Pre-existing state.** The call on an already closed connection returns `false` before the new code (line 1380). Under a `SecurityManager` without the `setNetworkTimeout` permission, `setNetworkTimeout` throws `SecurityException`, which the `catch (SQLException)` does not catch. This is a new failure mode for `isValid`. It is not tested and not mentioned.

**Negative control.** There is none. The other mode is a healthy connection whose `isValid(n)` still returns `true` and restores the old timeout. `IsValidTest:34` covers `isValid(0)` only.

**Bug-fix rule and axes** (`test-authoring` §4): the rule is that a call must not last longer than `timeout`. The axes are the socket state (broken or responsive), `timeout == 0` against `timeout > 0`, the replication connection against the normal one, and the restore path. None of these is tested (see Item 2).

## Item 3a: level, placement, and the environment
**Finding (substantive).** The behavior is observable without a PostgreSQL server: a `ServerSocket` that never replies is enough, so the test needs no new CI job. If declined, the only available coverage is a server-backed test that cannot stall the socket. `IsValidTest` is the neighbor to extend. The existing helper there should supply the connection setup (`test-authoring` §9, "A new test goes beside the nearest existing test").

## Item 4: names by content, not by position
None. The change adds no tests, case ids or ordinal references.

## Item 5: the failure report
None. The change has no assertions. The new test should compare `isValid(...)` results with `assertFalse(message, ...)`/`assertEquals` on the restored timeout so that the report prints both operands.

## Item 6: what the writer says it verified
Neither a red run nor a mutation verdict is stated. The PR description says "never tested". **Finding (substantive):** the evidence is missing, and the commit history (`198701f` "Add a try/catch to succeed tests") shows that tests were adjusted until they passed. A test must be seen failing on `8495127` before the change counts as verified.

## Item 7: siblings of the change
- **Callers of `isValid`.** `git grep -n "isValid(" pgjdbc/src/main` finds only `PgConnection.isValid` and the unrelated `PSQLSavepoint.isValid` field. No other main-source caller exists.
- **Other readers of `getNetworkTimeout`/`setNetworkTimeout`.** Two call sites besides this change: the public methods in the same file at lines 1570-1595, and the `QueryExecutor` implementation they delegate to. That delegate is not read here.
- **Other users of the network timeout during `isValid`.** Other threads using the same connection see the changed timeout while `isValid` runs. This is not read further.
- **Docs.** `docs/documentation` mentions `isValid` only in old changelog entries, which are history. No text states the old behavior as current.
- **The open sibling:** `statement.close()` in the replication branch is not in a `finally`, so a failed `IDENTIFY_SYSTEM` leaks the statement. This predates the change and is not the change's defect.

## Item 8: cases added at one site
`--history` lists `isValid(int)`, with 4 commits (`1f01e87`, `11b1f3f`, `198701f`, `0e1f482`). The subjects are the original fix, a checkstyle fix, a try/catch to make tests pass and a simplification of that same mechanism. They refine one mechanism and do not add one more input case to a decision, so `none` (step 1).

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `timeout * 1000` overflows for `timeout > 2147483` and turns a healthy connection into `false` | Substantive | `PgConnection.java:1384` | 3 |
| The restore in `finally` can replace `return true` or the original exception (hiding `IN_FAILED_SQL_TRANSACTION`) | Substantive | `PgConnection.java:1397-1399` | 3 |
| The network timeout equals the query timeout, so the socket timeout can kill a connection that cancel would have kept | Substantive | `PgConnection.java:1384,1393` | 3 |
| The claim "will not last more than timeout seconds" (broken socket, restore, replication branch) has no test | Substantive | PR description, commit `1f01e87` | 2 |
| An in-process test with a silent `ServerSocket` is possible and absent | Substantive | `IsValidTest` | 3a |
| No red run or mutation evidence; PR says "never tested" | Substantive | PR description | 6 |
| New expressions (`null` executor, `* 1000`, the restore) carry no comment | Substantive | `PgConnection.java:1382-1398` | 1 |
| Missing `SecurityManager` permission turns into an uncaught `SecurityException` from `isValid` | Substantive | `PgConnection.java:1384` | 3 |
| No negative control (a healthy connection with a restored timeout) | Substantive | `IsValidTest` | 3 |
| A user's smaller `socketTimeout` is raised during the call | Taste | `PgConnection.java:1384` | 3 |
| `savedNetworkTimeOut` has a stray capital `O` | Taste | `PgConnection.java:1382` | 1 |

**Checks not done.** I did not read the `QueryExecutor` implementation of `setNetworkTimeout`, so the claim that a socket timeout makes the connection unusable rests on pgjdbc's general behavior. I ran neither the build nor the tests. The PR title and merge base were not handed over, so I did not check them or the claims-the-other-way reading. I read `test-authoring` only through line 538 of 987.
