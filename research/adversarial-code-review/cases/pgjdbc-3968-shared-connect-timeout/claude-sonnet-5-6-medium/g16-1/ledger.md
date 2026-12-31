# Review ledger: fix: honour connectTimeout on retries and fall back to non-SSL when sslResponseTimeout fires under sslMode=prefer

/var/tmp/eval-247/tmp/tmp.69aX9g0y0i/repo · revision 40cc939247af2cbacb61ee9e49cf48cabbe646e3

Result: REQUEST_CHANGES (8 major, 7 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 64 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage from the full :postgresql:test; mutation on a narrowed test set without SslTest after a 30-minute timeout), family-sweep (D1 (connection step time limits) swept, root cause F19); skipped: problem-fit (a bug fix: no claimed user benefit or feature request), result-fidelity (the change computes and emits no result value), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision records changed); failed: none

## Class C1: The plaintext fallback is chosen by exception type

Root cause: The `prefer` fallback is decided from the class of the exception that leaves `tryConnect`, not from whether the SSL request went unanswered.

### F1 major: With `sslmode=prefer`, a read timeout during authentication over an established TLS session makes the driver reconnect without SSL, and a password the server asks for in cleartext then crosses the network unencrypted. (security,correctness,architecture,change-description)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-375` · Confidence: high

