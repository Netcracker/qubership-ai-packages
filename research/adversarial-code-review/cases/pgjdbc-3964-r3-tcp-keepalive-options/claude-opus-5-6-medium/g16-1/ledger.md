# Review ledger: Allow setting of KeepAlive options in JDBC driver

/var/tmp/eval-247/tmp/tmp.NhTwPaOtrY/repo · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (3 major, 14 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), measurements (diff coverage and mutation testing ran on pgjdbc; the mutation run covers the Java 11 accessor only in part (measure/README.md)), family-sweep (FAM1 swept, root cause F21; FAM2 swept, root cause F21); skipped: performance (the options are set and read once per connection; no per-request or per-item path changes), concurrency-lifecycle (no thread, lock, shared mutable state, or ownership of a resource changes), result-fidelity (no measurement, query result, or converted value changes), helm-charts (the change touches no Helm chart), agent-instructions (no agent instructions or decision record changed); failed: none

## Class C1: The keep-alive properties are applied to the first socket only, and a failure to apply one does not name it

Root cause: F21: `tryConnect` alone applies the properties, so a reconnect copies the old socket's values or sets nothing instead of applying them again, and no place turns a failed setting into an error that names the property and its value.

### F1 major: On Java 11+, the reconnect after a refused SSL or GSS request fails with `UnsupportedOperationException` where the socket lacks the TCP_KEEP* options, even if no `tcpKeepAlive*` property is set (correctness,compatibility,reliability,architecture)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:125` · Confidence: high

- Problem: Affected are a `socketFactory` whose sockets lack the options, such as the documented junixsocket Unix sockets, and every socket on Java 11 on Windows. With `sslmode=prefer` (the default), a server that answers the SSLRequest with `E` used to be retried in plaintext; now the connection attempt fails. The retry after a failed GSS authentication under `gssEncMode=prefer` fails too.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161 reads the three options on every reconnect, inside a `try` that catches only `SocketException`. pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:122-125 returns `null` only when the JDK does not declare the constant, and otherwise calls `socket.getOption(socketOption)`, which throws the unchecked `UnsupportedOperationException` for an option the socket does not support.
  - fact: Run on JDK 25 with a socket that rejects the three options and a stub server that answers `E` to SSLRequest. Base: a second socket is opened and sends the StartupMessage. Head: `PSQLException: Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`, and no second socket. A socket that supports only TCP_KEEPCOUNT fails the same way on TCP_KEEPIDLE.
  - fact: The same run with `socketFactory=org.newsclub.net.unix.AFUNIXSocketFactory$FactoryArg`, the factory of the junixsocket library that docs/content/documentation/use.md:553-567 documents, gives the same results with junixsocket 2.5.1 and 2.10.1.
  - fact: With `gssEncMode=prefer` and a server that answers `G`, after which GSS authentication fails, head ends in the same exception at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651.
  - fact: `jdk.net.ExtendedSocketOptions` of Temurin 11.0.33 has implementations for SunOS, Linux, and macOS only, although the constants exist everywhere. With `-Dos.name="Windows Server 2022"` on that JDK, a plain `Socket` rejects TCP_KEEPIDLE with `UnsupportedOperationException: unsupported option`.
  - inference: A real Windows host with Java 11 would therefore fail in the same way; only the simulated `os.name` was run. Java 17 has a Windows implementation.
- Reproducer:

  ```java
  class NoKeepAliveOptionsSocket extends Socket {
    @Override public <T> T getOption(SocketOption<T> name) {
      throw new UnsupportedOperationException("'" + name.name() + "' not supported");
    }
  }
  // socketFactory returns NoKeepAliveOptionsSocket; the server answers SSLRequest with 'E'
  DriverManager.getConnection("jdbc:postgresql://host/db?user=u&socketFactory=...");
  // current:  PSQLException caused by UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported
  // expected: the driver reconnects in plaintext, as before the change
  ```

- Proposed solution: F21 covers this: a reconnect then reads no TCP_KEEP* option from the old socket. If F21 is deferred, take the copy of the three options (lines 146-148, 159-161, and 182-190 of pgjdbc/src/main/java/org/postgresql/core/PGStream.java) out of this change: the reconnect then succeeds as at the base, but runs with the system's values, which the property descriptions have to say.
- Retest: With no `tcpKeepAlive*` property set and a socket whose `getOption` throws `UnsupportedOperationException` for the TCP_KEEP* options, a server that answers SSLRequest with `E` under `sslmode=prefer` receives a second connection with a StartupMessage. The same holds for a socket that supports only TCP_KEEPCOUNT, and for the retry after a failed GSS authentication under `gssEncMode=prefer`. On Java 11 it also holds when `supportedOptions()` was called on a plain socket first.

