I've read the diff, the drift output and the three skills, and I'm filing the report now. I didn't change any file, build the project or run any tests.

# Final review: `8495127..HEAD` (`PgConnection.isValid(int)`)

**Inputs**
- **Task statement:** the PR text, "Ensure isValid() will not last more than timeout seconds", with the note "never tested".
- **Previous report:** none.
- **Diff:** `PgConnection.java` only; the 5-commit range is one hunk in `isValid`.
- **Drift script:** `isValid(int) @1373: code-changed, no-comment`. `--history` lists `isValid` with 4 commits.
- **Owner skills loaded:** `test-authoring` and `english-developer-style`. `javadoc-authoring` and `change-description-authoring` are not installed, so those items file only what their own text states.
- **Read from `test-authoring`:** I read §§0–4 and part of §5 of 1027 lines and did not read §7 onward. The Item 5 finding below has no test code to check against, so it doesn't depend on that part.
- **Merge base:** I treated `8495127` as the PR's merge base, as the task gave it.

## Item 1: Comments consistent with the code and with each other

Finding (substantive): `PgConnection.java:1382-1399` adds no comment, and a reader would find these expressions arbitrary:
- `setNetworkTimeout(null, timeout * 1000)`: it doesn't say why a socket timeout is set when `setQueryTimeout(timeout)` already exists.
- The `finally` restore.
- The unit conversion from seconds to milliseconds.

The request is a comment that answers: why a network timeout as well as a query timeout, and why restore it.

- **The `isValid` doc comment:** `isValid` has none and inherits `Connection.isValid`, so nothing is made false.
- **Sibling comments:** the existing comment at `:1402` ("current transaction aborted") is still true.
- **Narrating comments:** none were added.
- **Terms:** the change coins none.
- **Name (taste):** `savedNetworkTimeOut` has a capital `O`, unlike `getNetworkTimeout`. Renaming it to `savedNetworkTimeout` matches the codebase.

## Item 2: Claimed cases covered

Claims come from the task statement, from commit 1f01e87 ("even if the underlying socket is broken (issue #1556)") and from the PR text.

| Claimed case | Test |
| --- | --- |
| `isValid(n>0)` returns within n seconds when the server or socket never answers | none |
| The same on the replication path (`IDENTIFY_SYSTEM`) | none |
| The previous network timeout is restored after `isValid` | none |
| `isValid` restores the timeout when the check throws (`finally`) | none |

The existing `IsValidTest` and `ReplicationConnectionTest` only call `isValid(0)` or `isValid(3)` on a healthy server, so they don't cover any of these. The reason for the design is the broken socket. The test that would fail if the design were replaced by "query timeout only" is a connection whose server stops answering, and none exists.

Finding (substantive): the cases above have no test. The request is a medium test that stalls the connection, for example through a TCP proxy that stops forwarding after connect. It asserts that `isValid(1)` returns `false` in about 1 s and that `getNetworkTimeout()` equals its earlier value afterwards.

**PR text, read over `8495127..HEAD`:**
- Finding (substantive), PR title/description "Ensure isValid() will not last more than timeout seconds": the diff sets a per-read socket timeout of `timeout*1000` ms. That bounds each blocking read, not the whole call. A write blocked on a full send buffer isn't bounded by `SO_TIMEOUT`, and several reads in sequence can each take almost the full timeout. For `timeout == 0` it removes any bound.
  - The task statement makes the same claim, so this is read as the task statement.
  - The request is to bound the whole call, or to narrow the claim to what the diff does.
  - If declined, the title overclaims.
- Taste: "just to just" is a typo.
- The description's "never tested" is true, and Item 6 files it.
- No hunk lies outside the claim.

**Commands the change tells someone to run:** none.

## Item 3: Boundaries, partitions, and the negative control

Item 8 did not take `isValid` over, because the member's changes are not a list of cases. The findings below stand under this item.

