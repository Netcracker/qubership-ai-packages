## Final review: `8495127..HEAD`, `PgConnection.isValid(int)`

**Inputs and gaps.** The net diff is one hunk in `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:1373-1408`. The PR text is "Ensure isValid() will not last more than timeout seconds", and the PR says it was "never tested". The merge base was not handed over, so I read the diff from `8495127`, and no title/description-versus-hunks reading in the other direction was done. I ran the drift script. The doc-comment skill (`javadoc-authoring`) is not installed, and `isValid` has no Javadoc. I loaded `test-authoring` (read through §4) and did not read the whole `english-developer-style` skill. I ran no build and no tests.

### Item 1: comments consistent with the code and with each other
- The drift script lists one member, `isValid(int)@1373`, tagged `code-changed, no-comment`. It has no doc comment and none was added.
- **Substantive finding.** `PgConnection.java:1384` has `setNetworkTimeout(null, timeout * 1000)`. This line is non-obvious and has no comment. A reader will ask why `null` is passed (the executor is ignored, see `:1570`), why the previous value is restored, and why a network timeout is set on top of `setQueryTimeout`. The request is a comment that answers those questions. The answer to the second one is that a broken socket never returns, so the query timeout cannot fire.
- No narrating comments were added, and there are no new terms.

### Item 2: claimed cases covered
- **Claims:**
  - Task statement: `isValid()` returns within `timeout` seconds.
  - Commit `1f01e87`: this holds "even if the underlying socket is broken".
  - Commit `0e1f482`: the network timeout is managed "simply and properly".
- **Tests:** none. The change adds no test file, and `IsValidTest`, `ReplicationConnectionTest` and `AutoRollbackTestSuite` only call `isValid(0/3/4)` on healthy connections. No test uses a stalled socket. This is a **substantive** finding: the claimed case (a stalled socket returns false within the timeout) has no test.
- **Claimed other way round:** every hunk in the diff is the claimed change. The hunk does not touch the replication branch's behaviour beyond the same timeout wrapper.
- **No commands** are added or edited by the change.

### Item 3: boundaries, partitions, and the negative control
Substantive findings at `PgConnection.java:1384`:
- **`timeout == 0`.** The JDBC contract says 0 means no limit for the validity check. The code now calls `setNetworkTimeout(null, 0)`, which clears any `socketTimeout` the user configured. Before the change, `isValid(0)` was still bounded by `socketTimeout`. Now a stalled socket hangs forever, which is the opposite of the PR's goal. The request is to set the network timeout only when `timeout > 0`, and to add a test with `socketTimeout` set and `isValid(0)`.
- **Large `timeout`.** `timeout * 1000` overflows `int` for `timeout > 2147483`. The negative value makes `setNetworkTimeout` throw `PSQLException` (`:1573`), the outer `catch` swallows it, and `isValid` returns `false` for a healthy connection. The request is to clamp the product, for example with `Math.min` on a long, and to add a boundary test.
- **User-configured `socketTimeout` shorter than `timeout`.** The temporary value replaces a shorter user limit, so the call can run longer than the user's bound. The request is to use the smaller of the two, or to state the decision.
- **Overall limit.** `SO_TIMEOUT` bounds each blocking read, not the whole call. Several reads (the server-prepare and execute round-trips) can add up to more than `timeout`. The query timeout and the network timeout also fire at the same instant, which is a race. A test of a stalled socket would show how long the call really takes.
- **Control.** Nothing shows that a healthy connection still returns true and has its timeout restored afterwards. A test that asserts `getNetworkTimeout()` is unchanged after both a successful and a failed `isValid` is owed.
- **State restored in `finally`.** `setNetworkTimeout` in the `finally` (`:1398`) can throw: `checkClosed` fails if the connection died during validation, and a `SecurityManager` check or an `IOException` can also fail it. Its exception replaces the `return true` and, as an `SQLException`, is mapped to `false`. When the validation succeeded this is a wrong answer, and when it failed it hides the real cause from the `FINE` log. The request is to guard the restore.
- **Security manager.** `setNetworkTimeout` checks `SQLPermission("setNetworkTimeout")` (`:1578`). `isValid` now throws an unchecked `AccessControlException` where it never did. The request is to catch it, or to document it.

### Item 3a: level, placement, and the environment
The behaviour is observable in a single process with a local socket that never answers, so a small test is possible. It would go in `IsValidTest.java`, next to the existing `isValid` tests. None was added: **substantive**, as in Item 2.

### Item 4: names by content, not by position
None. No test or case names were added. The local variable `savedNetworkTimeOut` has an odd capital `O`, which is a taste point only.

### Item 5: the failure report
None. No assertions were added.

### Item 6: what the writer says it verified
No red run on the base commit and no mutation verdict is stated. The PR says it was never tested.

### Item 7: siblings of the change
- Other `isValid(int)` implementations: `git grep` finds only `PgConnection.isValid`, so there are none.
- The `replicationConnection` branch is covered by the same wrapper. Its `Statement` is not closed if `execute` throws, but that is old code. I list it as a note, not a finding.
- Documentation: `docs` mentions `isValid` only in past changelog entries. There is no current text that states the old behaviour. A changelog entry for the new behaviour is expected but not required.

### Item 8: cases added at one site
None. `isValid` has fewer than three changes in the range, and the change adds no case-by-case list.

### Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| `isValid(0)` clears the user's `socketTimeout` and can now hang forever | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows, so a healthy connection returns false | Substantive | `PgConnection.java:1384` | 3 |
| Restore in `finally` can throw and turn `true` into `false`, or hide the real cause | Substantive | `PgConnection.java:1398` | 3 |
| `AccessControlException` can now escape `isValid` under a security manager | Substantive | `PgConnection.java:1384` | 3 |
| A shorter user `socketTimeout` is overridden, and per-read timeouts do not bound the whole call | Substantive | `PgConnection.java:1384` | 3 |
| No test for the stalled-socket claim, for restoration of the timeout, or for the boundaries | Substantive | `IsValidTest.java` (absent) | 2, 3, 3a |
| `setNetworkTimeout(null, …)` and the save/restore are unexplained | Substantive | `PgConnection.java:1382-1398` | 1 |
| No red-run or mutation evidence stated | Substantive | change as a whole | 6 |
| `savedNetworkTimeOut` has an odd capital `O` | Taste | `PgConnection.java:1382` | 4 |
