# Review ledger: Allow setting of KeepAlive options in JDBC driver

/var/tmp/eval-247/tmp/tmp.4QDwr3iZes/repo · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (2 major, 14 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 18 of 461 lines (4%, header and imports of ExtendedSocketOptionAccessor.java), scanned only: 0, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), formats (group-2, profile medium; the names-only pass was not blind: the reviewer had already seen the diff), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage 17/49 lines, 3 of 35 mutants killed, on the tests that run without a PostgreSQL server; the java11 source set was not mutated; measure/README.md), family-sweep (reconnect-socket-settings swept, root-cause finding F1); skipped: result-fidelity (the change computes no value users read as a result), helm-charts (no Helm chart changed), agent-instructions (no agent instructions or decision records changed); failed: none
Not checked: The names of the three new properties were not judged by a reader who had not seen the change, because the reviewer of the option names had already read the diff

## Class C1: Socket options on a reconnected stream

Root cause: A reconnected stream gets its socket options from the old socket, or not at all, instead of from the connection properties; F1 carries the fix for every reconnect.

### F1 major: The SSL and GSS fallback reconnect now fails for connections that set none of the new keep-alive properties (compatibility, correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-164` · Confidence: high

- Problem: The copy constructor reads the three options from every old socket and writes them to the new one, whether or not the user configured them. With the default `sslmode=prefer`, a server that answers the SSL request with `E` used to get a plaintext reconnect. On JDK 11 and later that reconnect now fails where:

- the socket does not support the options, such as one from a custom `socketFactory`, or any socket on JDK 11 for Windows;
- the Linux host has `net.ipv4.tcp_keepalive_time` or `net.ipv4.tcp_keepalive_intvl` above 32767, or `net.ipv4.tcp_keepalive_probes` above 127, so the value that was read is rejected on write;
- a security manager does not grant `jdk.net.NetworkPermission`.

