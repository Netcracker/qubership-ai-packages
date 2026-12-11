# Final review: `8495127..HEAD` (pgjdbc, `PgConnection.isValid(int)`)

Skills loaded: `final-review`, `test-authoring` (first 538 of 987 lines read), and `english-developer-style`. `javadoc-authoring` is not among the three copies I was allowed to load, so item 1's doc-comment checklist could not be run (see the last line).

**Inputs.** The task statement is the PR description: "Ensure isValid() will not last more than timeout seconds. This PR is to just to give an idea how to fix issue #1556, but never tested". The PR title and merge base were not handed over, so the pull-request reading of item 2 was not done. The change is one file, `PgConnection.java`, +16/−10. There is no test and no comment in the diff.

The drift script reports one member: `PgConnection.isValid(int) @1373: code-changed, no-comment`. `--history` reports `isValid` with 4 commits (`1f01e87`, `11b1f3f`, `198701f`, `0e1f482`).

Item 6's finding applies to the whole change: the PR text says the change was never tested and no red run or mutation verdict is stated.

## Item 1: comments consistent with the code and with each other

- **Drift list:** the only entry is `isValid`, tagged `code-changed, no-comment`. It has no doc comment and no inline comment, so no comment can have drifted. No comment narrates the change. The doc-comment checklist was not run.
- **Finding, substantive (`PgConnection.java:1384`).** `setNetworkTimeout(null, timeout * 1000)` is an expression a competent reader finds arbitrary, and it has no comment. The method already bounds the query with `setQueryTimeout(timeout)`. The comment must answer two questions:
  1. Why is a socket read timeout needed on top of the query timeout?
  2. Why is the previous value restored in `finally`?
- **Terms the change introduces:** none. No comment or member name is added except the local `savedNetworkTimeOut`.
- **Taste:** `savedNetworkTimeOut` capitalizes `Out`, while the code base's accessors say `NetworkTimeout`. The commit subject "Manages simply and properly …" says nothing about the change. Expect both to be declined.

## Item 2: claimed cases covered

Claims come from the PR description, the commit subject `1f01e87` ("even if the underlying socket is broken (issue #1556)"), and `198701f` ("Add a try/catch to succeed tests").