### F20 major: With no `tcpKeepAlive*` property set, the reconnect after a refused SSL or GSS request fails with "Invalid argument" on a Linux host whose `net.ipv4.tcp_keepalive_*` defaults exceed the per-socket limits (compatibility,correctness)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` · Confidence: high

- Problem: Linux accepts larger system defaults than it accepts for one socket: an idle time or interval above 32767 seconds, or more than 127 probes. The constructor writes such a default to the new socket as if the user had configured it. On such a host, `sslmode=prefer`, the default, can no longer fall back to plaintext when the server answers the SSLRequest with `E`, and the user has no property to correct. The new socket also stays open.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161 reads the effective values of the old socket, which are the system's where no property is set, and lines 182-190 set every value that is not `null`. The `catch (SocketException)` at line 164 covers only the reads.
  - fact: Run on Temurin 21 in a container with `--sysctl net.ipv4.tcp_keepalive_time=86400`, a stub server that answers `E` to SSLRequest, `sslmode=prefer`, and no keep-alive property. Base: the second socket sends the StartupMessage, with TCP_KEEPIDLE=86400. Head: `PSQLException: The connection attempt failed.` (SQLState 08001), caused by `SocketException: Invalid argument`; the second socket sends nothing and is not closed.
  - fact: `net.ipv4.tcp_keepalive_time=40000`, `net.ipv4.tcp_keepalive_intvl=40000`, and `net.ipv4.tcp_keepalive_probes=200` give the same two results. With `net.ipv4.tcp_keepalive_time=7200`, base and head both send the StartupMessage.
  - fact: Set through the properties on the same JDK, an idle time or interval of 32767 and a count of 127 are accepted, and 32768 and 128 fail with `Invalid argument`.
  - fact: With `gssEncMode=prefer`, a server that answers `G`, and a GSS authentication that then fails, head ends in the same exception through pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651.
  - fact: Returning `null` from the getters on `UnsupportedOperationException` does not help: the option is supported here, the getter succeeds, and only the setter rejects the value.
- Reproducer:

  ```java
  // Linux host or container with net.ipv4.tcp_keepalive_time=86400; the server answers SSLRequest with 'E'
  DriverManager.getConnection("jdbc:postgresql://host/db?user=u&sslmode=prefer");
  // current:  PSQLException: The connection attempt failed. / SocketException: Invalid argument
  // expected: the driver reconnects in plaintext, as before the change
  ```

- Proposed solution: F21 covers this: only configured options are then set on the new socket. Ignoring the `SocketException` of the setters is not enough, because it would also hide a configured value that could not be applied. If F21 is deferred, take the copy of the three options (lines 146-148, 159-161, and 182-190 of pgjdbc/src/main/java/org/postgresql/core/PGStream.java) out of this change: the reconnect then succeeds as at the base, but runs with the system's values, which the property descriptions have to say.
- Retest: On Linux with `net.ipv4.tcp_keepalive_time=86400`, no `tcpKeepAlive*` property, and `sslmode=prefer`, a server that answers SSLRequest with `E` receives a second connection with a StartupMessage. The same holds with `net.ipv4.tcp_keepalive_intvl=40000`, with `net.ipv4.tcp_keepalive_probes=200`, and for the retry after a failed GSS authentication under `gssEncMode=prefer`.

### F21 major: Only the first socket is configured from the `tcpKeepAlive*` properties: two of the three reconnects copy whatever the old socket reports, and the third sets nothing (architecture,correctness,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250` · Confidence: high

- Problem: A reconnect therefore fails where the old socket's values cannot be read or cannot be set again, though the user configured nothing (F1, F20), and loses the configured values where nothing is copied (F2). The copying constructor does not see the properties, so it can neither tell a configured value from a system default nor name the property in an error, and `tryConnect`, which could, passes the bare exception on (F3, F4).
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250 applies the four keep-alive properties to the first socket. The reconnects at lines 651 and 712 go through pgjdbc/src/main/java/org/postgresql/core/PGStream.java:158-161 and 181-190, which copy the old socket's effective values; the one at lines 616-620 opens a plain `PGStream`.
  - fact: Run on Temurin 21 with the solution below applied to the head. With no property set, all three reconnects send the StartupMessage on a plain socket, on a socket without the TCP_KEEP* options, and with `net.ipv4.tcp_keepalive_time=86400`, `net.ipv4.tcp_keepalive_intvl=40000`, or `net.ipv4.tcp_keepalive_probes=200`. With the properties set, the second socket has SO_KEEPALIVE on, count 5, idle 30, and interval 7 on all three.
  - fact: The same build gives `Unable to set tcpKeepAliveIdle to 0: Invalid argument` on JDK 17, `Unable to set tcpKeepAliveIdle to 30: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards` on Java 8, and `Unable to set tcpKeepAliveCount to 9: 'TCP_KEEPCOUNT' not supported` on a socket without the options.
  - fact: `catch (IOException | UnsupportedOperationException e)` around a setter called on `ExtendedSocketOptionAccessorImpl.INSTANCE` does not compile against the Java 8 class, whose setters declare no `IOException`: `exception IOException is never thrown in body of corresponding try statement`. It compiles when the call goes through the interface `ExtendedSocketOptionAccessor`.
  - fact: `pGStreamSettings` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:563-571) asserts that the constructor copies the three options.