The runtime exceptions of the first and third cases also skip the remaining hosts of a multi-host URL. In the second case the new socket also stays open after `getConnection` has failed.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161 calls the three getters unconditionally; line 164 catches only `SocketException`. Lines 182-190 write the values to the new socket outside any `try`.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:712 (SSL answered with `E`) and :651 (GSS authentication failed under `gssEncMode=prefer`) use this constructor.
  - fact: Run with no keep-alive property against a local server that answers SSLRequest with `E`, using a socket whose `SocketImpl` inherits the default `getOption`: JDK 11, 17, and 25 all fail with `PSQLException: Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `UnsupportedOperationException` at PGStream.java:159.
  - fact: The same server and a plain socket on JDK 17 with `net.ipv4.tcp_keepalive_time=86400`: `SocketException: Invalid argument`. With the accessor from `src/main/java`, which returns `null` so that nothing is copied, the driver reconnects and sends the startup packet.
  - fact: The same run with `net.ipv4.tcp_keepalive_time=32768`, `net.ipv4.tcp_keepalive_probes=128` or `200`, or `net.ipv4.tcp_keepalive_intvl=40000` fails with the same `SocketException`; with `tcp_keepalive_time=32767` or `tcp_keepalive_probes=127` it connects. In each failing run the second socket is still open and connected afterwards: PGStream.java:174 opens it, and nothing closes it when a write at lines 182-190 throws. At the merge base every one of these runs reconnects and sends the startup packet.
  - fact: Lines 159-161 stand before the read of `tcpNoDelay` at line 162 in the same `try`. With a custom socket whose `getOption` throws `SocketException` and `tcpNoDelay=false`, the reconnected socket has `tcpNoDelay=true` at the head and `false` at the merge base. No JDK socket that throws it here is known.
  - fact: Only pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:233-281 sets the options from the connection properties. The reconnects at :651 and :712 copy them from the old socket, and the one at :619 sets none.
  - fact: JDK 11 with `-Dos.name="Windows 10"`: `UnsupportedOperationException: unsupported option`, and no second connection. `jdk.net.ExtendedSocketOptions.PlatformSocketOptions.create()` in JDK 11 has implementations only for SunOS, Linux, and Mac.
  - fact: JDK 11 with a security policy that lacks `NetworkPermission`: `access denied ("jdk.net.NetworkPermission" "getOption.TCP_KEEPCOUNT")` at PGStream.java:159.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:432-467 moves on to the next host only after an `IOException` or an `SQLException`.
  - inference: JDK 11 on real Windows fails like the simulated run; no Windows machine was available.
  - fact: Prototype of the solution below, run on JDK 11, 17, and 25: after each of these reconnects the socket has the configured values, and on JDK 17 the runs with the three kernel settings connect. Without the two close steps, the old socket stays open after `E` to the SSL request, and so does the first socket when `tcpKeepAliveCount=0` is rejected.
- Reproducer:

  ```java
  // socketFactory returns sockets like this one, as on JDK 11 on Windows
  class PlainSocket extends Socket {
    @Override public <T> T getOption(SocketOption<T> name) {
      throw new UnsupportedOperationException("unsupported option");
    }
  }
  // Default sslmode=prefer, no keep-alive property; the server answers SSLRequest with 'E'
  // current:  PSQLException "Something unusual has occurred ...",
  //           caused by UnsupportedOperationException
  // expected: the driver reconnects without SSL and sends the startup packet
  //
  // Same result with a plain socket on Linux after `sysctl -w net.ipv4.tcp_keepalive_time=86400`:
  // current:  "The connection attempt failed.", caused by SocketException: Invalid argument
  ```

- Proposed solution: Decide which options a socket gets from the connection properties, not from what the old socket reports. Make one method in `ConnectionFactoryImpl` open the stream and apply every socket option from `info`, and use it wherever the server connection is opened:
  
  - `ConnectionFactoryImpl.java:222`, the first connection, which host failover and the second attempts of `sslmode=prefer` and `sslmode=allow` go through as well. It is right today.
  - `ConnectionFactoryImpl.java:619`, after `E` to the GSS request. It applies no option today.
  - `ConnectionFactoryImpl.java:651`, after a failed GSS authentication, and `ConnectionFactoryImpl.java:712`, after `E` to the SSL request. They go through the copy constructor today.
  
  An option without a configured value, such as `tcpKeepAliveCount` by default, is neither read nor written. Two sockets need closing:
  
  - the old one, before the reconnects at :651 and :712, because the copy constructor closes it today;
  - the new one, when applying an option fails, because `tryConnect` does not hold the stream yet.
  
  The driver then no longer calls the copy constructor, and `ConnectionTest.pGStreamSettings`, which asserts that it copies the options, has to change with it. The answers that keep the TCP socket (`N`, an accepted GSS request, and the SSL conversion) need no call.
  
  Catching `UnsupportedOperationException` around the reads, or checking `supportedOptions()`, is not enough: the write of a system default that the kernel rejects per socket would still fail.
- Retest: With no tcpKeepAlive* property set and a server that answers SSLRequest with `E`, the driver sends the startup packet on a second connection (a) over a socket whose `getOption` throws `UnsupportedOperationException` for the three options, (b) over a plain Linux socket with `net.ipv4.tcp_keepalive_time=86400`, and (c) the same with `net.ipv4.tcp_keepalive_probes=200`. With `tcpKeepAlive=true`, the three properties, `tcpNoDelay=false`, `receiveBufferSize`, and `sendBufferSize` set on a socket that supports them, the plaintext socket that sends the startup packet has the configured values after `E` to the SSL request, `E` to the GSS request, `E` to both, and a GSS authentication that fails under `gssEncMode=prefer`. No replaced socket stays open after a reconnect, and none at all after a failed attempt, such as one with `tcpKeepAliveCount=0`.

### F2 major: The reconnect after the server answers the GSS encryption request with `E` drops every configured socket option except `socketTimeout`, the three new keep-alive options included (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` and a server that does not know the request, such as PostgreSQL 11 or earlier, `tcpKeepAlive`, `tcpKeepAliveCount`, `tcpKeepAliveIdle`, `tcpKeepAliveInterval`, `tcpNoDelay`, `receiveBufferSize`, and `sendBufferSize` have no effect. The connection runs with keep-alive off and the default values, and nothing reports it.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:619 creates the stream with `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`, which copies no socket option. The reconnects at lines 651 and 712 use `new PGStream(pgStream, connectTimeout)`, which this change extends with the three options. `tryConnect` reapplies only the network timeout.
  - fact: Run on JDK 11, 17, 21, and 25 with the URL below: the socket that sends the startup packet has `keepAlive=false`, `TCP_KEEPIDLE=7200`. With `tcpNoDelay=false&receiveBufferSize=20000&sendBufferSize=30000` as well, it has `tcpNoDelay=true` and the default buffer sizes, here 65536 and 1313280.
  - fact: At the merge base this branch has the same code, and the same run loses `tcpKeepAlive`, `tcpNoDelay`, and both buffer sizes there too. The change adds three properties that are lost as well.
