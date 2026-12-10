# Final review: `sslResponseTimeout` (6e453aa..HEAD)

**The fix does not work in the default configuration.** With `socketTimeout` unset, a server that never answers the SSL request still hangs the connection forever. Below are the details and the rest of the form.

Inputs used: the diff (6 commits, 5 files), the PR description quoted in the task, and the commit subjects. No previous report exists. I ran the drift script. I loaded `test-authoring` and `english-developer-style`. No `javadoc-authoring` copy was supplied, so I could not run its checklist.

## Item 1: comments consistent with the code and with each other

What the drift script found:
- `PGProperty @25` (`code-changed, comment-unchanged`): the enum comment is still true.
- `PGProperty.getName()` and `BaseDataSource.setConnectTimeout(int)`: false positives caused by lines shifting. The diff does not touch either one.

**F2. The `PGProperty.SSL_RESPONSE_TIMEOUT` doc comment is hard to parse and leaves out the contract.** (`PGProperty.java:675-677`)
- "…due to a failover without a timeout here, the client can wait forever" is a comma splice: a reader first attaches "without a timeout" to "failover". This is `english-developer-style` §4, *Unpack an over-compressed sentence*.
- The comment never says what the property is, what unit it uses, or what 0 means. "reset after" does not say what the timeout is reset to.
- Request: *"Time in milliseconds that the driver waits for the server's answer to an SSLRequest. When `socketTimeout` is set and shorter, the driver waits for `socketTimeout` instead. Zero means no limit. The original socket timeout is restored once the answer arrives."*

**F3. The inline comment above the clamp has two problems.** (`ConnectionFactoryImpl.java:538-540`)
- It says "if the current timeout is less than sslTimeout", but the code also requires `currentTimeout > 0`. Zero is less than 5000 and is excluded, and nothing tells the reader why.
- Its second sentence ("We could do something tricky here…") describes options the author did not take.
- Request: replace both with *"A socketTimeout of 0 means no limit, so only a positive socketTimeout shorter than sslResponseTimeout replaces it."*

**F4. The README row will be misread as seconds.** (`README.md:121`, `docs/documentation/head/connect.md:330-332`)
- The README row gives no unit. Its neighbours `loginTimeout`, `connectTimeout` and `socketTimeout` are all in seconds. A user who sets `sslResponseTimeout=5` expecting 5 seconds gets 5 ms.
- `connect.md` gives neither the default (5000) nor the meaning of 0. It also omits the "lesser of this and socketTimeout" rule that commit 574b763 claims.
- Request: put "milliseconds" in the README row, and add the default, the meaning of 0 and the `socketTimeout` interaction to `connect.md`.

Terms: "SSL upgrade" has a source at base ("Upgraded to encrypted connection", `ConnectionFactoryImpl.java:265`), so it is not a coined term. No other new terms.

## Item 2: claimed cases covered

| Claimed case | Test |
| --- | --- |
| A server that does not answer the SSLRequest causes a timeout, not a hang (PR description) | none, and the claim does not hold by default (see F1) |
| `sslResponseTimeout` can be set through the URL and DataSource (27deb41) | `PGPropertyTest.testGetSetAllProperties`, `testDataSourceProperties` (these cover every property generically) |
| The lesser of `socketTimeout` and `sslResponseTimeout` applies (574b763) | none |
| The original timeout is restored after the response ("reset after") | none |
| Property order (7f63448) | `PGPropertyTest.testSortOrder` |

**F5.** Three claimed cases have no test: the timeout firing, the lesser-of rule, and the restore. Request: one test for each, as described in Item 3a.

No unclaimed behaviour hunks. The change adds no commands.

## Item 3: boundaries, partitions, and the negative control

**F1 (main finding). In the default configuration the timeout never fires, and the connection still hangs.** (`ConnectionFactoryImpl.java:545`)
- The change sets the timeout with `pgStream.getSocket().setSoTimeout(sslTimeout)` and bypasses `PGStream.setNetworkTimeout` (`PGStream.java:743-746`). Only that method also calls `pgInput.setTimeoutRequested(milliseconds != 0)`.
- The default `socketTimeout` is 0, so `timeoutRequested` stays `false`.
- When the read times out, `VisibleBufferedInputStream.readMore` (`:165-171`) swallows the `SocketTimeoutException` and returns `true` with 0 bytes read. `ensureBytes` (`:127-132`) then loops and reads again.
- Result: with the default `sslmode=prefer`, `receiveChar()` keeps retrying every 5 s for ever. This is exactly the hang the PR describes.
- The change only has an effect when `socketTimeout` is above 5 s. In that case `timeoutRequested` is already true and the wait shrinks to 5 s.
- Request:
  - Use `pgStream.getNetworkTimeout()` and `pgStream.setNetworkTimeout(...)` for both the set and the restore.
  - Add the control pair: `socketTimeout=0`, which fails on the current code, and `socketTimeout` above `sslResponseTimeout`.

