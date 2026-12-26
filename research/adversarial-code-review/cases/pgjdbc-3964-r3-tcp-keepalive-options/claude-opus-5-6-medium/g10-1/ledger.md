# Review ledger: Allow setting of KeepAlive options in JDBC driver

local-repo-1d9b3a8f · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (4 major, 12 minor, 4 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 461 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage 17/49 lines, 35 mutants (3 killed, 11 survived, 21 not reached); without a PostgreSQL server ConnectionTest failed, and the java11 source set is outside the tool), family-sweep (FAM1 (keep-alive option support), root-cause finding F20, profile medium); skipped: result-fidelity (no code computes or emits a value users read as a result), helm-charts (no Helm chart changed), agent-instructions (no agent instruction or decision record changed); failed: none
Not checked: The connection was exercised only against a scripted local server: ConnectionTest, the OSGi tests, and the reconnect after a failed GSS authentication did not run, because no PostgreSQL server was available; Java 8, Windows, and AIX were not run: their behavior was derived from the JDK sources and simulated on Linux; The CI matrix script was read but not run

## Class C1: Keep-alive options on the sockets a connection attempt opens

Root cause: Support for the options is assumed from the JDK alone, and a reconnect takes their values from the old socket or not at all, instead of applying the configured properties to each new socket and letting that socket accept or reject them; F20 carries the fix.

### F1 major: Reconnecting after a refused SSL or GSS negotiation can now fail even when no `tcpKeepAlive*` property is set, because `PGStream(PGStream, int)` reads and writes back the three options for every socket (correctness, compatibility, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-164` · Confidence: high

- Problem: The plaintext fallback of the default `sslmode=prefer` (the server answers `E` to SSLRequest), and the fallback after a failed GSS authentication with `gssEncMode=prefer`, stop working in two cases. The socket may not support the options, as with a custom `socketFactory`, or where the running JDK does not implement them for the operating system. The JDK sources and runs with `os.name` set indicate that for JDK 11 on Windows and for JDK 11 and 17 on AIX. Or the operating system's default may be a value that it refuses to set, such as a Linux `tcp_keepalive_time` above 32767.
- Evidence:
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:122` returns `null` only when the JDK lacks the constant. Otherwise `Socket.getOption` runs and throws `UnsupportedOperationException` for a socket without the option, and `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:164` catches only `SocketException`.
  - fact: Run on JDK 25 with the reproducer. Merge base 29bbe026: the driver reconnects and sends the startup packet. Head: SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, cause `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`.
  - fact: Run on Temurin 11.0.33 on Linux with `-Dos.name="Windows Server 2022"` and an ordinary socket: the merge base reconnects, the head fails with `UnsupportedOperationException: unsupported option`. `jdk.net.ExtendedSocketOptions.PlatformSocketOptions.create()` in that JDK has implementations for `SunOS`, `Linux` and `Mac` only.
  - fact: Run on Temurin 11.0.33 and 17.0.21 on Linux with `-Dos.name=AIX` and an ordinary socket: on both, the merge base reconnects and sends the startup packet, and the head fails with `UnsupportedOperationException`. `PlatformSocketOptions.create()` has implementations for Linux, macOS, and Windows only in 17.0.21; 21.0.13 and 25.0.5 add AIX.
  - fact: Run on Linux with JDK 25, an ordinary socket, and `net.ipv4.tcp_keepalive_time=40000`: the merge base reconnects, the head fails with `The connection attempt failed.`, cause `SocketException: Invalid argument`. It still fails if `getValue` catches `UnsupportedOperationException`.
  - fact: On JDK 11, `Socket.supportedOptions()` keeps its result in a static field: after a call on a plain socket, it also reports `TCP_KEEPCOUNT` for a socket whose `SocketImpl` lacks it. On JDK 25 it does not.
  - inference: Neither real Windows nor real AIX was run; the results there follow from the JDK sources and the runs with `os.name` set.
- Reproducer:

  ```java
  // The configured socketFactory returns this socket
  class NoTuning extends Socket {
    @Override public <T> T getOption(SocketOption<T> o) throws IOException {
      if (o.name().startsWith("TCP_KEEP")) {
        throw new UnsupportedOperationException("'" + o + "' not supported");
      }
      return super.getOption(o);
    }
  }
  // The server answers 'E' to SSLRequest; no tcpKeepAlive* property is set
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port
      + "/d?user=u&sslmode=prefer&gssEncMode=disable&socketFactory=NoTuningFactory");
  // current:  PSQLException "Something unusual has occurred...", cause UnsupportedOperationException
  // expected: the driver reconnects without SSL and sends the startup packet
  ```

- Proposed solution: The change proposed in F20 covers this: the reconnect no longer reads the options from the old socket. If F20 is deferred, the three properties have to wait with it, because removing only the copy would lose the configured values on every reconnect.
- Retest: With no `tcpKeepAlive*` property set and a server that answers `E` to SSLRequest, the driver reconnects and sends the startup packet (1) with a socket whose `getOption` throws `UnsupportedOperationException` for the three options, (2) with an ordinary socket on JDK 11 with `-Dos.name="Windows Server 2022"` and on JDK 17 with `-Dos.name=AIX`, and (3) with an ordinary socket on Linux where `net.ipv4.tcp_keepalive_time` is 40000. With the properties set on Linux, the reconnected socket has the configured values.

### F2 major: With `gssEncMode=prefer`, a server that answers `E` to the GSS request gets a connection without any of the configured `tcpKeepAlive*` settings (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: This is what a server that does not know the GSS request does, such as PostgreSQL 11 or older. The connection succeeds, and nothing reports that keep-alive is off.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:235-250` sets the options on the first socket. Line 619 then opens a new one with `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, ...)`, which copies nothing, and `tryConnect` afterwards sets only the network timeout again. The reconnects at lines 651 and 712 use the copying constructor.
  - fact: Run on JDK 25 with the reproducer. Merge base: `keepAlive=false`, so `tcpKeepAlive` was already lost here. Head: `keepAlive=false count=9 idle=7200 interval=75`, so the three new properties are lost as well. After `E` to SSLRequest instead, the head gives `keepAlive=true count=5 idle=33 interval=7`.
  - fact: Line 617 closes the old stream before line 619, and `PGStream(PGStream, int)` ignores the `SocketException` that a closed socket throws. Replacing only the constructor call would therefore still lose the settings.
