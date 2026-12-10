I reviewed `6e453aa..HEAD` with the final-review form. The change adds a configurable timeout (default 5000 ms) on the server's one-byte reply to the SSL request. It has a real gap: no test covers any part of it. The bigger findings are four: no test exists, the GSS encryption request still has the same unbounded wait, the docs leave out how the setting actually behaves, and a negative value ends in the driver's generic "Something unusual has occurred" error, which doesn't name the setting.

The `javadoc-authoring` skill isn't under the given skills directory, so I couldn't run its checklist; I loaded `english-developer-style` and `test-authoring`. There was no previous report to compare against. The drift script ran. Its tags on the `PGProperty` enum's own comment, `PGProperty.getName()` and `BaseDataSource.setConnectTimeout(int)` are parse artifacts: the diff adds members next to them and doesn't touch them.

### Item 1: comments consistent with the code and with each other

**A. The new `PGProperty.SSL_RESPONSE_TIMEOUT` doc comment doesn't say what the property is** (`PGProperty.java:675-676`, substantive).
- The comment reads "After requesting an upgrade to SSL from the server there are reports of the server not responding due to a failover without a timeout here, the client can wait forever. This timeout will be set before the request and reset after".
- The first sentence is a history of the bug, not what the property sets. It is a run-on: "without a timeout here" attaches to either clause, so a reader has to read it twice.
- The second sentence has no ending and no period, and uses "will" for current behavior.
- Neither sentence gives the unit, the default, or what `0` means.
- Requested text: "Read timeout, in milliseconds, for the server's reply to the SSL request. If `socketTimeout` is set and is shorter, the driver uses `socketTimeout` instead. `0` waits indefinitely. The driver restores the previous socket timeout once the reply arrives."

**B. The docs describe a timeout the code doesn't always apply** (substantive).
- `ConnectionFactoryImpl.java:541` uses the smaller of `socketTimeout` and `sslResponseTimeout` whenever `socketTimeout` is greater than 0.
- `sslResponseTimeout=0` calls `setSoTimeout(0)`, so the driver waits indefinitely.
- A negative value makes `setSoTimeout` throw `IllegalArgumentException` (see item 3).
- Three texts say only "the time we wait": `connect.md:330-332`, the property description at `PGProperty.java:682`, and `README.md:121`. None mentions the `socketTimeout` cap or the meaning of `0`, and `connect.md` doesn't give the default.
- Consequence: a user who sets `sslResponseTimeout=20000` together with `socketTimeout=10` gets 10 s, with nothing to explain why.
- Request: add those three facts to each text.

**C. The README row leaves out the unit, next to rows measured in seconds** (`README.md:121`, substantive).
- The neighbouring rows `connectTimeout` (default 10) and `socketTimeout` are in seconds. This row says "5000" and gives no unit, so a reader takes it as 5000 seconds.
- The row also ends with a long run of trailing spaces.
- Request: "…in milliseconds…", and strip the trailing spaces.

**D. The inline comment at `ConnectionFactoryImpl.java:538-540` restates the `if` and narrates the author's thinking** (taste).
- "We could do something tricky here…" records a deliberation, not a fact about the code.
- It doesn't answer the one non-obvious question: why `currentTimeout > 0`. The answer is that `0` means "no timeout".
- Suggested: "A socket timeout of 0 means none; otherwise keep the shorter one."

**E. The getter's comment spells the property as "SSL ResponseTimeout"** (`BaseDataSource.java:359`, taste). The neighbouring getters use plain words such as "connect timeout"; "SSL response timeout" would match them.

**Terms:** none coined. The base code already says "upgraded" for this concept, at `ConnectionFactoryImpl` ("Upgraded to encrypted connection") and `SslTest.java:252`.

### Item 2: claimed cases covered

Claims from the PR description and the commit messages, with the test for each:

| Claim | Test |
| --- | --- |
| The wait for the SSL request's reply is bounded, so the connection fails instead of hanging | none |
| The timeout is temporary: the previous socket timeout is restored after the reply | none |
| `sslResponseTimeout` is configurable, default 5000 ms | none (the default is only read through `PGProperty`) |
| The smaller of `socketTimeout` and `sslResponseTimeout` applies | none |
| Sort order fixed | existing `PGPropertyTest` sort check (`PGPropertyTest.java:86`) |
| Data source getter and setter exist | existing `PGPropertyTest` getter/setter check (`PGPropertyTest.java:124-145`) |

**F. None of the behaviour the change claims is tested** (substantive). The request is in item 3a.

The change adds no commands to run. Every hunk is part of the claimed change.

### Item 3: boundaries, partitions, and the negative control

**The rule the bug broke:** with `sslmode` of prefer (the default) or require/verify-*, a connection attempt to a server that never answers the SSL request fails within a bounded time.

**The axes the outcome depends on:**
- `socketTimeout`: 0, shorter than `sslResponseTimeout`, longer than it.
- `sslResponseTimeout`: the default, `0`, a negative value.
- `sslmode`: disable/allow skip the request entirely, so they are the control.