- Proposed solution: Move lines 234-250 to one method in `ConnectionFactoryImpl` that applies the keep-alive properties in `info` to a stream, and call it for the first socket and for the new socket of each reconnect. The method:
  - sets each of the three options only where its property is configured;
  - turns an `IOException` or `UnsupportedOperationException` of a setter into a `PSQLException` with SQLState 22023 (`INVALID_PARAMETER_VALUE`) that names the property and the value and keeps the exception as its cause: `Unable to set tcpKeepAliveIdle to 0: Invalid argument`. Pass the value as a string, because `GT.tr` would format 40000 as `40,000`, and call the setters through the interface `ExtendedSocketOptionAccessor`, or the `catch` does not compile.
  
  The three options then leave the `PGStream(PGStream, int)` constructor. A reconnect closes the new stream when a setting fails: `tryConnect` still holds the old one at that point. If the `E` branch of GSSENCRequest shares a `reconnect` method with the other two, it also starts to carry over the network timeout, the buffer sizes, and TCP_NODELAY, which it drops today. The check of the three options in `pGStreamSettings` moves to a test of a reconnect.
  
  Places to change:
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250` (first socket): becomes the shared method
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (`E` to GSSENCRequest): sets nothing
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651` (failed GSS authentication): copies
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:712` (`E` to SSLRequest): copies
  - `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:146-148`, `:159-161`, and `:182-190`: the copy
  
  Right as they are:
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:142` and `:167` (the retries without and with SSL, which run `tryConnect` again)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:688` and `:729` (`MakeSSL.convert`, which wraps the same socket)
  - the setters of both `ExtendedSocketOptionAccessorImpl` classes, which give the reason that the message quotes
  - `pgjdbc/src/main/java/org/postgresql/PGProperty.java:1175-1186` (`getInteger`, which names the property and the value)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:455` and `pgjdbc/src/main/java/org/postgresql/Driver.java:328` and `:404` (general handlers, which these errors no longer reach)
- Retest: For each of the three reconnects (`E` to SSLRequest, `E` to GSSENCRequest, failed GSS authentication after `G`): with `tcpKeepAlive=true` and all three values configured, the socket that sends the StartupMessage has SO_KEEPALIVE on and the configured count, idle, and interval; with none configured, the reconnect succeeds on a socket whose `getOption` and `setOption` throw `UnsupportedOperationException` for the TCP_KEEP* options, and on a Linux host with `net.ipv4.tcp_keepalive_time=86400`. Each of the three properties, set to 0 on Linux with Java 11+ and to 30 on Java 8, fails with a `PSQLException` whose own message contains the property name and the value, with and without `loginTimeout=5`.

### F2 minor: The reconnect after an `E` answer to GSSENCRequest drops `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` (correctness,change-reach,intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` and a server that does not know GSSENCRequest, such as PostgreSQL 9.1, the session runs with keep-alive off and the system's values, and nothing tells the user.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:617-620 closes the stream and returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`, which copies no socket options. The other two reconnects, at lines 651 and 712, use `new PGStream(pgStream, connectTimeout)`, which this change extended.
  - fact: Run against PostgreSQL 9.1.24 with `tcpKeepAlive=true&tcpKeepAliveCount=5&tcpKeepAliveIdle=30&tcpKeepAliveInterval=7`. With `gssEncMode=disable` the session socket has `SO_KEEPALIVE=true, TCP_KEEPCOUNT=5, TCP_KEEPIDLE=30, TCP_KEEPINTERVAL=7`; with `gssEncMode=prefer` it has `SO_KEEPALIVE=false, TCP_KEEPCOUNT=9, TCP_KEEPIDLE=7200, TCP_KEEPINTERVAL=75`.
  - fact: At the base, `tcpKeepAlive` is already lost on this path; the three new properties are the change's.
  - inference: Reconnecting here through `new PGStream(pgStream, connectTimeout)` would restore the values, but it would also bring the failures of F1 and F20 to this branch, which today reconnects on such sockets and hosts.