- Reproducer:

  ```java
  // The server answers 'E' to GSSENCRequest and accepts the reconnect
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port
      + "/d?user=u&sslmode=disable&gssEncMode=prefer&tcpKeepAlive=true"
      + "&tcpKeepAliveCount=5&tcpKeepAliveIdle=33&tcpKeepAliveInterval=7");
  // options of the socket that sends the startup packet
  // current:  keepAlive=false count=9 idle=7200 interval=75
  // expected: keepAlive=true  count=5 idle=33   interval=7
  ```

- Proposed solution: The change proposed in F20 covers this reconnect, which needs the flag `tcpKeepAlive` applied as well as the three options. If F20 is deferred, this finding is deferred with it.
- Retest: With `gssEncMode=prefer` and a server that answers `E` to the GSS request, the socket that sends the startup packet has the configured keep-alive flag, count, idle time, and interval. The same holds with `sslmode=prefer` when the second connection then gets `E` for its SSL request.

### F20 major: Whether a socket supports a `TCP_KEEP*` option is decided without looking at the socket in `getValue`, `isSupported`, and the CI matrix, which check only whether the JDK has the constant, or only the Java version (correctness)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` · Confidence: high

- Problem: The JDK defines the constants on every operating system, but a socket can still reject the options: on an operating system for which that JDK does not implement them, or with a custom `socketFactory`. There, `getValue` throws where its callers expect `null`, so a reconnect fails even with no `tcpKeepAlive*` property set (F1), and `isSupported` answers `true` (F5).
- Evidence:
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:122` and `:147` test only `socketOption` for `null`; `.github/workflows/matrix.mjs:535` tests only `v.java_version >= 11`.
  - fact: Run with Temurin 11.0.33 and 17.0.21 on Linux with `-Dos.name=AIX`, on an ordinary socket: `isTcpKeepCountSupported()` is `true`, while `getTcpKeepCount` and `setTcpKeepCount` throw `UnsupportedOperationException`. A socket with a custom `SocketImpl` gives the same contradiction on JDK 11, 17, 21, 25, and 27 without changing `os.name`.
  - fact: Run with the same two JDKs and `-Dos.name=AIX`, no `tcpKeepAlive*` property, and a server that answers `E` to SSLRequest: the head fails with `UnsupportedOperationException` from `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159`. The merge base 29bbe026 reconnects and sends the startup packet on both.
  - fact: `jdk.net.ExtendedSocketOptions.PlatformSocketOptions.create()` has implementations for Linux, macOS, and Windows only in Temurin 17.0.21, and for Solaris, Linux, and macOS only in 11.0.33.
  - fact: Reading the option is no reliable support check either. On a closed socket, JDK 11, 17, 21, and 25 throw `SocketException`, which says nothing about support. A wrapper that forwards only its streams accepts and returns the value 5, while the connected socket behind it keeps 9.
  - fact: The driver part of the proposed solution was tried as one change, together with the errors of F4 and one accessor method per operation as in F17. With no property set, the driver reconnected on JDK 11 and 17 with `-Dos.name=AIX`, on JDK 11 with `-Dos.name="Windows Server 2022"`, with a socket that rejects the options on JDK 11, 17, 21, and 25, and with `net.ipv4.tcp_keepalive_time=40000`. With the properties set on Linux, the configured values reached the socket after `E` to the GSS request, to SSLRequest, and to both. The reconnect after a failed GSS authentication, `ConnectionTest`, and the matrix were not run.
  - inference: Neither real AIX nor real Windows was run; the results there follow from the JDK sources and the runs with `os.name` set.
- Reproducer:

  ```java
  // JDK 11 or 17 on Linux with -Dos.name=AIX
  Socket socket = new Socket("localhost", port);
  ExtendedSocketOptionAccessorImpl accessor = ExtendedSocketOptionAccessorImpl.INSTANCE;
  accessor.isTcpKeepCountSupported(); // current: true; expected: false, or no such method
  accessor.getTcpKeepCount(socket);   // current: UnsupportedOperationException; expected: null, or no such method
  accessor.setTcpKeepCount(socket, 5); // UnsupportedOperationException, as expected
  ```

- Proposed solution: In the driver, let `SocketOptionReference.setValue` be the only place that decides, by applying the option to the given socket: it already fails for every socket that rejects it. The other places then need no answer:
  
  - Apply the keep-alive properties the user configured to every socket the connection attempt opens, in one method that `tryConnect` and the three reconnects in `enableGSSEncrypted` and `enableSSL` call. Stop copying the three options in `PGStream(PGStream, int)`. A connection without the properties then never touches the options. The assertions of `pGStreamSettings` that expect the copy move to a test of the reconnect.
  - Remove `isTcpKeep*Supported`; the tests decide from the JVM and the operating system, as F3 proposes. If the tests keep the getters, `getValue` returns `null` where the socket throws `UnsupportedOperationException`, as it does where the JDK lacks the constant.
  - In the matrix, pass the three tuning flags only to jobs whose JDK implements the options on that operating system, which excludes Java 11 on Windows.
  
  Changing only `getValue`, by catching the exception or checking `supportedOptions()`, is not enough: the reconnect would still write back system defaults that can be refused, and `supportedOptions()` can be wrong on JDK 11 (see F1). An extra check for one JDK and operating system in the driver would still miss the others, and custom sockets.
  
  The places:
  
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:90` (constant lookup): right
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121` (`getValue`): wrong
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128` (`setValue`): right
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146` (`isSupported`): wrong
  - `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:23` (`is…Supported`; also 38, 53): right
  - `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:28` (setters; also 43, 58): right
  - `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:33` (getters; also 48, 63): right
  - `.github/workflows/matrix.mjs:535`: wrong
- Retest: With no `tcpKeepAlive*` property set and a server that answers `E` to SSLRequest, the driver reconnects and sends the startup packet on JDK 11 and on JDK 17 with `-Dos.name=AIX`, and with a custom `SocketImpl` that lacks the options. In those environments, setting one of the properties still fails the connection, and no remaining method reports the option as supported. With the properties set on Linux, every socket that sends a startup packet has the configured values. The matrix passes none of the three tuning flags to Java 11 on Windows.

### F5 minor: `isTcpKeepCountSupported()` and its two siblings return `true` for sockets that reject the option, and the CI matrix sets the options for Java 11 on Windows, where that JDK does not implement them (correctness)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146-148` · Confidence: medium

