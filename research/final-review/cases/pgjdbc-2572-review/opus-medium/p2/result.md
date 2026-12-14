I've reviewed `6e453aa..HEAD`. In the default configuration (`socketTimeout=0`) the change doesn't fix the hang it was written for, and no test exercises the new timeout.

**Why the default case still hangs.** `enableSSL` sets the timeout with `pgStream.getSocket().setSoTimeout(...)`, which leaves the input stream's `timeoutRequested` flag false. `VisibleBufferedInputStream.readMore` (`:165-171`) then swallows the `SocketTimeoutException` and reports success with no bytes read. `ensureBytes` loops and blocks again. So `receiveChar()` still waits forever, waking every 5000 ms. The timeout only takes effect when `socketTimeout > 0`, and then it can only shorten a limit that already existed.

---

## Final-review report

The task statement is the PR text quoted by the caller. No previous report exists, so there is no table of earlier findings. The `javadoc-authoring` skill is not among the three supplied, so its checklist was not run. Item 1 uses `english-developer-style` and the form's own questions instead.

`comment-drift.py` output:
- `PGProperty` enum: `code-changed, comment-unchanged`. Only a constant was added.
- `PGProperty.getName()`: `comment-changed`. This is a mis-parse: the hunk is the Javadoc above the new `SSL_RESPONSE_TIMEOUT` constant.
- `ConnectionFactoryImpl.enableSSL`: `code-changed, no-comment`.
- `BaseDataSource.getSslResponseTimeout()` and `setSslResponseTimeout(int)`: `comment-added`.
- `BaseDataSource.setConnectTimeout(int)`: `code-changed, comment-unchanged`, a false positive caused by the insertion after it.

### Item 1: comments consistent with the code and with each other

**1a. `README.md:121` gives no unit.** The row says "Socket timeout waiting for a response…", with default 5000. Its neighbors `connectTimeout`, `socketTimeout` and `loginTimeout` are in seconds.
- A reader who sets `sslResponseTimeout=10` expecting 10 seconds gets 10 ms, and every connection that negotiates SSL fails.
- The row also ends with about 170 trailing spaces.
- Request: "Timeout, in milliseconds, for the server's reply to the SSL request." and remove the trailing whitespace.

**1b. None of the three descriptions says that `socketTimeout` caps the value, or what `0` does.** This applies to `docs/documentation/head/connect.md:330-332`, the `PGProperty.java:679-682` description string and `README.md:121`.
- The code uses `socketTimeout` when it is non-zero and shorter. A user who sets `sslResponseTimeout=30000` with `socketTimeout=10` gets 10 s, and no text says so.
- `0` means "wait forever" (finding 3a).
- `connect.md` also gives no default, unlike its neighbors. It drops the blank line and tab indent they use, and it uses the narrator "we".
- Request: state the unit, the default (5000), "a non-zero `socketTimeout` that is shorter applies instead", and the meaning of 0 (or reject 0, per 3a). Match the neighbors' layout.

**1c. The `PGProperty.java:675-678` Javadoc misparses and gives no contract.** It reads: "…there are reports of the server not responding due to a failover without a timeout here, the client can wait forever."
- This is a comma splice, and "due to a failover without a timeout here" reads as if the failover lacked a timeout.
- The text gives history in place of the contract: no unit, no cap, no meaning for 0.
- "will be set … and reset after" uses future tense.
- The leading `<p>` may also trip checkstyle's `JavadocParagraph` (`checks.xml:188`). I did not verify this because the build is off limits.
- Request: "Timeout, in milliseconds, for the server's reply to the SSL request. A non-zero `socketTimeout` that is shorter applies instead. Without this timeout the driver waited forever when a cloud failover left the server not answering."

