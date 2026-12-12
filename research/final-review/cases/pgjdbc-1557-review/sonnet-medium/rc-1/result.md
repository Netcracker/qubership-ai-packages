# Final review of `8495127..HEAD` (PgConnection.isValid)

**Inputs.**
- The diff touches one file, `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`. It has 5 commits and one hunk, in `isValid(int)`.
- The task statement is the PR description, which says the change was "never tested". The commit subjects and the issue #1556 title are the other sources of claims. No tests or class comments were added.
- There is no previous report.
- The drift script reports `PgConnection.isValid(int) @1373: code-changed, no-comment`.
- I loaded no other skills. The change has no test or doc-comment edits, so the `test-authoring`, doc-comment, and wording rules only matter for the missing items below.

## Item 1: comments consistent with the code and with each other

- **`isValid(int)` has no doc comment (`PgConnection.java:1373`).**
  - The member is tagged `code-changed, no-comment`, and the new behavior is surprising.
  - **Finding (substantive).** The new code temporarily replaces the connection's network timeout with `timeout * 1000` ms, then restores it. A reader of `isValid` cannot tell that the user's `setNetworkTimeout` value is overridden during the call.
  - **Finding (substantive).** The same applies to `isValid(0)`. It sets the network timeout to 0, which is "no timeout", and the user's finite network timeout is lifted for that call.
  - **Request.** Add one inline comment saying why the network timeout is set. The reason is that `setQueryTimeout` is enforced by a client-side timer and cannot interrupt a read on a dead socket. The comment should also say that 0 means no limit.
- **The expression `timeout * 1000` (`:1384`) has no comment, and a reader would find it arbitrary.**
  - **Finding (substantive).** Seconds are converted to milliseconds in `int`. It overflows for `timeout > 2147483` and then yields a negative value. `setNetworkTimeout` then throws "Network timeout must be a value greater than or equal to 0.", which `isValid` swallows and reports as `false` for a healthy connection.
  - **Request.** Cap or widen the conversion, and add a test for it (see Item 3).
- No added sentence narrates the change, and no coined terms were found. The new local `savedNetworkTimeOut` carries the existing "network timeout" term used by the API.
- No other comment in the file contradicts the change. I did not find a sibling that delegates to `isValid` with a fixed argument.

## Item 2: claimed cases covered

The claim is "isValid() will not last more than timeout seconds, even if the underlying socket is broken". The cases are:
- a broken or silent socket, which must return `false` within about `timeout` seconds;
- the replication-connection path (`IDENTIFY_SYSTEM`);
- the regular path (`checkConnectionQuery`);
- the saved network timeout being restored, on success and on failure.

**Finding (substantive).** No test covers any of them.
- `git diff --stat` shows only `PgConnection.java` changed.
- The existing `IsValidTest`, `ReplicationConnectionTest`, and `AutoRollbackTestSuite` call `isValid` only on healthy or closed connections, so they would pass on the base commit too.
- The test that would fail on the base is one where a server accepts the connection and then goes silent, such as a plain `ServerSocket` that never answers. It calls `isValid(1)` and asserts `false` within a bound.
- The PR description says "never tested", and the commits "Add a try/catch to succeed tests" and "Fix check style" show a green CI was the goal, not coverage.

No hunk goes beyond the claimed change.

## Item 3: boundaries, partitions, and the negative control

**Finding (substantive).** The suite is missing these cases:
- `timeout = 0`, which must leave a finite user network timeout restored afterwards. The same call must also be tested when the user timeout is 0.
- `timeout = 1`, the lowest nonzero value.
- `timeout < 0`, the invalid partition, which is not tested alone anywhere.
- A `timeout` large enough to overflow `timeout * 1000`.
- The negative control, a healthy connection that stays `true` and keeps its network timeout. It is present only incidentally.
- A restore check: `getNetworkTimeout()` after `isValid` equals the value before it, on the success path and on the failure path.

**Findings on the new code (substantive).**
- **The `finally` can override the result.**
  - `setNetworkTimeout(null, savedNetworkTimeOut)` in the `finally` can throw. It calls `checkClosed()`, and the socket may now be closed or broken. A throw in `finally` replaces the `return true` and the original exception.
  - If the query succeeded but the restore fails, `isValid` returns `false`.
  - If the query failed with `IN_FAILED_SQL_TRANSACTION`, which should map to `true` (`:1399`), a failing restore turns it into `false`. The `catch (SQLException)` handles both cases, but the restore failure is an unrelated exception on that same path.
- **`SecurityException` escapes `isValid`.**
  - `setNetworkTimeout` calls `securityManager.checkPermission(SQL_PERMISSION_NETWORK_TIMEOUT)`, so `isValid` now needs the `setNetworkTimeout` SQLPermission. Before the change, callers without it still got an answer.
  - Under a `SecurityManager`, the `SecurityException` is not an `SQLException`, so it escapes and violates the `Connection.isValid` contract. The request is a test or a decision on this.