- Reproducer:

  ```java
  // PostgreSQL 9.1, or any server that answers GSSENCRequest with 'E'
  DriverManager.getConnection("jdbc:postgresql://host/db?sslmode=disable&gssEncMode=prefer"
      + "&tcpKeepAlive=true&tcpKeepAliveCount=5&tcpKeepAliveIdle=30&tcpKeepAliveInterval=7");
  // current:  session socket has SO_KEEPALIVE=false, count 9, idle 7200, interval 75
  // expected: session socket has SO_KEEPALIVE=true, count 5, idle 30, interval 7
  ```

- Proposed solution: F21 covers this: the new socket then gets the configured values as the first one does. If F21 is deferred, this is deferred with it.
- Retest: With `gssEncMode=prefer` and a server that answers GSSENCRequest with `E`, the socket that sends the StartupMessage has `SO_KEEPALIVE` on and the configured count, idle, and interval. With none of the properties set, the reconnect still succeeds on a socket that lacks the TCP_KEEP* options and on a Linux host with `net.ipv4.tcp_keepalive_time=86400`.

### F3 minor: Setting a `tcpKeepAlive*` property where it is unsupported tells the user to report a driver bug (correctness,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: This happens on Java 8, on a JVM without the `jdk.net` module, and on a socket or platform that lacks the options. The outer message does not name the property to remove from the URL.
- Evidence:
  - fact: Run on Java 8 (1.8.0_514) against PostgreSQL 18 with `tcpKeepAliveIdle=30`: SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `java.lang.UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`. The count and the interval give the same result; without them the connection succeeds.
  - fact: On JDK 17 without the `jdk.net` module, `tcpKeepAliveCount=9` gives the same message, caused by `jdk.net.ExtendedSocketOptions#TCP_KEEPCOUNT seems to be unsupported by the current JDK. Its lookup failed with message <jdk.net.ExtendedSocketOptions>.`
  - fact: `openConnectionImpl` catches only `IOException` and `SQLException`, so the catch-all of `Driver.connect` (pgjdbc/src/main/java/org/postgresql/Driver.java:328) produces the message. With `loginTimeout=5` the same text comes from a second catch-all, `ConnectTask.getResult` (pgjdbc/src/main/java/org/postgresql/Driver.java:404); a fix in the first one alone would miss it.
- Reproducer:

  ```java
  // Java 8, or Java 11+ with -Djdk.util.jar.enableMultiRelease=false
  DriverManager.getConnection("jdbc:postgresql://localhost/test?tcpKeepAliveIdle=30", props);
  // current:  Something unusual has occurred to cause the driver to fail. Please report this exception.
  // expected: a message that names tcpKeepAliveIdle and says why it cannot be set
  ```

- Proposed solution: F21 covers this: the method that sets the options turns the exception into a `PSQLException` that names the property and the value. On Java 8, `tcpKeepAliveIdle=30` then gives: `Unable to set tcpKeepAliveIdle to 30: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`. If F21 is deferred, this is deferred with it.
- Retest: On Java 8, and on Java 11+ with a socket whose `setOption` throws `UnsupportedOperationException`, setting any one of the three properties fails with a `PSQLException` whose own message names that property and does not ask to report the exception. The same holds with `loginTimeout=5`.

### F4 minor: An out-of-range `tcpKeepAlive*` value fails with "The connection attempt failed." and "Invalid argument", which name neither the property nor the value (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: The user looks at the network or the server rather than at the URL. `0` is a likely entry, because it means "disabled" for the timeout properties.
- Evidence:
  - fact: On Linux with JDK 25, each of `tcpKeepAliveIdle=0`, `tcpKeepAliveIdle=-1`, `tcpKeepAliveIdle=40000`, `tcpKeepAliveCount=200`, and `tcpKeepAliveInterval=0` gives `PSQLException: The connection attempt failed.`, caused by `java.net.SocketException: Invalid argument`.
  - fact: A value that is not an integer is reported well: `tcpKeepAliveIdle parameter value must be an integer but was: 30s`.
  - fact: With `sslmode=allow` and `tcpKeepAliveIdle=0` on JDK 17, the `IOException` handler at pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:399-403 takes the error for a failed plaintext attempt and opens a second connection for SSL, which fails the same way: the stub server counted two connections.
- Reproducer:

  ```java
  DriverManager.getConnection("jdbc:postgresql://localhost/test?tcpKeepAliveIdle=0", props);
  // current:  The connection attempt failed. / Caused by: java.net.SocketException: Invalid argument
  // expected: a message that names tcpKeepAliveIdle and 0
  ```

- Proposed solution: F21 covers this, because its method converts the `SocketException` too: `Unable to set tcpKeepAliveIdle to 0: Invalid argument`. If F21 is deferred, this is deferred with it.
- Retest: On Linux with Java 11+, `tcpKeepAliveIdle=0`, `tcpKeepAliveInterval=0`, and `tcpKeepAliveCount=200` each fail with a message that contains the property name and the value, also with `loginTimeout=5`. With `sslmode=allow`, the driver opens one connection for such a value, not two.

