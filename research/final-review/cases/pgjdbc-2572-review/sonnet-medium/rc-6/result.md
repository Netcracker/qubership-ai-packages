# Final review: `6e453aa..HEAD`

The task statement is the pull request description quoted in the request. There is no commit-message body beyond the subject lines, and the change adds no tests, so no test class comments exist. There is no previous report. I loaded the three skills under the given directory. I read `test-authoring` through §7 only (lines 1–539 of 987), which covers every section this form cites. The drift script ran. I changed no files and ran no build or tests.

## Item 1: comments consistent with the code and with each other

**Drift list.**
- `PGProperty @25` is tagged `code-changed, comment-unchanged`. This is the enum itself, whose class comment is unaffected by a new constant. `PGProperty.getName()` is tagged `comment-changed`, which looks like a parse artifact. I found no change to that member in the diff.
- `BaseDataSource.setConnectTimeout` is tagged `code-changed, comment-unchanged`. This is a parse artifact; the diff only inserts the new members after it.
- `enableSSL` is tagged `code-changed, no-comment`. It has no doc comment, so the inline comments are covered below.

**F1. Substantive: the `SSL_RESPONSE_TIMEOUT` Javadoc is garbled and incomplete (`PGProperty.java:675-678`).**
- "…not responding due to a failover without a timeout here, the client can wait forever" is two clauses joined with no connective. A reader has to parse it twice.
- "This timeout will be set before the request and reset after </p>" gives no object for "reset after". It also leaves out what the code does: it uses the lesser of this value and a non-zero `socketTimeout`, and it restores the previous socket timeout afterwards.
- The stray `</p>` and the missing unit make the first sentence not stand alone. The member's result is "how long the driver waits for the server's reply to the SSL request, in milliseconds".
- Request: a first sentence stating that result, with the unit. Then one sentence for the interaction with `socketTimeout`, and one for the value `0`. `0` currently has no documented meaning. In the code it is not "lesser of": `currentTimeout < 0` is never true, so `setSoTimeout(0)` removes the limit, even when `socketTimeout` is set. The commit says "use lesser of current socket timeout or sslresponse timeout", so the code and the comment disagree.

**F2. Substantive: the three documentation surfaces describe the property differently.**
- `README.md:121` says "Socket timeout waiting for a response from a request for SSL upgrade from the server."
- `connect.md:330` says "The timeout value in milliseconds that we wait for a response from the server after requesting the connection be upgraded to SSL."
- The `PGProperty` description string says "Time in milliseconds we wait for a response from the server after requesting SSL upgrade".
- Only `connect.md` carries the unit, and none gives the default `5000`, the `socketTimeout` interaction, or the meaning of `0`.
- The neighbouring `connectTimeout` and `socketTimeout` entries are in seconds. A reader of the README row will assume seconds.
- Request: put the unit, the default and the `socketTimeout` interaction in all three. Drop "we", which the style skill (§3) reserves for a team decision.
- Formatting, same finding: `connect.md:331-332` is indented with spaces where the surrounding entries use tabs. The README row at line 121 ends in a long run of trailing whitespace.

**F3. Substantive: the inline comment in `enableSSL` (`ConnectionFactoryImpl.java:538-541`) restates the code and narrates a design choice.**
- "if the current timeout is less than sslTimeout then use the smaller timeout" repeats the `if` below it.
- "We could do something tricky here to not set it in that case but this is pretty readable" is design chatter. It also uses "we", and `english-developer-style` §3 reserves that for a decision the team made.
- The comment omits the one fact a reader needs. A `currentTimeout` of `0` means no timeout, so that case must not win the `min`.
- Request: replace it with one sentence on that fact.
- Request: a comment on `setSoTimeout(currentTimeout)` at line 555 saying it restores the `socketTimeout` set at line 114 before the stream is handed on. Without one, a reader will find the line arbitrary.
- The same pair of lines gives `currentTimeout` the name of the old socket timeout, while `sslTimeout` is the new one. Both are plain code names, not coinages.

