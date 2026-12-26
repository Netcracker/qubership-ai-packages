# Review ledger: pgjdbc: loginTimeout falls back to DriverManager.getLoginTimeout() (fixes #879)

/var/tmp/eval-247/tmp/tmp.5Sm4EYkP3r/repo · revision ede2da1898aee4e503e1041c133dbf95322fa4a8

Result: REQUEST_CHANGES (5 major, 8 minor, 3 nit)
Axes run: measurements (coverage 13/13 changed lines and 4/4 branches, mutation 7 of 9 killed (6 by timeout); no PostgreSQL server, so 4228 of 4471 tests failed; see measure/README.md), correctness (single, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 1 of 63 lines (2%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), family-sweep (login-timeout-set swept, root cause F17); skipped: problem-fit (a bug fix; no claimed benefit to users or feature request), result-fidelity (no measurement, query result, converted value, or report is computed), concurrency-lifecycle (no thread, lock, shared-state, or ownership code changes), formats (no hand-written configuration format changes), helm-charts (no Helm chart), agent-instructions (no instruction file or decision record changes); failed: none
Not checked: No PostgreSQL server was available, so no real connection or login was exercised and the repository's tests that need a server were not run as written; runtime claims come from probes against local stand-in sockets; Maven is not installed, so the project's own build was not run; The text of issue #879 was not available, so the change was not checked against what the issue asks for

## Class C1: The login timeout tests cannot observe which timeout applies

Root cause: The new tests connect to a responsive server, where any timeout value gives the same result.

### F4 major: `testUseDriverManagerLoginTimout` passes without the `DriverManager` fallback it is meant to test. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:93-104` · Confidence: high

- Problem: The test only connects to a responsive server, which works with or without a timeout, so no test fails if `DriverManager.getLoginTimeout()` is ignored again.
- Evidence:
  - fact: `LoginTimeoutTest.java:100-102` sets the `DriverManager` timeout to 5, connects and closes; nothing asserts that a timeout applies.
  - fact: Against a stand-in server that completes the startup, the test passes with the base `Driver.java` and `PGProperty.java`, and with `Driver.java:653` replaced by `result = 0L;`.
- Reproducer:

  ```java
  // a server that accepts the connection and never answers (as TimeoutHelper does)
  DriverManager.setLoginTimeout(2);
  long start = System.currentTimeMillis();
  assertThrows(SQLException.class, () -> DriverManager.getConnection(silentUrl, props));
  assertTrue("gave up too late", System.currentTimeMillis() - start < 10000);
  // head: passes after about 2 s; with the fallback removed: fails
  ```

- Proposed solution: Assert that, with no `loginTimeout` property, an attempt against a server that accepts and never answers gives up at about the `DriverManager` value.
- Retest: A test sets only `DriverManager.setLoginTimeout`, connects to a server that does not answer, and fails when `timeout()` ignores that value or converts it to milliseconds wrongly.

### F5 major: No test fails when an explicit `loginTimeout` is ignored or loses to `DriverManager`'s value. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112-117` · Confidence: high

- Problem: `testUseDriverManagerLoginTimout2` claims the property overrides `DriverManager`, but against a responsive server either value connects. `testTimeoutOccurs` checks only a lower bound, so it also passes when the property is not applied and the helper closes the socket 30 s later.
- Evidence:
  - fact: `LoginTimeoutTest.java:113-116`: `DriverManager` 5, property `"0"`, then only connect and close.
  - fact: With the parsed property discarded (`result = 0L` on the property branch), the login timeout tests still pass against a stand-in server; `testTimeoutOccurs` takes 30 s instead of 5 s and asserts only `endTime > startTime + 2500`.
  - fact: With the `DriverManager` value made to win whenever it is non-zero, the same tests pass.
- Reproducer:

  ```java
  // a server that accepts the connection and never answers
  DriverManager.setLoginTimeout(10);
  props.setProperty("loginTimeout", "2");
  long start = System.currentTimeMillis();
  assertThrows(SQLException.class, () -> DriverManager.getConnection(silentUrl, props));
  assertTrue("gave up too late", System.currentTimeMillis() - start < 8000);
  // head: passes after about 2 s; property discarded or DriverManager wins: fails
  ```

- Proposed solution: Use the silent-server setup of F4, with the `DriverManager` value and the property far apart, and assert that the attempt gives up at about the property's value. If F4 is deferred, this is deferred with it.
- Retest: A test fails when the explicit property is discarded, and when a non-zero `DriverManager` value takes precedence over it.

## Class C2: The fallback depends on knowing which settings the caller gave

Root cause: No single rule decides whether the caller set a connection setting across layered Properties and DataSource state, and the new fallback depends on that answer.

### F1 major: `parseURL` now drops every value held in the `Properties` defaults chain, so `connect` ignores `driverconfig.properties` and the default user name, and `getPropertyInfo` ignores the caller's `info`. (correctness, compatibility, tests, change-reach, architecture, security)

`pgjdbc/src/main/java/org/postgresql/Driver.java:529-532` · Confidence: high

- Problem: `putAll` copies only a table's own entries. A connection without an explicit `user` sends an empty user name. Every setting in `driverconfig.properties` is lost, including `loginTimeout` and `sslmode`, so a deployment that requires SSL there connects in plaintext without an error. External callers of the public `parseURL` that pass layered `Properties` lose those values too. No test passes such values.
- Evidence:
  - fact: `Driver.java:529-531`: `Properties urlProps = new Properties();` ... `urlProps.putAll(defaults);`. The base had `new Properties(defaults)`.
  - fact: `Driver.java:220` builds `Properties props = new Properties(defaults);` over the driver defaults, and `Driver.java:484` builds `Properties copy = new Properties(info);`. Both are passed to `parseURL`.
  - fact: Run against a local socket with `sslmode=require` in `org/postgresql/driverconfig.properties` and no `user`: the base's first message is an `SSLRequest`; the head's is a plaintext startup message with an empty `user`.
  - fact: `PGProperty.java:630`: `getSetString` reads `properties.get(_name)`, which does not consult `Properties` defaults, so restoring the constructor alone leaves `isPresent` blind to inherited values.
  - fact: `PGPropertyTest.testDriverGetPropertyInfo` passes an empty `new Properties()` as `info`.
  - fact: With `new Properties(defaults)` restored and `getSetString` returning `properties.getProperty(_name)`, the same run gives `ssl=true` and `user=bob` for the reproducer and sends the `SSLRequest` again.
- Reproducer:

  ```java
  Properties d = new Properties();
  d.setProperty("ssl", "true");
  Driver.parseURL("jdbc:postgresql://localhost:5432/db", new Properties(d)).getProperty("ssl");
  // current: null, expected: "true"

  Properties info = new Properties();
  info.setProperty("user", "bob");
  new Driver().getPropertyInfo("jdbc:postgresql://localhost:5432/db", info);
  // current: "user" has value null, expected: "bob"
  ```

- Proposed solution: Keep the chain (`new Properties(defaults)`) and make the presence check follow it, for example by having `getSetString` return `properties.getProperty(_name)`. With the constructor restored alone, `timeout()` misses a `loginTimeout` the caller passed, because the parsed result then holds it only in its defaults. Add a test that supplies values through `info` and a defaults chain.
- Retest: `parseURL` returns values held one and two levels deep in the defaults of the `Properties` passed to it; `getPropertyInfo` reports the values of `info`; `loginTimeout` and `sslmode=require` set only in `driverconfig.properties` take effect; a connect without `user` sends `user.name`.

### F2 major: A `DataSource` configured with `setUrl` or `setLoginTimeout(0)` still ignores `DriverManager.setLoginTimeout`, although the change claims the fallback whenever no value is set. (correctness, change-reach, architecture)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1083-1089` (outside the diff) · Confidence: high

- Problem: `setUrl` stores every property's default, including `loginTimeout=0`, even when the URL has none. `getUrl()` passes it on, `timeout()` treats it as an explicit value, and the connection has no time limit. `setUrl` also resets settings made before it to the built-in defaults, and its URL parameters override `driverconfig.properties`; both happen at the base too.
- Evidence:
  - fact: `ds/common/BaseDataSource.java:1087-1088`: `for (PGProperty property : PGProperty.values()) { setProperty(property, property.get(p)); }`; `getUrl()` appends every property for which `isPresent` is true.
  - fact: Run with `DriverManager.setLoginTimeout(2)` against a server that never answers: `Driver.connect` without the property fails after 2 s at the head; a `DataSource` set up with `setUrl`, and one with `setLoginTimeout(0)`, are still waiting after 5 s. At the base all three are still waiting after 5 s, so the fallback is what this change claims to add.
  - fact: `javax.sql.CommonDataSource#setLoginTimeout`: "A value of zero specifies that the timeout is the default system timeout if there is one; otherwise, it specifies that there is no timeout."
  - fact: The commit subject of d3efe08 and 10f99d2 is "Use DriverManager.getLoginTimeout() if no value is set from conn properties".
  - fact: Run at the head and at the base `fd86e66`: after `setLoginTimeout(10); setConnectTimeout(7); setUrl("jdbc:postgresql://localhost/db")`, `getLoginTimeout()` is 0 and `getConnectTimeout()` is 10.
  - fact: Run at the base `fd86e66` with `loginTimeout=2` in `driverconfig.properties` against a server that never answers: `DriverManager.getConnection` gives up after 2 s, a `DataSource` set up with `setUrl` is still waiting after 6 s.
  - fact: `PGDataSourceFactory.java:56-57` calls `setUrl` whenever the `url` property is given, so an OSGi data source built that way behaves the same.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(2);
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUrl(url); // no loginTimeout in url; the server accepts and never answers
  ds.getUrl();    // contains loginTimeout=0
  ds.getConnection();
  // current: blocks with no limit, expected: fails after 2 s
  ```

- Proposed solution: Narrow the commit message that lands to connections made with a URL and `Properties` that carry no `loginTimeout`, state that a `DataSource` configured with `setUrl` or `setLoginTimeout(0)` still does not get the `DriverManager` value, and file an issue for that case (`setUrl` should record only what the URL sets, and zero should mean the system default). That issue also has to cover the reset of earlier settings and the override of `driverconfig.properties`.
- Retest: Either, with `DriverManager.setLoginTimeout(5)`, a `DataSource` set up through `setUrl` without `loginTimeout` and one with `setLoginTimeout(0)` both give up after 5 s, or the commit message that reaches main excludes both cases and an issue tracks them. The fix or the issue also covers a `setLoginTimeout(10)` made before `setUrl` and a `loginTimeout` set in `driverconfig.properties`.

## Findings without a class

### F3 major: An unparsable or empty `loginTimeout` now fails the connection instead of logging a warning, and no commit footer declares the break or its remedy. (compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/Driver.java:650-651` · Confidence: high

- Problem: URLs that connected before, such as `?loginTimeout=`, `?loginTimeout` or `?loginTimeout=10s`, fail with SQLState 22023 after an upgrade. An empty value can come from a templated URL with an unset variable. The change log is generated from commit messages, so an upgrading user is not told.
- Evidence:
  - fact: Run against a closed port: at the base `?loginTimeout=` and `?loginTimeout=zzzz` go on to open the connection (refused); at the head both fail before connecting with `loginTimeout parameter value must be an float but was: ...`.
  - fact: Commit 0eb302a body: "If loginTimeout property is not parsable as float value, it will throw an exception instead of silent warning with a default value." Its only footer is `fixes #879`; empty values and a remedy are not mentioned.
  - fact: CONTRIBUTING.md: "The footer should contain any information about **Breaking Changes**" and "we use the git commit messages to **generate the change log**".
- Reproducer:

  ```java
  // base: warning, then connects; head: PSQLException, SQLState 22023
  DriverManager.getConnection("jdbc:postgresql://localhost/test?loginTimeout=", user, password);
  ```

- Proposed solution: Either keep the warning and fall back for a bad value (`testBadTimeout`, which expects an exception, then changes with it), or add a Breaking Changes footer to the commit that lands: a non-numeric or empty `loginTimeout` now fails the connection; remove it or give a number of seconds.
- Retest: Either `?loginTimeout=`, `?loginTimeout` and `?loginTimeout=10s` connect as before, or a commit footer that reaches main names the break, including empty values, and the remedy.

### F6 minor: `DriverManager.getLoginTimeout() * 1000` is now multiplied as `int`, so a value above 2147483 seconds overflows and drops or shortens the limit. (correctness, reliability, least-surprise)

`pgjdbc/src/main/java/org/postgresql/Driver.java:653` · Confidence: high

- Problem: `DriverManager.setLoginTimeout(4294968)` makes a connect without a `loginTimeout` time out after 704 ms; a product that wraps negative removes the limit.
- Evidence:
  - fact: `Driver.java:653`: `result = (long) (DriverManager.getLoginTimeout() * 1000);`. The base had `(long) DriverManager.getLoginTimeout() * 1000`, which widens first.
  - fact: Run at the head with `setLoginTimeout(4294968)` against a server that never answers: `Connection attempt timed out.` after 705 ms.
- Suggestion:

  ```java
        result = DriverManager.getLoginTimeout() * 1000L;
  ```

- Retest: With `DriverManager.setLoginTimeout(4294968)`, and also with `4294969`, a connect to a server that answers after 2 s succeeds.

### F7 minor: `testBadTimeout` accepts any exception, so it does not check the invalid-parameter error that `getFloat` adds. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85-90` · Confidence: high

- Problem: The test also passes when the attempt fails for another reason, such as an unreachable server, a wrong password, or a bare `NumberFormatException` wrapped as "Something unusual has occurred".
- Evidence:
  - fact: `LoginTimeoutTest.java:88`: `} catch (Exception e) {` with the body `// Ignore - expected`.
  - fact: With `getFloat` reduced to `return Float.parseFloat(get(properties));`, `testBadTimeout` passes.
- Proposed solution: Catch `SQLException` and assert that its SQLState is that of `PSQLState.INVALID_PARAMETER_VALUE`.
- Retest: `testBadTimeout` fails when the bad value surfaces as a connection failure or as `PSQLState.UNEXPECTED_ERROR`.

### F8 minor: The two new tests reset `DriverManager`'s login timeout only on success, so a failure leaks 5 s into later tests; restore it in `finally` or `@After`. (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112-117` · Confidence: high

- Evidence:
  - fact: `LoginTimeoutTest.java:113-117` calls `setLoginTimeout(5)`, connects, then `setLoginTimeout(0)` with no `finally`; lines 100-103 have the same shape. The value is JVM-global.
  - inference: In a run without a server, `ConnectTimeoutTest.testTimeout` got "Connection attempt timed out" but passed alone, which this leak would explain.
- Retest: After either test fails at `getConnection`, `DriverManager.getLoginTimeout()` returns the value it had before the test.

### F9 minor: The `loginTimeout` documentation does not say that an unset value falls back to `DriverManager.getLoginTimeout()`, that `0` overrides it, or what an invalid value does. (change-reach, docs-pages)

`docs/documentation/head/connect.md:248-251` (outside the diff) · Confidence: high

- Problem: A user who reads the default `0` expects no timeout, but an application or container that called `DriverManager.setLoginTimeout` now gets one.
- Evidence:
  - fact: `docs/documentation/head/connect.md:250-251`: "Specify how long to wait for establishment of a database connection. The timeout is specified in seconds."
  - fact: `README.md:203` lists `loginTimeout` with default `0`, and the `PGProperty.LOGIN_TIMEOUT` description (`PGProperty.java:246-247`) says nothing about `DriverManager`.
- Proposed solution: State this under `loginTimeout` in `connect.md`, in short form in the `README.md` row, and in the `PGProperty.LOGIN_TIMEOUT` description.
- Retest: The `loginTimeout` entry in `connect.md` states the fallback, the effect of an explicit `0` and what an invalid value does; the `README.md` row and the property description do not contradict it.

### F10 minor: The `@return` of `timeout()` still says the value comes from the URL, but it can now come from `DriverManager`. (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:646` · Confidence: high

- Evidence:
  - fact: `Driver.java:646`: `@return the timeout from the URL, in milliseconds`; `Driver.java:653` returns `DriverManager.getLoginTimeout()` in milliseconds when the property is absent.
- Suggestion:

  ```java
     * @return the login timeout in milliseconds, from the {@code loginTimeout} property or, if that
     *     is absent, from {@link DriverManager#getLoginTimeout()}
  ```

- Retest: The doc comment of `timeout` names both sources of the value, or states no source.

### F13 minor: The new test names misspell "Timeout" as "Timout" and do not say which value wins. (tests, vocabulary)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94` · Confidence: high

- Problem: A failure report shows only the name, and the suffix `2` does not say that this case is the property overriding `DriverManager`.
- Evidence:
  - fact: `LoginTimeoutTest.java:94` `testUseDriverManagerLoginTimout`, `:107` `testUseDriverManagerLoginTimout2`.
- Proposed solution: Name each for its scenario and outcome, such as `driverManagerTimeoutAppliesWithoutProperty` and `propertyOverridesDriverManagerTimeout`.
- Retest: Both test names are spelled correctly and state which timeout applies.

### F14 nit: The new error message says "must be an float"; say "must be a number". (correctness, naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:544-545` · Confidence: high

- Evidence:
  - fact: Run at the head with `loginTimeout=zzzz`: `loginTimeout parameter value must be an float but was: zzzz`.
- Proposed solution: The message would read: `loginTimeout parameter value must be a number but was: zzzz`.
- Suggestion:

  ```java
        throw new PSQLException(GT.tr("{0} parameter value must be a number but was: {1}",
                getName(), value), PSQLState.INVALID_PARAMETER_VALUE, nfe);
  ```

- Retest: `loginTimeout=zzzz` fails with a grammatical message that names the property and the value.

### F15 nit: The `connect` Javadoc cites `DriverManager#loginTimeout`, a private JDK field, and does not say that a URL parameter also overrides it. (comments, vocabulary)

`pgjdbc/src/main/java/org/postgresql/Driver.java:190-191` · Confidence: high

- Evidence:
  - fact: `Driver.java:190-191`: "then it will default to DriverManager#loginTimeout value". The code calls `DriverManager.getLoginTimeout()`.
  - fact: `connect` merges URL parameters into the properties (`Driver.java:235`) before `timeout(props)`.
- Suggestion:

  ```java
     * <p>If neither the URL nor the properties set {@code loginTimeout} (in seconds), the driver uses
     * {@link DriverManager#getLoginTimeout()}.</p>
  ```

- Retest: The comment links `getLoginTimeout()` and says that the URL parameter and the property both override it.

### F16 nit: `getFloat` documents `PSQLException` for a value it cannot convert, but throws `NullPointerException` for an absent property with no default. (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:532-539` · Confidence: high

- Evidence:
  - fact: `PGProperty.java:540-542` passes `get(properties)` to `Float.parseFloat` and catches only `NumberFormatException`.
  - fact: Run at the head: `PGProperty.PASSWORD.getFloat(new Properties())` throws `java.lang.NullPointerException`.
- Proposed solution: Say in the `@param` or `@throws` text that the property must be set or have a default, or throw `PSQLException` for a null value.
- Retest: The doc comment and the behavior agree for `PGProperty.PASSWORD.getFloat(new Properties())`.

## Held until the code is settled

### F11 minor: The message of ede2da1 reports a `PGProperty.isPresent` fix, but the commit changes what `Driver.parseURL` returns. (change-description)

no line · Confidence: high

- Problem: A reader of `git log` or a bisect cannot tell that the public `parseURL` now copies its defaults into the result, which is the change that affects connections.
- Evidence:
  - fact: `git show --stat ede2da1` lists only `Driver.java` and `LoginTimeoutTest.java`; the main-code hunk replaces `new Properties(defaults)` with `putAll(defaults)` in `parseURL`.
- Proposed solution: Reword the message to name the `parseURL` change and its reason, or drop that wording if the change is reverted.
- Retest: Every commit message that reaches main for a change to `parseURL` names it and says what it now returns.

### F12 minor: Squash the seven commits: two share one subject, and later ones revert, respell and repair earlier ones. (change-description)

no line · Confidence: medium

- Evidence:
  - fact: d3efe08 and 10f99d2 have the same subject; aa5378e reverts the `Integer.parseInt` of 10f99d2; 7bc6bd8 fixes a typo added by 0eb302a.
  - fact: CONTRIBUTING.md: "we use the git commit messages to **generate the change log**".
  - inference: The base history shows no merge commits in what was read, so the branch commits would likely land one by one.
- Retest: The branch holds no commit that only corrects an earlier commit of the same branch.

## Older than this change

### F17 major, pre-existing: Whether the caller gave a connection setting is decided by differing rules, so layered values are missed and stored built-in defaults count as the caller's. (architecture)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:630-636` (outside the diff) · Confidence: high

- Problem: Readers use `get`, `getSetString`, `containsKey`, `putAll` or mere presence, which treat the defaults chain and values differently, and writers store built-in defaults as if the caller had set them. Fixing one place leaves the others wrong: restoring the chain in `parseURL` does not fix `containsKey`, `setUrl`, `setFromReference` or the OSGi factory.
- Evidence:
  - fact: `PGProperty.java:475` follows the defaults chain (`getProperty`); `PGProperty.java:631` does not (`properties.get`); `Driver.java:590-598` uses `containsKey`; `Driver.java:531` and `PGDataSourceFactory.java:43` use `putAll`.
  - fact: `BaseDataSource.java:1087-1088` (`setUrl`) and `:1187-1189` (`setFromReference`) write into the table that `isPresent` later reads as the caller's settings; `setUrl` writes built-in defaults.
  - fact: Runs at the head show wrong results at `Driver.java:531`, `Driver.java:590`, `BaseDataSource.java:680`, `BaseDataSource.java:1087`, `BaseDataSource.java:1187` and `PGDataSourceFactory.java:43`.
  - fact: Except the `putAll` in `parseURL`, these rules are the same at the base `fd86e66`: runs there give the same results for the short-form URL, `getLoadBalanceHosts`, `setUrl`, `setFromReference` and the OSGi factory. The change adds one more such place and makes `timeout()` depend on the answer.
- Proposed solution: Make `PGProperty.getSetString`/`isPresent` the one test for "the caller set it", following the defaults chain (`getProperty`), including in place of `containsKey` in `parseURL`, where a database name written in the URL still wins. Let the tables it reads hold only what the caller gave: a copy keeps the inherited values, as `Properties` defaults or, where entries are consumed by `remove` as in the OSGi factory, by copying every name of `stringPropertyNames()`; `setUrl` stores only what the URL sets (and decides whether it still clears earlier settings); settings kept in `DataSource` fields are not duplicated in the table; `DataSource.setLoginTimeout(0)` removes the entry, since zero means the system default there; and getters such as `getLoadBalanceHosts` return the value, not whether it is present. Only `PGProperty.get` supplies built-in defaults. Whether a `//host/db` URL implies port 5432 over a `PGPORT` property needs its own answer. Sites: `Driver.java:103`, `Driver.java:220`, `Driver.java:484`, `Driver.java:529`, `Driver.java:565`, `Driver.java:590`, `Driver.java:604`, `Driver.java:648`, `Driver.java:292`, `PGProperty.java:474`, `PGProperty.java:630`, `ds/common/BaseDataSource.java:249`, `ds/common/BaseDataSource.java:274`, `ds/common/BaseDataSource.java:679`, `ds/common/BaseDataSource.java:1059`, `ds/common/BaseDataSource.java:1083`, `ds/common/BaseDataSource.java:1116`, `ds/common/BaseDataSource.java:1168`, `ds/common/BaseDataSource.java:1187`, `ds/common/BaseDataSource.java:1200`, `osgi/PGDataSourceFactory.java:43`, `jdbc/PgConnection.java:628`, `ssl/MakeSSL.java:39`, `core/v3/ConnectionFactoryImpl.java:91`, `ssl/jdbc4/LibPQFactory.java:76`, `core/SocketFactoryFactory.java:33`, `jdbc/PgConnection.java:327`, `core/ConnectionFactory.java:47` (all under `pgjdbc/src/main/java/org/postgresql/`).
- Retest: With `loginTimeout` and `PGHOST` supplied only through a defaults chain, one and two levels deep, `connect` with a short-form URL and `PGDataSourceFactory` apply them; after `setUrl` or `setFromReference`, a setting the caller never gave is absent from `getUrl()`; with `DriverManager.setLoginTimeout(5)`, a `DataSource` after `setLoginTimeout(0)` gives up after 5 s; `getLoadBalanceHosts()` returns `false` after `setLoadBalanceHosts(false)`.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: `parseURL` tests `PGHOST`, `PGPORT` and `PGDBNAME` with `containsKey`, so a short-form URL overwrites a value held in the `Properties` defaults, such as `PGHOST` from `driverconfig.properties`, with the built-in one. (correctness)

`pgjdbc/src/main/java/org/postgresql/Driver.java:590-598` (outside the diff) · Confidence: high

- Problem: For a URL such as `jdbc:postgresql:mydb`, `connect` goes to `localhost:5432` although `driverconfig.properties` names another server. `containsKey` sees only a table's own entries, so keeping the defaults chain in `urlProps` does not fix this.
- Evidence:
  - fact: `Driver.java:590-598`: `if (defaults == null || !defaults.containsKey("PGPORT"))`, and the same for `PGHOST` and `PGDBNAME`, then `urlProps.setProperty(...)` with the built-in value.
  - fact: `Driver.java:220` puts the `driverconfig.properties` values in the defaults of the `Properties` that `connect` passes to `parseURL`.
  - fact: Run at the head: with `PGHOST=db.example` and `PGPORT=6000` as own entries, `parseURL("jdbc:postgresql:mydb", d)` returns them; with the same table wrapped as `new Properties(d)`, it returns `localhost` and `5432`.
  - fact: Run at the base `fd86e66`: the same layered table also gives `localhost` and `5432`, so the defect predates the change.
- Reproducer:

  ```java
  Properties d = new Properties();
  d.setProperty("PGHOST", "db.example");
  Driver.parseURL("jdbc:postgresql:mydb", new Properties(d)).getProperty("PGHOST");
  // current: "localhost", expected: "db.example"
  ```

- Proposed solution: Decide each of the three by a lookup that follows the defaults (`getProperty`), and keep the inherited values in the result. Keep a database name written in the URL distinct from a missing one, so that a `PGDBNAME` default does not replace it unless that precedence is intended.
- Retest: `parseURL("jdbc:postgresql:mydb", defaults)` returns `PGHOST` and `PGPORT` held one and two levels deep in the defaults of `defaults`, and a connect with such a URL and `PGHOST` set only in `driverconfig.properties` goes to that host.
- Disposition: follow_up
- Follow-up: not filed

### F19 major, pre-existing: `setFromReference` stores `user` and `password` also as URL parameters, so a `DataSource` restored from JNDI ignores later credentials, including those passed to `getConnection(user, password)`. (correctness)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1187-1189` (outside the diff) · Confidence: high

- Problem: The connection is opened as the referenced user with the referenced password, whatever `setUser`, `setPassword` or the arguments of `getConnection` say. `getUrl()` also holds the password in clear text, and a failed connect logs that URL.
- Evidence:
  - fact: `BaseDataSource.java:1187-1189` calls `property.set(properties, getReferenceProperty(ref, property.getName()))` for every `PGProperty`, including `USER` and `PASSWORD`, while `setProperty` (lines 1134-1139) keeps those two only in fields.
  - fact: `getUrl()` appends every property present in `properties`, and `Driver.parseURL` lets URL parameters override the `Properties` that carry the `getConnection` arguments.
  - fact: Run at the head: a `PGSimpleDataSource` rebuilt with `setFromReference(original.getReference())` has URL `...?user=alice&password=old`; after `setUser("bob")`, `getConnection()` and `getConnection("carol", "pw")` both send the startup user `alice`.
  - fact: `BaseDataSource.java:99-101` logs `getUrl()` at `SEVERE` when a connection fails.
  - fact: Run at the base `fd86e66`: the restored data source has the same URL and also logs in as `alice` after `setUser("bob")` and with `getConnection("carol", "pw")`.
- Reproducer:

  ```java
  PGSimpleDataSource copy = new PGSimpleDataSource();
  copy.setFromReference(original.getReference()); // user "alice"
  copy.getConnection("carol", "pw");
  // current: logs in as "alice", expected: "carol"
  ```

- Proposed solution: In `setFromReference`, keep the settings that the data source holds in fields out of `properties`, for example by passing each present value through `setProperty(property, value)`, and still remove from `properties` the names the reference lacks.
- Retest: After `setFromReference(original.getReference())`, `getUrl()` holds neither `user` nor `password`, and both `setUser("bob")` followed by `getConnection()` and `getConnection("carol", "pw")` log in as the new user.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: `PGDataSourceFactory` copies the caller's `Properties` with `putAll`, so settings held in their defaults chain are silently ignored. (correctness)

`pgjdbc/src/main/java/org/postgresql/osgi/PGDataSourceFactory.java:40-45` (outside the diff) · Confidence: high

- Problem: An OSGi caller that passes layered `Properties` gets a `DataSource` for `localhost` with no database, user or `loginTimeout`, and pool settings held in the defaults select an unpooled `DataSource`.
- Evidence:
  - fact: `PGDataSourceFactory.java:43`: `putAll(initialProperties);`; `configureBaseDataSource` then reads only `containsKey` and `entrySet`, which see own entries.
  - fact: Run at the head: with `serverName`, `databaseName`, `user` and `loginTimeout=5` in the defaults, `createDataSource` gives server `localhost`, an empty database, a null user and login timeout 0; with the same values as own entries it applies them.
  - fact: Run at the head: `createDataSource` with `maxPoolSize` in the defaults returns a `SimpleDataSource`.
  - fact: Run at the base `fd86e66`: the same call gives server `localhost` and login timeout 0.
- Reproducer:

  ```java
  Properties d = new Properties();
  d.setProperty("serverName", "db.example");
  BaseDataSource ds = (BaseDataSource) new PGDataSourceFactory().createDataSource(new Properties(d));
  ds.getServerName();
  // current: "localhost", expected: "db.example"
  ```

- Proposed solution: Copy the inherited names into the table too: after `putAll`, add each name of `initialProperties.stringPropertyNames()` with its `getProperty` value. Keeping `putAll` preserves the error for a non-string own value, which `stringPropertyNames()` alone would skip silently. An unknown name held in the defaults then fails as an own one does.
- Retest: `createDataSource`, `createConnectionPoolDataSource` and `createXADataSource` apply `serverName` and `loginTimeout` held one and two levels deep in the defaults of the argument, and `maxPoolSize` held there selects the pooling data source.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: `getLoadBalanceHosts` returns whether `loadBalanceHosts` is set instead of its value, so it returns `true` after `setLoadBalanceHosts(false)` or any `setUrl`. (correctness)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:680` (outside the diff) · Confidence: high

- Problem: A caller or a bean-based configuration tool reads that load balancing is on when the connection does not balance.
- Evidence:
  - fact: `BaseDataSource.java:680`: `return PGProperty.LOAD_BALANCE_HOSTS.isPresent(properties);`.
  - fact: Run at the head: a new `PGSimpleDataSource` gives `false`; after `setLoadBalanceHosts(false)` it gives `true`; after `setUrl("jdbc:postgresql://localhost/db")` it gives `true`.
  - fact: Run at the base `fd86e66`: the same three calls give `false`, `true`, `true`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setLoadBalanceHosts(false);
  ds.getLoadBalanceHosts();
  // current: true, expected: false
  ```

- Proposed solution: Return the property's value: `PGProperty.LOAD_BALANCE_HOSTS.getBoolean(properties)`.
- Retest: `getLoadBalanceHosts()` returns `false` after `setLoadBalanceHosts(false)`, after `setUrl` without the parameter, and after `setUrl` with `?loadBalanceHosts=false`.
- Disposition: follow_up
- Follow-up: not filed

### F22 minor, pre-existing: Should a `//host/db` URL without a port override a `PGPORT` set in the properties with 5432? (question) (correctness)

`pgjdbc/src/main/java/org/postgresql/Driver.java:574-583` (outside the diff) · Confidence: medium

- Problem: `parseURL` writes the built-in port as if the URL had set it, so a `PGPORT` from `info` or `driverconfig.properties` is discarded. If the URL form is meant to imply 5432, this is correct as it is.
- Evidence:
  - fact: `Driver.java:574`: `ports.append("/*$mvn.project.property.template.default.pg.port$*/");`, then `urlProps.setProperty("PGPORT", ports.toString());` at line 583.
  - fact: Run at the head (port template expanded to 5432): `parseURL("jdbc:postgresql://h/db", p)` with `PGPORT=6000` in `p` returns `PGPORT=5432`.
  - fact: The `PGProperty.PG_PORT` description says "may be specified directly in the JDBC URL".
  - fact: Run at the base `fd86e66`: the same call also returns `5432`.
- To check:

  ```java
  Properties p = new Properties();
  p.setProperty("PGPORT", "6000");
  Driver.parseURL("jdbc:postgresql://h/db", p).getProperty("PGPORT");
  // current: "5432"
  ```

- Proposed solution: If the property should apply, write the built-in port only where neither the URL nor the properties name one.
- Retest: Either the answer that a URL with a host and no port means 5432 whatever the properties say, or `parseURL("jdbc:postgresql://h/db", p)` returns 6000 for a `PGPORT` of 6000 held in `p` or in its defaults.
- Disposition: follow_up
- Follow-up: not filed