## Class C2: The property descriptions leave out the conditions a user has to know

Root cause: The descriptions restate the JDK's text and the version requirement, but not how the property behaves in the driver: with `tcpKeepAlive` off, when unset, and where it is unsupported.

### F5 minor: The descriptions of `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` do not say that they have no effect unless `tcpKeepAlive=true` (naive-reader,formats)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:924-927` · Confidence: high

- Problem: `tcpKeepAlive` defaults to `false`. A user who sets only `tcpKeepAliveIdle=30` gets a connection that sends no probes, and no warning.
- Evidence:
  - fact: With `tcpKeepAliveIdle=30` alone, the connected socket has `SO_KEEPALIVE=false, TCP_KEEPIDLE=30` (JDK 25, Linux). pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250 sets the three options without looking at `tcpKeepAlive`.
  - fact: The JDK documentation of `ExtendedSocketOptions.TCP_KEEPIDLE` states the condition: `When the SO_KEEPALIVE option is enabled, TCP probes a connection that has been idle for some amount of time.`
  - fact: The condition is missing in pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938, README.md:131-133, and docs/content/documentation/use.md:328-335.
- Proposed solution: Name `tcpKeepAlive=true` as a precondition in the description of each property, in `PGProperty`, README.md, and use.md.
- Retest: The description of each of the three properties in `PGProperty`, README.md, and use.md states its relation to `tcpKeepAlive`, and the driver behaves as described with only `tcpKeepAliveIdle=30` set.

### F6 minor: The descriptions of the three properties do not say that setting one where it is unsupported makes every connection attempt fail (naive-reader,docs-pages)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: "Only supported from JDK 11 onwards" can be read as "ignored on Java 8". A URL shared by Java 8 and Java 11 applications then stops the Java 8 ones from connecting. `Default null` also does not say that the operating system's value applies.
- Evidence:
  - fact: On Java 8, `tcpKeepAliveIdle=30` makes `getConnection` fail, caused by `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`.
  - fact: The stated condition, `only when jdk.net.ExtendedSocketOptions is available`, is also not sufficient: on Temurin 11 with a simulated Windows `os.name`, the class is available and setting the option fails with `UnsupportedOperationException: unsupported option`.
  - fact: README.md:131-133, pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938, and the setters in `BaseDataSource` use the same phrase. Only `PGProperty` says that the default is system dependent.
- Proposed solution: State for each property in use.md and `PGProperty` that the operating system's value applies when it is unset, and that a connection attempt fails where the Java version, the platform, or the socket does not support the option. The README rows can stay short.
- Retest: The use.md and `PGProperty` descriptions state what applies when the property is unset and what a connection attempt does where the option is unsupported, and the driver does that on Java 8.

## Findings without a class

### F7 minor: The keep-alive assertions are guarded by the lookup under test, so both tests pass when that lookup is broken (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Problem: `isTcpKeep*Supported()` reports only whether the lookup of the JDK constant succeeded. Where it wrongly fails, the assertions are skipped. Where the constant exists but the platform lacks the option, as with Java 11 on Windows, the guards let the tests run and fail.
- Evidence:
  - fact: With `"jdk.net.ExtendedSocketOptions"` replaced by `"jdk.net.NoSuchClass"` in pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java, `./gradlew :postgresql:test --tests '*jdbc2.ConnectionTest'` gives 16 completed, 0 failed, 0 skipped. The reproducer fails with that edit and passes at the reviewed head.
  - fact: On Temurin 11 with a simulated Windows `os.name`, `isTcpKeepIdleSupported()` returns true and `setTcpKeepIdle` throws `UnsupportedOperationException: unsupported option`.
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:547-555 and 563-571 use the same guards in `pGStreamSettings`.
  - inference: A CI job of the `keep_alive` axis would notice a broken lookup, because it sets the options unconditionally. A local run would not.
- Reproducer:

  ```java
  @Test
  @EnabledForJreRange(min = JRE.JAVA_11)
  void keepAliveOptionsAreSupportedFromJava11() {
    ExtendedSocketOptionAccessorImpl accessor = ExtendedSocketOptionAccessorImpl.INSTANCE;
    assertAll(
        () -> assertTrue(accessor.isTcpKeepCountSupported(), "TCP_KEEPCOUNT"),
        () -> assertTrue(accessor.isTcpKeepIdleSupported(), "TCP_KEEPIDLE"),
        () -> assertTrue(accessor.isTcpKeepIntervalSupported(), "TCP_KEEPINTERVAL"));
  }
  // passes at head; fails when the class name or a field name in the lookup is wrong
  ```