- Problem: The methods report that the JDK has the constant, not that the option works. `ConnectionTest` uses them to skip unsupported options, so it would set them there and fail. With `keep_alive=yes`, the matrix also passes the properties to every test connection of a Java 11 job on Windows.
- Evidence:
  - fact: Run on Temurin 11.0.33 with `-Dos.name="Windows Server 2022"`: `isTcpKeepCountSupported()` is `true`, and a connection with `tcpKeepAliveCount=127` fails with `UnsupportedOperationException: unsupported option`.
  - fact: Run on Temurin 11.0.33 and 17.0.21 with `-Dos.name=AIX`, and on JDK 11, 17, 21, 25, and 27 with a socket whose custom `SocketImpl` lacks the options: `isTcpKeepCountSupported()` is `true`, while `getTcpKeepCount` and `setTcpKeepCount` throw `UnsupportedOperationException`.
  - fact: `.github/workflows/matrix.mjs:535` guards the flags only with `v.keep_alive === 'yes' && v.java_version >= 11`. No constraint excludes `windows-latest` with Java 11.
  - fact: The source of `jdk.net.ExtendedSocketOptions` in Temurin 17.0.21, 21.0.13, and 25.0.5 has a Windows implementation; the one in 11.0.33 has none.
  - inference: The CI job was not run, and `matrix.mjs` was read, not run; that the job would fail follows from the runs and the source above. The matrix has no AIX jobs.