- Reproducer:

  ```java
  // The server answers GSSENCRequest with 'E', then accepts a second connection
  String url = "jdbc:postgresql://127.0.0.1:" + port
      + "/d?gssEncMode=prefer&sslmode=disable&tcpKeepAlive=true&tcpKeepAliveIdle=33";
  // second socket, current:  SO_KEEPALIVE=false, TCP_KEEPIDLE=7200 (system default)
  // second socket, expected: SO_KEEPALIVE=true,  TCP_KEEPIDLE=33
  ```

- Proposed solution: The fix of F1, which applies the configured options to every stream, including this one, covers this. If F1 is deferred, this is deferred with it.
- Retest: With `gssEncMode=prefer`, `sslmode=disable`, and a server that answers the GSS request with `E`, the socket that carries the startup packet has the configured `tcpKeepAlive`, count, idle, and interval values, `tcpNoDelay=false`, and the configured buffer sizes. The same holds with `sslmode=prefer` when the SSL request that follows is also answered with `E`.

## Class C2: Outcome when a keep-alive option cannot be applied

Root cause: `tryConnect` does not decide what happens when an option is unsupported or its value is rejected, so generic handlers do.

### F3 minor: A keep-alive option that is unsupported or out of range fails the connection with a message that does not name the property, and for an unsupported one asks the user to report a driver bug (correctness, naive-reader, formats, telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: The user made a configuration mistake, but the text points at the driver, or at the server and the network.
- Evidence:
  - fact: Run with `tcpKeepAliveIdle=33` and the Java 8 accessor: `PSQLException: Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`. On JDK 17 without the `jdk.net` module the outer message is the same.
  - fact: Run on JDK 17 on Linux with `tcpKeepAliveCount` = 0 or 128, `tcpKeepAliveIdle` = -1 or 32768, and `tcpKeepAliveInterval=0`: `PSQLException: The connection attempt failed.`, caused by `SocketException: Invalid argument`.
  - fact: A value that is not an integer does name the property: `tcpKeepAliveCount parameter value must be an integer but was: ten`.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:432-467 does not catch `UnsupportedOperationException`; pgjdbc/src/main/java/org/postgresql/Driver.java:317-329 wraps it in the generic text.
- Reproducer:

  ```java
  // Java 8
  DriverManager.getConnection("jdbc:postgresql://localhost/test?tcpKeepAliveIdle=33", "u", "p");
  // current:  Something unusual has occurred to cause the driver to fail. Please report this exception.
  // expected: a message that names tcpKeepAliveIdle and says what it requires
  ```

- Proposed solution: Where the driver applies each option from the connection properties, turn an `UnsupportedOperationException` or an `IOException` into a `PSQLException` with `PSQLState.INVALID_PARAMETER_VALUE` that keeps the cause and names the property and the value. With several hosts the driver then tries the next host, as it does for a value that is not an integer. For `tcpKeepAliveIdle=33` on Java 8:
  
  `Cannot apply connection property tcpKeepAliveIdle=33: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards. Remove the property, or use a Java runtime and an operating system that support it.`
  
  For `tcpKeepAliveCount=0` on Linux:
  
  `Cannot apply connection property tcpKeepAliveCount=0: Invalid argument. Check that the value is in the range that the operating system accepts.`
- Retest: `tcpKeepAliveIdle=33` on Java 8, `tcpKeepAliveInterval=5` on a JDK without the `jdk.net` module, and `tcpKeepAliveCount=0` and `tcpKeepAliveIdle=-1` on Linux with JDK 11 or later each fail with an exception whose own message names the property and the value and does not ask the user to report a bug. For an unsupported option, ignoring it is accepted too where the documentation says so.

### F8 minor: No test sets a keep-alive property that cannot be applied: an unsupported option, as on Java 8, or a value the socket rejects, such as 0 (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:580-588` · Confidence: high

- Problem: The tests fix only the outcome of one valid value per option on a platform that supports it.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:580-588 sets each property only where the option is reported as supported, with the values 80, 900, and 1000. .github/workflows/matrix.mjs:535 adds the properties only for `v.java_version >= 11`.
- Reproducer:

  ```java
  // any listening socket on port
  Properties props = new Properties();
  props.setProperty("user", "test");
  props.setProperty("tcpKeepAliveCount", "0");
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + port + "/test", props);
  // current on Linux, JDK 11+: PSQLException 08001 "The connection attempt failed."
  // current on Java 8:         PSQLException 99999 "Something unusual has occurred ..."
  // expected: an outcome the change decides on, asserted by a test
  ```