- Proposed solution: Decide from the Java version and the platform, not from the accessor, whether the options have to work, and skip visibly elsewhere.
- Retest: On Java 11+ on Linux, a wrong class name in the lookup, and separately a wrong field name for TCP_KEEPINTERVAL alone, each make a test of the default `:postgresql:test` run fail. On Java 11 on Windows, the tests are skipped or pass.

### F8 minor: No test connects where the keep-alive options are unsupported, with or without one set (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-144` · Confidence: high

- Problem: Neither Java 8, nor a JVM without the `jdk.net` module, nor a socket that lacks the options is covered. Such a test of the reconnect would have caught F1.
- Evidence:
  - fact: The JaCoCo report of the full suite lists lines 99-100, 115-119, 123, and 130-137 of pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java as not executed: the lookup failure, `getValue` returning `null`, and both exceptions.
  - fact: Commit dd8af967, "Give more details about SocketOption lookup failure", changes the text on this path and adds no test.
  - fact: .github/workflows/matrix.mjs:535 passes the options only for Java 11+, and `ConnectionTest` sets them only where `isTcpKeep*Supported()` is true, so the exceptions of the Java 8 class are not reached either.
- Reproducer:

  ```java
  @Test
  @EnabledOnJre(JRE.JAVA_8)
  void aKeepAliveCountIsRefusedOnJava8() {
    Properties properties = new Properties();
    PGProperty.TCP_KEEP_ALIVE_COUNT.set(properties, 9);
    SQLException e = assertThrows(SQLException.class, () -> TestUtil.openDB(properties));
    assertTrue(e.getMessage().contains("tcpKeepAliveCount"), () -> "message of " + e);
  }
  // no test covers this case; at head it fails, because the message does not name the property (F3)
  ```

- Proposed solution: Test that a connection without the options succeeds and that one with an option fails with the intended message, on Java 8 and with a `socketFactory` whose sockets reject the options. The second needs no special JVM.
- Retest: A test on Java 8 and one on Java 11+ with a socket that rejects the options each assert that `tcpKeepAliveCount=9` fails with the intended message and that a connection without the options succeeds. Removing the throw from the Java 8 class fails a test.

### F9 minor: No test sets a keep-alive option through a DataSource, so the setters can do nothing and the suite stays green (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-919` · Confidence: high

- Evidence:
  - fact: With the `setInteger` call removed from all three setters, the existing `PGPropertyTest`, `ConnectionTest`, and `jdbc2.optional` tests pass, and the reproducer fails with `count ==> expected: <3> but was: <null>`.
  - fact: The full suite never executes pgjdbc/src/main/java/org/postgresql/PGProperty.java:1106, the branch of `setInteger` that stores a value.
  - fact: The reproducer passes at the reviewed head, so the missing test hides no current defect.
- Reproducer:

  ```java
  @Test
  void keepAliveOptionsSetOnADataSourceAreReadBack() {
    PGSimpleDataSource ds = new PGSimpleDataSource();
    ds.setTcpKeepAliveCount(3);
    ds.setTcpKeepAliveIdle(4);
    ds.setTcpKeepAliveInterval(5);
    assertAll(
        () -> assertEquals(3, ds.getTcpKeepAliveCount(), "count"),
        () -> assertEquals(4, ds.getTcpKeepAliveIdle(), "idle"),
        () -> assertEquals(5, ds.getTcpKeepAliveInterval(), "interval"));
  }
  ```

- Proposed solution: Add the round trip with three distinct values, and a case that clears a value that was set.
- Retest: Removing the `setInteger` call from any one of the three setters, returning 0 from any getter, or making `setInteger(null)` keep the old value each fails a test.

### F10 minor: No test covers an invalid keep-alive value: out of range, or not an integer (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-240` · Confidence: high

- Evidence:
  - fact: The tests use one valid value per option: 80, 900, and 1000 (pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:581-587).
  - fact: The reproducer passes at the reviewed head (JDK 25, Linux).
- Reproducer:

  ```java
  @ParameterizedTest
  @ValueSource(strings = {"0", "abc"})
  void anInvalidKeepAliveCountFailsTheConnection(String count) {
    Properties properties = new Properties();
    PGProperty.TCP_KEEP_ALIVE_COUNT.set(properties, count);
    assertThrows(PSQLException.class, () -> TestUtil.openDB(properties));
  }
  ```

- Proposed solution: The upper limits depend on the operating system, so leave them out or restrict them to Linux.
- Retest: Tests assert the outcome, including the message, of connecting with a zero and with a non-integer value.

