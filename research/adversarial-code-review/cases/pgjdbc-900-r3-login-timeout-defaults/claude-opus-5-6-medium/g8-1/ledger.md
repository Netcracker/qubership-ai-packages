# Review ledger: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

/var/tmp/eval-247/tmp/tmp.he3Ca16z37/repo · revision ede2da1898aee4e503e1041c133dbf95322fa4a8

Result: REQUEST_CHANGES (2 major, 11 minor, 2 nit)
Axes run: correctness (single, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), simplicity (group-2, profile medium, not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage and mutation testing through a throwaway Gradle build, without a PostgreSQL server; measure/README.md); skipped: problem-fit (a bug fix; the messages claim no benefit such as speed or capacity and answer no feature request), result-fidelity (the change computes no value that users read as a result), concurrency-lifecycle (no thread, lock, shared state, or resource ownership changed), performance (the changed code runs once per connection attempt or driver metadata call, not per query or per row), formats (no configuration file or schema changed), helm-charts (no Helm chart), agent-instructions (no agent instructions or decision records changed), family-sweep (no defect family recurs or has two members); failed: none

## Class C1: The login timeout tests do not measure when an attempt ends

Root cause: No test bounds from above the time an attempt against a server that never answers takes, so the tests pass whatever timeout the driver computes.

### F2 major: The two new `DriverManager` login timeout tests pass without the fix, so no test covers the behavior this change adds (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:94-118` · Confidence: high

- Problem: Both tests only open and close a connection to a server that answers at once, which succeeds whatever timeout the driver uses. The fallback to `DriverManager.getLoginTimeout()` can be removed without a test failing, and so can the precedence of `loginTimeout=0` over it.
- Evidence:
  - fact: `LoginTimeoutTest.java:100-103` and `:113-117` set the timeout, connect, close, and reset the timeout. Neither test has an assertion.
  - inference: Against a server that answers at once, both tests should also pass on the base driver, which ignores the `DriverManager` timeout.
  - fact: The tests in `reproducer` need no PostgreSQL server. The first fails on the base driver and on the head with `Driver.java:653` changed to `result = 0L;`, and both pass at the head.
  - fact: CONTRIBUTING.md at the base: "In the case of bug fixes, where possible include a new unit test that failed before the fix and passes after it."
- Reproducer:

  ```java
  // A listening socket that never answers; socketTimeout ends an attempt that has no login timeout.
  private static long millisUntilFailure(int driverManagerTimeout, String loginTimeout) throws Exception {
    int previous = DriverManager.getLoginTimeout();
    ServerSocket silent = new ServerSocket(0, 1, InetAddress.getByName("127.0.0.1"));
    try {
      DriverManager.setLoginTimeout(driverManagerTimeout);
      Properties props = new Properties();
      props.setProperty("user", "dummy");
      props.setProperty("socketTimeout", "4");
      if (loginTimeout != null) {
        props.setProperty("loginTimeout", loginTimeout);
      }
      long start = System.nanoTime();
      try {
        DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + silent.getLocalPort() + "/dummy", props);
        fail("connected to a server that never answers");
      } catch (SQLException e) {
        // the elapsed time shows which limit fired
      }
      return (System.nanoTime() - start) / 1000000;
    } finally {
      DriverManager.setLoginTimeout(previous);
      silent.close();
    }
  }

  @Test
  public void testDriverManagerTimeoutAppliesWhenPropertyIsAbsent() throws Exception {
    long millis = millisUntilFailure(1, null);
    assertTrue("gave up after " + millis + " ms", millis >= 900 && millis < 3000);
    // base: fails, gave up after about 4100 ms; head: passes
  }

  @Test
  public void testZeroLoginTimeoutOverridesDriverManagerTimeout() throws Exception {
    long millis = millisUntilFailure(1, "0");
    assertTrue("gave up after " + millis + " ms", millis >= 3500);
  }
  ```

- Proposed solution: Assert when an attempt against a server that never answers ends: soon after the `DriverManager` timeout where the property is absent, and not at that timeout where `loginTimeout=0` is set.
- Retest: A test with a `DriverManager` login timeout and no `loginTimeout` property fails on the base driver and passes with the change. A test with `loginTimeout=0` and a non-zero `DriverManager` timeout fails when the driver ignores the property.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F3 major, pre-existing: No test fails when the driver ignores the `loginTimeout` property or converts it to the wrong unit (tests)

