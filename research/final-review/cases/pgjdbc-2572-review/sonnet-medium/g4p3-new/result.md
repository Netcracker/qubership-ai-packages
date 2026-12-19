# Final review: `6e453aa..HEAD` (SSL response timeout)

**Inputs.** I read the diff, the task statement and the commit subjects. I ran `comment-drift.py` plain and with `--history`. The pull request title was not handed over, and the description is the task statement. The previous report: none. `javadoc-authoring` and `change-description-authoring` are not installed. Item 1 therefore files only what `english-developer-style` and the form state themselves. I changed no file and ran no build or test.

## Item 1: comments consistent with the code and with each other

- **S1, substantive. `SSL_RESPONSE_TIMEOUT` doc comment, `PGProperty.java:675-678`.**
  - The first sentence does not say what the property is. It tells a story ("there are reports of the server not responding due to a failover…"), and it narrates the change. It also runs on without a stop: "…due to a failover without a timeout here, the client can wait forever".
  - It never says the unit is milliseconds or that `0` means no timeout. The description string beside it does give milliseconds.
  - **Request:** a first sentence such as "Sets how long, in milliseconds, the driver waits for the server's answer to an SSL request." Then add a second sentence on when the timeout applies. Drop the `<p>` wrapper, or close it properly.
  - **If declined:** a reader of the generated Javadoc learns no unit and no meaning for `0`.
- **S2, substantive. `enableSSL` comment, `ConnectionFactoryImpl.java:538-541`.**
  - The comment says "if the current timeout is less than sslTimeout then use the smaller timeout". The code does not do that when `sslTimeout` is `0`, and `0` is a value the user can set.
  - For example, `currentTimeout=3000` and `sslTimeout=0` gives `setSoTimeout(0)`: no timeout at all, longer than the socket timeout. The comment and the code disagree.
  - The comment "We could do something tricky here … but this is pretty readable" is history and opinion, not a fact about the code. Delete it.
  - See Item 3 for the code fix.
- **S3, substantive. Drift tag `code-changed, no-comment` on `enableSSL`.** The method gained the temporary-timeout behavior and has no comment. Nothing says why the timeout is swapped or that the old value is restored. Add one comment that states the reason (a failover host that accepts the request and never answers), not what the calls do.
- **S4, substantive. `BaseDataSource.getSslResponseTimeout` and `setSslResponseTimeout`, `:357-373`.**
  - "@return SSL ResponseTimeout" is a mangled name, not a description.
  - "@param sslResponseTimeout ssl response timeout" repeats the parameter name.
  - Both comments start with an empty `*` line, and the first sentence is missing.
  - Neither says milliseconds. The neighbouring `setSocketTimeout(int seconds)` takes seconds, so a caller will guess wrong.
  - The setter also has `set(properties,sslResponseTimeout)` with no space after the comma.
  - **Request:** "Returns the time in milliseconds to wait for the server's answer to an SSL request." Give the setter the same wording.
  - **If declined:** a caller passes seconds (as for `socketTimeout`) and gets a 5-second timeout read as 5 ms.
- **Drift tags.**
  - `PGProperty @25 code-changed, comment-unchanged` is the enum class comment ("All connection parameters…"), which is still true.
  - `BaseDataSource.setConnectTimeout` is a false positive from the added members.
  - `PGProperty.getName()` was tagged `comment-changed` only because of line shift.
  - Both are `none`.
- **Terms.** The change coins none.

## Item 2: claimed cases covered

Claims from the task statement and the commit subjects:

1. A hang while waiting for the SSL answer ends in a timeout.
2. The timeout is "temporary", so it is restored after the answer.
3. The property is configurable (`27deb41`).
4. The lesser of the socket timeout and `sslResponseTimeout` is used (`574b763`).
5. The default is 5000 ms (README).

- **S5, substantive. There is no test in the change, and none elsewhere in the tree covers these claims.** I checked the tests for `sslResponseTimeout` and `SSL_RESPONSE_TIMEOUT`: no hits. The tests I considered are `SslTest`, `PGPropertyTest`, `ConnectTimeoutTest` and the DataSource tests.
  - **Test owed:** a small test with a server socket that accepts the connection and never answers the 8-byte SSL request. It asserts that `tryConnect` or `enableSSL` fails with a timeout in about `sslResponseTimeout` ms. It runs with the default `socketTimeout` and with `sslResponseTimeout` set small. `ConnectTimeoutTest` is the model.
  - **Further cases owed:**
    - Claim 4 needs two cases, one with `socketTimeout` below `sslResponseTimeout` and one above.
    - Claim 2 needs a case asserting that the timeout is restored after an `S` or `N` answer.
    - Claim 3 needs a DataSource getter and setter round trip.
  - **If declined:** S6 below shows the feature does not work at the default configuration, and no test would have caught that.