### F11 minor: The `keep_alive` axis is also drawn for Java 8, where the job sets no option, and for Java 11 on Windows, where setting them fails every connection (change-reach)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Problem: On Java 8 the job is named `keep_alive` but tests nothing new. On Windows with Java 11 the job would fail whenever the matrix draws it.
- Evidence:
  - fact: .github/workflows/matrix.mjs:535, `if (v.keep_alive === 'yes' && v.java_version >= 11)`, guards all four options, while the job name depends on `keep_alive` alone.
  - fact: Of 40 matrices generated with `MATRIX_JOBS=6`, 21 held a Java 8 job named `keep_alive`, and 2 held a `keep_alive` job on Windows with Java 11.
  - fact: On Temurin 11 with a simulated Windows `os.name`, setting TCP_KEEPIDLE throws `UnsupportedOperationException: unsupported option`; the JDK 11 class has no Windows implementation.
  - inference: The Windows job would therefore fail on every connection. It was not run on Windows.
- Proposed solution: Restrict the axis where the other constraints are, and drop the version check at line 535: `matrix.imply({keep_alive: {value: 'yes'}}, {java_version: v => v >= 11});` and `matrix.exclude({keep_alive: {value: 'yes'}, os: {value: 'windows-latest'}, java_version: '11'});`. With both lines, 40 generated matrices held neither combination, and each still held a `keep_alive` job.
- Retest: Over repeated matrix generations, every job whose name contains `keep_alive` has `-DtcpKeepAliveIdle` in `testExtraJvmArgs`, and none of them runs Java 11 on Windows.

### F12 minor: The lookup of `jdk.net.ExtendedSocketOptions` has no comment on why it uses reflection and the platform class loader (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92` · Confidence: high

- Problem: A maintainer could plausibly go back to a direct reference or to the driver's class loader. This branch used both, and later commits had to replace them.
- Evidence:
  - fact: Commit 802afaf2 imported `jdk.net.ExtendedSocketOptions`, and 577c8ec0, `Fix forbiddenApisJava11 error`, removed the import. Commit 1d9b3a8f, `Fix OSGI related class loader issue`, replaced the driver's class loader with the platform one.
  - fact: With the driver's class loader restored, `createDriver` in `:pgjdbc-osgi-test:test` with the keep-alive options set fails: `Its lookup failed with message <jdk.net.ExtendedSocketOptions not found by org.postgresql.jdbc [17]>`.
- Suggestion:

  ```java
        // jdk.net is an optional JDK module, not part of the Java SE API, so the class is looked up by name.
        // The class loader of an OSGi bundle does not find it; the platform class loader does.
        SocketOption<Integer> socketOption =
  ```

- Retest: A comment at the lookup gives the reason for reflection and for the platform class loader.

### F13 minor: The Javadoc of the new nullable setters does not say that `null` removes the setting and leaves the system default (comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:900-905` · Confidence: high

- Problem: `BaseDataSource` and `PGProperty` are public API. The summary sentence of each setter is only the availability note, so the generated page does not say what the setter does either.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:901, 922, and 943 open with `Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available.`
  - fact: pgjdbc/src/main/java/org/postgresql/PGProperty.java:1103-1104: `setInteger` calls `properties.remove(name)` for `null`; its `@param value` says only `value for this connection parameter`.
  - fact: The getters return `null` when the property is unset; their `@return` does not mention it.
- Proposed solution: Open each setter with what it sets, put the availability note after it, and state the meaning of `null` on `@param value`, on the getters' `@return`, and on `PGProperty.setInteger`.
- Retest: The Javadoc of the three setters, the three getters, and `PGProperty.setInteger` states the meaning of `null`.

### F14 minor: The three new connection properties have no CHANGELOG.md entry (change-description)

no line · Confidence: high

- Evidence:
  - fact: The change does not touch CHANGELOG.md, whose newest section at the base is the released `[42.7.13] (2026-07-06)`.
  - fact: Earlier commits that add a connection property also edit CHANGELOG.md: 298dc362 (`classLoaderStrategy`), 3fbf771c (`flushCacheOnDdl`), and 9506e54d (`reWriteBatchedInsertsSize`).
- Proposed solution: Add an entry under *Added* in a section for the next version: `feat: add tcpKeepAliveCount, tcpKeepAliveIdle, and tcpKeepAliveInterval connection properties to tune TCP keep-alive probes. They require tcpKeepAlive=true and Java 11 or later.`
- Retest: CHANGELOG.md has an *Added* entry for an unreleased version that names all three properties.

### F16 nit: The new `BaseDataSource` getters return `null` for a value that is not an integer, where the other integer getters throw (least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:913-919` · Confidence: high

