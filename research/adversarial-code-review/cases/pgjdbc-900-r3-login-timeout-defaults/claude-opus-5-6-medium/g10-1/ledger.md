# Review ledger: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

/var/tmp/eval-247/tmp/tmp.niYXkW6n5e/repo · revision ede2da1898aee4e503e1041c133dbf95322fa4a8

Result: REQUEST_CHANGES (2 major, 10 minor, 2 nit)
Axes run: correctness (single, profile medium; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; no coverage or mutation tool ran, so no report names the changed lines no test checks; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 63 added lines, scanned only: 0, shards/unread.md); skipped: measurements (no coverage or mutation tool: Maven-only project, mvn not installed, no network), problem-fit (a bug fix; the commits claim no speed, capacity, or usability benefit and answer no feature request), result-fidelity (the change computes no value users read as a result), concurrency-lifecycle (the change adds no thread, lock, or shared state and moves no resource ownership), performance (the changed code runs once per connection attempt), formats (no format a person writes by hand changes), helm-charts (no Helm chart in the change), agent-instructions (no agent instruction or decision record in the change), family-sweep (no family qualified: no two findings about code behavior share a property and sites); failed: none
Not checked: The repository's test suite was not run and successful logins against a real PostgreSQL server were not exercised, because neither Maven nor a server was available; the driver was compiled directly on JDK 25 and run against stub servers, so behavior on Java 6 to 8 is unchecked too

## Class C1: LoginTimeoutTest does not check what the driver did with the timeout

Root cause: The added and changed tests check only whether `getConnection` returned or threw, not which timeout applied or which error ended the attempt.

### F2 major: The two DriverManager login timeout tests pass without the fix, because they only check that a connection opens (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:99-117` · Confidence: high

- Problem: A server that answers promptly accepts the connection whichever timeout the driver uses. The fallback to `DriverManager` and the precedence of the property can both break while the suite stays green.
- Evidence:
  - fact: Only `conn.close()` and `DriverManager.setLoginTimeout(0)` follow `getConnection` in each test (pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:101-103, 115-117).
  - fact: LoginTimeoutTest of ede2da1, run on the main classes of fd86e66 against a stub server that completes the startup handshake: both tests pass, and only testBadTimeout fails.
  - fact: With `timeout()` at ede2da1 changed to ignore `loginTimeout` whenever `DriverManager.getLoginTimeout()` is not 0, the whole class passes.
  - fact: The first test of the reproducer does not finish at fd86e66 and passes at ede2da1. The second fails with the changed `timeout()` (`gave up after 1006 ms`) and passes at ede2da1.
- Reproducer:

  ```java
  @Test(timeout = 10000)
  public void driverManagerTimeoutAppliesWhenPropertyIsUnset() throws Exception {
    DriverManager.setLoginTimeout(1);
    timeOutAgainstSilentServer(null); // base: still waiting after 10 s; head: times out after 1 s
  }

  @Test(timeout = 10000)
  public void loginTimeoutPropertyOverridesDriverManager() throws Exception {
    DriverManager.setLoginTimeout(1);
    long elapsed = timeOutAgainstSilentServer("3");
    assertTrue("gave up after " + elapsed + " ms", elapsed >= 2900);
  }

  private long timeOutAgainstSilentServer(String loginTimeout) throws Exception {
    // The backlog accepts the connection; nothing ever answers it.
    ServerSocket silent = new ServerSocket(0, 5, InetAddress.getByName("localhost"));
    try {
      Properties props = new Properties();
      props.setProperty("user", "dummy");
      if (loginTimeout != null) {
        props.setProperty("loginTimeout", loginTimeout);
      }
      long start = System.nanoTime();
      try {
        DriverManager.getConnection(
            "jdbc:postgresql://localhost:" + silent.getLocalPort() + "/dummy", props);
        fail("connected to a server that never answers");
      } catch (SQLException e) {
        assertEquals("Connection attempt timed out.", e.getMessage());
      }
      return (System.nanoTime() - start) / 1000000;
    } finally {
      silent.close();
      DriverManager.setLoginTimeout(0);
    }
  }
  ```

