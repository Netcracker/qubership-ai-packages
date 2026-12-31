# Review ledger: Allow setting of KeepAlive options in JDBC driver

/var/tmp/eval-247/tmp/tmp.MGbFmn7jnA/repo · revision 1d9b3a8f38533a1e9b82ce59939d9c6728a8079a

Result: REQUEST_CHANGES (3 major, 15 minor, 3 nit)
Axes run: correctness (single, profile medium; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 461 lines (0%), scanned only: 0, shards/unread.md; coverage and mutation did not measure the java11 classes), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium and read-gap shard; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 156 of 405 lines (39%), scanned only: 0, shards/unread.md; not in the read-gap pass), security (group-2, profile medium; not read: 41 of 405 lines (10%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), least-surprise (group-2, profile medium), performance (group-2, profile medium and read-gap shard; not read: 0 of 405 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 14 of 405 lines (3%), scanned only: 0, shards/unread.md; not in the read-gap pass), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 156 of 405 lines (39%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage 17/49 changed lines, 4/14 branches; 35 mutants, 3 killed; java11 classes not measured; no PostgreSQL server), family-sweep (FM1 (reconnect socket settings), root cause F1; FM2 (keep-alive failure report), root cause F4); skipped: helm-charts (no chart changed), agent-instructions (no instruction file or decision record changed); failed: none
Not checked: No PostgreSQL server was available, so the connection tests of this change did not run against a real server; the reconnect and failure behavior was probed against stand-in servers; The keep-alive options were not exercised on Windows, macOS, a Java 8 runtime (simulated on JDK 25 without the Java 11 classes) or an OSGi container, so platform support and the OSGi class-loading fix rest on reading the code; The check of whether the three property names are understandable on their own was made after the diff had been read, not blind

## Class C1: Keep-alive settings do not travel with the connection to new sockets

Root cause: The requested values are applied once to the first socket instead of being held and applied to every socket the driver opens, which is what F1's fix does.

### F1 major: The reconnect constructor `PGStream(PGStream, int)` reads the keep-alive options from the old socket and writes them back even when none was set, so reconnects that worked before can now fail. (compatibility,correctness,reliability,architecture)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159-161` · Confidence: high

- Problem: On Java 11+, with no `tcpKeepAlive*` property set, the reconnect fails on a socket that does not support `TCP_KEEP*` (for example a custom `socketFactory` with its own `SocketImpl`), and on Linux when `net.ipv4.tcp_keepalive_time` or `tcp_keepalive_intvl` is above 32767 or `tcp_keepalive_probes` is above 127. The constructor runs after an `E` answer to SSLRequest and after a failed GSS authentication with `gssEncMode=prefer`.
- Evidence:
  - fact: `PGStream.java:159-161` calls `getTcpKeepCount/Idle/Interval` with no property or support check; the only handler is `catch ( SocketException ex )` at line 164. Lines 182-190 write every non-null value to the new socket.
  - fact: The java11 `getValue` (`ExtendedSocketOptionAccessorImpl.java:121-125`) returns `socket.getOption(socketOption)` whenever the field lookup succeeded, whatever the socket supports.
  - fact: Run on JDK 25, a `socketFactory` whose `SocketImpl` handles only the legacy options, `gssEncMode=disable&sslmode=prefer`, a stub server answering `E`: SQLState 99999, cause `UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported`. Without the java11 classes, and at the base revision, the driver reconnects.
  - fact: Run on JDK 25 with the default socket factory and no keep-alive property, in `unshare -Urn` with `echo 86400 > /proc/sys/net/ipv4/tcp_keepalive_time`, same stub: `08001 The connection attempt failed.`, cause `java.net.SocketException: Invalid argument`.
  - inference: A platform whose JDK declares the constants but whose sockets lack an option would fail the same way with a default socket.
  - fact: Same stub and setup with `tcp_keepalive_intvl=40000` or `tcp_keepalive_probes=200` and no keep-alive property: `E` to SSLRequest, failed GSS authentication after `G`, and `E` to GSSENCRequest followed by `E` to SSLRequest each end in `08001`, cause `java.net.SocketException: Invalid argument`.
  - fact: With `tcpKeepAlive=true`, count 4, idle 30 and interval 5, the socket opened after `E` to SSLRequest or after a failed GSS authentication has the requested values, while the one opened after `E` to GSSENCRequest (`ConnectionFactoryImpl.java:619`, which applies nothing) has keepAlive=false, count 9, idle 7200, interval 75. Only the first socket is configured from the properties (`ConnectionFactoryImpl.java:234-250`).
- Reproducer:

  ```java
  // factory returns a Socket over a SocketImpl without getOption(SocketOption)
  PGStream old = new PGStream(factory, hostSpec, 0, 8192);
  new PGStream(old, 0);   // no tcpKeepAlive* property involved
  // current:  UnsupportedOperationException: 'TCP_KEEPCOUNT' not supported
  // expected: the new stream is created, as before the change

  // default socket factory, no keep-alive property, net.ipv4.tcp_keepalive_time=86400,
  // server answers 'E' to SSLRequest
  // current:  08001 The connection attempt failed. (SocketException: Invalid argument)
  // expected: the driver reconnects
  ```

- Proposed solution: Let `PGStream` hold the keep-alive settings the user requested (SO_KEEPALIVE and the three optional values), taken from the connection properties, and apply only those to every TCP socket it opens for the connection; never read them back from a socket. The sites are:
  - `ConnectionFactoryImpl.java:234-250`, first socket (right today): hand the settings to the stream here.
  - `PGStream.java:158-161` and `181-190`, reconnect after `E` to SSLRequest or failed GSS authentication: use the held settings.
  - `ConnectionFactoryImpl.java:617-620`, reconnect after `E` to GSSENCRequest: carry the settings to the new stream. If it goes through `PGStream(PGStream, int)`, drop the `pgStream.close()` at line 617, since that constructor reads the old socket before closing it.
  
  Checking `supportedOptions()` before reading is not enough: it leaves the write of an inherited value that the kernel rejects failing. `pGStreamSettings` sets the three options on the socket directly, so it would have to set them through whatever carries the requested values. The cancel-request socket is not part of connection setup and needs no change.
- Retest: With no `tcpKeepAlive*` property, each reconnect (`E` to SSLRequest, failed GSS authentication, `E` to GSSENCRequest followed by `E` to SSLRequest) succeeds (a) for a socket whose `getOption`/`setOption` throw `UnsupportedOperationException` for all `TCP_KEEP*` options, (b) for one that supports TCP_KEEPCOUNT but not TCP_KEEPIDLE, and (c) with `net.ipv4.tcp_keepalive_time=86400`, `tcp_keepalive_intvl=40000` or `tcp_keepalive_probes=200`. With the properties set, the socket in use after each reconnect, `E` to GSSENCRequest included, has the requested values.

### F2 major: The reconnect after a server answers `E` to GSSENCRequest builds a fresh `PGStream`, so the connection silently runs without the requested keep-alive count, idle time and interval. (correctness,change-reach,architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:619-620` (outside the diff) · Confidence: high

- Problem: This happens with `gssEncMode=prefer` against a server or proxy that does not know GSS encryption. `tcpKeepAlive` was already lost on this path; the three new properties are lost with it, also on the further socket opened if the server then answers `E` to SSLRequest.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:617-620` closes the stream and returns `new PGStream(pgStream.getSocketFactory(), pgStream.getHostSpec(), connectTimeout, maxSendBufferSize)`. The options are applied only to the first stream (lines 234-250), and nothing applies them again.
  - fact: Run with `tcpKeepAlive=true&tcpKeepAliveIdle=30&gssEncMode=prefer&sslmode=disable` against a stub answering `E`: first socket keepAlive=true idle=30, second socket keepAlive=false idle=7200.
  - fact: Run with `tcpKeepAlive=true`, count 4, idle 30, interval 5, `gssEncMode=prefer&sslmode=prefer`, the stub answering `E` to GSSENCRequest and then to SSLRequest: socket 1 has the requested values; sockets 2 and 3 have keepAlive=false count=9 idle=7200 interval=75, because `PGStream(PGStream, int)` copies the defaults of socket 2.
- Proposed solution: F1's fix, which carries the requested values to every new socket, covers this stream too. Copying from the old stream here as the code stands does not work, since it is already closed at line 617. If F1's fix is deferred, this is deferred with it, and connections through this path keep running without the requested settings.
- Retest: Against a stub answering `E` to GSSENCRequest, with `gssEncMode=prefer`, `tcpKeepAlive=true` and `tcpKeepAliveIdle=30`, the socket in use reports SO_KEEPALIVE true and TCP_KEEPIDLE 30, both when the stub then accepts plaintext and when it answers `E` to SSLRequest; the same holds for `tcpKeepAliveInterval` set alone.

## Findings without a class

### F3 major: Do the Windows JDKs on Java 11 and later in the CI matrix support the three `TCP_KEEP*` options that a `keep_alive` job now sets on every test connection? (question) (reliability)

`.github/workflows/matrix.mjs:535-537` · Confidence: medium

- Problem: If one of them lacks an option, every test connection in that job fails, and because the matrix is random the failure shows only on runs that draw such a job.
- Evidence:
  - fact: `matrix.mjs:535` guards with `v.keep_alive === 'yes' && v.java_version >= 11` and no OS condition; the `os` axis includes `windows-latest` (line 115).
  - fact: `TestUtil.mergeDefaultProperties` uses the system properties as connection properties, so the `-DtcpKeepAlive*` arguments reach `ConnectionFactoryImpl.tryConnect`, which applies each one that is set.
  - inference: JDK 11 added these per-socket options for Linux and macOS; Windows support appears to have come later. Not checked against a Windows JDK or its source.
- Proposed solution: If some Windows JDK in the matrix lacks an option, pass the three `tcpKeepAlive{Count,Idle,Interval}` arguments only to the OS and Java combinations that support all of them.
- Retest: Settled by whether `windows-latest` `keep_alive` jobs on Java 11 and on Java 17 connect successfully. If they do, nothing is needed; if not, the generator must no longer pass the three options to such a combination.

### F6 minor: `PGStream(PGStream, int)` leaks the newly opened socket when applying a keep-alive option throws. (concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182-190` · Confidence: high

- Problem: The caller never receives a reference to the new socket, so it stays open until garbage collection.
- Evidence:
  - fact: The socket is created at `PGStream.java:174`, and nothing from there to line 191 closes it on an exception.
  - fact: The calls at lines 182-190 can throw: with `tcp_keepalive_time=86400`, writing back the value read from the old socket raises `SocketException: Invalid argument`.
  - inference: The buffer-size setters at lines 178-179 had the same gap before; the change adds calls that fail in practice.
- Proposed solution: Close the new socket if any step after `createSocket` throws.
- Retest: A test in which `setOption` throws on the second socket sees that socket closed after the constructor fails.

### F9 minor: The three new `BaseDataSource` getters return `null` for an unparsable value, so a bad value reads as unset. (least-surprise,naive-reader)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909-919` · Confidence: high

- Problem: A caller sees "unset, the system default applies" while the connection then fails on the same value. The `@return` texts do not say when `null` is returned.
- Evidence:
  - fact: `BaseDataSource.java:913-919`, `934-940` and `955-961` catch `PSQLException` and return `null`.
  - fact: Run: after `setProperty("tcpKeepAliveIdle", "30s")`, `getTcpKeepAliveIdle()` returns `null`, while `getLoginTimeout`, `getSocketTimeout` and `getPrepareThreshold` throw `NumberFormatException` for a bad value; connecting with `tcpKeepAliveIdle=30s` fails with 22023.
- Reproducer:

  ```java
  ds.setProperty("tcpKeepAliveIdle", "30s");
  ds.getTcpKeepAliveIdle(); // current: null; expected: an error naming the bad value
  ```

- Proposed solution: Let all three getters fail on a bad value, for example with an unchecked exception carrying the existing text `tcpKeepAliveIdle parameter value must be an integer but was: 30s`, and say in each `@return` that `null` means unset.
- Retest: With the value `30s`, none of the three getters returns `null`, and each `@return` says what `null` means.

### F10 minor: The `setInteger` comment does not say that a `null` value removes the property. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:1096-1102` · Confidence: high

- Evidence:
  - fact: `PGProperty.java:1103-1104`: `if (value == null) { properties.remove(name); }`.
- Retest: The comment of `setInteger` states what `null` does.

### F12 minor: No test sets or reads the three new `DataSource` keep-alive properties with a value. (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905-907` · Confidence: high

- Problem: A setter that drops the value or a getter that returns the wrong one passes the build.
- Evidence:
  - fact: The only test that reaches them, `PGPropertyTest.dataSourceProperties`, passes the default `null` from each getter back to its setter.
  - fact: Mutation run: emptying any of the three setters survives, and so does returning 0 from any of the three getters.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setTcpKeepAliveCount(5);
  assertEquals(5, ds.getTcpKeepAliveCount()); // no existing test fails if the setter does nothing
  ```

- Proposed solution: A server-free test that sets a distinct number through each setter, reads it back through the getter and the `PGProperty`, then sets `null` and sees it removed.
- Retest: A test fails when the body of any one setter is emptied or any one getter returns a constant.

### F13 minor: The OSGi class-loading fix in the head commit has no regression test. (tests)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: Restoring the previous class loader would pass every test.
- Evidence:
  - fact: `pgjdbc-osgi-test/src` uses neither the `tcpKeepAlive*` properties nor the accessor.
  - inference: Tests in the `pgjdbc` module load the class from the application class loader, where the previous loader also finds `jdk.net`.
- Proposed solution: A test in `pgjdbc-osgi-test` that, on JDK 11+, runs the option lookup through the installed bundle and asserts that it succeeds.
- Retest: An OSGi test on JDK 11+ fails when the lookup passes the driver class's own loader and passes at the fix.

### F15 minor: Nothing explains why `jdk.net.ExtendedSocketOptions` is looked up with `ClassLoader.getPlatformClassLoader()` passed as the "driver" class loader. (comments)

`pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92-97` · Confidence: high

- Problem: It looks like a mistake; a maintainer who replaces it with the driver's own loader brings back the OSGi failure that commit 1d9b3a8f fixed.
- Evidence:
  - fact: Lines 93-95 pass `ClassLoaderStrategy.DRIVER, ClassLoader.getPlatformClassLoader()`; commit 1d9b3a8f, `Fix OSGI related class loader issue`, changed it from `ExtendedSocketOptionAccessorImpl.class.getClassLoader()`.
- Proposed solution: An inline comment saying why the driver's loader cannot resolve `jdk.net` under OSGi.
- Retest: A comment at the lookup states the constraint that requires the platform class loader.

### F16 minor: CHANGELOG.md has no entry for the three new connection properties. (change-description)

no line · Confidence: high

- Evidence:
  - fact: The diff does not touch `CHANGELOG.md`; feature commits on the base branch add entries with the feature, for example 9506e54.
- Proposed solution: Add an `Added` entry naming `tcpKeepAliveCount`, `tcpKeepAliveIdle`, `tcpKeepAliveInterval`, the Java 11 requirement and the `tcpKeepAlive=true` dependency.
- Retest: `CHANGELOG.md` has an entry that names the three properties.

### F19 nit: Java 8 CI jobs are titled `keep_alive` although no keep-alive argument is passed to them. (change-reach,intent-scope)

`.github/workflows/matrix.mjs:535-537` · Confidence: high

- Evidence:
  - fact: `matrix.mjs:236` titles by `x.value === 'yes'` alone; the arguments are pushed only when `v.java_version >= 11`.
- Suggestion:

  ```text
    if (v.keep_alive === 'yes') {
        testJvmArgs.push('-DtcpKeepAlive=true');
        if (v.java_version >= 11) {
            testJvmArgs.push('-DtcpKeepAliveCount=9', '-DtcpKeepAliveIdle=30', '-DtcpKeepAliveInterval=1');
        }
    }
  ```

- Retest: A generated Java 8 job either passes a keep-alive argument or does not carry `keep_alive` in its name.

### F20 nit: The Java 8 stub and its Java 11 replacement carry the same class comment, so neither says which one it is. (comments)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:12-15` · Confidence: high

- Problem: A reader of the main source set sees an implementation that always reports unsupported, with no hint that the multi-release jar replaces it from Java 11.
- Evidence:
  - fact: Both class comments read "Internal class, it is not a part of public API."
- Proposed solution: Say in each class comment which runtime it serves and name the other copy.
- Retest: Each of the two class comments names its runtime.

### F21 nit: The accessor repeats each of the three options across nine methods in the interface and both implementations, where a `set` and a `get` taking the option would do. (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19-40` · Confidence: high

- Problem: Each new option or call-site change has to be repeated in every copy.
- Evidence:
  - fact: The java11 implementation already delegates all nine methods to `getIntegerSocketOption(name)`.
  - fact: The `isTcpKeep*Supported` methods are called only from `ConnectionTest`.
- Proposed solution: Replace them with `set(Socket, option, int)` and `get(Socket, option)` over an enum of the three options. Keep the interface, or another check, so that the two release variants cannot drift apart.
- Retest: The three options are handled by option value in one place, and both release variants are still checked to expose the same methods.

## Class C2: Failures to apply a keep-alive option reach the user untranslated

Root cause: The keep-alive options are applied without translating the failure where it happens, so the socket layer's exception type picks the message and the host handling; F4 carries the fix.

### F4 minor: Setting a `tcpKeepAlive*` property where it cannot be applied fails with "Something unusual has occurred ... Please report this exception" instead of naming the property. (correctness,telemetry,reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: On Java 8, without the `jdk.net` module, or on a socket without the option, a documented limitation is reported as a driver bug with SQLState 99999, with and without `loginTimeout`.
- Evidence:
  - fact: The Java 8 class and `SocketOptionReference.setValue` throw `UnsupportedOperationException`; `openConnectionImpl` handles only `ConnectException`, `IOException` and `SQLException`, and `Driver` wraps anything else in that message.
  - fact: Run with `-Djdk.util.jar.enableMultiRelease=false` (the Java 8 classes) and `tcpKeepAliveIdle=30`: `99999 Something unusual ...`, cause `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 onwards`.
  - fact: Run with `--limit-modules java.sql,java.naming,java.management`: same top message, cause `jdk.net.ExtendedSocketOptions#TCP_KEEPIDLE seems to be unsupported by the current JDK. Its lookup failed with message <jdk.net.ExtendedSocketOptions>.`
  - fact: `loginTimeout` takes a separate translation: `Driver.java:396-406` (`ConnectTask.getResult`) repeats the same message for any cause that is not an `SQLException`. Run with `tcpKeepAliveIdle=30&loginTimeout=10` on the Java 8 classes, and with `tcpKeepAliveInterval=5&loginTimeout=10` under `--limit-modules java.sql,java.naming,java.management`: both 99999. A change to the catch in `Driver.connect` alone would not reach this path.
  - fact: `openConnectionImpl` catches `SQLException` at `ConnectionFactoryImpl.java:457-467`, reports the host as `ConnectFail` and tries the next one. The `UnsupportedOperationException` thrown today bypasses that.
- Reproducer:

  ```bash
  java -Djdk.util.jar.enableMultiRelease=false ... 'jdbc:postgresql://localhost/db?tcpKeepAliveIdle=30'
  # current:  99999 Something unusual has occurred to cause the driver to fail. Please report this exception.
  # expected: an error naming tcpKeepAliveIdle and what it requires
  ```

- Proposed solution: Apply the keep-alive options through one method that takes the socket, the `PGProperty` and the value, catches `UnsupportedOperationException` and `SocketException`, and throws a `PSQLException` naming the property and keeping the cause. `openConnectionImpl` must rethrow that error without reporting the host as `ConnectFail` or trying the next host; translating alone would send it through the `catch (SQLException)` block, which does both. `Driver.connect` and `ConnectTask` pass an `SQLException` on unchanged.
  
  For an unsupported option, such as `tcpKeepAliveIdle` on Java 8: `The tcpKeepAliveIdle connection property cannot be applied on this Java runtime or socket. It requires Java 11 or later, the jdk.net module, and an operating system and socket that support TCP_KEEPIDLE. Remove tcpKeepAliveIdle, or run where it is supported.` For a rejected value, with INVALID_PARAMETER_VALUE: `Cannot set the tcpKeepAliveCount connection property to 200: Invalid argument. Use a value that the operating system accepts, or remove the property.`
  
  Sites to change: the calls at `ConnectionFactoryImpl.java:235-250` (`setKeepAlive` and the three options), wherever the values are applied again on reconnect (`PGStream.java:181-190`), and the handling in `openConnectionImpl` (`ConnectionFactoryImpl.java:446-467`). With these, the generic reports for these failures at `Driver.java:317-329` and `396-406` are no longer reached.
- Retest: With the Java 8 classes, each of the three properties set alone gives an SQLException whose own message names that property, with a SQLState other than 99999 (or the connection succeeds with a warning naming it), both with `loginTimeout` unset and with `loginTimeout=10`. The same holds for a socket that rejects the option on Java 11+. With a two-host URL, such an option does not make the driver contact the second host.

### F5 minor: A keep-alive value that the socket rejects fails as "The connection attempt failed.", which names neither the property nor the value. (reliability,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250` · Confidence: high

- Problem: A configuration error reads as a network failure (SQLState 08001). The host is recorded as failed for the whole JVM, so other connections that list it among several hosts can skip it; a multi-host URL goes on to try the next host with the same value, and `sslmode=allow` retries it over SSL.
- Evidence:
  - fact: Run on JDK 25: `tcpKeepAliveIdle=0`, `tcpKeepAliveCount=200` and `tcpKeepAliveInterval=-1` each give `08001 The connection attempt failed.`, cause `java.net.SocketException: Invalid argument`.
  - fact: `openConnectionImpl` handles the `IOException` by reporting `HostStatus.ConnectFail` and continuing with the next host.
  - fact: `ConnectionFactoryImpl.java:448` reports the host to `GlobalHostStatusTracker`. Run: after `A?tcpKeepAliveCount=200` failed, a connection to `A,B?tcpKeepAlive=true` in the same JVM contacted only B; without the failed connection first it contacted A, then B.
  - fact: Run: with `sslmode=allow&tcpKeepAliveCount=200` the stub saw 2 connections, with `sslmode=disable` 1. `tcpKeepAliveIdle=32768` and `-1` fail the same way.
  - fact: The older call `setKeepAlive` at `ConnectionFactoryImpl.java:235` has the same shape: a `socketFactory` whose socket throws `SocketException` there gives the same `08001` (run).
- Reproducer:

  ```java
  // ...?tcpKeepAliveCount=200
  // current:  08001 The connection attempt failed.  (cause: SocketException: Invalid argument)
  // expected: an invalid-parameter error naming tcpKeepAliveCount and 200
  ```

- Proposed solution: F4's translation where the options are applied covers this, with its message for a rejected value and its requirement that `openConnectionImpl` neither record the host as failed nor try another. Translating to `PSQLException` alone does not stop either: the `catch (SQLException)` at `ConnectionFactoryImpl.java:457-467` does both. If F4's fix is deferred, this is deferred with it.
- Retest: `tcpKeepAliveCount=200`, `tcpKeepAliveIdle=0` and `tcpKeepAliveInterval=-5` each give an error whose message contains the property name and the value. With a two-host URL the second host is not contacted, and a following connection in the same JVM still tries the first host.

## Class C3: Property texts omit how the options behave in this driver

Root cause: The texts follow the JDK option descriptions and leave out the tcpKeepAlive dependency, the unset value and the unsupported case.

### F7 minor: The text of the three new properties does not say that they have no effect unless `tcpKeepAlive=true`, which is off by default. (formats,naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:916-938` · Confidence: high

- Problem: A user who sets only `tcpKeepAliveIdle=30` gets no probe at all, with no error or warning. libpq users do not expect this, since libpq enables keepalives by default.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:234-235` sets SO_KEEPALIVE from `tcpKeepAlive` alone (default `false`); lines 237-250 set the three options independently of it.
  - fact: A run with `tcpKeepAliveIdle=30` only shows SO_KEEPALIVE=false and TCP_KEEPIDLE=30.
  - fact: The JDK documentation of `jdk.net.ExtendedSocketOptions.TCP_KEEPIDLE` ties probing to the option: "When the SO_KEEPALIVE option is enabled, TCP probes a connection that has been idle for some amount of time."
  - fact: None of the new texts in `PGProperty.java`, `BaseDataSource.java`, `README.md:131-133` or `use.md:328-335` mentions `tcpKeepAlive`.
- Proposed solution: State the dependency in the three property descriptions, the README rows, the `use.md` entries and the setter comments. The description of `tcpKeepAliveIdle` would read: `The number of seconds of idle time before keep-alive initiates a probe. Takes effect only when tcpKeepAlive is true. Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available. The default value for this idle period is system dependent, but is typically 2 hours.` The alternative is a behavior change: setting any of the three turns keep-alive on unless `tcpKeepAlive=false` is given.
- Retest: With only one of the three properties set, either SO_KEEPALIVE is on, or the user gets an error or warning naming `tcpKeepAlive`, or that property's description, README row and docs entry state the requirement.

### F8 minor: The new option entries do not say that setting one where it is unsupported fails the connection, or that unset keeps the operating system's value. (naive-reader,docs-pages)

`docs/content/documentation/use.md:328-335` · Confidence: high

- Problem: "Only supported from JDK 11 onwards" reads as if the value were ignored on Java 8, so it may go into a URL shared by applications on several JDKs, and every connection from the Java 8 ones then fails. `Default null` is not a value a URL user can set.
- Evidence:
  - fact: `use.md:328-335` and `README.md:131-133` give `null` as the default and say only "Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available."; the `PGProperty` descriptions carry the same sentence.
  - fact: A run with the Java 8 classes and `tcpKeepAliveIdle=30` fails to connect.
- Proposed solution: Say both in the property descriptions, the README rows and `use.md`. For `tcpKeepAliveIdle`: `The number of seconds of idle time before keep-alive initiates a probe. Only supported from JDK 11 onwards and only when jdk.net.ExtendedSocketOptions is available; elsewhere, setting it makes the connection fail. If unset, the operating system's value applies.`
- Retest: Each of the three entries states what unset means and what happens on an unsupported runtime, and that matches what a connection with the property set does there.

## Class C5: Tests do not state what each platform must do

Root cause: The tests gate on the production support lookup, so neither the supported nor the unsupported outcome is asserted on its own terms.

### F11 minor: `socketSettings` and `pGStreamSettings` skip every keep-alive option assertion when the JDK 11 option lookup fails, so they pass with the lookup broken. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607` · Confidence: high

- Problem: Each set and assertion is guarded by the production lookup under test, so a wrong class loader or class name turns both into checks of the older settings, reported as passed. Only the randomly selected `keep_alive` CI jobs would fail.
- Evidence:
  - fact: `ConnectionTest.java:547-571` and `580-607` wrap the sets and `assertEquals` calls in `if (...isTcpKeep...Supported())`.
  - fact: On JDK 25 with `EXTENDED_SOCKET_OPTIONS_CLASS_NAME` changed to `jdk.net.NoSuchOptions`, `./gradlew :postgresql:test --tests '*ConnectionTest.pGStreamSettings' --tests '*ConnectionTest.socketSettings'` against a stand-in server reports 2 tests, 0 failures, 0 skipped.
- Reproducer:

  ```java
  // production: EXTENDED_SOCKET_OPTIONS_CLASS_NAME = "jdk.net.NoSuchOptions"
  // current: both tests pass; expected on JDK 11+ Linux: they fail
  assertTrue(ExtendedSocketOptionAccessorImpl.INSTANCE.isTcpKeepCountSupported());
  ```

- Proposed solution: Where the platform is known to have the options (JDK 11+ on Linux), require support and assert unconditionally; elsewhere report the keep-alive checks as skipped, in a way that still runs the buffer-size checks.
- Retest: On JDK 11+ Linux, with the option lookup forced to fail, both tests fail; the same when only the `TCP_KEEPINTERVAL` lookup fails.

### F14 minor: Nothing tests what a configured keep-alive option does where it is unsupported (Java 8 implementation). (tests)

`pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:27-30` · Confidence: high

- Problem: Neither the outcome of connecting with a property set nor the stub's `false`/`null` answers, which the `PGStream` copy relies on, is asserted.
- Evidence:
  - fact: `ConnectionTest.java:580-588` sets each property only if `isTcpKeep*Supported()`.
- Proposed solution: A test that runs where the options are unsupported and asserts the intended result of connecting with a property set.
- Retest: On Java 8, a test connects with `tcpKeepAliveCount`, and with one of the other two, and asserts the specified outcome.

## Held until the code is settled

### F17 minor: No commit message states what a user gets: the new properties, their Java 11 requirement, or the failure where unsupported. (change-description)

no line · Confidence: high

- Problem: `git log` does not record why the options exist or under which conditions they work.
- Evidence:
  - fact: The feature commit 6703088, `Allow setting of KeepAlive options in JDBC driver`, has no body, and the later commits are bare subjects.
  - fact: CONTRIBUTING.md "Git Commit Guidelines": header `<type>: <subject>`, and "The body should include the motivation for the change and contrast this with previous behavior."
- Proposed solution: Give the commit that survives the merge a `feat:` subject naming the `tcpKeepAlive*` properties, and a body with the problem, the conditions (Java 11, `tcpKeepAlive=true`, the behavior where unsupported) and the issue number.
- Retest: The surviving commit message names the three properties, their runtime requirement and the behavior where unsupported, in the repository's format.

### F18 minor: The branch carries fix-up commits and merges from main; squash it before merging. (change-description)

no line · Confidence: high

- Problem: If the commits land individually, `git log` and `git bisect` get broken intermediate states.
- Evidence:
  - fact: `git log 29bbe0268c..1d9b3a8f` shows 17 commits, 5 of them merges; the last four fix code the branch itself added.
  - fact: Of the last 40 first-parent commits of the base branch, none is a merge.
- Retest: The range to merge has no merge commit and no commit that only repairs an earlier commit of the range.

## Needed to complete the review

- Do the Windows JDKs that the CI matrix uses support TCP_KEEPCOUNT, TCP_KEEPIDLE and TCP_KEEPINTERVAL? If one does not, every connection in a keep_alive=yes job on it fails.