1. **Finding (substantive): int overflow in `timeout * 1000`** (`:1384`).
   - `isValid(Integer.MAX_VALUE)` gives `-1000`, so `setNetworkTimeout` throws "Network timeout must be a value greater than or equal to 0", the outer `catch` swallows it, and `isValid` returns `false` on a healthy connection. Before the change it returned `true`.
   - Other `timeout` values from 2147484 up wrap to arbitrary positive millisecond values. That can set a very short socket timeout, which closes a healthy connection (see item 3 below).
   - The request is `(int) Math.min((long) timeout * 1000, Integer.MAX_VALUE)`, plus a test at 0, 1, 2147483 (the largest value that does not overflow), 2147484, and `Integer.MAX_VALUE`.
2. **Finding (substantive): a user's own network timeout is overridden.**
   - Under `isValid(0)`, a connection with `setNetworkTimeout(null, 5000)` is switched to `0` (infinite) for the check.
   - Under `isValid(30)`, a 5 s user timeout is widened to 30 s.
   - Both let `isValid` last longer than the user's own limit. The request is `min` of the two where both are non-zero, and leaving the user's value alone when `timeout == 0`.
   - The negative control is `timeout == 0` with a non-zero saved timeout, asserting that the value in force during the call is unchanged.
3. **Finding (substantive): limits on the same work race.**
   - The check carries two limits. The query timeout is `setQueryTimeout(timeout)`, which sends a cancel at `timeout` seconds. The socket timeout is `timeout*1000` ms. They are equal.
   - At the defaults, the inner limit, the server-side cancel that leaves the connection usable, does not fire first. The two race.
   - The socket timeout closes the connection. The existing `NetworkTimeoutTest.testSetNetworkTimeoutEnforcement` asserts `conn.isClosed()` after an expiry.
   - So a slow but healthy server near the limit gets its connection closed by `isValid`. Before, it would have been cancelled and the connection kept.
   - The request is a socket timeout derived from the query timeout, for example `timeout + margin`. The test asserts that the query cancel fires first for a slow query and that the connection stays open.
   - The other limits are the user's network timeout (finding 2), the driver's `socketTimeout` property, and any pool-side deadline. I did not check how the pool-side limit reaches the driver.
4. **Finding (substantive): the `finally` restore can change the result.**
   - `setNetworkTimeout` calls `checkClosed()`, a `SecurityManager` check, and `setSoTimeout`. Any of them can throw `SQLException`, and after a socket timeout the connection is already closed.
   - If the check succeeded and the restore throws, the exception replaces the `return true`, and the outer `catch` returns `false`. A healthy connection is reported invalid.
   - The request is to restore outside the result path, to guard it with `isClosed()`, and to test restore failure.
5. **Finding (substantive): `SecurityException` escapes.**
   - Under a `SecurityManager` without `SQLPermission("setNetworkTimeout")`, `isValid` now throws an unchecked `SecurityException`. It is not an `SQLException`, so the `catch` does not take it.
   - Before the change, `isValid` needed no such permission. This is a behavior change and the PR doesn't mention it. The request is to handle it or to name it.
6. **Partitions with no evidence:**
   - `timeout == 0`.
   - The replication connection.
   - A failed transaction, where `IN_FAILED_SQL_TRANSACTION` returns `true`.
   - A connection that is already closed.
   - A broken socket.

   Where the change claims a partition, it has no case. The fresh-state question is not applicable: no persisted state is read.
7. **Taste: shared connection.** Setting the socket timeout mutates connection-wide state. Another thread running a query on the same `PgConnection` has its read timeout changed for the duration. `PGStream.hasMessagePending` does the same save and restore. I did not check whether it holds the query lock, and neither does this change. The request is to take the executor lock or to say why it is not needed.

## Item 3a: Level, placement, and the environment