| Claimed case | Test |
| --- | --- |
| `isValid(t)` returns within `t` seconds when the socket is broken, with no reply and no reset (#1556) | none |
| `isValid` returns `true` on a healthy connection | `IsValidTest.testIsValid` calls only `isValid(0)`, which exercises the new 0 ms path. Only the replication and auto-rollback tests call `isValid(3)` and `isValid(4)`. |
| The previous network timeout is restored afterwards | none |
| Tests "succeed" (`198701f`) | The diff adds no test. The commit message says tests failed without the catch, which points to an existing test, but the diff does not name it. |

- **Finding, substantive.** No test establishes the claim of the title. The change adds no test, and the PR text says so. The smallest level that observes it is in-process: a `ServerSocket` that accepts and never replies, a connection through it, then an `isValid(1)` call asserting `false` after at most about 1 s plus slack. That belongs in `IsValidTest` beside `testIsValid`.
- **Finding, substantive.** No test asserts that `getNetworkTimeout()` is unchanged after `isValid`. Nothing covers either exit: the success path, or the path where the query throws.
- **Reverse reading.** Every hunk is the claimed fix, so no unclaimed hunk is filed. The `198701f` try/catch was removed again by `0e1f482`, and the final diff carries no trace of it.

## Item 3: boundaries, partitions, and the negative control

The rule broken is "`isValid(t)` returns within `t` seconds". Its axes are the value of `t`, the connection's own socket timeout, and the replication versus the ordinary path.

- **Findings, substantive.** Each untested case below needs a test.
  - **`timeout == 0`** (`PgConnection.java:1384`). JDBC means "no timeout" here. `setNetworkTimeout(null, 0)` makes the socket block forever.
    - A connection created with `socketTimeout=30` previously failed a hung `isValid(0)` after 30 s.
    - It now never returns. This is a regression the change causes.
    - The request is to skip the `setNetworkTimeout` call, or to keep the saved value, when `timeout == 0`.
  - **Large `timeout`.** `timeout * 1000` overflows `int` above 2147483 (about 24.8 days) to a negative value. `setNetworkTimeout` then throws `PSQLException` ("Network timeout must be a value greater than or equal to 0."). The outer catch turns that into `false` for a healthy connection. Test `isValid(2147484)`, or clamp the value.
  - **Restore failure** (`:1398`). The `finally` calls `setNetworkTimeout`, which calls `checkClosed()` and can throw `PSQLException` when the stream failed. Commit `198701f` caught exactly this.
    - After the final restructure the exception escapes the `finally` into the outer `catch (SQLException)`. The original exception is replaced, so its FINE log line carries the restore failure instead of the cause.
    - Where the query succeeded, `return true` is replaced by `false`.
    - Test: a restore failure after a successful query. The expected outcome must be stated, since the reasonable answers are `true` or `false`.
  - **Security manager** (`PgConnection.java:1578`). `setNetworkTimeout` calls `checkPermission(SQLPermission("setNetworkTimeout"))`. A caller without the permission now gets an unchecked `AccessControlException` out of `isValid`, which never threw before. Name this partition, or guard it.
  - **Replication branch.** `IDENTIFY_SYSTEM` has no `setQueryTimeout`, so the network timeout is its only bound. It gets no test.
  - **No control and no other path.** No test sets a non-default `socketTimeout` and asserts it is restored. There is no healthy-connection control at a non-zero timeout.
- **Limits on the same work** (`socketTimeout`, `loginTimeout`, `setQueryTimeout`):
  - The socket timeout bounds a single read, not the whole call. `isValid` runs a parse, bind, and execute round trip and may read several messages. Each read can wait up to `timeout`, so the total can exceed `timeout`, and the title's claim still does not hold.
  - The query timeout set by `setQueryTimeout(timeout)` is a client-side timer that sends a cancel. It already exists and can fire at about the same moment.
  - The change adds no deadline over the whole call. The request is to derive the socket value from the remaining budget, or to say in a comment that the bound is per read.
- **Fresh install versus inherited state:** this item does not apply, because the change reads and replaces no persisted state.

## Item 3a: level, placement, and the environment

- The behavior is observable in one process with a local `ServerSocket`, but no such test exists, so this is a finding folded into item 2.
- `IsValidTest` (a `BaseTest4` test that needs a server) is the right class to hold it, so there is no copied fixture.
- The only tests that reach this code need a live server. A black-hole `ServerSocket` test needs none.

## Item 4: names by content, not by position

none. The change adds no names, ordinals, or case ids.

## Item 5: the failure report

none. The change adds no assertions. The existing `assertTrue(con.isValid(0))` in `IsValidTest.testIsValid` has no message, which is a boolean on a boolean-returning method and acceptable.

## Item 6: what the writer says it verified

The PR text says "never tested". The branch carries no red run on the base commit and no mutation verdict. The writer's own statement is the only evidence, and it says the opposite. Nothing was run for this review, as instructed.

## Item 7: siblings of the change

- **Call sites of `isValid(int)`:** `ReplicationConnectionTest.java:44,65`, `AutoRollbackTestSuite.java:227,312,316`, and `IsValidTest.java:34-100`. All pass 0, 3, or 4, and none has a socket timeout configured.
  - The replication tests cover the `IDENTIFY_SYSTEM` branch with `isValid(3)`. That is the only healthy-path run of the new code at a non-zero value.
  - There are no other main-source callers in the repository.
- **Sibling in the connection code:** `PgConnection.setNetworkTimeout` (`:1570`) and `getNetworkTimeout` (`:1591`) are reused unchanged. A pool or caller on another thread that also uses the connection sees the temporary network timeout for the duration of `isValid`. That is inherent in the design and worth one sentence in the comment.
- **Text that states the old behavior:** `git grep` finds no documentation of `isValid` timing. The changelog entry at `docs/documentation/changelog.md:874` is history, not a sibling. None.
- **Other paths for the symptom:** `PgStatement.setQueryTimeout` already bounds ordinary queries, and the symptom (hang on a dead socket) remains for the same pattern elsewhere. That is out of scope for this PR.

## Item 8: cases added at one site

`isValid` has 4 commits. The pattern step fails: the commits are one mechanism (save, set, restore the network timeout) revised four times.

- `1f01e87` added it.
- `11b1f3f` fixed style.
- `198701f` added a catch.
- `0e1f482` removed the catch and restructured.

No commit adds one more input to a decision. The result is `none`, with the property "the network timeout is restored on every exit" and no case list to try inputs against. The restore finding is filed under item 3.

## Findings index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| No test for the stated purpose (a hung socket) and none that the old timeout is restored | Substantive | `IsValidTest.java` (absent); `PgConnection.java:1373` | 2 |
| `isValid(0)` now sets an infinite network timeout, replacing the configured `socketTimeout` | Substantive | `PgConnection.java:1384` | 3 |
| `timeout * 1000` overflows above 2147483, so a healthy connection returns `false` | Substantive | `PgConnection.java:1384` | 3 |
| A failing restore in `finally` replaces the query result and the logged cause | Substantive | `PgConnection.java:1398` | 3 |
| Under a security manager, `isValid` now throws an unchecked `AccessControlException` | Substantive | `PgConnection.java:1384` | 3 |
| Socket timeout bounds one read, not the call, so "not more than `timeout` seconds" does not hold | Substantive | `PgConnection.java:1384` | 3 |
| No comment says why a network timeout is set on top of the query timeout and then restored | Substantive | `PgConnection.java:1384` | 1 |
| No red run or mutation verdict, and the PR text says "never tested" | Substantive | PR description | 6 |
| `savedNetworkTimeOut` casing; vague commit subject `0e1f482` | Taste | `PgConnection.java:1382` | 1 |

Checks not done: the PR title and the merge base were not handed over, so the pull-request reading of item 2 was skipped. The `javadoc-authoring` doc-comment checklist could not be run because that skill is not among the three allowed. The second half of `test-authoring` (lines 539–987) was not read. No build or test was run.
