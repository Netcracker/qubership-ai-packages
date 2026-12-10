# Final review: `8495127..HEAD` (`PgConnection.isValid(int)`)

The change is one hunk in `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`, with no test, doc or comment edits. `comment-drift.py` reports one member, `PgConnection.isValid(int) @1373: code-changed, no-comment`.

Loaded skills: `test-authoring` (§§1–4 read, then lines 540–987 not read) and `english-developer-style`. `javadoc-authoring` is not in the supplied skills directory, so I applied Item 1 without its checklist.

Sources of claims, in place of an issue text:
- The PR description: "Ensure isValid() will not last more than timeout seconds. … never tested".
- The commit message: "even if the underlying socket is broken (issue #1556)".
- No test class comments exist, because no test was touched.

No previous report exists.

## Item 1: comments consistent with the code and with each other
`isValid(int)` is `code-changed, no-comment`, so there is no comment to contradict. The change adds no comment and no narration.

- The swapped `setNetworkTimeout(null, timeout * 1000)` / restore pair is an added expression a reader would find arbitrary. It has no comment saying why the socket timeout is overridden, why `null` is passed as the executor, or that `0` means no limit. Finding 1 (taste). Say the "why" in one sentence at the call.
- The existing `// "current transaction aborted"` comment is still true for the query path. Finding 3 shows the new `finally` can bypass it.
- No term is coined. `savedNetworkTimeOut` mixes `TimeOut` and `Timeout`, which the surrounding API spells `Timeout`. This is part of finding 1.

## Item 2: claimed cases covered
| Claimed case | Test |
| --- | --- |
| `isValid(timeout)` returns within `timeout` seconds when the socket is broken or the server is silent | **none** |
| `isValid` returns `true` on a healthy connection | `IsValidTest.testIsValid`, which passes `0`, not a positive timeout |
| The caller's network timeout is restored afterwards | **none** |
| A `timeout` of `0` | `IsValidTest.testIsValid` and `testTransactionState` pass `0`, but never check the network timeout |
| The replication connection path | `ReplicationConnectionTest` calls `isValid(3)` on a healthy connection only |

The PR text says "never tested", and the diff adds no test. The central claim, a bounded duration on a dead socket, has none. Finding 2 (substantive).

Reverse reading: every hunk serves the claim, so no unclaimed hunk.

## Item 3: boundaries, partitions, and the negative control
Findings 2 to 6 below. Rule broken: `isValid(timeout)` returns within `timeout` seconds, and leaves the connection as it found it. The rule's axes:
- **`timeout` value:** `0`, `1`, the largest value that fits `timeout * 1000`, one past it, and a negative value (`Invalid timeout`). Existing tests cover only `0` and the negative case implicitly.
- **Path:** the plain query path and the `replicationConnection` path.
- **Prior network timeout:** unset, smaller than `timeout`, larger than `timeout`.
- **Outcome:** query succeeds, query throws, and the restore throws.
- **Control:** a healthy connection with a positive timeout stays `true`, and the network timeout is unchanged afterwards.

**Limits on the same work.** The socket timeout set here bounds each read of the stream, not the whole call. `setQueryTimeout(timeout)` starts a timer that cancels the query, and cancelling opens a new connection with its own connect and socket timeouts. On a dead socket the overall duration can therefore exceed `timeout`. Prepare, parse and describe round trips are separate reads, each allowed `timeout` seconds. Nothing shows either limit firing first. Finding 2 asks for a run that measures it.

**Findings, in the order they are numbered in the index:**

- **Finding 3 (substantive), `PgConnection.java:1397-1399`.** `setNetworkTimeout(null, saved)` in `finally` can throw. `setNetworkTimeout` calls `checkClosed()` and wraps `IOException` in `PSQLException`. When the socket is broken, which is the case being fixed, the restore throws and replaces the result of the `try` block. A successful `return true` becomes `false`. An `IN_FAILED_SQL_TRANSACTION` exception from the query is replaced by the restore exception, so the "assume the connection is up" branch at `:1401` is skipped and `isValid` reports `false` for a usable connection. Request: restore without letting a failure mask the outcome, for example catch and log the restore failure, and test both orders.
- **Finding 4 (substantive), `PgConnection.java:1384`.**
  - `timeout * 1000` is `int` arithmetic and overflows for `timeout` above 2147483. The result goes negative, `setNetworkTimeout` throws `Network timeout must be a value greater than or equal to 0`, and `isValid` returns `false` on a healthy connection. Request: compute in `long` and clamp, with a boundary test at 2147483 and 2147484.
  - A `timeout` of `0` means "no limit" to `isValid`. The change sets the network timeout to `0`, which silently removes a smaller `socketTimeout` the user configured for the duration of the call. Request: apply the override only for `timeout > 0` (and probably only where it is shorter than the existing limit), with a test for each prior-timeout partition.