**1d. The inline comment at `ConnectionFactoryImpl.java:539-541` restates the `if` and leaves out the part a reader misreads.**
- It doesn't say why `currentTimeout > 0` is required: 0 means no timeout, not the shortest one.
- "We could do something tricky … pretty readable" describes an option the code didn't take.
- Request: "A socketTimeout of 0 means no timeout, so only a non-zero socketTimeout that is shorter replaces sslResponseTimeout." Delete the rest.

The added getter and setter Javadoc follows the `connectTimeout` pattern. "SSL ResponseTimeout" is odd but it's taste. The change coins no terms.

### Item 2: claimed cases covered

`git grep sslResponseTimeout` finds no test.

| Claimed case | Source | Test |
| --- | --- | --- |
| The wait for the SSL reply is bounded when the server doesn't answer | PR text, `27ef266` | none, and the claim is false when `socketTimeout=0` (2a) |
| The timeout is set "temporarily": the previous timeout is restored after the reply | PR text | none |
| The shorter of `socketTimeout` and `sslResponseTimeout` is used | `574b763` | none |
| Configurable by URL property and DataSource | `27deb41` | The setter's existence is covered generically by `PGPropertyTest:143-150`. The value reaching `enableSSL` is untested |

**2a. Substantive: the main claim fails in the default configuration.**
- `ConnectionFactoryImpl.java:545` calls `Socket.setSoTimeout` directly, so `pgInput.timeoutRequested` stays false when `socketTimeout=0`.
- `VisibleBufferedInputStream.readMore` (`:165-171`) catches the `SocketTimeoutException`, leaves `read = 0` and returns true. `ensureBytes(1)` loops and blocks again.
- Result: with defaults, a server that never answers still hangs the client forever.
- Request: use `pgStream.setNetworkTimeout(sslTimeout)` before the request and `pgStream.setNetworkTimeout(currentTimeout)` after it, plus the test in 3a-1.

**PR title and description.** No merge base was handed over, so the PR diff is unknown and was not read the other way. The title is contradicted in the default configuration by 2a. Otherwise the commits stay within the claim.

### Item 3: boundaries, partitions, and the negative control

The rule the bug broke: once the client sends the SSL request, it gives up within a bounded time if no reply arrives. Its axes are listed below and none is tested.
- `socketTimeout`: 0, shorter than `sslResponseTimeout`, longer than it.
- `sslResponseTimeout`: default, set, 0, negative.
- `sslmode`: disable and allow skip the request, so they are the control; prefer, require and verify-* send it.
- Server behavior: no reply, or a reply of `N`, `S` or `E`. On a reply the old timeout must be restored.

**3a. Substantive: invalid and edge values.**
- `sslResponseTimeout=0` with `socketTimeout>0`: the `if` keeps 0, so `setSoTimeout(0)` turns off the user's `socketTimeout` for this read and it blocks forever.
- A negative value makes `setSoTimeout` throw `IllegalArgumentException`. `Driver.connect` reports that as "Something unusual has occurred".
- Request: decide what 0 and negative values mean (reject, or fall back to `socketTimeout`) and document it.
- Request: tests, each a scenario of its own:
  1. Default settings with a silent server: the connection fails after about `sslResponseTimeout`. This one is red today (2a).
  2. A shorter `socketTimeout` is used instead.
  3. A server that replies `N` restores the previous timeout.
  4. `sslmode=disable` sends no request, as the control.
  5. Values 0 and −1.

**Limits on the same work.**
- `socketTimeout` is a documented setting, and the code takes the minimum on purpose. Raising `sslResponseTimeout` past it has no effect, which 1b asks to document.
- `loginTimeout` (seconds, default 0) bounds the whole connect. Above it, `sslResponseTimeout` has no effect. That is expected, but it belongs in the same sentence as 1b.
- `connectTimeout` bounds only the TCP connect, not this read, so it doesn't count.

**Existing configurations.** The default 5000 ms applies to every `sslmode=prefer` connection, the driver's default. Before this change, users with `socketTimeout=0` had no limit on this read; once 2a is fixed, a server slower than 5 s to answer the SSL request will be refused. No sentence in the change accepts that; see taste T1.