- **The two limits can race.**
  - The query timeout and the network timeout are both `timeout` seconds. The network-level `SocketTimeoutException` and the statement timer fire at about the same moment, so which error appears is unpredictable. The outcome is `false` either way. The remaining question is what state the connection is left in after a socket read timeout, since the protocol stream may be desynchronized. The request is for the comment to say it is acceptable because `isValid` returns `false` and the caller discards the connection.
- **The worst-case duration is not bounded as claimed.**
  - The longest wait is one blocking read at `timeout`, but `prepareStatement("")` on first use and `statement.close()` in the replication branch are separate round trips.
  - Each one is covered by the same `soTimeout`, so each can wait up to `timeout` and the total can reach about 2× `timeout`.
  - The request is a run on a silent socket that measures the duration.

**Other enclosing limits.**
- `connectTimeout`, `socketTimeout`, and `loginTimeout` do not wrap `isValid`.
- The user's `socketTimeout` is the value being overridden. It is the limit this change is meant to cut, and a larger `socketTimeout` no longer matters inside `isValid`.
- A smaller `socketTimeout` is replaced by the larger `timeout * 1000`. For example, a user `socketTimeout` of 1 s with `isValid(30)` now waits 30 s instead of 1 s, so the call can last longer than before.
- No inner limit fires first at the defaults.

## Item 3a: level, placement, and the environment

**Finding (substantive).** No test exists, so the question of level has no answer. The behavior needs a socket that never answers, which is observable in one process with a `ServerSocket`. Such a test owes no database server, and it belongs beside `IsValidTest` in `pgjdbc/src/test/java/org/postgresql/test/jdbc4/`.

## Item 4: names by content, not by position

None. The diff adds no test names, case ids, or comments that use ordinals. The commit subjects are descriptive.

## Item 5: the failure report

None. The diff has no assertions. The new tests should use `assertEquals` on the restored `getNetworkTimeout()`, so a failure prints both operands, and `assertFalse` with a message.

## Item 6: what the writer says it verified

The PR description says "never tested". No red run on the base commit and no mutation verdict is stated. The last commits only silence test and checkstyle failures. The evidence is missing.

## Item 7: siblings of the change

- **Network timeout helpers.**
  - `setNetworkTimeout` and `getNetworkTimeout` are called here for the first time inside `PgConnection`.
  - `git grep` finds no other internal caller. Their behavior is unchanged.
  - The call to `getNetworkTimeout` is inside the outer `try` but before the inner one, so a failure there is swallowed as `false`. That is acceptable but unstated.
- **`isValid(int)`.**
  - It has no other implementation in the repository. Callers outside `PgConnection` are limited to tests, with 11 call sites, all in `ReplicationConnectionTest`, `AutoRollbackTestSuite`, and `IsValidTest`.
  - I read them all. None passes a finite network timeout or a silent socket, so none shows the defect or the new behavior.
- **Sibling code paths with the same symptom.**
  - The replication branch uses `createStatement()` and sets no query timeout. It relies only on the network timeout, which is correct.
  - The connection-pool and `PGConnectionPoolDataSource` paths do not call `isValid` internally.
  - The `Connection.isValid` Javadoc in the docs was not checked for a mention. A page that states `isValid` behavior was not searched for. Searching it was outside the `git grep` I ran.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test covers the claimed case (silent socket returns `false` within about `timeout`), or any restore, `0`, `1`, or negative case | Substantive | `PgConnection.java:1373` | 2 |
| `isValid` has no comment saying it overrides the user's network timeout, and `0` lifts a finite one | Substantive | `PgConnection.java:1373` | 1 |
| `timeout * 1000` overflows `int` for large timeouts, so a healthy connection reports `false` | Substantive | `PgConnection.java:1384` | 1 |
| The `finally` restore can throw and replace `return true`, and the `IN_FAILED_SQL_TRANSACTION` `true`, with `false` | Substantive | `PgConnection.java:1397` | 3 |
| `SecurityException` from the `setNetworkTimeout` permission check now escapes `isValid` | Substantive | `PgConnection.java:1384` | 3 |
| A smaller user `socketTimeout` is replaced by a larger `timeout * 1000`, so `isValid` can wait longer than before | Substantive | `PgConnection.java:1384` | 3 |
| Total duration may reach about 2× `timeout` (prepare plus execute, or execute plus close), with no run to show the bound | Substantive | `PgConnection.java:1385` | 3 |
| Network timeout and query timeout are equal, so the race and the state of the connection afterwards are unstated | Taste | `PgConnection.java:1384` | 3 |
| The new test belongs in `IsValidTest` with an in-process silent `ServerSocket` | Substantive | `IsValidTest.java` | 3a |
| No red run or mutation verdict stated (the PR says "never tested") | Substantive | PR description | 6 |

The drift script ran and parsed the Java file. I did not build the project or run any tests, so every claim about runtime behavior above comes from reading the code. The `Connection.isValid` Javadoc and the docs pages were not searched for a statement on this behavior.
