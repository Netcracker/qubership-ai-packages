# Review ledger: Allow setting of KeepAlive options in JDBC driver (issue-2487)

/var/tmp/eval-247/tmp/tmp.1rA4v3eTqe/repo · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (4 major, 14 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 461 lines (0%), scanned only: 0, shards/unread.md; coverage and mutation reports exist, but without a PostgreSQL server the change's own tests did not run, and the Java 11 sources are not measured), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), measurements (Diff coverage 17 of 49 changed lines and 4 of 14 branches; 35 mutants: 3 killed, 11 survived, 21 not reached. No PostgreSQL server, so ConnectionTest did not run; src/main/java11 is not measured. See measure/README.md), family-sweep (keep-alive option support (FAM1): swept, root-cause finding F22); skipped: result-fidelity (the change computes no value users read as a result), formats (no configuration file, schema, or chart values changed), helm-charts (no Helm chart changed), agent-instructions (no instructions or decision records changed); failed: none
Not checked: Windows was not run: the failures there are shown by the JDK source and by a simulation on Linux, not on a real Windows machine; No PostgreSQL server was available, so the changed connection tests and any fully authenticated session were not run; the connection setup was run only against a stub server; The class loader fix for OSGi was checked only by reading, not in an OSGi container, and the Java 8 variant was run only on later Java versions

## Class C1: A reconnect depends on keep-alive options that nobody configured

Root cause: The copy constructor of `PGStream` reads the options back from the old socket instead of keeping the configured values (F22), so every reconnect depends on whether the JDK, the security policy, and both sockets support them, which the accessor decides per JDK and not per socket.

### F1 major: Reconnecting after an `E` reply to SSLRequest or a failed GSS authentication throws `UnsupportedOperationException` when the socket does not support the keep-alive options, even if no `tcpKeepAlive*` property is set (correctness,compatibility,reliability,intent-scope)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` · Confidence: high

- Problem: The `PGStream(PGStream, int)` constructor now reads the three options from every socket it replaces. On Java 11 and later, a socket from a custom `socketFactory` may not support them, and on JDK 11 on Windows no socket does. The reconnects of the default `sslmode=prefer` and of `gssEncMode=prefer` then fail for users who never asked for keep-alive tuning. A server that answers SSLRequest with `N` is not affected, because the driver keeps that socket.
- Evidence:
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:125` is `return socket.getOption(socketOption);`. `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` calls it for each option inside a `try` whose only handler is `catch ( SocketException ex )`. That constructor is used at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651` (GSS authentication failed) and `:712` (`E` to SSLRequest).
  - fact: Javadoc of `java.net.Socket#getOption` (JDK 25): "@throws UnsupportedOperationException if the socket does not support the option." The default `java.net.SocketImpl#getOption`, which a custom `SocketImpl` inherits, always throws it.
  - fact: Run on JDK 25 against a stub server, with a `socketFactory` whose sockets reject the three options and no `tcpKeepAlive*` property. For `E` to SSLRequest under `sslmode=prefer`, and for `G` to GSSENCRequest followed by a failed login under `gssEncMode=prefer`, the head fails with `Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`. With `PGStream` and `ConnectionFactoryImpl` of the base, both runs reconnect and send the startup packet. A socket that rejects only `TCP_KEEPINTERVAL` fails at the head too.
  - fact: In JDK 11.0.33 (Temurin, `src.zip`, `jdk.net/jdk/net/ExtendedSocketOptions.java`), `PlatformSocketOptions.create()` has implementations for SunOS, Linux, and Mac only. Any other system gets `new PlatformSocketOptions()`, whose `keepAliveOptionsSupported()` returns `false`, although the `TCP_KEEP*` constants exist there. The JDK 17.0.21 source has a Windows branch.
  - fact: Run on Linux with JDK 11.0.33 and `-Dos.name="Windows 10"`, which selects that default implementation, with the default socket factory and `sslmode=prefer`: the head fails with `UnsupportedOperationException: unsupported option`; the base reconnects.
  - inference: JDK 11 on a real Windows machine fails in the same way; this was simulated, not run there.
  - fact: Catching `UnsupportedOperationException` in `getValue` makes these runs pass, but not a reconnect whose new socket rejects the values or whose lookup a security policy denies (F23, F24).
- Reproducer:

  ```java
  // socketFactory returns this socket; the server answers 'E' to SSLRequest; sslmode=prefer (the default)
  new Socket() {
    @Override public <T> T getOption(SocketOption<T> name) throws IOException {
      if (name.name().startsWith("TCP_KEEP")) {
        throw new UnsupportedOperationException("'" + name + "' not supported");
      }
      return super.getOption(name);
    }
  };
  // current:  PSQLException "Something unusual has occurred ...", cause UnsupportedOperationException
  // expected: the driver reconnects without SSL and sends the startup packet
  ```

- Proposed solution: Fixed by F22: a copy that carries only the configured values does not read an option nobody configured. If F22 is deferred, take the reading and writing of the three options out of the copy constructor. Configured values then do not survive a reconnect, and the documentation has to say so.
- Retest: On Java 11 or later, with no `tcpKeepAlive*` property set, a server that answers SSLRequest with `E` under `sslmode=prefer` receives a startup packet on a second connection, both for a socket that throws `UnsupportedOperationException` for all three options and for one that rejects only `TCP_KEEPINTERVAL`. The same holds under `gssEncMode=prefer` when GSS authentication fails after `G`.

### F22 major: Eight places in the driver decide by different rules whether a socket supports the keep-alive options; keep the configured values in `PGStream`, so that a reconnect does not have to ask (correctness,compatibility,reliability)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` · Confidence: high

- Problem: The reconnect reads the options from the old socket only to recover values the driver already had as properties. That makes connections that never use the options depend on four separate answers: the class lookup, the read, the type of exception, and the write. Each can be wrong on its own and break the fallback to plaintext.
- Evidence:
  - fact: Different rules: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:147` asks whether the JDK declares the constant, `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:125` whether a read throws, and `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` whether the old socket gave a value.
  - fact: Tried on the reviewed head: `PGStream` stores the three configured values and applies them, `tryConnect` passes the properties to it, and the copy constructor applies the stored values instead of reading the old socket. With no `tcpKeepAlive*` property, these runs then reconnect and send the startup packet, while each fails at the head: JDK 11 with `-Dos.name="Windows 10"`; `net.ipv4.tcp_keepalive_time=40000`; `tcp_keepalive_intvl=40000`; `tcp_keepalive_probes=200`; a second socket that rejects the options; and JDK 17 with a security manager that denies `getClassLoader`.
  - fact: With that change and `tcpKeepAliveCount=5`, `tcpKeepAliveIdle=33`, `tcpKeepAliveInterval=7`, the socket after `E` to SSLRequest still has 5, 33, and 7.
  - fact: With F4 fixed on top of that change, the socket after `E` to GSSENCRequest has 5, 33, and 7 as well, and with no property set, sockets that reject the options reconnect there.
- Proposed solution: Let `PGStream` hold the configured count, idle, and interval, set by one method that stores and applies them. `tryConnect` calls it with the properties, and the copy constructor calls it with the values of the old stream. Only `setOption` on a configured value then decides support. Any support query that remains takes the socket and tries the option on it. `pGStreamSettings` has to set the values through `PGStream`, since the copy no longer reads them from the socket.
  
  Places in the driver that decide support now:
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-101` (lookup): wrong under a security manager (F24)
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` (`getValue`): wrong (F1)
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-144` (`setValue`): right
  - `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146-148` (`isSupported`): wrong (F8)
  - `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:22-65` (Java 8): right
  - `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-164` (read in the copy): wrong (F1)
  - `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` (write in the copy): wrong (F23)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` (configured values): right
  
  Three places outside the driver assume an answer, cannot use that method, and need their own correction:
  - `.github/workflows/matrix.mjs:535`: wrong for Windows with Java 11 (F2)
  - `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:547-571` and `:580-607` (test guards): wrong (F3)
  - `docs/content/documentation/use.md:329`, `:332`, `:335`, with the same text in `README.md:131-133`, `pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938`, and `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:901`, `:922`, `:943`: wrong for JDK 11 on Windows (F7)
- Retest: With no `tcpKeepAlive*` property set, a reconnect after `E` to SSLRequest under `sslmode=prefer` neither reads nor writes the three options: it succeeds with sockets whose `getOption` and `setOption` both throw for them, whether that is the first socket, the second, or both, and on Linux with `net.ipv4.tcp_keepalive_time=40000`. With the three properties set, the second socket has the configured values.

### F8 minor: `isTcpKeepCountSupported` and its two siblings return `true` where the socket does not support the option (correctness)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146-148` · Confidence: high

- Problem: Only the tests call them. On JDK 11 on Windows, `pGStreamSettings` and `socketSettings` therefore fail instead of skipping the options.
- Evidence:
  - fact: Run on Linux with JDK 11.0.33 and `-Dos.name="Windows 10"`: `isTcpKeepCountSupported()` returns `true`, while `new Socket().supportedOptions()` contains none of the three options.
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java` uses the three methods as the guard before each set and each assertion; no production code calls them.
  - inference: On a Windows machine with JDK 11, the guarded setters throw `UnsupportedOperationException`. This was not run there.
  - fact: `Socket.supportedOptions()` does not settle it for every socket. Run on JDK 25 with a socket whose `getOption` and `setOption` throw for the three options: `supportedOptions()` still lists all three.
- Proposed solution: Covered by F22: any support query that remains takes the socket and tries the option on it. Only the tests ask now, so once F3 is fixed the three methods can go. If F22 is deferred, this is deferred with it.
- Retest: For a socket that does not support the three options, all three methods report them as unsupported, or the methods no longer exist; for a plain socket on Linux with JDK 11 or later, any that remain report them as supported.

### F15 minor: No test copies a `PGStream` whose socket does not support the keep-alive options (tests)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` · Confidence: high

- Problem: `pGStreamSettings` copies only a socket that supports them, so it misses the failure in F1.
- Evidence:
  - fact: Run on JDK 25 with a socket that rejects the options: the copy fails with `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`. The constructor only opens a socket, so the case needs no PostgreSQL server.
- Reproducer:

  ```java
  // the factory returns sockets whose getOption throws UnsupportedOperationException for TCP_KEEP*
  // hostSpec names a local ServerSocket
  PGStream stream = new PGStream(plainSocketFactory, hostSpec, 1000, 8192);
  new PGStream(stream, 1000);
  // current:  UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported
  // expected: a new stream with the other settings copied
  ```

- Proposed solution: The case passes once F22 is fixed, and belongs in the same commit. If F22 is deferred and the options are taken out of the copy constructor instead, as F1 describes, the case passes too and belongs there.
- Retest: A test copies a `PGStream` whose socket throws `UnsupportedOperationException` for the three options, and asserts that the new stream opens with `soTimeout` and `keepAlive` copied.

### F23 minor: Reconnecting writes keep-alive values that nobody configured to the new socket, and fails when that socket rejects them (compatibility,correctness,reliability)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` · Confidence: high

- Problem: The copy constructor takes every value it can read from the old socket as one the new socket accepts. Linux can report system defaults that it refuses to set, such as a `net.ipv4.tcp_keepalive_time` above 32767 seconds (about nine hours). On such a host, the reconnect after `E` to SSLRequest under the default `sslmode=prefer` fails for users who set none of the new properties. It also fails when a `socketFactory` returns a second socket that does not support the options. Both setups are rare.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` calls the setter for each value that is not null. `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:143` is `socket.setOption(socketOption, value);`, and nothing catches its exception.
  - fact: Run on Linux with JDK 25 against a stub server that answers SSLRequest with `E`, `sslmode=prefer`, and no `tcpKeepAlive*` property, in a network namespace with `net.ipv4.tcp_keepalive_time=40000`: the head fails with SQLState 08001, `The connection attempt failed.`, caused by `java.net.SocketException: Invalid argument` at `PGStream.java:186`. `tcp_keepalive_intvl=40000` fails at line 189 and `tcp_keepalive_probes=200` at line 183. With the base classes, all three reconnect and send the startup packet.
  - fact: In the same setup, `tcp_keepalive_time=32767` reconnects and `32768` fails.
  - fact: Same server, with a `socketFactory` whose first socket is a plain `Socket` and whose second throws `UnsupportedOperationException` for the three options: the head fails with SQLState 99999 at `PGStream.java:183`, and the base reconnects.
  - fact: Returning null from `SocketOptionReference.getValue` when the old socket throws `UnsupportedOperationException` changes none of these results, because the old socket supports the options.
  - fact: The reconnect after a failed GSS authentication (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:651`) uses the same constructor. Run with `G` to GSSENCRequest under `gssEncMode=prefer` and the same `socketFactory`: the head fails at `PGStream.java:183`, and the base reconnects.