- Proposed solution: Connect to a server that never answers, and assert which timeout ended the attempt. For `loginTimeout=0`, assert that the attempt outlasts the `DriverManager` value.
- Retest: A test with `DriverManager.setLoginTimeout` set and no `loginTimeout` fails when `timeout()` returns 0 for that case. Tests with both set, one of them with `loginTimeout=0`, fail when the `DriverManager` value wins.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F10 minor: `testBadTimeout` accepts any exception, so it also passes when the connection fails for another reason (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:85-90` · Confidence: high

- Problem: The test cannot tell the rejected `loginTimeout` from a refused connection or a wrong password.
- Evidence:
  - fact: `catch (Exception e) { // Ignore - expected }` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:88-90) checks neither the type nor the SQL state.
  - fact: With no server on the configured port, the test also passes on the main classes of fd86e66, where the driver ignores the bad value.
- Proposed solution: Catch `SQLException` and compare its SQL state with `PSQLState.INVALID_PARAMETER_VALUE`, which `getFloat` sets, with the exception's message as the assertion message.
- Retest: With the parse failure ignored in `timeout()` and no server listening, the test fails.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

## Findings without a class

### F1 major: `parseURL` drops every property its `defaults` argument inherits, so connections lose `driverconfig.properties` and the OS user name, and `getPropertyInfo` ignores `info` (correctness, compatibility, reliability, architecture, intent-scope, security, tests)

`pgjdbc/src/main/java/org/postgresql/Driver.java:531` · Confidence: high

- Problem: `Properties.putAll` copies only an object's own entries, and both callers inside the driver pass their values as inherited ones. After an upgrade, a connection that names no user sends an empty user name. `ssl=true` or a timeout set in `org/postgresql/driverconfig.properties` is ignored without a message, so the session is sent unencrypted or waits without a limit.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/Driver.java:220 `Properties props = new Properties(defaults);` and pgjdbc/src/main/java/org/postgresql/Driver.java:484 `Properties copy = new Properties(info);` build the objects passed to `parseURL`. The OS user name (line 107) and `driverconfig.properties` (lines 138-147) are in those `defaults`.
  - fact: Connecting with empty properties to a socket that prints the startup packet: `user|<OS user>|database|db` at fd86e66, `user||database|db` at ede2da1.
  - fact: The same run with `user=cfguser`, `ssl=true`, `loginTimeout=7` in `driverconfig.properties`: fd86e66 sends an SSLRequest first, ede2da1 sends a plaintext startup packet with an empty user.
  - fact: With `user`, `password`, and `ssl` set directly in `info`, `getPropertyInfo` returns the three values at fd86e66 and `null` for each at ede2da1.
  - fact: LoginTimeoutTest and PGPropertyTest pass at ede2da1 against a stub server: no test passes `parseURL` a `Properties` with inherited values.
  - fact: With the suggestion applied, both classes still pass, the runs above give the fd86e66 results, an unset `loginTimeout` gives 5000 ms for `DriverManager.setLoginTimeout(5)`, and `loginTimeout=0` in the connection properties gives 0 ms.
- Reproducer:

  ```java
  Properties info = new Properties();
  info.setProperty("user", "alice");
  for (DriverPropertyInfo p : new Driver().getPropertyInfo("jdbc:postgresql://h/db", info)) {
    if ("user".equals(p.name)) {
      System.out.println(p.value); // current: null, expected: alice
    }
  }

  // connect() passes the same shape
  Properties defaults = new Properties();
  defaults.setProperty("ssl", "true");
  Driver.parseURL("jdbc:postgresql://h/db", new Properties(defaults))
      .getProperty("ssl"); // current: null, expected: "true"
  ```

- Proposed solution: Going back to `new Properties(defaults)` alone is not enough: `isPresent` reads only own entries, so a `loginTimeout` passed in the connection properties would count as absent. Add a test beside `testIsPresentWithParseURLResult` in PGPropertyTest that reads an inherited value back from `parseURL` and from `getPropertyInfo`.
- Suggestion:

  ```java
        for (String name : defaults.stringPropertyNames()) {
          urlProps.setProperty(name, defaults.getProperty(name));
        }
  ```

- Retest: `getPropertyInfo("jdbc:postgresql://h/db", info)` returns the user, password, and ssl set in `info`. `parseURL` returns the values of a `Properties` one and two levels of defaults deep. `connect` without a user sends the OS user name, and with `ssl=true` only in `driverconfig.properties` it sends an SSLRequest. A `loginTimeout` passed in the connection properties still overrides `DriverManager.getLoginTimeout()`. A test covers an inherited value and fails at ede2da1.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F3 minor: An unparsable or empty `loginTimeout` now fails the connection, and only the body of 0eb302a says so, not its subject or a Breaking Changes footer (compatibility, change-description)

no line · Confidence: high

- Problem: An application with such a value connects on 42.1.4 and stops connecting after the upgrade. The release notes are built from commit subjects, and this one names only an internal helper.
- Evidence:
  - fact: 0eb302a, subject: `fix: Add PgProperty.getFloat and reuse in Driver to fetch login timeout`. Its body does announce the change: `If loginTimeout property is not parsable as float value, it will throw an exception instead of silent warning with a default value.`
  - fact: CONTRIBUTING.md: `The footer should contain any information about **Breaking Changes**`. release_notes.sh prints `%s`, the subject, of each commit.
  - fact: `?user=u&loginTimeout=zzzz` and `?user=u&loginTimeout=`: fd86e66 logs a warning and sends its startup packet; ede2da1 throws `PSQLException: loginTimeout parameter value must be an float but was: zzzz` (or with nothing after `was:`) and sends nothing.
  - fact: Driver.java is the same at fd86e66 as in 32fb99e, `prepare release REL42.1.4`.
- Proposed solution: Name the outcome in the subject, for example `fix: reject an invalid loginTimeout instead of ignoring it`, and add a Breaking Changes footer that covers the empty value and says to correct or remove the setting.
- Retest: The subject or a Breaking Changes footer of the commit that adds the exception says that a `loginTimeout` that is empty or not a number now fails the connection; or such a value logs a warning and connects, as in 42.1.4.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F4 minor: Commit ede2da1 says it fixes `PGProperty.isPresent`, but it changes what the public `Driver.parseURL` returns (change-description)

no line · Confidence: high

- Problem: A reader of the log or of the release notes looks for a change in `isPresent`, and does not learn that every connection now gets its properties from a copy.
- Evidence:
  - fact: The whole message is `fix: Fix PGProperty.isPresent check and add tests` and `fixes #879`.
  - fact: `git show --stat ede2da1` lists only Driver.java and LoginTimeoutTest.java. The Driver.java hunk replaces `new Properties(defaults)` in `parseURL` with a new `Properties` and `putAll(defaults)`.
  - fact: `isPresent` reads only own entries: `Object o = properties.get(_name);` (pgjdbc/src/main/java/org/postgresql/PGProperty.java:631). The commit makes it return true for a value passed in the connection properties by copying that value.
- Proposed solution: Name `parseURL` in the message and give the reason: `isPresent` does not see inherited entries, so `parseURL` has to copy a `loginTimeout` passed in the connection properties.
- Retest: The message of the commit that changes `parseURL` names that change and its reason, and does not claim a change to `isPresent` that the commit does not make.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F5 minor: `DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast, so a login timeout above 2147483 seconds becomes a wrong or negative one (correctness, reliability)

`pgjdbc/src/main/java/org/postgresql/Driver.java:653` · Confidence: high

- Problem: A very large value meant as "practically unlimited" can end a connection attempt in under a second.
- Evidence:
  - fact: The line this one replaces cast before multiplying: `return (long) DriverManager.getLoginTimeout() * 1000;`.
  - fact: `timeout` at ede2da1 returns -2147483296 ms for 2147484 s and 704 ms for 4294968 s. With the suggestion it returns 2147484000 ms and 4294968000 ms.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(4294968); // about 50 days
  // the server accepts the connection and never answers
  DriverManager.getConnection("jdbc:postgresql://localhost:" + port + "/db?user=u");
  // current: "Connection attempt timed out." after about 0.7 s; expected: keeps waiting
  ```

- Suggestion:

  ```java
        result = DriverManager.getLoginTimeout() * 1000L;
  ```

- Retest: With no `loginTimeout` property, `timeout` gives 2147484000 ms for `DriverManager.setLoginTimeout(2147484)` and 4294968000 ms for 4294968.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F7 minor: The `connect` Javadoc names `DriverManager#loginTimeout`, which callers cannot look up, and does not say what an explicit 0 does (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/Driver.java:190-191` · Confidence: high

- Problem: A caller cannot tell that `loginTimeout=0` disables the limit while leaving the property out does not, or that a value in the URL counts too.
- Evidence:
  - fact: The public members of `java.sql.DriverManager` for this value are `getLoginTimeout()` and `setLoginTimeout(int)`.
  - fact: With `DriverManager.setLoginTimeout(5)`, `timeout` returns 5000 ms when the property is unset and 0 ms for `loginTimeout=0`.
- Suggestion:

  ```java
     * <p>If {@code loginTimeout} is set neither in the URL nor in the connection properties, the
     * driver uses {@link DriverManager#getLoginTimeout()}. An explicit {@code loginTimeout} of 0
     * disables the limit, whatever the {@link DriverManager} value is.</p>
  ```

- Retest: The Javadoc names a public `DriverManager` method and says what an unset `loginTimeout` and an explicit 0 each do.
- Introduced by: 3ae91953d67113018b51cd5dfd6aa8235595fe35

### F8 minor: `PGProperty.getFloat` documents `PSQLException` but throws `NullPointerException` when the property is unset and has no default (comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:537-543` · Confidence: high

- Problem: `getFloat` is public. The driver itself calls it only for `loginTimeout`, which has a default.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/PGProperty.java:537 `@throws PSQLException if it cannot be converted to float.` The body catches only `NumberFormatException`.
  - fact: `Float.parseFloat(null)` throws `NullPointerException`, while `Integer.parseInt(null)` throws `NumberFormatException`, so `PGProperty.USER.getInt(new Properties())` gives `PSQLException: user parameter value must be an integer but was: null`.
- Reproducer:

  ```java
  PGProperty.USER.getFloat(new Properties());
  // current: NullPointerException
  // expected: PSQLException, as from getInt
  ```

- Proposed solution: Check for `null` before parsing and throw the same `PSQLException`: `user parameter value must be a float but was: null`.
- Retest: `getFloat` on an unset property without a default throws `PSQLException`, or the Javadoc says what it does instead.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F9 minor: The user documentation still gives `loginTimeout` a default of 0 and does not mention the `DriverManager` fallback (change-reach, docs-pages)

`README.md:203` (outside the diff) · Confidence: high

- Problem: A user whose application calls `DriverManager.setLoginTimeout` cannot learn that the value now applies here, or that `loginTimeout=0` turns it off for one connection.
- Evidence:
  - fact: README.md:203 `| loginTimeout                  | Integer | 0       | Specify how long to wait for establishment of a database connection.|`
  - fact: docs/documentation/head/connect.md:250-251 says only `Specify how long to wait for establishment of a database connection. The timeout is specified in seconds.`
  - fact: The Javadoc of `LOGIN_TIMEOUT` (pgjdbc/src/main/java/org/postgresql/PGProperty.java:242-245) does not mention the fallback either.
- Proposed solution: In connect.md, say that an unset `loginTimeout` uses `DriverManager.getLoginTimeout()`, that `0` means no limit and overrides that value, and that a value that is not a number fails the connection. Give the fallback as the default in the README row and in the `LOGIN_TIMEOUT` Javadoc. Do not promise the fallback for a `DataSource` configured with `setUrl` while `setUrl` stores `loginTimeout=0`.
- Retest: connect.md and the README row name `DriverManager.getLoginTimeout()` as what applies when `loginTimeout` is unset, and connect.md says what `0` does.

### F11 minor: The new tests leave `DriverManager`'s login timeout at 5 seconds when the connection attempt throws (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100-103` · Confidence: high

- Problem: The value is global to the JVM, and the driver now reads it for every connection without `loginTimeout`, so one failure here can make later tests time out. `testUseDriverManagerLoginTimout2` does the same.
- Evidence:
  - fact: `DriverManager.setLoginTimeout(0)` is the last statement of each test (pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:103, 117), outside any `finally`, and the class has no `@After` method.
- Proposed solution: Restore the previous value in an `@After` method.
- Retest: After either test fails at `getConnection`, `DriverManager.getLoginTimeout()` has the value it had before the test.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F12 minor: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` do not say which case failed (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107-113` · Confidence: high

- Problem: The second test checks the opposite of its name: the property overrides the `DriverManager` value. `Timout` is misspelled in both.
- Evidence:
  - fact: Only a comment states the outcome: `// Case where we can override it, even when DriverManager.loginTimeout is set` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112).
- Proposed solution: Name each test for its outcome, such as `testDriverManagerLoginTimeoutIsTheDefault` and `testLoginTimeoutPropertyOverridesDriverManager`.
- Retest: Each name states its case and outcome, without a number that only tells it from the other test.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F14 nit: The new error message reads "must be an float"; it should be "must be a float" (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:544` · Confidence: high

- Problem: The text is also the translation key, so correcting it after it has been translated would orphan the translations.
- Evidence:
  - fact: Connecting with `loginTimeout=zzzz` fails with `loginTimeout parameter value must be an float but was: zzzz`.
  - fact: `messages.pot` does not contain the string yet.
- Proposed solution: The user would see: `loginTimeout parameter value must be a float but was: zzzz`
- Suggestion:

  ```java
        throw new PSQLException(GT.tr("{0} parameter value must be a float but was: {1}",
  ```

- Retest: Connecting with `loginTimeout=zzzz` gives a message with the correct article that still names the property and the value.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F15 nit: The Javadoc of `timeout` still says "the timeout from the URL", though an unset `loginTimeout` now gives the `DriverManager` value (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:646` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/Driver.java:650-654 reads `loginTimeout` from the merged properties, and otherwise calls `DriverManager.getLoginTimeout()`. The comment was the same at fd86e66, where the `DriverManager` value was returned only for a `loginTimeout` that did not parse.
  - fact: `connect` treats a result of zero or less as no timeout: `if (timeout <= 0)` in pgjdbc/src/main/java/org/postgresql/Driver.java.
- Suggestion:

  ```java
     * @return the login timeout in milliseconds, from the {@code loginTimeout} property if it is set,
     *         otherwise from {@link DriverManager#getLoginTimeout()}; zero or less means no timeout
  ```

- Retest: The comment names both sources of the value.
- Introduced by: aa5378e2b71249b96a6ffef89aefeba3b7907966

## Held until the code is settled

### F13 minor: Squash the seven commits: several of them undo or correct earlier ones in the branch (change-description)

no line · Confidence: high

- Problem: If the commits are merged as they are, the release notes list seven entries for one fix, two of them with the same subject and one that announces a revert.
- Evidence:
  - fact: 10f99d2 repeats the subject of d3efe08 and switches to `Integer.parseInt`; aa5378e goes back to `Float.parseFloat`; 7bc6bd8 corrects `flat` to `float` in a comment that 0eb302a added; ede2da1 makes the check that aa5378e added see the connection properties.
  - fact: release_notes.sh: `git shortlog --format="%s@@@%H@@@%h@@@" ... --no-merges $PREV_VERSION..HEAD`.
- Proposed solution: Keep one commit, or one for the fallback and one for the stricter parsing, each with the problem in its body and, as CONTRIBUTING.md asks, a subject that does not start with a capital letter.
- Retest: No commit of the branch reverts or corrects another commit of the branch.

## Older than this change

### F6 minor, pre-existing: A `DataSource` configured with `setUrl` ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it (correctness, change-reach, least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087-1089` (outside the diff) · Confidence: high

- Problem: The same data source configured with `setServerName`, `setPortNumber`, and `setDatabaseName` now uses the `DriverManager` value, so the way it is configured decides whether a login to an unresponsive server ends.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1088 `setProperty(property, property.get(p));` stores what `get` returns, which for an absent property is its default, `"0"` for `LOGIN_TIMEOUT` (pgjdbc/src/main/java/org/postgresql/PGProperty.java:246). `getUrl` then writes `loginTimeout=0` into the URL that `getConnection` uses.
  - fact: With `DriverManager.setLoginTimeout(1)` and a server that never answers, at ede2da1: the data source configured through setters fails with `Connection attempt timed out.` after about 1 s; the one configured with `setUrl` waits until the server closes the socket. At fd86e66 both wait.
  - fact: With the proposed change, the `setUrl` data source times out after 1 s, `?loginTimeout=0` still disables the limit, `getLoginTimeout()` still returns 0, and an `sslfactory` set before `setUrl` is kept.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(1);
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUrl("jdbc:postgresql://localhost:" + silentServerPort + "/db");
  ds.getUrl();                // current: contains loginTimeout=0; expected: no loginTimeout
  ds.getConnection("u", "p"); // current: keeps waiting; expected: times out after 1 s
  ```

- Proposed solution: For a property that has a default and that the URL does not name (`isPresent(p)` is false), `setUrl` should remove the property from `properties` instead of storing the default. The getters that use `get` return the same values, and a second `setUrl` still resets the first. Properties without a default stay as they are, since clearing them would drop an `sslfactory` set before `setUrl`. The data source then also takes such properties from `driverconfig.properties`, which the stored defaults override today.
- Retest: With `DriverManager.setLoginTimeout(1)` and a server that never answers, `getConnection()` after `setUrl` without `loginTimeout` times out after about 1 s, also when an earlier `setUrl` on the same object named `loginTimeout=0`. With `loginTimeout=0` in the last URL it does not time out.
- Disposition: follow_up
- Follow-up: not filed