**F4. Substantive: the `BaseDataSource` Javadoc (`BaseDataSource.java:357-372`) is empty of content.**
- Both comments start with a blank ` *` line.
- `@return SSL ResponseTimeout` and `@param sslResponseTimeout ssl response timeout` restate the signature. Neither gives the unit, which is milliseconds where `connectTimeout` is seconds.
- The neighbouring `getConnectTimeout` and `setConnectTimeout` comments (`:340-354`) have the same weakness, but this change adds the new ones.
- Request: state the unit in `@return` and `@param`, and remove the blank first lines.

**Terms.** The added text uses "SSL upgrade". The base names this exchange `SSLRequest` (line 533, `FE=> SSLRequest`). "Upgrade" has no source in the code, but it is the ordinary protocol-level word for the step and I found no concept it conflicts with. That is taste, not a finding. I found no other coinage. `git grep` for `upgrade` at the base was not run, so the "no source in the code" claim rests on reading the diff context only.

## Item 2: claimed cases covered

Claims, from the task statement, the commit subjects, and the docs added:
1. The driver does not hang when the server never answers the SSL request.
2. The timeout applies only to the wait for the reply to the request.
3. The timeout is applied "temporarily". The previous value is restored afterwards.
4. The lesser of the current `socketTimeout` and `sslResponseTimeout` applies.
5. The default is 5000 ms.
6. The property is configurable by URL or `Properties`, and through `BaseDataSource`.
7. `sslmode=disable` and `sslmode=allow` send no request, so no timeout is set.

**F5. Substantive: none of these has a test.** The diff touches no file under `src/test`. A search of the tests for `sslResponse` and `SSL_RESPONSE` finds nothing, and no existing test mentions an SSL timeout.
- Claim 1: the red case is a listening socket that accepts and never replies. With `sslmode=require`, the connection should fail with a `PSQLException` after about `sslResponseTimeout`. It needs no PostgreSQL server, so it can be a small in-process test beside `ConnectTimeoutTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectTimeoutTest.java`, which already starts a fake listener). That is the item 3a request.
- Claim 3: assert the socket timeout after a successful `N` reply equals the configured `socketTimeout`, and `0` when none is configured.
- Claim 4: a fake peer that never replies, with `socketTimeout=1` (a second) and `sslResponseTimeout=5000`, should fail after about 1 s. The test name must not claim more than it asserts.
- Claims 5 and 6: `getSslResponseTimeout()` returns 5000 by default, and the setter round-trips. If the repository has a test that enumerates every `PGProperty` against the data source accessors or the docs, check that it passes. I did not run it.
- Claim 7: no test.
- Request: tests for the cases above, at least claims 1, 3 and 4.

**Claims read the other way.** I found no hunk that changes behavior beyond the claimed feature. The README row, the docs entry, the `PGProperty` constant and the data source accessors all belong to it. None.

**Commands.** None.

## Item 3: boundaries, partitions, negative control

**F6. Substantive: the input partitions are untested and one is wrong in the code.** The input is `sslResponseTimeout` and its interaction with `socketTimeout`.
- `0`: the code disables the timeout, and when `socketTimeout > 0` it silently removes that limit too. Either document `0` as "no timeout, overriding `socketTimeout`" or keep the smaller non-zero value. A test is owed either way.
- Negative: `setSoTimeout(-1)` throws `IllegalArgumentException`, which is not a `PSQLException`. Check whether `connectTimeout` or `socketTimeout` guards against this; I did not find a guard for the new property. Request: a case with `-1` that asserts the failure type, and the guard.
- Non-integer: `getInt` throws `PSQLException` with `INVALID_PARAMETER_VALUE`, which is the intended behavior. It is untested.
- Boundary between the two limits: `socketTimeout` of 1 s against `sslResponseTimeout` of 999, 1000 and 1001 ms. The `currentTimeout < sslTimeout` comparison is the line where a wrong operator is plausible.
- Negative control: `sslmode=disable` or `allow`, and a server that answers promptly, must stay green on the base commit. A suite that tests only the hang is what the form calls a missing control.
- Units: `getSoTimeout` returns milliseconds and the new property is in milliseconds, so the comparison is consistent. A test with `socketTimeout=1` pins that, because a seconds-versus-milliseconds slip is the likely bug.