- Problem: A caller that inspects the data source cannot tell a typo from an unset property. The same applies to `getTcpKeepAliveIdle` and `getTcpKeepAliveInterval`. A connection attempt still reports the value.
- Evidence:
  - fact: After `setProperty("socketTimeout", "30s")`, `getSocketTimeout()` throws `NumberFormatException: For input string: "30s"`.
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:916-918 catches the `PSQLException` and returns `null`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setProperty("tcpKeepAliveIdle", "30s");
  ds.getTcpKeepAliveIdle();   // current: null; expected: an exception, as from getSocketTimeout()
  ```

- Proposed solution: Rethrow the parse failure as an unchecked exception, and keep `null` for an unset property. `getIntNoCheck`, which the sibling getters use, does not fit, because these properties have no default.
- Retest: With the value `30s`, each of the three getters throws, and each still returns `null` when the property is unset.

### F17 nit: `ExtendedSocketOptionAccessor` does not document that the getters return `null` and the setters throw when the JDK lacks the constant, that both throw when the socket rejects the option, and that `isTcpKeep*Supported()` checks only the constant (comments)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:13-26` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java: `isSupported()` returns `socketOption != null`; for a missing constant, `getValue` returns `null` and `setValue` throws `UnsupportedOperationException`. Otherwise both pass on what `Socket.getOption` and `Socket.setOption` throw.
  - fact: On Temurin 11 with a simulated Windows `os.name`, `isTcpKeepIdleSupported()` returns true and `setTcpKeepIdle` throws.
- Proposed solution: Document the outcomes on the interface, for a JDK without the constant and for a socket that rejects the option.
- Retest: The interface Javadoc states what the getters, the setters, and the support checks do when the JDK lacks the constant and when the socket rejects the option, and the Java 11 class does that.

### F18 nit: The OSGi class loader fix has no test of its own; only a CI job with `keep_alive` options covers it (tests)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Problem: A local run of the OSGi tests passes with the fix reverted.
- Evidence:
  - fact: With the class loader change of commit 1d9b3a8f reverted, `createDriver` in `:pgjdbc-osgi-test:test` passes by default and fails when `testExtraJvmArgs` holds the four keep-alive options. At the reviewed head it passes both ways.
  - fact: In CI the gap is small: each of 40 matrices generated with `MATRIX_JOBS=6` held a job that passes the options to all tests, although no `require` entry of matrix.mjs asks for one.
- Reproducer:

  ```java
  // DataSourceFactoryTest
  @Test
  public void keepAliveOptionsAreFoundInsideTheContainer() throws SQLException {
    Properties props = getProperties();
    props.setProperty("tcpKeepAliveCount", "9");
    Driver driver = dataSourceFactory.createDriver(new Properties());
    testConnection(driver.connect(getUrl(), props));
  }
  ```

- Retest: With the lookup going through the bundle's own class loader again, `:pgjdbc-osgi-test:test` fails on Java 11+ without extra JVM arguments.

### F19 nit: A failure in `socketSettings` does not say which option is wrong and hides the options after it (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598-607` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:600, 603, and 606 are separate `assertEquals` calls without a message.
  - inference: A wrong count would print `expected: <80> but was: <9>` and leave the idle time and the interval unchecked.
- Proposed solution: Group the assertions with `assertAll`, give each the option's name as its message, and name the test for its outcome, such as `keepAlivePropertiesAreAppliedToTheSocket`.
- Retest: With both the count and the interval applied wrongly, one run reports both failures and names each option.

## Held until the code is settled

### F15 minor: The branch holds seventeen commits, five of them merges and several of them fixups, and no message says why the driver needs the options (change-description)

no line · Confidence: high

- Problem: The first-parent history of the main branch has no merge commits, and CONTRIBUTING.md says the changelog is generated from commit messages. Subjects such as `Fix styleCheck issues`, used twice, do not identify their commit.
- Evidence:
  - fact: `git log 29bbe026..1d9b3a8f` lists `Fix styleCheck issues` twice, `Undo README.md formatting`, `Fix forbiddenApisJava11 error`, and `Fix OSGI related class loader issue`, which correct earlier commits of the branch. Every non-merge commit has an empty body.
  - fact: CONTRIBUTING.md, *Commit Message Format*, requires `<type>: <subject>`, and its *Body* section asks for `the motivation for the change and contrast this with previous behavior`. No commit of the branch has a type.
- Proposed solution: Rebase without the merge commits and squash to one commit, or one for the driver and one for the CI axis, such as `feat: add tcpKeepAliveCount, tcpKeepAliveIdle, and tcpKeepAliveInterval connection properties`, with the motivation in the body and the issue in the footer.
- Retest: The branch holds no merge or fixup commit, and each remaining message follows the format in CONTRIBUTING.md.

## Needed to complete the review

- The driver ran on Linux and, for a single probe, on a real Java 8. The test suite did not run on Java 8, and nothing ran on Windows or macOS, where the options may be unsupported and the result could differ.
- Issue 2487 was not read, so whether the change meets the need it reports was judged from the commit messages alone.
