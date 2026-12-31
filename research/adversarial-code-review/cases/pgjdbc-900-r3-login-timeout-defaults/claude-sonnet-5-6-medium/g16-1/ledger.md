# Review ledger: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties (#879)

/var/tmp/eval-247/tmp/tmp.6f563pY7xd/repo · revision ede2da1898aee4e503e1041c133dbf95322fa4a8

Result: REQUEST_CHANGES (6 major, 7 minor, 4 nit)
Axes run: correctness (single, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium. not read: 0 of 63 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium. not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage ran (13 of 13 executable lines, 4 of 4 branches); no mutation tool is configured), family-sweep (explicit-settings swept: 27 sites, 7 wrong, root-cause finding F18); skipped: problem-fit (the commits claim bug fixes, no user benefit or feature request is shown), result-fidelity (no value users read as a result is computed), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), formats (no hand-written format changed), helm-charts (no Helm chart), agent-instructions (no instructions or decision records changed); failed: none

## Class C1: Whether a connection setting was set is decided differently at each place

Root cause: No one test decides whether a connection setting was set: the places that copy, default, or store properties each use their own, so configured values are dropped or overridden and stored defaults block fallbacks (F18).

### F1 major: `parseURL` now drops every value held in the `Properties` defaults chain, so `connect` ignores `driverconfig.properties` and the default user, and `getPropertyInfo` ignores the caller's properties (compatibility, correctness, change-reach, architecture, security, tests)

`pgjdbc/src/main/java/org/postgresql/Driver.java:529-532` · Confidence: high

- Problem: `putAll` copies only a table's own entries. A connection with no explicit `user` sends none and fails. A TLS setting such as `sslmode=require` in `driverconfig.properties` is lost without an error, so the session goes in plaintext. External callers of the public `parseURL` that pass layered `Properties` lose those values too.
- Evidence:
  - fact: `Driver.java:220` `Properties props = new Properties(defaults);`, where `defaults` holds `user.name` and `driverconfig.properties`, then `Driver.java:235` `parseURL(url, props)`. `Driver.java:484-485` passes `new Properties(info)`, which has no entries of its own.
  - fact: Run against PostgreSQL 14 with `user=test` and `ApplicationName=fromDriverConfig` in `driverconfig.properties` and no `user` property: the base connects with that application name; the head fails with `FATAL: no PostgreSQL user name specified in startup packet`. `getPropertyInfo(url, {user=alice})` reports `alice` at the base and `null` at the head.
  - fact: Run with `sslmode=require` only in `driverconfig.properties`, against a socket that reads the first packet: the base sends `SSLRequest` (80877103), the head a plaintext startup message (196608).
  - fact: With the loop below in place of `putAll`, the same runs give the base results. No test in the change passes layered defaults to `parseURL`.
  - fact: `Driver.java:590-598` tests `defaults.containsKey`, which reads only the table's own entries. For `jdbc:postgresql:` with `PGHOST`, `PGPORT`, and `PGDBNAME` set one level down, `parseURL` returns `localhost`, `5432`, and an empty name at both the merge base and the head.
- Reproducer:

  ```java
  Properties defaults = new Properties();
  defaults.setProperty("user", "bob");
  Properties p = Driver.parseURL("jdbc:postgresql://localhost/test", new Properties(defaults));
  p.getProperty("user"); // base: "bob"; head: null
  ```

- Proposed solution: Copy every level of the defaults into the returned object, as direct entries so that `isPresent` still sees them, for example:
  
  ```java
  for (String propName : defaults.stringPropertyNames()) {
    urlProps.setProperty(propName, defaults.getProperty(propName));
  }
  ```
  
  Add a test that passes layered defaults to `parseURL`.
  
  This copy does not restore `PGHOST`, `PGPORT`, or `PGDBNAME` held only in the defaults for a URL without `//`: the `containsKey` checks at `Driver.java:590-598` still overwrite them, as they did before this change.
