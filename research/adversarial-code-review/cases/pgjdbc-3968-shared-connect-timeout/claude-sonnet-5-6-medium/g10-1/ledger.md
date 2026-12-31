# Review ledger: fix: honour connectTimeout on connection retries; fall back to non-SSL after sslResponseTimeout with sslMode=prefer

/var/tmp/eval-247/tmp/tmp.lbaegEKicq/repo · revision 40cc939247af2cbacb61ee9e49cf48cabbe646e3

Result: REQUEST_CHANGES (7 major, 7 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 lines (0%), scanned only: 0, shards/unread.md), security (single, profile medium; not read: 0 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not in the read-gap pass; not read: 2 of 64 lines (3%, imports), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not in the read-gap pass), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not in the read-gap pass), concurrency-lifecycle (group-2, profile medium; not in the read-gap pass), measurements (diff coverage 16/26 lines, 5/8 branches; 16 mutants, 8 killed; 6446 of 7707 tests failed without a PostgreSQL server), family-sweep (family T1 (connect time limit) swept; root-cause finding F4); skipped: problem-fit (a bug fix; no benefit claim or feature request), result-fidelity (no result value computed or reported), performance (connection setup is not a per-request or per-item path), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision-record file changed); failed: none

## Class C1: The connect deadline does not govern the whole connection attempt

Root cause: No single per-host deadline computes the time each step of an attempt may take (F4): `connectTimeout` is converted and its clock started once before the host loop, and applied only as each attempt's TCP connect timeout, so other steps overrun it and later attempts get 1 ms or unbounded reads.

### F2 major: `connectTimeout` is now one budget for the whole host list, so time spent on one host is taken from the next, and after one unresponsive host every later host gets a 1 ms connect timeout (correctness, reliability, compatibility, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: Multi-host failover breaks: a healthy host that needs more than 1 ms to accept TCP fails with `connect timed out` and is recorded as `ConnectFail`. The same happens after a slow authentication failure, a slow refused connection, or a slow standby rejected by `targetServerType=primary`. Before this change each host got the full `connectTimeout`. The commit messages speak only of retries of one connection.
- Evidence:
  - fact: `long startNanos = System.nanoTime();` (`ConnectionFactoryImpl.java:297`) is taken once, before `while (hostIter.hasNext())` (line 315); `remainingConnectTimeout` returns 1 once the deadline has passed (line 175).
  - fact: Run with `connectTimeout=2`, `sslmode=disable`, two black-holed hosts and then a healthy one with 50 ms connect latency: base and 37daaed give each host 2000 ms and connect to the third; head gives the second and third hosts 1 ms and fails with `The connection attempt failed.`
  - fact: `docs/content/documentation/use.md`, Connection Fail-over: "The driver will try once to connect to each of them in order until the connection succeeds."
  - inference: `startNanos` is set once before the loop (`ConnectionFactoryImpl.java:297`), so a host that answers and is then rejected by `targetServerType` (lines 388-394, including the `isPrimary` query) spends the next host's time too.
- Reproducer:

  ```java
  // first host drops SYNs, second is healthy with 50 ms connect latency
  props.setProperty("connectTimeout", "2");
  props.setProperty("sslmode", "disable");
  DriverManager.getConnection("jdbc:postgresql://dead:5432,healthy:5432/db", props);
  // current:  healthy gets a 1 ms connect timeout -> SocketTimeoutException: connect timed out
  // expected: healthy gets 2000 ms -> connected
  ```

