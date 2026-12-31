# Review ledger: fix: connectTimeout across connection retries, and non-SSL fallback on sslResponseTimeout

e78c293fcdc6..40cc939247af · revision 40cc939247af2cbacb61ee9e49cf48cabbe646e3

Result: REQUEST_CHANGES (7 major, 12 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), reliability (single, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 64 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (group-2, profile medium; not read: 0 of 60 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage (16 of 26 changed lines) and mutation (16 mutants, 7 survived), only over tests that work without a PostgreSQL server), family-sweep (connect-time-limits swept: 22 sites, 15 wrong; root-cause finding F24); skipped: problem-fit (no speed, memory, capacity or usability benefit claimed, and no feature request), result-fidelity (no value users read as a result is computed), performance (the changed code runs once per connection attempt, not per request or item), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: A complete login after a fallback or a failover, successful GSS encryption, and the tests that need a server (SslTest, DriverTest.connectFailover) were not run, because no PostgreSQL server was available

## Class C1: Which failures lead to the plaintext fallback

Root cause: The fallback is decided by the exception type that leaves tryConnect, which does not say whether the wait for the SSLRequest reply or another phase timed out.

### F1 major: A read timeout after TLS is established makes sslmode=prefer reconnect in plaintext and send the password unencrypted (correctness,security,architecture,intent-scope,reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: It needs only `socketTimeout` and the default `sslmode`: a server that supports TLS but is slow to authenticate is downgraded, and with the `password` method anyone on the network path can read the password. Timeouts that plaintext cannot fix are retried too, and fail later than before.
- Evidence:
  - fact: The catch at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-372 checks only `sslMode == SslMode.PREFER`, while `tryConnect` covers the TCP connect (line 194), the GSS request (line 249), the SSL request (line 255), and authentication (line 282).
  - fact: Run of the reproducer against a loopback server. Head: the server gets the password over TLS, then a second connection with `StartupMessage` and the password in plaintext. Base: `Read timed out`, no second connection. Commit 37daaed already behaves like the head.
  - fact: Run with `gssEncMode=prefer&sslResponseTimeout=1000` against a server that ignores GSSENCRequest: the head sends GSSENCRequest twice, never SSLRequest, and fails after 2 s; the base sends it once and fails after 1 s.
  - fact: Run with `socketTimeout=1` against a server that refuses SSL with `N` and then stays silent: the head repeats the same plaintext startup and fails after 2 s; the base fails after 1 s.
  - fact: Run with `connectTimeout=2` against one unreachable host: the head calls `connect` again with a 1 ms timeout and attaches a second `Connect timed out`; the base connects once.
  - fact: Commit 37daaed claims the fallback only for "When the database doesn't respond within sslResponseTimeout".
- Reproducer:

  ```java
  // The server completes TLS, asks for a cleartext password, and then stalls.
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port
      + "/test?user=u&password=secret&socketTimeout=1"); // sslmode defaults to prefer
  // current:  a second connection sends StartupMessage and "secret" in plaintext
  // expected: SQLException caused by "Read timed out", no second connection
  ```

- Proposed solution: The exception type does not say which phase timed out. `enableSSL` knows it: let it signal a missing reply to SSLRequest, for example with its own exception, and fall back on that signal alone. A run with such an exception kept the fallback for a server that ignores SSLRequest and removed the second connection in all four cases above. With `sslNegotiation=direct` there is no SSLRequest reply, so no fallback happens there, as today.
- Retest: With sslmode=prefer: a server that completes TLS and then stalls until socketTimeout, before or after the password message, gets no plaintext connection. A server that ignores GSSENCRequest with gssEncMode=prefer gets one GSSENCRequest. A server that refuses SSL and then stays silent gets one startup packet. A TCP connect timeout leads to one connect. A server that ignores SSLRequest still gets a plaintext attempt.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F10 minor: The Javadoc of tryConnectWithoutSsl promises a fallback for a timeout during SSL negotiation, but a stalled TLS handshake gets none (comments,correctness,least-surprise,architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:135-139` · Confidence: high

- Problem: This includes every timeout with `sslNegotiation=direct`. In the other direction, the Javadoc does not mention the callers that arrive after a rejected login, or after a timeout outside SSL negotiation.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:52-54 wraps a handshake timeout in a `PSQLException` with `CONNECTION_FAILURE`, which pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:367-368 rethrows.
  - fact: Run with `connectTimeout=2` and a server that answers `S` and stalls, and with `sslNegotiation=direct&connectTimeout=4&sslResponseTimeout=1000` and a silent server: both end in `SSL error: Read timed out`, after 2 s and 4 s, with no second connection. The base gives the same; the Javadoc's claim is new.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344 calls the method after `INVALID_AUTHORIZATION_SPECIFICATION`. The removed comment named that case: "Try non-SSL connection to cover case like "non-ssl only db"".
- Proposed solution: F1 decides which timeouts lead here. With its fix, the Javadoc has to name the two conditions that remain: no reply to SSLRequest within `sslResponseTimeout`, and a login rejected with `INVALID_AUTHORIZATION_SPECIFICATION`. If F1 is deferred, this is deferred with it. A fallback after a stalled handshake would need a handshake limit shorter than `connectTimeout`, which is a change of its own.
- Retest: Every condition under which openConnectionImpl calls the method is named by its Javadoc, and every condition it names leads to the call. Check a missing SSLRequest reply, a stall after 'S', a silent server with sslNegotiation=direct, a rejected login, and an authentication timeout.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

## Class C2: What connectTimeout covers

Root cause: The change turns connectTimeout from a limit on each connect into shared time without settling which hosts, waits, and reconnects share it. F24 describes the one place that would decide it.

### F2 major: One connectTimeout covers the whole host list, so a host that is unresponsive or slow to log in leaves every later host a 1 ms connect timeout, and failover fails (correctness,reliability,architecture,compatibility)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: Any later host more than 1 ms away is reported as unreachable and recorded as `ConnectFail`, although the same URL connected before the change. `sslmode` does not matter.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 takes `startNanos` before the `while (hostIter.hasNext())` loop at line 315, and `remainingConnectTimeout` returns 1 once the time is spent (line 175).
  - fact: Run with `connectTimeout=2&sslmode=disable`, a first host that never accepts, and a second with a 20 ms connect delay. Head: the second host gets `connect(..., 1)` and the call fails with `Connect timed out`. At the base and at 37daaed it gets 2000 and is reached. The default `sslmode` and the default `connectTimeout` give the same result.
  - fact: Run with `connectTimeout=5&sslmode=require` and a first host that accepts TCP but ignores SSLRequest: the second host gets 1 ms at the head and 5000 ms at the base.
  - fact: Run with `connectTimeout=2&targetServerType=primary&sslmode=disable`, a healthy standby that takes 2.5 s to accept the login, and a second host with a 20 ms connect delay. Head: the second host gets `connect(..., 1)` and the call fails with `Connect timed out`. Base: it gets 2000 ms and is reached.
  - fact: docs/content/documentation/use.md:493-494: "The driver will try once to connect to each of them in order until the connection succeeds."
  - fact: The message of commit 40cc939 names only retries such as "TSL -> non TLS fallback", not a limit shared by hosts.
- Reproducer:

  ```java
  // 10.255.255.1 drops packets; goodhost is healthy and a few ms away
  DriverManager.getConnection(
      "jdbc:postgresql://10.255.255.1,goodhost/test?connectTimeout=2", props);
  // current:  goodhost is tried with a 1 ms timeout: "Connect timed out"
  // expected: connects to goodhost after about 2 s
  ```

- Proposed solution: F24 has the fix: the time starts anew for each host. `loginTimeout` already limits the whole call. If F24 is deferred, take the shared time out of this change, so that every connect gets the full `connectTimeout` again, as before.
- Retest: With an unresponsive first host, a healthy second host is tried with the full connectTimeout and reached, with sslmode=disable and with sslmode=prefer. The same holds for a third host after two unresponsive ones, and after a first host that accepts TCP but ignores SSLRequest with sslmode=require and connectTimeout=5. The same holds after a standby that takes 2.5 s to log in, with connectTimeout=2 and targetServerType=primary.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F4 major: A retry after a slow first attempt gets a 1 ms connect timeout and fails, for example the plaintext fallback with connectTimeout=5 and otherwise default settings (correctness,reliability,change-description,intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174-175` · Confidence: high

- Problem: It happens whenever the wait for the SSL reply or a login rejected with 28000 takes as long as `connectTimeout`. For the SSL reply, the second commit takes away what the first one adds: the user still waits the full 5 seconds, also with `connectTimeout=2`, and gets the original failure from any server more than 1 ms away.
- Evidence:
  - fact: Run against a server that ignores SSLRequest, accepts plaintext, and has a 20 ms connect delay. With `connectTimeout=5` and `connectTimeout=2` the head starts the fallback after 5 s with `connect(..., 1)`, which fails with `Connect timed out`. At 37daaed the fallback gets the full value and reaches the server. With the default of 10 the head gives it about 4980 ms and reaches the server.
  - fact: Run with `connectTimeout=1`, a login rejected with SQLState 28000 after 1.2 s, and a 20 ms connect delay. Head: the retry gets `connect(..., 1)` and fails with `Connect timed out`, for `sslmode=prefer` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344) and for `sslmode=allow` (line 351). Base: it gets 1000 ms and reaches the server in both modes.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645-655 limits the wait for the SSL reply by `sslResponseTimeout` and the socket timeout, not by `connectTimeout`, although docs/content/documentation/use.md:161 says of `sslResponseTimeout`: "If this is greater than the current connectTimeout then connectTimeout will be used."
- Reproducer:

  ```java
  // db ignores SSLRequest, accepts plaintext, and is more than 1 ms away
  DriverManager.getConnection("jdbc:postgresql://db/test?connectTimeout=5", props);
  // current:  the fallback connects with a 1 ms timeout; fails after about 5 s
  // expected: a plaintext connection
  ```

- Proposed solution: F24 has the fix: neither the wait for the SSL reply nor the login is charged to the connect time. Capping the wait at `connectTimeout`, as use.md describes, is not enough: nothing would be left for the retry either. If F24 is deferred, take the shared time out of this change, so that every connect gets the full `connectTimeout` again, as before.
- Retest: Against a server that ignores SSLRequest, accepts plaintext, and has a 20 ms connect delay, sslmode=prefer with default sslResponseTimeout connects in plaintext for connectTimeout=5 and for connectTimeout=2. With connectTimeout=1 and a 28000 rejection after 1.2 s, the retry reaches the same server for sslmode=prefer and for sslmode=allow.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F5 major: The remaining timeout is computed once per tryConnect, so reconnects inside it and the TLS handshake still ignore the time already spent (correctness,intent-scope,reliability,change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181` · Confidence: high

- Problem: The driver also reconnects when the server answers SSLRequest or GSSENCRequest with `E`, and when GSS authentication fails with `gssEncMode=prefer`. In these cases, and in a handshake on a retry, the connection still exceeds `connectTimeout`, contrary to commit 40cc939: "Now we compute the remaining timeout for every attempt."
- Evidence:
  - fact: The value from line 181 reaches the reconnects at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:588, 620, and 681. pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43 reads the full property again for the handshake.
  - fact: Run with `connectTimeout=3` and an `E` reply after 1.5 s: the reconnect gets `connect(..., 3000)`, for SSLRequest and, with `gssEncMode=prefer`, for GSSENCRequest. The base gives the same. The new fallback after the same 1.5 s (`sslResponseTimeout=1500`) gets 1479.
  - fact: Run with `connectTimeout=3&sslmode=allow`, a 28000 rejection after 1.5 s, and a stalled handshake on the retry: the retry's connect gets 1494 ms, but its handshake waits 3 s, so the call takes 4.6 s, the same as at the base.
  - fact: Run with `connectTimeout=3`, a first connect that takes 1 s, and an `E` reply to SSLRequest: the reconnect gets 3000 ms again, at the head and at the base.
  - inference: The reconnect at line 620, after a failed GSS authentication, takes the same argument; it was read, not run.
- Reproducer:

  ```java
  // The server answers SSLRequest with 'E' after 1.5 s
  DriverManager.getConnection("jdbc:postgresql://host/test?connectTimeout=3", props);
  // current:  the reconnect calls Socket.connect(address, 3000)
  // expected: the time that is left, as for the fallback after sslResponseTimeout
  ```

- Proposed solution: F24 has the fix: each reconnect and handshake takes the time left when it starts. If F24 is deferred, take the shared time out of this change, so that every connect gets the full `connectTimeout` again, as before. The message of 40cc939 then must not claim a limit for every attempt.
- Retest: With connectTimeout=3 and an 'E' reply 1.5 s after SSLRequest, the reconnect gets the same connect timeout, within 100 ms, as the fallback gets with sslResponseTimeout=1500 against a server that ignores SSLRequest. The two also match when the first connect takes 1 s. The same holds for an 'E' reply to GSSENCRequest with gssEncMode=prefer. With sslmode=allow, a 28000 rejection after 1.5 s, and a stalled handshake, the handshake waits no longer than the connect timeout that the retry got.

### F24 major: `connectTimeout` is applied at 13 places, and 11 give a wrong limit: the shared clock counts every wait and every host, while reconnects and TLS handshakes ignore it (reliability,architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:168-176` · Confidence: high

- Problem: A longer or shorter clock does not help: the time after a slow reply is too short for a retry, and the reconnects never look at the clock. A fix at one place leaves the others wrong.
- Evidence:
  - fact: Made by this change. With `connectTimeout=2`, a host after an unresponsive one gets a 1 ms connect; the base gives it 2000 ms. With `connectTimeout=1`, a retry after a login rejected with 28000 after 1.2 s gets 1 ms; the base gives 1000 ms.
  - fact: The same at the base, but now claimed by commit 40cc939 ("Now we compute the remaining timeout for every attempt."). With `connectTimeout=3`, the reconnect after an `E` reply gets 3000 ms, and the TLS handshake waits 3 s, whatever was spent before.
  - fact: Trial of the proposal, which changes 71 lines in the two files and adds a class of about 35 lines, with a 20 ms connect delay. The next host gets the full time, also after a slow standby. The fallback after an ignored SSLRequest gets 4979 ms with `connectTimeout=5` and 1980 ms with `connectTimeout=2`. The retry after the 28000 rejection gets 978 ms (`prefer`) and 977 ms (`allow`). With `connectTimeout=3` and a first connect of 1 s, the reconnect after `E` gets 1979 ms and a handshake fails after about 2 s. One unreachable host still fails after 2 s with `connectTimeout=2`.
  - fact: Trial of the alternative, 37daaed with a fallback only on a missing SSLRequest reply: the next host, the fallback, both 28000 retries, and the reconnects all get the full `connectTimeout`, and one unreachable host gets a single connect and fails after 2 s with `connectTimeout=2`.
  - inference: The reconnect at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:620 needs a failed Kerberos authentication and was read, not run. It takes the same argument as the one at line 681.
- Proposed solution: Decide what the time covers: only connects and TLS handshakes, separately for each host. Create a small object inside the host loop that holds the `connectTimeout` time left, and pass it to `tryConnect`, `enableGSSEncrypted`, `enableSSL`, and `MakeSSL.convert` in place of `connectTimeoutMs` and `startNanos`. Each connect and each handshake asks it for its limit when it starts and charges only its own duration. The waits for a reply and the login have settings of their own and are not charged. 0 stays 0, and the seconds are converted once, without overflow. The whole call can then exceed `connectTimeout`; `loginTimeout` limits that.
  
  If that is more than this change should carry, drop commit 40cc939 instead. With the fix of F1, a connect timeout is no longer retried, so one unreachable host still fails after a single `connectTimeout`. The overflow (F9) then needs its own fix.
  
  Wrong today, in ConnectionFactoryImpl.java: the conversion and the start of the clock (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297), the remaining time (168-176) and the one place that asks for it (181), the next host (340), the retries (344, 351, 372), and the reconnects (588, 620, 681). Also the TLS handshake (pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43). Right today: the first connect (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:194) and the call that applies the limit (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:271).
  
  The limits that come from other settings are not part of this fix. Wrong: the fallback's first read, which gets no limit (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:372, F3), the TLS handshake without `socketTimeout` (F25), the GSS reply (555-565, F26 and F28), `socketTimeout` lost in the reconnect (588, F27), the SSL reply (645-655, F28), and the conversion of `socketTimeout` (197-200, 259-261, and pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:66, F29). Right: the reconnect that copies the read timeout (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:137-178), `loginTimeout` (pgjdbc/src/main/java/org/postgresql/Driver.java:719-727), and the reads that `socketTimeout` alone limits, as documented (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:789, 1054, and 1131, and pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:143).
- Retest: (1) After an unresponsive host, and after a standby that takes longer than connectTimeout to log in, the next host gets the full connectTimeout. (2) With connectTimeout=1 and a 28000 rejection after 1.2 s, the retry reaches a server with a 20 ms connect delay, for sslmode=prefer and for allow. (3) With connectTimeout=5 and with 2, the plaintext fallback reaches such a server after it ignores SSLRequest. (4) With connectTimeout=3, the reconnect after an 'E' reply to SSLRequest or GSSENCRequest gets the same limit, within 100 ms, as the fallback gets after a wait of the same length, also when the first connect takes 1 s. (5) With sslmode=allow, a stalled handshake on the retry waits no longer than the connect timeout that the retry got. (6) connectTimeout=2147484 and 4294968 connect, in plaintext and over TLS.

### F9 minor: A negative or overflowing connectTimeout, including the documented maximum 2147484, silently becomes a 1 ms timeout (correctness,compatibility)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296` · Confidence: high

- Problem: The user sees "Connect timed out" at once and looks for a network problem. Before the change these values failed too, but the cause named the timeout.
- Evidence:
  - fact: `2147484 * 1000` overflows `int` to -2147483296, and line 175 turns every value that is not positive into 1. docs/content/documentation/use.md:259: "The timeout is specified in seconds max(2147484)".
  - fact: Run with `connectTimeout=2147484` and with `connectTimeout=-1`. Head: `connect(..., 1)` and `SocketTimeoutException: Connect timed out`. Base: cause `IllegalArgumentException: connect: timeout can't be negative`.
  - fact: Larger values can wrap to a short positive timeout, which a check for negative values does not catch: `connectTimeout=4294968` gives `connect(..., 704)` at the head and at the base.
  - fact: Run with only line 296 changed to a `long` product capped at `Integer.MAX_VALUE`: `connectTimeout=2147484` connects with `sslmode=disable`, but a server that accepts SSL then fails with `IllegalArgumentException: timeout can't be negative`, because pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:43 multiplies in `int` too.
- Reproducer:

  ```java
  DriverManager.getConnection("jdbc:postgresql://host/test?connectTimeout=2147484", props);
  // current:  Socket.connect(address, 1): "Connect timed out"
  // expected: a connect timeout of Integer.MAX_VALUE ms, about 24.8 days
  ```

- Proposed solution: Convert seconds to milliseconds without overflow, capped at `Integer.MAX_VALUE`, both here and in `MakeSSL.convert`; changing only this line moves the failure to the TLS handshake. Reject a negative value, with a message like the one `PGProperty.getInt` uses: `connectTimeout parameter value must be 0 or greater but was: -1`.
- Retest: connectTimeout=2147484 and connectTimeout=4294968 connect to a server with a 20 ms connect delay, both with sslmode=disable and over TLS, and Socket.connect gets Integer.MAX_VALUE. connectTimeout=-1 fails with an error that names connectTimeout.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F11 minor: The Javadoc of remainingConnectTimeout does not say whether the clock starts per try, per host, or once for the whole host list (naive-reader,vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164-168` · Confidence: high

- Problem: A caller who passes the start of the current try, as "when the connection attempt began" suggests, gets the full timeout every time.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:164: "when the connection attempt began". Lines 135 and 166 use "attempt" for a single try: "after an SSL connection attempt failed", "so the attempt fails quickly".
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 takes the only value passed, once, before the loop over the hosts.
- Proposed solution: F24 decides where the time starts and what counts. Name both in the Javadoc of what replaces this method, and keep "attempt" for one `tryConnect` call. If F24 is deferred and the shared time is taken out, this Javadoc goes with it.
- Retest: From the Javadoc of the code that computes the remaining time, if any is left, a reader can say whether a retry on the same host and a try on the next host share the time, and "attempt" has one meaning in it.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F13 minor: The `connectTimeout` entry still describes a limit on one socket connect, while several attempts now share the value (docs-pages,change-reach)

`docs/content/documentation/use.md:257-259` (outside the diff) · Confidence: high

- Problem: A user who sizes the value by the documentation cannot know that time spent on a failed attempt shortens the next one.
- Evidence:
  - fact: docs/content/documentation/use.md:258: "The timeout value used for socket connect operations. If connecting to the server takes longer than this value, the connection is broken." README.md:126 and pgjdbc/src/main/java/org/postgresql/PGProperty.java:173-177 say the same.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181 subtracts the time since line 297 for every attempt.
- Proposed solution: F24 decides what the value covers. State it here: which retries on a host share it, that the next host does not, and which phases count. Keep the README and the `PGProperty` Javadoc consistent. If F24 is deferred and the shared time is taken out, the entry is right again.
- Retest: The connectTimeout entry says whether an SSL or non-SSL retry and the next host share the timeout, as the code does.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Findings without a class

### F3 major: With default settings, a server that accepts the connection but never answers now blocks getConnection forever instead of failing after 5 seconds (reliability,compatibility)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371-372` · Confidence: high

- Problem: The plaintext attempt reads the server's first reply without a limit unless `socketTimeout` is set, and it is off by default. A hung server, or a proxy with a dead backend, used to fail at `sslResponseTimeout`, and the next host in the URL was tried; now that host is never reached. Setting `loginTimeout` releases the caller but not the driver's thread and socket, so each retry by a pool leaves one more of both.
- Evidence:
  - fact: Run of the reproducer. Base: `Read timed out` after 5 s. Head: a second connection opens at 5 s and the call was still blocked after 30 s.
  - fact: The same server followed by a healthy host: the base reaches the healthy host after 5 s; the head was still blocked after 20 s and had not contacted it.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:197-200 sets a read timeout only when `socketTimeout > 0`; the remaining connect time limits only `Socket.connect`.
  - fact: pgjdbc/src/main/java/org/postgresql/PGProperty.java:778-779 gives this case as the reason for `sslResponseTimeout`: "without a timeout here, the client can wait forever".
  - fact: Run with `loginTimeout=1` and a silent server: at both revisions the caller gets `Connection attempt timed out.` after 1 s. At the head, the thread `PostgreSQL JDBC driver connection thread` is still blocked in `doAuthentication` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:789) 9 s after the start; at the base it is gone by then.
- Reproducer:

  ```java
  // The kernel accepts the connection; nothing ever answers
  ServerSocket hung = new ServerSocket(0);
  DriverManager.getConnection(
      "jdbc:postgresql://localhost:" + hung.getLocalPort() + "/test", "u", "p");
  // current:  does not return
  // expected: SQLException after a bounded time (5 s before the change)
  ```

- Proposed solution: Limit the wait for the first server reply on the fallback connection, for example to `sslResponseTimeout` or a smaller `socketTimeout`, and restore the configured read timeout once the server has answered. The remaining connect time is not a sufficient limit, since `connectTimeout=0` leaves none. When the wait expires, the original exception goes to the host loop as it does now.
- Retest: With default settings, a server that accepts and never writes makes getConnection fail within a bounded time, also with connectTimeout=0. With a healthy second host in the URL, the connection goes there. With loginTimeout=1, the driver's connection thread also ends within a bounded time.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F6 major: No test covers the fallback to a non-SSL connection after `sslResponseTimeout`, or that only `sslmode=prefer` falls back (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:370-376` · Confidence: high

- Problem: The fallback is the purpose of the first commit. A regression that removes it, or that lets `sslmode=require` continue in plaintext, would pass the tests.
- Evidence:
  - fact: The only test change is the failure message in `ConnectTimeoutTest.timeout` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectTimeoutTest.java:73-76). That test connects to an unreachable address, so its timeout comes from the TCP connect.
  - fact: `git grep -i -e sslResponseTimeout -e SSL_RESPONSE_TIMEOUT -- pgjdbc/src/test testkit` finds nothing.
  - fact: Run of the reproducer: `prefer` passes at the head and fails at the base with `The connection attempt failed.`; `require` passes at the head and fails when line 371 accepts every mode, because the connection then succeeds in plaintext. `ConnectTimeoutTest` passes with that same edit.
  - fact: In a mutation run over `ConnectTimeoutTest` and `LoginTimeoutTest`, both mutants of the condition at line 371 survive, and no test reaches line 148.
- Reproducer:

  ```java
  // The server on 127.0.0.1 reads the SSLRequest and never replies.
  // It answers a plaintext startup packet with AuthenticationOk ... ReadyForQuery.
  // firstPackets records the request code of each connection.
  // connect() sets sslResponseTimeout=500, gssEncMode=disable, assumeMinServerVersion=14.

  @Test
  void preferFallsBackToPlaintextWhenTheServerIgnoresTheSslRequest() throws Exception {
    try (Connection con = connect("prefer")) {
      // 80877103 is SSLRequest, 196608 is the protocol 3.0 startup packet
      assertEquals(Arrays.asList(80877103, 196608), firstPackets);
    }
  }

  @Test
  void requireDoesNotFallBackWhenTheServerIgnoresTheSslRequest() {
    SQLException e = assertThrows(SQLException.class, () -> connect("require"));
    assertInstanceOf(SocketTimeoutException.class, e.getCause(), () -> "cause of " + e);
    assertEquals(Collections.singletonList(80877103), firstPackets);
  }
  ```

- Proposed solution: The two tests run against a loopback `ServerSocket` in about 0.5 s each and need no PostgreSQL.
- Retest: A test with a server that accepts the connection and ignores SSLRequest shows that sslmode=prefer returns a working plaintext connection, and fails at the base. Another shows that sslmode=require fails without sending a plaintext startup packet, and fails when the PREFER condition is removed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F7 minor: When the plaintext fallback after an SSL timeout reaches the server and is rejected, the user sees only `Read timed out` (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:149-156` · Confidence: high

- Problem: A wrong password or a missing database is reported as `The connection attempt failed.` with SQLState 08001. An application that prints the message or checks the SQLState does not see the server's error.
- Evidence:
  - fact: Run against a server that ignores SSLRequest and answers the plaintext startup with a `FATAL` error: `PSQLException: The connection attempt failed.`, cause `SocketTimeoutException: Read timed out`. The server's error is only a suppressed exception of that cause.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:151-155 always rethrows `originalException`.
- Proposed solution: After an SSL timeout, throw a server error from the plaintext attempt and attach the timeout as suppressed; for any other failure keep the original exception. For a wrong password the user would then see the server's own text, `FATAL: password authentication failed for user "u"`, with SQLState 28P01.
- Retest: After an SSL response timeout, a server FATAL error on the plaintext attempt is the thrown SQLException, with its own SQLState, and the timeout stays reachable from it. Holds for SQLState 28P01 and for 3D000.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F8 minor: The downgrade log record does not say why encryption was dropped, and the timeout that caused it is lost when the fallback succeeds (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:146` · Confidence: high

- Problem: Two causes now produce the same record: a rejected login (28000) and a timeout. A user who finds an unencrypted connection that took 5 extra seconds cannot tell which one happened, even with `FINE` enabled.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:344 and 372 both reach this record, whose only parameter is the host. `originalException` is not used when the fallback succeeds.
  - inference: No other record covers it: the catch blocks of `openConnectionImpl` log only an exception that leaves the inner `try`.
- Proposed solution: The message stays `Downgraded to non-encrypted connection for host localhost:5432`, followed by the stack trace of the cause, such as `java.net.SocketTimeoutException: Read timed out`.
- Suggestion:

  ```java
        log(Level.FINE, "Downgraded to non-encrypted connection for host {0}", originalException,
  ```

- Retest: With FINE enabled, a successful downgrade after an SSL response timeout and one after a 28000 rejection produce distinguishable records.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F12 minor: The documentation does not say that sslmode=prefer now continues without encryption when sslResponseTimeout expires (docs-pages,change-reach)

`docs/content/documentation/use.md:160-161` (outside the diff) · Confidence: high

- Problem: A user who relied on this timeout to fail the connection now gets an unencrypted one.
- Evidence:
  - fact: docs/content/documentation/use.md:161: "Time in milliseconds to wait for a response after requesting an SSL encrypted connection from the server." It does not say what happens when the time runs out.
  - fact: docs/content/documentation/use.md:117 lists the `sslmode` values and gives no fallback rule for `prefer`, the default.
- Proposed solution: In the `sslResponseTimeout` entry, state the result at the limit: with `sslmode=prefer` the driver retries without SSL, and with `require` or stricter the connection fails. Mention the fallback in the `sslmode` entry too.
- Retest: Both entries state what happens with sslmode=prefer when sslResponseTimeout expires, and the statement matches the code.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F14 minor: No test checks the connect timeout of a retry when only part of `connectTimeout` is spent, or that of the next host (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:296-297` · Confidence: high

- Problem: `ConnectTimeoutTest.timeout` covers one case: a retry after the whole timeout is spent. A change that gives every retry 1 ms, or a different timeout to the next host, would pass it.
- Evidence:
  - fact: With the implementation of 37daaed, `ConnectTimeoutTest.timeout` fails: `Connection timeout should be ~5000 ms, but was 10030 ms`. With `startNanos` moved into the host loop it still passes.
  - fact: Run of the reproducer. The first case passes at the head and fails at 37daaed with `connect timeouts [10000, 10000]`. The second fails at the head with `connect timeouts [9993, 9490]` and passes with `startNanos` in the loop.
  - fact: `DriverTest.connectFailover` uses two hosts, but asserts only that a connection is returned.
  - inference: An implementation that returned 1 for every retry would pass `ConnectTimeoutTest.timeout`, because its only retry starts after the deadline.
- Reproducer:

  ```java
  // connectTimeouts records the timeout argument of each Socket.connect call.
  // The server ignores the SSLRequest; sslResponseTimeout=500, connectTimeout=10.

  @Test
  void fallbackConnectsWithTheRemainingTimeout() throws Exception {
    delayFirstConnect(1000); // the socket factory takes 1 s for the first connect
    connect("127.0.0.1:" + port, "prefer").close();
    assertEquals(2, connectTimeouts.size(), () -> "connect timeouts " + connectTimeouts);
    assertTrue(connectTimeouts.get(1) > 1 && connectTimeouts.get(1) <= 9000,
        () -> "connect timeouts " + connectTimeouts);
  }

  @Test
  void theNextHostConnectsWithTheFullTimeout() {
    assertThrows(SQLException.class,
        () -> connect("127.0.0.1:" + port + ",localhost:" + port, "require"));
    assertEquals(2, connectTimeouts.size(), () -> "connect timeouts " + connectTimeouts);
    // current: about 9490
    assertTrue(connectTimeouts.get(1) >= 9900, () -> "connect timeouts " + connectTimeouts);
  }
  ```

- Proposed solution: Record the timeout passed to `Socket.connect` through a custom `socketFactory`, so that the tests do not measure elapsed time. The second case shows the failure of F2.
- Retest: One test fails when a retry on the same host gets either the full connectTimeout or 1 ms after a first connect that used up part of the time. Another asserts the connect timeout of the second host and fails when startNanos is taken before the host loop.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F15 minor: No test covers `connectTimeout=0`, which the new `remainingConnectTimeout` has to special-case (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:169-171` · Confidence: high

- Problem: If the check were lost, zero would become a 1 ms timeout, and users who disabled the timeout could connect only to a very close server.
- Evidence:
  - fact: docs/content/documentation/use.md:259: "a value of zero means that it is disabled".
  - fact: The mutant that replaces `connectTimeoutMs == 0` with false survives `ConnectTimeoutTest` and `LoginTimeoutTest`. With that edit the reproducer fails with `expected: <[0, 0]> but was: <[1, 1]>`; it passes at the head.
  - fact: No test in pgjdbc/src/test sets `connectTimeout` to 0.
- Reproducer:

  ```java
  // connectTimeouts records the timeout argument of each Socket.connect call.
  // The server ignores the SSLRequest; sslResponseTimeout=500, sslmode=prefer.
  @Test
  void zeroConnectTimeoutStaysDisabledOnEveryAttempt() throws Exception {
    connectWithTimeout(0).close();
    // without the check at line 169: [1, 1]
    assertEquals(Arrays.asList(0, 0), connectTimeouts);
  }
  ```

- Retest: A test with connectTimeout=0 asserts that the first attempt and the fallback both call Socket.connect with 0, and fails when the zero check is removed.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F16 minor: No test checks that the fallback's own failure is kept when both attempts fail after a timeout (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:151` · Confidence: high

- Problem: The reason the plaintext attempt failed is available only as a suppressed exception, and losing it would go unnoticed.
- Evidence:
  - fact: The mutant that removes this line survives, although `ConnectTimeoutTest.timeout` executes it. That test asserts only the type of `e.getCause()` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectTimeoutTest.java:68-71).
  - fact: The reproducer passes at the head and fails with the line removed: `expected: <1> but was: <0>`.
- Reproducer:

  ```java
  // The server ignores the SSLRequest and answers the plaintext startup
  // with an ErrorResponse whose SQLSTATE is 28000.
  @Test
  void aFailedFallbackIsSuppressedInTheOriginalTimeout() {
    SQLException e = assertThrows(SQLException.class, () -> connect("prefer"));
    assertInstanceOf(SocketTimeoutException.class, e.getCause(), () -> "cause of " + e);
    // without addSuppressed: 0
    assertEquals(1, e.getCause().getSuppressed().length, () -> "suppressed in " + e.getCause());
  }
  ```

- Proposed solution: If F7 changes which of the two exceptions is thrown, the test asserts them the other way round.
- Retest: A test in which the SSL attempt times out and the server rejects the plaintext attempt asserts that both the timeout and the rejection are reachable from the thrown exception. It fails when the addSuppressed call is removed.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F19 nit: The Javadoc of tryConnectWithoutSsl does not say that a failed fallback throws originalException, with the new failure suppressed (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:134-142` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:151-155 rethrows `originalException` and casts anything that is not an `SQLException` to `IOException`, while the parameter type is `Exception`.
  - fact: The removed inline comment stated the rule: "non-SSL failed as well, so re-throw original exception".
- Proposed solution: Add `@param originalException` with the two permitted types, and a `@throws` line for the rethrow.
- Retest: The Javadoc states which exception the caller gets when both attempts fail, as the code does.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F20 nit: The @return text says that 1 makes "the attempt" fail quickly, but the value limits only the TCP connect (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:166` · Confidence: high

- Problem: When the server accepts within 1 ms, as on a loopback address, the attempt goes on with the SSL and authentication reads.
- Evidence:
  - fact: The value ends in `socket.connect(address, timeout)` (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:271).
  - fact: The wait for the SSL reply uses `sslResponseTimeout` or the socket timeout (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:645-655).
- Suggestion:

  ```java
     *         returns 1 (minimum positive timeout) so the socket connect fails quickly.
  ```

- Retest: The @return text claims a limit only for the socket connect, or the later reads are limited too.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F21 nit: `Math.min(remaining, Integer.MAX_VALUE)` never changes the value, because `remaining` cannot exceed the `int` `connectTimeoutMs` (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:175` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:174: `long remaining = connectTimeoutMs - elapsedMs;`, where `connectTimeoutMs` is an `int` and `elapsedMs` is not negative, since `startNanos` is an earlier `System.nanoTime()` value.
- Suggestion:

  ```java
      return remaining <= 0 ? 1 : (int) remaining;
  ```

- Retest: remainingConnectTimeout has no cap that no input reaches. If connectTimeoutMs becomes a long, the cap is needed and stays.
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

### F22 nit, pre-existing: The new helper serves only the `prefer` fallback, while the `allow` branch keeps its own copy of the same retry logic (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:345-365` · Confidence: high

- Problem: A fix to the retry, such as its time limit, has to be made twice.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:143-156 and 348-365 both retry with another `SslMode`, log the switch, and rethrow the first exception with the second one suppressed. They differ in the target mode and the two log messages.
  - fact: The base has both copies inline; the change extracts one of them.
- Proposed solution: Give the helper the target `SslMode` and derive the log texts from it, so that the `allow` branch can call it and drop the local `ex` and its catch blocks. The rendered log messages stay as they are.
- Retest: The retry, log, and suppress sequence exists once and serves both sslmode=prefer and sslmode=allow.
- Disposition: extend_scope
- Follow-up: not filed

## Held until the code is settled

### F17 minor: Commit 37daaed adds the fallback without a deadline, so at that commit an unreachable host takes twice connectTimeout and ConnectTimeoutTest fails (change-description)

no line · Confidence: high

- Problem: A bisect that stops at 37daaed meets a failure that the next commit fixes.
- Evidence:
  - fact: Run at 37daaed with one host that never accepts and `connectTimeout=2`: two connects of 2000 ms each, and a failure after 4 s.
  - fact: `ConnectTimeoutTest.timeout`, with the implementation of 37daaed: `Connection timeout should be ~5000 ms, but was 10030 ms`.
- Proposed solution: Squash the two commits, or put the deadline commit first. If 37daaed itself takes in the fix of F1, a connect timeout is not retried and the order no longer matters.
- Retest: At every commit of the branch, a connection to one unreachable host with connectTimeout=5 fails after about 5 seconds.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F18 minor: The body of commit 37daaed refers to "The failure" in GitHub Actions Windows runners without saying which failure it is (change-description)

no line · Confidence: high

- Problem: A reader with a stack trace or a failing CI job cannot match it to this commit. "we might want to fallback" also leaves open whether the driver does fall back.
- Evidence:
  - fact: 37daaed: "When the database doesn't respond within sslResponseTimeout, we might want to fallback to non-ssl connection. The failure triggers in GitHub Actions Windows runners."
  - fact: CONTRIBUTING.md:464: "The body should include the motivation for the change and contrast this with previous behavior."
- Proposed solution: Name the exception a caller got before the change and the test that failed, and state the new behavior and its condition as a fact.
- Retest: The body quotes the exception or names the failing test, and says what the driver does after sslResponseTimeout with sslmode=prefer.
- Introduced by: 37daaed1e10ff83dba5cdfd801dc79f88d11a966

### F23 nit: The body of commit 40cc939 spells TLS as "TSL" (change-description)

no line · Confidence: high

- Evidence:
  - fact: 40cc939: "(e.g. TSL -> non TLS fallback)".
- Retest: The commit body contains no "TSL".
- Introduced by: 40cc939247af2cbacb61ee9e49cf48cabbe646e3

## Older than this change

### F25 major, pre-existing: The TLS handshake ignores `socketTimeout` and `sslResponseTimeout`, so with `connectTimeout=0` a stalled handshake blocks forever (reliability)

`pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:42-43` (outside the diff) · Confidence: high

- Problem: `MakeSSL.convert` replaces the read limit the socket already has with the full `connectTimeout`. A user who disables `connectTimeout` and relies on `socketTimeout` has no limit here; with the default `connectTimeout`, `socketTimeout=1` waits 10 seconds.
- Evidence:
  - fact: Run against a server that answers `S` and then stalls. `connectTimeout=0&socketTimeout=1` was still blocked after 13 s. `socketTimeout=1` alone failed after 10 s. The base e78c293 gives the same, so the change did not introduce this.
  - fact: Run with `sslmode=require&sslNegotiation=direct&connectTimeout=0` against a silent server: still blocked after 13 s, also with `socketTimeout=1&sslResponseTimeout=1000`. pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:655 sets the response timeout just before the call to `MakeSSL.convert`, which overwrites it. The base gives the same.
  - fact: docs/content/documentation/use.md:262: "If reading from the server takes longer than this value, the connection is closed."
- Reproducer:

  ```java
  // The server answers SSLRequest with 'S' and then sends nothing
  DriverManager.getConnection("jdbc:postgresql://host/test"
      + "?connectTimeout=0&socketTimeout=1", props);
  // current:  does not return
  // expected: "SSL error: Read timed out" after about 1 s
  ```

- Proposed solution: Limit each handshake read by the smallest positive value among the connect limit and `socketTimeout`. With `sslNegotiation=direct`, the first handshake reply is also the server's first answer, so `sslResponseTimeout` has to limit that read; otherwise the default settings with `connectTimeout=0` still have no limit. A direct handshake whose first reply takes more than 5 s then fails by default, where today it has 10 s.
- Retest: With a handshake that stalls after 'S', connectTimeout=0&socketTimeout=1 fails within about 2 s. With sslNegotiation=direct&connectTimeout=0 and a silent server, getConnection fails within a bounded time with otherwise default settings.
- Disposition: follow_up
- Follow-up: not filed

### F26 minor, pre-existing: `gssResponseTimeout` has no effect: the wait for the GSSENCRequest reply uses `sslResponseTimeout` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:555` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` or `require`, a user who sets `gssResponseTimeout` still waits for the value of `sslResponseTimeout`, 5 seconds by default.
- Evidence:
  - fact: Run with `gssEncMode=require&sslmode=disable` against a server that ignores GSSENCRequest: `gssResponseTimeout=1000` fails after 5 s, and `sslResponseTimeout=1000` fails after 1 s. The base e78c293 gives the same, so the change did not introduce this.
  - fact: Run with `gssResponseTimeout=1000&sslResponseTimeout=3000`: it fails after 3 s, at the head and at the base.
  - fact: `GSS_RESPONSE_TIMEOUT` is read only by the getter and setter at pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:364 and 373.
  - fact: docs/content/documentation/use.md:336-337: "`gssResponseTimeout` ... Time in milliseconds to wait for a response after requesting a GSS encrypted connection from the server."
- Reproducer:

  ```java
  // The server reads GSSENCRequest and never replies
  DriverManager.getConnection(
      "jdbc:postgresql://host/test?gssEncMode=require&gssResponseTimeout=1000", props);
  // current:  fails after 5 s
  // expected: fails after 1 s
  ```

- Proposed solution: Read `PGProperty.GSS_RESPONSE_TIMEOUT` here. A user who shortened this wait with `sslResponseTimeout` then has to set `gssResponseTimeout`.
- Retest: Against a server that ignores GSSENCRequest, gssEncMode=require&gssResponseTimeout=1000 fails after about 1 s, and gssResponseTimeout=1000&sslResponseTimeout=3000 also fails after about 1 s.
- Disposition: follow_up
- Follow-up: not filed

### F27 minor, pre-existing: After an `E` reply to GSSENCRequest, the reconnect loses `socketTimeout`, so the wait for the SSL reply can exceed it (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:586-589` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` and a server that does not know GSSENCRequest, `enableSSL` sees no read timeout on the new socket and waits for the full `sslResponseTimeout`.
- Evidence:
  - fact: Run with `gssEncMode=prefer&sslmode=require&socketTimeout=1` against a server that answers GSSENCRequest with `E` and then ignores SSLRequest: the SSL wait lasts 5 s. With `socketTimeout=2` it lasts 5 s too. Without the GSS step, `socketTimeout=1` ends it after 1 s. The base e78c293 gives the same, so the change did not introduce this.
  - fact: This reconnect builds a new `PGStream` from the factory and the host. The other two, at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:620 and 681, use `new PGStream(pgStream, connectTimeout)`, which copies the read timeout (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:155 and 175).
  - fact: Run with that constructor used here too: the SSL wait lasts 1 s, and a server that answers `E` and then `N` is still reached.
- Reproducer:

  ```java
  // The server answers GSSENCRequest with 'E'; on the next connection it ignores SSLRequest
  DriverManager.getConnection("jdbc:postgresql://host/test"
      + "?gssEncMode=prefer&sslmode=require&socketTimeout=1", props);
  // current:  fails after 5 s
  // expected: fails after 1 s, as with gssEncMode=disable
  ```

- Proposed solution: Replace all of lines 586-589 with `return new PGStream(pgStream, connectTimeout);`, as the other two reconnects do. The `close()` at line 586 has to go too: that constructor closes the old stream itself, and cannot read the timeout from a socket that is already closed.
- Retest: With gssEncMode=prefer&sslmode=require, an 'E' reply to GSSENCRequest, and then no reply to SSLRequest, socketTimeout=1 fails after about 1 s and socketTimeout=2 after about 2 s.
- Disposition: follow_up
- Follow-up: not filed

### F28 minor, pre-existing: The waits for the SSL and GSS replies ignore `socketTimeout` when `sslResponseTimeout=0`, and always ignore `connectTimeout`, which the documentation says limits them (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651-655` (outside the diff) · Confidence: high

- Problem: The code means to use the smaller of two limits, but it treats 0, which means no limit, as the smaller one. With `sslResponseTimeout=0`, a silent server then blocks the call forever although `socketTimeout` is set.
- Evidence:
  - fact: Run with `socketTimeout=1&sslResponseTimeout=0` against a server that ignores SSLRequest (`sslmode=require`), and against one that ignores GSSENCRequest (`gssEncMode=require`): both were still blocked after 8 s. With the default `sslResponseTimeout`, the SSL case fails after 1 s. The base e78c293 gives the same, so the change did not introduce this.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:561 has the same condition for the GSS reply.
  - fact: docs/content/documentation/use.md:262: "If reading from the server takes longer than this value, the connection is closed."
  - fact: docs/content/documentation/use.md:161 and 337 say of `sslResponseTimeout` and `gssResponseTimeout`: "If this is greater than the current connectTimeout then connectTimeout will be used." Runs with `connectTimeout=2` against a server that ignores SSLRequest, and with `gssEncMode=require&connectTimeout=1` against one that ignores GSSENCRequest: each wait lasts 5 s, at the head and at the base.
- Reproducer:

  ```java
  // The server accepts the connection and ignores SSLRequest
  DriverManager.getConnection("jdbc:postgresql://host/test"
      + "?sslmode=require&socketTimeout=1&sslResponseTimeout=0", props);
  // current:  does not return
  // expected: fails after 1 s
  ```

- Proposed solution: At both places, use the smallest positive value among the response timeout and `socketTimeout`. For `connectTimeout`, either include it in that minimum or remove the sentence from both documentation entries.
- Retest: With socketTimeout=1&sslResponseTimeout=0, a server that ignores SSLRequest with sslmode=require fails after about 1 s, and so does one that ignores GSSENCRequest with gssEncMode=require. With connectTimeout=2 and default response timeouts, both waits end after about 2 s, or the documentation no longer says that connectTimeout limits them.
- Disposition: follow_up
- Follow-up: not filed

### F29 minor, pre-existing: `socketTimeout=2147484`, the documented maximum, overflows and makes every connection fail (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:197-200` (outside the diff) · Confidence: high

- Problem: Larger values can wrap to a short timeout instead: `socketTimeout=4294968` becomes 704 ms.
- Evidence:
  - fact: `2147484 * 1000` is -2147483296 in `int`. Run with `socketTimeout=2147484`: `Something unusual has occurred to cause the driver to fail`, cause `IllegalArgumentException: timeout can't be negative`. `socketTimeout=2147483` connects. The base e78c293 gives the same, so the change did not introduce this.
  - fact: Run with `socketTimeout=4294968&sslmode=require` against a server that ignores SSLRequest: `Read timed out` after about 700 ms.
  - fact: The same product is computed at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:260 and pgjdbc/src/main/java/org/postgresql/ssl/MakeSSL.java:66. The latter has no check for positive values, so `socketTimeout=-1` connects in plaintext and fails over TLS with the same `IllegalArgumentException`.
  - fact: docs/content/documentation/use.md:263: "The timeout is specified in seconds max(2147484)".
- Reproducer:

  ```java
  DriverManager.getConnection("jdbc:postgresql://host/test?socketTimeout=2147484", props);
  // current:  IllegalArgumentException: timeout can't be negative
  // expected: connects, with a read timeout of Integer.MAX_VALUE ms
  ```

- Proposed solution: Convert seconds to milliseconds without overflow, capped at `Integer.MAX_VALUE`, at all three places, and treat a negative value the same way with and without TLS.
- Retest: socketTimeout=2147484 and socketTimeout=4294968 connect with sslmode=disable and over TLS, and neither leaves a read timeout shorter than Integer.MAX_VALUE ms. socketTimeout=-1 gives the same result with and without TLS.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available: a complete login after a fallback or a failover, successful GSS encryption, and the server-backed tests (SslTest, DriverTest.connectFailover) were not run. A failure there could add a finding.