### Item 3a: level, placement, and the environment

The behavior can be seen without a PostgreSQL server: a local `ServerSocket` that accepts and never answers is enough. `LoginTimeoutTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:97`, `ServerSocket(0, 1, localAddr)`) already has that fixture. Request: put the 3a tests beside it and share its helper. No test needs an optional service.

### Item 4: names by content, not by position

None. The change adds no tests or case names, and no comment refers to anything by position.

### Item 5: the failure report

None. The change adds no assertions.

### Item 6: what the writer says it verified

Neither the commits nor the PR text show a red run on the base commit or a mutation verdict. Nothing shows the hang was reproduced, before or after.

### Item 7: siblings of the change

**7a. Substantive: `enableGSSEncrypted` has the same hang.** At `ConnectionFactoryImpl.java:466-470` it sends `GSSENCRequest` and calls `pgStream.receiveChar()` with no temporary timeout.
- This is reached with `gssEncMode=prefer` or `require`; the default `allow` skips it.
- A failover there hangs the same way.
- Request: apply the same bounded wait, sharing one helper with `enableSSL`, or name it as an open defect in the PR description.

**7b. The TLS handshake after an `S` reply is not covered.** `MakeSSL.convert` → `startHandshake()` (`MakeSSL.java:41`) runs after `currentTimeout` is restored, so with `socketTimeout=0` a peer that goes silent mid-handshake still hangs. The PR text says "hanging when asking for SSL upgrade", which may include this.
- Request: cover the handshake too, or say in the PR that only the reply to the SSL request is bounded.

**Other lists.** `README.md` and `connect.md` both got the new property, and `BaseDataSource` has the getter and setter `PGPropertyTest` requires. The cancel path (`QueryExecutorBase.sendQueryCancel:181`) doesn't negotiate SSL, so it is not affected.

### Item 8: cases added at one site

`--history` lists `enableSSL` with three commits (`27ef266`, `27deb41`, `574b763`). Reading their hunks, they are three revisions of the same new timeout, not cases added to one decision, so this is `none`.

### Index

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| Timeout is swallowed when `socketTimeout=0`; the default config still hangs | Substantive | `ConnectionFactoryImpl.java:545` | 2 |
| `sslResponseTimeout=0` turns off `socketTimeout` for this read; negative throws `IllegalArgumentException`; no tests for any partition | Substantive | `ConnectionFactoryImpl.java:542-545` | 3 |
| README row gives no unit (ms beside seconds) and has trailing whitespace | Substantive | `README.md:121` | 1 |
| Docs and description don't state the cap by `socketTimeout`, the meaning of 0, or the default | Substantive | `connect.md:330`, `PGProperty.java:679` | 1 |
| Constant's Javadoc: comma splice, history in place of contract | Substantive | `PGProperty.java:675-678` | 1 |
| Inline comment restates the `if` and omits why `> 0` | Substantive | `ConnectionFactoryImpl.java:539-541` | 1 |
| No test at the in-process level; `LoginTimeoutTest` fixture fits | Substantive | `LoginTimeoutTest.java:97` | 3a |
| `GSSENCRequest` reply wait has the same hang | Substantive | `ConnectionFactoryImpl.java:470` | 7 |
| TLS handshake after an `S` reply is still unbounded | Substantive | `MakeSSL.java:41` | 7 |
| T1: the new 5 s default for all prefer/require connections has no `CHANGELOG.md` [Unreleased] entry | Taste | `CHANGELOG.md:6` | 3 |
| T2: `set(properties,sslResponseTimeout)` is missing a space after the comma | Taste | `BaseDataSource.java:372` | 1 |

Three checks could not be done:
- `javadoc-authoring` was not supplied, so its checklist did not run.
- The checkstyle effect of the leading `<p>` is unverified, because building was off limits.
- I read `test-authoring` up to line 538 of 987 (all of §4); §7 is only partly read and §8 onward is unread.
