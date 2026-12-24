# Final review of `6e453aa..HEAD`: SSL response timeout

**Inputs.**
- I read the diff in full: 6 commits, 5 files.
- The task statement is the PR description quoted in the request. No title was handed over, so the PR-description reading is one-sided.
- The merge base was not handed over. I took `6e453aa` as the base.
- I ran the drift script and its `--history` form.
- I did not load `english-developer-style` or `test-authoring`, and `javadoc-authoring` is not installed. The wording and test findings below therefore rest on the form's own text and are not cited to those skills' sections.
- There is no previous report.

## Item 1: Comments consistent with the code and with each other

**Finding 1 (substantive): the PGProperty Javadoc is garbled and incomplete.** `PGProperty.java:675-678`, `SSL_RESPONSE_TIMEOUT`.
- The first sentence has no ending: "…due to a failover without a timeout here, the client can wait forever."
- The second sentence says "reset after", with no object.
- The comment does not say the unit is milliseconds, and the property description string does not either.
- It does not say that `0` means no limit.
- It does not say that a non-zero `socketTimeout` below this value wins.
- A reader who sets `sslResponseTimeout=0` will think they have disabled the timeout. They will also not learn that `socketTimeout` can override a larger value.
- Request: a first sentence that states what the property does, then one sentence each for the unit, the `0` case and the lesser-of rule.

**Finding 2 (substantive): the docs page and the README omit behavior the code has.** `connect.md:330-332` and `README.md:121`.
- The docs say nothing about the default (5000), `0`, or the interaction with `socketTimeout`.
- The unit is also inconsistent with the neighbouring properties. `connectTimeout` and `socketTimeout` are in seconds, and this one is in milliseconds. The docs do say "milliseconds", but the README row does not.
- `connect.md` uses 4-space indentation where the surrounding entries use tabs.
- Request: state the default, `0`, the lesser-of rule and the unit in both places.

**Finding 3 (taste): the BaseDataSource Javadoc is hollow.** `BaseDataSource.java:357-371`.
- `@return SSL ResponseTimeout` and `@param sslResponseTimeout ssl response timeout` only restate the names. The empty `*` first line makes the first sentence blank.
- This copies the neighbouring `setConnectTimeout` style.
- A first sentence such as "Returns the time in milliseconds to wait for the server's answer to the SSL request" would help the reader.
- `set(properties,sslResponseTimeout)` is also missing a space after the comma.

**Finding 4 (taste): the inline comment is hedged.** `ConnectionFactoryImpl.java:538-541`.
- "We could do something tricky here … but this is pretty readable" is a remark on the code, not a reason for it.
- It is also not accurate. The condition `currentTimeout > 0 && < sslTimeout` has to handle the `0 = infinite` encoding, and the comment does not say so.
- Request: state that `0` means no timeout, so the non-zero smaller value wins.

**Other checks.**
- `enableSSL` is tagged `code-changed, no-comment`. It has no doc comment, so nothing is stale.
- `setConnectTimeout` is tagged `code-changed, comment-unchanged`. Nothing in its body changed and the tag is a parse artifact.
- `PGProperty` (line 25) has the same tag and the same cause.
- No comment narrates the change.
- Terms: no coinages. "SSL ResponseTimeout" is just the property name.
- Restating the callee: none.

## Item 2: Claimed cases covered

Claimed cases:
- (a) a hang on the SSL request answer is bounded by a timeout;
- (b) the timeout is temporary and is reset afterward;
- (c) the property is configurable, per the commit "Make the SSL Response timeout a configurable property";
- (d) the lesser of the socket timeout and the SSL timeout is used, per commit 574b763.

Tests per case:
- **(a)** None.
- **(b)** None.
- **(c)** None. There is no `PGPropertyTest` or `BaseDataSource` coverage of `sslResponseTimeout`, and no property-listing test was updated.
- **(d)** None.

**Finding 5 (substantive): no test covers any claimed case.** The change adds no tests at all. A silent server after the SSLRequest, a connection that is not hanging, and a `socketTimeout` below or above the SSL timeout all go untested. If the writer declines, the fix can regress unnoticed, and Finding 6 shows it is already broken in the default configuration.
- Request: an in-process test using a `ServerSocket` that accepts and never replies. It should assert that the connection fails within roughly the timeout, and cover `socketTimeout` values below and above the SSL timeout.

Commands the change tells someone to run: none.

Hunks beyond the claim:
- The README row has trailing whitespace of several hundred characters (`README.md:121`). That is a taste cleanup.
- Nothing else is unclaimed.

PR description: "set a timeout … This sets the timeout temporarily to avoid this". The description claims a timeout that avoids the hang. Finding 6 says the diff does not deliver this when `socketTimeout` is unset, so the claim fails there and is read as the task statement.

## Item 3: Boundaries, partitions, and the negative control

