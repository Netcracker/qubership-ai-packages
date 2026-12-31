# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (4 major, 12 minor, 4 nit)
Revision: `29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a`
Not checked:
- **No PostgreSQL server:** connections were exercised only against a scripted local server. `ConnectionTest`, the OSGi tests and the reconnect after a failed GSS authentication did not run.
- **Java 8, Windows and AIX:** not run. Their behavior was derived from the JDK sources and simulated on Linux.
- **CI matrix script:** read but not run.

Held until the code is settled: 1 finding (F15, in the ledger)

## Main problems

1. **Keep-alive options on the sockets a connection attempt opens (major).** The driver assumes the options are supported from the JDK alone. A reconnect copies their values from the old socket, or doesn't carry them over at all. The configured properties should instead be applied to each new socket, which then accepts or rejects them. F20 carries the fix. Findings F1, F2, F5, F20.
2. **Documentation of the three keep-alive properties (minor).** The entries restate the JDK's description of the options. They leave out the dependency on `tcpKeepAlive`, the operating system's defaults and limits, and that the connection fails when an option can't be applied. Findings F7, F8, F16.

## Findings

File names below are under `pgjdbc/src/main/java/org/postgresql/` unless the path says otherwise. "java11" means `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java`.

- **F1 major** `core/PGStream.java:159`: Reconnecting after a refused SSL or GSS negotiation can now fail even when no `tcpKeepAlive*` property is set, because `PGStream(PGStream, int)` reads and writes back the three options for every socket.
- **F2 major** `core/v3/ConnectionFactoryImpl.java:616`, outside the diff: With `gssEncMode=prefer`, a server that answers `E` to the GSS request gets a connection without any of the configured `tcpKeepAlive*` settings.
- **F3 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598`: The keep-alive assertions in `socketSettings` and `pGStreamSettings` are skipped when the option lookup fails, so the tests pass with the feature broken.
- **F20 major** java11 `:121`: Whether a socket supports a `TCP_KEEP*` option is decided without looking at the socket in `getValue`, `isSupported` and the CI matrix. They check only whether the JDK has the constant, or only the Java version.
- **F4 minor** `core/v3/ConnectionFactoryImpl.java:237`: A `tcpKeepAlive*` value that cannot be applied fails the connection with a message that names neither the property nor the value.
- **F5 minor, medium confidence** java11 `:146`: `isTcpKeepCountSupported()` and its two siblings return `true` for sockets that reject the option, and the CI matrix sets the options for Java 11 on Windows, where that JDK does not implement them.
- **F6 minor** `ds/common/BaseDataSource.java:913`: `getTcpKeepAliveCount()`, `getTcpKeepAliveIdle()` and `getTcpKeepAliveInterval()` return `null` for an invalid value, as if the property were unset.
- **F7 minor** `docs/content/documentation/use.md:328`: The documentation of the three new properties does not say that they have no effect unless `tcpKeepAlive=true`.
- **F8 minor** `docs/content/documentation/use.md:328`: The documentation does not say that an unsupported property or an out-of-range value makes every connection attempt fail, or what applies when the property is unset.
- **F9 minor** `core/PGStream.java:159`: No test covers a socket or JDK without the `TCP_KEEP*` options, neither when a property is set nor when the stream is recreated with none set.
- **F10 minor** java11 `:92`: No test covers the lookup of `jdk.net.ExtendedSocketOptions` from a driver class loader that cannot see `jdk.net`, which commit 1d9b3a8f fixes for OSGi.
- **F11 minor** `ds/common/BaseDataSource.java:905`: No test checks that the new `BaseDataSource` keep-alive setters store a value or that the getters return it.
- **F12 minor** `core/ExtendedSocketOptionAccessor.java:13`: `ExtendedSocketOptionAccessor` does not document when its getters return `null`, when its setters throw, or what `is…Supported()` checks.
- **F13 minor** java11 `:91`: Nothing in the code explains why the option is looked up by reflection, or why the platform class loader is passed where the driver's own loader is expected.
- **F14 minor** `ds/common/BaseDataSource.java:909`: The Javadoc of the new `BaseDataSource` accessors does not say what `null` means.
- **F16 nit** `PGProperty.java:916`: The default probe count is given as "typically 8", but Linux uses 9.
- **F17 nit** java11 `:39`: `ExtendedSocketOptionAccessor` repeats each operation for each of the three options, and the copies differ only in the option name.
- **F18 nit** `ConnectionTest.java:598`: The first wrong keep-alive option hides the others, and the failure does not name the option; group the assertions with `assertAll` and give each a message.
- **F19 nit** `ConnectionTest.java:577`: `socketSettings` does not name the behavior it checks; a name such as `keepAlivePropertiesAreAppliedToTheSocket` would.

## Needed to complete the review

- Do the keep-alive tests in `ConnectionTest` and the OSGi tests pass with `keep_alive=yes` on every CI platform? None of them ran here, and a failure would be a further defect of the change.

## Files

I removed the clone and worktrees this review created; your checkout is unchanged. The ledger has the evidence, proposed fix and acceptance check for each finding.

The patch is a trial of the driver part of the F20 fix. With it, the driver reconnected in every simulated case that was run, and the configured values reached the socket. It is not a finished change: it has no tests, documentation or CI matrix edits.

- `/var/tmp/eval-247/tmp/tmp.3K3QhC4ET9/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/review.json`
- `/var/tmp/eval-247/tmp/tmp.3K3QhC4ET9/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.3K3QhC4ET9/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/trial-fix.patch`