- Proposed solution: F4 carries the fix: its deadline is created for each host, inside the host loop, so that only the retries against one host share it; `loginTimeout` stays the limit for the whole call. If one budget for all hosts is intended, state and document it as a breaking change, and still leave later hosts a usable timeout. Either way, add a test with two hosts that pins the choice. If F4 is deferred, this still has to be resolved in this change: stop sharing the deadline across hosts.
- Retest: With `connectTimeout=2`, the connection succeeds on a healthy second host after a black-holed first one, with `sslmode=disable` and with `prefer`; the same holds for a third host after two black-holed ones, and when the first host answers after more than 2 s and is rejected by `targetServerType=primary`. A test asserts this.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F3 major: Against a server that accepts TCP but never replies, `sslmode=prefer` with default properties now blocks forever instead of failing after `sslResponseTimeout` (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:144-145` · Confidence: high

- Problem: `socketTimeout` and `loginTimeout` default to 0, so after the 5 s SSL wait the plaintext retry reads the reply to the startup message with no limit. This is the unresponsive server that `sslResponseTimeout` exists for, and with several hosts the driver never moves on to the next one.
- Evidence:
  - fact: Run with default properties: at base (e78c293) the call fails after about 5 s with `Read timed out`; at head and at 37daaed the server receives a StartupMessage on a second connection and the client is still blocked when the probe gives up (20 s at head). With `connectTimeout=0`, base fails after 5 s and head blocks.
  - fact: The socket timeout is set only when `socketTimeout > 0` (`ConnectionFactoryImpl.java:198-199`).
  - inference: A server that stalls at a later step (after authentication, in `readStartupMessages` or the initial queries) also blocks with the default `socketTimeout=0`, but did so before this change. This finding covers only the plaintext retry after an unanswered SSLRequest.
- Reproducer:

  ```java
  ServerSocket silent = new ServerSocket(0); // accept connections, never write
  DriverManager.getConnection(
      "jdbc:postgresql://127.0.0.1:" + silent.getLocalPort() + "/db", "u", "p");
  // current:  never returns
  // expected: SQLException within a bounded time (base: about 5 s)
  ```

- Proposed solution: F4 carries the fix: the plaintext retry gets its own finite limit on every read until authentication completes, also with `connectTimeout=0`, after which `socketTimeout` applies again. If F4 is deferred, this finding still has to be resolved: default properties must fail in bounded time, as at base.
- Retest: The call in the reproducer fails within a bounded time with default properties and with `connectTimeout=0`; so does the same server behind a second host in the URL.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F4 major: `connectTimeout` does not bound a retried connection: the steps of an attempt take their limits from unconnected places, and only the TCP connect gets the time left, computed once per attempt (architecture, change-description)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` · Confidence: high

- Problem: The SSL and GSS response waits, the TLS handshake, and the startup and authentication reads are not limited by the time left, and the reconnects after an `E` reply reuse the value computed before the failed exchange. A retried connection can run far past `connectTimeout`, while commit 40cc939 records that the driver now honours it, and other retries get 1 ms.
- Evidence:
  - fact: Commit 40cc939: "fix: make sure the driver honours connectTimeout when retrying the connection" and "Now we compute the remaining timeout for every attempt."
  - fact: `ConnectionFactoryImpl.java:181` computes `connectTimeout` once; lines 588, 620 and 681 pass it to the replacement `PGStream` after network round trips. The response waits use `SSL_RESPONSE_TIMEOUT`, lowered only to the socket timeout (lines 555-565, 645-655).
  - fact: `pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43` reads `CONNECT_TIMEOUT` again and sets the handshake timeout to the full `connectTimeoutSeconds * 1000`.
  - fact: Run, server replies `E` to SSLRequest after 1500 ms, `connectTimeout=2`, `sslmode=prefer`: the reconnect gets 2000 ms at base and 1999 ms at head, although about 500 ms are left.
  - fact: `remainingConnectTimeout` has one caller, `tryConnect` (`ConnectionFactoryImpl.java:181`).
  - fact: `docs/content/documentation/use.md:161` and `:337` say of `sslResponseTimeout` and `gssResponseTimeout`: "If this is greater than the current connectTimeout then connectTimeout will be used." Lines 561 and 651 compare them only with the socket timeout, as at base, so narrowing the commit message alone does not make this promise true.
  - fact: Run at head and at base, silent server, `sslNegotiation=direct`, `sslResponseTimeout=1000`, `connectTimeout=3`: the socket timeout is set to 1000 and then to 3000 by `MakeSSL.java:43`, and the call fails after about 3 s. The overwrite is older than this change.
  - inference: With `connectTimeout=0`, the direct-negotiation handshake would have no limit, and the GSS encryption token reads (`GssEncAction.java:143-145`) and authentication reads (`GssAction.java:144-161`) are not limited by the time left either.
  - inference: Limiting the authentication reads by `connectTimeout` would make a login slower than it fail, which succeeds today; `connectTimeout` is documented as used for socket connect operations (`PGProperty.java:181`).
- Reproducer:

  ```java
  // server: read SSLRequest, sleep 1500 ms, reply 'E'
  // connectTimeout=2, sslmode=prefer, socketFactory that prints the connect() timeout
  // current:  connect timeout=2000, then 2000 again
  // expected: connect timeout=2000, then about 500
  ```

- Proposed solution: Let one deadline object per host, created in the host loop of `openConnectionImpl`, compute the limit of every step as the smaller of the step's own timeout and the time left:
  
  - The milliseconds are computed without overflow (saturate at `Integer.MAX_VALUE`), and a negative `connectTimeout` is rejected with `Invalid connectTimeout value: -1. Use 0 for no timeout or a positive number of seconds.`
  - A fallback or upgrade retry (no reply to SSLRequest, SQLState 28000) gets its own finite allowance. Time held back from the first attempt is enough only for the SSL response wait, not for a rejection that arrives late.
  - The limit reaches each connect, the reconnects, the SSL and GSS response waits, and the TLS handshake. `MakeSSL.convert` takes it from the deadline instead of setting the full `connectTimeout`, so that with direct negotiation `sslResponseTimeout` still applies.
  - Decide whether it also bounds the startup and authentication reads, including the GSS token exchange. If it does, say so in the `connectTimeout` documentation, since a login slower than the limit then fails. If it does not, say in the commit message which steps are bounded; a fallback retry still needs a finite limit on these reads.
  - After authentication only `socketTimeout` applies. `connectTimeout=0` leaves the deadline unlimited.
  
  Sites to change, under `pgjdbc/src/main/java/org/postgresql/`: `core/v3/ConnectionFactoryImpl.java` lines 145, 168-176, 181, 282 and 789, 296-297, 344, 351, 372, 555-565, 588, 620, 645-658, 681; `ssl/MakeSSL.java:42-43`; `gss/GssEncAction.java:143-145`; `gss/GssAction.java:144-161`. The other connects, reads and limits on the connection path keep their current source.
- Retest: With `connectTimeout=2` and an `E` reply to SSLRequest after 1500 ms, the reconnect's connect timeout is at most about 500 ms. A TLS handshake that stalls on a retried attempt ends within the time left, and a server silent on SSLRequest or GSSENCRequest ends the wait by the smaller of that step's timeout and `connectTimeout`. A stall during authentication ends within the limit, or the documentation or commit message says that `connectTimeout` does not bound it.

### F5 major: The new timeout fallback gets a 1 ms connect timeout when the SSL response wait has used up `connectTimeout` (intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-372` · Confidence: high

- Problem: With the default `sslResponseTimeout=5000`, no `socketTimeout`, and `connectTimeout` of 5 or less, the plaintext retry that commit 37daaed adds cannot connect to a server more than 1 ms away.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:175` returns 1 ms once the deadline has passed; `enableSSL` (lines 645-655) waits `sslResponseTimeout`, lowered only to the socket timeout, regardless of the time left.
  - fact: Run, `connectTimeout=5`, default `sslResponseTimeout`, server silent on SSLRequest and healthy in plaintext, 20 ms connect latency: at 37daaed the retry connects; at head it gets `timeout=1` and fails. `connectTimeout=1` with `sslResponseTimeout=1500` behaves the same.
- Reproducer:

  ```java
  // server: never answers SSLRequest, accepts a plaintext startup; connect latency 20 ms
  // connectTimeout=5, sslmode=prefer, default sslResponseTimeout
  // current:  retry gets connect timeout=1 ms, connection fails
  // expected: connected without SSL
  ```

- Proposed solution: F4 carries the fix: the SSL response wait has to leave time for the retry, or the retry has to get its own allowance. A deadline that the wait may use up completely, with nothing left for the retry, does not resolve this. If F4 is deferred, the fallback attempt still needs a usable connect timeout.
- Retest: With `sslResponseTimeout` >= `connectTimeout` (5000 ms and 5 s; 1500 ms and 1 s), a server silent on SSLRequest but healthy in plaintext with 20 ms connect latency is connected with `sslmode=prefer`.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F21 major: With `sslmode=prefer` or `allow`, the retry after a 28000 rejection gets a 1 ms connect timeout once the rejection has used up `connectTimeout` (intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:342-351` · Confidence: high

- Problem: A rejection that arrives after `connectTimeout` (PAM, LDAP, `auth_delay`) leaves the retry no time, so a `hostnossl` rule under `prefer`, or a server that requires SSL under `allow`, is unreachable when it is more than 1 ms away. The base gave the retry the full `connectTimeout`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:344` (`prefer`) and `:350-351` (`allow`) retry with the `startNanos` of the first attempt; `remainingConnectTimeout` returns 1 once the time has passed (line 175).
  - fact: Run at head with `connectTimeout=2`, a 28000 reply after 2.5 s, and 20 ms connect latency, under `prefer` and under `allow`: the retry's `Socket.connect` gets `timeout=1` and the call fails with the 28000 error, with `SocketTimeoutException: connect timed out` suppressed.
  - fact: The same run with the base `ConnectionFactoryImpl`: the retry's `Socket.connect` gets `timeout=2000` under both modes.
- Reproducer:

  ```java
  // server: reject the first startup with 28000 after 2.5 s; connect latency 20 ms
  // connectTimeout=2, sslmode=prefer (plaintext retry) or sslmode=allow (SSL retry)
  // current:  the retry gets connect timeout=1 ms and the call fails with the 28000 error
  // expected: the retry gets a usable connect timeout (base: 2000 ms)
  ```

- Proposed solution: F4 carries the fix: a retry after a server rejection gets its own allowance, which waiting for the rejection cannot use up. If F4 is deferred, these two retries still need a usable connect timeout.
- Retest: Under `sslmode=prefer` and `allow`, with `connectTimeout=2`, the 28000 reply after 1.99 s, and 50 ms connect latency, the retry connects. With the reply after 2.5 s it connects too, or, if the change bounds authentication by `connectTimeout`, the call fails with a timeout of the first attempt and no retry is made with a 1 ms limit.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F8 minor: The `remainingConnectTimeout` Javadoc says a passed deadline makes the attempt fail quickly, but the 1 ms limits only the TCP connect (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:165-168` · Confidence: high

- Problem: A connect to a near host can succeed within 1 ms, and the attempt then waits on reads that this value does not limit.
- Evidence:
  - fact: Javadoc: "returns 1 (minimum positive timeout) so the attempt fails quickly."
  - fact: Run, server replies `E` to SSLRequest, `connectTimeout=2`, `socketTimeout=3`: the retry on 127.0.0.1 gets `timeout=1`, connects, sends its StartupMessage and fails only 3 s later.
- Suggestion:

  ```java
     * @return remaining time in millis, or 0 if no timeout was set. If the deadline has passed,
     *         returns 1, the smallest positive timeout, since 0 would disable the timeout.
     */
    private static int remainingConnectTimeout(int connectTimeoutMs, long startNanos) {
  ```

- Retest: The comment claims no more than the value limits, or an attempt made after the deadline does fail quickly.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F10 minor: When earlier attempts have used up `connectTimeout`, the error reports a plain connect timeout for a host that was given 1 ms (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174-175` · Confidence: high

- Problem: The user sees `The connection attempt failed.` caused by `connect timed out` and cannot tell that the attempt never had a real chance, or that `connectTimeout` is the setting to change. No log record marks the exhausted budget.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:175` replaces an expired budget with 1 ms and emits nothing.
  - fact: Run, two hosts, first black-holed, `connectTimeout=2`: the second is tried with 1 ms and the call fails with `08001 The connection attempt failed.` / `SocketTimeoutException: connect timed out`.
- Proposed solution: Log or report the exhausted budget where the 1 ms is substituted, for example as the record `connectTimeout (2 s) was used up by earlier attempts. Connecting to db2.example:5432 with a 1 ms timeout; raise connectTimeout to give each attempt more time.` This stays needed after F2, since retries against one host can still use up its budget.
- Retest: An attempt started after the budget ran out, including a retry against the same host, produces an error or log record that names `connectTimeout` as used up.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F11 minor: The `connectTimeout` documentation does not say that one budget now covers retries and hosts (docs-pages)

`docs/content/documentation/use.md:257-259` (outside the diff) · Confidence: high

- Problem: A user with several hosts or `sslmode=prefer` cannot learn that time spent on one attempt is taken from the next, or how this differs from `loginTimeout`.
- Evidence:
  - fact: `use.md:257-258`: "The timeout value used for socket connect operations. If connecting to the server takes longer than this value, the connection is broken."
  - fact: `README.md:126` and `PGProperty.CONNECT_TIMEOUT` (`PGProperty.java:178-181`) likewise describe a timeout for socket connect operations.
  - fact: `ConnectionFactoryImpl.java:296-297` starts the budget once, before the host loop.
- Proposed solution: The scope to document follows F2 and F4: state what one timeout period covers in `use.md`, with `README.md` and `PGProperty` agreeing. If F2 is deferred, the entry has to say that all hosts and retries share one period.
- Retest: The `connectTimeout` entry states what one timeout period covers, and it matches the code.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F23 minor, pre-existing: `connectTimeout` values above 2147483 s overflow the `* 1000`, so the documented maximum 2147484 fails to connect (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` · Confidence: high

- Problem: The change now turns the overflowed value into a 1 ms connect timeout, reported as `connect timed out`, and larger values wrap to short limits. A negative value, which the base rejected as a negative timeout, also becomes 1 ms.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:296`: `int connectTimeoutMs = PGProperty.CONNECT_TIMEOUT.getInt(info) * 1000;`. README.md:126 documents `max(2147484)`.
  - fact: Run at head with 20 ms connect latency: `connectTimeout=2147483` passes 2147483000 to `Socket.connect`; `2147484` and `-1` pass 1 and fail with `connect timed out`; `4294968` passes 704.
  - fact: The same run with the base `ConnectionFactoryImpl`: `2147484` and `-1` fail with `IllegalArgumentException: connect: timeout can't be negative`; `4294968` passes 704.
  - inference: `MakeSSL.java:43` multiplies the same property by 1000 in `int`, so `setSoTimeout` would get a negative value and throw for 2147484 with TLS.
- Reproducer:

  ```java
  // connectTimeout=2147484, server 20 ms away
  // current:  connect timeout=1 ms -> SocketTimeoutException: connect timed out
  // expected: connected
  ```

- Proposed solution: F4 carries the handling: its conversion saturates at `Integer.MAX_VALUE`, here and in `MakeSSL.convert`, and rejects a negative value by name. If F4 is deferred, this is deferred with it.
- Retest: `connectTimeout=2147484` connects to a server 20 ms away with `sslmode=disable` and with `sslmode=require`; `4294968` does not yield a 704 ms limit.
- Disposition: extend_scope
- Follow-up: not filed

### F16 nit: "When the connection attempt began" does not say whether the clock starts per try, per host, or once for all hosts (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164-168` · Confidence: high

- Problem: The file uses "attempt" for a single try with one SSL mode (`tryConnect`), while `startNanos` is taken once for the whole `openConnectionImpl` call.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:164`: "@param startNanos the {@link System#nanoTime()} value when the connection attempt began"; the value is set at line 297, before the host loop.
- Proposed solution: Name the scope that F2 settles on. If F2 is deferred, say that all hosts and retries share the deadline.
- Retest: The `@param` says which tries share the deadline, and it matches the code.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Class C2: The plaintext fallback is triggered by exception type, not by the failed step

Root cause: The `prefer` fallback catches every `SocketTimeoutException` from `tryConnect` instead of the one case where SSLRequest got no reply.

### F1 major: With `sslmode=prefer`, any connect or read timeout, even one after TLS is established, makes the driver retry without SSL and can send the password in clear text (correctness, security, reliability, intent-scope, change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-375` · Confidence: high

- Problem: The catch takes every `SocketTimeoutException` that leaves `tryConnect`, not only the missing reply to SSLRequest. With `socketTimeout` set, a server that is slow to authenticate over TLS gets a second, unencrypted login (if it accepts one), reported only at FINE; `prefer` is the default. A connect timeout or a slow authentication also costs a second attempt, and a GSS response timeout disables SSL and repeats the same GSS request.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:370-372`: `catch (SocketTimeoutException e) {` / `if (sslMode == SslMode.PREFER) {` / `newStream = tryConnectWithoutSsl(...)`. The `try` covers `tryConnect`: socket connect, `enableGSSEncrypted`, `enableSSL`, `sendStartupPacket` and `doAuthentication`.
  - fact: Run at head against a fake server that answers `S`, completes TLS, asks for a cleartext password and stalls (`sslmode=prefer`, `socketTimeout=2`): the server receives the password over TLS, then a second connection sends a plaintext startup packet and the password in clear text. At base there is one connection, which fails with `Read timed out`.
  - fact: Run at head, server answers `N` to SSLRequest and then stalls, `socketTimeout=3`: two connections, failure after 6 s; base: one connection, 3 s.
  - fact: Run at head, `gssEncMode=prefer`, server silent on GSSENCRequest: two connections, each sending a GSSENCRequest; base: one.
  - fact: Commit 37daaed names one trigger: "When the database doesn't respond within sslResponseTimeout, we might want to fallback to non-ssl connection."
- Reproducer:

  ```java
  // fake server: replies 'S' to SSLRequest, completes TLS, asks for a cleartext password, then stalls
  props.setProperty("sslmode", "prefer");
  props.setProperty("socketTimeout", "2");
  DriverManager.getConnection(url, props);
  // current:  a second, unencrypted connection is opened and sends the password in clear text
  // expected: the attempt fails with the read timeout; no second connection
  ```

- Proposed solution: Fall back only when the timeout comes from waiting for the server's reply to SSLRequest, before TLS is set up and before any startup or authentication data is sent. The exception type does not say where it was thrown, so the step that waits (`enableSSL`) has to mark that case for the caller. A connect, GSS or authentication timeout fails the attempt as before.
- Retest: With `sslmode=prefer`: a server that completes TLS and stalls (after the startup packet, or after the password), a server that answers `N` and stalls, and an unreachable host each see one attempt per host. With `gssEncMode=prefer` and a server silent on GSSENCRequest, SSL is not disabled because of that timeout. A server silent on SSLRequest is still retried without SSL.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F7 minor: The `tryConnectWithoutSsl` Javadoc does not match its triggers: it runs after any `SocketTimeoutException` and after a 28000 rejection, but not after a TLS handshake timeout (comments, least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-139` · Confidence: high

- Problem: A maintainer would assume that exactly the SSL negotiation failures reach the plaintext retry, including a handshake timeout.
- Evidence:
  - fact: Javadoc: "Attempts a non-SSL connection after an SSL connection attempt failed." and "so an SSL failure (e.g. timeout during SSL negotiation) should fall back to plaintext."
  - fact: Callers: `ConnectionFactoryImpl.java:342-344` (`INVALID_AUTHORIZATION_SPECIFICATION`) and 370-372 (any `SocketTimeoutException`).
  - fact: `MakeSSL.convert` wraps a handshake `IOException` in a `PSQLException` with `CONNECTION_FAILURE`. Run, server replies `S` and stalls, `connectTimeout=2`: `SSL error: Read timed out` and no second connection.
- Proposed solution: F1 narrows the trigger; then name the two triggers (no reply to SSLRequest, SQLState 28000) and say that a handshake timeout does not fall back, unless the change makes it do so. If F1 is deferred, name the triggers the callers have now and the same exception for the handshake.
- Retest: Every trigger the Javadoc names reaches the method, every path that reaches it is covered by the Javadoc, and the Javadoc's statement about a stalled handshake matches what happens.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F12 minor: The `sslmode` documentation does not say that `prefer` now falls back to plaintext on a timeout (docs-pages)

`docs/content/documentation/use.md:116-117` (outside the diff) · Confidence: high

- Problem: A user of the default mode can get an unencrypted connection from a server that supports SSL but answers slowly, and no page says so.
- Evidence:
  - fact: `use.md:116-117` mentions no timeout fallback; the table in `ssl.md:106` says of `prefer`: "will pay the overhead of encryption if the server supports it".
  - fact: `ConnectionFactoryImpl.java:370-372` retries with `SslMode.DISABLE` on `SocketTimeoutException`.
- Proposed solution: The wording follows F1: state in the `sslmode` entry (and `ssl.md`) that `prefer` retries without SSL when SSLRequest gets no reply within `sslResponseTimeout`. If F1 is deferred, the entry has to say that any connect or read timeout does this.
- Retest: The `sslmode` entry or `ssl.md` names every timeout after which `prefer` connects without SSL.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Findings without a class

### F6 major: No test fails if the `sslmode=prefer` fallback after a `sslResponseTimeout` is removed (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-375` · Confidence: high

- Problem: This is the behavior the first commit adds. Nothing checks the second, plaintext attempt for `prefer`, its absence for other modes, or the exception the caller gets when both attempts fail.
- Evidence:
  - fact: The only test hunk, `ConnectTimeoutTest.java:73-76`, adds a message to an existing assertion.
  - fact: PIT: both mutants of the condition on `ConnectionFactoryImpl.java:371` (forced false and forced true) survived, as did the removal of `addSuppressed` on line 151.
  - fact: Run against a local server silent on SSLRequest: a test needs no PostgreSQL server; at head `prefer` opens a second connection with a StartupMessage and `require` does not.
- Reproducer:

  ```java
  @Test
  void preferFallsBackToPlaintextWhenTheSslRequestGetsNoAnswer() throws Exception {
    List<Integer> codes = new CopyOnWriteArrayList<>(); // request code of each connection
    try (ServerSocket server = new ServerSocket(0, 5, InetAddress.getLoopbackAddress())) {
      new Thread(() -> {
        try (Socket first = server.accept()) {
          DataInputStream in = new DataInputStream(first.getInputStream());
          in.readInt();
          codes.add(in.readInt()); // never answered
          try (Socket second = server.accept()) {
            DataInputStream in2 = new DataInputStream(second.getInputStream());
            in2.readInt();
            codes.add(in2.readInt());
          }
        } catch (IOException ignored) {
        }
      }).start();
      Properties props = new Properties();
      PGProperty.USER.set(props, "u");
      PGProperty.GSS_ENC_MODE.set(props, "disable");
      PGProperty.SSL_MODE.set(props, "prefer");
      PGProperty.SSL_RESPONSE_TIMEOUT.set(props, 1000);
      assertThrows(SQLException.class, () -> DriverManager.getConnection(
          "jdbc:postgresql://127.0.0.1:" + server.getLocalPort() + "/db", props));
    }
    // head: SSLRequest (80877103), then StartupMessage; base: SSLRequest only
    assertEquals(2, codes.size(), codes::toString);
    assertNotEquals(80877103, codes.get(1));
  }
  ```

- Proposed solution: Add a test with a fake server that leaves SSLRequest unanswered: with `sslmode=prefer` a second connection sends a StartupMessage, with `require` there is none, and when the plaintext attempt fails too the thrown exception's cause is the `SocketTimeoutException` with the second failure suppressed.
- Retest: A test with a server that does not answer SSLRequest asserts a plaintext second attempt for `prefer` and none for `require`; it fails when the fallback is removed and when it applies to every `sslmode`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F9 minor: A fallback to plaintext after a timeout is logged without its cause (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:146-147` · Confidence: high

- Problem: When the retry succeeds, the exception that triggered it is discarded, so a reader of the log cannot tell why the connection is unencrypted: a slow server or one that rejected SSL.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:146-147` logs only the host; `originalException` is used only on the failure path (lines 151-155).
- Proposed solution: The FINE record then reads `Downgraded to non-encrypted connection for host db.example:5432`, followed by the attached cause, such as `java.net.SocketTimeoutException: Read timed out` and its stack trace.
- Suggestion:

  ```java
        log(Level.FINE, "Downgraded to non-encrypted connection for host {0}", originalException,
            hostSpec);
  ```

- Retest: After a successful fallback, the downgrade log record carries the exception, or names the reason, that caused it.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F13 minor: No test covers `connectTimeout=0` or an exhausted deadline in `remainingConnectTimeout` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-175` · Confidence: high

- Problem: 0 means no timeout, and an exhausted deadline must not turn into 0. A regression would give every connection a 1 ms connect timeout, or a retry an unbounded one, with the tests still passing.
- Evidence:
  - fact: JaCoCo: line 170 `return 0;` is not executed.
  - fact: PIT: on line 169 `replaced equality check with false` survived; on line 175 `changed conditional boundary` survived, so `remaining == 0` could return 0.
  - fact: Run with a recording `socketFactory` against a server silent on SSLRequest, `sslmode=prefer`: `connectTimeout=0` gives connect timeouts [0, 0]; `connectTimeout=1`, `sslResponseTimeout=1500` gives [1000, 1].
- Reproducer:

  ```java
  // socketFactory whose sockets record the timeout passed to connect(addr, timeout);
  // server never answers SSLRequest; sslmode=prefer, sslResponseTimeout=1500
  // connectTimeout=0 -> recorded [0, 0]
  // connectTimeout=1 -> the retry's timeout is positive, never 0
  ```

- Proposed solution: Assert the timeouts that reach `Socket.connect` through a recording `socketFactory`: 0 on every attempt for `connectTimeout=0`, and a positive value on a retry made after the deadline.
- Retest: Tests assert that `connectTimeout=0` reaches every attempt as 0 and that a retry after the deadline gets a positive timeout; the first fails if the `connectTimeoutMs == 0` return is removed.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F14 nit: No comment now says why an authorization rejection (SQLState 28000) is retried without SSL (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:342-344` · Confidence: medium

- Problem: The new Javadoc speaks of an SSL failure such as a negotiation timeout, so a maintainer could remove this branch and break servers that accept only non-SSL connections.
- Evidence:
  - fact: The change removes "// Try non-SSL connection to cover case like \"non-ssl only db\"" and "// Note: PREFER allows loss of encryption, so no significant harm is made".
- Suggestion:

  ```java
            if (sslMode == SslMode.PREFER
                && PSQLState.INVALID_AUTHORIZATION_SPECIFICATION.getState().equals(e.getSQLState())) {
              // The server may reject the SSL connection yet accept a non-SSL one
              newStream = tryConnectWithoutSsl(info, socketFactory, hostSpec, gssEncMode, connectTimeoutMs, startNanos, e);
  ```

- Retest: The branch or the helper's Javadoc names the case of a server that accepts only non-SSL connections.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F15 nit: The `tryConnectWithoutSsl` Javadoc does not say that `originalException` is what the caller gets if the plaintext attempt fails too (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-139` · Confidence: high

- Problem: A caller could expect the plaintext attempt's error to propagate. The parameter must also be an `SQLException` or an `IOException`, or the final cast fails.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:149-155`: `originalException.addSuppressed(e)`, then `throw (SQLException) originalException` or `throw (IOException) originalException`; the parameter type is `Exception`.
- Proposed solution: State in the Javadoc that a failed plaintext attempt rethrows `originalException` with the new failure suppressed, and that it has to be an `SQLException` or an `IOException`.
- Retest: The Javadoc states which exception the caller gets when both attempts fail.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F18 nit: `Math.min(remaining, Integer.MAX_VALUE)` can never take effect (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:172-174`: the `long remaining` is the `int connectTimeoutMs` minus a non-negative elapsed time, so it cannot exceed `Integer.MAX_VALUE`.
- Suggestion:

  ```java
      return remaining <= 0 ? 1 : (int) remaining;
  ```

- Retest: No unreachable upper clamp remains.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Held until the code is settled

### F17 nit: The first commit says "The failure triggers in GitHub Actions Windows runners" without naming the failure (change-description)

no line · Confidence: high

- Problem: Someone reading `git log`, or holding the same CI error, cannot match it to this commit.
- Evidence:
  - fact: Commit 37daaed, last paragraph: "The failure triggers in GitHub Actions Windows runners." No exception, message, or test is named.
- Proposed solution: Quote the failing test or the exception text in the commit body.
- Retest: The commit body names the exception or the test that failed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Older than this change

### F22 major, pre-existing: The GSS encryption response wait reads `sslResponseTimeout`, so `gssResponseTimeout` has no effect (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555` (outside the diff) · Confidence: high

- Problem: A user who lowers or raises `gssResponseTimeout` gets the `sslResponseTimeout` value instead, whether it is below `connectTimeout` or not.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:555`: `int gssTimeout = PGProperty.SSL_RESPONSE_TIMEOUT.getInt(info);`. No other main code reads `PGProperty.GSS_RESPONSE_TIMEOUT` apart from the `BaseDataSource` accessors.
  - fact: `docs/content/documentation/use.md:336-337`: `gssResponseTimeout` is the "Time in milliseconds to wait for a response after requesting a GSS encrypted connection from the server".
  - fact: Run at head: silent server, `gssEncMode=prefer`, `sslmode=disable`, `gssResponseTimeout=1000`, `connectTimeout=10`: the socket timeout set is 5000 and the call fails after 5.2 s.
  - fact: The same run with the base `ConnectionFactoryImpl` also sets a socket timeout of 5000.
- Reproducer:

  ```java
  // server: accept, never answer GSSENCRequest
  // gssEncMode=prefer, sslmode=disable, gssResponseTimeout=1000
  // current:  Read timed out after 5 s
  // expected: after 1 s
  ```

- Proposed solution: Read `PGProperty.GSS_RESPONSE_TIMEOUT` in `enableGSSEncrypted`.
- Retest: With `gssResponseTimeout=1000` and the default `sslResponseTimeout`, a server silent on GSSENCRequest fails after about 1 s; with `gssResponseTimeout=8000`, after about 8 s.
- Disposition: follow_up
- Follow-up: not filed

### F19 nit, pre-existing: The comment in the `ALLOW` branch says the non-SSL attempt "failed as well", but it is the SSL attempt that failed there (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:361` (outside the diff) · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:360` logs "sslMode==ALLOW, however SSL connection failed as well"; line 361 says "non-SSL failed as well, so re-throw original exception".
  - fact: The same comment is at line 330 of the file at base e78c293.
- Proposed solution: Change the comment to `// SSL failed as well, so re-throw original exception`.
- Retest: The comment names the SSL attempt.
- Disposition: follow_up
- Follow-up: not filed

### F20 nit, pre-existing: The `ALLOW` fallback repeats the retry-and-suppress block of `tryConnectWithoutSsl`; one helper that takes the `SslMode` would serve both (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:345-354` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:347-365` and 143-156 both retry `tryConnect` with another mode, log success, and on failure add the error as suppressed to the first one and rethrow it; they differ in the mode and the wording.
  - fact: At base e78c293 the two blocks were both inline; the change extracts only the `PREFER` one.
- Proposed solution: Give the helper an `SslMode` parameter and the two log messages, and call it from the `ALLOW` branch.
- Retest: One retry-and-suppress block serves both the `PREFER` and `ALLOW` fallbacks.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server: a successful plaintext fallback, the ALLOW upgrade to SSL, and a real TLS session stalling during authentication were not run.
- libpq's per-host connect_timeout and sslmode fallback rules were not read from its documentation; findings that rely on them recall them from memory.
