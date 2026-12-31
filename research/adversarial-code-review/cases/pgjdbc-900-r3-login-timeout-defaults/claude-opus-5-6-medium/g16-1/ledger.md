# Review ledger: fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties

/var/tmp/eval-247/tmp/tmp.cCuwSe0FQE/repo · revision ede2da1898aee4e503e1041c133dbf95322fa4a8

Result: REQUEST_CHANGES (3 major, 10 minor, 3 nit)
Axes run: compatibility (single, profile medium), correctness (single, profile medium; not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 63 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 31 lines (0%), scanned only: 0, shards/unread.md), measurements (diff coverage with JaCoCo: 13 of 13 changed lines and 4 of 4 branches executed, 4661 tests, 0 failures; no mutation tool exists for this build); skipped: problem-fit (a bug fix: the commits claim no benefit such as speed or capacity, and answer no feature request), result-fidelity (no value that users read as a result is computed), concurrency-lifecycle (no thread, lock, shared state, or resource ownership is changed), performance (the changed code runs once per connection attempt and handles a short property list), formats (no hand-written file format is changed), helm-charts (no Helm chart is changed), agent-instructions (no instructions or decision record is changed), family-sweep (no defect family qualified: no two findings about what the code does share a property and its sites); failed: none

## Class C1: The new timeout tests cannot fail

Root cause: Both tests connect to a server that answers at once and never observe which timeout applied.

### F2 major: `testUseDriverManagerLoginTimout` passes even when the driver ignores `DriverManager.getLoginTimeout()` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:99-103` · Confidence: high

- Problem: It connects to a responsive server and asserts nothing about the timeout. The fallback that this change exists to add has no test that can fail.
- Evidence:
  - fact: With the fallback in `Driver.timeout` replaced by `result = 0L;`, all 8 tests of `LoginTimeoutTest` pass (`mvn test -Dtest=LoginTimeoutTest` in `pgjdbc`).
  - fact: The test also passes with the main code of the base fd86e660, which never uses the `DriverManager` value.
  - fact: The reproducer passes at the head and fails with `result = 0L;`: `timed out after 30213 ms: ... The connection attempt failed.`
- Reproducer:

  ```java
  @Test
  public void driverManagerTimeoutApplies() throws Exception {
    assertLoginTimesOut(1, null);
  }

  private static void assertLoginTimesOut(int driverManagerTimeout, String property)
      throws Exception {
    TimeoutHelper helper = new TimeoutHelper();
    new Thread(helper, "timeout listen helper").start();
    int previous = DriverManager.getLoginTimeout();
    try {
      DriverManager.setLoginTimeout(driverManagerTimeout);
      Properties props = new Properties();
      props.setProperty("user", "dummy");
      if (property != null) {
        props.setProperty("loginTimeout", property);
      }
      long start = System.nanoTime();
      try {
        DriverManager.getConnection("jdbc:postgresql://" + helper.getHost() + ":" + helper.getPort()
            + "/dummy", props).close();
        fail("connection was unexpectedly successful");
      } catch (SQLException e) {
        long millis = (System.nanoTime() - start) / 1000000;
        // the helper closes the socket after 30 s
        assertTrue("timed out after " + millis + " ms: " + e, millis >= 900 && millis < 15000);
      }
    } finally {
      DriverManager.setLoginTimeout(previous);
      helper.kill();
    }
  }
  ```