- Reproducer:

  ```java
  // JDK 11 on Linux with -Dos.name="Windows Server 2022", or JDK 11 or 17 with -Dos.name=AIX
  ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeepCountSupported();
  // current:  true, although setTcpKeepCount throws UnsupportedOperationException
  // expected: false, or no such method
  ```

- Proposed solution: The change proposed in F20 removes these methods and limits the matrix flags. If F20 is deferred, this finding is deferred with it.
- Retest: The matrix passes none of the three tuning properties to Java 11 on Windows. On JDK 11 with `-Dos.name="Windows Server 2022"`, on JDK 17 with `-Dos.name=AIX`, and for a socket whose `SocketImpl` lacks the options, no test expects the options to work, and any remaining support check answers `false` for all three. On Linux with an ordinary socket, the tests still assert the values.

## Findings without a class

### F3 major: The keep-alive assertions in `socketSettings` and `pGStreamSettings` are skipped when the option lookup fails, so the tests pass with the feature broken (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598-607` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`, `if (ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeepCountSupported()) {`, guards the assertion. The other assertions (602, 605, 563, 566, 569) and the lines that set the values (547-555, 580-588) have the same guard.
  - fact: `isSupported()` returns `socketOption != null`, and `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:99-100` turns `ClassNotFoundException`, `NoSuchFieldException`, and `IllegalAccessException` into a null option.
  - fact: The guards and assertions of `pGStreamSettings`, copied into a small program that opens `PGStream` on a local `ServerSocket` (JDK 25, Linux), passed with 3 keep-alive assertions executed at the head, and with 0 executed after the class name was changed to `jdk.net.ExtendedSocketOptionsX`. `ConnectionTest` itself was not run, because it needs a PostgreSQL server.
- Reproducer:

  ```java
  // Break the lookup in the Java 11 ExtendedSocketOptionAccessorImpl
  private static final String EXTENDED_SOCKET_OPTIONS_CLASS_NAME = "jdk.net.ExtendedSocketOptionsX";

  // ConnectionTest.socketSettings and pGStreamSettings on JDK 11+, Linux
  // current:  both pass, no keep-alive value is asserted
  // expected: both fail
  ```

- Proposed solution: The test should decide from the JVM's version and operating system whether the options must work, not from the code under test. Where they must, set the properties and assert the values unconditionally; elsewhere, skip with a visible assumption.
- Retest: On JDK 11 or later on Linux, every test that asserts a keep-alive value fails when the lookup of `jdk.net.ExtendedSocketOptions` fails, and also when only one of the three field names, such as `TCP_KEEPIDLE`, is wrong.

### F4 minor: A `tcpKeepAlive*` value that cannot be applied fails the connection with a message that names neither the property nor the value (telemetry, correctness, reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: An out-of-range value looks like a network failure, and an unsupported option asks the user to report a driver bug, although the documentation presents a missing option as an expected condition.
- Evidence:
  - fact: Run on Linux with JDK 25: `tcpKeepAliveCount=0`, `tcpKeepAliveCount=128`, `tcpKeepAliveIdle=86400`, and `tcpKeepAliveInterval=0` each give SQLState 08001, `The connection attempt failed.`, cause `SocketException: Invalid argument`.
  - fact: Run with the Java 8 implementation and `tcpKeepAliveIdle=30`: SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, cause `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`. A runtime without the `jdk.net` module gives the same message.
  - fact: A value that is not an integer does name the property: `tcpKeepAliveIdle parameter value must be an integer but was: abc` (SQLState 22023).
