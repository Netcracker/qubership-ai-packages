# Review: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties (#879)

Result: REQUEST_CHANGES (6 major, 7 minor, 4 nit)
Revision: fd86e66007c4fa1fdefde29600f157b1cd5238a4...ede2da1898aee4e503e1041c133dbf95322fa4a8
Held until the code is settled: 1 finding (in the ledger)

The most urgent problem is F1: `parseURL` now drops `Properties` defaults. Connections with no explicit `user` fail, and `sslmode=require` set only in `driverconfig.properties` silently produces a plaintext connection.

The existing suite passed under JDK 8 (4718 tests, 0 failures, 18 skipped) and covers all changed executable lines. It still misses F1, and the new timeout tests cannot detect a broken fallback (F5).

## Main problems

1. Whether a connection setting was set is decided differently at each place (major): configured values get dropped or overwritten, and stored defaults block fallbacks. Findings F1, F2, F18, F21.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:529`: `parseURL` drops every value held in the `Properties` defaults chain. `connect` ignores `driverconfig.properties` and the default user, and `getPropertyInfo` ignores the caller's properties.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1083`: `DriverManager.getLoginTimeout()` is still ignored after `setUrl`, which stores `loginTimeout=0` as if the user had set it.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:648`: an empty or non-numeric `loginTimeout` used to log a warning and connect. It now fails the connection, with no breaking-change note or migration path.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:653`: `DriverManager.getLoginTimeout() * 1000` now multiplies as `int` and overflows above 2147483 seconds.
- **F5 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94`: both new `DriverManager` timeout tests pass when the driver ignores the setting or gives it the wrong precedence.
- **F18 major** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:630`: no single test decides whether a setting was set. In 7 places a fallback overrides a configured value, or a stored default blocks a fallback.
- **F6 minor** `docs/documentation/head/connect.md:248`: the `loginTimeout` documentation does not mention the `DriverManager` fallback, or that `loginTimeout=0` overrides it.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:650`: `Connection attempt timed out.` does not say which timeout expired.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:645`: the `timeout()` Javadoc still says the value comes from the URL.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:537`: `getFloat()` throws `NullPointerException`, not the documented `PSQLException`, for an unset property with no default.
- **F10 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85`: `testBadTimeout` accepts any exception.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100`: the new tests reset the JVM-wide login timeout only on success.
- **F21 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:630`: `isPresent` and `getSetString` report a value held in the defaults chain as unset.
- **F14 nit** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:544`: the error message says `must be an float`; write `must be a number`.
- **F15 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:190`: the `connect()` Javadoc names a `DriverManager#loginTimeout` member that is not public API, and gives no unit.
- **F16 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94`: the new test names misspell `Timeout` and do not say what each checks.
- **F17 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:649`: the initial `result = 0L` is always overwritten; return from each branch instead.

## Older than this change

- **F19 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:590`: a host, port or database name held in `Properties` defaults is overwritten for URLs without `//`. Follow-up issue: not filed.
- **F13 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:263`: an invalid `loginTimeout` is logged at SEVERE and then rethrown. Follow-up issue: not filed.
- **F20 minor, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:583`: a `//host` URL with no port or database overwrites a configured `PGPORT` or `PGDBNAME`. Follow-up issue: not filed.
- **F22 minor, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:249`: `setLoginTimeout(0)` blocks the `DriverManager` timeout. Follow-up issue: not filed.
- **F23 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/osgi/PGDataSourceFactory.java:40`: the OSGi factory drops settings held in the defaults chain. Follow-up issue: not filed.

This is a local review, so there is no tracker to file these in.

## Before acting on this

- **F2 and F18:** `setUrl` behaves the same before and after the change. F2 counts against this change because the commits claim a fallback that `setUrl` data sources never get. Much of what F18 lists is also older; its proposed fix in the ledger separates what this change owes from what was already wrong.
- **Issue #879:** its text was not available, so intent was checked against the commit messages only.
- **Build:** on JDK 25 the Maven build fails in `StreamWrapper.java`, which this change does not touch.
- **Mutation testing:** the build has no mutation tool, so none was run.

Nothing was published, and the checkout is unchanged. The review's temporary worktrees are removed. Files are in `/var/tmp/eval-247/tmp/tmp.6f563pY7xd/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/`:
- `ledger.md`: every finding with its evidence, proposed fix and acceptance check
- `review.json`
