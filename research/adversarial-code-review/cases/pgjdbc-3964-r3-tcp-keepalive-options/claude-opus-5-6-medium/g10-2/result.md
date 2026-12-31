# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (2 major, 14 minor, 6 nit)
Revision: 29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a
Not checked: The names of the three new properties were not judged by a reader who had not seen the change, because the reviewer of the option names had already read the diff.
Held until the code is settled: 2 findings (in the ledger)

## Main problems

1. **Socket options on a reconnected stream (major):** a reconnected stream gets its socket options from the old socket, or not at all, instead of from the connection properties. Findings F1, F2; F1 carries the fix.
2. **Outcome when a keep-alive option cannot be applied (minor):** `tryConnect` does not decide what happens when an option is unsupported or its value is rejected, so generic handlers do. Findings F3, F8.
3. **Reflective lookup of the option constants (minor):** the accessor finds the constants by reflection and takes a successful lookup for support, instead of asking the socket. Findings F4, F14, F20, F21.
4. **What the option entries leave out (minor):** the documentation text omits the preconditions, the failure, and the default that a user needs to choose a value. Findings F10, F11, F12.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159`: The SSL and GSS fallback reconnect now fails for connections that set none of the new keep-alive properties.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616`: The reconnect after the server answers the GSS encryption request with `E` drops every configured socket option except `socketTimeout`, the three new keep-alive options included.
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237`: A keep-alive option that is unsupported or out of range fails the connection with a message that does not name the property, and for an unsupported one asks the user to report a driver bug.
- **F4 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:146`: `isTcpKeepCountSupported()` and its siblings return true wherever the option constant exists, also where the socket rejects the option.
- **F5 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`: The keep-alive tests skip every new assertion when the option lookup fails, so they pass with the feature broken.
- **F6 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92`: No test that always runs covers the OSGi class loader fix, and reverting it leaves the keep-alive tests green.
- **F7 minor** `.github/workflows/matrix.mjs:535`: The `keep_alive` CI axis can select Windows with Java 11, where every connection fails, and Java 8, where the job name says `keep_alive` but no option is set.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:580`: No test sets a keep-alive property that cannot be applied: an unsupported option, as on Java 8, or a value the socket rejects, such as 0.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905`: No test checks that the new data source setters store a value or that the getters return it.
- **F10 minor** `docs/content/documentation/use.md:328`: The documentation does not say that `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval` do nothing unless `tcpKeepAlive=true`.
- **F11 minor** `docs/content/documentation/use.md:328`: The option entries do not say that an unsupported option fails the connection, and they name the wrong condition for support.
- **F12 minor** `docs/content/documentation/use.md:328`: `Default null` does not say that the operating system's keep-alive settings apply.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19`: `ExtendedSocketOptionAccessor` does not document when a getter returns `null`, when a getter or setter throws, or what the `isTcpKeep*Supported()` methods report.
- **F14 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92`: Nothing explains why `createIntegerSocketOption` looks the option up by reflection or passes the platform class loader as the driver class loader.
- **F17 nit** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909`: The new `BaseDataSource` getters return `null` for a value that is not an integer, where the existing integer getters throw.
- **F18 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`: A failed option assertion in `socketSettings` or `pGStreamSettings` does not name the option and hides the ones after it.
- **F19 nit** `docs/content/documentation/use.md:328`: The type of the new options is written `integer`, where the other integer options on the page use `int`.
- **F20 nit** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:100`: `Its lookup failed with message <jdk.net.ExtendedSocketOptions>` drops the exception type, so the text does not say that the class was not found.
- **F21 nit, medium confidence** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:129`: The branch for a missing lookup message is never reached.
- **F22 nit** `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19`: The accessor repeats the same three methods for each of the three options; one set of three methods with the option as a parameter does the same.

## Needed to complete the review

- Do `ConnectionTest.pGStreamSettings`, `ConnectionTest.socketSettings`, and the OSGi tests pass at the reviewed head? They need a PostgreSQL server, which the review did not have. A failure would be a further defect.

Nothing was published, and the checkout is unchanged. The worktrees created for the review are removed.

Files, in `/var/tmp/eval-247/tmp/tmp.4QDwr3iZes/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/`:
- `review.json`
- `ledger.md` (evidence, proposed solutions, and acceptance checks for every finding)