- Reproducer:

  ```java
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port + "/d?user=u&tcpKeepAliveCount=128");
  // current:  "The connection attempt failed.", cause SocketException: Invalid argument
  // expected: a message that names tcpKeepAliveCount and 128
  ```

- Proposed solution: Where the driver applies each option, turn `UnsupportedOperationException` and `SocketException` into a `PSQLException` with `PSQLState.INVALID_PARAMETER_VALUE` that keeps the cause. For `tcpKeepAliveCount=128` on Linux the user would see:
  
  `Could not set the connection property tcpKeepAliveCount to 128. Remove the property, or use a value that this Java runtime and operating system support. Cause: Invalid argument`
  
  For `tcpKeepAliveIdle=30` on Java 8:
  
  `Could not set the connection property tcpKeepAliveIdle to 30. Remove the property, or use a value that this Java runtime and operating system support. Cause: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`
- Retest: On Linux, `tcpKeepAliveCount=128` and `tcpKeepAliveInterval=0` each fail with a top-level message that names the property and the value. So does `tcpKeepAliveIdle=30` on Java 8 and on a socket that does not support the option.

### F6 minor: `getTcpKeepAliveCount()`, `getTcpKeepAliveIdle()`, and `getTcpKeepAliveInterval()` return `null` for an invalid value, as if the property were unset (least-surprise, comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:913-919` · Confidence: high

- Problem: The connection attempt then fails because of a property that the getter reported as unset.
- Evidence:
  - fact: Run: after `setProperty(PGProperty.TCP_KEEP_ALIVE_IDLE, "30s")`, `getTcpKeepAliveIdle()` returns `null`. After `setProperty(PGProperty.SEND_BUFFER_SIZE, "30s")`, `getSendBufferSize()` throws `NumberFormatException: For input string: "30s"`.
  - fact: The three new getters hold the only `catch (PSQLException e)` blocks in the class (lines 916, 937, and 958).
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setProperty(PGProperty.TCP_KEEP_ALIVE_IDLE, "30s");
  ds.getTcpKeepAliveIdle();
  // current:  null
  // expected: an exception, as getSendBufferSize() throws
  ```

- Proposed solution: Throw an unchecked exception for a value that is not an integer, as the getters based on `getIntNoCheck` do, and keep `null` for an unset property.
- Retest: For the value `30s`, each of the three getters throws, and each returns `null` when its property is unset.

### F9 minor: No test covers a socket or JDK without the `TCP_KEEP*` options, neither when a property is set nor when the stream is recreated with none set (tests)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` · Confidence: high

- Problem: The documentation presents these environments as expected, but no test says what the driver does there. The case with no property set is the regression that F1 reports.
- Evidence:
  - fact: `ConnectionTest` sets each property only where the accessor reports support (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:580-588`), so no test sets one where it is unsupported.
  - fact: No test source mentions `seems to be unsupported by the current JDK` or the messages of the Java 8 implementation, and none uses a socket that rejects the options.
- Reproducer:

  ```java
  // UnsupportedKeepAliveSocket: getOption and setOption throw
  // UnsupportedOperationException for the TCP_KEEP* options
  PGStream stream = new PGStream(factoryOfUnsupportedKeepAliveSockets, hostSpec, 1000, 8192);
  new PGStream(stream, 1000);
  // current:  UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported
  // expected: the stream is recreated
  ```

- Proposed solution: Both cases can run without a PostgreSQL server, with a `SocketFactory` whose sockets reject the options and a local `ServerSocket`. The test for a property that is set asserts the error that F4 settles.
- Retest: One test reconnects on a socket that rejects the `TCP_KEEP*` options with no property set, and succeeds; it fails at the reviewed head. Another sets one of the properties on such a socket and asserts the specified failure.

### F10 minor: No test covers the lookup of `jdk.net.ExtendedSocketOptions` from a driver class loader that cannot see `jdk.net`, which commit 1d9b3a8f fixes for OSGi (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: Passing the driver's own class loader again would break the three properties in OSGi containers, and no test written for this change would fail. Only a CI job that happens to combine `keep_alive=yes` with Java 11 or later could reveal it, and the matrix does not require such a job.
- Evidence:
  - fact: Commit 1d9b3a8f replaces `ExtendedSocketOptionAccessorImpl.class.getClassLoader()` with `ClassLoader.getPlatformClassLoader()` and changes no test.
  - fact: Run with the class loader of the reproducer: `isTcpKeepCountSupported()` is `false` with the accessor of dd8af967 and `true` at the head.
  - fact: No source under `pgjdbc-osgi-test/src/test` mentions `tcpKeepAlive`, and the `require` list of `.github/workflows/matrix.mjs` has no entry for `keep_alive`.
  - inference: An OSGi test run with `-DtcpKeepAliveCount=9` would have failed before the fix. The OSGi tests were not run.
- Reproducer:

  ```java
  ClassLoader parent = new ClassLoader(ClassLoader.getPlatformClassLoader()) {
    @Override
    protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
      if (name.startsWith("jdk.net.")) {
        throw new ClassNotFoundException(name);
      }
      return super.loadClass(name, resolve);
    }
  };
  // driverUrls: the Java 11 classes, then the main classes
  ClassLoader driver = new URLClassLoader(driverUrls, parent);
  // ExtendedSocketOptionAccessorImpl loaded through `driver` finds TCP_KEEPCOUNT:
  //   dd8af967: no
  //   1d9b3a8f: yes (expected)
  ```

- Proposed solution: A test that loads the accessor through such a class loader needs no server. Setting the three properties in `DataSourceFactoryTest` would cover the real container as well.
- Retest: A test that always runs on JDK 11 or later loads the accessor through a class loader that cannot see `jdk.net` and shows that all three options can be used. It fails with the accessor of dd8af967.

### F11 minor: No test checks that the new `BaseDataSource` keep-alive setters store a value or that the getters return it (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-919` · Confidence: high