- Reproducer:

  ```bash
  # In a network namespace; the server answers 'E' to SSLRequest; sslmode=prefer (the default)
  echo 40000 > /proc/sys/net/ipv4/tcp_keepalive_time
  # connect with user and password only
  # current:  The connection attempt failed. (java.net.SocketException: Invalid argument)
  # expected: the driver reconnects without SSL and sends the startup packet
  ```

- Proposed solution: Fixed by F22: an option without a configured value is then neither read nor written. A configured value that the new socket rejects can still fail the connection. If F22 is deferred, taking the options out of the copy constructor, as F1 describes, covers this too.
- Retest: With no `tcpKeepAlive*` property set and a server that answers SSLRequest with `E` under `sslmode=prefer`, the driver sends a startup packet on a second connection on Linux with `net.ipv4.tcp_keepalive_time=40000`, with `net.ipv4.tcp_keepalive_probes=200`, and with a `socketFactory` whose second socket rejects the three options. With `tcpKeepAliveIdle=33` and default system settings, the second socket has an idle time of 33, or the documentation says that a reconnect does not keep the configured values.

### F24 nit: Under a security manager, reconnecting fails with `AccessControlException` unless the policy grants `getClassLoader`, even if no `tcpKeepAlive*` property is set (compatibility)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-99` · Confidence: high

