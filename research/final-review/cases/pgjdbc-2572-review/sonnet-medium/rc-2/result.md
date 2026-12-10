# Final review: `6e453aa..HEAD`, `sslResponseTimeout`

Skills loaded were `final-review`, `english-developer-style`, and `test-authoring` (lines 1–539 of 985; §7 principle 3 onward went unread, and I didn't need it here). `javadoc-authoring` isn't among the three skills I was told to use, so the doc-comment checklist was applied through `final-review` Item 1 and `english-developer-style` §4 and §5.

I ran the drift script and read the diff and the surrounding code. I did not build the project or run the tests.

The change adds no test, in any of the six commits.

## Item 1: comments consistent with the code and with each other

**Drift output:**
- `PGProperty @25`, tagged `code-changed, comment-unchanged`, is a class-level false positive. A constant was added to the enum and the enum's own comment makes no claim about its members.
- `BaseDataSource.setConnectTimeout(int) @353` has the same tag. This is also a false positive: the change inserted new members right after it, and its body is untouched.
- `ConnectionFactoryImpl.enableSSL @522` is tagged `code-changed, no-comment`. It is private and has no doc comment, so only its inline comment is reviewed below.
- `getSslResponseTimeout` and `setSslResponseTimeout` are tagged `comment-added`.

**Finding 1, substantive:** the inline comment at `ConnectionFactoryImpl.java:538-540` says "if the current timeout is less than sslTimeout then use the smaller timeout".
- That is false for a `sslResponseTimeout` of `0` (or less). In Java, `setSoTimeout(0)` means wait forever. With `sslResponseTimeout=0` and `socketTimeout=30`, the condition `currentTimeout < sslTimeout` is false, so the socket is set to `0`. The user's `socketTimeout` is then silently disabled for the SSL reply, which is the hang the PR exists to prevent.
- Neither the comment nor the docs say what `0` means for the new property.
- Negative values reach `setSoTimeout` and throw `IllegalArgumentException`.
- Request: decide the semantics of `0` and negatives, and state them in the docs. Then write the comment to match, for example "the smaller of the two positive timeouts; zero means no limit".

**Finding 2, substantive (restating the code):** the same comment has two problems.
- Its first half restates the `if` below it.
- "We could do something tricky here … but this is pretty readable" explains a choice that was not made. It is narration, not a reason.
- Request: delete the comment, or replace it with the one reason a reader needs, which is that a smaller `socketTimeout` must not be loosened by the SSL timeout.

**Finding 3, substantive (doc comment, `PGProperty.java:675-678`):**
- The first sentence does not say what the property is. It is a run-on that is hard to follow: "there are reports of the server not responding due to a failover without a timeout here, the client can wait forever".
- The text "reset after </p>" has no object, so the reader cannot tell what is reset.
- The comment is silent on the unit (milliseconds, unlike `socketTimeout` and `connectTimeout`, which are seconds), on how it interacts with `socketTimeout`, and on `0`.
- Request: "Time in milliseconds to wait for the server's reply to the SSL upgrade request. The driver sets this as the socket timeout before sending the request and restores the previous timeout after the reply. If `socketTimeout` is set and smaller, it is used instead." Say what `0` does.
- This violates `english-developer-style` §4 (a sentence the reader must parse twice, and a purpose clause trailing a long sentence).

**Finding 4, substantive (wording and sibling disagreement):** the same fact is described three different ways.
- `connect.md` says "we wait … after requesting the connection be upgraded to SSL".
- The README says "waiting for a response from a request for SSL upgrade".
- The `PGProperty` description says "after requesting SSL upgrade".
- Only the first has any explanation of why the property exists. None names the unit in the same place as the others, and none mentions the `socketTimeout` interaction.
- Request: use one wording in all three and add the interaction sentence to `connect.md`.

**Finding 5, taste:**
- The `BaseDataSource` Javadoc opens with an empty line and says "@return SSL ResponseTimeout". The odd capitalization is not the property's name.
- `set(properties,sslResponseTimeout)` is missing a space after the comma.
- Neighboring accessors have a descriptive first sentence.

**Terms the change introduces:** `sslResponseTimeout`, "SSL upgrade", and `SSLRequest` (from the existing `FINEST` log). None is a coinage. "SSL upgrade" appears nowhere in the base, but it is the PostgreSQL protocol's own `SSLRequest` handshake and is recognizable. Coinages: none.

## Item 2: claimed cases covered

The claims come from the task statement, the commit messages (`set a timeout…`, `Make the SSL Response timeout a configurable property`, `use lesser of current socket timeout or sslresponse timeout`), and the docs.

| Claimed case | Test |
| --- | --- |
| A hung server after `SSLRequest` no longer blocks forever; the wait is bounded | none |
| The timeout is restored after the reply (the PR says "temporarily") | none |
| `sslResponseTimeout` is a configurable property with default 5000 | none. `PGPropertyTest` checks only names, sort order, and that getters and setters exist. |
| A smaller `socketTimeout` wins (commit 574b763) | none |
| `sslResponseTimeout` smaller than `socketTimeout` wins | none |
| `socketTimeout=0` (disabled) means the SSL timeout applies | none |

There are no tests at all. Item 3 and Item 3a add more owed tests.

- **Commands:** the change adds no command lines.
- **Unclaimed hunks:** two sets of changes carry no sentence in the description or commits.
  - Whitespace-only commits `957d8a0`, `67c0e52`, and `7f63448` ("fix spacing", "restore spacing", sort-order fix) are churn in the PR's history. They are not behavior, so no request.
  - `README.md` line 121 ends with a long run of trailing spaces. This is a hunk-level defect: remove the trailing whitespace.

## Item 3: boundaries, partitions, and the negative control

The test set is empty, so every boundary below is missing. This is substantive as a whole.

**Missing cases, by input:**
- `sslResponseTimeout`: `0`, `1`, a negative value, and a non-integer. A non-integer correctly throws from `getInt`, but nothing tests it.
- `socketTimeout` relative to `sslResponseTimeout`: smaller, equal, larger, and `0` (disabled).
- `sslmode`: `disable` and `allow` skip the request and so skip the timeout. They are the negative control and should stay unchanged.
- Server behavior: it replies `S`, `N`, or `E`, or it never replies. The never-replies case is the claimed bug, and no case exercises it.

**Restore after an exception (substantive):** the restore `setSoTimeout(currentTimeout)` at `:554` is not in a `finally`.
- If `receiveChar()` throws (timeout or EOF), the stream stays at the SSL timeout.
- The caller closes the stream on failure, so this is probably harmless. Nothing tests it, and the comment and description say "temporarily".
- Request: a test that times out and asserts the connection fails with the intended exception and closes. Alternatively, move the restore into a `finally` and say why.

**Inconsistent restore path:** `pgStream.getSocket().setSoTimeout(...)` bypasses `PGStream.setNetworkTimeout`, which also updates `pgInput.setTimeoutRequested(milliseconds != 0)` (`PGStream.java:743-746`).
- Setting `currentTimeout == 0` back through the raw socket leaves the `timeoutRequested` flag as it was before the call. It is equal in both directions here, so there is no observed bug.
- The raw-socket route is fragile. Request: use `setNetworkTimeout`, or say why not.

**Other limits on the same work:**
- `connectTimeout`: the TCP connect only, and not inside this work.
- `loginTimeout`: encloses this work. At the default of `0` it is not a constraint. When it is set below 5 s, it fires first, which is the desired order.
- `socketTimeout` is the lesser-of rule above, with the `0` defect from Finding 1.
- Test owed (`test-authoring` §4, *a limit set elsewhere on the same work*): the changed limit set just past the other, asserting which fires, and the defaults. Both are missing.

**Prior state:** the change reads no persisted state, so this does not apply.

**Bug-fix rule:** the broken rule is "the driver bounds every wait for a server reply during connection setup". Its axes are:
- the timeout value (zero, negative, smaller or larger than `socketTimeout`);
- the path (SSL request, GSS encryption request, startup);
- the reply (`S`, `N`, `E`, none).

Only the explicit hang case on the SSL path is reachable, and it is untested. The GSS path is Item 7.

## Item 3a: level, placement, and the environment

- The behavior is observable in-process, with a plain `ServerSocket` that accepts and never replies. `ConnectTimeoutTest` and `SocketTimeoutTest` in `jdbc2` are the pattern, and they need no PostgreSQL server for the connect side.
- Request: a small test that opens a `ServerSocket`, connects with `sslmode=require&sslResponseTimeout=200`, and asserts the failure arrives in about that time. Add siblings for the `socketTimeout` interaction.
- Existing tests `SocketTimeoutTest` and `ConnectTimeoutTest` are the neighbors to place it beside. No such test was added, so there is nothing to check for placement or skip-with-reason.

## Item 4: names by content, not by position

None. I checked the added names and comments: `sslTimeout`, `currentTimeout`, `SSL_RESPONSE_TIMEOUT`, and the comment text. None refers to a thing by ordinal or position.

## Item 5: the failure report

None. There are no added assertions. When the tests of Item 3a are written, use `assertEquals` on the operands and a message naming the setting values.

## Item 6: what the writer says it verified

The PR description, commit messages, and the report state neither a red run on the base commit nor a mutation verdict. The description claims the hang is real ("reported instances") but states no reproduction. I did not run the suite.

## Item 7: siblings of the change

**Finding 6, substantive: the GSS request has the same hang.** `enableGSSEncrypted` (`ConnectionFactoryImpl.java:432-500`) sends `GSSENCRequest` and reads `pgStream.receiveChar()` with no timeout of its own. The task's claim is that cloud services change the host and hang when asked for an upgrade, and GSS encryption is the same kind of upgrade request on the same path.
- The change is also a sibling for GSS-encryption-capable setups (`gssEncMode` of `prefer` or `require`), which run the GSS request first (`:162`) and the SSL request after (`:168`).
- Request: apply the same timeout to the GSS request, or name it as an open defect in a place the end of `test-authoring` §4 lists. The change does neither.

**Callers of the touched code:** `enableSSL` has a single caller (`:168`). `PGProperty.getInt` is the standard accessor.

**Adding a member to a set:**
- Property lists, checked by searching two existing members (`sslpasswordcallback`, `connectTimeout`): `README.md`, `docs/documentation/head/connect.md`, and `PGProperty.java` all list properties.
- The new property is present in all three. `BaseDataSource` getter and setter are present, which satisfies the `PGPropertyTest` getter/setter check.
- No page counts the property set ("both", "two"), and no other page enumerates `connectTimeout` and `socketTimeout`.
- `CHANGELOG.md` has no entry for the new property. If the repository's practice is to record user-visible properties there, add one. I only saw earlier entries listing properties in the 42.2.25 notes, so this is a possible gap and I label it taste.

## Findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Comment says "use the smaller timeout", but `sslResponseTimeout=0` (or negative) overrides or breaks `socketTimeout`, and the docs never say what `0` means | Substantive | `ConnectionFactoryImpl.java:538-545` | 1 |
| The inline comment restates the `if` and narrates a path not taken | Substantive | `ConnectionFactoryImpl.java:538-540` | 1 |
| The `PGProperty` doc comment has a run-on first sentence and a dangling "reset after </p>", and omits unit, interaction, and zero | Substantive | `PGProperty.java:675-678` | 1 |
| Three different descriptions of one setting, with the interaction rule only in the commit | Substantive | `README.md:121`, `connect.md:330`, `PGProperty.java:681` | 1 |
| `BaseDataSource` Javadoc: empty first line, odd "SSL ResponseTimeout", missing space | Taste | `BaseDataSource.java:358-373` | 1 |
| No test for the hang, the restore, the default, or any boundary | Substantive | `ConnectionFactoryImpl.java:535-554` | 2 |
| Unclaimed trailing whitespace on the README row | Substantive | `README.md:121` | 2 |
| No boundary, partition, or control cases: `0`, negative, vs `socketTimeout`, other `sslmode`, no-reply, restore after exception | Substantive | `ConnectionFactoryImpl.java:535-554` | 3 |
| Restore is not in `finally`, and it bypasses `PGStream.setNetworkTimeout` | Substantive | `ConnectionFactoryImpl.java:545,554` | 3 |
| An in-process `ServerSocket` test is owed, beside `SocketTimeoutTest` and `ConnectTimeoutTest` | Substantive | `pgjdbc/src/test/.../jdbc2/` | 3a |
| No red run or mutation evidence stated | Substantive | PR description | 6 |
| `GSSENCRequest` reply has the same unbounded wait and is neither fixed nor named | Substantive | `ConnectionFactoryImpl.java:456-465` | 7 |
| No `CHANGELOG.md` entry for the new property | Taste | `CHANGELOG.md` | 7 |

I did not run the checks that the skill says need the repository's own tests, such as the red run on the base commit.