- Problem: A setter that does nothing, or one that writes the property of another option, passes the suite. The three accessor pairs are near copies of each other, so a mix-up is a plausible mistake.
- Evidence:
  - fact: Mutation run without a PostgreSQL server: removing the `setInteger` call survived at `BaseDataSource.java:906`, `:927`, and `:948`, and changing the getter's result survived at `:915`, `:936`, and `:957`.
  - fact: The only passing test that reaches them, `PGPropertyTest.dataSourceProperties`, writes back the default it has just read, which is `null`.
  - fact: No test source calls `setTcpKeepAliveCount`, `setTcpKeepAliveIdle`, or `setTcpKeepAliveInterval`; `ConnectionTest` sets the options through `PGProperty`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setTcpKeepAliveCount(5);
  ds.setTcpKeepAliveIdle(30);
  ds.setTcpKeepAliveInterval(10);
  assertAll(
      () -> assertEquals(5, ds.getTcpKeepAliveCount(), "tcpKeepAliveCount"),
      () -> assertEquals(30, ds.getTcpKeepAliveIdle(), "tcpKeepAliveIdle"),
      () -> assertEquals(10, ds.getTcpKeepAliveInterval(), "tcpKeepAliveInterval"));
  ```

- Proposed solution: Also assert that setting `null` afterwards removes the value.
- Retest: A test that needs no server fails when any one of the three setters does nothing, and when `setTcpKeepAliveIdle` writes `tcpKeepAliveInterval`.

### F12 minor: `ExtendedSocketOptionAccessor` does not document when its getters return `null`, when its setters throw, or what `is…Supported()` checks (comments)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:13-19` · Confidence: high

- Problem: The two implementations have to agree on a contract that is written nowhere. `isTcpKeepCountSupported()` reads as "this socket accepts the option", but means only that the JDK has the constant.
- Evidence:
  - fact: The interface comment says only `Internal class, it is not a part of public API.` and `Needed until java 11 becomes the baseline.`; none of the nine methods has a comment.
  - fact: In the Java 11 implementation, a getter returns `null` when the JDK lacks the constant (`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:122`), but throws `UnsupportedOperationException` when the socket lacks the option.
- Proposed solution: State on the interface what it is for (access to the `TCP_KEEP*` options, which Java 8 does not have) and the contract of the methods that remain after F20: what a getter returns and what a setter throws where the JDK, or only the socket, lacks the option.
- Retest: The interface's Javadoc states, for each kind of method it still declares, the result where the JDK lacks the option and where only the socket does, and both implementations match it.

### F13 minor: Nothing in the code explains why the option is looked up by reflection, or why the platform class loader is passed where the driver's own loader is expected (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:91-98` · Confidence: high