**Pre-existing state.** None. The change reads no persisted state. A user who sets `socketTimeout` already reaches the new code, which is covered by the `socketTimeout` partition above.

**Mechanism replaced.** Not applicable: nothing is replaced.

**Other limits on the same work.** The enclosing limits are `connectTimeout` (applies to the connect, not to this read), `loginTimeout` (applies to the whole `openConnection`), and `socketTimeout` (handled in the code). Two cases follow.
- `loginTimeout` is not read in this path. If it is smaller than `sslResponseTimeout`, it must fire first, and I did not find where it is enforced. Request: confirm and test.
- With the default 5000 ms against the default `socketTimeout` of 0, the new limit fires first. That is the defaults case from `test-authoring` §4, and it is untested.

**Bug-fix rule (`test-authoring` §4).**
- The rule the change breaks is "a read the driver issues during connection setup does not block forever when the peer never answers".
- The axes are the setting (the new property against `socketTimeout`) and the path. This change fixes the SSL request path only. The GSS-encryption request path has the same defect and is item 7.

## Item 3a: level, placement, environment

None needed beyond F5: the behavior is observable in one process with a fake peer, so the owed test is a small one in `ConnectTimeoutTest` or its neighbour, sharing its fixture.

## Item 4: names by content

None. I checked the added Javadoc, the docs entry, and the inline comments for ordinals and position words. There are none.

## Item 5: the failure report

None. The change adds no assertions or parameterized cases, which is the reason for F5.

## Item 6: what the writer says it verified

The description and the commit subjects state no red run on the base commit and no mutation verdict, and the change carries no tests to run. The evidence is missing.

## Item 7: siblings of the change

**F7. Substantive: `enableGSSEncrypted` has the same defect and is not fixed or named.** `ConnectionFactoryImpl.java:466-471` sends `GSSENCRequest` and calls `pgStream.receiveChar()` with no timeout. A server that hangs on the SSL request will hang the same way here, and it runs first (`:162`). The task statement names SSL only. Request: either apply the same timeout in the same change, or name it as an open defect in a place `test-authoring` §4 lists, such as the commit message or the description. A hunk that fixes only one of two sibling paths is the shape the form asks to be named.

Other readers of the property: `enableSSL` is called once (line 168); `SSL_RESPONSE_TIMEOUT` is read once. `BaseDataSource` is the only accessor site, and `PGConnectionPoolDataSource` and the XA data source inherit from it.

**Set members.** A property was added to the set of connection properties. I searched `connectTimeout` and `socketTimeout` by name. The files that name both are `README.md` and `connect.md`, and both now list the new property. The `PGProperty` enum is the registry. I found no sentence that counts the properties.

## Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| `SSL_RESPONSE_TIMEOUT` Javadoc is garbled, has no unit, and omits the `socketTimeout` interaction and the meaning of `0` | Substantive | `PGProperty.java:675` | 1 |
| README, `connect.md`, and the description string describe the property three ways; none gives the default or the `socketTimeout` interaction | Substantive | `README.md:121`, `connect.md:330`, `PGProperty.java:681` | 1 |
| Inline comment restates the code, narrates a design choice, and misses the `0` case; the restoring line has no comment | Substantive | `ConnectionFactoryImpl.java:538` | 1 |
| `BaseDataSource` accessor Javadoc restates the signature and gives no unit | Substantive | `BaseDataSource.java:357` | 1 |
| No test covers the timeout, the `min` rule, the restore, the default, or the accessors | Substantive | `ConnectionFactoryImpl.java:535` | 2 |
| `0` and negative values, the boundary against `socketTimeout`, and the negative control are untested; `-1` throws `IllegalArgumentException` | Substantive | `ConnectionFactoryImpl.java:535-543` | 3 |
| `enableGSSEncrypted` has the same hang and is neither fixed nor named | Substantive | `ConnectionFactoryImpl.java:466` | 7 |
| "SSL upgrade" is the ordinary word where the code says `SSLRequest` | Taste | `PGProperty.java:678` | 1 |
| No red-on-base evidence is stated | Substantive | n/a | 6 |

I did not check whether `loginTimeout` is enforced in this path, and I did not run a test that enumerates `PGProperty` against the docs. Both are named above as items to confirm.
