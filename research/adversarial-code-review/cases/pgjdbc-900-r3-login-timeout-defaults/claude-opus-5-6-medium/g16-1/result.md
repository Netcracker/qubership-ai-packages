# Review: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

Result: REQUEST_CHANGES (3 major, 10 minor, 3 nit)
Revision: `fd86e66007c4fa1fdefde29600f157b1cd5238a4...ede2da1898aee4e503e1041c133dbf95322fa4a8`
Held until the code is settled: 1 finding (F13, in the ledger)

## Main problems

1. **The new timeout tests cannot fail (major):** both connect to a server that answers at once, and never observe which timeout applied. Findings F2, F3.
2. **The commit messages do not describe the change that lands (minor):** they record the steps of the work instead of the final change and its effect. Findings F12, F13.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:531`: `parseURL` drops every value held in the defaults of the `Properties` it is given. As a result, `connect` loses the OS user name and all of `driverconfig.properties`, including `ssl=true`, and `getPropertyInfo` ignores `info`.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:99-103`: `testUseDriverManagerLoginTimout` passes even when the driver ignores `DriverManager.getLoginTimeout()`.
- **F3 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112-117`: `testUseDriverManagerLoginTimout2` passes even when the `DriverManager` timeout overrides the `loginTimeout` property.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:653`: `DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast to `long`, so a very large login timeout becomes a sub-second one or none.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:650-651`: A malformed or empty `loginTimeout`, which used to be ignored, now fails the connection, and neither a commit subject nor a footer announces the break.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:537-546`: `PGProperty.getFloat` throws `NullPointerException` instead of the documented `PSQLException` when the property is unset and has no default.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:190-191`: The `connect` Javadoc names `DriverManager#loginTimeout`, a private field, and does not say that `loginTimeout=0` turns the `DriverManager` limit off.
- **F8 minor** `README.md:203`, outside the diff: The user documentation of `loginTimeout` still gives `0` as the default and does not mention the `DriverManager` fallback.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:417-418`, outside the diff: `Connection attempt timed out.` names neither the limit nor its setting, although the limit can now come from `DriverManager` as well as from `loginTimeout`.
- **F10 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:88-90`: `testBadTimeout` accepts any exception, so it passes when the server is down or an unrelated error is thrown.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100-103`: The two new tests leave the `DriverManager` login timeout at 5 seconds for the rest of the JVM when their connection fails.
- **F12 minor** (commit message): Commit `ede2da1` says it fixes `PGProperty.isPresent`, but it leaves `isPresent` alone and changes how `Driver.parseURL` treats its defaults.
- **F15 nit** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:544`: The new error message says "an float".
- **F16 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:646-648`: The comment on `timeout` still says the value comes from the URL, although it can come from the `Properties` argument or from `DriverManager`.
- **F17 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107`: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` differ only by a number and misspell `Timeout`.

## Older than this change

- **F14 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087-1089`: A `DataSource` configured with `setUrl` still ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it. Follow-up issue: not filed.

This review ran on a local revision, so there is no tracker to file a follow-up issue for F14 in.

Files, in `/var/tmp/eval-247/tmp/tmp.cCuwSe0FQE/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/`:

- `review.json`
- `ledger.md`: evidence, proposed fixes and acceptance checks for every finding