- Problem: The file is compiled only for Java 11, where `ExtendedSocketOptions.TCP_KEEPCOUNT` looks directly usable. A maintainer who "corrects" the loader to the class's own, as `ConnectionFactoryImpl.createSSPI` passes it, brings back the OSGi failure.
- Evidence:
  - fact: `ClassUtils.forName` documents the parameter as `driverClassLoader the driver's own classloader`; the call passes `ClassLoader.getPlatformClassLoader()`.
  - fact: Commit 1d9b3a8f, `Fix OSGI related class loader issue`, introduced that argument, and 577c8ec0, `Fix forbiddenApisJava11 error`, removed a direct reference to the class. Neither reason is in the code.
- Proposed solution: Give both reasons in a comment at the call: the build's forbidden-API check rejects a direct reference to `jdk.net`, and in OSGi the driver's bundle class loader does not see `jdk.net`, while the platform class loader does.
- Retest: A comment at the lookup says why it is reflective and why the platform class loader is used.

### F14 minor: The Javadoc of the new `BaseDataSource` accessors does not say what `null` means (comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-913` · Confidence: high

- Problem: `null` is the default, so it is the value most callers of the getters see.
- Evidence:
  - fact: The only description of `getTcpKeepAliveCount` is `@return the maximum number of keep-alive probes to be sent`. The getters for idle and interval have the same gap.
  - fact: `setTcpKeepAliveCount(null)` removes the property through `PGProperty.setInteger`; the `@param` of the three setters does not say so.
- Proposed solution: In all three pairs, say that `null` means the property is unset and the operating system's setting applies, and that passing `null` to the setter removes the property.
- Retest: The Javadoc of the count, idle, and interval setters and getters says what `null` means.

### F17 nit: `ExtendedSocketOptionAccessor` repeats each operation for each of the three options, and the copies differ only in the option name (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:39-57` · Confidence: high

- Problem: The interface and both implementations each declare nine methods, so a further option adds nine more declarations.
- Evidence:
  - fact: Every method in `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:39-82` forwards to `getIntegerSocketOption(<name>)`, where only the name changes. In `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:22-65` only the option name in the message changes.
  - fact: The `isTcpKeep*Supported` methods have no caller in `src/main`; only `ConnectionTest` calls them.
- Proposed solution: Declare one method per operation that takes the option name, such as `setOption(Socket, String, int)`, for the operations that remain after F20.
- Retest: The interface and its two implementations contain no group of methods that differs only in the option name.

### F18 nit: The first wrong keep-alive option hides the others, and the failure does not name the option; group the assertions with `assertAll` and give each a message (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598-607` · Confidence: high

- Evidence:
  - fact: `socketSettings` (lines 598-607) and the additions to `pGStreamSettings` (lines 563-571) chain plain `assertEquals` calls without a message, so the first failure stops the test and prints only the values, such as `expected: <80> but was: <9>`.
  - fact: Other tests of the module use `assertAll`, such as `ObjectFactoryTest`.
- Retest: With two of the options wrong, one run of the test reports both failures and names each option.

### F19 nit: `socketSettings` does not name the behavior it checks; a name such as `keepAlivePropertiesAreAppliedToTheSocket` would (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:577` · Confidence: high

- Evidence:
  - fact: The test sets only the four `tcpKeepAlive*` properties and asserts only those on the socket (lines 578-607).
- Suggestion:

  ```java
    void keepAlivePropertiesAreAppliedToTheSocket() throws Exception {
  ```

- Retest: The name of the test states that the keep-alive properties reach the socket.

## Class C2: Documentation of the three keep-alive properties

Root cause: The entries restate the JDK's description of the socket options and leave out how the driver applies them: together with `tcpKeepAlive`, with the operating system's defaults and limits, and with a failed connection where that is impossible.

### F7 minor: The documentation of the three new properties does not say that they have no effect unless `tcpKeepAlive=true` (naive-reader, formats)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: `tcpKeepAlive` defaults to `false`. A user who sets only `tcpKeepAliveIdle=30` gets no probes and no warning, and finds out when a dead connection is not detected.
- Evidence:
  - fact: The entries in `docs/content/documentation/use.md:328-335`, `README.md:131-133`, and `pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938` do not mention `tcpKeepAlive`.
  - fact: Run with `tcpKeepAliveIdle=30` alone: the connected socket has `TCP_KEEPIDLE=30` and `keepAlive=false`, and the driver reports nothing.
  - fact: The JDK's Javadoc states the condition: `When the SO_KEEPALIVE option is enabled, TCP probes a connection that has been idle for some amount of time` (`jdk.net.ExtendedSocketOptions`, JDK 25).
