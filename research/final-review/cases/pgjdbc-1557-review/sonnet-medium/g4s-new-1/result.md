**Final review of `8495127..HEAD` (4 commits plus the merge, all in `PgConnection.isValid(int)`)**

I loaded the three skills named in the task: `final-review`, `test-authoring`, `english-developer-style`. I did not load `javadoc-authoring`, `change-description-authoring` or `root-cause-fix`. They are not under the skills directory, so each item below files only what its own text states. I did not build the project or run any tests.

Inputs:
- **Diff:** one file, `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java`, +16/−10. No test, comment or doc changed.
- **Task statement:** the PR description, "Ensure isValid() will not last more than timeout seconds. … never tested".
- **Pull request title and merge base:** not handed over, so the pull-request reading of Item 2 is skipped. I read the description only as the task statement.
- **Drift script:** it lists `PgConnection.isValid(int) @1373: code-changed, no-comment`.
- **`--history`:** `isValid` has 4 commits, and the 3 after the first are fixups of the first.

### Item 1: Comments consistent with the code and with each other
none. `isValid` has no doc comment and the change adds no comment, so there is nothing to drift.
- The JDBC `Connection.isValid` Javadoc is inherited.
- The only sibling comment, `// "current transaction aborted"…`, is still true.
- No coined terms.
- Checked: the diff and the drift output.

Two expressions that carry no comment will be misread:
- **`setNetworkTimeout(null, timeout * 1000)` at `PgConnection.java:1384`.** The question a comment must answer is why the socket timeout is overridden here and restored in `finally`. A reader will also ask what `0` means, since it disables the socket timeout. This is a taste finding, because the substantive part is under Item 3.
- **The `null` executor argument.** The executor is unused (`/*not used*/` at `:1570`), so this is taste only.

### Item 2: Claimed cases covered
Claimed cases:
1. The task statement says `isValid(timeout)` does not last longer than `timeout` seconds.
2. Commit `1f01e87` adds "even if the underlying socket is broken".
3. Commit `0e1f482` says the previous network timeout is restored "simply and properly".

**Substantive.** No test covers any of them. The diff has no test files.
- The existing `IsValidTest` calls only `isValid(0)` against a healthy connection. It cannot fail on this change.
- The PR text says "never tested".
- The test that would fail on the base commit is `isValid(1)` on a connection whose server stops answering, asserting `false` within about 1 s plus a margin. That is the stalled-socket case from issue #1556.
- A second test should check that `getNetworkTimeout()` is unchanged after `isValid`, on both the success and the failure path.

Hunks no claim covers: none. Every hunk is the claimed fix.

### Item 3: Boundaries, partitions, and the negative control
**Substantive: boundary and control tests are missing.** The values that need cases are `0`, `1`, and the largest value for which `timeout * 1000` still fits in an `int`. The negative control is a healthy connection that still returns `true`, with the previous timeout restored. A non-zero `socketTimeout` configured beforehand is the other partition.

**Substantive: `isValid(0)` removes the user's `socketTimeout`.**
- `timeout == 0` means "no limit" in JDBC, and `setNetworkTimeout(null, 0)` at `:1384` disables the socket timeout.
- The `getNetworkTimeout` that is restored in `finally` is the user's `socketTimeout` property, read at `:1382`. With `socketTimeout=5`, the base code bounds a dead-socket `isValid(0)` at 5 s. The new code has no bound.
- On the stalled-socket fault, one read waits forever, because there is no timeout.
- Request: set the new socket timeout only when `timeout > 0`, and consider capping it at the existing non-zero value. Add the run: a stalled socket, `socketTimeout=5`, `isValid(0)`.

**Substantive: `timeout * 1000` overflows.** For `timeout > 2147483` the product is negative. `setNetworkTimeout` then throws "Network timeout must be a value greater than or equal to 0", which the outer `catch` turns into `false`. A healthy connection is reported invalid. Request: compute it in `long` and clamp it to `Integer.MAX_VALUE`.

**Substantive: the restore can change the result.** The `finally` at `:1397` calls `setNetworkTimeout`, which calls `checkClosed()` and the security check, and either can throw.
- After a socket failure the connection is already closed, so the restore throws a `PSQLException`. That replaces the original exception, which is the one the `IN_FAILED_SQL_TRANSACTION` check at `:1401` and the `FINE` log at `:1405` read. If the restore throws after `executeUpdate` has succeeded, `return true` is lost and the method returns `false`.
- Request: guard the restore, for example restore only if the connection is still open and swallow or suppress a restore failure.

