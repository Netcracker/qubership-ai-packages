# Final review: `6e453aa..HEAD` (sslResponseTimeout)

The change adds no test. The two most serious findings:

- **`sslResponseTimeout=0` removes the `socketTimeout` limit.** With that setting, the driver waits forever for the SSLRequest answer, even when `socketTimeout` is set. On the base commit, `socketTimeout` bounded that wait.
- **The GSS encryption request can hang the same way.** `enableGSSEncrypted` sends GSSENCRequest and reads the answer with no timeout, and the change leaves it alone.

This is the first review of this change, so there is no earlier report to compare against. I loaded `test-authoring` and `english-developer-style`; `javadoc-authoring` is not among the provided skills. I ran the drift script (`comment-drift.py 6e453aa HEAD`). It tagged `PGProperty.getName()` as `comment-changed` and `BaseDataSource.setConnectTimeout(int)` as `code-changed, comment-unchanged`. Both are misattributions: the edited comment belongs to the new constant `SSL_RESPONSE_TIMEOUT`, and the new getter sits next to `setConnectTimeout`. I read the members that actually changed by hand.

## Item 1: comments consistent with the code and with each other

**1a. `PGProperty.java:676-677`, the comment on `SSL_RESPONSE_TIMEOUT`.**
- The first sentence is two clauses run together: "…not responding due to a failover without a timeout here, the client can wait forever." A reader has to read it twice to see where the first clause ends.
- The second sentence, "This timeout will be set before the request and reset after", is false for two inputs. When `socketTimeout` is smaller, the driver uses `socketTimeout` instead. When the value is 0, the driver waits with no limit at all.
- The comment is about history ("there are reports…") and does not say what the setting does.
- Requested text: "Time in milliseconds to wait for the server's answer to SSLRequest. When `socketTimeout` is set and smaller, that value is used instead. 0 means no limit."

**1b. `README.md:121` and `docs/documentation/head/connect.md:330-332`.**
- The README row gives no unit. The rows around it (`connectTimeout`, `socketTimeout`) are in seconds, so a reader who copies `10` from `socketTimeout` gets 10 ms, and every SSL connection fails.
- Neither page says that a smaller `socketTimeout` wins, or what 0 means.
- `connect.md` has no blank line after `= int` and indents with spaces where the entries around it use a tab. The description may therefore render as part of the bullet line.
- Request: put "milliseconds" in the README row, add the cap and the meaning of 0 to both pages, and match the layout of the neighboring entries.

**1c. `ConnectionFactoryImpl.java:538-540`, the inline comment.**
- It repeats what the `if` does and adds a sentence about an alternative design ("We could do something tricky…").
- The one thing a reader could get wrong goes unexplained: why `currentTimeout > 0` is checked.
- Request: replace the comment with one sentence: "A socket timeout of 0 means no limit, so it never replaces sslTimeout."

**1d. `BaseDataSource.java:357-372`, taste.** The `@return SSL ResponseTimeout` wording is garbled, and neither the getter's nor the setter's Javadoc gives the unit. I would write: "@return time in milliseconds to wait for the server's answer to SSLRequest." There is also a missing space in `set(properties,sslResponseTimeout)`.

**Terms:** the change coins none. "SSL upgrade" matches the existing log line "Upgraded to encrypted connection" and the protocol message `SSLRequest`.

## Item 2: claimed cases covered

The PR description and the commit messages claim these cases:

| Claimed case | Test |
| --- | --- |
| A server that never answers SSLRequest no longer hangs the connection; it fails after `sslResponseTimeout` (5000 ms by default) | **none** |
| The timeout is configurable through `sslResponseTimeout`, by URL and by DataSource (27deb41) | Bean get/set: `PGPropertyTest.testGetSetAllProperties` and `testDataSourceProperties`, which loop over every `PGProperty`. The value reaching `enableSSL`: **none** |
| The smaller of the socket timeout and `sslResponseTimeout` is used (574b763) | **none** |
| The socket timeout is restored after the answer ("reset after") | **none** |
| The property sorts in the right place (7f63448) | `PGPropertyTest.testSortOrder` |

No hunk goes beyond what is claimed, and the change documents no command for anyone to run.

**Finding (substantive):** the main fix, the minimum logic and the restore have no tests. A good fixture already exists: `LoginTimeoutTest.TimeoutHelper` (`LoginTimeoutTest.java:88`) runs a `ServerSocket` that accepts and never answers. Requested tests:
- `testSslResponseTimeoutOccurs`: `sslmode=require`, `sslResponseTimeout=500`. Assert the connection fails with a `SocketTimeoutException` cause, well before `loginTimeout`.
- A case with `socketTimeout=1` and `sslResponseTimeout=60000`. Assert it fails in about 1 s, not 60 s.

## Item 3: boundaries, partitions, and the negative control

