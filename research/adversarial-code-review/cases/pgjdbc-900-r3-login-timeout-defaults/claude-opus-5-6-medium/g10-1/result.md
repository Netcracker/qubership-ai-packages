# Review: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

Result: REQUEST_CHANGES (2 major, 10 minor, 2 nit)
Revision: `fd86e66007c4fa1fdefde29600f157b1cd5238a4...ede2da1898aee4e503e1041c133dbf95322fa4a8`
Not checked: I did not run the repository's test suite or log in to a real PostgreSQL server, because neither Maven nor a server was available. I compiled the driver directly on JDK 25 and ran it against stub servers, so behavior on Java 6 to 8 is unchecked too.
Held until the code is settled: 1 finding (F13, minor: squash the seven commits; in the ledger)

The intended fallback works: with no `loginTimeout` set, the driver now uses the `DriverManager` value. The `parseURL` change made to support it causes the main regression (F1). In my runs, a connection that named no user sent an empty user name. `ssl=true` set only in `driverconfig.properties` was ignored, so the driver connected without requesting SSL. The base does neither.

## Main problems

1. `LoginTimeoutTest` does not check what the driver did with the timeout (major): the added and changed tests check only whether `getConnection` returned or threw, not which timeout applied or which error ended the attempt. Findings F2, F10.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/Driver.java:531`: `parseURL` drops every property its `defaults` argument inherits, so connections lose `driverconfig.properties` and the OS user name, and `getPropertyInfo` ignores `info`.
- **F2 major** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:99`: The two `DriverManager` login timeout tests pass without the fix, because they only check that a connection opens.
- **F3 minor** (commit 0eb302a): An unparsable or empty `loginTimeout` now fails the connection, and only the commit body says so, not its subject or a Breaking Changes footer.
- **F4 minor** (commit ede2da1): The message says it fixes `PGProperty.isPresent`, but the commit changes what the public `Driver.parseURL` returns.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:653`: `DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast, so a login timeout above 2147483 seconds becomes a wrong or negative one.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/Driver.java:190`: The `connect` Javadoc names `DriverManager#loginTimeout`, which callers cannot look up, and does not say what an explicit 0 does.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:537`: `PGProperty.getFloat` documents `PSQLException` but throws `NullPointerException` when the property is unset and has no default.
- **F9 minor** `README.md:203`, outside the diff: The user documentation still gives `loginTimeout` a default of 0 and does not mention the `DriverManager` fallback.
- **F10 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85`: `testBadTimeout` accepts any exception, so it also passes when the connection fails for another reason.
- **F11 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100`: The new tests leave `DriverManager`'s login timeout at 5 seconds when the connection attempt throws.
- **F12 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107`: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` do not say which case failed.
- **F14 nit** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:544`: The new error message reads "must be an float"; it should be "must be a float".
- **F15 nit** `pgjdbc/src/main/java/org/postgresql/Driver.java:646`: The Javadoc of `timeout` still says "the timeout from the URL", though an unset `loginTimeout` now gives the `DriverManager` value.

## Older than this change

- **F6 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087`: A `DataSource` configured with `setUrl` ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F6 in.

Nothing was published. No tracked file of the checkout changed, and the review's worktrees are removed. The review's code-mapping tool left a git-ignored `.ast-bro/` cache directory in the checkout.

The ledger holds the evidence, proposed fix and acceptance check for each finding:

- `/var/tmp/eval-247/tmp/tmp.niYXkW6n5e/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/review.json`
- `/var/tmp/eval-247/tmp/tmp.niYXkW6n5e/cache/adversarial-code-review/local-repo-ede2da18/round-1-ede2da18/ledger.md`