- Proposed solution: Assert the outcome that the fix of F3 decides on, for an unsupported option and for a rejected value. A local listening socket is enough. If F3 is deferred, this is deferred with it.
- Retest: A test sets each of the three properties where the option is unsupported, and another connects with 0 and with -1 for each on Linux; both assert the resulting outcome, including that the message names the property where the connection fails.

## Class C3: Reflective lookup of the option constants

Root cause: The accessor finds the option constants by reflection and takes a successful lookup for support, instead of asking the socket.

### F4 minor: `isTcpKeepCountSupported()` and its siblings return true wherever the option constant exists, also where the socket rejects the option (correctness, architecture)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146-148` · Confidence: high

- Problem: JDK 11 on Windows declares the constants and rejects the options. `pGStreamSettings` and `socketSettings`, the only callers, use these methods to skip such platforms, so they fail there instead.
- Evidence:
  - fact: pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:147 returns `socketOption != null`, which says only that the constant was found in `jdk.net.ExtendedSocketOptions`.
  - fact: Run on JDK 11 with `-Dos.name="Windows 10"`: `isTcpKeepIdleSupported()` is `true`, `socket.supportedOptions()` does not contain the three options, and `getTcpKeepIdle(socket)` throws `UnsupportedOperationException: unsupported option`.
  - fact: On Linux with JDK 11, `socket.supportedOptions()` contains the three options; on JDK 17 started without the `jdk.net` module it does not.
  - inference: `ConnectionTest` calls the setters where these methods return true, so both tests throw on Windows with JDK 11. Not run: they need a server.
- Proposed solution: Decide support per socket: pass the socket, and take the option from `socket.supportedOptions()` by its `name()`. That also makes the reflective lookup, its class loader, and its cache unnecessary.
- Retest: For a socket whose `supportedOptions()` lacks `TCP_KEEPCOUNT`, the support check returns false. The same holds for `TCP_KEEPIDLE` and `TCP_KEEPINTERVAL`, and on JDK 11 with an `os.name` of Windows. On Linux with JDK 11 the check returns true for a plain socket.

### F14 minor: Nothing explains why `createIntegerSocketOption` looks the option up by reflection or passes the platform class loader as the driver class loader (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: The call looks like a mistake. A maintainer could replace the loader with the class's own, or the lookup with a direct reference to `ExtendedSocketOptions`, and bring back the OSGi failure that the last commit fixed.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/util/ClassUtils.java documents the parameter as `@param driverClassLoader the driver's own classloader`.
  - fact: Commit 1d9b3a8f, "Fix OSGI related class loader issue", introduced the platform class loader and has no body.
- Proposed solution: Add an inline comment at the call: `jdk.net` is an optional module, so the class is looked up by name; under OSGi the bundle's class loader may not see `jdk.net`, so the platform class loader is used. No comment is needed if the fix of F4 removes the lookup.
- Retest: A comment at the lookup states why it is reflective and why it uses the platform class loader, or the lookup is gone.

### F20 nit: `Its lookup failed with message <jdk.net.ExtendedSocketOptions>` drops the exception type, so the text does not say that the class was not found (telemetry)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:100` · Confidence: high

- Evidence:
  - fact: Rendered on JDK 17 started without the `jdk.net` module. `ClassNotFoundException.getMessage()` is only the class name.
- Proposed solution: The message then reads: `jdk.net.ExtendedSocketOptions#TCP_KEEPIDLE seems to be unsupported by the current JDK. Its lookup failed with message <java.lang.ClassNotFoundException: jdk.net.ExtendedSocketOptions>.` This is not needed if the fix of F4 removes the lookup.
- Suggestion:

  ```java
        return new SocketOptionReference<>(name, e.toString());
  ```

- Retest: Without the `jdk.net` module, the message says that the class was not found, or the lookup is gone and the message says that the socket does not support the option.

### F21 nit: The branch for a missing lookup message is never reached (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:129-142` · Confidence: medium

- Evidence:
  - fact: `socketOption` is null only when the reference is created at line 100, from the message of a caught `NoSuchFieldException`, `ClassNotFoundException`, or `IllegalAccessException`.
  - inference: The JDK creates each of these with a message, so `lookupFailureMessage` is not null there.
- Proposed solution: Keep only the message that includes the lookup failure. If the reference stores `e.toString()`, as F20 suggests, the field needs no null case for that constructor.
- Retest: For an option that was not found, `setValue` has one failure message.

## Class C4: What the option entries leave out

