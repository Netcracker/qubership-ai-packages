# Review: pgjdbc: loginTimeout falls back to DriverManager.getLoginTimeout() (fixes #879)

Result: REQUEST_CHANGES (5 major, 8 minor, 3 nit)
Revision: `fd86e66007c4fa1fdefde29600f157b1cd5238a4...ede2da1898aee4e503e1041c133dbf95322fa4a8`
Not checked: no PostgreSQL server was available, so no real login was exercised and runtime claims come from probes against local stand-in sockets. Maven is not installed (the repository has no Gradle build of its own), so the project's build was not run. Coverage was measured with a temporary Gradle build, where most tests fail without a server. The text of issue #879 was not available.
Held until the code is settled: 2 findings (in the ledger)

The most serious problem is F1: `sslmode=require` set only in `driverconfig.properties` is now ignored, and the driver connects in plaintext without an error.

## Main problems

1. **The fallback depends on knowing which settings the caller gave** (major): no single rule decides this across layered `Properties` and `DataSource` state. Findings F1, F2.
2. **The login timeout tests cannot observe which timeout applies** (major): the new tests connect to a responsive server, where any timeout value gives the same result. Findings F4, F5.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:529`: `parseURL` now drops every value held in the `Properties` defaults chain, so `connect` ignores `driverconfig.properties` and the default user name, and `getPropertyInfo` ignores the caller's `info`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1083`: a `DataSource` configured with `setUrl` or `setLoginTimeout(0)` still ignores `DriverManager.setLoginTimeout`, although the change claims the fallback whenever no value is set.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:650`: an unparsable or empty `loginTimeout` now fails the connection instead of logging a warning, and no commit footer declares the break or its remedy.
- **F4 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:93`: `testUseDriverManagerLoginTimout` passes without the `DriverManager` fallback it is meant to test.
- **F5 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112`: no test fails when an explicit `loginTimeout` is ignored or loses to the `DriverManager` value.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:653`: `DriverManager.getLoginTimeout() * 1000` is now multiplied as `int`, so a value above 2147483 seconds overflows and drops or shortens the limit. The fix is `* 1000L`.
- **F7 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85`: `testBadTimeout` accepts any exception, so it does not check the invalid-parameter error that `getFloat` adds.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112`: the two new tests reset the `DriverManager` timeout only on success, so a failure leaks 5 s into later tests.
- **F9 minor** `docs/documentation/head/connect.md:248`: the `loginTimeout` documentation does not describe the `DriverManager` fallback, the effect of an explicit `0`, or what an invalid value does.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:646`: the `@return` of `timeout()` still says the value comes from the URL, but it can now come from `DriverManager`.
- **F13 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94`: the new test names misspell "Timeout" as "Timout" and do not say which value wins.
- **F14 nit** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:544`: the new error message says "must be an float"; say "must be a number".
- **F15 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:190`: the `connect` Javadoc cites `DriverManager#loginTimeout`, a private JDK field, and does not say that a URL parameter also overrides it.
- **F16 nit** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:532`: `getFloat` documents `PSQLException` for a value it cannot convert, but throws `NullPointerException` for an absent property with no default.

## Older than this change

These do not affect the result. They turned up while checking every place that decides whether the caller set a setting.

- **F17 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:630`: differing rules decide whether the caller gave a setting, so layered values are missed and stored built-in defaults count as the caller's. Follow-up issue: not filed.
- **F18 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:590`: a short-form URL overwrites a `PGHOST`, `PGPORT` or `PGDBNAME` held in the `Properties` defaults with the built-in value. Follow-up issue: not filed.
- **F19 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1187`: a `DataSource` restored from JNDI ignores later credentials, including those passed to `getConnection(user, password)`. Follow-up issue: not filed.
- **F20 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/osgi/PGDataSourceFactory.java:40`: `PGDataSourceFactory` silently ignores settings held in the defaults chain of the caller's `Properties`. Follow-up issue: not filed.
- **F21 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:680`: `getLoadBalanceHosts` returns whether the property is set, not its value. Follow-up issue: not filed.
- **F22 minor, medium confidence, question, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:574`: should a `//host/db` URL without a port override a `PGPORT` property with 5432? Follow-up issue: not filed.

F17–F22 are older than this change, and this is a local review, so there is no tracker to file issues in.

## Files

The ledger has the evidence, suggested fixes and acceptance checks for every finding, including the two held ones about commit messages and history.

- `/var/tmp/eval-247/tmp/tmp.5Sm4EYkP3r/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/review.json`
- `/var/tmp/eval-247/tmp/tmp.5Sm4EYkP3r/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/ledger.md`

Nothing was published or committed, the checkout's files are unchanged, and the temporary worktrees are removed.
