# Review ledger: sslMode=prefer fallback after sslResponseTimeout, and connectTimeout across connection retries

e78c293fcdc6ccacdf37190bd9ed297891437ab5...40cc939247af2cbacb61ee9e49cf48cabbe646e3 · revision 40cc939247af2cbacb61ee9e49cf48cabbe646e3

Result: REQUEST_CHANGES (7 major, 11 minor, 2 nit)
Axes run: reliability (single, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium, not read: 0 of 64 lines (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (group-2, profile medium, not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), family-sweep (remaining connect timeout (FAM1), root-cause finding F21), measurements (full pgjdbc suite passed on PostgreSQL 17: 23 of 26 changed lines and 6 of 8 branches executed; mutation testing narrowed to 4 test classes without the SSL tests: 16 mutants, 8 killed, 7 survived, 1 not reached); skipped: problem-fit (a bug fix that claims no speed, capacity, or usability benefit and answers no feature request), result-fidelity (the change computes no value users read as a result), performance (the changed code runs once per connection attempt, not per request, per item, or in a loop over data), formats (no format a person writes by hand is changed), helm-charts (no Helm chart is changed), agent-instructions (no instructions or decision records are changed); failed: none

## Class C1: What `connectTimeout` covers

Root cause: Each step of connecting to a host works out the limit from `connectTimeout` on its own, from the property, from a value computed earlier, or not at all, and the shared time that the change adds starts once for all hosts and leaves a late retry nothing. F21 replaces this with one deadline per host.

### F3 major: In a multi-host URL, the time spent on one host counts against `connectTimeout` for all later ones, so after an unreachable or slow host they get a 1 ms connect timeout and failover fails (reliability, correctness, architecture, compatibility, change-description, tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: It happens with every `sslmode` when the next host is more than 1 ms away. The first host may drop packets, or accept the connection and then be slow to reject the login. Before the change each host got the full `connectTimeout`.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 takes `startNanos` before the host loop at line 315, and line 175 returns 1 once the time is used up.
  - fact: Run with `connectTimeout=2`, a first host that never accepts, and a live second host with a simulated connect time of 20 ms. Base: connect timeouts 2000 and 2000, connected after 2.1 s. Head: the live host gets 1 ms and the call fails with `Connect timed out`, with `sslmode=prefer` and with `sslmode=disable`.
  - fact: Run with two unreachable hosts before the live one: the base gives each host the full timeout and connects, the head gives the second and the third host 1 ms and fails.
  - fact: Run with `sslmode=disable&connectTimeout=2`, a first host that rejects the login with SQLState 57P03 (the server is starting up) after 2.5 s, and a live second host 20 ms away. Base: the second host gets 2000 ms and connects. Head: it gets 1 ms and the call fails with `Connect timed out`.
  - inference: With `targetServerType`, a healthy host of the wrong role should use up the time in the same way: the loop goes on to the next host after the login and the role query, and `startNanos` is not reset.
  - fact: docs/content/documentation/use.md:494: "The driver will try once to connect to each of them in order until the connection succeeds."
  - fact: The message of 40cc939 speaks of a retry such as the "TSL -> non TLS fallback" and does not mention several hosts.
  - fact: The existing suite passes at the head, so no test covers this.
- Reproducer:

  ```java
  // 10.255.255.1 drops packets; `standby` is healthy and more than 1 ms away
  DriverManager.getConnection(
      "jdbc:postgresql://10.255.255.1,standby/test?connectTimeout=2", props);
  // before the change: connected to standby after about 2 s
  // current:           PSQLException, standby got a connect timeout of 1 ms
  // expected:          connected to standby after about 2 s
  ```

- Proposed solution: F21 covers this: with one deadline per candidate host, the retries against one host share the time and the next host starts with the full `connectTimeout`. If F21 is deferred, take the shared time out of the change, so that every connect gets the full `connectTimeout` again as before; with F1 fixed, an unreachable host still costs only one `connectTimeout`.
- Retest: With `connectTimeout=2`, an unreachable first host and a live second host 20 ms away, the driver connects, with `sslmode=prefer` and with `sslmode=disable`; with two unreachable hosts before the live one it still connects. It also connects when the first host rejects the login with 57P03 after 2.5 s. A test asserts that the later host gets the full timeout, and it fails at the reviewed head.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F4 major: A retry on the same host gets a 1 ms connect timeout once earlier steps have used up `connectTimeout`, so the new non-SSL fallback fails at `connectTimeout` of 5 s or less, and older fallbacks break too (correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174-175` · Confidence: high

- Problem: The default `sslResponseTimeout` is 5 s, so for these settings the second commit undoes the first unless the server accepts the connection within 1 ms. Two retries that worked before the change break when the server takes longer than `connectTimeout` to reject the first login: from plaintext to TLS under `sslmode=allow`, and from TLS to plaintext under the default `sslmode=prefer`.
- Evidence:
  - fact: Run against a server that ignores SSLRequest and accepts plaintext, with a simulated connect time of 20 ms. `connectTimeout=10`: the retry gets 4975 ms and connects. `connectTimeout=5`, and `connectTimeout=2&sslResponseTimeout=3000`: the retry gets 1 ms and the call fails. At 37daaed all three connect; the base has no such retry and fails.
  - fact: Run with `sslmode=allow&connectTimeout=2` against a server that rejects the plaintext login with SQLState 28000 after 2.5 s and accepts TLS. Base: the retry gets 2000 ms and connects. Head: it gets 1 ms and the call fails.
  - fact: Run with `sslmode=prefer&connectTimeout=2` against a server that answers `N` to SSLRequest, rejects that login with SQLState 28000 after 2.5 s, and accepts a connection that sent no SSLRequest. Base: the retry gets 2000 ms and connects. Head: it gets 1 ms and the call fails with the 28000 error.
  - fact: `enableSSL` limits the wait only by the socket's read timeout (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645-653). docs/content/documentation/use.md:161 promises another limit: "If this is greater than the current connectTimeout then connectTimeout will be used."
- Reproducer:

  ```java
  // the server ignores SSLRequest, accepts plaintext, and is 20 ms away
  DriverManager.getConnection(url + "?connectTimeout=5", user, password);
  // current:  PSQLException (Read timed out), the retry had 1 ms to connect
  // expected: connected in plaintext, as with connectTimeout=10
  ```

- Proposed solution: F21 covers this: its deadline gives a retry that the driver starts a usable minimum instead of 1 ms. Limiting the SSL wait to `connectTimeout`, as the documentation says, is not enough: the retry would still start with nothing left. If F21 is deferred, take the shared time out of the change, so that every connect gets the full `connectTimeout` again as before; with F1 fixed, an unreachable host still costs only one `connectTimeout`.
- Retest: Against a server that ignores SSLRequest, accepts plaintext, and is 20 ms away, `sslmode=prefer` connects with `connectTimeout=5` and the default `sslResponseTimeout`, and with `connectTimeout=2&sslResponseTimeout=3000`. With `sslmode=allow&connectTimeout=2`, a server that rejects the plaintext login with 28000 after 2.5 s and accepts TLS is connected to; so is, with `sslmode=prefer&connectTimeout=2`, a server that answers `N`, rejects that login with 28000 after 2.5 s, and accepts a connection without SSLRequest. An unreachable single host still fails after about `connectTimeout`.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F5 major: The remaining time is computed once per `tryConnect` call, so reconnects inside it and the TLS handshake still get more than what is left of `connectTimeout` (architecture, correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` · Confidence: high

- Problem: One host can take more than three times `connectTimeout`, which the commit "make sure the driver honours connectTimeout when retrying the connection" says it prevents: "Now we compute the remaining timeout for every attempt".
- Evidence:
  - fact: The value of pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181 is passed to `enableGSSEncrypted` and `enableSSL` (lines 249 and 255), which open new connections with it after they waited for a reply (lines 588, 620, and 681).
  - fact: `MakeSSL.convert` reads the property again for the handshake: `newConnection.setSoTimeout(connectTimeoutSeconds * 1000);` (pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43).
  - fact: Run with `connectTimeout=4`, at the base and at the head with the same result: a server that answers `E` after 1 s, to SSLRequest or to GSSENCRequest with `gssEncMode=prefer`, is reconnected to with 4000 ms.
  - fact: Run with `connectTimeout=4`, at the base and at the head with the same result: a server that answers `S` after 1 s and then stalls in the handshake fails after 5.0 s. So does `sslmode=allow` with a server that rejects the plaintext login after 1 s and stalls the handshake of the retry.
  - fact: Run with `connectTimeout=4&gssEncMode=prefer&sslmode=prefer`, a server that answers `E` to GSSENCRequest and to SSLRequest after 3 s each, a second connect that takes 3 s, and a third that never completes: each of these connects gets about 4000 ms and the third times out after 13 s, at the base and at the head.
  - fact: Run with `connectTimeout=4&gssEncMode=prefer`, a server that answers `G` to GSSENCRequest after 1 s, and no Kerberos credentials: the reconnect at line 620 gets 4000 ms, at the base and at the head.
  - fact: Run with `sslmode=require&sslNegotiation=direct&connectTimeout=4`, a TCP connect that takes 3 s, and a stalled handshake: the call fails after 7.0 s, at the base and at the head.
- Reproducer:

  ```java
  // the server answers 'S' to SSLRequest after 1 s and never answers the TLS ClientHello
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port + "/t?user=u&connectTimeout=4");
  // current:  fails after about 5 s
  // expected: fails after about 4 s
  ```

- Proposed solution: F21 covers this: each reconnect and each handshake asks the deadline for the time left when it starts. If F21 is deferred, this finding is deferred with it, and the commit message must no longer say that the remaining time is computed for every attempt.
- Retest: With `connectTimeout=4`: the reconnect after an `E` that took 1 s gets at most 3000 ms, for SSLRequest and for GSSENCRequest with `gssEncMode=prefer`, and so does the reconnect after a `G` that took 1 s where GSS authentication fails; a server that answers `S` after 1 s and stalls in the handshake fails after about 4 s, and so does `sslmode=allow` where the plaintext login is rejected after 1 s and the handshake of the retry stalls. With `sslmode=require&sslNegotiation=direct`, a connect of 3 s followed by a stalled handshake fails after about 4 s. With `connectTimeout=0` neither a reconnect nor a handshake is limited.

### F21 major: The driver works out the limit that `connectTimeout` sets separately at each step of connecting to a host, and most steps get it wrong; compute it from one per-host deadline when each step starts (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176` · Confidence: high

- Problem: Fixing the places one at a time leaves the others wrong: each works from its own reading of the property, a value computed earlier, or no limit at all. The results are failover and retries that get 1 ms, and a single host that takes more than three times `connectTimeout`.
- Evidence:
  - fact: `connectTimeout` is converted from seconds at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296 and again at pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:43. The remaining time is computed only at the start of `tryConnect` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181) and reused by three later connects (lines 588, 620, 681).
  - fact: Run with `connectTimeout=4&gssEncMode=prefer`, a server that answers `E` to GSSENCRequest and to SSLRequest after 1 s each: all three connects get 4000 ms, at the base and at the head.
  - fact: Run with `connectTimeout=2&sslmode=disable`, a first host that rejects the login with SQLState 57P03 after 2.5 s, and a live second host 20 ms away. Base: the second host gets 2000 ms and connects. Head: it gets 1 ms and the call fails.
  - fact: Run of the head with such a deadline, a minimum of a tenth of `connectTimeout`, and the retry limited as F1 asks: the three connects of the first run get 4000, 2977, and 1955 ms, the second host of the second run connects, and one unreachable host still fails after 2.0 s with `connectTimeout=2`.
- Reproducer:

  ```java
  // the server answers 'E' to GSSENCRequest and to SSLRequest, after 1 s each
  DriverManager.getConnection(url + "?connectTimeout=4&gssEncMode=prefer&sslmode=prefer", user, password);
  // current:  the three connects get 4000, 4000, and 4000 ms
  // expected: about 4000, 3000, and 2000 ms
  ```

- Proposed solution: Create one deadline object per candidate host, inside the host loop. It converts the seconds in `long`, limits the result to `Integer.MAX_VALUE`, rejects negative values, keeps 0 as unlimited, and returns the time left when asked, never less than a usable minimum, for example a fixed share of `connectTimeout`. A host can then exceed `connectTimeout` by that minimum for each step that starts late. The minimum must not lead to a second connect after a TCP connect that timed out; F1 removes that retry.
  
  Pass the object to `tryConnect`, `enableGSSEncrypted`, and `enableSSL`, and ask it directly before each step. The `PGStream` constructors can keep taking milliseconds. `MakeSSL.convert` is public, so add an overload that takes the time left and keep the present signature. Passing that time to `setSoTimeout` is enough here: it limits each read, so a server that keeps sending single bytes during the handshake can still exceed the limit, as before the change.
  
  Places to change:
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296 (conversion overflows, F7)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 (one start time for all hosts, F3)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174 (1 ms once the time is used up, F4)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555 (wait for the reply to GSSENCRequest, F23)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:588 (reconnect after `E` to GSSENCRequest, F5)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:620 (reconnect after failed GSS authentication, F5)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645 (wait for the reply to SSLRequest, F22)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:681 (reconnect after `E` to SSLRequest, F5)
  - pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:43 (TLS handshake, called from pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:657 and 698, F5 and F7)
  
  Right today, and to be kept:
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:169 (0 stays unlimited)
  - pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:194 (the first connect to the first host gets the full time)
  
  Not for this change: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:271 (connect after the name lookup), which F24 leaves to a follow-up.
- Retest: With one host, `connectTimeout=4`, `gssEncMode=prefer`, and a server that answers `E` to GSSENCRequest and to SSLRequest after 1 s each, the second connect gets at most 3000 ms and the third at most 2000 ms. With `connectTimeout=2` and a first host that rejects the login with 57P03 after 2.5 s, a second host 20 ms away is connected to. With `sslmode=prefer&connectTimeout=2&sslResponseTimeout=3000`, a server 20 ms away that ignores SSLRequest and accepts plaintext is connected to. With `connectTimeout=0` no connect and no handshake is limited.

### F7 minor: `connectTimeout=2147484`, the documented maximum, and negative values are now silently treated as a 1 ms timeout (reliability, correctness, least-surprise, simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` · Confidence: high

- Problem: The base failed for these values too, but its cause named the invalid timeout. Now the server looks unreachable.
- Evidence:
  - fact: Run with `connectTimeout=2147484` and with `connectTimeout=-1` against a live server 20 ms away. Base: `IllegalArgumentException: connect: timeout can't be negative` as the cause. Head: connect gets 1 ms and fails with `Connect timed out`.
  - fact: 2147484 * 1000 overflows `int` at line 296, and `remaining <= 0 ? 1` (line 175) takes every negative value for an expired deadline. `Math.min(remaining, Integer.MAX_VALUE)` on the same line cannot help: `remaining` never exceeds the `int` it starts from.
  - fact: Above the documented maximum the product can wrap to a positive number: with `connectTimeout=4294968` a connect gets 704 ms, at the base and at the head, and fails against a server 1 s away. A check for negative results alone would miss this.
  - fact: docs/content/documentation/use.md:259: "The timeout is specified in seconds max(2147484) and a value of zero means that it is disabled."
  - fact: Run with line 296 converted in `long` and limited to `Integer.MAX_VALUE`: a server without TLS connects, and one with TLS fails with `IllegalArgumentException: timeout can't be negative`, because pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:43 repeats the multiplication.
- Proposed solution: F21 covers this: its deadline converts the seconds once, in `long`, limits the result to `Integer.MAX_VALUE`, and also serves the TLS handshake. It rejects a negative setting before connecting, with a message such as:
  
  ```
  connectTimeout parameter value must not be negative but was: -1
  ```
  
  If F21 is deferred and the shared time is taken out of the change, the cause names the invalid timeout again, as before, and the rest of this finding is deferred with it.
- Retest: `connectTimeout=2147484` connects to a server 20 ms away, without TLS and with TLS; `connectTimeout=4294968` connects to a server 1 s away or fails with an error that names the value. `connectTimeout=-1` fails with an error that names the invalid value, not with a connect timeout.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F11 minor: The `connectTimeout` documentation still describes a limit on one socket connect, although retries now share the time (docs-pages, change-reach)

`docs/content/documentation/use.md:257-259` (outside the diff) · Confidence: high

- Problem: A user who sizes `connectTimeout` from this entry does not expect the wait for the SSL response to shorten the next connect.
- Evidence:
  - fact: docs/content/documentation/use.md:258: "The timeout value used for socket connect operations. If connecting to the server takes longer than this value, the connection is broken." README.md:126 and the Javadoc and description of `PGProperty.CONNECT_TIMEOUT` say the same.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176 and 181 subtract the time spent on earlier attempts from the timeout of the next connect.
- Proposed solution: State in use.md, README.md, and `PGProperty.CONNECT_TIMEOUT` which attempts share the timeout and what a retry gets when none is left, in the form the code has once F21 is settled. If F21 is deferred and the shared time is taken out of the change, the present text stays as it is.
- Retest: The three descriptions state whether a retry on the same host and a further host get a fresh timeout or the remainder, and the code agrees for a two-host URL and for an SSL retry.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F22 minor, pre-existing: The wait for the reply to SSLRequest is not limited by `connectTimeout`, although the documentation says it is (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645-655` (outside the diff) · Confidence: high

- Problem: With `connectTimeout` below 5 s and the default `sslResponseTimeout`, a server that does not answer SSLRequest holds the caller for 5 s.
- Evidence:
  - fact: docs/content/documentation/use.md:161: "If this is greater than the current connectTimeout then connectTimeout will be used."
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651 compares `sslResponseTimeout` with `pgStream.getNetworkTimeout()` (line 646), the read timeout of the socket, which is 0 unless `socketTimeout` is set. The `connectTimeout` parameter of the method is used only for the reconnect at line 681.
  - fact: Run against a server that accepts the connection and does not answer, at the base and at the head with the same result: `sslmode=require&connectTimeout=2` fails with `Read timed out` after 5.0 s, and with `sslResponseTimeout=3000` added after 3.0 s.
- Reproducer:

  ```java
  // the server accepts the connection and never answers
  DriverManager.getConnection(url + "?sslmode=require&connectTimeout=2", user, password);
  // current:  fails after 5 s
  // expected: fails after about 2 s
  ```

- Proposed solution: F21 covers this: limit the wait to the smallest of `sslResponseTimeout`, a `socketTimeout` that is set, and the time left at its deadline; `connectTimeout=0` adds no limit. With `sslmode=prefer`, a wait that ends this way counts as an unanswered SSL request, and the plaintext retry gets the minimum of F21. If F21 is deferred, this finding is deferred with it: the shorter wait alone would leave the retry no time.
- Retest: Against a server that never answers SSLRequest, `sslmode=require&connectTimeout=2` fails after about 2 s, and so does `sslmode=require&connectTimeout=2&sslResponseTimeout=3000`. With `sslmode=require&connectTimeout=0` the call fails after `sslResponseTimeout`.
- Disposition: extend_scope
- Follow-up: not filed

### F23 minor, pre-existing: The wait for the reply to GSSENCRequest ignores both `connectTimeout` and `gssResponseTimeout`, the two options documented to limit it (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555-565` (outside the diff) · Confidence: high

- Problem: It affects `gssEncMode=prefer` and `gssEncMode=require`. The wait follows `sslResponseTimeout` instead, 5 s by default.
- Evidence:
  - fact: docs/content/documentation/use.md:337 says of `gssResponseTimeout`: "Time in milliseconds to wait for a response after requesting a GSS encrypted connection from the server. If this is greater than the current connectTimeout then connectTimeout will be used."
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555 reads `PGProperty.SSL_RESPONSE_TIMEOUT`. In the main sources `GSS_RESPONSE_TIMEOUT` is used only by its getter and setter in `BaseDataSource`.
  - fact: Run with `gssEncMode=require&sslmode=disable&connectTimeout=2` against a server that does not answer, with and without `gssResponseTimeout=1000`: `Read timed out` after 5.0 s each time, at the base and at the head.
- Reproducer:

  ```java
  // the server accepts the connection and never answers
  DriverManager.getConnection(
      url + "?gssEncMode=require&connectTimeout=2&gssResponseTimeout=1000", user, password);
  // current:  fails after 5 s
  // expected: fails after about 1 s
  ```

- Proposed solution: Read `GSS_RESPONSE_TIMEOUT` here. Its default is also 5 s, so only users who shorten this wait through `sslResponseTimeout` have to set the other option. F21 covers the limit by `connectTimeout`: the wait ends after the smallest of `gssResponseTimeout`, a `socketTimeout` that is set, and the time left at its deadline, and `connectTimeout=0` adds no limit. If F21 is deferred, that part is deferred with it.
- Retest: Against a server that never answers GSSENCRequest, with `gssEncMode=require`: `connectTimeout=2` fails after about 2 s, and `connectTimeout=2&gssResponseTimeout=1000` after about 1 s.
- Disposition: extend_scope
- Follow-up: not filed

## Class C2: When the driver falls back to a non-SSL connection

Root cause: The fallback is decided by the exception type, which every step of a connection attempt can raise, and not by whether the server left the SSL request unanswered.

### F1 major: With `sslmode=prefer`, a read timeout after TLS is established makes the driver reconnect and send the password in plaintext (architecture, security, correctness, reliability, change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: It needs `socketTimeout` and a server that is slow to authenticate, for example against LDAP or PAM; `prefer` is the default. The same catch also retries after timeouts that say nothing about SSL: a refused SSL request followed by a slow login doubles the time to fail, and an unanswered GSSENCRequest is sent a second time.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-371 catches every `SocketTimeoutException` of `tryConnect` and checks only `sslMode == SslMode.PREFER`. `tryConnect` covers the TCP connect, the GSS and SSL requests, and `doAuthentication` (line 282).
  - fact: Run with `socketTimeout=1` against a server that completes the TLS handshake and then stalls, either before or after it asks for a cleartext password. Base: one connection, `Read timed out`. Head: a second connection without TLS, on which the driver sends the password unencrypted.
  - fact: Run with `socketTimeout=2` against a server that answers `N` to SSLRequest and is then silent. Base: one startup packet, failure after 2.0 s. Head: two startup packets, failure after 4.0 s.
  - fact: Run with `gssEncMode=prefer&sslResponseTimeout=1000` against a server that ignores GSSENCRequest. Base: one GSSENCRequest, failure after 1.0 s. Head: two GSSENCRequests, no SSLRequest and no startup packet, failure after 2.0 s. The retry passes `gssEncMode` on unchanged (line 145).
  - fact: The message of 37daaed limits the retry to "when sslMode=prefer and sslResponseTimeout kicks in".
- Reproducer:

  ```java
  // connection 1: answer 'S', complete the TLS handshake, read the startup packet, then stall
  // connection 2: on a plaintext startup packet, send AuthenticationCleartextPassword
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port
      + "/t?user=u&password=s3cret&sslmode=prefer&socketTimeout=1");
  // before the change: PSQLException (Read timed out), no connection 2
  // current:           connection 2 receives the password "s3cret" unencrypted
  // expected:          PSQLException (Read timed out), no connection 2
  ```

- Proposed solution: Decide the retry from the step that timed out, not from the exception type: retry without SSL only when the wait for the reply to SSLRequest expired. `enableSSL` knows this (line 667) and can signal it, for example with a subclass of `SocketTimeoutException` that only this wait throws. Timeouts of the TCP connect, the GSS request, and authentication then propagate as before the change.
- Retest: With `sslmode=prefer`: a server that completes the TLS handshake and then stalls, before or after it asks for the password, sees no second connection; a server that answers `N` and then stalls sees one startup packet; a host that never accepts the TCP connection gets one connect; a server that ignores GSSENCRequest with `gssEncMode=prefer` does not get a second one. A server that ignores only SSLRequest is still reached in plaintext.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F13 minor: The Javadoc says that a timeout during SSL negotiation falls back to plaintext, but a TLS handshake that times out does not (comments, least-surprise, correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:135-139` · Confidence: high

- Problem: The method also runs after a TCP connect that timed out, before SSL was tried, so the comment misstates the condition in both directions.
- Evidence:
  - fact: Run with `sslmode=prefer&connectTimeout=2`: a server that answers `S` and then stalls gives `SSL error: Read timed out` after one connection. An unreachable host gets a second connect with 1 ms.
  - fact: pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:52-55 wraps the handshake timeout in a `PSQLException` with `CONNECTION_FAILURE`, and pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:342-343 retries a `SQLException` only for `INVALID_AUTHORIZATION_SPECIFICATION`.
- Proposed solution: Name the conditions of the callers as they are after F1: the server rejected the SSL attempt with SQLState 28000, or did not answer the SSL request in time. If F1 is deferred, this comment is deferred with it.
- Retest: Every failure that the comment gives as a reason for the retry triggers it, the handshake timeout included if the comment covers it, and a TCP connect timeout is not described as an SSL failure.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Findings without a class

### F2 major: With default settings, a server that accepts the connection but never answers now blocks `getConnection` forever (reliability, compatibility)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:143-148` · Confidence: high

- Problem: Before the change the driver gave up after `sslResponseTimeout` (5 s by default) and tried the next host. The retry sends a startup packet and waits for the reply with no read timeout, because `socketTimeout` and `loginTimeout` default to 0, so the calling thread hangs and the other hosts of the URL are never tried.
- Evidence:
  - fact: Run at the defaults against a listener that reads and never writes. Base: `Read timed out` after 5.0 s. Head: SSLRequest, then a startup packet on a second connection, still blocked when the run stopped at 20 s. The same with `connectTimeout=0`.
  - fact: Run with that listener as the first host and a live server as the second. Base: connected to the second after 5.2 s. Head: still blocked at 20 s.
  - fact: With `SslMode.DISABLE`, `enableSSL` returns before it sets a timeout (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:634-636), and `tryConnect` sets one only for `socketTimeout > 0` (lines 198 and 259).
  - fact: The Javadoc of `PGProperty.SSL_RESPONSE_TIMEOUT` names this case as the reason for the option: "there are reports of the server not responding due to a failover without a timeout here, the client can wait forever".
- Reproducer:

  ```java
  try (ServerSocket silent = new ServerSocket(0)) { // the backlog accepts, nothing answers
    DriverManager.getConnection(
        "jdbc:postgresql://localhost:" + silent.getLocalPort() + "/test", "test", "test");
    // before the change: PSQLException (Read timed out) after 5 s
    // current:           never returns
  }
  ```

- Proposed solution: Limit the wait for the server's first reply in a retry that follows a timeout, for example to `sslResponseTimeout` or to a shorter `socketTimeout`, and restore the previous read timeout once the reply arrives. The remaining connect timeout does not give this: it limits only the TCP connect, which succeeds here, and it is unlimited with `connectTimeout=0`.
- Retest: With `socketTimeout` and `loginTimeout` unset, a server that accepts connections and never sends a byte makes `getConnection` fail within a bounded time, also with `connectTimeout=0`; with that server first and a live server second, it connects to the second.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F6 major: No test covers the new fallback from an SSL response timeout to plaintext, nor that it is limited to `sslmode=prefer` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: The fallback is what the first commit adds, and it can stop working unnoticed. Widening the condition to other modes would pass as well, and `sslmode=require` would then connect in plaintext after a timeout.
- Evidence:
  - fact: The only test change is the failure message of `ConnectTimeoutTest.timeout`, where both attempts fail to connect.
  - fact: Coverage of the full `:postgresql:test` suite: `371: 1 of 2 branches covered: if (sslMode == SslMode.PREFER) {` and `374: not executed: throw e;`.
  - fact: Run of the two cases below against an in-process server. The `prefer` case fails on the base and passes at the head. The `require` case passes at the head and fails when line 371 is changed to `if (true)`: "Expected java.sql.SQLException to be thrown, but nothing was thrown."
- Reproducer:

  ```java
  // silentOnSsl: a ServerSocket that never answers SSLRequest (code 80877103) and
  // completes a plaintext startup (code 196608); it records the codes it receives
  @Test
  void sslResponseTimeoutFallsBackToPlaintextWithPrefer() throws Exception {
    DriverManager.getConnection(url, props("prefer")).close();
    assertEquals("[80877103, 196608]", silentOnSsl.codes().toString());
  }

  @Test
  void sslResponseTimeoutFailsWithRequire() {
    SQLException e = assertThrows(SQLException.class,
        () -> DriverManager.getConnection(url, props("require")));
    assertInstanceOf(SocketTimeoutException.class, e.getCause(), e::toString);
    assertEquals("[80877103]", silentOnSsl.codes().toString());
  }
  ```

- Proposed solution: Add both cases against a local server that leaves SSLRequest unanswered.
- Retest: A test in which the server never answers SSLRequest connects in plaintext with `sslmode=prefer` and fails without the fallback. A second one with `sslmode=require` or stricter fails to connect, sees no plaintext startup packet, and fails when the mode check is removed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F8 minor: No test checks the connect timeout that the plaintext retry gets after an SSL response timeout (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:172-175` · Confidence: high

- Problem: The suite covers only a retry that starts with no time left. A retry with time left, and one after an `sslResponseTimeout` longer than `connectTimeout`, are untested.
- Evidence:
  - fact: `ConnectTimeoutTest.timeout` covers the case with no time left: it fails at 37daaed after 10.0 s and passes at the head.
  - fact: Run against a server that never answers SSLRequest, with a socket factory that records connect timeouts: `connectTimeout=10&sslResponseTimeout=300` gives `[10000, 9700]`. With `connectTimeout=2&sslResponseTimeout=3000` the retry gets 1 ms.
- Reproducer:

  ```java
  // the server never answers SSLRequest; RecordingFactory records connect timeouts
  @Test
  void plaintextRetryGetsTheRemainingConnectTimeout() throws Exception {
    props.setProperty("sslmode", "prefer");
    props.setProperty("connectTimeout", "10");
    props.setProperty("sslResponseTimeout", "300");
    DriverManager.getConnection(url, props).close();
    int retry = RecordingFactory.timeouts.get(1); // current: about 9700
    assertTrue(retry > 1 && retry <= 9700, () -> "connect timeouts: " + RecordingFactory.timeouts);
  }
  ```

- Proposed solution: Assert the recorded timeout of the second connect for both orders of the two limits; the second case can pass only once F4 is fixed. If F21 is deferred and every connect gets the full `connectTimeout` again, assert that value instead.
- Retest: One test fails when the retry gets the full `connectTimeout` although time was spent, or, where the change no longer shares the time, when it gets less. Another, with `sslResponseTimeout` longer than `connectTimeout` and a server 20 ms away, asserts that the retry connects.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F9 minor: No test covers `connectTimeout=0`, which the new `remainingConnectTimeout` has to keep unlimited (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:169-171` · Confidence: high

- Problem: Without this check every connection with `connectTimeout=0` would get a 1 ms timeout instead of none, and the suite would stay green.
- Evidence:
  - fact: Coverage of the full `:postgresql:test` suite: `170: not executed: return 0;`.
  - fact: docs/content/documentation/use.md:259 promises that "a value of zero means that it is disabled".
  - fact: Run of the test below: it passes at the head and gives `[1, 1]` when the condition on line 169 is replaced by `false`.
- Reproducer:

  ```java
  // the server never answers SSLRequest; RecordingFactory records connect timeouts
  @Test
  void zeroConnectTimeoutMeansNoLimitOnEveryAttempt() throws Exception {
    props.setProperty("sslmode", "prefer");
    props.setProperty("connectTimeout", "0");
    DriverManager.getConnection(url, props).close();
    assertEquals("[0, 0]", RecordingFactory.timeouts.toString());
  }
  ```

- Retest: A test with `connectTimeout=0` asserts that `Socket.connect` gets 0, and fails when the zero check is removed.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F10 minor: No test checks which exception the user gets when the plaintext retry after a timeout fails as well (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:149-156` · Confidence: high

- Problem: The driver reports the original timeout and attaches the failure of the retry as suppressed. If either part broke, the user would lose one of the two causes and no test would fail.
- Evidence:
  - fact: No file under pgjdbc/src/test/java calls `getSuppressed`. Mutation testing with four connection test classes reports for line 151: `survived: removed call to java/lang/Exception::addSuppressed`.
  - fact: In `ConnectTimeoutTest.timeout` both attempts end in a `SocketTimeoutException`, and the test asserts only the type of the cause (ConnectTimeoutTest.java:68-71).
  - inference: That test would therefore pass if the exception of the retry replaced the original one.
- Reproducer:

  ```java
  // the server never answers SSLRequest and rejects the plaintext startup with SQLState 28000
  @Test
  void failedPlaintextRetryIsSuppressedInTheSslTimeout() {
    SQLException e = assertThrows(SQLException.class,
        () -> DriverManager.getConnection(url, props("prefer")));
    Throwable timeout = e.getCause();
    assertInstanceOf(SocketTimeoutException.class, timeout, e::toString);
    assertEquals(1, timeout.getSuppressed().length, "failures suppressed in the SSL timeout");
    assertEquals("28000", ((SQLException) timeout.getSuppressed()[0]).getSQLState(),
        () -> "suppressed: " + timeout.getSuppressed()[0]);
  }
  ```

- Proposed solution: Add a case whose second attempt fails differently from the first.
- Retest: A test in which the SSL attempt times out and the plaintext attempt is rejected asserts that the reported cause is the timeout and that the rejection is suppressed in it. It fails when `addSuppressed` is removed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F12 minor: The `sslResponseTimeout` and `sslmode` entries do not say that `prefer` retries without encryption when the server does not answer the SSL request in time (docs-pages)

`docs/content/documentation/use.md:160-161` (outside the diff) · Confidence: high

- Problem: With the default `sslmode=prefer`, exceeding this limit used to fail the attempt and now opens an unencrypted connection. A user who tunes the option cannot learn that from the documentation.
- Evidence:
  - fact: docs/content/documentation/use.md:161 describes only the wait: "Time in milliseconds to wait for a response after requesting an SSL encrypted connection from the server." The `sslmode` entry (use.md:117) and README.md:129 do not mention the retry either.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-372 retries without SSL after the timeout when `sslMode == SslMode.PREFER`.
- Proposed solution: State in the `sslResponseTimeout` entry what happens when the limit is exceeded, for `prefer` and for the modes that require encryption, and refer to it from the `sslmode` entry.
- Retest: The `sslResponseTimeout` entry states the result of exceeding the limit under `prefer` and under `require` or stricter, and it matches the code.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F14 minor: The change drops the only explanation of why SQLState 28000 leads to a retry without SSL (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344` · Confidence: high

- Problem: The condition now reads as a retry after bad credentials. A maintainer who removes it as pointless would break servers whose pg_hba.conf admits only non-SSL connections.
- Evidence:
  - fact: The removed comment said: "Try non-SSL connection to cover case like "non-ssl only db"".
  - fact: The Javadoc of `tryConnectWithoutSsl` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-138) gives only "timeout during SSL negotiation" as an example, and no comment is left at the condition (lines 342-343).
- Suggestion:

  ```java
              // The server may accept only non-SSL connections for this user and database (hostnossl in pg_hba.conf)
              newStream = tryConnectWithoutSsl(info, socketFactory, hostSpec, gssEncMode, connectTimeoutMs, startNanos, e);
  ```

- Retest: The code or its comments say which server configuration makes a retry without SSL succeed after `INVALID_AUTHORIZATION_SPECIFICATION`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F15 minor: The log record of a downgrade does not say why the driver gave up on SSL (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:146-147` · Confidence: high

- Problem: The same text now covers a rejected login and a timeout. When the retry succeeds, the original exception is dropped, so a reader of the log cannot tell a server policy from a slow server.
- Evidence:
  - fact: The method is called for SQLState 28000 (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344) and for `SocketTimeoutException` (line 372). At the base the record had only the first cause.
  - fact: The failure path uses the `log(Level, String, Throwable, Object...)` helper (line 150), which attaches the exception.
- Proposed solution: The record then reads, after a timeout and followed by the stack trace:
  
  ```
  FINE: Downgraded to non-encrypted connection for host db.example.com:5432
  java.net.SocketTimeoutException: Read timed out
  ```
- Suggestion:

  ```java
        log(Level.FINE, "Downgraded to non-encrypted connection for host {0}", originalException,
            hostSpec);
  ```

- Retest: The record of a successful downgrade lets a reader tell a timeout from a 28000 rejection.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F16 minor, pre-existing: The `allow` branch keeps its own copy of the retry logic that `tryConnectWithoutSsl` now holds for `prefer` (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:348-354` · Confidence: high

- Problem: The two copies differ only in the `SslMode` and the log texts, so a change to the timeout or the exception handling of a retry has to be made twice.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:348-365 and 143-156 both call `tryConnect` with another mode, log the switch at FINE, and on failure log, add the second exception as suppressed, and rethrow the first.
  - fact: The base has both copies inline in `openConnectionImpl`; the change extracts one of them.
- Proposed solution: Give the helper the `SslMode` to retry with, choose the log texts by it, and call it from the `allow` branch as well.
- Retest: One method holds the retry, the suppressed exception, and the rethrow for both `prefer` and `allow`.
- Disposition: extend_scope
- Follow-up: not filed

### F19 nit: The Javadoc of `tryConnectWithoutSsl` does not say which exception the caller gets when the plaintext attempt also fails (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:138-139` · Confidence: high

- Problem: A reader would expect the exception of the failed plaintext attempt, not the earlier one.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:151-155 adds the plaintext failure to `originalException` as suppressed and rethrows `originalException`. The Javadoc at lines 134-138 does not mention the parameter.
  - fact: The inline comments that the change removed said it: "non-SSL failed as well, so re-throw original exception".
- Suggestion:

  ```java
     *
     * @param originalException the failure of the first attempt; rethrown, with the non-SSL failure added as
     *         suppressed, when the non-SSL attempt fails too
     */
    private PGStream tryConnectWithoutSsl(Properties info, SocketFactory socketFactory,
  ```

- Retest: The comment states which exception is thrown when both attempts fail and where the other one is recorded.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F20 nit: The `@param startNanos` text says "when the connection attempt began", but the value is taken before the first attempt and shared by the retries (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164` · Confidence: high

- Problem: The code calls each call of `tryConnect` an attempt, so a caller who follows the comment could pass a fresh `System.nanoTime()` and restore the full timeout.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 sets `startNanos` once, and lines 340, 344, 351, and 372 pass the same value.
- Proposed solution: If the deadline of F21 replaces the parameter, this text goes with it.
- Suggestion:

  ```java
     * @param startNanos the {@link System#nanoTime()} value taken before the first attempt; retries pass the same value
  ```

- Retest: The `@param` text states which event starts the clock, and that matches where the value is taken.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Held until the code is settled

### F17 minor: The message of 37daaed does not name the failure it fixes, and that of 40cc939 misspells TLS as "TSL" (change-description, vocabulary)

no line · Confidence: high

- Problem: Someone who meets the same failure later cannot match it to the commit: the message gives a CI platform, but no test name and no error text.
- Evidence:
  - fact: Message of 37daaed: "The failure triggers in GitHub Actions Windows runners."
  - fact: Message of 40cc939: "e.g. TSL -> non TLS fallback".
- Proposed solution: Quote the exception and the failing test in the message of the commit that adds the fallback, and correct the typo.
- Retest: The commit message that introduces the fallback quotes the observed exception or names the failing test, and "TSL" is gone.

### F18 minor: Commit 37daaed doubles the wait for an unreachable host and only the next commit corrects it; squash the two (change-description)

no line · Confidence: high

- Problem: If both commits survive the merge, a bisect or a backport that stops at 37daaed gets a driver that waits twice `connectTimeout` with the default `sslmode=prefer`.
- Evidence:
  - fact: Run with `connectTimeout=2`, the default `sslmode`, and one unreachable host: 2.0 s at the base, 4.0 s at 37daaed (two connects of 2000 ms), 2.0 s at 40cc939.
  - fact: `ConnectTimeoutTest.timeout` fails at 37daaed after 10.0 s.
- Retest: No commit of the branch waits about twice `connectTimeout` for a single unreachable host with `sslmode=prefer`.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Older than this change

### F24 minor, pre-existing: The connect timeout is computed before the host name is looked up, so a slow lookup is added to `connectTimeout` (reliability)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:268-271` (outside the diff) · Confidence: high

- Problem: One attempt against one host can take the lookup time plus the whole `connectTimeout`.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:269 resolves the name in `new InetSocketAddress(hostSpec.getHost(), hostSpec.getPort())`, and line 271 then connects with a `timeout` that was computed at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181.
  - fact: Run on JDK 21 with a resolver that takes 3 s, a host that never accepts, and `sslmode=disable&connectTimeout=4`: the connect gets 4000 ms and the call fails after 7.0 s, at the base and at the head.
  - fact: docs/content/documentation/use.md:258: "If connecting to the server takes longer than this value, the connection is broken."
- Proposed solution: Compute the time left between the lookup and `socket.connect`. The lookup itself cannot be interrupted, so it can still exceed the limit; a connect that starts after that needs a usable minimum rather than 1 ms. If the lookup is not meant to count, say so in the documentation and leave it out for retries on the same host as well.
- Retest: With a lookup that takes 3 s, a host that never accepts, and `connectTimeout=4`, the call fails after about 4 s, or the documentation says that the lookup is not counted. With a lookup of 5 s and a live host 20 ms away the driver still connects.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Which exception and stack trace does the failing Windows CI run show? The review ran on Linux only and did not reproduce that failure; if the timeout there is not the wait for the reply to SSLRequest, the first commit does not fix it.
