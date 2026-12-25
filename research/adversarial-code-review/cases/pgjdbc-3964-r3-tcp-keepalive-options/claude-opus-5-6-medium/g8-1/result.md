# Review: Allow setting of KeepAlive options in JDBC driver (issue-2487)

Result: REQUEST_CHANGES (4 major, 14 minor, 5 nit)
Revision: `29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a`
Held until the code is settled: 1 finding (in the ledger). It is one of the 14 minor findings.

Not checked:
- **Windows:** nothing ran on a real Windows machine. The failures there come from the JDK source and a simulation on Linux.
- **PostgreSQL server:** none was available, so the changed connection tests and any fully authenticated session did not run. Connection setup ran only against a stub server.
- **OSGi and Java 8:** the OSGi class loader fix was only read, not run in a container. The Java 8 variant ran only on later Java versions.

The result counts only defects this change makes, so it leaves out F4, which is major but older than the change.

## Main problems

1. **A reconnect depends on keep-alive options that nobody configured (major).** The copy constructor of `PGStream` reads the options back from the old socket instead of keeping the configured values. Every reconnect therefore depends on whether the JDK, the security policy and both sockets support them. Fixing F22 also fixes F1, F8, F23 and F24, and lets the test F15 asks for pass. Findings F1, F8, F15, F22, F23, F24.
2. **The option lookup keeps only the text of its failure (minor).** `createIntegerSocketOption` reduces the lookup exception to `e.getMessage()`, a nullable string that loses the exception type. Findings F10, F21.

## Findings

Paths are shortened: `core/`, `ds/` and `PGProperty.java` are under `pgjdbc/src/main/java/org/postgresql/`, and `java11/…` is `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java`.

**Major**

- **F1 major** `java11/…:121`: Reconnecting after an `E` reply to SSLRequest or a failed GSS authentication throws `UnsupportedOperationException` when the socket does not support the keep-alive options. This happens even if no `tcpKeepAlive*` property is set.
- **F2 major, medium confidence** `.github/workflows/matrix.mjs:535`: The `keep_alive` CI axis can select Windows with Java 11, where setting these options makes every connection fail.
- **F3 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`: `socketSettings` and `pGStreamSettings` pass when the option lookup is broken, because each keep-alive assertion runs only if the code under test reports the option as supported.
- **F4 major, pre-existing** `core/v3/ConnectionFactoryImpl.java:616`: The keep-alive settings are lost when the driver reconnects after a server answers `E` to the GSS encryption request. `tcpKeepAlive` was already lost there before this change, and the new settings are lost the same way. Fix it here after F22, or track it separately.
- **F22 major** `core/PGStream.java:159`: Eight places in the driver decide by different rules whether a socket supports the keep-alive options. Keep the configured values in `PGStream`, so that a reconnect does not have to ask.

**Minor**

- **F5 minor** `core/v3/ConnectionFactoryImpl.java:237`: An unsupported or rejected keep-alive value fails the connection with a message that does not name the property. An unsupported one also asks the user to report a driver bug.
- **F6 minor** `PGProperty.java:916`: The descriptions of the three new properties do not say that they take effect only with `tcpKeepAlive=true`.
- **F7 minor** `docs/content/documentation/use.md:328`: The documentation does not say that connecting fails where the options are unsupported, or that the platform matters as well as the JDK version.
- **F8 minor** `java11/…:146`: `isTcpKeepCountSupported` and its two siblings return `true` where the socket does not support the option.
- **F9 minor** `ds/common/BaseDataSource.java:909`: The three new getters return `null` for a malformed value, which reads as "not set", while the existing integer getters throw.
- **F10 minor** `java11/…:99`: The lookup-failure message repeats the class name instead of saying that the class was not found.
- **F11 minor** `core/ExtendedSocketOptionAccessor.java:13`: The interface comment wrongly says that Java 11 as the baseline makes it unnecessary. It does not say what the methods do when an option is unavailable.
- **F12 minor** `java11/…:92`: No comment says why the option is looked up by reflection and through the platform class loader.
- **F13 minor** `java11/…:92`: The OSGi class loader fix has no test that sets the new properties in the OSGi container.
- **F14 minor** `java11/…:128`: No test sets one of the properties where the options are unavailable, so neither the failure nor its message is checked.
- **F15 minor** `core/PGStream.java:159`: No test copies a `PGStream` whose socket does not support the keep-alive options.
- **F16 minor** `ds/common/BaseDataSource.java:905`: No test sets a value through the new data source accessors, so a setter that does nothing or writes another property passes.
- **F23 minor** `core/PGStream.java:182`: Reconnecting writes keep-alive values that nobody configured to the new socket, and fails when that socket rejects them.

**Nit**

- **F18 nit** `PGProperty.java:916`: "Typically 8" is wrong for Linux, where the default number of keep-alive probes is 9.
- **F19 nit** `java11/…:92`: `ClassUtils.forName` with `ClassLoaderStrategy.DRIVER` is given the platform class loader as the driver's. Call `Class.forName(name, false, loader)` instead.
- **F20 nit** `java11/…:39`: The accessor repeats the same three methods for each option, in an interface and two implementations, although only the option differs.
- **F21 nit, medium confidence** `java11/…:129`: The error branch for a missing `lookupFailureMessage` can never run.
- **F24 nit** `java11/…:92`: Under a security manager, reconnecting fails with `AccessControlException` unless the policy grants `getClassLoader`, even if no `tcpKeepAlive*` property is set.

## Files

Nothing was published, and your checkout is unchanged. I removed the review's worktrees and kept its records. The evidence, proposed fixes and acceptance checks for each finding are in the ledger.

Both files are in `/var/tmp/eval-247/tmp/tmp.1rA4v3eTqe/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/`:
- `review.json`
- `ledger.md`