`pgjdbc/src/main/java/org/postgresql/Driver.java:650-651` · Confidence: high

- Problem: The change rewrites how the property is read and adds `getFloat`. The tests with a valid value either only connect or accept any failure after 2.5 s. `testTimeoutOccurs` sets 5 s, but its helper closes the socket after 30 s, so it passes with no login timeout at all.
- Evidence:
  - fact: `LoginTimeoutTest.java:195` asserts only a lower bound, `assertTrue(endTime > startTime + 2500);`, and `LoginTimeoutTest.java:145` is `Thread.sleep(30000);`. Both lines are the same at the base.
  - fact: Mutation testing with PIT and a 60 s time limit, without a PostgreSQL server: `testTimeoutOccurs` reaches these mutants and all survive: `Driver.java:650` `isPresent` replaced with false, `Driver.java:651` multiplication replaced with division, `Driver.java:655` return replaced with 0, `PGProperty.java:542` return replaced with 0.0f.
  - fact: The test in `reproducer` passes at the head and fails when `timeout` returns 0: `gave up after 4012 ms`.
- Reproducer:

  ```java
  // millisUntilFailure as in F2: elapsed time against a server that never answers
  @Test
  public void testFractionalLoginTimeoutPropertyApplies() throws Exception {
    long millis = millisUntilFailure(0, "1.5");
    assertTrue("gave up after " + millis + " ms", millis >= 1400 && millis < 3000);
    // passes at the head; fails when timeout() returns 0
  }
  ```

- Proposed solution: Use the elapsed-time check of F2 with a fractional `loginTimeout`, so that truncation to whole seconds fails too. If F2 is deferred, this is deferred with it.
- Retest: A test with a fractional `loginTimeout` against a server that never answers fails when `timeout()` returns 0, when it ignores the property, and when the value is not converted to milliseconds.
- Disposition: extend_scope
- Follow-up: not filed

## Findings without a class

### F1 major: `parseURL` drops every property that `defaults` itself inherits, so the driver ignores `driverconfig.properties`, the default user name, and the `info` passed to `getPropertyInfo` (correctness, compatibility, architecture, security, reliability, tests)

`pgjdbc/src/main/java/org/postgresql/Driver.java:531` · Confidence: high

- Problem: `Properties.putAll` copies only an object's own entries, and both callers pass an object that keeps values in its defaults. A connection without `user` sends an empty user name instead of the OS user name. Every setting in `driverconfig.properties` is ignored without a message: with `ssl=true` there, the driver now connects in plaintext, and with `loginTimeout` there, `connect` can wait forever.
- Evidence:
  - fact: `Driver.java:220` builds `Properties props = new Properties(defaults);` from the driver defaults, and `Driver.java:484` builds `Properties copy = new Properties(info);`. Both objects go to `parseURL`. The base used `new Properties(defaults)` there, which kept the inherited values.
  - fact: Connecting to a local socket that records the first packet, with `-Duser.name=osuser` and no `user` property: the base sends `user=osuser`, the head sends an empty `user`.
  - fact: With `ssl=true`, `loginTimeout=2`, and `ApplicationName=fromfile` in `org/postgresql/driverconfig.properties` on the class path and a server that never answers: the base sends an SSLRequest first and fails with `Connection attempt timed out.` after about 2 s. The head sends the plaintext startup packet and is still blocked after 4 s.
  - fact: `getPropertyInfo` with `user=alice` and `ssl=true` in `info` returns both values at the base and `null` for both at the head.
  - fact: The tests do not show this: `DriverTest.java:79` and `PGPropertyTest.java:165`, `171`, `175`, `178`, and `212` call `parseURL` with `null` or with a `Properties` that has no defaults.
  - fact: With the suggested lines, all these runs give the base's results, and `DriverManager.setLoginTimeout(1)` still takes effect.
- Reproducer:

  ```java
  Properties info = new Properties();
  info.setProperty("user", "alice");
  for (DriverPropertyInfo p : new org.postgresql.Driver().getPropertyInfo("jdbc:postgresql://localhost/test", info)) {
    if (p.name.equals("user")) {
      System.out.println(p.value); // current: null, expected: alice
    }
  }
  ```

