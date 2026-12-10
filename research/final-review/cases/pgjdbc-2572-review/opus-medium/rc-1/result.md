# Final review of `6e453aaead..HEAD`: set a timeout on the reply to the SSL upgrade request

The change has no tests for what it claims, and two problems need fixing before merge:
- **Same hang elsewhere:** two other connection-setup reads can still wait forever.
- **Existing test weakened:** `LoginTimeoutTest.testTimeoutOccurs` now passes whether or not `loginTimeout` works.

I didn't change any files, build the project, or run its tests.

Inputs: the diff (6 commits, 5 files), the PR description you quoted, the commit messages, and the output of `comment-drift.py`:
- `SSL_RESPONSE_TIMEOUT` doc comment: comment-added
- `enableSSL`: code-changed, no-comment
- `get/setSslResponseTimeout`: comment-added
- `PGProperty` enum: code-changed, comment-unchanged
- `PGProperty.getName()`: comment-changed (only because a constant was added; nothing to report)
- `setConnectTimeout`: code-changed, comment-unchanged (only because the diff sits next to it; nothing to report)

There is no previous report.

## Item 1: comments consistent with the code and with each other

1. **`PGProperty.java:675-678`, doc comment of `SSL_RESPONSE_TIMEOUT` (substantive).**
   - **The text:** "After requesting an upgrade to SSL from the server there are reports of the server not responding due to a failover without a timeout here, the client can wait forever. This timeout will be set before the request and reset after".
   - **Hard to parse:** the first sentence is a comma splice, and "without a timeout here" reads as part of the failover. A reader has to parse it twice (`english-developer-style` §4).
   - **First sentence:** it gives a rationale instead of saying what the property is.
   - **Missing facts:** the unit (milliseconds), the default (5000), what `0` does (no limit, because `setSoTimeout(0)` means infinite), and that a smaller `socketTimeout` wins. The `if` at `ConnectionFactoryImpl.java:542` implements that last rule.
   - **"reset after":** it doesn't say what the value is reset to. Uses `will` for present behavior.
   - **Request:** "Timeout, in milliseconds, for the server's reply to the SSLRequest. Where `socketTimeout` is set and smaller, it applies instead. Zero waits without a limit. The socket timeout in effect before the request is restored once the reply arrives."
2. **`README.md:121` (substantive).**
   - **The problem:** the row says "Socket timeout …" with default `5000` and no unit. Its neighbors `connectTimeout`, `socketTimeout` and `loginTimeout` are all in seconds.
   - **Effect:** a reader who sets `sslResponseTimeout=5` meaning seconds gets a 5 ms timeout.
   - **Also:** the row ends in about 170 trailing spaces.
   - **Request:** state "in milliseconds" in the row and remove the padding.
3. **`docs/documentation/head/connect.md:330-332` (substantive).**
   - **Rendering:** the entry is indented with spaces and has no blank line after `= int`, unlike every neighbor (tab indent after a blank line). Markdown will likely run the description into the bullet line.
   - **Missing facts:** the default (5000), what `0` does, and that `socketTimeout` takes precedence when smaller (see item 3).
   - **Request:** match the neighbors' layout and add those three facts.
4. **`ConnectionFactoryImpl.java:539-541`, inline comment (substantive).**
   - **The text:** "if the current timeout is less than sslTimeout then use the smaller timeout. We could do something tricky here…"
   - **Problem:** the first half restates the `if`. The second half talks about an alternative nobody wrote. Neither part answers the question a reader actually has: why `currentTimeout > 0`?
   - **Request:** replace it with: "A current timeout of 0 means `socketTimeout` is not set; otherwise the smaller of `socketTimeout` and `sslResponseTimeout` applies."
5. **`PGProperty.java:681`, description string (taste).** "Time in milliseconds we wait…" — name the actor (the driver) instead of `we`. The same `we` appears at `connect.md:331`.
6. **`BaseDataSource.java:357-370` (taste).**
   - Both comments open with an empty line.
   - `@return SSL ResponseTimeout` mixes two spellings; the neighbors write `@return connect timeout`.
   - `set(properties,sslResponseTimeout)` has no space after the comma, unlike its neighbors.

New terms: none the change coins. "SSL upgrade" and "SSLRequest" both come from the protocol and the existing log lines.