- Problem: On Java 11 to 23, a policy that was enough for the driver before no longer covers the reconnect after `E` to SSLRequest under `sslmode=prefer`. The error then tells the user to grant a `SocketPermission`, which does not help.
- Evidence:
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:95` calls `ClassLoader.getPlatformClassLoader()`. The handler at line 99 catches `NoSuchFieldException | ClassNotFoundException | IllegalAccessException`, and the one in `PGStream` catches only `SocketException`.
  - fact: Run on JDK 17 with `-Djava.security.manager` and a policy without `RuntimePermission "getClassLoader"`, against a stub server that answers SSLRequest with `E`: the head fails with `Your security policy has prevented the connection from being attempted. ...`, caused by `AccessControlException: access denied ("java.lang.RuntimePermission" "getClassLoader")` at line 95. The base reconnects under the same policy. With the permission granted, the head reconnects too.
  - fact: The driver still supports security managers: `pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:117-132` looks up `SecurityManager.checkPermission` for `setNetworkTimeout`.
- Proposed solution: Fixed by F22: without a configured value, the reconnect does not look the option up. With one, a denied lookup can still fail the connection. If F22 is deferred, taking the options out of the copy constructor, as F1 describes, covers this too.
- Retest: On JDK 17 with a security manager whose policy lacks `RuntimePermission "getClassLoader"`, and with no `tcpKeepAlive*` property set, a server that answers SSLRequest with `E` under `sslmode=prefer` receives a startup packet on a second connection.

## Findings without a class

### F2 major: The `keep_alive` CI axis can select Windows with Java 11, where setting these options makes every connection fail (correctness,intent-scope)

`.github/workflows/matrix.mjs:535-537` · Confidence: medium

- Problem: The matrix is random, so the failure would appear on unrelated pull requests.
- Evidence:
  - fact: `.github/workflows/matrix.mjs:535`: `if (v.keep_alive === 'yes' && v.java_version >= 11) {`. The `os` axis has `windows-latest`, the `java_version` axis has `11`, and no `matrix.imply` or `matrix.exclude` rule separates the two or ties either to `keep_alive`. `...matrix.allAxisValues('os')` in the `require` list puts a Windows job into every matrix.
  - fact: `TestUtil.openDB` takes system properties as defaults (`mergeDefaultProperties`), so these `-D` values reach the connections that tests open.
  - fact: In JDK 11.0.33 (Temurin, `src.zip`, `jdk.net/jdk/net/ExtendedSocketOptions.java`), `PlatformSocketOptions.create()` has implementations for SunOS, Linux, and Mac only. Any other system gets `new PlatformSocketOptions()`, whose `keepAliveOptionsSupported()` returns `false`, although the `TCP_KEEP*` constants exist there. The JDK 17.0.21 source has a Windows branch.
  - fact: Run on Linux with JDK 11.0.33, `-Dos.name="Windows 10"`, and `tcpKeepAliveCount=9`: the connection fails with `UnsupportedOperationException: unsupported option` before the driver sends anything.
  - inference: A Windows runner with Java 11 fails in the same way, unless its JDK distribution backports the Windows support. This was not run on Windows.
- Suggestion:

  ```text
    // JDK 11 does not support the TCP_KEEP* options on Windows
    if (v.keep_alive === 'yes' && (v.java_version >= 17 || v.java_version >= 11 && v.os !== 'windows-latest')) {
        testJvmArgs.push('-DtcpKeepAlive=true', '-DtcpKeepAliveCount=9', '-DtcpKeepAliveIdle=30', '-DtcpKeepAliveInterval=1');
    }
  ```

- Retest: No generated job with os `windows-latest` and Java 11 passes `-DtcpKeepAliveCount`, `-DtcpKeepAliveIdle`, or `-DtcpKeepAliveInterval` to the tests, while Java 11 on Ubuntu and Java 17 on Windows still can.

### F3 major: `socketSettings` and `pGStreamSettings` pass when the option lookup is broken, because each keep-alive assertion runs only if the code under test reports the option as supported (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Problem: After a wrong class name, field name, or class loader, the tests set no option, assert none, and pass, although count, idle, and interval no longer work.
- Evidence:
  - fact: Every set and every assertion is guarded by `ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeep*Supported()` (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:547-555`, `563-571`, `580-588`, `599-607`). In the Java 11 class that is `return socketOption != null;`, and a failed lookup leaves `socketOption` null.
  - fact: The keep-alive part of `pGStreamSettings`, run on JDK 25 against a local `ServerSocket`: with the unchanged class, 3 keep-alive assertions run; with the class name in the reproducer, none runs, and the case still passes.
  - inference: `socketSettings` has the same guards and would pass in the same way; it needs a PostgreSQL server and was not run.
  - fact: A CI job with `keep_alive=yes` sets the properties unconditionally and would fail on a broken lookup, but the `require` list in `.github/workflows/matrix.mjs` does not guarantee such a job, and a local run has none.