- **Finding 5 (substantive), `PgConnection.java:1384`.** `setNetworkTimeout` calls `System.getSecurityManager().checkPermission(SQLPermission("setNetworkTimeout"))`. `isValid` now throws a `SecurityException`, which is not a `SQLException` and is not caught, for any caller that lacks that permission. Previously `isValid` needed no such permission. Request: set the timeout on `queryExecutor` directly, as `PGStream` already does around its probe, or document and test the permission case.
- **Finding 6 (substantive), `PgConnection.java:1382`.** The timeout is changed on a shared stream, so a concurrent thread's query, which is where a pool calls `isValid` from, would run under the shortened timeout. Request: state the thread-safety assumption in a comment, or avoid mutating the shared setting.
- **Replication path.** The replication `Statement` is not closed on exception (pre-existing, and not part of this change). Item 3 asks only that the replication path be tested with the same timeout cases. It has none.

## Item 3a: level, placement, and the environment
The behavior needs a real socket that does not answer, so a server-side or fake-server test is the smallest level. `IsValidTest` (beside `testIsValid`) is the right home. `queryExecutor.getNetworkTimeout`/`setNetworkTimeout` are small enough to test the restore logic with a stubbed `QueryExecutor` in one process, which covers finding 3 and the prior-timeout partitions without a server. None of these exist. Finding 2.

## Item 4: names by content, not by position
`none`: no new names, comments or case ids refer by position.

## Item 5: the failure report
`none`: no assertion was added. The existing `testIsValid` uses `assertTrue(con.isValid(0))` on a boolean-returning method, which is acceptable.

## Item 6: what the writer says it verified
No red run and no mutation verdict. The PR description says "never tested". The suite has no test that could fail on the base commit, so this is a finding: finding 2.

## Item 7: siblings of the change
- Callers of `isValid(`: `IsValidTest`, `AutoRollbackTestSuite` (`isValid(4)` at `:227, :314, :317`), and `ReplicationConnectionTest` (`isValid(3)`). Seven call sites. I read them all. None asserts on duration or the network timeout, so none notices a regression either way.
- Other users of the same mechanism: `PGStream.java:132-139` saves, sets and restores the socket timeout around a probe, using `try/finally` on the stream, with no security-manager check, with no `checkClosed`, and with a restore that does not mask. Finding 3 and 5 can reuse that pattern rather than the `PgConnection` wrapper.
- Other docs: `docs/documentation/changelog.md` mentions `isValid` only in history entries. No page documents the timeout semantics, so none now says something different.

## Added instructions
No skill or instruction file was changed, so §2a does not apply.

## Findings index
| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| 1. Unexplained timeout override, and the `TimeOut` spelling | Taste | `PgConnection.java:1382-1384` | 1 |
| 2. No test of the claim: bounded duration on a dead socket, restore, replication path, and no red run | Substantive | `PgConnection.java:1373` | 2, 3, 3a, 6 |
| 3. The restore in `finally` can mask the result, turning `true` or the failed-transaction case into `false` | Substantive | `PgConnection.java:1397-1399` | 3 |
| 4. `timeout * 1000` overflows above 2147483, and `timeout` 0 clears a configured socket timeout | Substantive | `PgConnection.java:1384` | 3 |
| 5. `isValid` now requires the `setNetworkTimeout` permission and throws `SecurityException` without it | Substantive | `PgConnection.java:1384` | 3 |
| 6. The shared stream timeout is changed under a concurrent query | Substantive | `PgConnection.java:1382` | 3 |

Not checked: I did not build or run the code, so findings 3 to 5 come from reading the code and not from a run. The drift script covers one member, and I found no member it missed.