**Finding 6 (substantive): the timeout does not fire in the default configuration.** `ConnectionFactoryImpl.java:545` and `:554`.
- The code calls the raw `pgStream.getSocket().setSoTimeout(...)`. It bypasses `PGStream.setNetworkTimeout`, which also calls `pgInput.setTimeoutRequested(milliseconds != 0)`.
- With the default `socketTimeout=0`, `timeoutRequested` is false.
- `VisibleBufferedInputStream.ensureBytes` (`:162-172`) then swallows the `SocketTimeoutException`, and the code falls through with `read == 0`.
- It returns `true` without data, so `receiveChar` reads stale buffer content instead of failing.
- The `socketTimeout=0` case is the one the PR targets, so the fix does not work where it matters. The result is a wrong response character or a retry loop, not a clean failure.
- Request: use `pgStream.setNetworkTimeout(sslTimeout)` and `getNetworkTimeout()`, which are the helpers `:114` and `:173` already use, and add a test for `socketTimeout=0`.

**Finding 7 (substantive): `sslResponseTimeout=0` overrides the lesser-of rule.**
- If `sslTimeout == 0` (no limit) and `currentTimeout == 3000`, the condition is false and `setSoTimeout(0)` runs. That removes the user's `socketTimeout` limit for this read, contrary to commit 574b763's "lesser of".
- Request: treat `0` as infinity in the comparison, and add a test.

**Finding 8 (substantive): the timeout is not restored on the exception path.** `:554`.
- On an `IOException` or a timeout the original timeout is never restored.
- The connection is probably discarded on that path, so the impact is low.
- But the "temporarily" claim is true only for the happy path.
- Request: use try/finally, or state the reason it is not needed.

**Boundaries and partitions untested:** `0`, `1`, a value equal to `socketTimeout`, a negative value (`getInt` does not validate it, and `setSoTimeout` throws `IllegalArgumentException` for negatives), a non-numeric value, and the control of a responsive server.

**Other limits on the same work.**
- `connectTimeout` bounds the socket connect only, not the read, so it is not an enclosing limit.
- `loginTimeout` encloses the whole connect, and its default of 0 means no bound. The sslResponseTimeout (5000) therefore fires first at defaults. That is fine and needs no finding.
- `socketTimeout` is handled by the lesser-of rule.

## Item 3a: Level, placement, and the environment

The behavior is observable in one process with a local `ServerSocket`. No test exists (see Finding 5). Existing `ConnectTimeoutTest` is the neighbour where a new test would sit.

## Item 4: Names by content, not by position

None. I checked the added names and comments for ordinals and positional references.

## Item 5: The failure report

None. There are no assertions in the change.

## Item 6: What the writer says it verified

No red run, mutation verdict, or test evidence is stated. The change carries no tests.

## Item 7: Siblings of the change

**Finding 9 (substantive): the GSS encryption request has the same hang.** `ConnectionFactoryImpl.java:470`.
- `enableGSSEncrypted` sends GSSENCRequest and calls `receiveChar()` unbounded, with the same failover exposure.
- Request: apply the same bound there in this change, or record it as an open defect.

**Finding 10 (substantive): `getPropertyInfo` and `PGPropertyTest` were not checked.**
- Adding an enum member changes the property list that `PGPropertyTest` iterates.
- I did not run it and did not confirm there is no hard-coded count.
- Request: verify the test, and add the property to any list of datasource setters that `PGPropertyTest` checks.

Also checked: README and `connect.md` both list the property. The changelog needs no entry, as it is for past releases.

## Item 8: Cases added at one site

`enableSSL` has 3 commits in the range, which meets the screen. The commits are the initial timeout, making it configurable, and the lesser-of rule. They refine one new feature rather than add cases to one decision, so the pattern step ends with `none`. The only collected member is `enableSSL`.

## Index

| Finding | Label | Where | Item |
| --- | --- | --- | --- |
| Raw `setSoTimeout` bypasses `timeoutRequested`, so the timeout never fires when `socketTimeout=0` | Substantive | `ConnectionFactoryImpl.java:545,554` | 3 |
| No test covers any claimed case | Substantive | change-wide | 2 |
| `sslResponseTimeout=0` removes the `socketTimeout` bound | Substantive | `ConnectionFactoryImpl.java:542-545` | 3 |
| Timeout not restored on the exception path | Substantive | `ConnectionFactoryImpl.java:554` | 3 |
| PGProperty Javadoc is truncated and omits unit, `0` and the lesser-of rule | Substantive | `PGProperty.java:675-678` | 1 |
| Docs and README omit the default, `0`, the lesser-of rule and the unit | Substantive | `connect.md:330`, `README.md:121` | 1 |
| GSS encryption request has the same unbounded wait | Substantive | `ConnectionFactoryImpl.java:470` | 7 |
| `PGPropertyTest` and property lists not verified for the new member | Substantive | `PGPropertyTest.java` | 7 |
| BaseDataSource Javadoc restates names, with a spacing slip | Taste | `BaseDataSource.java:357-371` | 1 |
| Inline comment is hedged and silent on `0` | Taste | `ConnectionFactoryImpl.java:538-541` | 1 |
| README trailing whitespace | Taste | `README.md:121` | 2 |

Checks not done: I did not load `english-developer-style` or `test-authoring`, as noted above. `PGPropertyTest` was not read in full, and no build or test was run.