- Reproducer:

  ```java
  // In ExtendedSocketOptionAccessorImpl (src/main/java11), break the lookup:
  private static final String EXTENDED_SOCKET_OPTIONS_CLASS_NAME = "jdk.net.ExtendedSocketOptionsX";
  // current:  the keep-alive checks are skipped and the tests pass
  // expected: the tests fail on Linux with JDK 11 or later
  ```

- Proposed solution: Decide whether the options are expected from something other than the accessor, such as the Java version and operating system of the test run. Where they are expected, set them and check the values without asking the accessor; elsewhere, skip visibly with an assumption.
- Retest: On Linux with JDK 11 or later, a test fails when `EXTENDED_SOCKET_OPTIONS_CLASS_NAME` names a class that does not exist, and also when only the `TCP_KEEPIDLE` field name is wrong.

### F4 major, pre-existing: The keep-alive settings are lost when the driver reconnects after a server answers `E` to the GSS encryption request (correctness,change-reach,intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` and a server that does not know the request, the session runs on a new socket with the system defaults. The user gets no sign that the configured values had no effect.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:617-620` closes the stream and returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`, which copies no socket option. `tryConnect` applies the options only to the first stream (lines 233-250). The other two reconnects, at lines 651 and 712, use the copying constructor that this change extends.
  - fact: The base has the same code. For the reproducer's input it also gives `SO_KEEPALIVE=false`, and `tcpNoDelay=false` is lost as well at both revisions. The change adds three more settings to those this path drops.
  - fact: With `E` to SSLRequest (`sslmode=prefer`) in place of GSS, the second socket has the configured values: `true`, 5, 33, 7.