Old and new behaviour on the "server never answers" fault:

| `socketTimeout` | Base commit | This change |
| --- | --- | --- |
| 0 (default) | Never returns | Never returns |
| N s | Fails after N s with `SocketTimeoutException` | Fails after min(N s, 5 s) |

**F6. Boundaries and invalid values are untested and undocumented.**
- `sslResponseTimeout=0` means no limit (not documented).
- A negative value makes `Socket.setSoTimeout` throw `IllegalArgumentException`, which escapes connection setup as an unchecked exception.
- Neither the boundary 1 nor the case `socketTimeout == sslResponseTimeout` is tested.
- Request: decide what a negative value does (reject it with a `PSQLException` naming the property, or treat it as 0), and add cases for 0, a negative value, and equal timeouts.

**F7 (taste). Another limit can cut this one short.** `loginTimeout` (`Driver.java:705`) bounds the whole connect, so raising `sslResponseTimeout` beyond it has no effect. That is arguably the expected behaviour. One sentence in `connect.md` would make it explicit.

## Item 3a: level, placement, and the environment

**F8. No test exists, and none needs a server.** The behaviour can be observed in one process: an in-process `ServerSocket` that accepts the connection and never replies, connected with `sslmode=require` and a short `sslResponseTimeout`. The test asserts the connection fails within the bound, for both `socketTimeout=0` and `socketTimeout` set. A second case, where the server answers `N` with `sslmode=prefer`, asserts the socket timeout is restored. The new test belongs next to `SocketTimeoutTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/SocketTimeoutTest.java`) and should share its fixture.

## Item 4: names by content, not by position

None. I checked the new property, accessor, local-variable names and comments; none refers to anything by position.

## Item 5: the failure report

None. The change adds no assertions.

## Item 6: what the writer says it verified

None stated. The commits and the PR report no red run on the base commit and no mutation result. F1 suggests no failing case was ever run.

## Item 7: siblings of the change

**F9. GSS encryption negotiation has the same unbounded wait.** `enableGSSEncrypted` (`ConnectionFactoryImpl.java:465-470`) sends the GSSENCRequest and then calls `receiveChar()` with no timeout. A server swapped mid-connection hangs it the same way when `gssEncMode` is `prefer` or `require`.

Likewise, `MakeSSL.convert` (`:583`) runs the TLS handshake after the timeout has been restored, which is unbounded when `socketTimeout=0`.

Request: apply the same bounded wait to the GSS request, or name both paths as open defects in the PR description.

Other places that set `setSoTimeout` directly:
- `PGStream.java:201`: uses non-blocking reads, so it is not affected.
- `V3ReplicationProtocol.java:133`: outside this change's path, so I did not check it.

Property lists: the README and `connect.md` both got the new entry, and `PGPropertyTest` lists every property automatically. Nothing is missing.

## Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| F1: Timeout set on the raw socket skips `timeoutRequested`, so the default config still hangs | Substantive | `ConnectionFactoryImpl.java:545` | 3 |
| F2: Property doc comment is a comma splice with no unit, no meaning for 0, and an unclear "reset" | Substantive | `PGProperty.java:675` | 1 |
| F3: Clamp comment hides the `> 0` condition and describes options not taken | Substantive | `ConnectionFactoryImpl.java:538` | 1 |
| F4: README row has no unit next to seconds-valued neighbours; connect.md has no default or 0 rule | Substantive | `README.md:121`, `connect.md:330` | 1 |
| F5: Timeout firing, the lesser-of rule, and the restore have no tests | Substantive | `ConnectionFactoryImpl.java:535-554` | 2 |
| F6: Negative and zero values and the equal-timeouts boundary are not handled or tested | Substantive | `ConnectionFactoryImpl.java:535` | 3 |
| F7: `loginTimeout` can make the setting ineffective, which is not documented | Taste | `connect.md:330` | 3 |
| F8: No in-process test with a non-responding `ServerSocket` | Substantive | `SocketTimeoutTest.java` | 3a |
| F9: GSSENCRequest reply and TLS handshake are still unbounded | Substantive | `ConnectionFactoryImpl.java:470` | 7 |

I could not run the `javadoc-authoring` checklist from Item 1, because no copy of that skill was supplied.