**3a. Value 0 (substantive).** At `ConnectionFactoryImpl.java:541`, the condition `currentTimeout > 0 && currentTimeout < 0` is false, so `setSoTimeout(0)` runs.
- The SSLRequest wait becomes unbounded even when `socketTimeout=10` is set.
- On the base commit, `socketTimeout` bounded this read.
- So setting the new property to 0 brings back the reported hang, even for users who had protected themselves with `socketTimeout`.
- Request: when `sslResponseTimeout <= 0`, keep `currentTimeout`. Add a test with `socketTimeout=1` and `sslResponseTimeout=0` against the non-answering server, asserting it fails in about 1 s.

**3b. Other untested boundaries and invalid values (substantive).**
- A negative value makes `Socket.setSoTimeout` throw `IllegalArgumentException`. The connect loop does not catch it like the other connection errors (it catches only `IOException` and `SQLException`), and the docs do not say what a negative value does.
- `socketTimeout` equal to `sslResponseTimeout` has no case.
- Request: reject or clamp negative values with an error that names the property, and test negative, 0 and the equal case.

**3c. Missing negative control (substantive).** Nothing checks that a server which answers `S` or `N` promptly leaves the connection without a 5 s read timeout afterward. If the restore broke, every query longer than 5 s on a connection without `socketTimeout` would fail. Request: after a successful connection, assert `getSoTimeout()` is 0 (or equals the `socketTimeout` value).

**Defaults:** `sslmode` defaults to `prefer`, so the 5 s limit now applies to every default connection, which the PR description accepts. `sslmode=disable` and `sslmode=allow` return before the new code runs.

**Old mechanism against new:** the old one hung forever, or until `socketTimeout` or `loginTimeout`. The new one fails after at most 5 s with "The connection attempt failed." caused by "Read timed out". The message does not name `sslResponseTimeout`; that is taste.

**Other limits:**
- `loginTimeout` covers the whole connection. It is 0 by default, so the new limit fires first at the defaults. If a user sets `loginTimeout` below `sslResponseTimeout`, `loginTimeout` fires first, which is what they asked for.
- `socketTimeout` limits the same read, and the code already takes the minimum of the two. The only gap there is the missing documentation (1b).
- `connectTimeout` covers the TCP connect, a separate operation.

**The rule the bug broke:** every read the driver makes during the handshake must be bounded by a configured time limit. Untested axes: the value of `socketTimeout` (0, smaller, larger) and the 0 case (3a). The GSSENCRequest path is item 7.

## Item 3a: level, placement, and the environment

No test exists. The behavior shows up with a local `ServerSocket` and needs no PostgreSQL server. The new tests belong beside `LoginTimeoutTest` and should reuse `TimeoutHelper` (the request under item 2).

## Item 4: names by content, not by position

None. The added names, comments and docs do not refer to anything by position or number.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

The commits and the PR description show no failing run on the base commit and no mutation result. Nothing shows that a test can fail, because there is no test.

## Item 7: siblings of the change

**7a. `enableGSSEncrypted`, `ConnectionFactoryImpl.java:465-470` (substantive).**
- It sends GSSENCRequest and calls `pgStream.receiveChar()` with no temporary timeout.
- A server that stops answering hangs this read the same way under `gssEncMode=prefer` or `require`. Under the default `allow`, the request is not sent.
- Request: apply the same bounded read there, or record it as an open defect in the PR.

**7b. The SSL handshake (taste).** `MakeSSL.convert` (line 576) runs after the timeout is restored, so a server that stops answering during the TLS handshake still hangs when `socketTimeout=0`. The PR only claims the SSLRequest answer, so I can't tell whether this is in scope.

The new property is listed everywhere the other properties are listed: PGProperty, BaseDataSource, README, and `connect.md`. Nothing in the change counts the properties.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Run-on comment; "set before and reset after" is false for the cap and for 0 | Substantive | `PGProperty.java:676` | 1 |
| README row has no unit (neighbors are in seconds); docs miss the cap and 0; `connect.md` layout | Substantive | `README.md:121`, `connect.md:330` | 1 |
| Inline comment repeats the code and skips why `currentTimeout > 0` | Substantive | `ConnectionFactoryImpl.java:538` | 1 |
| DataSource Javadoc garbled and gives no unit | Taste | `BaseDataSource.java:357` | 1 |
| No test for the timeout, the minimum logic or the restore | Substantive | `ConnectionFactoryImpl.java:535` | 2 |
| `sslResponseTimeout=0` turns off an existing `socketTimeout` during SSLRequest | Substantive | `ConnectionFactoryImpl.java:541` | 3 |
| Negative value throws `IllegalArgumentException`; negative and equal cases untested | Substantive | `ConnectionFactoryImpl.java:545` | 3 |
| No control showing the read timeout is restored after a prompt answer | Substantive | `ConnectionFactoryImpl.java:554` | 3 |
| GSSENCRequest read has the same unbounded wait | Substantive | `ConnectionFactoryImpl.java:470` | 7 |
| TLS handshake after `S` is still unbounded when `socketTimeout=0` | Taste | `ConnectionFactoryImpl.java:576` | 7 |

I could not apply the `javadoc-authoring` checklist to the added Javadoc, because that skill is not among the three provided.