**G. No cases on any axis** (substantive). Requested cases:
1. Server that never answers, `sslmode=require`, `socketTimeout=0`: the connection fails in about `sslResponseTimeout` with "The connection attempt failed." and a `SocketTimeoutException` cause. This reproduces the reported hang.
2. The same server with `socketTimeout=1` and `sslResponseTimeout=5000`: the 1 s limit fires first.
3. A server that answers `N` with `sslmode=prefer` and `socketTimeout=7`: the socket timeout afterwards is still 7000 ms. This is the control for "temporarily".

**H. A negative `sslResponseTimeout` isn't validated** (substantive).
- `Socket.setSoTimeout(-1)` throws `IllegalArgumentException`. `Driver.connect` catches it in its generic `catch (Exception ex2)` (`Driver.java:304`), and the user gets "Something unusual has occurred…", which doesn't name the setting.
- Request: reject or clamp the negative value with a message that names `sslResponseTimeout`, and add a test for it. Also test `0` and document it, or reject it as well.

**Other limits on the same work:**
- **`socketTimeout`** (`ConnectionFactoryImpl.java:112`, seconds): the code takes the smaller value, which is correct. The only problem is the missing documentation in B.
- **`loginTimeout`** (`Driver.java:288`, wraps the whole connect): if it is under 5 s, it fires first for the caller. The new timeout still frees the abandoned connect thread, so it isn't without effect. Not a finding.
- **The TLS handshake in `MakeSSL.convert`:** it runs after the socket timeout is restored, so it is unbounded when `socketTimeout=0`. Filed under item 7.

The change adds a limit but replaces no mechanism.

### Item 3a: level, placement, and the environment

**I. No test at any level, although a suitable fixture exists** (substantive).
- `LoginTimeoutTest` (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:97`) already has a local `ServerSocket` that accepts a connection and never replies. That is exactly the reported fault, and it needs no PostgreSQL server.
- Request: put cases 1 to 3 from item 3 next to `testTimeoutOccurs` and reuse that fixture.

### Item 4: names by content, not by position

None. I checked the new property name, the accessors, and every added comment and docs line.

### Item 5: the failure report

None. The change adds no assertions.

### Item 6: what the writer says it verified

The PR description and the commit messages give no red run on the base commit and no mutation verdict.

### Item 7: siblings of the change

**J. The GSS encryption request has the same unbounded wait** (substantive).
- `enableGSSEncrypted` sends its request and calls `pgStream.receiveChar()` at `ConnectionFactoryImpl.java:470` with no timeout. That happens with `gssEncMode=prefer` or `require`, and on the same failover it hangs the same way.
- Request: apply the same bounded wait there, or name it as an open defect in the PR.

**K. The TLS handshake after `S` has no timeout** (substantive).
- `MakeSSL.convert` (`ConnectionFactoryImpl.java:580`) runs after `setSoTimeout(currentTimeout)` has restored the original value, `0` by default. A server that answers `S` and then stops responding still hangs the connection, which matches the "hanging when asking for SSL upgrade" symptom.
- Request: keep the bounded timeout through the handshake, or name the gap as open in the PR.

**The new property's listings:** `README.md`, `connect.md`, `PGProperty` (in sorted position) and `BaseDataSource` all list it, and the list checks in `PGPropertyTest` cover it. `CHANGELOG.md` has no entry under `[Unreleased]` (taste).

### Index of findings

| Finding | Label | File and line | Item |
| --- | --- | --- | --- |
| A. The doc comment tells the bug's history instead of what the property sets; run-on, unfinished sentence | Substantive | `PGProperty.java:675` | 1 |
| B. The docs leave out the `socketTimeout` cap and the meaning of `0` | Substantive | `connect.md:330`, `PGProperty.java:682`, `README.md:121` | 1 |
| C. The README row gives no unit next to rows in seconds, plus trailing spaces | Substantive | `README.md:121` | 1 |
| D. The inline comment restates the condition and doesn't explain `> 0` | Taste | `ConnectionFactoryImpl.java:538` | 1 |
| E. "SSL ResponseTimeout" wording in the getter comment | Taste | `BaseDataSource.java:359` | 1 |
| F. No test for any claimed case | Substantive | `ConnectionFactoryImpl.java:535` | 2 |
| G. No boundary or control cases for the timeout | Substantive | `ConnectionFactoryImpl.java:541` | 3 |
| H. A negative value gives the generic "Something unusual" error | Substantive | `ConnectionFactoryImpl.java:545` | 3 |
| I. No test, though the hang-server fixture in `LoginTimeoutTest` fits | Substantive | `LoginTimeoutTest.java:97` | 3a |
| J. The GSS encryption request waits without a timeout | Substantive | `ConnectionFactoryImpl.java:470` | 7 |
| K. The TLS handshake runs with the original, possibly infinite, timeout | Substantive | `ConnectionFactoryImpl.java:580` | 7 |

I couldn't run the doc-comment checklist from item 1 because the skills directory has no `javadoc-authoring` skill.