Root cause: The text of the three option entries, repeated in every copy, omits the preconditions, the failure, and the default that a user needs to choose a value.

### F10 minor: The documentation does not say that `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` do nothing unless `tcpKeepAlive=true` (naive-reader, formats)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: `tcpKeepAlive` defaults to `false`, so a user who sets only `tcpKeepAliveIdle=30` gets no probes and no warning.
- Evidence:
  - fact: Run on JDK 17 on Linux with only `tcpKeepAliveIdle=33`: the socket has `SO_KEEPALIVE=false` and `TCP_KEEPIDLE=33`.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250 sets `SO_KEEPALIVE` from `tcpKeepAlive` alone and applies the three options without reading it.
  - fact: JDK Javadoc of `ExtendedSocketOptions.TCP_KEEPIDLE`: "When the SO_KEEPALIVE option is enabled, TCP probes a connection that has been idle for some amount of time."
  - fact: README.md:131-133, the `PGProperty` descriptions, and the `BaseDataSource` Javadoc leave it out as well.
- Proposed solution: Add to each of the three entries in `use.md`, `README.md`, and `PGProperty`: "Takes effect only when `tcpKeepAlive` is `true`."
- Retest: Each of the three entries in `use.md`, `README.md`, and `PGProperty` states the dependency on `tcpKeepAlive`, or setting one of the options alone, such as `tcpKeepAliveInterval=5`, enables `SO_KEEPALIVE`.

### F11 minor: The option entries do not say that an unsupported option fails the connection, and they name the wrong condition for support (docs-pages, comments, naive-reader)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: "Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available" reads as if the option were ignored elsewhere, but a URL that works on JDK 17 stops connecting on Java 8. The class being available is not sufficient either: JDK 11 on Windows has it and rejects the options.
- Evidence:
  - fact: Run with the Java 8 accessor and `tcpKeepAliveIdle=33`: the connection fails.
  - fact: JDK 11 `jdk.net.ExtendedSocketOptions.PlatformSocketOptions.create()` has implementations only for SunOS, Linux, and Mac. With `-Dos.name="Windows 10"` the class loads and the options are rejected with `UnsupportedOperationException: unsupported option`.
  - fact: README.md:131-133, the `PGProperty` descriptions and Javadoc, and the `BaseDataSource` setters carry the same sentence.
- Proposed solution: In every copy, replace the sentence with: "Requires Java 11 or later with the `jdk.net` module, and an operating system on which the Java runtime supports this option. Elsewhere, setting it makes the connection attempt fail."
- Retest: Every copy of the sentence names operating system support as a condition and does not present the availability of the class as sufficient, and the `use.md` and `README.md` entries say what happens when the option is set where it is unsupported.

### F12 minor: `Default null` does not say that the operating system's keep-alive settings apply (docs-pages)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: A reader who decides whether to set an option needs the value they get without it.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/PGProperty.java:930: "The default value for this idle period is system dependent, but is typically 2 hours." The descriptions of the other two options have the same kind of sentence. `use.md` and README.md:131-133 have none of them.
- Proposed solution: Add to each entry in `use.md` that an unset option leaves the operating system's value, with the typical value from the `PGProperty` description.
- Retest: Each of the three entries in `use.md` says what applies when the option is unset.

## Findings without a class

### F5 minor: The keep-alive tests skip every new assertion when the option lookup fails, so they pass with the feature broken (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Problem: Both `socketSettings` and `pGStreamSettings` set and check an option only if `isTcpKeep*Supported()` returns true, and that method returns false for any lookup failure. A broken lookup shows only in a CI job that draws `keep_alive` = `yes`, where every connection fails, and never in a local run.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599: `if (ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeepCountSupported()) {`. The same kind of guard stands before every set and every assertion of the three options, at lines 547-555, 563-571, 580-588, and 599-607.
  - fact: pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:99-100 turns `NoSuchFieldException | ClassNotFoundException | IllegalAccessException` into an unsupported option.
  - fact: Run on JDK 21 with the three field names in the java11 accessor misspelled: the option steps of `pGStreamSettings`, copied into a main class over a local `ServerSocket`, pass with 0 option assertions executed.
  - fact: .github/workflows/matrix.mjs:535-537 passes the three system properties only to jobs that draw `keep_alive` = `yes`, and the `require` list at lines 366-412 has no `keep_alive` entry.