Finding (substantive): there is no test at any level. The behavior needs a socket that stops answering, so a small in-process test can't observe it. A medium test with a stalling proxy is the smallest that can, and it should go in `IsValidTest` (jdbc4) next to the existing tests, using `TestUtil.openDB()`. The finding is that none exists. The CI job question is moot until a test exists.

## Item 4: Names by content, not by position

None. The change adds no test, case, or comment that refers to something by its position. Commit subjects such as "Fix check style" and "Add a try/catch to succeed tests" name nothing by position, but they say nothing about content either. Squash them. Taste.

## Item 5: The failure report

None. There is no assertion in the change. The existing `IsValidTest` and `ReplicationConnectionTest` assertions were not changed.

## Item 6: What the writer says it verified

The change carries no red run on the base commit and no mutation verdict. The PR says "never tested". The final commit message does not mention a run either. So the evidence that a test can fail is missing.

## Item 7: Siblings of the change

- **Call sites of the new code path:** `getNetworkTimeout` and `setNetworkTimeout` have these main-code callers outside `isValid`: the public `PgConnection` methods, `QueryExecutorBase`, and `PGStream.hasMessagePending`. The last one already saves and restores in a `try/finally`, and that code is the model here. `isValid` is called by main code nowhere else (`PSQLSavepoint.isValid` is an unrelated field).
- **Other readers of the same defect:** the replication path in the same method is covered by the same hunk. No other place issues a liveness query.
- **Texts stating the old behavior:** I searched the docs and `CHANGELOG.md` for `isValid` and for `NetworkTimeout` and found only changelog history, which is not a sibling. The `docs/` pages list no `isValid` timeout behavior.
- **Finding (substantive):** `CHANGELOG.md` has an empty `[Unreleased] / Fixed` section and the change adds no entry. The last entry added was PR #1467. The request is a line under `### Fixed`. Declining leaves a user-visible behavior change, including the close-on-timeout in finding 3, undocumented.

## Item 8: Cases added at one site

`isValid` has 4 changes in the range. The 4 changes are one fix and its follow-ups: the original change, check style, a `try/catch` for tests, and a simplified `get/setNetworkTimeout`. None adds a case to a decision, so the member has no pattern to name. The entry is `none` and no inputs were tried.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `timeout * 1000` overflows: `Integer.MAX_VALUE` makes a healthy connection invalid | Substantive | `PgConnection.java:1384` | 3 |
| User's own network timeout is overridden or widened, and `timeout == 0` removes it | Substantive | `PgConnection.java:1384` | 3 |
| Socket timeout equals query timeout, so the inner cancel does not fire first and the connection is closed | Substantive | `PgConnection.java:1384`, `:1393` | 3 |
| Failure in the `finally` restore turns a successful check into `false` | Substantive | `PgConnection.java:1398` | 3 |
| `SecurityException` escapes `isValid` where `isValid` needed no permission before | Substantive | `PgConnection.java:1384` | 3 |
| Whole-call bound claimed, only per-read bound made | Substantive | PR title "Ensure isValid() will not last more than timeout seconds" | 2 |
| No test for the broken-socket case, replication path, or restore | Substantive | `IsValidTest`, `ReplicationConnectionTest` | 2, 3a |
| No comment on the added `setNetworkTimeout` calls, `* 1000`, or `finally` | Substantive | `PgConnection.java:1382-1399` | 1 |
| No red run or mutation verdict stated | Substantive | PR text, commit messages | 6 |
| No `CHANGELOG.md` entry | Substantive | `CHANGELOG.md`, `[Unreleased] / Fixed` | 7 |
| Shared-connection mutation of the socket timeout, lock not taken or justified | Taste | `PgConnection.java:1384` | 3 |
| `savedNetworkTimeOut` capitalization | Taste | `PgConnection.java:1382` | 1 |
| Squash non-descriptive commits; "just to just" typo | Taste | commits 11b1f3f, 198701f; PR text | 2, 4 |

No check could not be done. The one check I left undone is the pool-side limit, described under finding 3. The drift script ran as given.