The doc-comment review checklist (`javadoc-authoring`) could not be run; see the closing note.

## Item 2: claimed cases covered

| Claimed case (source) | Test |
| --- | --- |
| A server that never answers the SSLRequest makes the connection attempt fail after `sslResponseTimeout` (PR description, 27ef266) | none |
| The timeout is temporary: the previous socket timeout is restored after the reply (PR description: "sets the timeout temporarily") | none |
| The smaller of the current socket timeout and `sslResponseTimeout` applies (574b763) | none |
| The property can be set from the URL and the DataSource (27deb41) | `PGPropertyTest.testGetSetAllProperties`, `testDataSourceProperties` (they cover every property) |
| The constant is in sorted order (7f63448) | `PGPropertyTest.testSortOrder` |

**Finding (substantive):** the first three rows are the behavior the change exists for, and no test covers them. The request is in item 3a.

Commands the change tells someone to run: none. Hunks beyond the claim: none.

## Item 3: boundaries, partitions, and the negative control

1. **Values of `sslResponseTimeout` (substantive).**
   - **Untested values:**
     - `0`: disables the limit.
     - A negative value: `Socket.setSoTimeout` throws `IllegalArgumentException`. `tryConnect` rethrows it, and `openConnectionImpl` only catches `ConnectException`, `IOException` and `SQLException` (`:308`, `:322`, `:333`), so it is not turned into the usual connection error.
     - `socketTimeout` equal to `sslResponseTimeout`: the `<` boundary.
   - **Missing control:** a server that answers `N` or `S` still connects, with the socket timeout back at `socketTimeout × 1000` or `0`.
   - **Request:** a test for each value, plus a decision on negative values (reject with a `PSQLException` that names the property, or document what happens).
2. **Other limits on the same wait (substantive).**
   - **What wins:** `socketTimeout` wins whenever it is set and smaller (`:542`). `loginTimeout` (`Driver.java:705`) covers the whole connection attempt. Raising `sslResponseTimeout` past either one has no effect, and no doc says so.
   - **At the defaults:** `loginTimeout=0` and `socketTimeout=0`, so the 5 s timeout fires first. That matches the intent.
   - **Request:** state in `connect.md` and the doc comment that the smaller of `socketTimeout` and `sslResponseTimeout` applies, and that `loginTimeout` still bounds the whole attempt.
3. **Effect on an existing test (substantive).**
   - **The test:** `LoginTimeoutTest.testTimeoutOccurs` (`LoginTimeoutTest.java:133-168`) uses a server that accepts the connection and never answers. It sets `loginTimeout=5` and leaves `sslmode` unset. Unset means `PREFER` (`SslMode.java:70`), so the driver sends an SSLRequest.
   - **The race:** the new default of 5000 ms now races `loginTimeout` on that same hang. The test asserts only that more than 2500 ms passed, so it passes whichever timeout fires. It no longer shows that `loginTimeout` works.
   - **Request:** set `sslmode=disable` in that test, or set `sslResponseTimeout` well above `loginTimeout`.
4. **Failure time and message (taste).**
   - **Before:** with default settings, a hang on this read lasted forever, or until `loginTimeout`.
   - **After:** it fails after 5 s with "The connection attempt failed." The cause is a `SocketTimeoutException` that doesn't name `sslResponseTimeout`.
   - **Effect:** a user whose server takes more than 5 s to answer the SSLRequest can't tell which setting to raise.
   - **Suggestion:** have the error name the property.
5. **The rule the bug broke:** a read of a server reply during connection setup must have a time limit. Its other paths are the GSS encryption request and the TLS handshake; see item 7.

## Item 3a: level, placement, and the environment

**Finding (substantive):** you can observe this behavior on one machine without a PostgreSQL server. `LoginTimeoutTest.TimeoutHelper` (`LoginTimeoutTest.java:88-131`) already provides a server socket that accepts and never answers. The change adds no test that uses it.

The request is new tests beside `testTimeoutOccurs`, on that helper:
- **Timeout fires:** `sslmode=prefer`, `sslResponseTimeout=500`, `loginTimeout` unset. Expect an `SQLException` whose cause is a `SocketTimeoutException`, within a generous bound.
- **`socketTimeout` takes precedence:** `socketTimeout=1` with `sslResponseTimeout=60000` fails after about 1 s.
- **Zero means no limit:** `sslResponseTimeout=0` is still waiting when a short `loginTimeout` fires.