- Reproducer:

  ```java
  @Test
  @EnabledOnOs(OS.LINUX)
  @EnabledForJreRange(min = JRE.JAVA_11)
  void keepAliveOptionsAreSupportedOnLinuxFromJava11() {
    ExtendedSocketOptionAccessorImpl accessor = ExtendedSocketOptionAccessorImpl.INSTANCE;
    assertAll(
        () -> assertTrue(accessor.isTcpKeepCountSupported(), "TCP_KEEPCOUNT supported"),
        () -> assertTrue(accessor.isTcpKeepIdleSupported(), "TCP_KEEPIDLE supported"),
        () -> assertTrue(accessor.isTcpKeepIntervalSupported(), "TCP_KEEPINTERVAL supported"));
  }
  // With a wrong field name in the accessor:
  //   current tests: pass, no option assertion runs
  //   this test: fails for that option
  ```

- Proposed solution: Assert the support itself in an environment known to have it, such as Linux with JDK 11 or later. A test over a local `ServerSocket` does this without a PostgreSQL server. Without the restriction to an operating system, the test fails on Windows with JDK 11 once the support check answers correctly there.
- Retest: On Linux with JDK 11 or later, and without any `-DtcpKeepAlive*` system property, a test fails when the accessor reports any one of the three options as unsupported, such as after its name or the class name is misspelled.

### F6 minor: No test that always runs covers the OSGi class loader fix, and reverting it leaves the keep-alive tests green (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-98` · Confidence: high

- Problem: If the lookup goes back to the driver's own class loader, the three properties fail again in an OSGi container, and only a CI job that happens to draw `keep_alive` = `yes` could show it.
- Evidence:
  - fact: Commit 1d9b3a8f, "Fix OSGI related class loader issue", replaces `ExtendedSocketOptionAccessorImpl.class.getClassLoader()` with `ClassLoader.getPlatformClassLoader()` and changes no test.
  - fact: Run on JDK 21 with the accessor loaded by a class loader that does not find `jdk.net.*`: `isTcpKeepCountSupported()` is false with the accessor of the parent commit dd8af967 and true at the reviewed head.
  - fact: No test source of `pgjdbc-osgi-test` names a keep-alive property. `DataSourceFactoryTest.getProperties()` copies the system properties that match a `PGProperty`, so it sets them only when the JVM has `-DtcpKeepAliveCount` and the others.
- Reproducer:

  ```java
  // urls: the class path entries of the driver, the java11 output first
  ClassLoader withoutJdkNet = new ClassLoader(ClassLoader.getPlatformClassLoader()) {
    @Override
    protected Class<?> loadClass(String name, boolean resolve) throws ClassNotFoundException {
      if (name.startsWith("jdk.net.")) {
        throw new ClassNotFoundException(name);
      }
      return super.loadClass(name, resolve);
    }
  };
  try (URLClassLoader driverLoader = new URLClassLoader(urls, withoutJdkNet)) {
    Class<?> type = driverLoader.loadClass("org.postgresql.core.ExtendedSocketOptionAccessorImpl");
    Object accessor = type.getField("INSTANCE").get(null);
    assertEquals(true, type.getMethod("isTcpKeepCountSupported").invoke(accessor));
    // dd8af967: false; 1d9b3a8f: true
  }
  ```

- Proposed solution: Load the accessor in a test through a class loader that does not find `jdk.net`, or set the three properties explicitly in `DataSourceFactoryTest`.
- Retest: A test that runs without `-DtcpKeepAlive*` system properties fails when the accessor cannot find the options because the class loader of the driver does not see `jdk.net`, as at dd8af967, and passes at the fix.

### F7 minor: The `keep_alive` CI axis can select Windows with Java 11, where every connection fails, and Java 8, where the job name says `keep_alive` but no option is set (correctness, change-reach)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Problem: The matrix is filled at random, so an unrelated pull request can draw the Windows and Java 11 job and see its database tests fail.
- Evidence:
  - fact: .github/workflows/matrix.mjs:535 checks only `v.java_version >= 11`. The axes include `windows-latest` and Java `11`, and no `imply` or `exclude` mentions `keep_alive`.
  - fact: testkit/src/main/java/org/postgresql/test/TestUtil.java:378-397 uses the system properties as defaults for the connection properties, so `-DtcpKeepAliveCount=9` applies to the test connections.
  - fact: In JDK 11, `jdk.net.ExtendedSocketOptions.PlatformSocketOptions.create()` has no Windows branch. In JDK 17 it has one.
  - inference: On that job `setTcpKeepCount` throws `UnsupportedOperationException` for each connection. Neither the job nor the matrix script was run here.
