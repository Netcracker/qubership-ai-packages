# Review: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

Result: REQUEST_CHANGES (2 major, 11 minor, 2 nit)
Revision: `fd86e66007c4fa1fdefde29600f157b1cd5238a4...ede2da1898aee4e503e1041c133dbf95322fa4a8`
Held until the code is settled: 1 finding (F15, squash the commits; in the ledger)

The result line counts F15, but not the two pre-existing findings, F3 and F5.

## Main problems

1. **The login timeout tests do not measure when an attempt ends** (major): no test sets an upper limit on how long an attempt against a server that never answers may take. The tests therefore pass whatever timeout the driver computes. Findings F2, F3.

F1 stands alone and is the most serious defect: the change breaks connection settings that worked before it.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:531`: `parseURL` drops every property that `defaults` itself inherits. The driver therefore ignores `driverconfig.properties`, the default user name, and the `info` passed to `getPropertyInfo`. With `ssl=true` only in that file, it now connects in plaintext.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94`: The two new `DriverManager` login timeout tests pass without the fix, so no test covers the behavior this change adds.
- **F3 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:650`: No test fails when the driver ignores the `loginTimeout` property or converts it to the wrong unit. The author can fix it here or in a follow-up.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:653`: The `DriverManager` timeout is multiplied as an `int`, so it overflows above 2147483 seconds.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:650`: A `loginTimeout` that is not a number now fails the connection, and no commit footer records this as a breaking change.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:537`: `getFloat` documents a `PSQLException` for a value it cannot convert, but throws `NullPointerException` when the property is unset and has no default.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:544`: The error for a bad `loginTimeout` reads "must be an float". The article is wrong, and it names a Java type where users know a number of seconds.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:190`: The new `connect` Javadoc does not say that a `loginTimeout` in the URL counts or that zero turns the limit off. It also names a private field of `DriverManager`.
- **F10 minor** `docs/documentation/head/connect.md:248`: The documentation of `loginTimeout` does not mention the `DriverManager` fallback, and the README still gives 0 as the default.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85`: `testBadTimeout` accepts any exception, so it passes when the connection fails for another reason.
- **F12 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100`: The new tests leave the global `DriverManager` login timeout at 5 seconds when the connection fails; restore it in `finally`.
- **F13 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107`: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` misspell "Timeout" and do not say which case failed.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:529`: Commit ede2da1 says it fixes `PGProperty.isPresent`, but it changes `Driver.parseURL`.
- **F16 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:646`: The Javadoc of `timeout` says the value comes from the URL, but it can also come from the properties or from `DriverManager`.
- **F17 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:649`: `timeout` initializes `result` to `0L`, a value both branches overwrite; return from each branch instead.

## Older than this change

- **F5 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087`: A `DataSource` configured with `setUrl` ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it. Follow-up issue: not filed.

This review targets a local clone, so there is no tracker to file the F5 follow-up in.

## Needed to complete the review

- **Real server:** nothing ran against a real PostgreSQL server. Successful logins under a login timeout, and the `LoginTimeoutTest` cases that connect, were checked only against a local stub. A failure there would add a finding.
- **Issue #879:** it could not be read, so the intended behavior comes from the commit messages. A further requirement in the issue would be unchecked.

F1 was reproduced by running the base and the head against a local socket, and the suggested fix restored the base behavior. Maven is not installed, so coverage and mutation testing ran through a throwaway Gradle build. In that build 4212 of 4455 tests failed, nearly all because no server was listening.

The checkout is unchanged, and the worktrees created for the review are removed. The problems, evidence, and proposed fixes are in the ledger.

Files, in `/var/tmp/eval-247/tmp/tmp.he3Ca16z37/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/`:
- review.json
- ledger.md