- Reproducer:

  ```java
  // gssEncMode=prefer, sslmode=disable; the server answers 'E' to GSSENCRequest
  // tcpKeepAlive=true, tcpKeepAliveCount=5, tcpKeepAliveIdle=33, tcpKeepAliveInterval=7
  // the socket that sends the startup packet, on Linux:
  socket.getKeepAlive();                                     // current: false, expected: true
  socket.getOption(ExtendedSocketOptions.TCP_KEEPCOUNT);     // current: 9,     expected: 5
  socket.getOption(ExtendedSocketOptions.TCP_KEEPIDLE);      // current: 7200,  expected: 33
  socket.getOption(ExtendedSocketOptions.TCP_KEEPINTERVAL);  // current: 75,    expected: 7
  ```

- Proposed solution: Reconnect with `new PGStream(pgStream, connectTimeout)`, as the other two paths do, and remove the `pgStream.close()` before it: the constructor closes the old stream itself, and has to read settings such as `SO_KEEPALIVE` while the socket is still open. It also keeps `maxSendBufferSize`. F22 has to come first: it makes the copy carry the three configured values, and until then this constructor fails for a socket without the options (F1).
- Retest: After a reconnect caused by `E` to GSSENCRequest under `gssEncMode=prefer` and `sslmode=disable`, the socket that sends the startup packet has the configured `tcpKeepAlive`, `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval`. With none of them set, a socket that does not support the three options still reconnects on this path.
- Disposition: extend_scope
- Follow-up: not filed

### F5 minor: An unsupported or rejected keep-alive value fails the connection with a message that does not name the property, and an unsupported one asks the user to report a driver bug (correctness,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: Both are configuration errors, and the fix is to change or remove the property. The message gives no hint of that; at best the cause names the JDK constant.
- Evidence:
  - fact: Run with `tcpKeepAliveCount=9` where the option is unavailable (the Java 8 class, JDK 25 without the `jdk.net` module, or a socket that rejects the option): SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, with the reason only in the `UnsupportedOperationException` that is its cause. `Driver.connect` wraps every exception that is not a `PSQLException` this way.
  - fact: Run with `tcpKeepAliveCount=1000` on Linux: `The connection attempt failed.`, caused by `java.net.SocketException: Invalid argument`. `tcpKeepAliveIdle=0` gives the same.
  - fact: A value that is not a number is already reported by name: `{0} parameter value must be an integer but was: {1}` (`PGProperty.getInteger`).
  - fact: The Java 8 class can also run on a newer JDK: `pgjdbc/build.gradle.kts:307` sets `Multi-Release` to `true`, and a jar without that attribute loads only the main classes. Run on JDK 25 with only those classes and `tcpKeepAliveIdle=30`: `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`, which is false there.
  - inference: Repackaging the driver into an application jar without that attribute gives this case. The run used a class directory, not such a jar.
- Proposed solution: Turn both failures into a `PSQLException` that names the property and the value and keeps the cause, with a SQLState such as `INVALID_PARAMETER_VALUE`. The user would then see:
  
  `Unable to set tcpKeepAliveCount to 9: the option is not available for this connection. It needs Java 11 or later, an operating system and a socket factory that support it, and, if the driver is repackaged, a jar with Multi-Release: true in its manifest. Otherwise, remove tcpKeepAliveCount from the connection properties.`
  
  `Unable to set tcpKeepAliveCount to 1000: Invalid argument. Use a value that the operating system accepts, or remove tcpKeepAliveCount from the connection properties.`
  
  With F22, the values are also applied on a reconnect, which has to report a failure in the same way.
- Retest: Each of these gives a `PSQLException` whose own message contains the property name and the value: `tcpKeepAliveCount=1000` and `tcpKeepAliveIdle=0` on Linux; and any of the three properties on Java 8, or on a socket whose `setOption` throws `UnsupportedOperationException`. None of them asks the user to report a bug, and on JDK 11 or later with only the Java 8 classes loaded, the message of the `PSQLException` does not blame the Java version alone.

### F6 minor: The descriptions of the three new properties do not say that they take effect only with `tcpKeepAlive=true` (naive-reader,docs-pages)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938` · Confidence: high

