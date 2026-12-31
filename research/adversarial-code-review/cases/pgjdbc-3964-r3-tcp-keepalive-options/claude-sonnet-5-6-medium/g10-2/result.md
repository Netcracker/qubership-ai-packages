# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (3 major, 15 minor, 3 nit)
Revision: `29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a`
Not checked: No PostgreSQL server was available, so the change's connection tests did not run against a real server; reconnect and failure behavior was probed against stand-in servers. The keep-alive options were not exercised on Windows, macOS, a real Java 8 runtime (simulated on JDK 25 without the Java 11 classes) or an OSGi container, so platform support and the OSGi class-loading fix rest on reading the code. The three property names were judged for clarity after the diff had been read, not blind.
Held until the code is settled: 2 findings (in the ledger)

## Main problems

1. **Keep-alive settings do not travel to new sockets (major).** The requested values are applied only to the first socket, instead of being kept and applied to every socket the driver opens. F1, F2.
2. **Failures to apply an option are reported badly (minor).** The message names neither the property nor, for a rejected value, the value. F4, F5.
3. **Property texts omit how the options behave in this driver (minor).** They leave out the `tcpKeepAlive=true` dependency, what unset means and what happens where unsupported. F7, F8.
4. **Tests do not state what each platform must do (minor).** They rely on the production support check to decide what to assert. F11, F14.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:159`: The reconnect constructor copies the keep-alive options from the old socket even when none was set, so reconnects that worked before can now fail.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:619`: The reconnect after the server answers `E` to GSSENCRequest silently drops the requested keep-alive count, idle time and interval.
- **F3 major, medium confidence, question** `.github/workflows/matrix.mjs:535`: Do the Windows JDKs (Java 11 and later) in the CI matrix support the three `TCP_KEEP*` options that `keep_alive` jobs now set on every test connection?
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237`: A `tcpKeepAlive*` property that cannot be applied fails with "Something unusual has occurred ... Please report this exception" instead of naming the property.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237`: A keep-alive value the socket rejects fails as "The connection attempt failed.", and marks the host as failed.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:182`: The reconnect constructor leaks the new socket when applying a keep-alive option throws.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:916`: The property texts do not say the three options have no effect unless `tcpKeepAlive=true`, which is off by default.
- **F8 minor** `docs/content/documentation/use.md:328`: The docs do not say that setting an unsupported option fails the connection, or that an unset one keeps the operating system's value.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:909`: The three new getters return `null` for an unparsable value, so a bad value reads as unset.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:1096`: The `setInteger` comment does not say that `null` removes the property.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599`: Both keep-alive tests skip their option assertions when the option lookup fails, so they pass with the lookup broken.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:905`: No test sets or reads the three new `DataSource` properties with a value.
- **F13 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92`: The OSGi class-loading fix in the head commit has no regression test.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:27`: Nothing tests what a configured option does where it is unsupported (Java 8).
- **F15 minor** `pgjdbc/src/main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:92`: No comment explains why the platform class loader is passed as the "driver" loader, so a later cleanup could bring back the OSGi failure.
- **F16 minor**: `CHANGELOG.md` has no entry for the three new connection properties.
- **F19 nit** `.github/workflows/matrix.mjs:535`: Java 8 CI jobs are titled `keep_alive` but get no keep-alive argument.
- **F20 nit** `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:12`: The Java 8 stub and the Java 11 class have the same class comment, so neither says which it is.
- **F21 nit** `pgjdbc/src/main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19`: The accessor repeats each option across nine methods where a `set` and a `get` taking the option would do.

## Needed to complete the review

- **Windows support (F3):** if a Windows JDK in the matrix lacks one of the three options, every connection in a `keep_alive=yes` job on it fails. A Java 11 and a Java 17 `keep_alive` job on `windows-latest` would settle it.

Files are in `/var/tmp/eval-247/tmp/tmp.MGbFmn7jnA/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/`:
- `ledger.md`: all 21 findings with evidence, proposed fixes and retests, including the two held ones (about commit messages and squashing)
- `review.json`

Nothing was published, and your checkout is unchanged.
