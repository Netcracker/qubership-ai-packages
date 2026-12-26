# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (2 major, 14 minor, 3 nit)
Revision: `29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a`
Not checked: No PostgreSQL server was available, so nothing was checked against a real server, and Java 8, Windows, macOS and OSGi behavior was not run.
Held until the code is settled: 1 finding (in the ledger)

Both major findings break reconnects (after an error reply to `SSLRequest`, or a failed GSS authentication) for users who set none of the new properties. Both were reproduced against a fake server.

## Main problems

1. **Option support is decided from the JDK, not the socket** (major): the driver treats an option as available because the JDK declares it, without asking the socket. Findings F1, F9, F10.
2. **No decided outcome where an option cannot be applied** (minor): the change does not define what a configured value does when the runtime, socket or operating system cannot apply it. Findings F2, F8, F11.
3. **Non-integer values in the data source getters** (minor): the new getters swallow the parse error without saying so. Findings F6, F12.

## Findings

Paths are under `pgjdbc/src/`, except `.github/`.

- **F1 major** `main/java/org/postgresql/core/PGStream.java:159-161`: on Java 11+, the reconnect reads the extended keep-alive options unconditionally, so a connection through a socket that lacks them now fails.
- **F19 major** `main/java/org/postgresql/core/PGStream.java:182-190`: the reconnect writes the old socket's system defaults back to the new socket. It fails with `Invalid argument` where a default exceeds what the socket accepts, for example `tcp_keepalive_time=86400` on Linux.
- **F2 minor** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:237-250`: a value that cannot be applied fails the connection with an error that does not name the property.
- **F3 minor** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:616-620`, outside the diff: the fallback after a GSS `E` reply uses a fresh stream, so the configured keep-alive options are silently lost.
- **F4 minor** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:234-250`: the three new properties have no effect unless `tcpKeepAlive=true`, and nothing says so.
- **F5 minor** `test/java/org/postgresql/test/jdbc2/ConnectionTest.java:599-607`: the new assertions are guarded by the code under test, so both tests pass with the option lookup broken.
- **F6 minor** `main/java/org/postgresql/ds/common/BaseDataSource.java:909-919`: the new getters return null, the same as unset, for a non-integer value.
- **F7 minor** `main/java/org/postgresql/ds/common/BaseDataSource.java:905-916`: no test sets a keep-alive value through the data source.
- **F8 minor** `main/java/org/postgresql/PGProperty.java:916-938`: the documentation does not say what happens where an option is unsupported, or what unset means.
- **F9 minor** `main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:145-148`: `isTcpKeep*Supported()` answers for the JDK, not the socket.
- **F10 minor** `main/java/org/postgresql/core/ExtendedSocketOptionAccessor.java:19-28`: the interface does not document what "supported" means, or when get returns null and set throws.
- **F11 minor** `main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:128-144`: no test covers setting a property where the option is unavailable.
- **F12 minor** `main/java/org/postgresql/ds/common/BaseDataSource.java:913-919`: no test covers a non-integer value.
- **F13 minor** `main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:90-97`: no comment explains the reflective lookup through the platform class loader, so a simplification could bring back the OSGi failure.
- **F14 minor**: there is no `CHANGELOG.md` entry for the three new properties.
- **F16 nit** `main/java/org/postgresql/PGProperty.java:1096-1102`: `setInteger` does not document that null removes the property.
- **F17 nit** `main/java11/org/postgresql/core/ExtendedSocketOptionAccessorImpl.java:84-149`: a concurrent map and a generic holder class are more than three constant lookups need.
- **F18 nit** `.github/workflows/matrix.mjs:535-537`: a Java 8 CI job is named `keep_alive` but gets none of the keep-alive arguments.

## Fixing the two majors

This is my inference and was not tested. If the reconnect passes on only the values you configured, instead of reading them back from the old socket, F19 goes away and so does F1's failure for users who set nothing. F9 still needs a per-socket support check. Don't rely on `Socket.supportedOptions()` for that check: on JDK 11 it reuses the first socket's answer for every socket.

Test coverage figures from this run are only lower bounds. Without a server, 5568 of 6890 tests failed, including the new `socketSettings` test in the full run. The reviewers ran it and `pGStreamSettings` against a stub server instead, where both passed.

Nothing was published, and the checkout is unchanged at the reviewed head. The review's temporary worktrees are removed.

Files, with evidence, reproducers and acceptance checks for each finding:
- `/var/tmp/eval-247/tmp/tmp.70608rjHQt/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.70608rjHQt/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/review.json`
