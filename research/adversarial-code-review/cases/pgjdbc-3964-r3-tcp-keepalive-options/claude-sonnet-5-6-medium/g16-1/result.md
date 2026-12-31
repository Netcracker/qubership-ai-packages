# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (5 major, 12 minor, 5 nit)
Revision: 29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a
Not checked: Nothing was run on JDK 8, Windows, or macOS, and the CI matrix with its new `keep_alive` axis was not run, so behavior there comes from reading the driver and JDK sources. The security check did not read the declarations of the three new connection properties, the new integer property setter, or the accessor interface. The text of issue 2487 was not available, so the change was judged against its commit messages alone.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. Keep-alive support is inferred from a JDK field (major): the driver treats an option as supported when `jdk.net.ExtendedSocketOptions` declares it, without asking the socket. Findings F1, F3.
2. Property descriptions state only the JDK requirement (minor): one copied sentence about the JDK stands in for a description of how the settings behave. Findings F5, F7, F14.

## Findings

- **F1 major** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:121`: On Java 11+, the SSL and GSS reconnect throws `UnsupportedOperationException` on a socket without `TCP_KEEP*` support, even when no keep-alive property is set
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616`: The reconnect after a GSSENCRequest error reply drops the new keep-alive count, idle, and interval settings
- **F3 major, medium confidence** `.github/workflows/matrix.mjs:535`: On Windows with Java 11, the `keep_alive` CI jobs would fail: every test connection gets the keep-alive options, and `isTcpKeep*Supported()` answers true although the JDK cannot set them
- **F4 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`: The keep-alive tests skip their assertions when the driver's own option lookup fails, so they pass with the feature completely broken
- **F22 major** `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182`: The SSL and GSS reconnect fails with `SocketException: Invalid argument` on a host whose TCP keep-alive sysctl is above the per-socket limit, even when no keep-alive property is set
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:233`: `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` have no effect unless `tcpKeepAlive=true`, and neither the driver nor the docs say so
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237`: A keep-alive value the JDK or socket cannot apply fails the connection with a generic message that does not name the property
- **F7 minor** `docs/content/documentation/use.md:328`: The three property descriptions do not say what happens where an option is unsupported or what unset means
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905`: No test sets a keep-alive value through the data source, so setters that drop it and getters that return 0 pass the suite
- **F9 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128`: No test covers a keep-alive option that the JDK or platform does not support: neither the failure and its message nor the reconnect
- **F10 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:93`: The OSGi class loader fix has no test: putting the old class loader back leaves the keep-alive tests green
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:914`: No test gives a keep-alive property a value that is not a number or that the socket rejects
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909`: The new getters return `null` for a value that is not a number, which reads as unset, and their `@return` does not say so
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:900`: The new `BaseDataSource` setters have no summary sentence, so the Javadoc summary table shows only the JDK restriction
- **F15 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92`: Nothing explains why the option is looked up by reflection through the platform class loader, so a cleanup can easily bring back the OSGi failure
- **F16 minor** (changelog): The change adds three connection properties and has no CHANGELOG entry
- **F12 nit** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:84`: Three options known at compile time are cached in a `ConcurrentHashMap` through `computeIfAbsent`; hold them in three `static final` fields
- **F18 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:576`: The test name `socketSettings` states neither the scenario nor the expected outcome
- **F19 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:598`: The keep-alive assertions are chained bare `assertEquals` calls, so a wrong count hides whether idle and interval are wrong too; group them in `assertAll`
- **F20 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:591`: `socketSettings` copies the reflection that reads `pgStream` from `pGStreamSettings` instead of sharing a helper
- **F21 nit** `.github/workflows/matrix.mjs:535`: Java 8 CI jobs are named `keep_alive` although no keep-alive argument is passed to them

Nothing was published. The files are in `/var/tmp/eval-247/tmp/tmp.nTbMGaHdBr/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/`:
- `review.json`
- `ledger.md`