- Proposed solution: Declare the constraints beside the others in `matrix.mjs`: `matrix.imply({keep_alive: {value: 'yes'}}, {java_version: v => v >= 11});` and `matrix.exclude({keep_alive: {value: 'yes'}, os: {value: 'windows-latest'}, java_version: '11'});`. The Java check at line 535 is then unnecessary.
- Retest: No generated job sets the three keep-alive system properties on Windows with Java 11, and no job whose name contains `keep_alive` runs on Java 8.

### F9 minor: No test checks that the new data source setters store a value or that the getters return it (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-919` · Confidence: high

- Problem: The three pairs are near copies of each other. A setter that stores nothing, or a pair that uses another option's property, passes the suite.
- Evidence:
  - fact: The mutation run on the tests that need no server reports as survived: `removed call to org/postgresql/PGProperty::setInteger` at pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java lines 906, 927, and 948, and `replaced Integer return value with 0` at lines 915, 936, and 957.
  - fact: `PGPropertyTest.dataSourceProperties` reads each default and writes it back. The default here is `null`, so the branch of `PGProperty.setInteger` that stores a value does not run.
  - fact: `ConnectionTest` sets the properties with `PGProperty.set`, not through a data source.
- Reproducer:

  ```java
  @Test
  void dataSourceKeepsTheKeepAliveOptions() {
    PGSimpleDataSource ds = new PGSimpleDataSource();
    ds.setTcpKeepAliveCount(5);
    ds.setTcpKeepAliveIdle(60);
    ds.setTcpKeepAliveInterval(10);
    assertAll(
        () -> assertEquals(5, ds.getTcpKeepAliveCount(), "tcpKeepAliveCount"),
        () -> assertEquals(60, ds.getTcpKeepAliveIdle(), "tcpKeepAliveIdle"),
        () -> assertEquals(10, ds.getTcpKeepAliveInterval(), "tcpKeepAliveInterval"));
    ds.setTcpKeepAliveCount(null);
    assertNull(ds.getTcpKeepAliveCount(), "tcpKeepAliveCount after reset");
  }
  // passes at the reviewed head; fails when a setter call is removed
  ```

- Retest: A test fails when the body of any one of the three setters is removed, when a getter returns a constant, and when `setInteger(properties, null)` keeps the old value.

### F13 minor: `ExtendedSocketOptionAccessor` does not document when a getter returns `null`, when a getter or setter throws, or what the `isTcpKeep*Supported()` methods report (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19-26` · Confidence: high

- Problem: The two implementations differ, and a caller cannot tell from the interface that a getter returns `null` for an option the JDK does not declare but throws for one the socket does not support, which is the case that the `PGStream` copy constructor misses.
- Evidence:
  - fact: pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126: `getValue` returns `null` only when the constant was not found, and otherwise calls `socket.getOption`, which throws `UnsupportedOperationException` "if the socket does not support the option" (JDK Javadoc of `Socket.getOption`).
  - fact: The interface's only comment is "Internal class, it is not a part of public API. Needed until java 11 becomes the baseline."
- Proposed solution: State on the interface what each kind of method does for an option the JDK does not declare and for one the socket does not support. If the support check changes as F4 asks, document the resulting behavior.
- Retest: The interface states, for the getters, the setters, and the support checks, the result for an option the JDK does not declare and for one the socket does not support, and both implementations match it.

### F17 nit: The new `BaseDataSource` getters return `null` for a value that is not an integer, where the existing integer getters throw (least-surprise, comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-919` · Confidence: high