## Item 4: names by content, not by position

None. I checked the new constant, the accessor names, the property name and the doc entries; none refers to anything by position.

## Item 5: the failure report

None. The change adds no assertions. The existing tests it depends on (`PGPropertyTest`) are unchanged.

## Item 6: what the writer says it verified

**Finding (substantive):** neither the commit messages nor the PR description show a run where a test fails on the base commit, or a mutation result. With no behavior test (item 2), there is nothing to show failing.

## Item 7: siblings of the change

1. **GSS encryption request (substantive).**
   - **The code:** `enableGSSEncrypted`, `ConnectionFactoryImpl.java:465-470`.
   - **The problem:** it sends the GSSENCRequest and reads the reply with `pgStream.receiveChar()` and no temporary timeout. With `gssEncMode` set to `prefer` or `require`, the same host change makes it hang the same way.
   - **Request:** apply the same bound there, or list it as a known open problem in the PR.
2. **TLS handshake (substantive).**
   - **The problem:** after the server answers `S`, the timeout is restored *before* `MakeSSL.convert` (`:554` runs before `:577`). The TLS handshake then runs with the original timeout, which is unlimited by default. A host change between the `S` and the handshake hangs the same way.
   - **Request:** keep the shorter timeout through the handshake, or list it as a known open problem.
3. **CHANGELOG (substantive).**
   - **The problem:** `CHANGELOG.md` "Unreleased" lists neither the new property nor the new 5 s limit. Because `sslmode` defaults to `prefer`, every default connection gets the new limit.
   - **Request:** an "Added" entry that names `sslResponseTimeout` and its default.
4. **Other places that list connection properties:**
   - `README.md` and `connect.md` both list the new property.
   - `Driver.getPropertyInfo` and `PGPropertyTest` build their lists from the enum, so they need no change.
   - `V3ReplicationProtocol.java:124-133` uses the same "take the smaller timeout" pattern and handles `0` the same way, so it has no defect.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Doc comment is a comma splice and omits the unit, default, `0`, and `socketTimeout` precedence | Substantive | `PGProperty.java:675` | 1 |
| README row has no unit, while its neighbors are in seconds; trailing padding | Substantive | `README.md:121` | 1 |
| Docs entry breaks the list layout and omits the default, `0`, and precedence | Substantive | `connect.md:330` | 1 |
| Inline comment restates the `if` and doesn't explain `> 0` | Substantive | `ConnectionFactoryImpl.java:539` | 1 |
| `we` in the description string and docs | Taste | `PGProperty.java:681` | 1 |
| Accessor comments: blank first line, mixed spelling, missing space | Taste | `BaseDataSource.java:357` | 1 |
| No test for timeout firing, restore, or smaller-of-two rule | Substantive | `ConnectionFactoryImpl.java:535` | 2 |
| `0`, negative, and equal-to-`socketTimeout` values untested; negative not turned into a connection error | Substantive | `ConnectionFactoryImpl.java:545` | 3 |
| Precedence of `socketTimeout` and `loginTimeout` not documented | Substantive | `connect.md:330` | 3 |
| `testTimeoutOccurs` now passes whichever timeout fires | Substantive | `LoginTimeoutTest.java:133` | 3 |
| Timeout error doesn't name `sslResponseTimeout` | Taste | `ConnectionFactoryImpl.java:553` | 3 |
| No test on the existing never-answering socket helper | Substantive | `LoginTimeoutTest.java:88` | 3a |
| No failing-run or mutation evidence stated | Substantive | PR description | 6 |
| GSSENCRequest reply read has no timeout | Substantive | `ConnectionFactoryImpl.java:470` | 7 |
| TLS handshake runs after the timeout is restored | Substantive | `ConnectionFactoryImpl.java:554` | 7 |
| CHANGELOG has no entry for the new property and default | Substantive | `CHANGELOG.md:6` | 7 |

I couldn't run the doc-comment review checklist from `javadoc-authoring`, because that skill isn't among the provided copies and I was told to load no other copy.
