# Review ledger: fix: allow fallback to non-SSL connection when sslMode=prefer and sslResponseTimeout kicks in; honour connectTimeout when retrying

file:///var/tmp/eval-247/tmp/tmp.DZNtwpokfJ/repo · revision 40cc939247af2cbacb61ee9e49cf48cabbe646e3

Result: REQUEST_CHANGES (8 major, 12 minor, 3 nit)
Axes run: correctness (single, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), reliability (single, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), tests (single, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium, not read: 0 of 60 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), measurements (diff coverage: 16 of 26 changed lines; diff mutation: 16 mutants, 8 killed, 7 survived, 1 not reached. The tests that need a PostgreSQL server could not run.), family-sweep (time left to connect (FAM1): 8 sites, 7 wrong; root-cause finding F25); skipped: result-fidelity (the change computes no value users read as a result), concurrency-lifecycle (no thread, lock, shared state, or change of resource ownership), performance (no code on a per-request, per-item, or looping hot path), formats (no hand-written format changed), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: A complete login against a real PostgreSQL server, including the sslmode=allow and SQLSTATE 28000 retries and a real GSS handshake: no server was available, so these were checked against a fake local server or by reading, and the driver's database tests could not run

## Class C1: No single place decides how much of `connectTimeout` a connect gets

Root cause: The limit, the start of the clock, the subtraction, and the moment of use are decided in separate places instead of once when a socket is opened, so a connect gets 1 ms, an overflowed value, or a value from before the wait; F25 carries the fix.

### F3 major: `connectTimeout` is now one budget for the whole host list, so once the first host has used it up, every later host gets 1 ms to connect (correctness, architecture, compatibility, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: Failover to a healthy host fails unless its TCP connect completes within 1 ms, whatever `sslmode` is. Neither commit message mentions the host list; they speak only of retries such as the SSL fallback.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297` takes `startNanos` before `while (hostIter.hasNext())` at line 315, and line 340 passes it to `tryConnect` for every host. `remainingConnectTimeout` returns 1 once the budget is spent (line 175).
  - fact: Run with an unreachable first host and a healthy second one with a simulated connect time of 20 ms, `connectTimeout=2&sslmode=disable`: the base gives the second host 2000 ms and connects; the head gives it 1 ms and fails with `SocketTimeoutException: Connect timed out`. With default settings the head fails the same way after 10 s.
  - fact: The first host need not be unreachable. Run with `connectTimeout=2&sslmode=disable` and a first host that rejects the login after 2.5 s: the base gives the healthy second host 2000 ms and connects; the head gives it 1 ms and fails.
  - inference: A first host that logs in slowly but has the wrong role for `targetServerType` has the same effect: the loop continues at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:394` with the same `startNanos`.
  - fact: docs/content/documentation/use.md, "Connection Fail-over": "The driver will try once to connect to each of them in order until the connection succeeds."
- Reproducer:

  ```java
  // 10.255.255.1 drops packets; "healthy" accepts connections and is more than 1 ms away
  DriverManager.getConnection(
      "jdbc:postgresql://10.255.255.1:5432,healthy:5432/test?connectTimeout=2&sslmode=disable", props);
  // current:  "healthy" is tried with a 1 ms connect timeout and fails
  // expected: "healthy" is tried with about 2000 ms, as before the change
  ```

- Proposed solution: F25 carries the fix: it starts the clock once per host, so retries against one host still share the budget, which is what the commit message asks for. If F25 is deferred, this is deferred with it, and 40cc9392 comes out of the change, which gives each host the full `connectTimeout` again.
- Retest: With `connectTimeout=2` and the hosts [unreachable, healthy], the healthy host is tried with about 2000 ms; with [unreachable, unreachable, healthy], the third host is too; with a first host that rejects the login after 2.5 s under `sslmode=disable`, the second host is too; and with a first host that accepts the connection but ignores SSLRequest under `sslmode=require` for longer than `connectTimeout`, so is the second.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F4 major: A retry gets 1 ms to connect once `connectTimeout` is used up, so the new non-SSL fallback fails whenever `connectTimeout` is not longer than `sslResponseTimeout` (correctness, intent-scope, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371-372` · Confidence: high