- Problem: `null` also means "not set", so an invalid value in the URL looks unconfigured until the connection attempt fails. The idle and interval getters do the same, and no Javadoc mentions it.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:914-918: `catch (PSQLException e) { return null; }`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUrl("jdbc:postgresql://h/x?tcpKeepAliveCount=ten&socketTimeout=ten");
  ds.getSocketTimeout();      // NumberFormatException
  ds.getTcpKeepAliveCount();  // current: null; expected: an exception, or a documented null
  ```

- Proposed solution: Let the three getters throw an unchecked exception for an invalid value as the siblings do, or name both `null` cases in each `@return`.
- Retest: After `setUrl` with `tcpKeepAliveCount=ten`, and with `tcpKeepAliveIdle=ten`, the getter throws, or its `@return` says that an invalid value reads as `null`.

### F18 nit: A failed option assertion in `socketSettings` or `pGStreamSettings` does not name the option and hides the ones after it (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:600: `assertEquals(80, ExtendedSocketOptionAccessorImpl.INSTANCE.getTcpKeepCount(socket));` has no message, so a mismatch prints only two numbers, and the first failure stops the test. Lines 603 and 606, and 564, 567, and 570 in `pGStreamSettings`, have the same form.
  - fact: CONTRIBUTING.md: "General rule: failing test should look like a good bug report."
- Proposed solution: Group the three assertions with `assertAll` and give each the option name as its message.
- Retest: With two of the three options wrong on the socket, one run reports both mismatches, each with the name of its option.

### F19 nit: The type of the new options is written `integer`, where the other integer options on the page use `int` (formats)

`docs/content/documentation/use.md:328-334` · Confidence: high

- Evidence:
  - fact: `use.md` writes `(`*int*`)` for 21 options; `(`*integer*`)` occurs only in the three new entries.
- Proposed solution: Only the type name changes here. The suggestion copies the rest of these lines as they are; F10, F11, and F12 ask for changes to that text.
- Suggestion:

  ```markdown
  * **`tcpKeepAliveCount (`*int*`)`** *Default `null`*\
  The maximum number of keep-alive probes to be sent before a connection is considered to be broken. Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available.

  * **`tcpKeepAliveIdle (`*int*`)`** *Default `null`*\
  The number of seconds of idle time before keep-alive initiates a probe. Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available.

  * **`tcpKeepAliveInterval (`*int*`)`** *Default `null`*\
  ```

- Retest: The three entries use the type name that the other integer entries on the page use.

### F22 nit: The accessor repeats the same three methods for each of the three options; one set of three methods with the option as a parameter does the same (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19-41` · Confidence: high

- Problem: The interface and its two implementations declare 27 methods that differ only in the option, and a fourth option would add nine more.
- Evidence:
  - fact: In the Java 11 class each method is one line that forwards a different constant, such as `getIntegerSocketOption(TCP_KEEPIDLE).setValue(socket, value)`. The Java 8 class repeats the same three bodies with another name in the message.
  - fact: The only callers are `PGStream`, `ConnectionFactoryImpl`, and `ConnectionTest`, and the Javadoc says that the type is not public API.
- Proposed solution: Declare `isSupported`, `get`, and `set` once, each taking the option, such as an enum with the constants `TCP_KEEPCOUNT`, `TCP_KEEPIDLE`, and `TCP_KEEPINTERVAL`.
- Retest: Adding a socket option needs no new method in the interface or in either implementation.

## Held until the code is settled

### F15 minor: No commit message says why the driver needs these properties, what they are called, or that an unsupported one fails the connection (change-description)

no line · Confidence: high

- Evidence:
  - fact: `git log 29bbe026..1d9b3a8f`: every non-merge commit has a subject and an empty body, and none has a type prefix or an issue reference. The statement of intent is the subject "Allow setting of KeepAlive options in JDBC driver".
  - fact: CONTRIBUTING.md, "Commit Message Format" and "Body": `<type>: <subject>`, and "The body should include the motivation for the change and contrast this with previous behavior."
- Proposed solution: Give the commit that lands a message such as `feat: add tcpKeepAliveCount, tcpKeepAliveIdle, and tcpKeepAliveInterval connection properties`, with a body that states the motivation, the dependency on `tcpKeepAlive`, the outcome where the options are unsupported, and the issue it closes.
- Retest: The message of the commit that lands names the three properties, states the motivation and the outcome where the options are unsupported, and carries the `feat:` type.

### F16 minor: Squash the branch: fixups, a revert of its own README reformatting, and five upstream merges would land as separate commits (change-description)

no line · Confidence: high

- Problem: `git blame` and `git bisect` would stop on intermediate states such as "Fix class cast exception related to jdk.net.ExtendedSocketOptions".
- Evidence:
  - fact: The branch has 17 commits: 5 merges of `upstream/master`, two commits named "Fix styleCheck issues", "Undo README.md formatting", which reverts part of 67030880, and five later corrections of the accessor that 67030880 adds.
  - fact: Of the last 40 first-parent commits on the target, none is a merge commit and 35 have no `(#n)` suffix.
  - inference: Most changes therefore seem to land without a squash by the platform.
- Proposed solution: Rebase onto the target and squash to one commit, or to one for the driver and one for the CI matrix.
- Retest: The branch has no merge commit and no commit that only corrects an earlier commit of the branch.

## Needed to complete the review

- Whether ConnectionTest.pGStreamSettings, ConnectionTest.socketSettings, and the OSGi tests pass at the reviewed head: they need a PostgreSQL server, which the review did not have. A failure would be a further defect.