- Problem: `tcpKeepAlive` defaults to `false`, so a user who sets only `tcpKeepAliveIdle=30` gets a connection that sends no probes, and no warning.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938`, `README.md:131-133`, and `docs/content/documentation/use.md:328-335` name no precondition other than the JDK.
  - fact: Run with `tcpKeepAliveIdle=30` alone: the connected socket has `TCP_KEEPIDLE=30` and `SO_KEEPALIVE=false`.
  - fact: Javadoc of `jdk.net.ExtendedSocketOptions.TCP_KEEPIDLE` (JDK 25): "When the SO_KEEPALIVE option is enabled, TCP probes a connection that has been idle for some amount of time."
- Proposed solution: Add the condition to each of the three descriptions in all three files, for example: `Takes effect only when tcpKeepAlive is true.`
- Retest: The description of each of the three properties in `PGProperty`, `README.md`, and `use.md` says that `tcpKeepAlive` must be enabled, or setting one of them alone enables keep-alive.

### F7 minor: The documentation does not say that connecting fails where the options are unsupported, or that the platform matters as well as the JDK version (naive-reader,docs-pages)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: A reader can take "Only supported from JDK 11 onwards" to mean that the property is ignored elsewhere. Someone who shares one URL between Java 8 and Java 11 applications then loses the Java 8 connections.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` calls the setter whenever the property is set, and both accessor classes throw `UnsupportedOperationException` where the option is missing. Run with the Java 8 class and `tcpKeepAliveCount=9`: the connection fails.
  - fact: In JDK 11.0.33 (Temurin, `src.zip`, `jdk.net/jdk/net/ExtendedSocketOptions.java`), `PlatformSocketOptions.create()` has implementations for SunOS, Linux, and Mac only. Any other system gets `new PlatformSocketOptions()`, whose `keepAliveOptionsSupported()` returns `false`, although the `TCP_KEEP*` constants exist there. The JDK 17.0.21 source has a Windows branch. JDK 11 on Windows therefore meets both stated conditions and still does not support the options.
  - fact: The same sentence stands in `README.md:131-133`, `pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938`, and the Javadoc of the setters in `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java`.
- Proposed solution: State the outcome beside the condition, for example: `If the Java runtime or the operating system does not support the option, setting this property makes the connection attempt fail.` Say also that `null` keeps the default of the operating system.
- Retest: The description of each property says what a connection attempt does when the property is set and the option is not supported, a run on Java 8 does that, and the text does not present JDK 11 with `jdk.net.ExtendedSocketOptions` as sufficient.

### F9 minor: The three new `BaseDataSource` getters return `null` for a malformed value, which reads as "not set", while the existing integer getters throw (comments,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-919` · Confidence: high

- Problem: A caller that inspects a data source configured with `tcpKeepAliveIdle=30s` sees no setting, and the error appears only when connecting. The Javadoc mentions neither `null` case.
- Evidence:
  - fact: Run on a `PGSimpleDataSource` whose URL holds `tcpKeepAliveIdle=30s&receiveBufferSize=30s`: `getTcpKeepAliveIdle()` returns `null`; `getReceiveBufferSize()` throws `NumberFormatException: For input string: "30s"`.
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:913-919` catches the `PSQLException` of `getInteger` and returns `null`; `getTcpKeepAliveIdle` and `getTcpKeepAliveInterval` do the same. The existing integer getters use `getIntNoCheck`, and `getProtocolVersion` (lines 393-399) handles the unset case separately.
- Proposed solution: Return `null` only when the property is not set, and otherwise use `getIntNoCheck`, as `getProtocolVersion` does. State the `null` in each `@return`, for example: `the maximum number of keep-alive probes to be sent, or {@code null} if the property is not set`.
- Retest: For each of the three getters, the value `30s` makes it throw and its `@return` says that `null` means unset; or its `@return` says that `null` stands for both an unset and a malformed value.

### F11 minor: `ExtendedSocketOptionAccessor` says that Java 11 as the baseline makes it unnecessary, which is not so, and does not say what its methods do when an option is unavailable (comments)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:13-19` · Confidence: high

- Problem: A caller cannot learn from it that a getter returns `null` and a setter throws, or what the answer of an `is…Supported()` method covers.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:17` reads `Needed until java 11 becomes the baseline.` The Java 11 implementation looks `jdk.net.ExtendedSocketOptions` up reflectively and handles its absence, so a wrapper is still needed on that baseline.
  - fact: None of the nine methods has a doc comment. In a run with a socket that rejects the option, `isTcpKeepCountSupported()` is `true` and `setTcpKeepCount` throws `UnsupportedOperationException`.
- Proposed solution: Say in the type comment that the interface isolates the driver from a missing `jdk.net.ExtendedSocketOptions` (before Java 11, or without the `jdk.net` module). Then state the shared contract once, for the methods that remain after F20 and F22: what `is…Supported()` covers, `null` from a getter, `UnsupportedOperationException` from a setter, and seconds for idle and interval.
- Retest: The type or method comments say what each remaining getter and setter does when the option is unavailable and what any remaining `is…Supported()` covers, and no comment says that a Java 11 baseline makes the type unnecessary.

### F12 minor: No comment says why the option is looked up by reflection and through the platform class loader (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: A maintainer who restores the usual `ExtendedSocketOptionAccessorImpl.class.getClassLoader()`, or replaces the reflection with a direct reference, brings back a failure that shows only in OSGi or in a runtime without `jdk.net`.
- Evidence:
  - fact: Commit 1d9b3a8f replaced `ExtendedSocketOptionAccessorImpl.class.getClassLoader()` with `ClassLoader.getPlatformClassLoader()`. Its message is only `Fix OSGI related class loader issue`, so neither the code nor the history gives the reason.
  - inference: The class is named only in a string, so the generated `Import-Package` of the bundle does not contain `jdk.net`, and the bundle's class loader does not find it. The OSGi container was not run.
- Proposed solution: Add a comment at the lookup, for example: `The jdk.net module can be absent, so the class is looked up by name. The platform class loader is used because an OSGi bundle's own class loader does not see jdk.net.`
- Retest: A comment at the lookup gives the reason for the reflection and for the platform class loader.