- Retest: A test passes `new Properties(defaults)` and a two-level chain to `parseURL` and gets back the inner values other than `PGHOST`, `PGPORT`, and `PGDBNAME`. A connection with no `user` property uses `user.name` or the value in `driverconfig.properties`; `sslmode=require` set only in that file makes the driver send `SSLRequest` first; `getPropertyInfo(url, info)` reports the `user` in `info`.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F2 major: `DriverManager.getLoginTimeout()` is still ignored for a data source configured with `setUrl`, because `setUrl` stores `loginTimeout=0` as if the user had set it (correctness, change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1083-1090` (outside the diff) · Confidence: high

- Problem: The commits claim the `DriverManager` value applies when no connection property sets one. After `setUrl` with a URL that names no `loginTimeout`, `getUrl()` carries `loginTimeout=0`, which counts as present, so the connection has no login timeout. `setUrl` stores every other default too: they go out as URL arguments that override `driverconfig.properties`, and `getLoadBalanceHosts()` returns `true`, both as before this change.
- Evidence:
  - fact: `BaseDataSource.java:1087-1088` `for (PGProperty property : PGProperty.values()) {` `setProperty(property, property.get(p));`, and `get` returns the default `"0"` for `LOGIN_TIMEOUT` (`PGProperty.java:246`).
  - fact: Run at the merge base and at the head: after `setUrl(url)`, `getUrl()` contains `loginTimeout=0`, and with `DriverManager.setLoginTimeout(1)` `getConnection` on a silent server ends only at the 4 s `socketTimeout` set in the URL, not after 1 s.
  - fact: Run at the merge base and at the head: after `setUrl("jdbc:postgresql://h/db")`, `getUrl()` also carries `socketTimeout=0`, `connectTimeout=10`, `ApplicationName=PostgreSQL JDBC Driver`, `loadBalanceHosts=false`, and others, and `getLoadBalanceHosts()` returns `true` (`BaseDataSource.java:680` returns presence). `PGDataSourceFactory.java:57` calls `setUrl` for a `url` property.
  - inference: Because `parseURL` writes URL arguments over the properties it is given, those stored defaults would override the same settings in `driverconfig.properties`.
  - fact: A data source configured with `setUrl` behaves the same at the merge base and at the head; the commits' claim that the `DriverManager` value applies when no property sets one is new and covers it.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(5);
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUrl("jdbc:postgresql://silent-host/test");
  ds.getConnection(); // expected: times out after 5 s; actual: no login timeout
  ```

- Proposed solution: `setUrl` should not store the default of a property the URL does not name. It resets such properties today, so remove an earlier value of a property that has a default instead of overwriting it with the default.
- Retest: With `DriverManager.setLoginTimeout(1)`, `ds.setUrl(<server that accepts and never answers>)` then `ds.getConnection()` times out after about 1 s, also after a round trip through `getReference`/`setFromReference`. A URL with `loginTimeout=3` keeps 3.

### F18 major: No one test decides whether a connection setting was set, so in 7 places a fallback overrides a configured value or a stored default blocks a fallback (architecture)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:630-636` (outside the diff) · Confidence: high

- Problem: Each place uses its own test: `Hashtable.get`, `containsKey`, `putAll`, `get` with the built-in default, or an unconditional write. Fixing one leaves the others wrong.
- Evidence:
  - fact: Wrong: `Driver.java:529-532` (`putAll`), `Driver.java:590-598` (`containsKey`), `Driver.java:554,583` (URL-form writes), `PGProperty.java:631` (`Hashtable.get`), `BaseDataSource.java:250` (`setLoginTimeout`), `BaseDataSource.java:1087-1088` (`setUrl` stores defaults), `PGDataSourceFactory.java:43` (`putAll`).
  - fact: Run at the merge base: the `parseURL` host, port, and database fallbacks and writes, `getSetString`, `setUrl`, `setLoginTimeout(0)`, and the OSGi copy give the same results as at the head. The `putAll` copy is new, and the `DriverManager` fallback that the `setUrl` default now blocks is what this change claims to add.
  - fact: Run at the head: `setSslMode("require")` followed by `setUrl` keeps `sslmode=require`, so `setUrl` must not remove every property that the URL lacks.
- Proposed solution: Make `PGProperty.getSetString` (and `isPresent` on it) the one test of whether a setting is set, reading through `getProperty` so that it walks the defaults chain. Keep one rule at every producer: a `Properties` holds only what someone set, and defaults are applied when the value is read.
  
  In this change:
  - `PGProperty.java:630` `getSetString`, `:595` `isPresent`: the shared test.
  - `Driver.java:529-532` `parseURL` copy: keep the chain or copy every level.
  - `BaseDataSource.java:1083-1089` `setUrl`: copy the values `getSetString` returns. For a property the URL does not name, remove an earlier value only where the property has a default; keep the others, such as `sslmode` set by its setter.
  
  Already wrong before this change (here or in a follow-up):
  - `Driver.java:590-598` `parseURL` fallbacks without `//`: write one only when the shared test says unset; a database the URL names still wins.
  - `Driver.java:554,583-584` `parseURL`, `//` form: give an address without a port the configured `PGPORT`, else the default, one per address; write `PGDBNAME` only when the URL names one or nothing else set it.
  - `BaseDataSource.java:249-251` `setLoginTimeout`: remove the property for 0.
  - `PGDataSourceFactory.java:40-45` `SingleUseProperties`: copy every level.
  
  Already right: `Driver.java:103-160` `loadDefaultProperties`, `:220-232` `connect` merge, `:292-307` logger setup, `:600-611` URL arguments, `:650` `timeout` (for the flat input it gets); `PGProperty.java:474-476` `get`; `BaseDataSource.java` `getUrl`, `setProperty`, the other setters, `getReference`, `setFromReference`, serialization; the data source object factories; `configureBaseDataSource`; the `getProperty` and `PGProperty.get` readers in `ConnectionFactoryImpl`, `ConnectionFactory`, `MultiHostChooser`, `PgConnection`, and `ExpressionProperties`.
- Retest: A setting other than host, port, and database that the URL does not name, placed one or two levels down the defaults chain or in `driverconfig.properties`, reaches the connection, and `isPresent` is true for it on layered `Properties`. A data source given a URL without `loginTimeout` through `setUrl` follows `DriverManager.getLoginTimeout()`, and keeps an `sslmode` set before the call.

### F21 minor, pre-existing: `PGProperty.isPresent` and `getSetString` report a property held in the `Properties` defaults chain as unset, while `get` returns its value (correctness)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:630-636` (outside the diff) · Confidence: high

- Problem: Both methods are public. A caller that passes layered `Properties` gets `false` for a configured setting and applies its fallback over it. The driver itself avoids this only by flattening the object in `parseURL`.
- Evidence:
  - fact: `PGProperty.java:631` `Object o = properties.get(_name);` reads only the table's own entries; `PGProperty.java:475` `return properties.getProperty(_name, _defaultValue);` walks the chain.
  - fact: Run at the head with `new Properties(d)` where `d` sets `loginTimeout=3`: `LOGIN_TIMEOUT.isPresent` is `false`, `LOGIN_TIMEOUT.get` is `"3"`.
  - fact: The merge base has the same `getSetString` and gives the same results.
  - inference: The change adds a caller that relies on this test (`Driver.java:650`) and works around its blindness to the defaults chain by flattening in `parseURL`; the fix is one line in a file the change already edits.
- Reproducer:

  ```java
  Properties d = new Properties();
  d.setProperty("loginTimeout", "3");
  PGProperty.LOGIN_TIMEOUT.isPresent(new Properties(d)); // expected: true; actual: false
  ```

- Proposed solution: Fixed by the shared test that F18 asks for. If that is deferred, this is deferred with it.
- Retest: `isPresent` is true and `getSetString` returns the value for a property set one and two levels down the defaults chain.
- Disposition: extend_scope
- Follow-up: not filed

## Findings without a class

### F3 major: An empty or non-numeric `loginTimeout`, which used to log a warning and connect, now fails the connection, with no Breaking Changes note or migration path (compatibility)

`pgjdbc/src/main/java/org/postgresql/Driver.java:648-656` · Confidence: high

- Problem: A URL such as `?loginTimeout=` (an unset template variable) or `?loginTimeout=10s` stops working on upgrade. Commit 0eb302a mentions the new exception, but nothing marks it as a breaking change or says what to change.
- Evidence:
  - fact: The base `timeout()` caught `NumberFormatException` and logged `Couldn't parse loginTimeout value: {0}`; the head calls `PGProperty.LOGIN_TIMEOUT.getFloat(props)`, which throws `PSQLException`.
  - fact: Run against PostgreSQL 14: `?user=test&loginTimeout=` and `?user=test&loginTimeout=10s` connect at the base and throw `loginTimeout parameter value must be an float but was: ...` at the head.
  - fact: `CONTRIBUTING.md` at the base: "The footer should contain any information about **Breaking Changes**".
- Reproducer:

  ```java
  DriverManager.getConnection("jdbc:postgresql://localhost/test?user=test&loginTimeout=");
  // base: warning, connects; head: PSQLException
  ```

- Proposed solution: Either keep the warning and fall back to the `DriverManager` timeout (and adjust `testBadTimeout`), or state the break in a Breaking Changes footer that tells users to remove or correct an empty or non-numeric `loginTimeout`.
- Retest: Either `loginTimeout=` and `loginTimeout=10s` connect as before, or the change states the break and what to set instead where users of the release will read it.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F4 major: `DriverManager.getLoginTimeout() * 1000` now multiplies as `int` and overflows for timeouts above 2147483 seconds (correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/Driver.java:653` · Confidence: high

- Problem: A large timeout wraps: `4294968` seconds becomes 704 ms, and `3000000` or `Integer.MAX_VALUE` becomes negative, which disables the timeout.
- Evidence:
  - fact: The base had `(long) DriverManager.getLoginTimeout() * 1000`; the head has `result = (long) (DriverManager.getLoginTimeout() * 1000);`.
  - fact: Run at the head against a silent server: after `setLoginTimeout(4294968)` the connection fails with `Connection attempt timed out.` after 705 ms; after `setLoginTimeout(3000000)` no login timeout fires.
- Suggestion:

  ```java
        result = DriverManager.getLoginTimeout() * 1000L;
  ```

- Retest: With `DriverManager.setLoginTimeout(4294968)` a connection to a silent server is not abandoned within a few seconds; `3000000` and `Integer.MAX_VALUE` give a positive millisecond timeout.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F5 major: Both new `DriverManager` timeout tests pass when the driver ignores the setting or gives it the wrong precedence, so neither the fallback nor the override is tested (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94-118` · Confidence: high

- Problem: Each test only connects to a healthy server, which succeeds with or without a 5 s limit.
- Evidence:
  - fact: With the base revision's `pgjdbc/src/main` and the head's tests, `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` both pass.
  - fact: At the head, replacing the `DriverManager` branch (`Driver.java:653`) with `result = 0L;`, or letting a nonzero `DriverManager` value win over the property (`Driver.java:650`), leaves all 8 `LoginTimeoutTest` tests green.
- Reproducer:

  ```java
  // A server that accepts and never answers; DriverManager limit of 1 s, no loginTimeout property.
  ServerSocket s = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"));
  Properties p = new Properties();
  p.setProperty("user", "dummy");
  p.setProperty("sslmode", "disable");
  DriverManager.setLoginTimeout(1);
  try {
    DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + s.getLocalPort() + "/dummy", p);
  } catch (Exception e) {
    assertEquals("Connection attempt timed out.", e.getMessage());
  }
  // head: passes in about 1 s. base, or the fallback replaced by 0: still hanging at a 20 s test timeout.
  ```

- Proposed solution: Test against a server that accepts and never answers (`testTimeoutOccurs` already has `TimeoutHelper`). For the fallback, set only `DriverManager.setLoginTimeout` to a small value and check that the attempt times out. For precedence, give `DriverManager` and the property clearly different limits and assert which one bounds the attempt, in both directions. Bound the test so that a missing limit fails it instead of hanging.
- Retest: A test fails when the `DriverManager` fallback is replaced by no timeout, and a test fails when a nonzero `DriverManager` value overrides the `loginTimeout` property.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F6 minor: The `loginTimeout` documentation does not say that an unset value now falls back to `DriverManager.getLoginTimeout()`, or that `loginTimeout=0` overrides it (change-reach, docs-pages)

`docs/documentation/head/connect.md:248-251` (outside the diff) · Confidence: high

- Problem: A process that already calls `DriverManager.setLoginTimeout`, possibly for another driver, can start getting `Connection attempt timed out.` after the upgrade, and the option's documentation gives no reason.
- Evidence:
  - fact: `docs/documentation/head/connect.md:250-251`: `Specify how long to wait for establishment of a database connection. The` / `timeout is specified in seconds.`
  - fact: `README.md:203` lists default `0`, and `PGProperty.java:242-247` says nothing about `DriverManager`.
  - fact: At the base, `timeout()` got the default `"0"` from `get()`, so the `DriverManager` value was used only when `loginTimeout` failed to parse.
- Proposed solution: State the fallback in the `connect.md` entry, the `README.md` row, and the `PGProperty` description. The description would read: `Specify how long to wait for establishment of a database connection, in seconds. If unset, DriverManager.getLoginTimeout() applies; 0 means no login timeout.` The `README.md` row would read: `| loginTimeout | Integer | 0 | Specify how long to wait for establishment of a database connection, in seconds. If unset, DriverManager.getLoginTimeout() applies; 0 means no login timeout.|`
- Retest: The three `loginTimeout` entries name the `DriverManager.getLoginTimeout()` fallback and the effect of an explicit 0.

### F7 minor: `Connection attempt timed out.` does not say which timeout expired, though it can now come from `DriverManager.setLoginTimeout` (telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:650-654` · Confidence: high

- Problem: A connection that sets no `loginTimeout` can now fail on a process-wide limit set elsewhere, and the reader is likely to look only at the connection properties.
- Evidence:
  - fact: `Driver.java:417`: `throw new PSQLException(GT.tr("Connection attempt timed out."),`; the message carries neither the limit nor its source.
  - fact: Run with only `DriverManager.setLoginTimeout(1)` against a silent server: the base waits until the 4 s `socketTimeout`; the head fails with `Connection attempt timed out.` after 1 s.
- Proposed solution: Put the limit and its source in the message. With `DriverManager.setLoginTimeout(5)` it would read: `Connection attempt timed out after 5 s, the limit set with DriverManager.setLoginTimeout. To use another limit for this connection, set the loginTimeout property.` With `loginTimeout=5`: `Connection attempt timed out after 5 s, the limit set by the loginTimeout property.`
- Retest: With only `DriverManager.setLoginTimeout(1)`, the timeout error names the 1 s limit and `DriverManager`; with `loginTimeout=1` it names the property.

### F8 minor: The `timeout()` Javadoc still says the value comes from the URL, but it now comes from the connection properties or from `DriverManager` (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:645-648` · Confidence: high

- Evidence:
  - fact: `Driver.java:646` `@return the timeout from the URL, in milliseconds`.
  - fact: `Driver.java:650-653` reads `PGProperty.LOGIN_TIMEOUT` from the merged properties, else `DriverManager.getLoginTimeout()`. At the base the `DriverManager` value was reached only when the property failed to parse.
- Suggestion:

  ```java
    /**
     * @return the login timeout from the connection properties, or else from
     *         {@link DriverManager#getLoginTimeout()}, in milliseconds
     */
    private static long timeout(Properties props) throws PSQLException {
  ```

- Retest: The `@return` names both sources.

### F9 minor: `getFloat()` throws `NullPointerException`, not the documented `PSQLException`, for an unset property that has no default (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:537-539` · Confidence: high

- Problem: `getFloat` is public, and a caller that catches `PSQLException` as the Javadoc says does not catch this. The only caller today, `loginTimeout`, has a default.
- Evidence:
  - fact: `PGProperty.java:537` `@throws PSQLException if it cannot be converted to float.`; line 542 `return Float.parseFloat(value);` catches only `NumberFormatException`.
  - fact: Run at the head: `PGProperty.SSL.getFloat(new Properties())` throws `java.lang.NullPointerException`.
- Reproducer:

  ```java
  PGProperty.SSL.getFloat(new Properties()); // NullPointerException; documented: PSQLException
  ```

- Proposed solution: Either turn a null value into the same `PSQLException` as other parse failures, or document that the property must have a value.
- Retest: `getFloat` on an unset property with no default gives the outcome the Javadoc states.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F10 minor: `testBadTimeout` accepts any exception, so it passes when the connection fails for a reason unrelated to the bad `loginTimeout` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85-90` · Confidence: high

- Problem: An unreachable server or an authentication failure satisfies it, and the new error's SQLState is asserted nowhere.
- Evidence:
  - fact: `LoginTimeoutTest.java:88-89`: `} catch (Exception e) {` / `// Ignore - expected`.
  - fact: `PGProperty.java:544-545` throws `PSQLException` with `PSQLState.INVALID_PARAMETER_VALUE`.
  - fact: `CONTRIBUTING.md` at the base: "failing test should look like a good bug report. Thus `Assert.fail()` is bad."
- Proposed solution: If the exception stays, catch `SQLException` only and assert that its SQLState equals `PSQLState.INVALID_PARAMETER_VALUE.getState()`.
- Retest: `testBadTimeout` fails when the connect attempt throws a different error, such as an authentication failure.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F11 minor: The new tests reset `DriverManager.setLoginTimeout` only on success, so a failure leaks a 5 s login timeout into later tests in the same JVM (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100-103` · Confidence: high

- Problem: The setting is JVM-wide and the driver now reads it. `testUseDriverManagerLoginTimout2` does the same.
- Evidence:
  - fact: `LoginTimeoutTest.java:100-103` and `113-117` call `setLoginTimeout(5)`, then `getConnection` and `close`, then `setLoginTimeout(0)`, with no `finally` or `@After`.
- Proposed solution: Save the previous value and restore it in an `@After` method or a `finally` block.
- Retest: With `getConnection` made to fail in either test, `DriverManager.getLoginTimeout()` afterwards equals its value before the test.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F14 nit: The new error message says `must be an float`; write `must be a number` (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:544-545` · Confidence: high

- Evidence:
  - fact: Rendered for `loginTimeout=zzzz`: `loginTimeout parameter value must be an float but was: zzzz`.
- Proposed solution: The message would read: `loginTimeout parameter value must be a number but was: zzzz`
- Suggestion:

  ```java
        throw new PSQLException(GT.tr("{0} parameter value must be a number but was: {1}",
                getName(), value), PSQLState.INVALID_PARAMETER_VALUE, nfe);
  ```

- Retest: `loginTimeout=zzzz` fails with a grammatical message.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F15 nit: The `connect()` Javadoc names a `DriverManager#loginTimeout` member that is not public API and gives no unit (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/Driver.java:190-191` · Confidence: high

- Evidence:
  - fact: `Driver.java:190-191` `If the "loginTimeout" is not present in properties, then it will default to` / `DriverManager#loginTimeout value.`
  - fact: The public method the code calls is `DriverManager.getLoginTimeout()` (`Driver.java:653`), which returns seconds.
- Suggestion:

  ```java
     * <p>If the "loginTimeout" is not present in properties, then it will default to
     * {@link DriverManager#getLoginTimeout()}, in seconds.</p>
  ```

- Retest: The comment names `getLoginTimeout()` and the unit.
- Introduced by: 3ae91953d67113018b51cd5dfd6aa8235595fe35

### F16 nit: The new test names `testUseDriverManagerLoginTimout` and `…Timout2` misspell `Timeout` and do not say which behavior each checks (tests, vocabulary)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94` · Confidence: high

- Evidence:
  - fact: `LoginTimeoutTest.java:94` `testUseDriverManagerLoginTimout`, line 107 `testUseDriverManagerLoginTimout2`.
- Proposed solution: Name them for the behavior, such as `testDriverManagerTimeoutAppliesWithoutProperty` and `testPropertyOverridesDriverManagerTimeout`.
- Retest: Each test name states which limit applies and spells `Timeout`.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F17 nit: `timeout()` initializes `result = 0L`, which both branches overwrite; return from each branch instead (simplicity)

`pgjdbc/src/main/java/org/postgresql/Driver.java:649-655` · Confidence: high

- Evidence:
  - fact: `Driver.java:649-655`: `long result = 0L;`, then an `if`/`else` that assigns `result` on both paths, then `return result;`.
- Retest: `timeout()` has no dead initial value.

## Held until the code is settled

### F12 minor: Squash the seven commits: they revert and fix up each other, and no single message states the resulting behavior (change-description)

no line · Confidence: high

- Problem: `git blame` leads to messages that describe code which does not survive the branch, or that do not name the change they made.
- Evidence:
  - fact: 10f99d2 says "Improve timeout method to use Integer parse instead of Float"; aa5378e, the next commit, says "Revert back to use Float.parseFloat in getting loginTimeout".
  - fact: 7bc6bd8 "fix: Fix misspelled word in javadoc" corrects a word that 0eb302a added.
  - fact: ede2da1 is titled "fix: Fix PGProperty.isPresent check and add tests"; its main-code change is to `Driver.parseURL`, which the message does not name.
  - fact: `CONTRIBUTING.md` at the base asks for a body with the motivation and the contrast with previous behavior; most of these commits have only `fixes #879`.
- Proposed solution: One commit whose body says that without a `loginTimeout` property the driver now waits `DriverManager.getLoginTimeout()` seconds (before, the default `"0"` hid it), how `parseURL` now treats the defaults it is given, and, if the change keeps it, that an empty or non-numeric `loginTimeout` now fails the connection.
- Retest: The branch has no revert or fixup commits, and the landing message states the new fallback, the `parseURL` change, and any new failure.

## Older than this change

### F19 major, pre-existing: A host, port, or database name held in `Properties` defaults, such as in `driverconfig.properties`, is overwritten with `localhost`, `5432`, or the URL text (correctness)

`pgjdbc/src/main/java/org/postgresql/Driver.java:590-598` (outside the diff) · Confidence: high

- Problem: It happens for a URL without `//`, such as `jdbc:postgresql:` or `jdbc:postgresql:db`. `containsKey` looks only at a table's own entries, and `connect` holds `driverconfig.properties` in the defaults chain, so the driver connects to a server the user did not configure. `getPropertyInfo` overwrites the caller's values the same way. Copying the chain into the result does not help, because the check reads `defaults`, not the copy.
- Evidence:
  - fact: `Driver.java:590-598`: `if (defaults == null || !defaults.containsKey("PGPORT")) { urlProps.setProperty("PGPORT", ...)`, and the same for `PGHOST` and `PGDBNAME`.
  - fact: Run at the head: `parseURL("jdbc:postgresql:", new Properties(cfg))`, where `cfg` sets `PGHOST=cfghost`, `PGPORT=6000`, `PGDBNAME=cfgdb`, returns `localhost`, `5432`, and an empty database name. The same values as own entries are kept.
  - fact: Run again with `putAll` replaced by a `stringPropertyNames()` copy loop: the layered input gives the same wrong result.
  - fact: Run at the merge base with the same one-level input: the same `localhost`, `5432`, and empty name.
- Reproducer:

  ```java
  Properties cfg = new Properties();
  cfg.setProperty("PGHOST", "cfghost");
  Driver.parseURL("jdbc:postgresql:db", new Properties(cfg)).getProperty("PGHOST");
  // expected: "cfghost"; actual: "localhost"
  ```

- Proposed solution: Decide whether a value is set with a lookup that walks the defaults chain (`defaults.getProperty(name) == null`), not with `containsKey`. A database that the URL names should still beat one that only a file sets: with the lookup alone, a `PGDBNAME` in `driverconfig.properties` would replace `db` in `jdbc:postgresql:db`.
- Retest: `parseURL` of `jdbc:postgresql:` with `PGHOST`, `PGPORT`, and `PGDBNAME` set one and two levels down the defaults chain returns those values, `connect` with host and port only in `driverconfig.properties` reaches that server, and `jdbc:postgresql:db` with `PGDBNAME` only in that file still opens `db`.
- Disposition: follow_up
- Follow-up: not filed

### F13 minor, pre-existing: An invalid `loginTimeout` is logged at SEVERE and then rethrown to the caller (telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:263-267` (outside the diff) · Confidence: high

- Problem: The same failure is reported twice, once by the driver's log and again by whoever handles the `SQLException`.
- Evidence:
  - fact: `timeout(props)` throws inside the `try` of `connect`, whose handler runs `LOGGER.log(Level.SEVERE, "Connection error: ", ex1);` and then `throw ex1;`.
  - fact: The handler is older than this change and covers every `PSQLException` of a connection attempt; the change adds one more exception that reaches it.
- Proposed solution: Do not log at SEVERE an exception that is rethrown to the caller: drop the record or lower it to a debug level.
- Retest: A connection with `loginTimeout=zzzz`, or any other attempt that throws from `connect`, such as one to a closed port, writes no SEVERE record for the exception it throws.
- Disposition: follow_up
- Follow-up: not filed

### F20 minor, pre-existing: A `//host` URL that names no port or database overwrites a `PGPORT` or `PGDBNAME` set in the properties with `5432` or an empty name (correctness)

`pgjdbc/src/main/java/org/postgresql/Driver.java:583-584` (outside the diff) · Confidence: medium

- Problem: A caller who sets `PGPORT=6000` and connects to `jdbc:postgresql://host/db` reaches port 5432. With `jdbc:postgresql://host/`, a configured `PGDBNAME` is replaced by an empty one.
- Evidence:
  - fact: `Driver.java:583` `urlProps.setProperty("PGPORT", ports.toString());`, where `ports` holds the default for every address without a port; `Driver.java:554` writes `PGDBNAME` from the text after the slash, even when it is empty.
  - fact: Run at the head: `parseURL("jdbc:postgresql://h/db", {PGPORT=6000})` returns `PGPORT=5432`; `parseURL("jdbc:postgresql://h/", {PGDBNAME=x})` returns `PGDBNAME=` (empty).
  - fact: Run at the merge base: the same results for both inputs.
  - inference: `PGPORT` and `PGDBNAME` are declared connection properties (`PGProperty`), so a value the URL does not replace is expected to apply.
- Reproducer:

  ```java
  Properties p = new Properties();
  p.setProperty("PGPORT", "6000");
  Driver.parseURL("jdbc:postgresql://h/db", p).getProperty("PGPORT"); // expected: "6000"; actual: "5432"
  ```

- Proposed solution: For an address without a port, use the configured `PGPORT`, and the default only when none is set; keep one port per address, which `hostSpecs` requires. Write `PGDBNAME` only when the URL names one or nothing else set it. A port or database that the URL names still wins.
- Retest: With `PGPORT=6000` and `PGDBNAME=x` in the properties, `jdbc:postgresql://h/` gives 6000 and `x`, also when they are held in the defaults chain; `jdbc:postgresql://h:7000/y` gives 7000 and `y`.
- Disposition: follow_up
- Follow-up: not filed

### F22 minor, pre-existing: `setLoginTimeout(0)` on a data source stores `loginTimeout=0`, so `DriverManager.getLoginTimeout()` is not applied (correctness)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:249-251` (outside the diff) · Confidence: medium

- Problem: JDBC defines zero on a data source as the default system timeout, or none if there is no default. An application or container that passes 0 to mean "not configured" gets no login timeout.
- Evidence:
  - fact: `BaseDataSource.java:250` `PGProperty.LOGIN_TIMEOUT.set(properties, loginTimeout);` stores `"0"`, `getUrl()` emits it, and `Driver.timeout` treats it as set.
  - fact: `javax.sql.CommonDataSource#setLoginTimeout`: "A value of zero specifies that the timeout is the default system timeout if there is one; otherwise, it specifies that there is no timeout."
  - fact: Run at the head with `DriverManager.setLoginTimeout(1)`, a silent server, and `socketTimeout=4`: an untouched data source fails after 1.0 s, one with `setLoginTimeout(0)` after 4.0 s.
  - fact: Run at the merge base: a data source with `setLoginTimeout(0)` and an untouched one both fail only at the 4 s `socketTimeout`. The head changes the untouched one only.
  - inference: This takes `DriverManager.getLoginTimeout()` to be the "default system timeout" of that contract.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(1);
  ds.setLoginTimeout(0);
  ds.getConnection(); // expected: times out after 1 s; actual: no login timeout
  ```

- Proposed solution: Remove the property for 0, as `setProtocolVersion(0)` does. `getLoginTimeout()` still returns 0, and a `loginTimeout` in `driverconfig.properties` then applies.
- Retest: With `DriverManager.setLoginTimeout(1)` and a silent server, `ds.setLoginTimeout(0)`, alone or after `ds.setLoginTimeout(3)`, then `getConnection()` fails after about 1 s.
- Disposition: follow_up
- Follow-up: not filed

### F23 minor, pre-existing: The OSGi `DataSourceFactory` drops every setting held in the defaults chain of the `Properties` it receives (correctness)

`pgjdbc/src/main/java/org/postgresql/osgi/PGDataSourceFactory.java:40-45` (outside the diff) · Confidence: high

- Problem: The URL, user, and TLS settings passed that way are ignored without an error, and the data source keeps its defaults (`localhost`, no user).
- Evidence:
  - fact: `PGDataSourceFactory.java:43` `putAll(initialProperties);` copies only own entries; all four `create*DataSource` methods use this copy.
  - fact: Run at the head: `createDataSource(new Properties(d))`, where `d` sets `url`, `user=alice`, and `socketTimeout`, returns a data source with URL `jdbc:postgresql://localhost/` and user `null`.
  - fact: Run at the merge base: the same URL `jdbc:postgresql://localhost/` and user `null`.
- Reproducer:

  ```java
  Properties d = new Properties();
  d.setProperty("user", "alice");
  BaseDataSource ds = (BaseDataSource) new PGDataSourceFactory().createDataSource(new Properties(d));
  ds.getUser(); // expected: "alice"; actual: null
  ```

- Proposed solution: Copy `initialProperties.stringPropertyNames()` with their `getProperty` values, so that every level is kept. That skips non-string entries, which today fail with `ClassCastException`.
- Retest: Each `create*DataSource` method applies `url`, `user`, and a driver property set one and two levels down the defaults chain.
- Disposition: follow_up
- Follow-up: not filed
