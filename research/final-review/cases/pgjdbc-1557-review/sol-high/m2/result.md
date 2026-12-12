Reviewed `8495127fe0450f94923251f67ab8e2208319437f..0e1f482`. The patch adds a socket read timeout, but `isValid(1)` can still take longer than one second. It can also disable an existing network timeout or return `false` on a healthy connection when the seconds-to-milliseconds conversion overflows.

## 1. Comments consistent with the code and with each other

**none.** The drift script identified only `PgConnection.isValid(int)`, which has no local Javadoc. The existing inline comment about an aborted transaction still describes the branch that returns `true`. The diff adds no comments or terminology. [PgConnection.java](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1373)

## 2. Claimed cases covered

| Claimed behavior | Named coverage |
| --- | --- |
| Ordinary SQL validation finishes within a positive timeout, even when the socket stops responding | **None.** `IsValidTest.testIsValidRemoteClose()` terminates the backend and calls `isValid(0)`. `AutoRollbackTestSuite.run()`, with `continueMode=IS_VALID`, checks the result of `isValid(4)` without checking its duration. |
| Replication validation finishes within a positive timeout | **None.** `ReplicationConnectionTest.testIsValid()` checks a healthy connection. `testConnectionNotValidWhenSessionTerminated()` checks backend termination. Both pass `3` and assert only the boolean result. |
| Validation restores the configured network timeout when the connection remains open | **None.** `NetworkTimeoutTest.testSetNetworkTimeoutValid()` checks the public setter and getter without calling `isValid()`. |

**Add regressions for the deadline and restoration.** Use a peer that leaves the socket open and withholds its response, with a responsive peer as the control. Exercise ordinary and replication validation. Check restoration after success and after a SQL error that leaves the connection usable. The current tests would miss both a late return and a timeout left installed on the connection. This follows `test-authoring` §§1 and 4.

**Qualify the PR description’s deadline claim.** While the patch stands, replace “Ensure isValid() will not last more than timeout seconds” with “Apply a temporary socket read timeout during `isValid()`.” I treated both quoted lines as the description. The supplied base defines the review range. A separate PR title and target-branch merge base were unavailable.

## 3. Boundaries, partitions, and the negative control

The rule is that a positive validation timeout must bound the call, with `false` on expiry. JDBC uses zero for no validation-specific deadline and rejects negative values with `SQLException`. The relevant inputs are the timeout value, the existing network timeout, the validation mode, whether the peer makes progress, and whether the connection stays open. The existing healthy and explicitly closed cases provide controls for the boolean result. The findings below identify additional cases owed under `test-authoring` §4.

- **Bound the entire validation.** `setSoTimeout` applies to each blocking read. `processResults()` keeps reading until the response completes. A peer can send part of a reply before one second elapses, then delay the rest, and `isValid(1)` can exceed one second even if every read finishes within its own timeout. The setting also leaves writes unbounded. Use one deadline for both validation modes and test a response delivered in pieces. [PgConnection.java:1384](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1384) · [QueryExecutorImpl.java:1999](pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:1999)
- **Include cancellation in the same deadline.** The ordinary SQL path starts cancellation at the requested query timeout. If cancellation has started when the validation read fails, `killTimerTask()` can wait for it. The separate cancel socket uses `cancelSignalTimeout` for connect and read operations, each defaulting to 10 seconds. A cancel peer that accepts the packet and withholds EOF can therefore keep `isValid(1)` waiting roughly another 10 seconds. With `cancelSignalTimeout=0`, that read can wait indefinitely. Bound cancellation and cleanup by the remaining validation budget. Test the default, a cancel timeout just above the validation timeout, and zero. [PgStatement.java:978](pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java:978) · [QueryExecutorBase.java:172](pgjdbc/src/main/java/org/postgresql/core/QueryExecutorBase.java:172) · [PGProperty.java:276](pgjdbc/src/main/java/org/postgresql/PGProperty.java:276)
- **Preserve a tighter configured network timeout.** With `socketTimeout=1`, the base still times out a silent read during `isValid(0)`. The patch sets the socket timeout to zero, which can leave the call waiting indefinitely. `isValid(2)` likewise extends the existing one-second read limit. Preserve the configured limit and apply a tighter validation limit when requested. Test an initial one-second limit with validation values `0` and `2`, alongside the default socket timeout of zero. The same interaction applies to a limit set through `setNetworkTimeout()`. [PgConnection.java:1384](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1384) · [ConnectionFactoryImpl.java:96](pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:96)
- **Handle the full timeout range.** At `2_147_484` seconds, `timeout * 1000` overflows to a negative `int`. The setter rejects it and `isValid()` returns `false` before probing a healthy connection. Larger values can also wrap to small positive timeouts. Keep the deadline calculation in a wide type and bound the value passed to the socket. Test `-1`, `0`, `1`, `2_147_483`, `2_147_484`, and `Integer.MAX_VALUE` without waiting out the durations. [PgConnection.java:1384](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1384)
- **Keep validation independent of the public setter’s permission check.** A security policy that denies `SQLPermission("setNetworkTimeout")` makes the new internal call throw `SecurityException`, including for `isValid(0)` on a healthy connection. The base validation path never checks that permission. Use an internal operation for the temporary timeout and test validation under a policy that still denies the public setter. [PgConnection.java:1570](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1570)
- **Preserve the cause of validation failure.** On a peer disconnect, the executor aborts the connection and reports the I/O failure. The base returns `false` and logs that failure at `FINE`. At HEAD, the connection is already closed when `finally` calls the setter, so the log instead records “This connection has been closed.” Restore only on a usable connection, preserve the original failure if restoration also fails, and assert the logged cause in a disconnect case. [PgConnection.java:1398](pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1398) · [QueryExecutorImpl.java:334](pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:334)