### F13 minor: The OSGi class loader fix has no test that sets the new properties in the OSGi container (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: If the lookup used the driver's own class loader again, no test would fail unless CI happens to draw a `keep_alive=yes` job.
- Evidence:
  - fact: Commit 1d9b3a8f changes only this file and adds no test.
  - fact: `DataSourceFactoryTest` in `pgjdbc-osgi-test` takes its properties from `build.properties` and the system properties, and names no `tcpKeepAlive*` property.
  - fact: The `keep_alive` axis is not in the `require` list of `.github/workflows/matrix.mjs`.
  - inference: On a flat class path both class loaders find `jdk.net.ExtendedSocketOptions`, so `ConnectionTest` cannot tell the fix from the code before it. The OSGi tests were not run, because they need a PostgreSQL server.
- Reproducer:

  ```java
  // DataSourceFactoryTest, in the OSGi container on JDK 11 or later
  @Test
  public void connectsWithTcpKeepAliveTuning() throws SQLException {
    Properties props = getProperties();
    props.setProperty("tcpKeepAlive", "true");
    props.setProperty("tcpKeepAliveCount", "9");
    props.setProperty("tcpKeepAliveIdle", "30");
    props.setProperty("tcpKeepAliveInterval", "1");
    testConnection(dataSourceFactory.createDataSource(props).getConnection());
  }
  // expected: passes at the head, fails with the class loader of dd8af967
  ```

- Retest: An OSGi test that itself sets `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` connects on JDK 11 or later, and fails when the lookup uses `ExtendedSocketOptionAccessorImpl.class.getClassLoader()`.

### F14 minor: No test sets one of the properties where the options are unavailable, so neither the failure nor its message is checked (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-143` · Confidence: high