- Proposed solution: Add a test in which `parseURL` receives `new Properties(inherited)` and returns a `user` that only `inherited` holds.
- Suggestion:

  ```java
        for (String name : defaults.stringPropertyNames()) {
          urlProps.setProperty(name, defaults.getProperty(name));
        }
  ```

- Retest: `getPropertyInfo` returns `user` and `ssl` as given in `info`. `connect` without a `user` sends the `user.name` system property. With `ssl=true` set only in `driverconfig.properties`, the first packet is an SSLRequest, and a `loginTimeout` set only there limits a stalled login. `parseURL` returns a `user` held two default levels deep, as in `new Properties(new Properties(d))`. A test covers an inherited default and fails at ede2da1.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F4 minor: The `DriverManager` timeout is multiplied as an `int`, so it overflows above 2147483 seconds (correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/Driver.java:653` · Confidence: high

- Problem: The cast to `long` applies after the multiplication. A very large timeout becomes negative, which disables the limit, or very short: 4294968 seconds becomes 704 ms.
- Evidence:
  - fact: At the head, `timeout` returns -2147483296 after `DriverManager.setLoginTimeout(2147484)` and 704 after `setLoginTimeout(4294968)`.
  - fact: The base line, `return (long) DriverManager.getLoginTimeout() * 1000;`, cast before multiplying.
  - fact: With the suggested line, `timeout` returns 2147484000 and 4294968000.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(4294968); // about 50 days
  // a server that accepts and never answers
  DriverManager.getConnection(url, "u", "p");
  // current: "Connection attempt timed out." after about 0.7 s
  // expected: still waiting
  ```

- Suggestion:

  ```java
        result = DriverManager.getLoginTimeout() * 1000L;
  ```

- Retest: `timeout` returns 4294968000 after `DriverManager.setLoginTimeout(4294968)` and 2147484000 after `setLoginTimeout(2147484)`.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F6 minor: A `loginTimeout` that is not a number now fails the connection, and no commit footer records this as a breaking change (compatibility)

`pgjdbc/src/main/java/org/postgresql/Driver.java:650-651` · Confidence: high

- Problem: A URL with `loginTimeout=30s` or an empty `loginTimeout=` connected with a warning on 42.1.4. After the upgrade, every such connection fails with SQLSTATE 22023. The release notes list commit subjects only, and none mentions it.
- Evidence:
  - fact: With `loginTimeout=30s` and with `loginTimeout=`, the base goes on to connect. The head opens no connection and throws `loginTimeout parameter value must be an float but was: 30s` (22023), or the same message with an empty value.
  - fact: `CONTRIBUTING.md`, *Footer*: "The footer should contain any information about **Breaking Changes**". The footer of all seven commits holds only `fixes #879`.
  - fact: The body of 0eb302a states the new exception. Its subject, `fix: Add PgProperty.getFloat and reuse in Driver to fetch login timeout`, does not, and `release_notes.sh` builds the notes with `git shortlog --format="%s@@@%H@@@%h@@@"`.
- Reproducer:

  ```java
  // 42.1.4: logs a warning and connects
  // current: PSQLException, SQLSTATE 22023
  DriverManager.getConnection("jdbc:postgresql://localhost/test?user=test&loginTimeout=30s");
  ```

- Proposed solution: Record in the commit footer that a `loginTimeout` that is not a number, the empty value included, now fails the connection, and that the user has to set a number of seconds or remove the property. If the break is not intended, keep the warning and the fallback to `DriverManager.getLoginTimeout()` instead.
- Retest: A commit footer names the rejected values as a breaking change and says how to correct the setting, or `loginTimeout=30s` and an empty `loginTimeout=` both connect with a warning.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F7 minor: `getFloat` documents a `PSQLException` for a value it cannot convert, but throws `NullPointerException` when the property is unset and has no default (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:537-543` · Confidence: high

- Problem: A caller of this public method that catches `SQLException`, as for `getInt`, does not catch this. `Driver.timeout` is not affected, because it checks `isPresent` first.
- Evidence:
  - fact: `PGProperty.java:537`: "@throws PSQLException if it cannot be converted to float."
  - fact: `Integer.parseInt(null)` throws `NumberFormatException`, which `getInt` catches. `Float.parseFloat(null)` throws `NullPointerException`, which `getFloat` does not catch.
  - fact: `getInt` on the same input throws `PSQLException: sslmode parameter value must be an integer but was: null`.
- Reproducer:

  ```java
  PGProperty.SSL_MODE.getFloat(new Properties());
  // current: NullPointerException
  // expected: PSQLException, as getInt throws
  ```

- Proposed solution: Treat `null` as a value that cannot be converted, as `getInt` does. With the wording of F8, the message reads: `sslmode parameter value must be a number but was: null`.
- Retest: `getFloat` on an unset property with no default, such as `SSL_MODE` or `SSL_CERT`, does what its Javadoc says.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F8 minor: The error for a bad `loginTimeout` reads "must be an float": wrong article, and a Java type name where users know a number of seconds (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:544` · Confidence: high

- Evidence:
  - fact: Connecting with `?loginTimeout=30s` gives `loginTimeout parameter value must be an float but was: 30s`.
  - fact: `docs/documentation/head/connect.md:248-251` describes the value as a timeout in seconds and does not use `float`.
- Proposed solution: The user would see: `loginTimeout parameter value must be a number but was: 30s`
- Suggestion:

  ```java
        throw new PSQLException(GT.tr("{0} parameter value must be a number but was: {1}",
  ```

- Retest: The message for `loginTimeout=30s` is grammatical, names the property and the value, and says what is accepted in words a user of the property knows.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F9 minor: The new `connect` Javadoc does not say that a `loginTimeout` in the URL counts or that zero turns the limit off, and it names a private field of `DriverManager` (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/Driver.java:190-191` · Confidence: high

- Problem: A caller reads "not present in properties" as the `info` argument, although the URL and `driverconfig.properties` can set the value too. The caller also cannot tell that `loginTimeout=0` overrides a nonzero `DriverManager` timeout and waits without a limit.
- Evidence:
  - fact: With `DriverManager.setLoginTimeout(1)` and a server that never answers, a URL without `loginTimeout` fails after about 1 s, and the same URL with `?loginTimeout=0` is still waiting after 4 s.
  - fact: The JDK declares `private static volatile int loginTimeout` in `java.sql.DriverManager`. The public accessor is `getLoginTimeout()`.
- Proposed solution: The mention of `driverconfig.properties` is true only once F1 is fixed; at this head the file is ignored.
- Suggestion:

  ```java
     * <p>The login timeout comes from the {@code loginTimeout} property, set in the URL, in
     * {@code info}, or in {@code driverconfig.properties}. If none of them sets it, the value of
     * {@link DriverManager#getLoginTimeout()} applies. A {@code loginTimeout} of zero means no limit,
     * even if {@code DriverManager} has one.</p>
  ```

- Retest: The comment states every source of `loginTimeout` that overrides the `DriverManager` value and what zero does, and it names a public member.
- Introduced by: 3ae91953d67113018b51cd5dfd6aa8235595fe35

### F10 minor: The documentation of `loginTimeout` does not mention the `DriverManager` fallback, and the README still gives 0 as the default (change-reach, docs-pages)

`docs/documentation/head/connect.md:248-251` (outside the diff) · Confidence: high

- Problem: A user who has called `DriverManager.setLoginTimeout` now gets that timeout when the property is unset, and cannot learn from either page that `loginTimeout=0` turns it off.
- Evidence:
  - fact: `docs/documentation/head/connect.md:248-251` says only: "Specify how long to wait for establishment of a database connection. The timeout is specified in seconds."
  - fact: `README.md:203` lists `loginTimeout` with the default `0`. The Javadoc of `PGProperty.LOGIN_TIMEOUT` (`PGProperty.java:242-245`) does not mention the fallback either.
  - fact: At the head, an unset property uses `DriverManager.getLoginTimeout()` (`Driver.java:650-654`), which is 0 only until the application sets it.
- Proposed solution: In `connect.md`, the README row, and the `LOGIN_TIMEOUT` Javadoc, give the `DriverManager` login timeout as the default. In `connect.md`, also say that zero turns the limit off even where `DriverManager` sets one, and what a value that is not a number does.
- Retest: Each of the three places says what applies when `loginTimeout` is unset, and `connect.md` says what zero and an invalid value do.

### F11 minor: `testBadTimeout` accepts any exception, so it passes when the connection fails for another reason (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85-90` · Confidence: high

- Problem: Without a reachable server, it passes on the old code too, which only logged a warning.
- Evidence:
  - fact: At the head, `getFloat` throws with SQLSTATE 22023 before the driver opens a connection. With `loginTimeout=zzzz` and a closed port, the base driver throws `Connection to 127.0.0.1:<port> refused.` with SQLSTATE 08001, which `catch (Exception e)` accepts.
- Reproducer:

  ```java
  try {
    DriverManager.getConnection(TestUtil.getURL(), props);
    fail("loginTimeout=zzzz was accepted");
  } catch (SQLException e) {
    assertEquals(e.toString(), PSQLState.INVALID_PARAMETER_VALUE.getState(), e.getSQLState());
    // old code, connection refused: expected:<[22023]> but was:<[08001]>
  }
  ```

- Proposed solution: Catch `SQLException` and assert its SQL state.
- Retest: With no server listening, `testBadTimeout` fails on the base driver and passes with the change.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F12 minor: The new tests leave the global `DriverManager` login timeout at 5 seconds when the connection fails; restore it in `finally` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100-103` · Confidence: high

- Problem: The driver now applies this value to every connection without its own `loginTimeout`, so one failure here changes the timeout of later tests in the same JVM. `testUseDriverManagerLoginTimout2` does the same at lines 113-117.
- Evidence:
  - fact: `DriverManager.setLoginTimeout(0);` at `LoginTimeoutTest.java:103` and `:117` follows `getConnection` with no `finally`, and the class has no `@After` method.
- Proposed solution: Restore the value `DriverManager.getLoginTimeout()` had before the test, rather than 0.
- Retest: After either test fails in `getConnection`, `DriverManager.getLoginTimeout()` returns the value it had before the test.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F13 minor: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` misspell "Timeout" and do not say which case failed (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107` · Confidence: high

- Problem: The second test checks that the property overrides `DriverManager`, the opposite of what its name says.
- Evidence:
  - fact: `LoginTimeoutTest.java:112` describes the second test as `// Case where we can override it, even when DriverManager.loginTimeout is set`; its name differs from the first (line 94) only by the suffix `2`.
- Proposed solution: Name each test for its condition and outcome, for example `testDriverManagerTimeoutAppliesWhenPropertyIsAbsent` and `testZeroLoginTimeoutOverridesDriverManagerTimeout`.
- Retest: Each of the two test names states its own condition and outcome, with "Timeout" spelled correctly.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F14 minor: Commit ede2da1 says it fixes `PGProperty.isPresent`, but it changes `Driver.parseURL` (change-description)

`pgjdbc/src/main/java/org/postgresql/Driver.java:529-532` · Confidence: high

- Problem: The changelog is generated from commit subjects, so an upgrading user reads about a method that did not change, and `git blame` on these lines gives no reason for the copy.
- Evidence:
  - fact: Subject of ede2da1: "fix: Fix PGProperty.isPresent check and add tests"; its body is only "fixes #879".
  - fact: Its only main-source hunk replaces `new Properties(defaults)` with a `putAll` copy in `Driver.parseURL`. `PGProperty.isPresent` is identical at base and head.
  - fact: `CONTRIBUTING.md`: "The body should include the motivation for the change and contrast this with previous behavior."
- Proposed solution: Name the change to `parseURL` in the subject and its reason in the body, for example `fix: copy default properties in Driver.parseURL so that isPresent finds them`. A squashed message that explains the copy serves as well.
- Retest: The message of the commit that changes `parseURL` describes that change and its reason, and none says that `PGProperty.isPresent` was fixed.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F16 nit: The Javadoc of `timeout` says the value comes from the URL, but it can also come from the properties or from `DriverManager` (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:646` · Confidence: high

- Evidence:
  - fact: `Driver.java:646`: "@return the timeout from the URL, in milliseconds". The line is the same at the base.
  - fact: With no `loginTimeout` set and `DriverManager.setLoginTimeout(1)`, the base had no limit; the head returns the `DriverManager` value at line 653, a source the comment does not name.
- Suggestion:

  ```java
     * @return the {@code loginTimeout} property if it is set, otherwise the {@link DriverManager}
     *         login timeout, in milliseconds
  ```

- Retest: The comment covers the `loginTimeout` property and the `DriverManager` fallback.

### F17 nit: `timeout` initializes `result` to `0L`, a value both branches overwrite; return from each branch instead (simplicity)

`pgjdbc/src/main/java/org/postgresql/Driver.java:649-655` · Confidence: high

- Evidence:
  - fact: Both branches assign `result` before its only read, `return result;` (`Driver.java:649-655`).
- Retest: `timeout` has no assignment whose value is never read.
- Introduced by: aa5378e2b71249b96a6ffef89aefeba3b7907966

## Held until the code is settled

### F15 minor: Squash the seven commits: they include two approaches that later commits undo and a typo fix, and none says why the `DriverManager` timeout was ignored (change-description)

no line · Confidence: high

- Problem: If the commits survive the merge, each subject becomes a changelog line, two of them identical, and `git blame` does not lead to the cause.
- Evidence:
  - fact: d3efe08 treats a zero `loginTimeout` as unset, and 10f99d2, with the same subject, switches to `Integer.parseInt`. aa5378e undoes both.
  - fact: 7bc6bd8 only corrects "flat" to "float" in the Javadoc that 0eb302a added.
  - fact: The cause: `LOGIN_TIMEOUT` has the default `"0"`, so `get(props)` never returned `null`, and for a valid or unset value the base never reached `DriverManager.getLoginTimeout()`. No message says this.
- Proposed solution: One commit whose body gives that cause, the new fallback, and the exception that a malformed `loginTimeout` now raises.
- Retest: The branch has no commit that another commit in it reverts or corrects, and the message states why the fallback did not work.

## Older than this change

### F5 minor, pre-existing: A `DataSource` configured with `setUrl` ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it (correctness, change-reach, least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087-1089` (outside the diff) · Confidence: high

- Problem: The same data source configured with `setServerName` now gets the fallback, so the two ways to configure it differ: one times out, and the other can wait forever.
- Evidence:
  - fact: `BaseDataSource.java:1088` runs `setProperty(property, property.get(p));` for every `PGProperty`, and `get` returns the default, `"0"` for `loginTimeout` (`PGProperty.java:246`). `getUrl()` then contains `loginTimeout=0`, so `isPresent` is true in the driver.
  - fact: With `DriverManager.setLoginTimeout(1)` and a server that never answers, at the head: the `setServerName` data source times out after about 1 s, and the `setUrl` one is still blocked after 4 s. At the base, both are still blocked after 4 s.
  - fact: `setUrl` is the same at the base and the head, and no commit message mentions data sources.
  - fact: With the proposed handling, the `setUrl` data source times out after about 1 s, also after an earlier `setUrl` with `loginTimeout=3`, and `loginTimeout=0` in the URL still means no limit.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(1);
  PGSimpleDataSource ds = new PGSimpleDataSource();
  // port: a ServerSocket that accepts and never answers
  ds.setUrl("jdbc:postgresql://127.0.0.1:" + port + "/db");
  ds.getConnection();
  // current: blocks, ds.getUrl() contains loginTimeout=0
  // expected: "Connection attempt timed out." after 1 s
  ```

- Proposed solution: `setUrl` should decide by whether the URL sets a property: store it only where `property.isPresent(p)`. For an absent property that has a default, remove any stored value. Skipping it is not enough, because a second `setUrl` call would keep the first call's value where it now resets it to the default.
- Retest: With `DriverManager.setLoginTimeout(1)` and a server that never answers, a data source configured by `setUrl` with no `loginTimeout` times out after about 1 s, also when an earlier `setUrl` call set `loginTimeout=3`. A URL with `loginTimeout=0` still has no limit.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The behavior against a real PostgreSQL server was not run: successful logins under a login timeout, and the connecting LoginTimeoutTest cases, were checked only against a local stub.
- Issue #879 could not be read, so the intended behavior was taken from the commit messages; a further requirement in the issue would be unchecked.