## 3a. Level, placement, and the environment

**none.** The missing cases in items 2 and 3 belong beside `IsValidTest` and `ReplicationConnectionTest`. Conversion and timeout selection can be checked without waiting. The stalled-read and stalled-cancel cases need a controlled socket peer. Use the replication suite’s prerequisite checks when running the replication cases. [ReplicationTestSuite.java:34](pgjdbc/src/test/java/org/postgresql/replication/ReplicationTestSuite.java:34)

## 4. Names by content, not by position

**none.** The diff adds no test names, case IDs, comments, or assertion messages. The existing rollback case IDs identify their inputs.

## 5. The failure report

**none.** The diff adds no assertions. The missing deadline assertions are covered in item 2.

## 6. What the writer says it verified

**none.** The PR description says the proposal was never tested. The commit subject “Add a try/catch to succeed tests” provides neither a named regression that fails on the base nor a mutation verdict. This review was static and included both drift-script modes.

## 7. Siblings of the change

**none.** The ordinary and replication paths share the changed validation code, and pooled and XA connections delegate to it. The timeout getter and setter delegate through `QueryExecutorBase` to `PGStream`. The other direct `PGStream` use, `hasMessagePending()`, bounds a single peek and restores the setting. The published `socketTimeout` interaction is covered in item 3. [PGStream.java:117](pgjdbc/src/main/java/org/postgresql/core/PGStream.java:117)

## 8. Cases added at one site

**none.** History identified four commits touching `isValid(int)`. The hunks introduce temporary timeout handling, fix formatting, and revise exception handling. They do not repeatedly add input cases to one decision.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Deadline and restoration lack regression coverage | Substantive | `PgConnection.java:1382` | 2 |
| PR description overstates the timeout guarantee | Substantive | PR description, first line | 2 |
| Successive reads can exceed the validation deadline | Substantive | `PgConnection.java:1384`, `QueryExecutorImpl.java:1999` | 3 |
| Cancellation can hold the call past the deadline | Substantive | `PgStatement.java:978`, `QueryExecutorBase.java:172` | 3 |
| Validation can disable or extend an existing network timeout | Substantive | `PgConnection.java:1384` | 3 |
| Seconds-to-milliseconds conversion overflows | Substantive | `PgConnection.java:1384` | 3 |
| Validation acquires a new permission requirement | Substantive | `PgConnection.java:1384`, `PgConnection.java:1578` | 3 |
| Timeout restoration masks the original I/O failure | Substantive | `PgConnection.java:1398` | 3 |

The supplied skill directory lacked `javadoc-authoring`, and the diff contained no added or changed Javadoc to check against it.