- Proposed solution: State the condition in each of the three entries in `use.md`, `README.md`, and `PGProperty`.
- Retest: The entries for the three properties in `use.md`, `README.md`, and `PGProperty` each name `tcpKeepAlive=true` as a condition, or setting one of them alone enables keep-alive or logs a warning.

### F8 minor: The documentation of the three new properties does not say that an unsupported property or an out-of-range value makes every connection attempt fail, or what applies when the property is unset (naive-reader, docs-pages, reliability)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: "Only supported from JDK 11 onwards" can be read as "ignored elsewhere", so a URL shared with a Java 8 application stops that application from connecting. So does `tcpKeepAliveIdle=86400` (one day), or a `0` meant as "use the default", on Linux.
- Evidence:
  - fact: Run with the Java 8 implementation, `tcpKeepAliveIdle=30` fails the connection. Run on Linux with JDK 25, `tcpKeepAliveIdle=86400` and `tcpKeepAliveCount=0` do too.
  - fact: On Linux with JDK 25, `Socket.setOption` accepts 1 to 127 for `TCP_KEEPCOUNT` and 1 to 32767 for `TCP_KEEPIDLE` and `TCP_KEEPINTERVAL`; the next value on either side is rejected.
  - fact: `docs/content/documentation/use.md` and `README.md` give `null` as the default with no meaning. Only `pgjdbc/src/main/java/org/postgresql/PGProperty.java:917, 925, 933` says that the default is system dependent.
  - fact: The stated condition, that `jdk.net.ExtendedSocketOptions` is available, is not sufficient: in the source of Temurin 11.0.33 the class exists on every operating system, but implements the options only for Solaris, Linux, and macOS.
- Proposed solution: Say in `use.md`, `README.md`, and `PGProperty` that the connection attempt fails where the Java runtime, the operating system, or the socket does not support the option, and that the value must be positive, with an upper limit set by the operating system (on Linux, 127 for the count and 32767 seconds for the other two). In `use.md` and `README.md`, also say that an unset property leaves the operating system's setting in place.
- Retest: `use.md`, `README.md`, and `PGProperty` say what the driver does when a property is unsupported or its value is out of range, and that matches the code. `use.md` and `README.md` say what applies when the property is unset.

### F16 nit: The default probe count is given as "typically 8", but Linux uses 9 (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-922` · Confidence: high

- Evidence:
  - fact: On Linux, `cat /proc/sys/net/ipv4/tcp_keepalive_probes` prints `9`, and a new `Socket` returns `9` for `TCP_KEEPCOUNT`.
  - fact: The Javadoc of `jdk.net.ExtendedSocketOptions.TCP_KEEPCOUNT` also says `typically 8`.
- Proposed solution: Give the count for the system it applies to (`9 on Linux`), or say only that it depends on the operating system, in both the Javadoc and the description string.
- Retest: The Javadoc and the description of `TCP_KEEP_ALIVE_COUNT` do not give 8 as the default for Linux.

## Held until the code is settled

### F15 minor: The branch carries fixup commits and merges, and no commit subject has the `<type>: <subject>` form that CONTRIBUTING.md requires; squash them into one `feat:` commit with a body (change-description)

no line · Confidence: high

- Problem: If the commits land as they are, two commits called `Fix styleCheck issues`, an undo of README formatting, and a property rename become separate history, and none explains why the feature is needed.
- Evidence:
  - fact: `CONTRIBUTING.md`, Commit Message Format: `<type>: <subject>`, and for the body: `The body should include the motivation for the change and contrast this with previous behavior.`
  - fact: The branch has 12 non-merge commits and 5 merges from the main branch. `d63aaf93` and `a09bb956` are both `Fix styleCheck issues`, `fc2f7970` is `Undo README.md formatting`, and `25a8c1bc` renames properties that `67030880` added. No non-merge commit has a body.
  - inference: Of the last 40 first-parent commits on the base, none is a merge commit and most have no `(#n)` suffix, so branch commits probably reach the main branch.
- Proposed solution: A separate commit for the CI axis is fine too. The body of the feature commit says why the operating system's defaults are not enough, that JDK 11 is required, and which issue it closes.
- Retest: Every commit that will land has a `<type>: <subject>` header, the feature commit has a body that states the motivation, and no commit only corrects an earlier commit of the branch.

## Needed to complete the review

- Do the keep-alive tests in ConnectionTest and the OSGi tests pass with keep_alive=yes on every CI platform? No PostgreSQL server was available, so none of them ran here; a failure would be a further defect of the change.
