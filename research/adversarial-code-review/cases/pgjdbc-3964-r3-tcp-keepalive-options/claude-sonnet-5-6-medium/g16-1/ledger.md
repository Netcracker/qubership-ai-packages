# Review ledger: Allow setting of KeepAlive options in JDBC driver

/var/tmp/eval-247/tmp/tmp.nTbMGaHdBr/repo · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (5 major, 12 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 461 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 93 of 405 lines (23%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 79 of 405 lines (20%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium; read-gap pass done; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 14 of 405 lines (3%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 157 of 405 lines (39%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage and mutation on :postgresql; mutation narrowed to the tests that exercise the change), family-sweep (FM1 (keep-alive option support) swept, root-cause finding F1); skipped: helm-charts (the change touches no Helm chart), agent-instructions (the change touches no instruction or decision record file); failed: none
Not checked: Nothing was run on JDK 8, Windows, or macOS, and the CI matrix with its new keep_alive axis was not run, so behavior there comes from reading the driver and JDK sources; The security check did not read the declarations of the three new connection properties, the new integer property setter, or the accessor interface; The text of issue 2487 was not available, so the change was judged against its commit messages alone

## Class C1: Keep-alive support is inferred from a JDK field

Root cause: The driver treats an option as supported when `jdk.net.ExtendedSocketOptions` declares it, without asking the socket; F1 carries the per-socket check.

### F1 major: On Java 11+, the SSL and GSS reconnect throws UnsupportedOperationException on a socket without TCP_KEEP* support, even when no keep-alive property is set (compatibility,correctness,reliability,architecture)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` · Confidence: high

- Problem: A fallback that worked before now fails the connection, for example with a custom `socketFactory` whose `SocketImpl` has only the standard options. `isSupported()` tests the same field, so the test guards treat such an option as supported too.
- Evidence:
  - fact: `PGStream.java:159-161` calls `getTcpKeepCount`, `getTcpKeepIdle`, and `getTcpKeepInterval` unconditionally, and the surrounding `catch ( SocketException ex )` does not catch `UnsupportedOperationException`. `getValue` returns null only when the `jdk.net.ExtendedSocketOptions` field lookup failed (`ExtendedSocketOptionAccessorImpl.java:122-125`).
  - fact: JDK 25 `java.net.Socket#getOption`: "@throws UnsupportedOperationException if the socket does not support the option".
  - fact: A run with a `socketFactory` whose `SocketImpl` does not override `getOption(SocketOption)`, `sslmode=prefer`, a server answering SSLRequest with 'E', and no `tcpKeepAlive*` property fails at the head with `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`. The base reaches the reconnected startup.
  - fact: `ExtendedSocketOptionAccessorImpl.java:122`, `:129`, and `:147` (java11) test only `socketOption == null`, that is, whether the lookup found the static field. On JDK 17, 21, and 25, a `Socket` over a `SocketImpl` with only the standard options gets `isTcpKeep*Supported()` true and `UnsupportedOperationException` from the option call.
  - fact: `socket.supportedOptions()` is not a per-socket answer on JDK 11: `java/net/Socket.java:1810-1838` caches the set in a static field. In a run on JDK 11, after `new Socket().supportedOptions()`, a socket over a bare `SocketImpl` lists TCP_KEEPIDLE while `getOption` throws `UnsupportedOperationException`; asked first, the bare socket makes `new Socket()` list no TCP_KEEPIDLE. `getOption` throws for the bare socket on both JDK 11 and 17.
  - inference: JDK 11 declares the fields on every OS but has a platform implementation for SunOS, Linux, and macOS only, so the default socket on Windows would likely fail the same way. No Windows run was made.
- Reproducer:

  ```java
  // socketFactory: new Socket(impl) {}, where impl does not override getOption(SocketOption)
  // sslmode=prefer, server answers 'E' to SSLRequest, no tcpKeepAlive* property
  // current:  UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported (from PGStream.<init>)
  // expected: the driver reconnects without SSL, as at the base
  ```

- Proposed solution: Decide support per socket in `SocketOptionReference` (java11): call `socket.getOption(option)` and treat `UnsupportedOperationException` as unsupported. `getValue` then returns null for such a socket, `isSupported` takes the socket and asks the same way, and `setValue` keeps failing for a configured value. Do not use `supportedOptions()`, which JDK 11 answers once for all sockets. The Java 8 class keeps answering unsupported. `pGStreamSettings` then guards on its connection's socket, and `socketSettings`, which chooses properties before connecting, on a new `Socket`. The matrix cannot ask a socket, so it has to stop passing `-DtcpKeepAlive*` on Windows with Java 11.
  
  Sites to change: `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121-126` (`getValue`, which `PGStream.java:159-161` calls) and `:146-148` (`isSupported`), `.github/workflows/matrix.mjs:535`, and `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:547-570` and `:580-606`. `setValue`, the Java 8 class, and `ConnectionFactoryImpl.tryConnect` already behave correctly.
  
  The fix of F22 would stop the reconnect from reading the options, which also removes this failure; the guards and the matrix would still need the per-socket answer.
- Retest: With a socket whose `getOption` throws `UnsupportedOperationException` for TCP_KEEPCOUNT, TCP_KEEPIDLE, and TCP_KEEPINTERVAL, and no `tcpKeepAlive*` property, a server answering SSLRequest with 'E' gets a reconnect that reaches the startup exchange, on JDK 11 also after `supportedOptions()` was called on another `Socket`. The same holds for the reconnect after a failed GSS encryption attempt under `gssEncMode=prefer` (`ConnectionFactoryImpl.java:651`). A default socket on Linux still keeps its configured values across the reconnect.

### F3 major: On Windows with Java 11, the keep_alive CI jobs would fail: every test connection gets the keep-alive options, and isTcpKeep*Supported() answers true although the JDK cannot set them (change-reach,correctness)

`.github/workflows/matrix.mjs:535-537` · Confidence: medium

- Evidence:
  - fact: `matrix.mjs:535` gates only on `v.keep_alive === 'yes' && v.java_version >= 11`; no rule keeps such a job off `windows-latest`, and `java_version` includes '11'. `TestUtil.mergeDefaultProperties` turns the system properties into connection properties.
  - fact: JDK 11.0.33 `jdk.net.ExtendedSocketOptions`, `PlatformSocketOptions.newInstance`, picks an implementation for "SunOS", "Linux", and names starting with "Mac" only; JDK 17 adds "Windows".
  - fact: `isSupported()` is `return socketOption != null;` (`ExtendedSocketOptionAccessorImpl.java:146-148`), and the field exists on every platform. `ConnectionTest.pGStreamSettings` and `socketSettings` use it as their guard.
  - inference: On that combination `setOption` would throw `UnsupportedOperationException`, so every test connection and both tests would fail. No Windows run was made.
- Proposed solution: Fixed by F1, whose per-socket check the test guards then use and whose list of sites includes the matrix condition. If F1 is deferred, this is deferred with it, or the change stops passing `-DtcpKeepAlive*` on Windows with Java 11.
- Retest: A run with os=windows-latest, java_version=11, keep_alive=yes passes; and for a socket whose `getOption` throws `UnsupportedOperationException` for TCP_KEEPIDLE, the guard the tests use answers false, on JDK 11 also after `supportedOptions()` was called on another `Socket`. The same for TCP_KEEPCOUNT and TCP_KEEPINTERVAL.

## Findings without a class

### F2 major: The reconnect after a GSSENCRequest error reply drops the new keep-alive count, idle, and interval settings (correctness,change-reach,architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` against a server or proxy that answers 'E', the session runs with the operating system's values and reports nothing.
- Evidence:
  - fact: `tryConnect` applies the settings to the first stream only (`ConnectionFactoryImpl.java:233-250`). The 'E' case closes it and returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)` (`:617-620`); afterwards only the network timeout is set again.
  - fact: A run with `gssEncMode=prefer&tcpKeepAlive=true&tcpKeepAliveIdle=30` and a server answering 'E': the first socket has SO_KEEPALIVE=true and TCP_KEEPIDLE=30, the replacement has SO_KEEPALIVE=false and TCP_KEEPIDLE=7200.
  - fact: `tcpKeepAlive` and `tcpNoDelay` were already dropped on this path at the base; the three new properties are lost the same way.
  - fact: With `pgStream.close()` removed and the case returning `new PGStream(pgStream, connectTimeout)`, the same run on JDK 25 gives SO_KEEPALIVE=true and TCP_KEEPIDLE=30 on both sockets.
- Reproducer:

  ```java
  // server answers 'E' to GSSENCRequest
  // gssEncMode=prefer&tcpKeepAlive=true&tcpKeepAliveIdle=30
  // current:  reconnected socket: SO_KEEPALIVE=false, TCP_KEEPIDLE=7200
  // expected: SO_KEEPALIVE=true,  TCP_KEEPIDLE=30
  ```

- Proposed solution: Remove `pgStream.close()` in this case and return `new PGStream(pgStream, connectTimeout)`, as the other reconnect paths do. The copy constructor closes the old stream itself; closing first makes it read a closed socket and fall back to 1024-byte buffers and keep-alive off. It also needs the fix of F1: without it, this path starts throwing on sockets that lack the options, even for users who set none. It needs the fix of F22 too: the copy constructor would otherwise set the OS values it read back, which fails on hosts whose keep-alive sysctl is above the per-socket limit. Where F22 keeps the configured values on `PGStream`, `tryConnect` has to record them there so that this copy carries them.
- Retest: With `gssEncMode=prefer`, `tcpKeepAlive=true`, count, idle, and interval set, and a server answering 'E' to GSSENCRequest, the socket that sends the startup packet has SO_KEEPALIVE and all three configured values.

### F4 major: The keep-alive tests skip their assertions when the driver's own option lookup fails, so they pass with the feature completely broken (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Evidence:
  - fact: `isTcpKeepCountSupported()` guards both the property (`ConnectionTest.java:580`) and the assertion (`:599`); idle and interval are the same (`:583-607`), as are the guards in `pGStreamSettings` (`:547-571`).
  - fact: With `EXTENDED_SOCKET_OPTIONS_CLASS_NAME` changed to `"jdk.net.NoSuchOptions"`, `./gradlew :postgresql:test --rerun --tests '*ConnectionTest.pGStreamSettings' --tests '*ConnectionTest.socketSettings'` reports 0 failed and 0 skipped on Linux.
- Reproducer:

  ```sh
  # ExtendedSocketOptionAccessorImpl (java11): EXTENDED_SOCKET_OPTIONS_CLASS_NAME = "jdk.net.NoSuchOptions"
  ./gradlew :postgresql:test --rerun --tests '*ConnectionTest.socketSettings' --tests '*ConnectionTest.pGStreamSettings'
  # current:  both pass
  # expected: both fail on Linux with JDK 11+
  ```

- Proposed solution: Decide whether an option must work from something the lookup does not compute, such as an explicit platform and JDK assumption. (`supportedOptions()` is a weaker source: JDK 11 answers it once per JVM, for whichever `Socket` is asked first.) Where it must, set and assert unconditionally; where it cannot, report the test as skipped or assert the unsupported outcome.
- Retest: On Linux with JDK 11+, breaking the option lookup (a wrong class name, or one wrong field name such as TCP_KEEPIDLE) makes a keep-alive test fail.

### F22 major: The SSL and GSS reconnect fails with `SocketException: Invalid argument` on a host whose TCP keep-alive sysctl is above the per-socket limit, even when no keep-alive property is set (correctness)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` · Confidence: high

- Problem: The reconnect reads the OS defaults from the old socket and sets them explicitly on the new one. Linux accepts sysctl values that `setsockopt` rejects (idle and interval above 32767, probe count above 127), so a fallback that only opened a new socket before now fails the connection.
- Evidence:
  - fact: `PGStream.java:159-161` reads the three options whether or not the driver set them, and `PGStream.java:182-190` sets every non-null value on the new socket.
  - fact: Run on JDK 17 in a container with `--sysctl net.ipv4.tcp_keepalive_time=40000` and no keep-alive setting: the first socket reads count=9, idle=40000, interval=75, and `new PGStream(stream, 1000)` throws `java.net.SocketException: Invalid argument`. The same with `tcp_keepalive_probes=200` and with `tcp_keepalive_intvl=40000`. With `tcp_keepalive_time=32767` the reconnect succeeds.
  - inference: `enableSSL` (`ConnectionFactoryImpl.java:712`, server answers 'E') and `enableGSSEncrypted` (`:651`, GSS failure under `gssEncMode=prefer`) use this constructor, so those connections would fail on such a host. The base constructor copies no keep-alive option.
- Reproducer:

  ```java
  // docker run --sysctl net.ipv4.tcp_keepalive_time=40000 ...
  PGStream s = new PGStream(SocketFactory.getDefault(), new HostSpec("localhost", port), 1000, 8192);
  new PGStream(s, 1000);
  // current:  java.net.SocketException: Invalid argument
  // expected: a new stream
  ```

- Proposed solution: Carry over to the new socket only the keep-alive values the driver was configured with, kept on `PGStream`, instead of reading them back from the old socket. A socket with no configured value then keeps the OS default. `ConnectionTest.pGStreamSettings`, which sets the options on the socket directly, would need to set them through the same path.
- Retest: On a Linux host or container with net.ipv4.tcp_keepalive_time=40000 and no tcpKeepAlive* property, the reconnect after an SSLRequest answered with 'E' reaches the startup exchange. The same with net.ipv4.tcp_keepalive_probes=200, which fails at the reviewed head too.

### F6 minor: A keep-alive value the JDK or socket cannot apply fails the connection with a generic message that does not name the property (correctness,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: On Java 8 the user is asked to report a driver bug for a documented limitation, and no case says which property to remove.
- Evidence:
  - fact: The three setters are called with no handling of their failures; the Java 8 class always throws `UnsupportedOperationException`, which `Driver.java:325-329` turns into "Something unusual has occurred to cause the driver to fail. Please report this exception."
  - fact: On JDK 25, `tcpKeepAliveIdle=0` or `tcpKeepAliveCount=1000` gives `PSQLException: The connection attempt failed.` caused by `SocketException: Invalid argument`.
  - fact: A socket that rejects the option gives the "Something unusual" message with cause `UnsupportedOperationException`.
- Reproducer:

  ```java
  // ?tcpKeepAlive=true&tcpKeepAliveCount=1000
  // current:  The connection attempt failed.  (cause: SocketException: Invalid argument)
  // expected: a message naming tcpKeepAliveCount and 1000
  ```

- Proposed solution: Catch the failure where each option is set and throw a `PSQLException` with `INVALID_PARAMETER_VALUE`, keeping the cause. For `tcpKeepAliveIdle=30` on Java 8: `Could not set the connection property tcpKeepAliveIdle=30: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards. Remove tcpKeepAliveIdle to keep the operating system default.` For `tcpKeepAliveIdle=0`: `Could not set the connection property tcpKeepAliveIdle=0: Invalid argument. Remove tcpKeepAliveIdle to keep the operating system default.`
- Retest: `tcpKeepAliveIdle=0` on Java 11+, and any of the three on Java 8, either fail with a message that names the property, or connect with a warning that names it.

### F8 minor: No test sets a keep-alive value through the data source, so setters that drop it and getters that return 0 pass the suite (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-918` · Confidence: high

- Evidence:
  - fact: Mutation testing: removing the `setInteger` call in each of the three setters (`BaseDataSource.java:906,927,948`) survives, as does returning 0 from each getter (`:915,936,957`).
  - fact: The only test reaching the accessors, `PGPropertyTest.dataSourceProperties`, passes each default `null` back to its setter; `PGProperty.java:1106` is never executed.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setTcpKeepAliveCount(9);
  assertEquals(9, ds.getTcpKeepAliveCount()); // no existing test uses a non-null value
  ds.setTcpKeepAliveCount(null);
  assertNull(ds.getTcpKeepAliveCount());
  ```

- Retest: A test sets non-null values for count, idle, and interval through the data source and fails if any setter drops its value, any getter returns another one, or `set...(null)` leaves an earlier value in place.

### F9 minor: No test covers a keep-alive option that the JDK or platform does not support: neither the failure and its message nor the reconnect (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-141` · Confidence: high

- Problem: This is what Java 8 users and some platforms get, and a lost exception, a wrong message, or a failed reconnect would go unnoticed.
- Evidence:
  - fact: Java 11 coverage: `ExtendedSocketOptionAccessorImpl.java:99-100,115-119,123,130-138` are never executed.
  - fact: The Java 8 class's throwing `set*` methods are not executed, and no test expects that exception.
  - fact: The false branches at `PGStream.java:182,185,188`, taken where an option is unsupported, are never taken.
- Proposed solution: On Java 8, assert the failure for each property. On Java 11+, assert the message after a failed lookup (through a package-visible seam), and that a `PGStream` copy of a socket without the options succeeds.
- Retest: A test fails if, with an unsupported option, setting the property stops producing the documented outcome with a message naming the option, or if reconnecting without the property throws.

### F10 minor: The OSGi class loader fix has no test: putting the old class loader back leaves the keep-alive tests green (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:93-95` · Confidence: high

- Evidence:
  - fact: With `ClassLoader.getPlatformClassLoader()` changed back to `ExtendedSocketOptionAccessorImpl.class.getClassLoader()`, as before commit 1d9b3a8f, `ConnectionTest.pGStreamSettings` and `socketSettings` still pass.
  - fact: No file under `pgjdbc-osgi-test/src/test` mentions keep-alive.
- Proposed solution: Add a case in `pgjdbc-osgi-test` that connects through the bundle with a keep-alive property and checks that the option is applied, or a test that loads the driver through a loader that cannot see `jdk.net`.
- Retest: A test run fails when the lookup uses the driver bundle's class loader, and passes with the platform class loader.

### F11 minor: No test gives a keep-alive property a value that is not a number or that the socket rejects (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:914-918` · Confidence: high

- Evidence:
  - fact: `BaseDataSource.java:916-917,937-938,958-959` (`catch (PSQLException e) { return null; }`) are never executed.
  - fact: The new tests in `ConnectionTest.java` use only the valid values 80, 900, and 1000.
- Reproducer:

  ```java
  Properties props = new Properties();
  props.setProperty("tcpKeepAliveIdle", "abc"); // and "0"
  TestUtil.openDB(props); // expected: an error naming tcpKeepAliveIdle; no test states this
  ```

- Proposed solution: Assert the error state, and that the message identifies the property, for `abc` and for an out-of-range value; assert the getter's result for `abc`.
- Retest: Tests exist for a non-numeric and an out-of-range keep-alive value and fail if the connection succeeds, the error stops identifying the cause, or the data source getter's documented result changes.

### F13 minor: The new getters return `null` for a value that is not a number, which reads as unset, and their `@return` does not say so (comments,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-919` · Confidence: high

- Evidence:
  - fact: `BaseDataSource.java:913-919` returns `PGProperty.getInteger`, which is null when unset, and also returns null on `PSQLException`; `:934-940` and `:955-961` do the same. The `@return` lines (`:910,931,952`) state only the value.
  - fact: The other integer getters of the class, such as `getPrepareThreshold`, call `getIntNoCheck`, which throws on a value that does not parse.
- Proposed solution: Either let the parse failure surface as an unchecked exception, as the sibling getters do, and say in `@return` that null means unset, or keep the behavior and document both null cases.
- Retest: For each of the three getters, either a stored non-numeric value such as `30s` does not give the same result as an unset one, or `@return` states both null cases.

### F15 minor: Nothing explains why the option is looked up by reflection through the platform class loader, so a cleanup can easily bring back the OSGi failure (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Evidence:
  - fact: Lines 92-97 pass `ClassLoader.getPlatformClassLoader()` and `Object.class` to `ClassUtils.forName`, with no comment.
  - fact: Commit 1d9b3a8 ("Fix OSGI related class loader issue") replaced the driver class's loader with it; 577c8ec had removed the typed `jdk.net` import to satisfy forbiddenApis.
- Proposed solution: Add a short inline comment: the class is in the `jdk.net` module, which the driver's loader may not see (OSGi), and it is referenced reflectively for forbiddenApis.
- Retest: A comment at the lookup states why `jdk.net` is loaded reflectively and through the platform class loader, or the lookup is gone.

### F16 minor: The change adds three connection properties and has no CHANGELOG entry (change-description)

no line · Confidence: high

- Evidence:
  - fact: `CHANGELOG.md` is not among the changed files.
  - fact: Earlier feature commits added their entry with the change, for example 298dc36 (`classLoaderStrategy`) and 3fbf771 (`flushCacheOnDdl`).
- Retest: CHANGELOG.md has an Added entry naming `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval`, the JDK and platform requirement, and the behavior where unsupported.

### F12 nit: Three options known at compile time are cached in a `ConcurrentHashMap` through `computeIfAbsent`; hold them in three `static final` fields (simplicity)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:84-87` · Confidence: high

- Evidence:
  - fact: `ExtendedSocketOptionAccessorImpl.java:84-87` (java11) looks up `integerSocketOptionByName.computeIfAbsent(name, ...)`, and the only names passed are the constants `TCP_KEEPCOUNT`, `TCP_KEEPIDLE`, and `TCP_KEEPINTERVAL`.
- Retest: The java11 accessor holds no map keyed by option name, and the same settings apply on Java 11+.

### F18 nit: The test name `socketSettings` states neither the scenario nor the expected outcome (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:576-577` · Confidence: high

- Evidence:
  - fact: `ConnectionTest.java:577`: `void socketSettings() throws Exception {`
- Proposed solution: For example `keepAlivePropertiesAreAppliedToTheSocket`.
- Retest: The test's name says that connection properties are applied to the connection's socket.

### F19 nit: The keep-alive assertions are chained bare `assertEquals` calls, so a wrong count hides whether idle and interval are wrong too; group them in `assertAll` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598-607` · Confidence: high

- Evidence:
  - fact: `ConnectionTest.java:598-607` asserts SO_KEEPALIVE and then the three options one after another; `:562-571` does the same after the reconnect.
- Retest: With two of the three options left unapplied, the test report names both.

### F20 nit: `socketSettings` copies the reflection that reads `pgStream` from `pGStreamSettings` instead of sharing a helper (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:591-595` · Confidence: high

- Evidence:
  - fact: `ConnectionTest.java:593-595` repeats `:542-544`: `getDeclaredField("pgStream")`, `setAccessible(true)`, `f.get(queryExecutor)`.
- Proposed solution: Extract a `pgStreamOf(Connection)` helper.
- Retest: The `pgStream` field is read by reflection in one place in ConnectionTest.

### F21 nit: Java 8 CI jobs are named `keep_alive` although no keep-alive argument is passed to them (intent-scope)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Problem: The job list claims coverage the job does not have.
- Evidence:
  - fact: The axis title (`matrix.mjs:236`) names a job `keep_alive` whenever the value is `yes`; `:535` adds the arguments only when `v.java_version >= 11`.
- Proposed solution: Restrict `keep_alive=yes` to Java 11+ with `matrix.imply`, as line 339 does for a distribution.
- Retest: No generated job name contains `keep_alive` without the keep-alive JVM arguments.

## Class C2: Property descriptions state only the JDK requirement

Root cause: One sentence about the JDK requirement, copied to PGProperty, README, use.md, and the setters, stands in for a description of how the settings behave.

### F5 minor: `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` have no effect unless `tcpKeepAlive=true`, and neither the driver nor the docs say so (naive-reader,formats)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:233-250` · Confidence: high

- Problem: A user who sets only `tcpKeepAliveIdle=30` to detect dead connections gets no probes at all.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:234-235` enables SO_KEEPALIVE from `tcpKeepAlive` alone (default `false`); lines 237-250 set the three options regardless.
  - fact: A run with only `tcpKeepAliveIdle=30` gives a socket with SO_KEEPALIVE=false and TCP_KEEPIDLE=30, with no message.
  - fact: `use.md:328-335`, `README.md:131-133`, `PGProperty.java:916-938`, and the setters do not mention `tcpKeepAlive`. The JDK 25 Javadoc of `ExtendedSocketOptions.TCP_KEEPIDLE` scopes it to "When the SO_KEEPALIVE option is enabled".
- Reproducer:

  ```java
  // jdbc:postgresql://host/db?tcpKeepAliveIdle=30
  // current:  socket.getKeepAlive() == false, no message
  // expected: keep-alive on, or the requirement for tcpKeepAlive=true stated
  ```

- Proposed solution: At least say it in each of the three descriptions; for `tcpKeepAliveIdle` the text would read: `The number of seconds of idle time before keep-alive initiates a probe. Takes effect only when tcpKeepAlive is true.` Alternatively, enable SO_KEEPALIVE when any of the three is set and `tcpKeepAlive` is unset.
- Retest: With only `tcpKeepAliveIdle=30` (and likewise only count or interval), either the socket has keep-alive enabled, or a warning or error names `tcpKeepAlive`, or each of the three descriptions (PGProperty, README, use.md, setters) says it needs `tcpKeepAlive=true`.

### F7 minor: The three property descriptions do not say what happens where an option is unsupported or what unset means (naive-reader,docs-pages)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: Someone who shares one connection URL across JDK versions or operating systems cannot tell whether an unsupported setting is ignored or fails the connection.
- Evidence:
  - fact: Each says only "Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available." (`use.md:329,332,335`, `README.md:131-133`, `PGProperty.java:917-938`).
  - fact: On Java 8, setting any of them makes the connection fail (`core/ExtendedSocketOptionAccessorImpl.java:28-30,43-45,58-60`).
  - fact: JDK 11 ships the class on Windows without a platform implementation for these options, so the class being available does not mean an option is supported.
  - fact: The `PGProperty` descriptions mention system-dependent defaults; `use.md` and `README.md` show only `null`.
- Proposed solution: Use the same wording in all places, plus a sentence that the value is a positive integer within the operating system's limit. For `tcpKeepAliveIdle`: `The number of seconds of idle time before keep-alive initiates a probe. If unset, the operating system default applies, typically 2 hours. Requires Java 11 or later and a platform and socket that support TCP_KEEPIDLE; otherwise the connection attempt fails.` Count and interval follow the same pattern with TCP_KEEPCOUNT (typically 8) and TCP_KEEPINTERVAL (typically 75 seconds).
- Retest: Every description of the three properties says what an unset value means and what happens on a JDK or platform without the option, and the code behaves that way.

### F14 minor: The new BaseDataSource setters have no summary sentence, so the Javadoc summary table shows only the JDK restriction (comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:900-905` · Confidence: high

- Evidence:
  - fact: `BaseDataSource.java:901,922,943` each open with "Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available."
- Proposed solution: Open each with what it sets (the keep-alive probe count, idle time, or interval), followed by the restriction.
- Retest: The first sentence of each of the three setter comments says what the setter sets.

## Held until the code is settled

### F17 minor: Squash the fixup and merge commits into one `feat:` commit whose message names the three properties, their JDK and platform requirement, and what happens where they are unsupported (change-description)

no line · Confidence: high

- Evidence:
  - fact: The feature commit 6703088 reads only "Allow setting of KeepAlive options in JDBC driver", with no body; the other messages describe fixups.
  - fact: a09bb95 and d63aaf9 are both "Fix styleCheck issues"; 577c8ec, 802afaf, and 1d9b3a8 fix code added earlier in the branch; 1c50bc5, 0bc8204, 113b0e3, 97dd40b, and 13af6f3 are merges.
  - fact: CONTRIBUTING.md (base) asks for `<type>: <subject>` with a body that gives the motivation; the last 40 first-parent commits on the base include no merge.
- Retest: The commit or commits that land have no merge or fixup commits, and the message names the three properties, why they are needed, and the outcome on unsupported JDKs or platforms, with a `feat:` subject.
