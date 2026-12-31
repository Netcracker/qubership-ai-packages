# Review ledger: Allow setting of KeepAlive options in JDBC driver

 · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (2 major, 14 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 461 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not in the read-gap pass; not read: 118 of 405 lines (29%), scanned only: 0, shards/unread.md), security (group-2, profile medium, read-gap pass over its unread lines; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium, read-gap pass over its unread lines; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium, not in the read-gap pass; not read: 14 of 405 lines (3%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium, not in the read-gap pass; not read: 223 of 405 lines (55%), scanned only: 0, shards/unread.md), measurements (coverage and mutation ran; lower bounds, since server-backed tests failed without a PostgreSQL server and the java11 source set was not mutated), family-sweep (swept D1 (per-socket option support), root-cause finding F1); skipped: helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: No PostgreSQL server was available, so nothing was checked against a real server, and Java 8, Windows, macOS and OSGi behavior was not run

## Class C1: Option support is decided from the JDK, not the socket

Root cause: Whether an extended option is available is taken from the JDK declaring the constant instead of asked of the socket at hand; F1's per-socket check in the accessor computes it.

### F1 major: On Java 11+, the reconnect in PGStream's copy constructor reads the extended keep-alive options unconditionally, so a connection through a socket that lacks them now fails even with no tcpKeepAlive* property set (correctness, compatibility, reliability, least-surprise, architecture)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` · Confidence: high

- Problem: It happens with a socketFactory whose sockets do not support the TCP_KEEP* options, when the driver reconnects: the server answers SSLRequest with an error, or GSS authentication fails under gssEncMode=prefer. Users who set nothing new connected before this change. The same missing check makes isTcpKeep*Supported() answer true for such a socket.
- Evidence:
  - fact: `PGStream.java:159-161` calls `getTcpKeepCount`, `getTcpKeepIdle` and `getTcpKeepInterval` on the old socket unconditionally; the surrounding handler at `PGStream.java:164` catches only `SocketException`.
  - fact: The Java 11 `getValue` (`ExtendedSocketOptionAccessorImpl.java:121-125`) returns null only when the JDK field was not found; otherwise it calls `socket.getOption` without asking whether this socket supports the option.
  - fact: Run on JDK 25 with a socketFactory over a `SocketImpl` that implements only the classic options, no tcpKeepAlive* property, and a fake server answering `E` to SSLRequest: `PSQLException: Something unusual has occurred ...`, cause `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`.
  - inference: A JDK and operating system pair that declares the fields but does not support them on the platform's own sockets would fail the same way with the default socket factory.
  - fact: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` (getValue) returns null only when the field lookup failed, and `:146-148` (isSupported) is `return socketOption != null;`. The Java 8 accessor (`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:23-65`) answers false and null, which is right.
  - fact: A socket over a SocketImpl with only the classic options throws UnsupportedOperationException from getOption(TCP_KEEPIDLE) on JDK 11, 17, 21 and 25.
  - fact: On JDK 11, `Socket.supportedOptions()` reuses the first answer for every Socket: after a classic-only socket is asked first, a default socket reports no TCP_KEEPIDLE although getOption returns 7200; in the other order the classic-only socket reports that it has it. JDK 17, 21 and 25 answer per socket.
- Reproducer:

  ```java
  // socketFactory returns new Socket(impl) {}, where impl extends SocketImpl and
  // handles only the classic java.net.SocketOptions. No tcpKeepAlive* property is set.
  // The server answers 'E' to SSLRequest.
  new Driver().connect(url, props);
  // current:  PSQLException, cause UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported
  // expected: the driver reconnects in plain text
  ```

- Proposed solution: Decide support from the socket at hand, in one place in the accessor: SocketOptionReference reads the option from that socket and treats UnsupportedOperationException as unsupported. getValue then returns null, and isTcpKeep*Supported takes the Socket and answers from the same read. `Socket.supportedOptions()` alone is not enough while Java 11 is supported. Sites: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121` (getValue); `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146` (isSupported, reached from :41, :56, :71); `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159` (the reconnect's reads at 159-161, which then need no check of their own); `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:23` (Java 8: isSupported at 23, 38, 53 and getters at 33, 48, 63 are already right and only take the new signature).
- Retest: On JDK 11 and on JDK 17+, with no tcpKeepAlive* property: a socket whose getOption/setOption throw UnsupportedOperationException for TCP_KEEP*, and separately one that does so only for TCP_KEEPIDLE, both get past the reconnect after an `E` reply to SSLRequest and after a failed GSS authentication under gssEncMode=prefer, whether or not a default socket was queried earlier in that JVM.

### F9 minor: `isTcpKeep*Supported()` reports whether the JDK declares the constant, not whether the socket supports the option (architecture)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:145-148` · Confidence: high

- Problem: ExtendedSocketOptions declares the constants on every Java 11+ platform, including for sockets where setOption throws. The tests guard on this answer, so there they would call the setter and fail instead of skipping.
- Evidence:
  - fact: `createIntegerSocketOption` only reads the static field, and `isSupported()` returns `socketOption != null`.
  - fact: A socket over a SocketImpl with only the classic options throws UnsupportedOperationException from getOption(TCP_KEEPIDLE) on JDK 11, 17, 21 and 25, while `isTcpKeepIdleSupported()` is `return socketOption != null;` and so answers true. The methods are called only from `ConnectionTest.java`.
  - inference: A platform whose JDK declares the constants without implementing them would fail `ConnectionTest.pGStreamSettings` and `socketSettings`.
- Proposed solution: Covered by the per-socket support check that F1 asks for: the support answer has to take the socket. If F1 is fixed without such a check or deferred, this is deferred with it.
- Retest: On JDK 11 and on JDK 17+, in one JVM and in both orders: for a socket whose getOption(TCP_KEEPIDLE) throws UnsupportedOperationException the support check used for it returns false, and for a default Linux socket it returns true.

### F10 minor: ExtendedSocketOptionAccessor does not document that is...Supported() reports only that the JDK declares the option, nor when the getters return null and the setters throw. (comments)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19-28` · Confidence: high

- Problem: A caller can read true as "this socket accepts the option", while get and set can still throw UnsupportedOperationException.
- Evidence:
  - fact: The interface methods (`ExtendedSocketOptionAccessor.java:21-40`) have no doc comment.
  - fact: The Java 11 `isSupported()` is `return socketOption != null;`, and `getValue` calls `socket.getOption` unguarded when the field exists.
- Proposed solution: Document on the interface the contract that F1's per-socket check settles: what "supported" covers, when the getters return null, and when get and set throw. If F1 is deferred, this is deferred with it.
- Retest: The interface documents the null return and the unsupported-socket behavior, matching both implementations.

## Findings without a class

### F19 major: The reconnect writes the old socket's system-default keep-alive values back to the new socket, so it fails where the operating system's default is above what setsockopt accepts (architecture)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` · Confidence: high

- Problem: It needs no tcpKeepAlive* property and an ordinary JDK socket: on Linux with, for example, net.ipv4.tcp_keepalive_time=86400, a connection that has to reconnect (an error reply to SSLRequest, or a failed GSS authentication under gssEncMode=prefer) now fails. Checking whether the socket supports the option does not help, because it does.
- Evidence:
  - fact: `PGStream.java:159-161` reads the three options from the old socket whether or not the user set them, and `:182-190` sets each non-null value on the new one.
  - fact: Run with the driver jar built at the head on JDK 11, in a network namespace with tcp_keepalive_time=86400, no tcpKeepAlive* property, gssEncMode=disable, and a fake server answering `E` to SSLRequest: `The connection attempt failed.`, cause `SocketException: Invalid argument` from `setTcpKeepIdle` at `PGStream.java:186`. With 7200 the reconnect gets past this point.
  - fact: On JDK 11 and 25, getOption on a new socket returns 86400 (TCP_KEEPIDLE), 200 (TCP_KEEPCOUNT) and 40000 (TCP_KEEPINTERVAL) when the Linux sysctls are set to those values, and setOption of the same value throws `SocketException: Invalid argument` for each.
- Reproducer:

  ```bash
  # Linux; no tcpKeepAlive* property; the server answers 'E' to SSLRequest
  unshare -Urn sh -c 'ip link set lo up; echo 86400 > /proc/sys/net/ipv4/tcp_keepalive_time; <connect>'
  # current:  The connection attempt failed. (SocketException: Invalid argument)
  # expected: the driver reconnects in plain text
  ```

- Proposed solution: A reconnect must not write a keep-alive option the user did not configure. The copy constructor cannot tell a configured value from a system default by reading the socket, so the configured values have to travel with the stream to the new socket.
- Retest: With no tcpKeepAlive* property, the reconnect after an `E` reply to SSLRequest succeeds with tcp_keepalive_time=86400, and also with tcp_keepalive_probes=200; with tcpKeepAliveIdle=900 configured on such a system, the reconnected socket has TCP_KEEPIDLE 900.

### F3 minor: The GSS 'E' fallback reconnects with a fresh PGStream, so the configured tcpKeepAlive* options are silently lost (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: It happens with gssEncMode=prefer against a server or proxy that answers GSSENCRequest with an error. tcpKeepAlive and the other socket settings were already dropped on this path; the three new properties now are too.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:617-620` calls `pgStream.close()` and returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`; the options set at lines 234-254 are not applied again.
  - fact: Run at head with gssEncMode=prefer, tcpKeepAlive=true, tcpKeepAliveIdle=900 and a server answering `E`: the second socket has SO_KEEPALIVE false and TCP_KEEPIDLE 7200. With the change above it has true and 900.
  - fact: At the merge base the path already dropped tcpKeepAlive; the three tcpKeepAlive* properties did not exist there.
- Proposed solution: Return `new PGStream(pgStream, connectTimeout)` here, as the other fallbacks do, and remove the preceding `pgStream.close()`: the copy constructor closes the old stream itself, after reading its settings. Until the copy constructor stops reading unsupported options (F1) and writing the system's own values back (F19), this also exposes this path to those failures.
- Retest: With gssEncMode=prefer, tcpKeepAlive=true, tcpKeepAliveIdle=900 and a server answering `E` to GSSENCRequest, the final socket has SO_KEEPALIVE true and TCP_KEEPIDLE 900.

### F4 minor: tcpKeepAliveCount, tcpKeepAliveIdle and tcpKeepAliveInterval have no effect unless tcpKeepAlive=true, and neither the driver nor the documentation says so (formats, naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250` · Confidence: high

- Problem: tcpKeepAlive defaults to false, so a user who sets only tcpKeepAliveIdle=30 gets no probes and no warning, and believes dead connections will be detected.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:234-250` sets SO_KEEPALIVE from tcpKeepAlive (default "false") and applies the three options independently of it.
  - fact: Run with only tcpKeepAliveIdle=30: the connection's socket has SO_KEEPALIVE false and TCP_KEEPIDLE 30.
  - fact: The descriptions in `PGProperty.java:916-938`, `README.md:131-133` and `docs/content/documentation/use.md:328-335` do not mention tcpKeepAlive.
- Reproducer:

  ```text
  jdbc:postgresql://host/db?tcpKeepAliveIdle=30
  # current:  connects with SO_KEEPALIVE=false, no probes, no message
  # expected: keep-alive on, or the dependency on tcpKeepAlive=true stated
  ```

- Proposed solution: State the dependency in the three property descriptions, their Javadoc, the README rows and use.md. Optionally also log a warning, for tcpKeepAliveIdle=30 alone: `Connection property tcpKeepAliveIdle has no effect because tcpKeepAlive is false. Set tcpKeepAlive=true to send keep-alive probes.` Turning keep-alive on automatically is the other choice, but it must not override an explicit tcpKeepAlive=false.
- Retest: Each of the three properties' descriptions in PGProperty, README.md and use.md states that tcpKeepAlive=true is needed, or a connection with only tcpKeepAliveIdle set has SO_KEEPALIVE on.

### F5 minor: The keep-alive tests cannot detect a broken JDK option lookup on their own, because each option assertion is guarded by the lookup's own isTcpKeep*Supported() answer (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Problem: A wrong option name or class loader makes both tests set and assert nothing about the three options. Only the randomly chosen keep_alive CI rows, which pass the properties as system properties, would still fail.
- Evidence:
  - fact: `ConnectionTest.java:580-588` sets each property, and `:599-607` asserts it, only `if (ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeep...Supported())`; `pGStreamSettings` does the same. `isSupported()` is `return socketOption != null;`.
  - fact: Run: with the three constants in the Java 11 accessor renamed to `NO_SUCH_*`, `./gradlew :postgresql:test --tests org.postgresql.test.jdbc2.ConnectionTest.socketSettings --tests org.postgresql.test.jdbc2.ConnectionTest.pGStreamSettings` passed both (Linux, JDK 25, stub server).
  - fact: `matrix.mjs:535-536` passes `-DtcpKeepAliveCount=9` and the others on keep_alive rows with Java 11+.
- Reproducer:

  ```java
  // Linux, Java 11+: must not depend on the accessor's own answer
  assertTrue(ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeepCountSupported());
  // today, with TCP_KEEPCOUNT renamed to "NO_SUCH_COUNT": both tests pass
  // expected: a failing test
  ```

- Proposed solution: Make the expectation that the options are supported independent of the accessor: on a platform and JDK known to have them (Linux, Java 11+), the test requires support and asserts the three values unconditionally; elsewhere it is skipped visibly (assumption), not passed.
- Retest: With the option names in the Java 11 accessor misspelled and no tcpKeepAlive* system property, at least one test fails on Linux with JDK 11+.

### F7 minor: No test sets a keep-alive value through the data source, so setTcpKeepAlive{Count,Idle,Interval} and their getters can be broken with the suite green (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-916` · Confidence: high

- Problem: A setter that drops the value or a getter that returns a wrong number would leave DataSource users silently without the tuning.
- Evidence:
  - fact: PIT: removing the PGProperty::setInteger call survived in all three setters (BaseDataSource.java:906, 927, 948), and replacing the getter result with 0 survived in all three getters (:915, :936, :957); each is reached only by PGPropertyTest.dataSourceProperties.
  - fact: PGPropertyTest.dataSourceProperties only reads the default (null) and writes it back; PGProperty.setInteger's non-null branch (PGProperty.java:1106) is not executed (coverage report).
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setTcpKeepAliveCount(7);
  assertEquals(7, ds.getTcpKeepAliveCount()); // no test does this today
  ds.setTcpKeepAliveCount(null);
  assertNull(ds.getTcpKeepAliveCount());
  // same for Idle and Interval, with different values
  ```

- Proposed solution: Add a server-free test that sets a distinct value on each of the three data source properties and reads it back (and through the connection properties or URL), plus null removing it.
- Retest: A test exists that fails when any of the three setters drops its value or any getter returns another number.

### F13 minor: No comment explains why the option is looked up by reflection through the platform class loader, so a maintainer can simplify it back and reintroduce the OSGi failure. (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:90-97` · Confidence: high

- Problem: In the java11 source set a direct reference to jdk.net.ExtendedSocketOptions.TCP_KEEPCOUNT looks like the obvious code, and passing ClassLoader.getPlatformClassLoader() as the "driverClassLoader" argument looks like a mistake.
- Evidence:
  - fact: `ExtendedSocketOptionAccessorImpl.java:93-95` passes `ClassLoaderStrategy.DRIVER` with `ClassLoader.getPlatformClassLoader()` as `driverClassLoader`.
  - fact: The reason appears only in commit subjects: "Fix OSGI related class loader issue" (1d9b3a8f) and "Fix class cast exception related to jdk.net.ExtendedSocketOptions" (802afaf2).
- Proposed solution: Add a comment that states the constraint: what fails with a direct reference or with the driver's class loader.
- Retest: The lookup carries a comment naming why it is reflective and why it uses the platform class loader.

### F14 minor: The change adds three user-settable connection properties but no CHANGELOG.md entry. (change-description)

no line · Confidence: high

- Evidence:
  - fact: git diff of the range does not touch CHANGELOG.md; earlier feature commits do, for example 298dc362 (classLoaderStrategy) and bab4cb85 (connectExecutor).
- Proposed solution: Add an entry that names tcpKeepAliveCount, tcpKeepAliveIdle and tcpKeepAliveInterval, the Java 11 requirement, and the failure where unsupported.
- Retest: CHANGELOG.md has an entry naming the three properties and their requirement.

### F16 nit: The new public method PGProperty.setInteger does not document that a null value removes the property. (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:1096-1102` · Confidence: high

- Evidence:
  - fact: PGProperty.java:1102-1108 calls properties.remove(name) for null; the Javadoc says "Set the value for this connection parameter" and "@param value value for this connection parameter".
- Proposed solution: State on @param value that null removes the property.
- Retest: The Javadoc of setInteger(Properties, Integer) states what null does.

### F17 nit: The Java 11 accessor keeps a concurrent map, a generic holder class, and two failure constructors to look up three constants (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:84-149` · Confidence: high

- Problem: Readers follow lazy caching and two nullable states for a fixed set of three options. Three `static final @Nullable SocketOption<Integer>` fields, looked up once, hold the same information and keep the reflective, jdk.net-optional lookup.
- Evidence:
  - fact: The map has exactly the three keys `TCP_KEEPCOUNT`, `TCP_KEEPIDLE`, `TCP_KEEPINTERVAL`.
  - fact: `lookupFailureMessage == null` with `socketOption == null` happens only if the caught exception has no message, so the first `String.format` branch is all but unreachable.
  - fact: The `isTcpKeep*Supported` methods are called only from ConnectionTest.java.
- Proposed solution: Replace the map and `SocketOptionReference` with three constants and one private get and set helper.
- Retest: The accessor holds the three looked-up options without a lazily filled map, keeps the reflective lookup, and behaves as before.

### F18 nit: A Java 8 CI job is named `keep_alive` although none of the keep-alive arguments are passed to it (result-fidelity)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Evidence:
  - fact: matrix.mjs:236 titles the job `keep_alive` whenever the axis value is `yes`; line 535 adds the arguments, `-DtcpKeepAlive=true` included, only when `java_version >= 11`.
- Proposed solution: Pass `-DtcpKeepAlive=true` on every Java version and gate only the three tuning properties, or title the job by what it passes.
- Retest: On a Java 8 row with keep_alive=yes, either -DtcpKeepAlive=true is passed or the job name does not say keep_alive.

## Class C2: No decided outcome where an option cannot be applied

Root cause: The change does not define what a configured keep-alive value does when the runtime, socket or operating system cannot apply it.

### F2 minor: A tcpKeepAlive* value that the JDK, socket, or operating system cannot apply fails the connection with an error that does not name the property (correctness, telemetry, naive-reader, least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: On Java 8, or on a socket without the option, the user's own setting is reported as a driver bug to report. A value the operating system rejects, such as 0, gives only `The connection attempt failed.`, and no documentation states the accepted range.
- Evidence:
  - fact: Run with the Java 8 accessor and tcpKeepAliveIdle=30: `Something unusual has occurred to cause the driver to fail. Please report this exception.`, cause `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`. `Driver.java:325-328` wraps unexpected exceptions in that message.
  - fact: Run on JDK 25 on Linux: tcpKeepAliveIdle=0 and tcpKeepAliveCount=200 each give `The connection attempt failed.`, cause `SocketException: Invalid argument`.
  - fact: The Java 11 text at `ExtendedSocketOptionAccessorImpl.java:137`, `%s#%s seems to be unsupported by the current JDK. Its lookup failed with message <%s>.`, names the JDK field, not the connection property.
- Reproducer:

  ```java
  props.setProperty("tcpKeepAliveIdle", "30"); // on Java 8
  DriverManager.getConnection(url, props);
  // current:  "Something unusual has occurred ... Please report this exception."
  // expected: an outcome that names tcpKeepAliveIdle
  ```

- Proposed solution: Fail with a PSQLException (INVALID_PARAMETER_VALUE) that names the property, the value and what to do. For tcpKeepAliveIdle=30 where unsupported:
  
  `Cannot apply connection property tcpKeepAliveIdle=30: this Java runtime or socket does not support TCP_KEEPIDLE, which needs Java 11 or later and platform support. Remove tcpKeepAliveIdle to use the system default.`
  
  For tcpKeepAliveIdle=0:
  
  `Cannot apply connection property tcpKeepAliveIdle=0: the socket rejected the value (Invalid argument). Use a value the operating system accepts, or remove tcpKeepAliveIdle to use the system default.`
- Retest: On Java 8 with tcpKeepAliveInterval=1, and on Java 11+ with tcpKeepAliveIdle=0, the connection fails with an SQLException that names the property (or succeeds with a logged warning that names it).

### F8 minor: The property docs say only that the options are supported from JDK 11, not that setting one where unsupported fails the connection, or what leaving it unset means (naive-reader, docs-pages)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938` · Confidence: high

- Problem: A reader expects a tuning option to be ignored where unsupported and may put it in a URL shared with Java 8 deployments, where every connection then fails.
- Evidence:
  - fact: `PGProperty.java:916-938`, `README.md:131-133` and `use.md:328-335` say "Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available" and give no outcome otherwise.
  - fact: The Java 8 accessor throws `UnsupportedOperationException` from each setter, and `ConnectionFactoryImpl.java:237-250` does not catch it.
  - fact: `README.md` and `use.md` give the default as `null` without saying that the system's setting then applies.
- Proposed solution: In the property descriptions, README and use.md, say what happens when the property is set and the Java version, platform or socket lacks the option (it follows the outcome chosen in F2; document the current failure if that is deferred), and in README and use.md that unset leaves the operating system's value.
- Retest: The documentation of each property states the outcome on an unsupported runtime, matching what a connection does there, and what unset means.

### F11 minor: Nothing tests what happens when a tcpKeepAlive* property is set where the option is unavailable (Java 8 or an unsupported platform) (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-144` · Confidence: high

- Evidence:
  - fact: Coverage: the Java 8 ExtendedSocketOptionAccessorImpl has 0/10 lines executed; the Java 11 class's unsupported branch (:129-142) is reached by no test even with a server on a supporting platform, since ConnectionTest skips unsupported options.
  - fact: matrix.mjs:535 passes the properties only when v.java_version >= 11.
- Proposed solution: Test the unsupported path (the Java 8 accessor directly, or a connection on Java 8), asserting the outcome chosen in F2; if F2 is deferred, this is deferred with it.
- Retest: A test fails if setting a property where unsupported stops producing the documented outcome.

## Class C3: Non-integer values in the data source getters

Root cause: The new getters swallow the parse error without a stated contract.

### F6 minor: The new BaseDataSource getters return null, the value for unset, when the property is not an integer, and their Javadoc names neither case (least-surprise, naive-reader)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-919` · Confidence: high

- Problem: After setProperty("tcpKeepAliveCount", "5s"), the getter reports that nothing is configured while connecting fails. The idle and interval getters do the same.
- Evidence:
  - fact: `BaseDataSource.java:913-919`, `934-940` and `955-961` catch `PSQLException` and return null; the `@return` lines say only, for example, "the maximum number of keep-alive probes to be sent".
  - fact: Other integer getters in the class, such as `getLoginTimeout` and `getReceiveBufferSize`, use `getIntNoCheck`, which lets `NumberFormatException` propagate.
- Proposed solution: Report an unparsable value from the three getters, as the sibling integer getters do; if null is intended, say on each @return that it means unset or not an integer.
- Retest: After setting tcpKeepAliveIdle to "abc", getTcpKeepAliveIdle() reports the error, or its @return states that it returns null for a non-integer and for unset.

### F12 minor: No test covers a non-integer tcpKeepAlive* value, neither the failed connection nor the data source getter returning null (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:913-919` · Confidence: high

- Evidence:
  - fact: The catch blocks at BaseDataSource.java:916-917, 937-938, 958-959 are not executed (coverage report); no test sets a non-integer value for any of the three properties.
- Proposed solution: Add the non-integer case for the three properties: the connection is refused with INVALID_PARAMETER_VALUE, and the getter gives what F6 settles on (if F6 is deferred, assert only the connection error).
- Retest: A test sets tcpKeepAliveIdle=abc and asserts the specified outcome on connect and from the getter.

## Held until the code is settled

### F15 minor: Squash the 17 commits into one whose message follows CONTRIBUTING.md and says what users get (change-description)

no line · Confidence: high

- Problem: git log would otherwise keep fixup and merge commits, and no record of the three property names, the Java 11 requirement, or what happens where unsupported.
- Evidence:
  - fact: The range holds two commits titled "Fix styleCheck issues", "Undo README.md formatting", other fixups and five merges; none has a body apart from conflict lists. None of the base's last 40 first-parent commits is a merge.
  - fact: `CONTRIBUTING.md:426-448` asks for `<type>: <subject>` and a body that "should include the motivation for the change and contrast this with previous behavior".
- Proposed solution: Rebase onto master and squash into one commit (or a few self-contained ones), with a `feat:` header and a body naming the problem, the three properties, the tcpKeepAlive=true and Java 11 conditions, and the behavior where unsupported.
- Retest: The branch has no merge or fixup commits, and the landing commit's message names the three properties and their conditions.
