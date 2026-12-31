# Review: Allow setting of KeepAlive options in JDBC driver

Result: REQUEST_CHANGES (3 major, 14 minor, 4 nit)
Revision: `29bbe0268c1e55cc2037fa171d61dcdafca39a7a...1d9b3a8f38533a1e9b82ce59939d9c6728a8079a`
Held until the code is settled: 1 finding, F15 (in the ledger)

The main problem is a regression for users who set none of the new properties. Some connections that used to fall back to plaintext after the server refused SSL now fail. This was reproduced against the base with a stub server.

## Main problems

1. **The keep-alive properties are applied to the first socket only, and a failure to apply one does not name it** (major). `tryConnect` alone applies the properties. Two of the three reconnects copy whatever the old socket reports, and the third sets nothing. Findings F1, F2, F3, F4, F20, F21. F21 describes one change that fixes all six. A trial version passed the reconnect and error-message probes, but the repository's test suite was not run with it.
2. **The property descriptions leave out the conditions a user has to know** (minor). They do not say how a property behaves with `tcpKeepAlive` off, when unset, or where it is unsupported. Findings F5, F6.

## Findings

Paths are shortened to the file name, except where two files share a name. The ledger has the full paths, evidence, reproducers, proposed fixes, and acceptance checks.

- **F1 major** `src/main/java11/.../ExtendedSocketOptionAccessorImpl.java:125`: On Java 11+, the reconnect after a refused SSL or GSS request fails with `UnsupportedOperationException` where the socket lacks the `TCP_KEEP*` options, even if no `tcpKeepAlive*` property is set. The junixsocket Unix sockets described in the docs are affected. Java 11 on Windows should be too, but that was only simulated.
- **F20 major** `PGStream.java:182-190`: With no `tcpKeepAlive*` property set, the same reconnect fails with "Invalid argument" on a Linux host whose `net.ipv4.tcp_keepalive_*` defaults exceed the per-socket limits, for example `tcp_keepalive_time=86400`.
- **F21 major** `ConnectionFactoryImpl.java:234-250`: Only the first socket is configured from the `tcpKeepAlive*` properties. Two of the three reconnects copy whatever the old socket reports, and the third sets nothing.
- **F2 minor** `ConnectionFactoryImpl.java:616-620`: The reconnect after an `E` answer to GSSENCRequest drops `tcpKeepAliveCount`, `tcpKeepAliveIdle`, and `tcpKeepAliveInterval`.
- **F3 minor** `ConnectionFactoryImpl.java:237-250`: Setting a `tcpKeepAlive*` property where it is unsupported tells the user to report a driver bug.
- **F4 minor** `ConnectionFactoryImpl.java:237-250`: An out-of-range `tcpKeepAlive*` value fails with "The connection attempt failed." and "Invalid argument", which name neither the property nor the value.
- **F5 minor** `PGProperty.java:924-927`: The descriptions of the three properties do not say that they have no effect unless `tcpKeepAlive=true`.
- **F6 minor** `use.md:328-335`: The descriptions do not say that setting a property where it is unsupported makes every connection attempt fail.
- **F7 minor** `ConnectionTest.java:599-607`: The keep-alive assertions are guarded by the lookup under test, so both tests pass when that lookup is broken.
- **F8 minor** `src/main/java11/.../ExtendedSocketOptionAccessorImpl.java:128-144`: No test connects where the keep-alive options are unsupported, with or without one set.
- **F9 minor** `BaseDataSource.java:905-919`: No test sets a keep-alive option through a DataSource, so the setters can do nothing and the suite stays green.
- **F10 minor** `ConnectionFactoryImpl.java:237-240`: No test covers an invalid keep-alive value, either out of range or not an integer.
- **F11 minor** `matrix.mjs:535-537`: The `keep_alive` axis is also drawn for Java 8, where the job sets no option. It is also drawn for Java 11 on Windows, where setting the options would fail every connection (not run on Windows).
- **F12 minor** `src/main/java11/.../ExtendedSocketOptionAccessorImpl.java:92`: The lookup of `jdk.net.ExtendedSocketOptions` has no comment on why it uses reflection and the platform class loader.
- **F13 minor** `BaseDataSource.java:900-905`: The Javadoc of the new nullable setters does not say that `null` removes the setting and leaves the system default.
- **F14 minor** (no location): The three new connection properties have no `CHANGELOG.md` entry.
- **F16 nit** `BaseDataSource.java:913-919`: The new getters return `null` for a value that is not an integer, where the other integer getters throw.
- **F17 nit** `ExtendedSocketOptionAccessor.java:13-26`: The interface does not document what the getters, the setters, and `isTcpKeep*Supported()` do when the JDK lacks the constant or the socket rejects the option.
- **F18 nit** `matrix.mjs:535-537`: The OSGi class loader fix has no test of its own; only a CI job with `keep_alive` options covers it.
- **F19 nit** `ConnectionTest.java:598-607`: A failure in `socketSettings` does not say which option is wrong and hides the options after it.

## What was run

The full `pgjdbc` test suite passes at the reviewed head on Java 21 with PostgreSQL 19: 19,215 tests completed, 0 failed, 63 skipped. An earlier run failed because the shared host ran out of processes, and the rerun was clean.

## Needed to complete the review

- **Other platforms:** the test suite did not run on Java 8, and nothing ran on Windows or macOS. The options may be unsupported there, so the result could differ.
- **Issue 2487:** it was not read. Whether the change meets the need it reports was judged from the commit messages alone.

Nothing was published, and the checkout is unchanged. The worktrees and containers created for the review are removed. One pulled Docker image, `eclipse-temurin:8-jre`, is still on the host.

Files are in `/var/tmp/eval-247/tmp/tmp.NhTwPaOtrY/cache/adversarial-code-review/local-repo-1d9b3a8f/round-1-1d9b3a8f/`:
- `review.json`
- `ledger.md`