- Problem: `sslResponseTimeout` defaults to 5 s, so with `connectTimeout=5` or less the wait for the SSL response spends the whole budget, and the fallback then fails against any server more than 1 ms away. The SSL retry of `sslmode=allow` and the non-SSL retry after a rejected TLS login have the same problem: both worked before this change.
- Evidence:
  - fact: Run with a server that ignores SSLRequest and has a simulated connect time of 20 ms: with `connectTimeout=5`, `connectTimeout=2`, or `sslResponseTimeout=12000`, the fallback connects with timeout 1 and fails with `Connect timed out`. With the default settings it gets about 4970 ms and connects. At 37daaed1 all of these connect.
  - fact: Run with `sslmode=allow&connectTimeout=2` and a server that takes 2.5 s to reject the plaintext login with SQLSTATE 28000: the base retries with 2000 ms and connects over TLS; the head retries with 1 ms and fails.
  - fact: Run with `sslmode=prefer&connectTimeout=2` and a server that rejects the TLS login with SQLSTATE 28000 after 2.5 s (the retry at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344`): the base retries with 2000 ms and connects; the head retries with 1 ms and fails with the 28000 error and a suppressed `Connect timed out`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645-653` limits the wait for the SSL response by the socket's network timeout, not by `connectTimeout`. docs/content/documentation/use.md:161 says otherwise: "If this is greater than the current connectTimeout then connectTimeout will be used."
  - fact: The wait for the GSS answer can use up the budget in the same way: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555-565` limits it by `sslResponseTimeout` and the network timeout only, while docs/content/documentation/use.md:337 makes the same promise for `gssResponseTimeout`.
- Reproducer:

  ```java
  // the server ignores SSLRequest, accepts a plaintext login, and is more than 1 ms away
  DriverManager.getConnection("jdbc:postgresql://host/db?connectTimeout=5", props);
  // current:  the fallback calls Socket.connect(address, 1) and fails
  // expected: connects without SSL
  ```

- Proposed solution: F25 carries the fix: a retry that starts with little or nothing left gets a stated, usable minimum instead of 1 ms. If F25 is deferred, this is deferred with it, and 40cc9392 comes out of the change; at 37daaed1 the fallback gets the full `connectTimeout`.
- Retest: Against a server that ignores SSLRequest and takes 20 ms to connect, sslmode=prefer connects without SSL for connectTimeout=5 and connectTimeout=2 with the default sslResponseTimeout, and for sslResponseTimeout=12000 with the default connectTimeout. With sslmode=allow, connectTimeout=2, and a rejection of the plaintext login after 2.5 s, the SSL retry connects too. With sslmode=prefer, connectTimeout=2, and a TLS login rejected with SQLSTATE 28000 after 2.5 s, the non-SSL retry connects.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F5 major: The commit message says the remaining timeout is computed "for every attempt", but the reconnects after a refused SSL or GSS request still use the value from the start of `tryConnect` (correctness, change-description, intent-scope, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` · Confidence: high

- Problem: Connecting can still exceed `connectTimeout` by the time spent waiting for the refusal.
- Evidence:
  - fact: Message of 40cc9392: "Now we compute the remaining timeout for every attempt."
  - fact: `connectTimeout` is computed once at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` and passed to `enableGSSEncrypted` (line 249) and `enableSSL` (line 255), which open new sockets with it at lines 588, 620, and 681.
  - fact: Run with `connectTimeout=2` and a server that answers `E` after 1.5 s: the reconnect gets 2000 ms at the base and still about 2000 ms at the head, for SSLRequest and for GSSENCRequest with `gssEncMode=prefer`. About 500 ms are left at that point.
  - fact: Run with `connectTimeout=2&gssEncMode=prefer&sslmode=disable` and a server that answers `G` to GSSENCRequest after 1.5 s, after which GSS authentication fails (line 620): the reconnect gets about 2000 ms again.
  - fact: The old value can be used twice in one `tryConnect`. Run with `connectTimeout=2&gssEncMode=prefer` and a server that answers `E` after 1.5 s to GSSENCRequest and again to SSLRequest: all three connects get about 2000 ms, the last one 3.1 s after the start.
- Reproducer:

  ```java
  // the server answers the first SSLRequest with 'E' after 1.5 s
  DriverManager.getConnection("jdbc:postgresql://host/db?connectTimeout=2", props);
  // current:  the reconnect calls Socket.connect(address, ~2000)
  // expected: the reconnect gets what is left, ~500, or a stated minimum if that is larger
  ```

- Proposed solution: F25 carries the fix: each reconnect asks for the time left when it opens its socket. The usable minimum of F25 has to come with it: with the present 1 ms floor, a server that answers `E` after 3 s under `connectTimeout=2`, which connects today, would fail. If F25 is deferred, 40cc9392 comes out of the change and the claim goes with it. If F25 is done without these reconnects, narrow the message to the retries that `openConnectionImpl` makes.
- Retest: Either: with connectTimeout=2, the reconnect gets the time left (about 500 ms) or the stated minimum if that is larger, and not about 2000 ms, after `E` to SSLRequest after 1.5 s, after `E` to GSSENCRequest after 1.5 s under gssEncMode=prefer, and after `G` to GSSENCRequest after 1.5 s followed by a failed GSS authentication; where `E` answers both requests, the second reconnect gets no more than the first; and a server that answers `E` after 3 s still connects. Or: the commit message no longer claims every attempt.

### F25 major: How much time `connectTimeout` allows is decided in eight places, and seven of them get it wrong for some input (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176` · Confidence: high

- Problem: The limit, the start of the clock, the subtraction, and the moment it is applied are decided separately, so a fix in one place leaves the others wrong. The result is either a 1 ms connect to a healthy server or a reconnect that ignores the time already spent.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297` starts the clock once for all hosts. Run with `connectTimeout=2&sslmode=disable`, a first host that rejects the login after 2.5 s, and a healthy second host with a simulated connect time of 20 ms: the base gives the second host 2000 ms and connects; the head gives it 1 ms and fails with `Connect timed out`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` turns a spent budget into 1 ms. Run with `connectTimeout=2` and a server that rejects the TLS login with SQLSTATE 28000 after 2.5 s: the base retries without SSL with 2000 ms and connects; the head retries with 1 ms and fails.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` computes the remaining time once per `tryConnect`, and lines 588, 620, and 681 open further sockets with that value. Run with `connectTimeout=2&gssEncMode=prefer` and a server that answers `E` after 1.5 s to GSSENCRequest and again to SSLRequest: all three connects get about 2000 ms, the last one 3.1 s after the start.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` and `pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43` each multiply the setting by 1000 as an `int`. With `connectTimeout=2147484`, the documented maximum, the first leads to a 1 ms connect. Where that connect succeeds, the second fails with `IllegalArgumentException: timeout can't be negative`.
  - fact: Run with a prototype of the proposed solution and a minimum of 1000 ms: the inputs above all connect. The second host gets 2000 ms, and the retry after the rejected TLS login and both reconnects after `E` get 1000 ms. With `connectTimeout=0`, every connect still gets 0.
  - fact: Run with the same prototype, `connectTimeout=5`, and an unreachable host, without a fix for F1: the host is dialed a second time for 1000 ms and the call fails after about 6 s. `ConnectTimeoutTest.timeout` allows a deviation of less than 500 ms from 5 s.
- Reproducer:

  ```java
  // The first host rejects the login after 2.5 s; the second is healthy and 20 ms away.
  DriverManager.getConnection(
      "jdbc:postgresql://slow-reject:5432,healthy:5432/db?connectTimeout=2&sslmode=disable", props);
  // current:  "healthy" gets Socket.connect(address, 1) and fails
  // expected: "healthy" gets Socket.connect(address, ~2000)

  // The server answers E after 1.5 s, first to GSSENCRequest and then to SSLRequest.
  DriverManager.getConnection(
      "jdbc:postgresql://host/db?connectTimeout=2&gssEncMode=prefer", props);
  // current:  connect timeouts of about 2000, 2000, 2000
  // expected: the second and third get what is left of 2000, or the stated minimum
  ```

- Proposed solution: Compute the value in one place, at the moment a socket is opened. `remainingConnectTimeout`, or a small deadline object that replaces its two parameters, should own these decisions:
  - the limit: the setting converted to milliseconds as `long` and capped at `Integer.MAX_VALUE`, with 0 still meaning no limit;
  - the start: taken once per host, before the first attempt to connect to it. `loginTimeout` already limits the whole call;
  - the minimum: a stated, usable time for a connect that starts when little or nothing is left, never more than the setting itself. Connecting can then exceed `connectTimeout` by up to that amount for each reconnect.
  
  Every place that opens a socket for a login then asks for the value instead of receiving a number computed earlier. Limiting the waits for the SSL and GSS answers to the time left, as the documentation describes, does not replace the minimum, since it leaves nothing for the retry.
  
  Reject a negative setting before the first connect. For `connectTimeout=-1`:
  
  connectTimeout parameter value must be zero or a positive number of seconds but was: -1
  
  Fix F1 with it: while a TCP connect timeout still triggers the fallback, an unreachable host is dialed again for the length of the minimum. If all this is more than the change should carry, take 40cc9392 out: every connect then gets the full `connectTimeout`, as before.
  
  The places that decide the value:
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296`: converts the setting; overflows, and lets a negative value through
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297`: starts the clock; once for all hosts instead of once per host
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176`: subtracts the elapsed time; returns 1 ms when none is left
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181`: computes the value for the connect at line 194; right, since the socket is opened next, but the three reconnects below reuse the number
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:588`: reconnect after `E` to GSSENCRequest; stale value
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:620`: reconnect after failed GSS authentication; stale value
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:681`: reconnect after `E` to SSLRequest; stale value
  - `pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43`: converts the setting again for the handshake read timeout; overflows. It needs only the shared conversion, not the remaining time.
- Retest: With connectTimeout=2 and servers that take 20 ms to connect: a healthy second host gets about 2000 ms after a first host that rejects the login after 2.5 s, and the non-SSL retry connects after a TLS login rejected with SQLSTATE 28000 after 2.5 s. Each reconnect after `E` to GSSENCRequest, after `E` to SSLRequest, after both in turn, and after `G` followed by a failed GSS authentication gets the time left at that moment or the stated minimum, not the value from the start; or the commit message no longer claims these reconnects. connectTimeout=2147484 connects in plaintext and over TLS, and connectTimeout=0 still passes 0 to every connect.

### F9 minor: `connectTimeout=2147484`, the documented maximum, overflows to a negative value, which now becomes a 1 ms connect timeout (correctness, least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` · Confidence: high

- Problem: The setting never worked, but the error used to name the negative timeout. Now a healthy host looks unreachable. A negative setting such as `connectTimeout=-1` is treated the same way.
- Evidence:
  - fact: docs/content/documentation/use.md:259: "The timeout is specified in seconds max(2147484)". 2147484 * 1000 exceeds `Integer.MAX_VALUE` by 353.
  - fact: Run against a healthy server with a simulated connect time of 20 ms, for 2147484 and for -1: the base fails with the cause `IllegalArgumentException: connect: timeout can't be negative`; the head connects with timeout 1 and fails with `SocketTimeoutException: Connect timed out`. 2147483 connects at both.
  - fact: `MakeSSL.java:42-43` has the same multiplication for the handshake timeout.
  - fact: Values above the documented maximum can overflow to a short timeout or to none, at the base and at the head, with no error: run with `connectTimeout=4294968`, the connect gets 704 ms; with `connectTimeout=536870912`, it gets 0, which means no limit.
- Proposed solution: F25 carries the fix: one conversion as `long`, capped at `Integer.MAX_VALUE`, for the connect and for the handshake in `MakeSSL.convert`, and an error for a negative setting. If F25 is deferred, this is deferred with it, and 40cc9392 comes out of the change, which brings back the error that names the negative timeout.
- Retest: connectTimeout=2147484 connects to a server with a 20 ms connect time, with sslmode=disable and over TLS. connectTimeout=4294968 does not connect with 704 ms: it is capped or rejected. connectTimeout=-1 does not produce a 1 ms connect: it is rejected with an error that names the setting, or has a documented meaning.

### F13 minor: Nothing reports that an attempt ran with a 1 ms timeout because `connectTimeout` was already used up (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:171-175` · Confidence: high

- Problem: The user reads that a healthy host timed out and does not learn that an earlier attempt spent the time.
- Evidence:
  - fact: Run with `sslmode=allow&connectTimeout=2` and a server that takes 2.5 s to reject the plaintext login: the SSL retry gets 1 ms, and the only trace is the suppressed `SocketTimeoutException: Connect timed out`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` returns 1 without a record or a distinct exception.
- Proposed solution: F25 removes the cause: once a retry has a usable connect timeout, no attempt runs with a token one. If F25 is deferred, this is deferred with it, and 40cc9392, which adds the 1 ms timeout, comes out of the change.
- Retest: No attempt starts with a token timeout after the budget is spent, or, where one does, the exception or one of its suppressed exceptions names `connectTimeout` as the reason.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Findings without a class

### F1 major: With `sslmode=prefer`, any socket timeout triggers the plaintext retry, so a slow login over an established TLS connection makes the driver resend the login, password included, without encryption (correctness, architecture, security, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: The commit describes a fallback for a server that does not answer the SSL request, but the catch covers the TCP connect, the GSS request, and the whole login too. `prefer` is the default, and the only trace of the downgrade is a FINE log record. Where no encryption was in use, the retry only adds a second wait.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-372` checks the exception type and `sslMode == SslMode.PREFER`. The `tryConnect` call it guards runs from the TCP connect (line 194) to `doAuthentication` (line 282).
  - fact: Run with a fake server that completes TLS and then goes silent, `socketTimeout=1`: whether it stalls after the startup packet or after the password message, the head opens a second connection, sends the startup packet in plaintext, and answers a cleartext password request there with the password. At the base the call fails with `SocketTimeoutException: Read timed out` and opens no second connection.
  - fact: Run with a server that answers `N` to SSLRequest and nothing to the startup packet, `socketTimeout=3`: the base fails after 3 s with one startup packet, the head after 6 s with two. The first attempt was already unencrypted.
  - fact: Run with a server that ignores GSSENCRequest, `gssEncMode=prefer&sslResponseTimeout=1000`: the base fails after 1 s; the head sends GSSENCRequest again on a second connection and fails after 2 s, because line 145 passes the same `gssEncMode` on.
  - fact: Message of 37daaed1: "When the database doesn't respond within sslResponseTimeout, we might want to fallback to non-ssl connection."
- Reproducer:

  ```java
  // sslmode=prefer (default). The server answers SSLRequest with 'S', completes TLS,
  // requests a cleartext password, reads it, then stalls.
  DriverManager.getConnection("jdbc:postgresql://host/db?socketTimeout=1", "u", "secret");
  // current:  after 1 s a second connection sends the startup packet and "secret" without TLS
  // expected: SQLException caused by SocketTimeoutException, nothing in plaintext
  ```

- Proposed solution: The catch decides by exception type; it should decide by the step that timed out. Only the read of the SSLRequest answer in `enableSSL` (line 667) should lead to a non-SSL retry, for example through a dedicated exception thrown there; every other timeout propagates as before. Excluding single cases in the catch, such as connect timeouts, would still miss the timeouts during authentication.
- Retest: With sslmode=prefer: a server that goes silent after the TLS handshake gets no plaintext connection, whether it stalls after the startup packet or after the password message; a server that answers `N` and then stalls sees one startup packet; a server silent on GSSENCRequest does not receive it twice; a host whose TCP connect times out is dialed once; a server silent on SSLRequest still gets the non-SSL attempt.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F2 major: With default settings, a server that accepts the connection and never answers now blocks `getConnection` forever instead of failing after 5 seconds (compatibility, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: The plaintext fallback sends a startup packet and waits for the reply with no read timeout, because `socketTimeout` and `loginTimeout` both default to 0. With several hosts in the URL, the driver never moves on to the next one, so failover from a hung server stops working.
- Evidence:
  - fact: Run with default settings and a server that accepts and never replies: the base fails after 5 s with "The connection attempt failed."; the head is still blocked after 20 s in `doAuthentication`, called through `tryConnectWithoutSsl`.
  - fact: The same server followed by a healthy one in the URL: the base connects to the healthy host after about 5 s; the head has not tried it after 20 s.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:198-200` sets a read timeout only `if (socketTimeout > 0)`, and the connect timeout bounds only the opening of the socket.
  - fact: `PGProperty.java:778-779` on `sslResponseTimeout`: "there are reports of the server not responding due to a failover without a timeout here, the client can wait forever".
- Reproducer:

  ```java
  try (ServerSocket silent = new ServerSocket(0)) { // the backlog accepts, nothing answers
    DriverManager.getConnection(
        "jdbc:postgresql://localhost:" + silent.getLocalPort() + "/test", "u", "p");
    // before the change: SQLException after about 5 s
    // current:           never returns
    // expected:          SQLException within a bounded time
  }
  ```

- Proposed solution: Limit how long the fallback waits for the first reply to its startup packet, for example by `sslResponseTimeout`, and restore the configured network timeout once the server has answered. With that limit the call fails after about 10 seconds at the defaults instead of 5, which the change should state. The remaining `connectTimeout` cannot serve as this limit: with `connectTimeout=5` nothing is left of it by then.
- Retest: With default settings, a server that accepts connections and never sends a byte makes `getConnection` fail within a bounded time, and with that server first and a healthy one second in the URL, the driver connects to the second.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F6 major: No test covers the plaintext fallback after an SSL response timeout, the behavior the first commit adds (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: Removing the fallback, or extending it to `sslmode=require` so that a mode that demands encryption connects in plaintext, leaves the suite green.
- Evidence:
  - fact: The change edits one test, `ConnectTimeoutTest.timeout`, and only adds a failure message to its assertion. No test under `pgjdbc/src/test` sets `sslResponseTimeout`.
  - fact: Mutation run without a PostgreSQL server, line 371 `if (sslMode == SslMode.PREFER)`: the condition replaced with `false` and with `true` both survive; no test reaches line 148 `return stream;`.
  - fact: Run with line 371 changed to `if (true)`: a server that ignores SSLRequest gets a plaintext login under `sslmode=require`, and `ConnectTimeoutTest` still passes.
  - inference: A PostgreSQL server in CI does not close the gap: a healthy one answers SSLRequest at once, so no database test reaches this branch on purpose.
- Reproducer:

  ```java
  // server: ignores the SSLRequest on connection 1, accepts a plaintext startup on connection 2
  @Test
  void sslResponseTimeoutFallsBackToPlaintextWhenSslIsPreferred() throws Exception {
    props.setProperty("sslmode", "prefer");
    props.setProperty("sslResponseTimeout", "1000");
    try (Connection con = DriverManager.getConnection(server.url(), props)) {
      assertEquals(2, server.connectionCount()); // base: SocketTimeoutException, head: connects
    }
  }

  @Test
  void sslResponseTimeoutFailsWhenSslIsRequired() {
    props.setProperty("sslmode", "require");
    props.setProperty("sslResponseTimeout", "1000");
    SQLException e = assertThrows(SQLException.class,
        () -> DriverManager.getConnection(server.url(), props));
    assertInstanceOf(SocketTimeoutException.class, e.getCause(), e::toString);
    assertEquals(1, server.connectionCount());
  }
  ```

- Proposed solution: Both cases run against a local `ServerSocket`; no database is needed.
- Retest: A test against a server silent on SSLRequest connects under sslmode=prefer and fails without the fallback; a second fails with SocketTimeoutException and sees one connection under sslmode=require, and it fails when the fallback also runs for require.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F7 major: No test checks the remaining `connectTimeout` of the `sslmode=allow` retry, or of a fallback that starts with part of the budget left (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:350-351` · Confidence: high

- Problem: The second commit claims the remaining timeout "for every attempt". Restarting the budget for the `allow` retry leaves the timeout tests green.
- Evidence:
  - fact: `ConnectTimeoutTest.timeout` uses an unreachable host and the default `sslmode=prefer`. It passes at the head and fails at 37daaed1: "Connection timeout should be ~5000 ms, but was 10169 ms". It guards one case, a retry after the whole budget is spent.
  - fact: With `System.nanoTime()` in place of `startNanos` on line 351, `./gradlew :postgresql:test --tests '*ConnectTimeoutTest' --tests '*LoginTimeoutTest.timeoutOccurs'` passes.
  - fact: The only other test that sets connectTimeout is `DriverTest.connectFailover`, which asserts that the connection is not null.
  - inference: Once a TCP connect timeout no longer triggers the fallback (F1), `ConnectTimeoutTest.timeout` makes a single attempt and guards no retry at all.
- Reproducer:

  ```java
  // the server rejects the plaintext startup with SQLSTATE 28000 after 1.5 s
  @Test
  void sslRetryAfterPlaintextRejectionGetsTheRemainingConnectTimeout() {
    props.setProperty("sslmode", "allow");
    props.setProperty("connectTimeout", "10");
    props.setProperty("socketFactory", RecordingSocketFactory.class.getName());
    assertThrows(SQLException.class, () -> DriverManager.getConnection(server.url(), props));
    List<Integer> timeouts = RecordingSocketFactory.connectTimeouts();
    assertEquals(2, timeouts.size(), timeouts::toString);
    // base: 10000 for the retry, head: 8500 or less
    assertTrue(timeouts.get(1) > 0 && timeouts.get(1) <= 8500, timeouts::toString);
  }
  ```

- Proposed solution: A test socket factory (`socketFactory` property) that records the argument of `Socket.connect(address, timeout)` shows the value without waiting a timeout out. Leave more of the budget than the usable minimum of F25, so that a test can tell the two apart.
- Retest: Tests observe the connect timeout of the second attempt for the sslmode=allow retry and for a prefer fallback with budget left, and fail when that attempt restarts the budget.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F10 minor: The Javadoc of `tryConnectWithoutSsl` promises a plaintext fallback for any SSL failure, but a TLS handshake timeout gets none, and the server that accepts only non-SSL connections is no longer mentioned (correctness, comments, least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-139` · Confidence: high

- Problem: A maintainer who reads only this comment could assume that a handshake timeout is covered, or remove the retry on `INVALID_AUTHORIZATION_SPECIFICATION` as unrelated to SSL failures.
- Evidence:
  - fact: The Javadoc says "an SSL failure (e.g. timeout during SSL negotiation) should fall back to plaintext".
  - fact: Run with a server that answers `S` and then stalls, `connectTimeout=3`: the head fails with `SSL error: Read timed out` and opens no second connection. `MakeSSL.java:52-55` wraps the timeout in a `PSQLException` with `CONNECTION_FAILURE`, which neither catch in `openConnectionImpl` accepts.
  - fact: The change removes the comment `// Try non-SSL connection to cover case like "non-ssl only db"`, while the branch it explained is still at lines 342-344.
- Proposed solution: Name the two cases that lead here: the server rejects the connection with `INVALID_AUTHORIZATION_SPECIFICATION`, for example because it admits only non-SSL connections, and the server does not answer the SSL request in time. Drop the general claim about SSL failures. Not falling back once the server has answered `S` is the safer behavior, so the text should change rather than the code.
- Retest: The comment, or one at the call sites, explains the INVALID_AUTHORIZATION_SPECIFICATION retry and claims no fallback for a failure that is rethrown, such as a handshake timeout after the server answered `S`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F11 minor: `@param startNanos` says "when the connection attempt began" but not which attempt: this retry, the first attempt to the host, or the whole `openConnectionImpl` call (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164` · Confidence: high

- Problem: Which attempts share the budget is what a caller has to know. The same Javadoc uses "attempt" for a single connect ("so the attempt fails quickly"), and that reading is the wrong one here.
- Evidence:
  - fact: The value is taken at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297`, before the loop over the hosts, and reused for every retry.
- Proposed solution: Name the event that starts the clock. With a clock per host (F3), for example: "the {@link System#nanoTime()} value taken before the first attempt to connect to the host; retries to the same host pass the same value".
- Retest: The `@param startNanos` text names one event, and it is the event at which the code takes the value.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F12 minor: The "Downgraded to non-encrypted connection" record does not say why the driver dropped SSL (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:146-147` · Confidence: high

- Problem: The fallback now has two causes, a rejection by the server and a timeout. When it succeeds, the original exception is discarded, so the log cannot tell a `pg_hba.conf` rule from a slow server.
- Evidence:
  - fact: Run with FINE logging, once with a server that ignores SSLRequest and once with one that rejects the TLS login with SQLSTATE 28000: both records read `Downgraded to non-encrypted connection for host 127.0.0.1:<port>`, with no exception attached.
- Proposed solution: The message stays as it is, and the attached exception shows the cause below it. For the two cases above:
  
  Downgraded to non-encrypted connection for host 127.0.0.1:5432
  java.net.SocketTimeoutException: Read timed out
  
  Downgraded to non-encrypted connection for host 127.0.0.1:5432
  org.postgresql.util.PSQLException: FATAL: no pg_hba.conf entry, SSL on
- Suggestion:

  ```java
        log(Level.FINE, "Downgraded to non-encrypted connection for host {0}", originalException,
            hostSpec);
  ```

- Retest: At FINE, a successful fallback after an SSL response timeout and one after SQLSTATE 28000 produce records that show their different causes.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F14 minor: The `connectTimeout` entry does not say that connection attempts now share the value (docs-pages)

`docs/content/documentation/use.md:257-259` (outside the diff) · Confidence: high

- Problem: A user who relies on the `prefer` fallback or lists several hosts sizes the value per connect, as the entry describes, and gets less time than configured for later attempts.
- Evidence:
  - fact: docs/content/documentation/use.md:258: "The timeout value used for socket connect operations. If connecting to the server takes longer than this value, the connection is broken."
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297` takes the start time once, and line 181 gives each attempt only what is left.
  - fact: `README.md:126` and the doc comment of `CONNECT_TIMEOUT` in `PGProperty.java` describe the value the same way.
- Proposed solution: State which retries share the limit and whether it applies per host or to the whole host list, according to what the code finally does (F3). If a late retry gets a minimum time to connect (F25), give that minimum and say that it can exceed the setting. Keep the README row and the `PGProperty` text consistent with it.
- Retest: The `connectTimeout` entry in use.md says which attempts share the value and whether it applies per host, and the code does that.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F15 minor: No page says that a timeout with `sslmode=prefer` now makes the driver reconnect without SSL (docs-pages)

`docs/content/documentation/use.md:160-161` (outside the diff) · Confidence: high

- Problem: `prefer` is the default, so a slow server can now produce an unencrypted connection where it used to produce an error.
- Evidence:
  - fact: docs/content/documentation/use.md:161 describes only the wait: "Time in milliseconds to wait for a response after requesting an SSL encrypted connection from the server."
  - fact: docs/content/documentation/ssl.md describes `prefer` as "I don't care about encryption but will pay the overhead of encryption if the server supports it" and does not mention a timeout.
- Proposed solution: Say in the `sslResponseTimeout` entry what happens when the time runs out under `prefer` and under the stricter modes, and mention the fallback in the `sslmode` entry.
- Retest: The `sslResponseTimeout` and `sslmode` entries state the outcome of an SSL response timeout for `prefer` and for `require` and stricter.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F16 minor: No test covers `connectTimeout=0`, which must stay unlimited on the first attempt and on a retry (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-171` · Confidence: high

- Problem: Without the zero check, `connectTimeout=0` turns into a 1 ms connect timeout. A local test server can still answer within that, so only users with a remote server would notice.
- Evidence:
  - fact: Mutation run, line 169 `if (connectTimeoutMs == 0)`: the condition replaced with `false` survives. No test under `pgjdbc/src/test` sets connectTimeout to 0.
  - fact: Run with `connectTimeout=0` and a prefer fallback: the head passes 0 to `Socket.connect` on both attempts; with the check removed it passes 1 on both.
  - fact: Line 175, changed to `remaining < 0`, survives too: a budget that ends at exactly 0 ms would then return 0, which means no timeout.
- Reproducer:

  ```java
  props.setProperty("connectTimeout", "0");
  props.setProperty("sslmode", "prefer"); // the server ignores the first SSLRequest, then accepts plaintext
  DriverManager.getConnection(server.url(), props).close();
  assertEquals(Arrays.asList(0, 0), RecordingSocketFactory.connectTimeouts());
  // without the check on line 169: [1, 1]
  ```

- Proposed solution: The exact-zero boundary on line 175 needs a controlled clock, so a note that it stays untested is enough.
- Retest: A test with connectTimeout=0 asserts that both the first attempt and the retry connect with timeout 0; without the zero check it fails.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F17 minor: No test asserts that both failures reach the caller when the SSL attempt times out and the plaintext attempt fails too (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:149-155` · Confidence: high

- Problem: Losing the second cause would leave the suite green.
- Evidence:
  - fact: Mutation run, line 151: the call to `addSuppressed` removed survives. `ConnectTimeoutTest.timeout` reaches it but asserts only the type of the cause and the elapsed time, and no test under `pgjdbc/src/test` calls `getSuppressed`.
  - fact: Run with a server that ignores SSLRequest and rejects the plaintext startup: at the head the cause is a SocketTimeoutException with the rejection as its suppressed exception; with line 151 removed, the rejection appears nowhere.
- Reproducer:

  ```java
  // the server ignores the SSLRequest, then rejects the plaintext startup with SQLSTATE 28000
  SQLException e = assertThrows(SQLException.class,
      () -> DriverManager.getConnection(server.url(), props));
  Throwable cause = e.getCause();
  assertInstanceOf(SocketTimeoutException.class, cause, e::toString);
  assertEquals(1, cause.getSuppressed().length, () -> "suppressed exceptions of " + cause);
  assertInstanceOf(PSQLException.class, cause.getSuppressed()[0]);
  ```

- Retest: A test in which the SSL response times out and the plaintext login is rejected finds both failures in the exception the caller receives; it fails when line 151, or what replaces it, is removed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F18 minor, pre-existing: The `ALLOW` branch still holds its own copy of the retry logic that this change extracts for `PREFER` (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:345-366` · Confidence: high

- Problem: Both retry with another `SslMode`, log the result, add the second failure as suppressed, and rethrow the first, so a change to one has to be repeated in the other.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:140-157` and `:345-366` differ in the `SslMode` of the retry and in the text of two log records.
  - fact: At the base, both branches carried the sequence inline.
- Proposed solution: Give the helper the `SslMode` of the retry as a parameter, choose the two log texts by it, and call it from both branches.
- Retest: One method holds the retry, suppress, and rethrow sequence, and both the `ALLOW` and the `PREFER` branch call it.
- Disposition: extend_scope
- Follow-up: not filed

### F19 minor: `Math.min(remaining, Integer.MAX_VALUE)` can never change the value (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` · Confidence: high

- Evidence:
  - fact: `remaining` is the `int` `connectTimeoutMs` minus the elapsed time, which is not negative (lines 168-174), so it never exceeds `Integer.MAX_VALUE`.
- Proposed solution: Drop the call and keep the cast. F25 rewrites this line and caps the limit where it converts the setting, so the remaining time needs no cap of its own there either.
- Retest: The return expression has no limit that no input can reach.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F20 minor: On the Windows runners that motivated the fallback, does the server answer the non-SSL attempt? (question) (problem-fit)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: medium

- Problem: If the server does not answer at all there, the retry does not fix the failure and turns a 5-second error into a wait without a limit (F2).
- Evidence:
  - fact: Message of 37daaed1: "The failure triggers in GitHub Actions Windows runners." Neither commit names a run or adds a test of the fallback.
  - fact: In a run, the fallback connects when the server ignores only SSLRequest, and blocks when it ignores the startup packet too.
- Proposed solution: Link a run that failed before the change, and one where the fallback connected.
- Retest: A Windows run whose log shows the SSL response timeout followed by a successful non-SSL login settles it: the fallback fixes the failure. A run where the non-SSL attempt gets no answer either shows that it does not.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F22 nit: The Javadoc of `tryConnectWithoutSsl` does not say that a failed fallback throws `originalException`, with its own failure only as a suppressed exception (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:138-139` · Confidence: high

- Problem: From the signature, a reader expects the exception of the non-SSL attempt, and cannot see that the argument must be a `SQLException` or an `IOException`.
- Evidence:
  - fact: Lines 149-155 add the new failure to `originalException` and rethrow that, casting it to `IOException` when it is not a `SQLException`.
  - fact: The removed code stated this: `// non-SSL failed as well, so re-throw original exception`, `// Add non-SSL exception as suppressed`.
- Suggestion:

  ```java
     *
     * @param originalException the failure of the SSL attempt, a {@link SQLException} or an
     *         {@link IOException}. It is rethrown if the non-SSL attempt fails too, with that second
     *         failure added as a suppressed exception.
     */
    private PGStream tryConnectWithoutSsl(Properties info, SocketFactory socketFactory,
  ```

- Retest: A reader can tell from the Javadoc alone which exception is thrown when both attempts fail and where the other one is kept.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F23 nit: The Javadoc sentence "Uses System#nanoTime() for monotonic elapsed-time measurement" describes the body, and `@param startNanos` already names the clock (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:160-161` · Confidence: high

- Evidence:
  - fact: Line 164 says that `startNanos` is a `{@link System#nanoTime()}` value, which is the part a caller needs.
- Suggestion:

  ```java
     * Computes the remaining connect timeout in milliseconds.
  ```

- Retest: The clock is named once, on the parameter the caller supplies.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Held until the code is settled

### F21 minor: The message of 37daaed1 does not say which failure it fixes: "The failure triggers in GitHub Actions Windows runners" names no test, exception, or symptom (change-description)

no line · Confidence: high

- Problem: Someone who reaches this commit from `git blame`, or searches the log for the exception, cannot tell what failed or what a user would see.
- Evidence:
  - fact: The body reads: "When the database doesn't respond within sslResponseTimeout, we might want to fallback to non-ssl connection. The failure triggers in GitHub Actions Windows runners."
  - fact: At the base, a server that does not answer SSLRequest makes the connection fail with "The connection attempt failed.", caused by `java.net.SocketTimeoutException: Read timed out`.
  - fact: CONTRIBUTING.md, Git Commit Guidelines: "The body should include the motivation for the change and contrast this with previous behavior."
- Proposed solution: State the old behavior with its exception text, the new behavior, and the test that failed on the Windows runners.
- Retest: The message names the symptom with its exception, the condition that triggers it, and what the driver does instead.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F24 nit: The message of 40cc9392 writes "TSL" for TLS (change-description)

no line · Confidence: high

- Evidence:
  - fact: Message of 40cc9392: "The driver might retry the connection (e.g. TSL -> non TLS fallback)".
- Proposed solution: Write `TLS -> non-TLS fallback`.
- Retest: The message spells TLS correctly.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Older than this change

### F8 major, pre-existing: `gssEncMode=prefer` does not fall back when the server ignores the GSS encryption request, although the documentation says it does (correctness, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:572-574` (outside the diff) · Confidence: high

- Problem: The connection fails after the response timeout, whatever `sslmode` is.
- Evidence:
  - fact: docs/content/documentation/use.md:312: "`prefer` will attempt to connect in encrypted mode and fall back to plain text if it fails to acquire an encrypted connection".
  - fact: Run with a server that ignores GSSENCRequest, `gssEncMode=prefer&sslResponseTimeout=1000`: with `sslmode=disable` the base and the head both fail with `Read timed out` after one request. With `sslmode=prefer` both fail as well, the head after sending GSSENCRequest twice (F1).
  - fact: The branch for an `E` answer in the same method already reconnects without GSS when `gssEncMode` does not require encryption (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:579-589`).
- Reproducer:

  ```java
  // the server ignores GSSENCRequest
  DriverManager.getConnection(
      "jdbc:postgresql://host/db?gssEncMode=prefer&sslmode=disable&sslResponseTimeout=1000", props);
  // current:  SQLException caused by SocketTimeoutException: Read timed out
  // expected: a second connection without GSSENCRequest
  ```

- Proposed solution: When the read of the GSSENCRequest answer times out and `gssEncMode` does not require encryption, restore the network timeout and reconnect without GSS, as the `E` branch does; the SSL request then follows as usual.
- Retest: Against a server that ignores GSSENCRequest, gssEncMode=prefer reaches a plaintext startup packet with sslmode=disable and an SSLRequest with sslmode=prefer; gssEncMode=require still fails.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available: a complete login after the new fallback, and the retry of sslMode=allow with a real server, were checked with a fake server or by reading only. A defect there would add a finding.