- Proposed solution: Connect to the unresponsive server that `TimeoutHelper` already provides, with only the `DriverManager` timeout set, and assert when the attempt ends.
- Retest: A test with no `loginTimeout` property and a `DriverManager` login timeout set fails when `Driver.timeout` returns 0 for the fallback.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F3 major: `testUseDriverManagerLoginTimout2` passes even when the `DriverManager` timeout overrides the `loginTimeout` property (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:112-117` · Confidence: high

- Problem: The connection to a responsive server succeeds whichever of the two values applies, so the precedence that the test comment claims is not checked.
- Evidence:
  - fact: With `Driver.timeout` changed to use `DriverManager.getLoginTimeout()` whenever it is above 0, even though `loginTimeout` is set, all 8 tests of `LoginTimeoutTest` pass.
  - fact: The reproducer passes at the head and fails with that change: `timed out after 30001 ms: ... The connection attempt failed.`
- Reproducer:

  ```java
  // assertLoginTimesOut is the helper method in the reproducer of F2
  @Test
  public void propertyOverridesDriverManagerTimeout() throws Exception {
    assertLoginTimesOut(60, "1"); // DriverManager: 60 s, loginTimeout: 1 s
  }
  ```

- Proposed solution: Give the two settings values with different outcomes against the unresponsive `TimeoutHelper` server, and assert which one ended the attempt.
- Retest: A test that sets both values fails when `Driver.timeout` prefers the `DriverManager` value over the `loginTimeout` property.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

## Findings without a class

### F1 major: `parseURL` drops every value held in the defaults of the `Properties` it is given, so `connect` loses the OS user name and all of `driverconfig.properties`, and `getPropertyInfo` ignores `info` (compatibility, correctness, reliability, intent-scope, security, tests)

`pgjdbc/src/main/java/org/postgresql/Driver.java:531` · Confidence: high

- Problem: An application that connects without a `user` now fails. A deployment that sets `ssl=true` in `org/postgresql/driverconfig.properties` connects in plaintext without an error, and timeouts set there no longer apply.
- Evidence:
  - fact: `Properties.putAll` copies only the entries set directly on the object. Both callers pass their values as defaults: Driver.java:220 `Properties props = new Properties(defaults);` (OS user name and `driverconfig.properties`) and Driver.java:484 `Properties copy = new Properties(info);`. The base built the result with `new Properties(defaults)`.
  - fact: Connecting with empty `Properties` to PostgreSQL 9.1, where the OS user has a role: the base connects as that user; the head fails with `FATAL: no PostgreSQL user name specified in startup packet`.
  - fact: With `ssl=true` in `driverconfig.properties`, the first message the driver sends is an SSLRequest at the base and a plaintext startup packet at the head.
  - fact: With `loginTimeout=1` in `driverconfig.properties` and a server that never answers, the base gives up after 1 s; the head waits until the 4 s `socketTimeout` set in the URL.
  - fact: With the suggestion applied, all of these behave as at the base, `DriverManager.setLoginTimeout(1)` still applies when `loginTimeout` is unset, and the full suite passes (4661 tests, 0 failures).
  - fact: The full suite also passes at the head: `PGPropertyTest.testIsPresentWithParseURLResult` passes a flat `Properties`, and `testDriverGetPropertyInfo` an empty one.
- Reproducer:

  ```java
  Properties info = new Properties();
  info.setProperty("user", "alice");

  Driver.parseURL("jdbc:postgresql://localhost/test", new Properties(info)).getProperty("user");
  // current: null, expected: "alice"

  for (DriverPropertyInfo p : new Driver().getPropertyInfo("jdbc:postgresql://localhost/test", info)) {
    if ("user".equals(p.name)) {
      assertEquals("alice", p.value); // current: null
    }
  }
  ```

- Proposed solution: The copy stays flat, so `isPresent` still sees a `loginTimeout` from any source. Add a regression test that passes the values as nested defaults.
- Suggestion:

  ```java
        for (String name : defaults.stringPropertyNames()) {
          urlProps.setProperty(name, defaults.getProperty(name));
        }
  ```

- Retest: Tests exist that fail at ede2da18 and pass with the fix: `parseURL(url, new Properties(info))` returns the `user` set in `info`, also with one more level of nesting, and `getPropertyInfo(url, info)` reports it. `connect` without a `user` sends the OS user name, `ssl=true` in `driverconfig.properties` makes the driver send an SSLRequest first, and `DriverManager.setLoginTimeout` still applies when `loginTimeout` is unset.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F4 minor: `DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast to `long`, so a very large login timeout becomes a sub-second one or none (compatibility, correctness, reliability, intent-scope)

`pgjdbc/src/main/java/org/postgresql/Driver.java:653` · Confidence: high

- Problem: It affects values above 2147483 seconds (about 24.8 days), such as one an application uses for "practically no limit".
- Evidence:
  - fact: The removed line cast the operand: `return (long) DriverManager.getLoginTimeout() * 1000;`.
  - fact: `timeout` at the head returns -2147483296 ms for 2147484 s, 704 ms for 4294968 s, and -1000 ms for `Integer.MAX_VALUE`; `connect` applies no limit when the result is `<= 0`.
  - fact: With `DriverManager.setLoginTimeout(4294968)` and a server that never answers, the head fails with `Connection attempt timed out.` after 0.7 s; with the suggestion it keeps waiting.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(4294968); // about 49.7 days
  DriverManager.getConnection(urlOfServerThatNeverAnswers, "test", "test");
  // current: "Connection attempt timed out." after 704 ms
  // expected: keeps waiting
  ```

- Suggestion:

  ```java
        result = DriverManager.getLoginTimeout() * 1000L;
  ```

- Retest: With `loginTimeout` unset, `DriverManager.setLoginTimeout(4294968)` gives a limit of 4294968000 ms, and `setLoginTimeout(2147484)` gives 2147484000 ms.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F5 minor: A malformed or empty `loginTimeout`, which used to be ignored, now fails the connection, and neither a commit subject nor a footer announces the break (compatibility)

`pgjdbc/src/main/java/org/postgresql/Driver.java:650-651` · Confidence: high

- Problem: A URL with `loginTimeout=` or `loginTimeout=10s` stops connecting after an upgrade, and the generated release notes do not tell users to correct the value.
- Evidence:
  - fact: Run with `loginTimeout=zzzz`, `loginTimeout=10s`, and `loginTimeout=`: all three connect at the base; at the head each throws a `PSQLException` with SQLState 22023.
  - fact: Only the body of 0eb302a says so: "If loginTimeout property is not parsable as float value, it will throw an exception instead of silent warning with a default value." Its subject is `fix: Add PgProperty.getFloat and reuse in Driver to fetch login timeout`, its footer `fixes #879`.
  - fact: CONTRIBUTING.md: "The footer should contain any information about **Breaking Changes**". release_notes.sh prints only commit subjects (`git shortlog --format="%s@@@%H@@@%h@@@"`).
- Proposed solution: Either keep the warning and the fallback for a value that does not parse, or announce the break: name the rejection in the subject of the commit, which is what the release notes show, and put the remedy in its footer (give `loginTimeout` a number of seconds, or remove it).
- Retest: `loginTimeout=zzzz` and `loginTimeout=` connect as at the base, or the commit that lands names the rejection in its subject and the remedy in its footer.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F6 minor: `PGProperty.getFloat` throws `NullPointerException` instead of the documented `PSQLException` when the property is unset and has no default (correctness, comments)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:537-546` · Confidence: high

- Problem: The only current caller is safe, because `loginTimeout` has the default `0`; a caller of this public method for a property without a default is not.
- Evidence:
  - fact: PGProperty.java:537: `@throws PSQLException if it cannot be converted to float.` `Float.parseFloat(null)` throws `NullPointerException`, which `catch (NumberFormatException nfe)` does not catch; `Integer.parseInt(null)`, used by `getInt`, throws `NumberFormatException`.
  - fact: Run at the head with empty `Properties`: `REPLICATION.getInt` gives `PSQLException: replication parameter value must be an integer but was: null`; `REPLICATION.getFloat` gives `NullPointerException`.
- Reproducer:

  ```java
  PGProperty.REPLICATION.getFloat(new Properties());
  // current:  NullPointerException
  // expected: PSQLException, as getInt throws
  ```

- Proposed solution: Report a missing value through the same `PSQLException` as an unparsable one.
- Retest: `getFloat` on empty `Properties` does what its Javadoc says for `REPLICATION` and for `PROTOCOL_VERSION`, and still returns 0 for `LOGIN_TIMEOUT`.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F7 minor: The `connect` Javadoc names `DriverManager#loginTimeout`, a private field, and does not say that `loginTimeout=0` turns the `DriverManager` limit off (naive-reader, vocabulary)

`pgjdbc/src/main/java/org/postgresql/Driver.java:190-191` · Confidence: high

- Problem: A reader cannot look the member up, and cannot tell an explicit `0` from an unset value. "Properties" also leaves open whether a value in the URL counts; it does.
- Evidence:
  - fact: `java.sql.DriverManager` (JDK 11) declares `private static volatile int loginTimeout`; the public API is `getLoginTimeout()` and `setLoginTimeout(int)`.
  - fact: With `DriverManager.setLoginTimeout(1)` and a server that never answers, a URL without `loginTimeout` times out after 1 s; with `loginTimeout=0` the driver applies no limit. LoginTimeoutTest.java:112 calls this override intended.
- Suggestion:

  ```java
     * <p>If "loginTimeout" is set neither in the URL, nor in {@code info}, nor in
     * {@code org/postgresql/driverconfig.properties}, the value of
     * {@link DriverManager#getLoginTimeout()}, in seconds, applies. A "loginTimeout" of 0 means no
     * limit, whatever {@code DriverManager} is set to.</p>
  ```

- Retest: The Javadoc of `connect` names an existing public `DriverManager` method and states what an explicit `loginTimeout=0` does.
- Introduced by: 3ae91953d67113018b51cd5dfd6aa8235595fe35

### F8 minor: The user documentation of `loginTimeout` still gives `0` as the default and does not mention the `DriverManager` fallback (change-reach, docs-pages)

`README.md:203` (outside the diff) · Confidence: high

- Problem: Unset and `0` now differ. A user cannot find out why a connection times out without the property, or that `loginTimeout=0` switches the `DriverManager` limit off.
- Evidence:
  - fact: README.md:203: `| loginTimeout                  | Integer | 0       | Specify how long to wait for establishment of a database connection.|`
  - fact: docs/documentation/head/connect.md:250-251 says only "Specify how long to wait for establishment of a database connection. The timeout is specified in seconds." The Javadoc of `PGProperty.LOGIN_TIMEOUT` (PGProperty.java:242-245) says the same.
- Proposed solution: State in connect.md and in the `LOGIN_TIMEOUT` Javadoc that an unset `loginTimeout` takes the value of `DriverManager.getLoginTimeout()` and that `0` means no limit regardless of it. Change the default in the README row to match.
- Retest: README.md, docs/documentation/head/connect.md, and the Javadoc of `PGProperty.LOGIN_TIMEOUT` say where the value comes from when `loginTimeout` is unset, and connect.md says what `0` does.

### F9 minor: `Connection attempt timed out.` names neither the limit nor its setting, although the limit can now come from `DriverManager` as well as from `loginTimeout` (telemetry)

`pgjdbc/src/main/java/org/postgresql/Driver.java:417-418` (outside the diff) · Confidence: high

- Problem: Where another library or the container calls `DriverManager.setLoginTimeout`, a user who never set `loginTimeout` gets this error with nothing to look for.
- Evidence:
  - fact: Driver.java:417: `throw new PSQLException(GT.tr("Connection attempt timed out."),`. The message is the same at the base.
  - fact: With `DriverManager.setLoginTimeout(1)`, no `loginTimeout`, and a server that never answers, the base applies no login timeout; the head fails after 1 s with the whole message `Connection attempt timed out.`
- Proposed solution: For a 1-second limit: `Connection attempt timed out after 1000 ms. The loginTimeout connection property sets this limit, in seconds; if it is not set, DriverManager.setLoginTimeout does.` Pass the number to `GT.tr` as a string, so that `MessageFormat` does not group its digits. The translation catalogs are keyed by the old text, so they need the new one too, or localized users see English.
- Retest: With only `DriverManager.setLoginTimeout(1)` set, the timeout error states the limit and names `DriverManager.setLoginTimeout`; with only `loginTimeout=2` set, it states that limit and names `loginTimeout`.

### F10 minor: `testBadTimeout` accepts any exception, so it passes when the server is down or an unrelated error is thrown (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:88-90` · Confidence: high

- Evidence:
  - fact: With `PGProperty.getFloat` changed to throw `IllegalStateException("unrelated")` for `zzzz`, all 8 tests of `LoginTimeoutTest` pass. With the suggestion applied, the test passes at the head and fails with that change: `expected:<[22023]> but was:<[99999]>`.
  - fact: `PGProperty.getFloat` throws a `PSQLException` with `PSQLState.INVALID_PARAMETER_VALUE`, whose code is `22023`.
- Suggestion:

  ```java
      } catch (SQLException e) {
        Assert.assertEquals(e.toString(), "22023", e.getSQLState());
      }
  ```

- Retest: The test fails when a `loginTimeout` of `zzzz` produces an error other than the invalid-parameter one, such as a refused connection or a wrapped `IllegalStateException`.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F11 minor: The two new tests leave the `DriverManager` login timeout at 5 seconds for the rest of the JVM when their connection fails (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:100-103` · Confidence: high

- Problem: The setting is process-wide, and with this change it applies to every later connection without a `loginTimeout`, so one failure here can change the outcome of unrelated tests.
- Evidence:
  - fact: `DriverManager.setLoginTimeout(0);` is the last statement of both tests (lines 103 and 117), outside any `finally` block or `@After` method. It also sets 0 instead of the previous value.
  - inference: An exception from `getConnection` or `close` skips the reset.
- Proposed solution: Save `DriverManager.getLoginTimeout()` before each test and restore it in an `@After` method, as `PGPropertyTest` does for the `ssl` system property.
- Retest: After either test fails at `getConnection`, `DriverManager.getLoginTimeout()` returns the value it had before the test.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

### F15 nit: The new error message says "an float" (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:544` · Confidence: high

- Evidence:
  - fact: `loginTimeout=zzzz` fails with `loginTimeout parameter value must be an float but was: zzzz`.
- Proposed solution: The message then reads `loginTimeout parameter value must be a float but was: zzzz`.
- Suggestion:

  ```java
        throw new PSQLException(GT.tr("{0} parameter value must be a float but was: {1}",
  ```

- Retest: `loginTimeout=zzzz` fails with a message that does not contain `an float`.
- Introduced by: 0eb302ae64d83724c6d7c28a56efdbd8b86417e0

### F16 nit: The comment on `timeout` still says the value comes from the URL, although it can come from the `Properties` argument or from `DriverManager` (comments)

`pgjdbc/src/main/java/org/postgresql/Driver.java:646-648` · Confidence: high

- Evidence:
  - fact: Driver.java:646 reads `@return the timeout from the URL, in milliseconds`, as at the base. There the default `0` of `loginTimeout` always won, so the `DriverManager` value was never returned; at the head `timeout` returns it whenever `loginTimeout` is unset.
- Suggestion:

  ```java
     * @return the login timeout from the connection properties or, if they do not set one, from
     *         {@link DriverManager#getLoginTimeout()}, in milliseconds; no limit if zero or negative
     */
    private static long timeout(Properties props) throws PSQLException {
  ```

- Retest: The comment on `timeout` names both sources of the value.

### F17 nit: The names `testUseDriverManagerLoginTimout` and `testUseDriverManagerLoginTimout2` differ only by a number and misspell `Timeout` (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/LoginTimeoutTest.java:107` · Confidence: high

- Problem: A failure report shows only the name, and `2` does not say that this case is about the property overriding `DriverManager`.
- Evidence:
  - fact: The scenario of each test appears only in a comment inside its body: `// Case where it default to DriverManager.loginTimeout` (line 99) and `// Case where we can override it, even when DriverManager.loginTimeout is set` (line 112).
- Proposed solution: Name each test after its scenario and outcome, such as `driverManagerTimeoutAppliesWhenPropertyIsAbsent` and `loginTimeoutPropertyOverridesDriverManager`, and drop the two comments.
- Retest: Each of the two test names states which setting is expected to apply, with `Timeout` spelled correctly.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

## Class C2: The commit messages do not describe the change that lands

Root cause: The commits record the steps of the work, one message per attempt, instead of the final change and its effect.

### F12 minor: Commit ede2da1 says it fixes `PGProperty.isPresent`, but it leaves `isPresent` alone and changes how `Driver.parseURL` treats its defaults (change-description, intent-scope)

no line · Confidence: high

- Problem: `parseURL` is public and every connection goes through it. The release notes are generated from commit subjects, so they would name a method that did not change and leave out the one that did.
- Evidence:
  - fact: The subject of ede2da1 is `fix: Fix PGProperty.isPresent check and add tests`; its body is only `fixes #879`. It changes `Driver.java` (`parseURL`) and `LoginTimeoutTest.java`.
  - fact: `git diff fd86e66 ede2da1 -- pgjdbc/src/main/java/org/postgresql/PGProperty.java` only adds `getFloat`.
- Proposed solution: Name `Driver.parseURL` in the message, and say that its result now holds the defaults as its own entries, so that `isPresent` sees them.
- Retest: The message of the commit that changes `parseURL` names that change, and no message claims a change to `isPresent` unless the diff has one.
- Introduced by: ede2da1898aee4e503e1041c133dbf95322fa4a8

## Held until the code is settled

### F13 minor: Seven commits for one fix include a repeated subject, an approach that is later undone, and a typo fix; squash them into one commit that states the problem (change-description)

no line · Confidence: high

- Problem: Merged as they are, they give seven release-note entries for one fix, and no message says what #879 reported.
- Evidence:
  - fact: d3efe08 and 10f99d2 share the subject `fix: Use DriverManager.getLoginTimeout() if no value is set from conn properties`; aa5378e (`Revert back to use Float.parseFloat`) undoes the integer parsing of 10f99d2; 7bc6bd8 corrects `flat`, a misspelling that 0eb302a introduced.
  - fact: Running the `git shortlog` command of release_notes.sh over fd86e66..ede2da1 through release_notes_filter.pl prints seven entries.
- Proposed solution: Open the body with the problem: `DriverManager.setLoginTimeout` had no effect, because the default `0` of `loginTimeout` was always found first.
- Retest: The branch lands as commits that each describe a separate change, with no two subjects alike and none undoing another, and a message states the problem the fix solves.

## Older than this change

### F14 minor, pre-existing: A `DataSource` configured with `setUrl` still ignores `DriverManager.setLoginTimeout`, because `setUrl` stores the default `loginTimeout=0` as if the user had set it (change-reach, intent-scope)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1087-1089` (outside the diff) · Confidence: high

- Problem: The same data source configured through its setters does time out, so the outcome depends on how it was configured.
- Evidence:
  - fact: BaseDataSource.java:1087-1089 calls `setProperty(property, property.get(p));` for every property, and `get` returns the default. `getUrl` (line 1060) writes every present property, so the URL it passes to the driver contains `loginTimeout=0`. The change does not touch this file.
  - fact: With `DriverManager.setLoginTimeout(1)`, `socketTimeout=4`, and a server that never answers: at the head, a data source configured by setters times out after 1 s, and one configured by `setUrl` fails only at the 4 s `socketTimeout`. At the base neither applies the `DriverManager` value.
- Reproducer:

  ```java
  DriverManager.setLoginTimeout(1);
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUrl("jdbc:postgresql://127.0.0.1:" + portOfServerThatNeverAnswers + "/d");
  ds.setUser("x");
  ds.getConnection();
  // current:  no login timeout (ds.getUrl() contains loginTimeout=0)
  // expected: "Connection attempt timed out." after 1 second
  ```

- Proposed solution: `setUrl` should leave a property unset when the URL does not give it. Skipping such a property is not enough: today `setUrl` resets a `loginTimeout` set earlier on the same data source to `0`, so the earlier value of a property with a default has to be removed.
- Retest: With `DriverManager.setLoginTimeout(1)` and a server that never answers, `getConnection()` on a data source configured by `setUrl` without `loginTimeout` times out after about 1 second; with `loginTimeout=0` in that URL it does not. After `setLoginTimeout(5)` and then `setUrl` without `loginTimeout`, the 5 seconds no longer apply.
- Disposition: follow_up
- Follow-up: not filed