**Substantive: `SecurityException` escapes.** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1578-1581`) and throws `SecurityException`, which is not an `SQLException`.
- Under a security manager without that grant, `isValid` used to work. It now throws, and it throws from `finally` too.
- Request: bypass the permission check by calling `queryExecutor.setNetworkTimeout` directly, since this is an internal use.

**Limits on the same work.** I read each limit in code and ran no cases.

| Limit | Where set | Fires on a stalled socket? |
| --- | --- | --- |
| Query timeout `setQueryTimeout(timeout)` | `:1393` | Only by cancelling over the same dead socket, so no |
| New socket timeout, equal to `timeout * 1000` ms | `:1384` | Yes, it ends the call |
| User `socketTimeout` | connection property | Replaced for the duration of the call |

- At the defaults the two limits are equal (`timeout` seconds). The query timer and the socket read race.
- The socket timeout does not fire first, so the "inner limit first" rule is met only by accident.
- Whichever fires, `isValid` returns `false` from the stalled socket. That makes the race harmless, so I file it as taste: derive the socket timeout from the query timeout plus a margin, or skip `setQueryTimeout` when the socket timeout is set.

Mechanism replaced: none (no loop or wait was swapped).

### Item 3a: Level, placement, and the environment
Item 3a is not satisfied. The behavior is observable in one process with a fake server socket that never answers, or with the existing `IsValidTest` plus a `ServerSocket` that accepts and stays silent. No such test exists. A change covered by no test is a finding. The request is to add the test beside `IsValidTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc4/IsValidTest.java`) and to reuse its `setUp` and `con`. There is nothing else to place or skip.

### Item 4: Names by content, not by position
none. The diff adds no test, case id, message or ordinal. The new local `savedNetworkTimeOut` is capitalised inconsistently (`TimeOut`), so it is a taste rename to `savedNetworkTimeout`.

### Item 5: The failure report
none. There is no assertion, so there is nothing to check.

### Item 6: What the writer says it verified
Neither a red run on the base commit nor a mutation verdict is stated. The PR text says "never tested", and no commit message mentions one. I did not run anything to supply it.

### Item 7: Siblings of the change
- **Callers of `isValid`.** `git grep -n 'isValid('` over `pgjdbc/src` shows one definition and only test callers (`IsValidTest`, `AutoRollbackTestSuite`, `ReplicationConnectionTest`). There are no production callers to check.
- **Other places that apply a timeout to a probe on the same socket.** The same stalled-socket defect could apply wherever the driver sends a probe with no socket timeout. `PGStream.java:132-139` already shows the save, set and restore pattern with a try/finally, which the new code should match.
- **Texts that state the old behavior.** I searched the docs for `isValid` and `1556`. The changelog hits are past releases, which are not siblings. There is no changelog entry for this fix. The repository keeps one, so the change should add the usual entry (taste).
- **Replication branch.** `statement.close()` at `:1389` is skipped when `execute` throws, so the statement leaks. This was not introduced by the change, so I do not file it.

### Item 8: Cases added at one site
- **`PgConnection.isValid(int)`: 4 changes**, so the screen reads it further.
  - Commits: `1f01e87`, `11b1f3f` (check style), `198701f` (adds a try/catch), `0e1f482` (get/set done properly).
  - Pattern: the three later commits only repair the first commit's own code, and none adds a new input case. No decision list was extended.
  - Property: none, so no inputs were tried and this member is `none`.
- **Other members collected:** none, because `--history` lists one member.

### Findings index
| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| No test covers the claim that `isValid` returns within `timeout` seconds, and no red run is stated | Substantive | `PgConnection.java:1373-1408`, `IsValidTest` | 2, 3a, 6 |
| `isValid(0)` clears the user's non-zero `socketTimeout`, so a stalled socket is unbounded | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows for `timeout > 2147483` and turns a healthy connection into `false` | Substantive | `PgConnection.java:1384` | 3 |
| The restore in `finally` can throw after the connection closed and replaces the original exception or the `true` result | Substantive | `PgConnection.java:1397-1399` | 3 |
| `SecurityException` from the `setNetworkTimeout` permission check escapes `isValid` | Substantive | `PgConnection.java:1384`, `:1578-1581` | 3 |
| Boundary values (`0`, `1`, overflow edge) and the healthy-connection control are not tested | Substantive | `IsValidTest` | 3 |
| Query timeout and socket timeout are equal and race; derive one from the other | Taste | `PgConnection.java:1384`, `:1393` | 3 |
| The `0` meaning and the restore deserve a one-line comment | Taste | `PgConnection.java:1384` | 1 |
| `savedNetworkTimeOut` should be `savedNetworkTimeout`; no changelog entry | Taste | `PgConnection.java:1382` | 4, 7 |

The title and merge base of the pull request were not handed over, so the pull-request reading of Item 2 was not done. `comment-drift.py` ran normally, with no parse failures.