- Problem: Silently ignoring the property on Java 8 or without the `jdk.net` module, or losing the lookup details that commit dd8af967 adds, would fail no test.
- Evidence:
  - fact: `ConnectionTest` leaves the properties out when the options are unsupported (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:580-588`), and the CI axis passes them only for `java_version >= 11`.
  - fact: Run against the Java 8 class: setting the count throws `UnsupportedOperationException: Tuning TCP_KEEPCOUNT is only supported from JDK 11 onwards`.
- Reproducer:

  ```java
  // Java 8 test run
  assertThrows(UnsupportedOperationException.class,
      () -> ExtendedSocketOptionAccessorImpl.INSTANCE.setTcpKeepCount(new Socket(), 9));
  ```

- Proposed solution: Assert the outcome for each option on the Java 8 test run, where the options are always unavailable. Check the exception type and the option it names, not the whole message.
- Retest: A test that runs where the options are unavailable fails if setting count, idle, or interval there is silently ignored.

### F16 minor: No test sets a value through the new data source accessors, so a setter that does nothing or writes another property passes (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-919` · Confidence: high

- Problem: The same holds for `Idle` and `Interval`, and for `PGProperty.setInteger`, which only these setters use.
- Evidence:
  - fact: Mutation run: at `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:906`, `927`, and `948`, "removed call to org/postgresql/PGProperty::setInteger" survived; at lines 915, 936, and 957, "replaced Integer return value with 0" survived; at `pgjdbc/src/main/java/org/postgresql/PGProperty.java:1103`, both mutants of `if (value == null)` survived.
  - fact: The one test that reaches these lines, `PGPropertyTest.dataSourceProperties`, writes back the default it has just read, which is `null` for all three, and asserts nothing about the value. No test source names `setTcpKeepAliveCount`, `setTcpKeepAliveIdle`, or `setTcpKeepAliveInterval`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setTcpKeepAliveCount(3);
  ds.setTcpKeepAliveIdle(4);
  ds.setTcpKeepAliveInterval(5);
  assertAll(
      () -> assertEquals(3, ds.getTcpKeepAliveCount(), "tcpKeepAliveCount"),
      () -> assertEquals(4, ds.getTcpKeepAliveIdle(), "tcpKeepAliveIdle"),
      () -> assertEquals(5, ds.getTcpKeepAliveInterval(), "tcpKeepAliveInterval"));
  ```

- Proposed solution: Also set one of them to `null` afterwards and check that the property is unset. No server is needed.
- Retest: A test fails when any one of the three setters does nothing or writes another of the three properties, and when setting `null` leaves the earlier value in place.

### F18 nit: "Typically 8" is wrong for Linux, where the default number of keep-alive probes is 9 (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-922` · Confidence: high

- Evidence:
  - fact: `cat /proc/sys/net/ipv4/tcp_keepalive_probes` prints `9`, and an untouched socket in a driver run on Linux reports `TCP_KEEPCOUNT` 9.
  - fact: The number comes from the Javadoc of `jdk.net.ExtendedSocketOptions.TCP_KEEPCOUNT` (JDK 25): "is typically 8".
- Proposed solution: Drop the number and keep `system dependent`, or name the systems it holds for, in both the Javadoc and the description string.
- Retest: Neither text of `TCP_KEEP_ALIVE_COUNT` gives 8 as the typical default without naming the system.

### F19 nit: `ClassUtils.forName` with `ClassLoaderStrategy.DRIVER` is given the platform class loader as the driver's; call `Class.forName(name, false, loader)` instead (architecture)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: A reader of the call has to work out that no driver class loader is involved.
- Evidence:
  - fact: Javadoc of `ClassUtils.forName`: "Loads a class named by a connection property", with `@param driverClassLoader the driver's own classloader`.
  - fact: `config/forbidden-apis/forbidden-apis.txt:21` allows this: "Use ClassUtils.forName(...) for user classes, or Class.forName(name, initialize, classLoader) with an explicit classloader".
  - fact: With that call in place of `ClassUtils.forName`, the class compiles, and count, idle, and interval are still set and read on JDK 25.
- Proposed solution: The imports of `ClassUtils` and `ClassLoaderStrategy` go with it.
- Retest: The lookup does not pass the platform class loader as a driver class loader, and still loads `jdk.net.ExtendedSocketOptions` through the platform class loader.

### F20 nit: The accessor repeats the same three methods for each option, in an interface and two implementations, although only the option differs (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:39-52` · Confidence: high

- Problem: The change declares 27 methods where a parameter for the option would do.
- Evidence:
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:39-82` already forwards every method to `getIntegerSocketOption(<name>)`.
  - fact: Only the two `implements` clauses use the type `ExtendedSocketOptionAccessor`; every caller uses `ExtendedSocketOptionAccessorImpl.INSTANCE`.
- Proposed solution: Keep one `set` that takes the option (an enum constant or its name). After F22, no driver code reads the options or asks for support, so one `get` and one support check stay only if the tests need them.
- Retest: The accessor has no per-option copies of the same method, the driver still sets count, idle, and interval, and the tests still check all three values.

## Class C2: The option lookup keeps only the text of its failure

Root cause: `createIntegerSocketOption` reduces the lookup exception to `e.getMessage()`, a nullable string that loses the exception type.

### F10 minor: The lookup-failure message repeats the class name instead of saying that the class was not found (naive-reader)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:99-101` · Confidence: high

- Problem: In a runtime image built without the `jdk.net` module, the text blames the JDK, and the detail in angle brackets gives the user nothing to act on.
- Evidence:
  - fact: Rendered on JDK 25 with a `--limit-modules` list that leaves out `jdk.net`: `jdk.net.ExtendedSocketOptions#TCP_KEEPCOUNT seems to be unsupported by the current JDK. Its lookup failed with message <jdk.net.ExtendedSocketOptions>.`
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:100` keeps only `e.getMessage()`, which for `ClassNotFoundException` is the class name.
- Proposed solution: Keep the lookup exception itself instead of its message, name it in the text, and set it as the cause. The message would then read:
  
  `jdk.net.ExtendedSocketOptions#TCP_KEEPCOUNT is not available in this Java runtime: java.lang.ClassNotFoundException: jdk.net.ExtendedSocketOptions. The option needs Java 11 or later with the jdk.net module.`
- Retest: On a runtime without the `jdk.net` module, the reported exception or its cause shows that the class was not found; where the class exists without the field, it shows that the field was not found.

### F21 nit: The error branch for a missing `lookupFailureMessage` can never run (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:129-142` · Confidence: medium

- Evidence:
  - fact: `socketOption` is null only when `createIntegerSocketOption` caught an exception and passed `e.getMessage()` (`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:99-100`).
  - inference: The `ClassNotFoundException`, `NoSuchFieldException`, and `IllegalAccessException` that the JDK throws for these calls carry a message, so `lookupFailureMessage` is not null there.
- Proposed solution: Keeping the exception itself, as F10 proposes, removes the nullable message and this branch. If F10 is deferred, this is deferred with it.
- Retest: `setValue` has one message for an option that the lookup did not find, and it still carries the lookup failure.

## Held until the code is settled

### F17 minor: Squash the fix-up commits before the merge: nine of the twelve non-merge commits rename, restyle, or repair what this branch adds (change-description)

no line · Confidence: high

- Problem: If the branch commits are kept, subjects such as `Fix styleCheck issues` (twice) and `Fix class cast exception related to jdk.net.ExtendedSocketOptions` land as fixes of defects no release had, and `git bisect` can stop on them.
- Evidence:
  - fact: The nine: fc2f7970, 25a8c1bc, d63aaf93, a09bb956, 0093e2ef, 802afaf2, 577c8ec0, dd8af967, 1d9b3a8f. For example, 577c8ec0 removes the import that 802afaf2 added.
  - fact: `CONTRIBUTING.md`, *Git Commit Guidelines*, asks for `<type>: <subject>`, and: "The body should include the motivation for the change and contrast this with previous behavior." None of the twelve commits has a type or a body.
  - inference: Of the last 40 first-parent commits on the target, 35 are single-parent commits without a `(#n)` suffix and 5 have one, so a merge does not always squash.
- Proposed solution: Reduce the branch to one commit, or a few that each stand alone, rebased on the target. Follow the format of `CONTRIBUTING.md`, for example `feat: add tcpKeepAliveCount, tcpKeepAliveIdle and tcpKeepAliveInterval`, with a body that gives the motivation and the issue.
- Retest: No commit in the branch only repairs, restyles, or renames what an earlier commit in the branch added, and each message has the `<type>: <subject>` header and a body with the motivation.