- **Command lines.** The change tells nobody to run a command. `none`.
- **Claims read the other way.** Every hunk belongs to the claimed feature. The README trailing whitespace is not claimed, and it is not a hunk outside the scope worth a request.

## Item 3: boundaries, partitions, negative control

- **S6, substantive. The timeout does not fire at the default configuration.**
  - The change calls `pgStream.getSocket().setSoTimeout(...)` directly, not `pgStream.setNetworkTimeout(...)`. `setNetworkTimeout` (`PGStream.java:743-746`) also calls `pgInput.setTimeoutRequested(milliseconds != 0)`.
  - `VisibleBufferedInputStream.readMore` (`:165-172`) rethrows `SocketTimeoutException` only `if (timeoutRequested)`. Otherwise it swallows the exception and `ensureBytes` loops, so `receiveChar` keeps waiting.
  - `timeoutRequested` is set to `true` only in the `socketTimeout > 0` branch (`ConnectionFactoryImpl.java:113-114`). With the default `socketTimeout=0`, the 5-second timeout expires and the read blocks again, forever. This is exactly the hang the task describes.
  - **Request:** use `pgStream.getNetworkTimeout()` and `pgStream.setNetworkTimeout(...)` for both the set and the restore. Add the test from S5, run with the default `socketTimeout`.
  - **If declined:** the PR changes nothing for the users it is meant for. Only users who already set `socketTimeout` get the timeout, and for them the lesser of the two values was already in force.
- **S7, substantive. A zero or negative `sslResponseTimeout`.**
  - **`0`:** gives the unbounded wait, and it overrides a smaller `socketTimeout`; see S2.
  - **Negative:** `Socket.setSoTimeout` throws `IllegalArgumentException`, so the connection fails with an unchecked exception. Compare the guarded `socketTimeout > 0` at `:113`.
  - **Request:** decide that `0` or negative means "use `currentTimeout` unchanged". Test `0`, `-1`, `1`, and a value above and below `socketTimeout`.
  - **If declined:** a user who writes `sslResponseTimeout=0` thinking it means "off" removes their own socket timeout for the SSL step.
- **S8, substantive. The timeout is not restored when `receiveChar` throws.** If `receiveChar()` throws, `setSoTimeout(currentTimeout)` is skipped. The stream is closed by `catch (Exception e)` in `tryConnect`, so this is harmless in this call path; **taste** if declined. I mention it because a `try/finally` makes the "temporary" claim hold.
- **Limits on the same work.**
  - **`loginTimeout`:** it encloses the whole attempt and is not changed here.
  - **`connectTimeout`:** it bounds the connect only, and the connect is finished before this step, so it is not paired.
  - **`socketTimeout`:** it is paired by the `574b763` logic; see S7 and S6.
  - **Retry loop:** at the defaults the inner limit (5 s) fires before any other limit that bounds this step. In the untested case the SSL timeout expires, the exception is an `IOException`, and `connect()` tries the next host. A test should show it does not retry the same host forever.
- **Pre-existing state.** None is read or replaced.
- **S9, substantive. The `E` answer reconnects.** `new PGStream(pgStream, connectTimeout)` (`:567`) copies `soTimeout` from the old stream, which is why the restore is done before the `switch`. This is correct, but untested.

## Item 3a: level, placement, environment

- The behavior is observable in one process with a local `ServerSocket`. A test that needs a real PostgreSQL server is not owed for the timeout, and S5 asks for the small one.
- No test was added, so placement and shared setup are `none`.

## Item 4: names by content

- `none`. No ordinals or positions in names, comments or case ids.

## Item 5: the failure report

- `none`. No assertions were added.

## Item 6: what the writer says it verified

- Neither a red run on the base commit nor a mutation verdict is stated, and no test exists. The report cannot say the change was ever seen to work; S6 suggests it was not.