- Problem: The catch covers all of `tryConnect`, so it needs only `socketTimeout` and a server that is slow to authenticate (default `sslmode`). The server has already proved it speaks SSL. The same catch also retries after a TCP connect timeout or a GSS response timeout, which have nothing to do with SSL. The retry keeps `gssEncMode`, so it repeats the GSS wait; after a TCP connect timeout with `connectTimeout` set it gets 1 ms. The commit message claims the fallback only for `sslResponseTimeout`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:370-372`: `catch (SocketTimeoutException e) { if (sslMode == SslMode.PREFER) { newStream = tryConnectWithoutSsl(...)`; the `try` covers TCP connect, GSS, SSL, startup and `doAuthentication` (lines 194-282).
  - fact: Run against PostgreSQL 19.0 with SSL on and `ldap` authentication pointed at an unreachable LDAP server, `socketTimeout=2`, through a proxy that logs the bytes: at the head the first connection starts with SSLRequest, the second with a plaintext StartupMessage, and the password is readable in the second; the call fails after 6.1 s. At e78c293f there is one connection and it fails after 4.1 s. At 37daaed the result is the same as at the head.
  - fact: Run against a server that accepts and never replies, `gssEncMode=prefer`: the head fails after 10.0 s with a suppressed second timeout, e78c293f after 5.0 s.
  - fact: Run against a silent server with `gssEncMode=prefer&sslmode=prefer&sslResponseTimeout=2000&socketTimeout=5`: the head and 37daaed fail after 4004 ms, e78c293f after 2002 ms.
  - fact: Commit 37daaed: "When the database doesn't respond within sslResponseTimeout, we might want to fallback to non-ssl connection."
- Reproducer:

  ```java
  // server: hostssl and host entries, an authentication method that asks for the password and then stalls
  props.setProperty("password", "s3cretPass");
  props.setProperty("socketTimeout", "2");   // sslmode left at prefer
  DriverManager.getConnection(url, props);
  // head:     a second, unencrypted connection carries the password
  // expected: SocketTimeoutException after one connection
  ```

- Proposed solution: Fall back only when the timeout happens while waiting for the reply to the SSL request, before any TLS session exists; connect, GSS and authentication timeouts should propagate. The SSL negotiation step knows which phase it is in, the exception class does not.
- Retest: With `sslmode=prefer` and `socketTimeout=1`, a server that completes TLS and then stalls in authentication gets no plaintext connection, and neither does one that answers the SSL request with `N` and then stalls (one connection only); a TCP connect timeout triggers no second attempt. A server that never answers the SSL request still gets the fallback.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F9 minor: The `tryConnectWithoutSsl` comment names "timeout during SSL negotiation" as a case that falls back to plaintext, but a TLS handshake timeout does not. (comments,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-139` · Confidence: high

- Problem: `MakeSSL.convert` wraps a handshake timeout in a `PSQLException` (08006), which is rethrown. A server that answers `S` and hangs, or `sslNegotiation=direct` against a silent one, gets no plaintext attempt.
- Evidence:
  - fact: `ssl/MakeSSL.java:51-53`: `} catch (IOException ex) { throw new PSQLException(GT.tr("SSL error: {0}", ex.getMessage()), PSQLState.CONNECTION_FAILURE, ex);`
  - fact: Run at the head: a server that answers `S` and stays silent, `sslmode=prefer`, `connectTimeout=2`: `SSL error: Read timed out` after 2.0 s, one connection accepted.
- Proposed solution: After F1, name what triggers the retry (an authorization rejection, SQLState 28000, or no reply to the SSL request) and say that a stalled handshake does not, or make a stalled handshake fall back too if that is intended. If F1 is deferred, say that any socket connect or read timeout triggers it, but a stalled handshake does not.
- Retest: A server that sends `S` and nothing else, under `sslmode=prefer`, either gets the plaintext attempt, or the comment no longer says it does.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Class C4: Neither fix has a test

Root cause: The change adds no test with a server that forces a retry.

### F6 major: No test fails if the `sslMode=prefer` fallback after an SSL response timeout is removed or also applies to `sslmode=require`. (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-375` · Confidence: high

- Problem: This fallback is what commit 37daaed fixes. A change that downgrades a `require` connection would also go unnoticed.
- Evidence:
  - fact: With `ConnectionFactoryImpl.java` restored to e78c293f at the head, `./gradlew :postgresql:test --rerun` with SSL tests enabled passes: 18946 completed, 0 failed, 51 skipped.
  - fact: Diff coverage of the full run at the head: line 371 has 1 of 2 branches covered, lines 372 and 374 are reported as not executed.
  - fact: Mutation testing on a narrowed test set (without `SslTest`): replacing the `sslMode == SslMode.PREFER` condition on line 371 with true or with false survived.
- Reproducer:

  ```java
  // server: first accept() stays silent, second is piped to the real PostgreSQL
  PGProperty.SSL_MODE.set(props, "prefer");
  PGProperty.SSL_RESPONSE_TIMEOUT.set(props, 2000);
  try (Connection c = DriverManager.getConnection(fakeServerUrl, props)) {
    // head: connects; e78c293f: SocketTimeoutException
  }
  // same server with sslMode=require: SocketTimeoutException, exactly one accepted connection
  ```

- Proposed solution: Add a test with a local fake or proxy server that leaves the SSLRequest unanswered: with `sslMode=prefer` and a short `sslResponseTimeout` the connection succeeds over a second, plaintext connection; with `sslMode=require` it fails with `SocketTimeoutException` and the server sees one connection.
- Retest: A test exists that fails when the `SocketTimeoutException` catch block is removed, and one that fails when `sslMode=require` falls back to plaintext after the SSL response timeout.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F7 major: No test checks that `connectTimeout` is shared between the first attempt and the retry. (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176` · Confidence: high

- Problem: Commit 40cc939 claims each attempt gets the remaining time, and giving every attempt the full timeout again passes the tests. `connectTimeout=0` (must stay unlimited) and a spent budget (must give 1 ms, not 0, which means no timeout) are untested too.
- Evidence:
  - fact: The only test change adds a failure message to an assertion in `ConnectTimeoutTest.java`.
  - fact: With `ConnectionFactoryImpl.java` restored to e78c293f at the head, `./gradlew :postgresql:test --rerun` with SSL tests enabled passes: 18946 completed, 0 failed, 51 skipped.
  - fact: Diff coverage of the full run at the head: line 170 `return 0;` is not executed. Mutation testing on a narrowed set: replacing `connectTimeoutMs == 0` with false and changing the boundary of `remaining <= 0` both survived.
- Reproducer:

  ```java
  // Recording: a SocketFactory whose Socket.connect(address, timeout) stores timeout
  PGProperty.SOCKET_FACTORY.set(props, Recording.class.getName());
  PGProperty.SSL_RESPONSE_TIMEOUT.set(props, 2000); // first SSLRequest is never answered
  PGProperty.CONNECT_TIMEOUT.set(props, 5);
  // connect, then: assertTrue(timeouts.get(1) <= 3000, timeouts.toString())
  // head: about [5000, 3000]; with the full timeout per attempt: [5000, 5000]
  ```

- Proposed solution: Add a test that records, through `socketFactory`, the timeout each attempt passes to `Socket.connect` across a forced retry, and cover `connectTimeout=0` and a budget spent before the retry.
- Retest: A test fails when each attempt gets the full `connectTimeout` again, and tests cover `connectTimeout=0` and a budget already spent before the retry (the retry must not get 0).
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F8 minor: No test checks which error is reported when the plaintext retry fails too. (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:149-156` · Confidence: high

- Problem: The caller should get the original exception with the retry's failure suppressed; losing either would go unnoticed.
- Evidence:
  - fact: Mutation testing on a narrowed test set (without `SslTest`): removing `originalException.addSuppressed(e)` (line 151) survived, as did replacing the `instanceof SQLException` condition (line 152) with false.
  - fact: No file under `pgjdbc/src/test` calls `getSuppressed`.
- Proposed solution: Add a case where the SSLRequest is left unanswered and the plaintext connection gets a distinguishable error, such as an ErrorResponse, and assert both the thrown exception and its suppressed one.
- Retest: A test fails when the retry's exception is thrown instead of the original one, and when it is not attached as suppressed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Class C5: Connection time limits are computed step by step

Root cause: No single place computes the time limit of each host, attempt and blocking step (F19), so the new `connectTimeout` budget and the existing settings reach only some of them.

### F2 major: With the default `sslmode=prefer` and no `socketTimeout` or `loginTimeout`, a server that accepts TCP and never answers now blocks `getConnection` indefinitely, where it failed after 5 s before. (correctness,reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-372` · Confidence: high

- Problem: The plaintext fallback limits only its TCP connect; its wait for the startup reply uses `socketTimeout`, which defaults to 0. The calling thread is pinned and later hosts are never tried. With `loginTimeout` set the caller returns, at that limit instead of after `sslResponseTimeout`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:181,194` pass the remaining `connectTimeout` only to `socket.connect`; a read timeout is set only `if (socketTimeout > 0)` (lines 198, 259). `PGProperty.java` gives `socketTimeout` and `loginTimeout` the default `"0"`.
  - fact: Run against a ServerSocket that accepts and never writes: at e78c293f the call fails after 5005 ms with defaults and 501 ms with `connectTimeout=2&sslResponseTimeout=500`; at 37daaed and at the head both are still blocked after 30 s. With `loginTimeout=8` the head fails after 8001 ms, the base after 5005 ms. With `sslmode=require` the head still fails after 5006 ms.
- Reproducer:

  ```java
  ServerSocket silent = new ServerSocket(0); // the backlog accepts TCP, nothing is ever sent
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + silent.getLocalPort() + "/test", "u", "p");
  // head:     never returns
  // expected: SQLException in bounded time (e78c293f: about 5 s)
  ```

- Proposed solution: Fix it through F19, which gives the fallback's wait for the server's first reply a bound. If F19 is deferred, take the `SocketTimeoutException` fallback out of this change.
- Retest: Against a server that accepts and never writes, with `sslmode=prefer` and no `socketTimeout` or `loginTimeout`, `getConnection` throws in bounded time, both with default settings and with `connectTimeout=2&sslResponseTimeout=500`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F3 major: `connectTimeout` is now one budget for the whole host list, so an unresponsive first host leaves every later host a 1 ms connect timeout and failover fails. (correctness,reliability,compatibility,change-description)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: This affects any multi-host URL once earlier hosts have used up `connectTimeout` (default 10 s), whether in the TCP connect or in a later read. The healthy host is also cached as `ConnectFail`, so the next connection attempts can skip it. Commit 40cc939 speaks only of retrying a connection, not of hosts sharing a timeout.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:297` sets `long startNanos = System.nanoTime();` before `while (hostIter.hasNext())` (line 315) and never resets it; line 175 returns `remaining <= 0 ? 1 : ...`.
  - fact: Run with `connectTimeout=2`, hosts `10.255.255.1:5432,<PostgreSQL>` and a `socketFactory` that gives the second host 20 ms of connect latency: the head fails after 2004 ms, passing connect timeouts 1999, 1, 1, 1; e78c293f and 37daaed connect.
  - fact: A following call in the same JVM with another unreachable host in front did not try the healthy host at all at the head, and failed.
  - fact: `docs/content/documentation/use.md:494`: "The driver will try once to connect to each of them in order until the connection succeeds."
- Reproducer:

  ```java
  Properties p = new Properties();
  p.setProperty("user", "test");
  p.setProperty("connectTimeout", "2");
  // 10.255.255.1 drops packets; db.example is healthy and reached over a real network
  DriverManager.getConnection("jdbc:postgresql://10.255.255.1:5432,db.example:5432/test", p);
  // head:     SocketTimeoutException, db.example was given 1 ms
  // expected: connects to db.example after about 2 s
  ```

- Proposed solution: Fix it through F19, whose deadline is per candidate host, with `loginTimeout` as the limit on the whole call. If F19 is deferred, take the shared `connectTimeout` budget out of this change, so that each attempt gets the full value again.
- Retest: With `connectTimeout=2`, an unroutable first host and a healthy second host whose TCP connect takes 20 ms, the connection succeeds; also with two distinct unroutable hosts before the healthy one, and with a first host that accepts TCP and stays silent until `socketTimeout=4`.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F4 major: A retry that starts after `connectTimeout` has run out gets a 1 ms connect timeout, so the plaintext fallback and the retries after SQLSTATE 28000 cannot reach a remote server. (reliability,intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174-175` · Confidence: high

- Problem: With `connectTimeout` not longer than `sslResponseTimeout` (5 s by default), an unanswered SSLRequest uses up the budget before the fallback of commit 37daaed starts. A first attempt that is slow in any read, such as slow authentication, does the same to the `sslmode=allow` SSL retry and the `sslmode=prefer` plaintext retry. At e78c293f each retry got the full `connectTimeout`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:645-655` limits the SSL reply wait by `sslResponseTimeout`, shortened only by the socket's read timeout; line 175 returns `1` once the deadline has passed.
  - fact: Run through a proxy that ignores SSLRequest and serves plaintext, with 20 ms of connect latency: at the head `connectTimeout=10` connects after 5.0 s, while `connectTimeout=5` and `3` fail after 5.0 s with a suppressed `SocketTimeoutException: Connect timed out`. At 37daaed all three connect.
  - fact: Run with `connectTimeout=2` against a server that sends ErrorResponse 28000 after 3 s, with a `socketFactory` that records the connect timeout and simulates 20 ms of latency, under `sslmode=allow` and under `prefer`: the retry is given 1 ms at the head, and 2000 ms at e78c293f and 37daaed.
- Proposed solution: Fix it through F19, which gives a retry a usable time. If F19 is deferred, take the shared `connectTimeout` budget out of this change.
- Retest: With 20 ms of connect latency: under `sslmode=prefer` with `sslResponseTimeout=5000`, a server that ignores SSLRequest but serves plaintext is reached with `connectTimeout=3` and `5`; under `sslmode=allow` and `prefer` with `connectTimeout=2`, a server that rejects the first attempt with 28000 after 3 s gets a retry that can connect. Where a failure is intended, the `connectTimeout` documentation says so.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F5 major: The TLS handshake waits for the whole `connectTimeout` in place of both the time left and `socketTimeout`, and reconnects and reply waits can overrun the time left too, although commit 40cc939 says retries honour it. (correctness,architecture,intent-scope,change-description)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` · Confidence: high

- Problem: The reconnects inside GSS and SSL negotiation reuse the value computed before negotiation began, and reply waits use their own timeouts. With `connectTimeout=0` the handshake has no limit even when `socketTimeout` is set; that override of `socketTimeout` is older than this change.
- Evidence:
  - fact: `ssl/MakeSSL.java:42-43`: `int connectTimeoutSeconds = PGProperty.CONNECT_TIMEOUT.getInt(info);` `newConnection.setSoTimeout(connectTimeoutSeconds * 1000);`
  - fact: `ConnectionFactoryImpl.java:588`, `:620` and `:681` open replacement sockets with the `connectTimeout` computed at line 181.
  - fact: Run with `sslmode=allow`, `connectTimeout=3`, against a server that rejects the plaintext startup with SQLSTATE 28000 after 2 s and then answers `S` and stalls: the call fails after 5.0 s, at the head and at e78c293f.
  - fact: Run against a silent server with `connectTimeout=1`, `socketTimeout=3`, `sslResponseTimeout=3000`: the head fails after 6.0 s, 3 s of them in a retry that started after the deadline.
  - fact: Commit 40cc939: "fix: make sure the driver honours connectTimeout when retrying the connection" and "Now we compute the remaining timeout for every attempt."
  - fact: Run against a server that answers `S` and stalls: `sslmode=require&connectTimeout=6&socketTimeout=2` fails after 6008 ms, and with `connectTimeout=0` it is still blocked after 12 s, at the head and at e78c293f.
- Reproducer:

  ```java
  // server: connection 1: wait 2 s, send ErrorResponse 28000; connection 2: send 'S', then nothing
  // client: sslmode=allow, connectTimeout=3
  // head:     fails after about 5 s
  // expected: fails after about 3 s
  ```

- Proposed solution: Fix it through F19, which gives each of these steps its limit. If F19 is deferred, narrow the commit message to the TCP connect; the `socketTimeout` override is then deferred with F19.
- Retest: In the `sslmode=allow` run above the call fails within about `connectTimeout`, and so does a reconnect after an `E` reply to the SSL request made late in the budget; a server that answers `S` and stalls under `connectTimeout=0&socketTimeout=2` fails the call after about 2 s. If the fix is deferred, the commit message claims only the TCP connect.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F19 major: The time limit of each step of opening a connection is computed separately, so 14 of the 21 places that decide or apply one ignore, override or overflow a configured limit. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176` · Confidence: high

- Problem: Hosts, attempts and blocking steps each pick their own value, so `connectTimeout`, `socketTimeout`, `sslResponseTimeout`, `gssResponseTimeout` and `loginTimeout` apply to some paths and not to others. This change adds a budget at one of these places only. Some of the wrong sites are older than the change and have findings of their own.
- Evidence:
  - fact: Runs against local fake servers show limits ignored or exceeded at the head: `gssResponseTimeout`; `socketTimeout` after a GSS `E` reply and during the TLS handshake; `sslResponseTimeout` in direct mode; `DriverManager.setLoginTimeout`; `socketTimeout=2147484`, which fails every attempt.
  - fact: Only the TCP connect receives the remaining `connectTimeout` (`ConnectionFactoryImpl.java:181,194`).
- Proposed solution: Compute the limits in one place: a deadline object, created for each candidate host in `openConnectionImpl`, that holds the settings and returns the limit for a named step. Every step and every replacement socket takes its value from it.
  - Conversion: each seconds setting (`connectTimeout`, `socketTimeout`, `cancelSignalTimeout`) becomes milliseconds in `long`, clamped to `Integer.MAX_VALUE`; a negative `connectTimeout` does not become 1 ms.
  - TCP connect: the time left of `connectTimeout`; 0 means no limit.
  - Encryption reply: `gssResponseTimeout` for GSS and `sslResponseTimeout` for SSL, each further bounded by `socketTimeout` and the time left. A 0 adds no bound and removes none.
  - TLS handshake: bounded by `socketTimeout` and the time left, and in direct mode by `sslResponseTimeout` too.
  - Startup and authentication: `socketTimeout`. A plaintext fallback also needs a bounded wait for the server's first reply when `socketTimeout=0` (F2).
  - Retries: only an unanswered SSL request or an authorization rejection earns one (F1), and the retry gets a usable time, not the 1 ms left (F4), either because the earlier wait ends soon enough or because the retry has time of its own.
  - Login limit: it is decided before `openConnectionImpl`, so this object cannot fix it. `Driver.timeout` has to fall back to `DriverManager.getLoginTimeout()` when the user set no `loginTimeout`.
  Sites: `Driver.java:715-728` (login limit), `Driver.java:390-430` (login wait); `ConnectionFactoryImpl.java:296-297` (budget), `:168-176` (time left), `:194` (TCP connect), `:197-200` and `:259-261` (read limit), `:282`, `:383`, `:388` and `:397` (reads after startup), `:340-376` (retries), `:378` (cancel limit), `:555-574` (GSS reply), `:588` and `:620` (GSS reconnects), `:645-668` (SSL reply and direct handshake), `:681` (SSL reconnect); `ssl/MakeSSL.java:42-43` (handshake) and `:65-66` (read limit); `core/PGStream.java:169-175` and `:256-272` (apply the values); `core/QueryExecutorBase.java:202-205` (cancel connection); `core/QueryExecutorCloseAction.java:89` (close of a rejected host's connection).
- Retest: A table-driven test against local fake servers covers each step (TCP connect, GSS reply, SSL reply, direct and negotiated handshake, each reconnect, authentication) with `connectTimeout`, `socketTimeout`, `sslResponseTimeout`, `gssResponseTimeout` and `loginTimeout`, and each call ends within the limit that applies to that step. It includes a server that answers `S` and stalls under `connectTimeout=0&socketTimeout=2`.

### F10 minor: The `@param startNanos` text says "when the connection attempt began", but one value is taken per `openConnectionImpl` call and shared by every host and retry. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164-168` · Confidence: high

- Problem: A reader concludes that each host gets the full `connectTimeout`, and the opposite is true.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:296-297` sets `connectTimeoutMs` and `startNanos` before the `while (hostIter.hasNext())` loop at line 315.
- Proposed solution: F19's per-host deadline makes the sentence true. If F19 is deferred and the shared budget stays, say that one start time covers all hosts and retries; if the budget is taken out, the comment goes with it.
- Retest: The comment states whether the budget is per host or per `openConnectionImpl` call, and matches the code.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F11 minor: The comment says an attempt past the deadline gets 1 ms "so the attempt fails quickly", but the 1 ms bounds only the TCP connect. (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:165-168` · Confidence: high

- Problem: Where the connect succeeds within 1 ms (loopback, a fast LAN), the attempt goes on and can block for its reply waits, `socketTimeout` or the TLS handshake.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:181,194` pass the value only to `new PGStream`, which uses it in `socket.connect`.
  - fact: Run against a silent server with `connectTimeout=1`, `socketTimeout=3`, `sslResponseTimeout=3000`: the call fails after 6.0 s.
- Proposed solution: F19's limits on every step make the sentence true. If F19 is deferred and the budget stays, say that only the TCP connect is limited to 1 ms; if the budget is taken out, the comment goes with it.
- Retest: After the deadline has passed, a retry against a server that accepts and stays silent ends at once, or the comment claims no more than a 1 ms TCP connect.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F25 minor, pre-existing: A `connectTimeout` above 2147483 s overflows the millisecond conversion and now gives the TCP connect 1 ms, including at the documented maximum of 2147484. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` · Confidence: high

- Problem: A user who sets a very large `connectTimeout` gets the shortest one for the TCP connect, and a negative value also becomes 1 ms. At e78c293f both failed every attempt with `IllegalArgumentException`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:296`: `int connectTimeoutMs = PGProperty.CONNECT_TIMEOUT.getInt(info) * 1000;` and `:175` returns 1 for a non-positive remainder. `docs/content/documentation/use.md:259` gives the range as "seconds max(2147484)".
  - fact: Run with a socket factory that prints the timeout passed to `Socket.connect`: `connectTimeout=2147483` passes 2147482999; `2147484` and `-1` pass 1.
  - fact: At e78c293f `2147484` and `-1` pass -2147483296 and -1000 to `Socket.connect`, and each attempt fails at once with `IllegalArgumentException: connect: timeout can't be negative`.
  - inference: With `sslmode` other than `disable`, `ssl/MakeSSL.java:42-43` still multiplies `connectTimeout` in `int` and would pass a negative value to `setSoTimeout` for `2147484`.
- Reproducer:

  ```java
  // connectTimeout=2147484
  // head:     Socket.connect(address, 1)
  // expected: Socket.connect(address, Integer.MAX_VALUE) or close to it
  ```

- Proposed solution: Fix it with the single conversion that F19 asks for, which computes in `long`, clamps to `Integer.MAX_VALUE` and does not turn a negative setting into 1 ms. If F19 is deferred, this is deferred with it.
- Retest: `connectTimeout=2147484` and `connectTimeout=4000000` pass a timeout of at least 2147483000 ms to `Socket.connect`; `-1` is not turned into 1 ms.
- Disposition: extend_scope
- Follow-up: not filed

## Findings without a class

### F12 minor: The documentation still describes `connectTimeout` as a socket connect limit and does not say that `sslmode=prefer` can now drop to plaintext on a timeout. (change-reach,docs-pages)

`docs/content/documentation/use.md:257-259` (outside the diff) · Confidence: high

- Problem: A user cannot learn that the value covers retries (and, as the code stands, all hosts), or that tuning `sslResponseTimeout` low can leave the connection unencrypted.
- Evidence:
  - fact: `docs/content/documentation/use.md:258`: "The timeout value used for socket connect operations. If connecting to the server takes longer than this value, the connection is broken."
  - fact: `README.md:126` and `PGProperty.java:178-181` say "used for socket connect operations".
  - fact: The `sslmode` and `sslResponseTimeout` entries (`use.md:116`, `:160-161`) and `ssl.md:106` are unchanged and mention no fallback on timeout.
- Proposed solution: Say in the `connectTimeout` descriptions (use.md, README.md, `PGProperty`) which attempts share the value, and in the `sslmode` or `sslResponseTimeout` entry which timeouts lead to an unencrypted retry, as the code behaves after the fixes.
- Retest: The `connectTimeout` descriptions state the scope the code applies, and the documentation of `sslmode=prefer` or `sslResponseTimeout` states that a timeout can lead to an unencrypted connection.

### F13 minor: A downgrade to plaintext caused by a timeout logs only that it happened and discards the exception that caused it. (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:146-147` · Confidence: high

- Problem: When the fallback succeeds, an operator cannot tell a server without SSL from one that stalled.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:146-147` logs only the host at FINE; `originalException` is used only when the fallback also fails.
- Proposed solution: The record then reads `Downgraded to non-encrypted connection for host db.example:5432`, followed by the cause, such as `java.net.SocketTimeoutException: Read timed out`.
- Suggestion:

  ```java
        log(Level.FINE, "Downgraded to non-encrypted connection for host {0}",
            originalException, hostSpec);
  ```

- Retest: With a server that ignores SSLRequest and then accepts plaintext, the downgrade record carries the `SocketTimeoutException`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F14 minor: An attempt made after the `connectTimeout` budget is spent fails with a plain `Connect timed out`, with no sign that it was given 1 ms or which setting ran out. (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` · Confidence: high

- Problem: A healthy host appears to time out at once, and nothing points at `connectTimeout`.
- Evidence:
  - fact: Line 175 substitutes 1 ms without a log record.
  - fact: Run with an unreachable first host and `connectTimeout=2`: the call ends in `The connection attempt failed.` with cause `java.net.SocketTimeoutException: Connect timed out`.
- Proposed solution: When the budget is spent, log it where the host is known (`tryConnect`), at FINE, for example `connectTimeout of 2 s is already spent; connecting to db.example:5432 with a 1 ms timeout`.
- Retest: Spend the budget before an attempt: the log or the exception names `connectTimeout` and the host.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F16 nit: The `tryConnectWithoutSsl` comment does not say that `originalException` is what the caller gets when the plaintext attempt fails too. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-139` · Confidence: high

- Problem: The method also casts it to `IOException` when it is not an `SQLException`, so only those two types may be passed, which the `Exception` parameter type does not show.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:151-155`: `originalException.addSuppressed(e); if (originalException instanceof SQLException) { throw (SQLException) originalException; } throw (IOException) originalException;`
- Proposed solution: Add one sentence: if the plaintext attempt also fails, `originalException` (an `SQLException` or `IOException`) is thrown with that failure suppressed.
- Retest: The comment or the signature states which exception surfaces when both attempts fail.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F18 nit: `Math.min(remaining, Integer.MAX_VALUE)` cannot take effect, since `remaining` is at most the `int` `connectTimeoutMs`. (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` · Confidence: high

- Evidence:
  - inference: `remaining = connectTimeoutMs - elapsedMs` with `elapsedMs >= 0`, since `System.nanoTime()` differences in one JVM do not go negative.
- Suggestion:

  ```java
      return remaining <= 0 ? 1 : (int) remaining;
  ```

- Retest: The redundant `Math.min` is gone and the method still returns a positive value for a spent budget.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Older than this change

### F20 major, pre-existing: The wait for the GSS encryption reply uses `sslResponseTimeout`, so the `gssResponseTimeout` property is never read. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555-563` (outside the diff) · Confidence: high

- Problem: A user who shortens or lengthens `gssResponseTimeout` gets no effect; the wait follows the SSL setting.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:555`: `int gssTimeout = PGProperty.SSL_RESPONSE_TIMEOUT.getInt(info);`
  - fact: `PGProperty.GSS_RESPONSE_TIMEOUT` (`PGProperty.java:296-299`, "Time in milliseconds we wait for a response from the server after requesting a GSS upgrade") is referenced elsewhere only by the getter and setter in `ds/common/BaseDataSource.java:364,373`.
  - fact: Run against a silent server with `gssEncMode=prefer&sslmode=disable&gssResponseTimeout=500&sslResponseTimeout=3000`: the call fails after 3046 ms.
  - fact: The same run at e78c293f fails after 3054 ms.
- Reproducer:

  ```java
  // server accepts TCP and never writes
  // gssEncMode=prefer&sslmode=disable&gssResponseTimeout=500&sslResponseTimeout=3000
  // head:     fails after about 3 s
  // expected: fails after about 0.5 s
  ```

- Proposed solution: Read `PGProperty.GSS_RESPONSE_TIMEOUT` for the GSSENCRequest reply. A user who today tunes this wait through `sslResponseTimeout` then gets the `gssResponseTimeout` value, so the changelog entry should say which setting applies.
- Retest: With `jdbc:postgresql://127.0.0.1:<port>/test` against a server that accepts and never writes and `gssEncMode=prefer&sslmode=disable&gssResponseTimeout=500&sslResponseTimeout=3000`, the call fails after about 0.5 s; with the two values swapped it fails after about 3 s.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: `DriverManager.setLoginTimeout` is ignored, because the `loginTimeout` default "0" keeps the fallback to it from ever running. (correctness)

`pgjdbc/src/main/java/org/postgresql/Driver.java:718-727` (outside the diff) · Confidence: high

- Problem: An application or container that limits logins only through `DriverManager` gets no limit on the whole connection attempt.
- Evidence:
  - fact: `Driver.java:719-727`: `String timeout = PGProperty.LOGIN_TIMEOUT.getOrDefault(props); if (timeout != null) { try { return (long) (Float.parseFloat(timeout) * 1000); } ... } return (long) DriverManager.getLoginTimeout() * 1000;`. `PGProperty.java:396-398` gives the default `"0"`, so `timeout` is never null.
  - fact: Run with `DriverManager.setLoginTimeout(1)` and `sslmode=disable&socketTimeout=4` against a silent server: the call fails after 4001 ms.
  - fact: The same run at e78c293f also fails after 4004 ms; `Driver.java` is not changed by this request.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(1);
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + silentPort + "/test?sslmode=disable&socketTimeout=4", "u", "p");
  // head:     fails after about 4 s
  // expected: fails after about 1 s
  ```

- Proposed solution: Fall back to `DriverManager.getLoginTimeout()` when the `loginTimeout` property is not set by the user.
- Retest: With `DriverManager.setLoginTimeout(1)` and no `loginTimeout` property the call above fails after about 1 s; an explicit `loginTimeout=0` or `loginTimeout=3` still overrides it.
- Disposition: follow_up
- Follow-up: not filed

### F15 minor, pre-existing: `use.md` says `connectTimeout` is used for the SSL response wait when `sslResponseTimeout` is larger, but the code shortens that wait only by `socketTimeout`. (docs-pages)

`docs/content/documentation/use.md:160-161` (outside the diff) · Confidence: high

- Problem: A user who sets `connectTimeout=3` expects the wait to end after 3 s; it ends after 5 s.
- Evidence:
  - fact: `use.md:161`: "If this is greater than the current connectTimeout then connectTimeout will be used." The `gssResponseTimeout` entry (`use.md:337`) has the same sentence.
  - fact: `ConnectionFactoryImpl.java:646-655` compares `sslResponseTimeout` with `pgStream.getNetworkTimeout()`, which is set from `socketTimeout`.
  - fact: Run with `connectTimeout=3` against a server that ignores SSLRequest: the read times out after 5.0 s at e78c293f.
- Proposed solution: In a follow-up, correct both sentences to what the code does, or make the code limit these waits by `connectTimeout`.
- Retest: With `connectTimeout=3` and `sslResponseTimeout=5000`, the documented wait and the measured one agree.
- Disposition: follow_up
- Follow-up: not filed

### F22 minor, pre-existing: `sslResponseTimeout=0` removes `socketTimeout` from the wait for the SSL or GSS encryption reply, so a silent server blocks the connection attempt indefinitely. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651-655` (outside the diff) · Confidence: high

- Problem: It takes `sslResponseTimeout=0` with a positive `socketTimeout` and a server that does not answer the request.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:651-655`: `if (currentTimeout > 0 && currentTimeout < sslTimeout) { sslTimeout = currentTimeout; } pgStream.setNetworkTimeout(sslTimeout);` With `sslTimeout == 0` the condition is false and the socket gets 0, which is no limit. `:561-565` does the same for GSS.
  - fact: Run against a silent server with `sslResponseTimeout=0&socketTimeout=2`, once with `sslmode=require` and once with `gssEncMode=prefer&sslmode=disable`: both calls were still blocked after 12 s.
  - fact: Both calls were still blocked after 12 s at e78c293f too.
- Reproducer:

  ```java
  // server accepts TCP and never writes
  // sslmode=require&sslResponseTimeout=0&socketTimeout=2
  // head:     still blocked after 12 s
  // expected: fails after about 2 s
  ```

- Proposed solution: Treat 0 as "no limit of its own" in both places, so that a positive `socketTimeout` still bounds the reply wait.
- Retest: With `jdbc:postgresql://127.0.0.1:<port>/test` against a server that accepts and never writes and `sslResponseTimeout=0&socketTimeout=2`, both `sslmode=require` and `gssEncMode=prefer&sslmode=disable` fail after about 2 s.
- Disposition: follow_up
- Follow-up: not filed

### F23 minor, pre-existing: With `sslNegotiation=direct`, `sslResponseTimeout` is set and then overwritten before the handshake reads, so it never limits the wait. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:655-658` (outside the diff) · Confidence: high

- Problem: The handshake waits for `connectTimeout` instead, and with `connectTimeout=0` it waits indefinitely.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:655-658` calls `pgStream.setNetworkTimeout(sslTimeout)` and then `MakeSSL.convert`; `ssl/MakeSSL.java:42-43` sets `newConnection.setSoTimeout(connectTimeoutSeconds * 1000)` on the socket layered over the same connection before `startHandshake()`.
  - fact: Run against a silent server with `sslNegotiation=direct&sslmode=require&sslResponseTimeout=500`: `connectTimeout=4` fails after 4075 ms; `connectTimeout=0` was still blocked after 12 s.
  - fact: At e78c293f the same runs give 4109 ms and, with `connectTimeout=0`, still blocked after 12 s.
- Reproducer:

  ```java
  // server accepts TCP and never writes
  // sslNegotiation=direct&sslmode=require&sslResponseTimeout=500&connectTimeout=0
  // head:     still blocked after 12 s
  // expected: fails after about 0.5 s
  ```

- Proposed solution: In direct mode, make the handshake honor the `sslResponseTimeout` (and `socketTimeout`) bound that `enableSSL` computed, for example by passing the handshake limit to `MakeSSL.convert`.
- Retest: With `jdbc:postgresql://127.0.0.1:<port>/test` against a server that accepts and never writes and `sslNegotiation=direct&sslmode=require&sslResponseTimeout=500`, the call fails after about 0.5 s both with `connectTimeout=4` and with `connectTimeout=0`.
- Disposition: follow_up
- Follow-up: not filed

### F24 minor, pre-existing: The reconnect after an `E` reply to the GSS request drops `socketTimeout`, so the following SSL reply wait can exceed it. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:585-589` (outside the diff) · Confidence: high

- Problem: It applies to `gssEncMode=prefer` against a server or proxy that answers `E`. The new socket has no read timeout until after SSL negotiation, so `enableSSL` waits the full `sslResponseTimeout`, and indefinitely if that is 0.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:588-589` returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`, which sets no `SO_TIMEOUT`; `socketTimeout` is applied again only at `:259-261`, after `enableSSL`. The SSL `E` path (`:681`) uses `new PGStream(pgStream, connectTimeout)`, which copies it.
  - fact: Run with `gssEncMode=prefer&sslmode=require&socketTimeout=1&sslResponseTimeout=4000` against a server that answers `E` on the first connection and nothing on the second: the call fails after 4004 ms. Without the GSS step the same settings fail after 1001 ms.
  - fact: The run fails after 4005 ms at e78c293f too; with `sslResponseTimeout=0` it is still blocked after 12 s at e78c293f and at the head.
- Reproducer:

  ```java
  // connection 1: reply 'E'; connection 2: silent
  // gssEncMode=prefer&sslmode=require&socketTimeout=1&sslResponseTimeout=4000
  // head:     fails after about 4 s
  // expected: fails after about 1 s
  ```

- Proposed solution: Build the replacement stream with `new PGStream(pgStream, connectTimeout)`, which carries `SO_TIMEOUT` and the other socket options over. It has to replace the `pgStream.close()` before it as well, because it reads the options from the old socket and closes it itself.
- Retest: In the run above the call fails after about 1 s, also with `sslResponseTimeout=0`.
- Disposition: follow_up
- Follow-up: not filed

### F26 minor, pre-existing: `socketTimeout=2147484`, the documented maximum, overflows to a negative value and every connection attempt fails with "Something unusual has occurred". (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:197-200` (outside the diff) · Confidence: high

- Problem: The same unchecked `* 1000` is applied to `socketTimeout` in `MakeSSL` and to `cancelSignalTimeout` and `connectTimeout`.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:198-199`: `if (socketTimeout > 0) { newStream.setNetworkTimeout(socketTimeout * 1000); }`. `PGProperty.java:678` says "seconds max(2147484)".
  - fact: Run with `sslmode=disable&socketTimeout=2147484`: fails at once with `IllegalArgumentException: timeout can't be negative`.
  - inference: `:260`, `ssl/MakeSSL.java:43,66` and `:378` (`cancelSignalTimeout`) multiply the same way and would overflow for such values.
  - fact: The same run fails the same way at e78c293f.
- Reproducer:

  ```java
  // sslmode=disable&socketTimeout=2147484
  // head:     IllegalArgumentException: timeout can't be negative
  // expected: connects
  ```

- Proposed solution: Convert seconds to milliseconds in one helper that clamps to `Integer.MAX_VALUE`.
- Retest: `socketTimeout=2147484` connects to a healthy server, with `sslmode=disable` and with `sslmode=require`.
- Disposition: follow_up
- Follow-up: not filed

### F17 nit, pre-existing: The comment "non-SSL failed as well" in the `sslMode=ALLOW` branch names the wrong attempt: there the SSL retry is the one that failed. (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:361` (outside the diff) · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:347-363` retries with `SslMode.REQUIRE`, logs `however SSL connection failed as well`, then comments `// non-SSL failed as well, so re-throw original exception`. The comment is the same at e78c293f.
- Proposed solution: In a follow-up, or in passing, reword line 361 to `// SSL failed as well, so re-throw original exception`.
- Retest: The comment names the SSL attempt as the one that failed.
- Disposition: follow_up
- Follow-up: not filed