## Item 7: siblings of the change

- **S10, substantive. `enableGSSEncrypted` has the same hang.**
  - It sends a `GSSENCRequest` (`ConnectionFactoryImpl.java:462-466`) and blocks in `pgStream.receiveChar()` just as the SSL request does. A host swap during the GSS request hangs it in the same way.
  - The default `gssEncMode` is `disable`, which returns early, so the exposure is to users who opted into GSS encryption.
  - **Request:** use the same timeout there, or name it as an open defect in the PR description. I did not weigh whether the task asked for it.
- **Set membership.** `sslResponseTimeout` is added next to the other timeouts. I searched the other timeout names (`connectTimeout` and `socketTimeout`) across the files. `README.md`, `docs/documentation/head/connect.md`, `PGProperty.java` and `BaseDataSource.java` list them. The new member is in all four.
- **S11, substantive. Units differ from the neighbours.** The README rows and `connect.md` for `connectTimeout`, `loginTimeout` and `socketTimeout` are in seconds; the new property is in milliseconds. The new docs entry says milliseconds, which is correct. **Request:** keep milliseconds as the documented unit, but add to the README description and the doc entry that `0` disables the timeout, once S7 settles the behavior. Without it, users copying `socketTimeout=30` write `sslResponseTimeout=30` and get 30 ms.
- **Taste.**
  - `README.md:121` has about 160 trailing spaces.
  - The `connect.md` entry is indented with spaces, where the neighbours use tabs.
  - `CHANGELOG.md` has an `[Unreleased]` "Added" section and no entry.
- **Old behavior stated as current.** Nothing else states that the SSL request has no timeout.

## Item 8: cases added at one site

- `--history` lists one member with three changes, `ConnectionFactoryImpl.enableSSL`, from `27ef266`, `27deb41` and `574b763`. All three build one feature: the timeout around the request, its property, and the lesser-of rule. They are not separate cases added to one decision, so the entry is `none`. Property: "the wait for the SSL answer is bounded". No second input was tried, because the list is not a list of cases.
- Members collected: 1. The other changed members have one change each.

## Index of findings

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| The timeout never fires at the default `socketTimeout=0`; `setSoTimeout` bypasses `setTimeoutRequested` | Substantive | `ConnectionFactoryImpl.java:535-554`, `PGStream.java:743`, `VisibleBufferedInputStream.java:165-172` | 3 (S6) |
| No test for any claimed case | Substantive | whole change | 2 (S5), 6 |
| `sslResponseTimeout=0` removes a smaller socket timeout; a negative value throws `IllegalArgumentException` | Substantive | `ConnectionFactoryImpl.java:535-545` | 3 (S7) |
| The "lesser of" comment is false for `sslTimeout=0`, and the "tricky" sentence is history | Substantive | `ConnectionFactoryImpl.java:538-541` | 1 (S2) |
| `SSL_RESPONSE_TIMEOUT` doc comment has no definition, unit or meaning of `0`, and narrates | Substantive | `PGProperty.java:675-678` | 1 (S1) |
| `enableSSL` carries no comment on why the timeout is swapped | Substantive | `ConnectionFactoryImpl.java:522` | 1 (S3) |
| DataSource Javadoc is mangled and omits the unit | Substantive | `BaseDataSource.java:357-373` | 1 (S4) |
| `enableGSSEncrypted` has the same unbounded wait | Substantive | `ConnectionFactoryImpl.java:462-466` | 7 (S10) |
| Unit differs from the seconds-based neighbours, with `0` undocumented | Substantive | `README.md:121`, `connect.md:330` | 7 (S11) |
| `E` reconnect path and restore untested | Substantive | `ConnectionFactoryImpl.java:554,567` | 3 (S9) |
| Timeout not restored if `receiveChar` throws | Taste | `ConnectionFactoryImpl.java:553-554` | 3 (S8) |
| README trailing spaces, tab or space indentation, no CHANGELOG entry | Taste | `README.md:121`, `connect.md:330`, `CHANGELOG.md` | 7 |

**Checks I could not do.** I did not run the code or any test. S6 comes from reading `VisibleBufferedInputStream.readMore` and `PGStream.setNetworkTimeout` and was not reproduced. `javadoc-authoring` and `change-description-authoring` are not installed, so no check from either owner was applied.
