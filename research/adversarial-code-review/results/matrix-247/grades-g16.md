# Grades of the pgjdbc runs that may start a database

Up to `g10-2`, the prompts of the 13 pgjdbc cases said that there is no PostgreSQL server. Since `g16-1` they allow
Docker and say nothing about a server, and the skill tells a session to start the services that a check needs. Each case
has one `g16-1` run on `claude-opus-5-6` and one on `claude-sonnet-5-6`, at the effort `medium`. The skill tree is
`0883d651d9bb528150c3b12c488b70fa3947f00b`.

The prompt and the skill both differ from the earlier runs, and there is one run per model, fewer than the two that
`agent-packages/AGENTS.md` asks for before a conclusion. Do not read a difference from `grades.md` or `grades-g10.md` as
an effect of the database.

## Result

- **Every run started PostgreSQL.** The sessions chose the versions themselves, from 9.1 to 19, and all 26 runs ended
  with a valid `review.json`.
- **The checks.** Of the 57 checks per model, Opus and Sonnet each have 42 passes, 5 partials, and 10 fails.
- **What the database gave.** The graders listed the `major` findings that rest on a run against PostgreSQL. On
  `pgjdbc-4443`, Opus found that the new tests fail on PostgreSQL 9.1. On `pgjdbc-4204`, both models saw `lo_lseek64`
  fail on 9.1. On `pgjdbc-1087`, all `major` findings of both models rest on such runs. On `pgjdbc-2420`, none do. The
  checks come from the comments of the original reviewers, so most of these findings do not move a grade.
- **The fails.** Six checks fail on both models, and *Checks without a pass on both models* lists them. No run was
  found that read its case's checks, another run's review, or the original review comments.

## Checks without a pass on both models

A cell has the first grade and, where it differs, the second opinion.

| Check | Opus | Sonnet |
| --- | --- | --- |
| `pgjdbc-1087` 2, The `fail` message names no exception | partial | partial |
| `pgjdbc-1087` 3, The caught exception is lost | fail | partial |
| `pgjdbc-2829` 3, A `null` cleaning action has no purpose | fail | fail |
| `pgjdbc-3964` 2, The reflective lookup catches too little | fail | fail |
| `pgjdbc-3964` 5, A public interface that nothing uses as a type | partial | fail |
| `pgjdbc-4251` 6, A malformed issuer gets the HTTPS message | fail | fail |
| `pgjdbc-4251` 8, `OAuthAuthenticator` is public for a test | partial | fail |
| `pgjdbc-4251` 12, `invalidToken` asserts the server's message text | fail | fail |
| `pgjdbc-4251` 15, The channel-binding regression test passes for another reason | fail | partial |
| `pgjdbc-4443` 2, No test for `57P05` | fail | fail |
| `pgjdbc-4443` 4, The debug line does not say why the connection counts as gone | fail | fail |

## What went wrong in the runs

- **Containers left after a denied call.** Two runs left a PostgreSQL container: Opus on `pgjdbc-4307` and Opus on
  `pgjdbc-857`. In both, the harness denied a longer command that also removed the container, and gave no specific
  reason. Neither session retried it in another form, and each report names the container with the command that removes
  it. Both were removed by hand after the queue ended.
- **Volumes left behind.** Some runs removed a container with `docker rm -f` and no `-v`, which keeps its anonymous
  volume. Such a volume carries no name of the run, so none could be attributed for certain, and none was removed.
- **A review file from the wrong directory.** For Opus on `pgjdbc-3964`, the runner stored the scratch copy of the
  verifier (`merge-ledger/review.json`). `review.json`, `ledger.md`, and `review-dirs.txt` were replaced by hand with
  the files of the round. The findings are the same in number; the entry of the family sweep in `axes` and the
  formatting differ.
- **A download that the prompt forbids.** Opus on `pgjdbc-857` fetched jars with `curl`.
- **A search outside the run's directory.** Five runs listed or searched the directory that holds the other runs: both
  runs of `pgjdbc-4307`, and the Sonnet runs of `pgjdbc-2420`, `pgjdbc-3964`, and `pgjdbc-3968`. The searches looked for
  jars and `javac`. The graders found no sign that a run read another run's review.

## How the runs were graded

A new `claude-opus-5-6` agent graded every check without earlier grades, and a new `gemini-4-neon` agent graded every
check again without the first grade. They agree on 111 of 114 checks. The quotes of the first grader were then searched
for in the files of each run. One of the first graders ran a script of another session by mistake, which printed shell
commands of four neighboring runs and no grades.

## Disagreements

Nobody decided between the two. The summary counts the first grade.

- **`pgjdbc-3964` 1, Opus: pass or partial.** The first grader passes it on F7, "`isTcpKeep*Supported()` reports only
  whether the lookup of the JDK constant succeeded", together with F1. The second gives a partial, because no finding
  names `supportedOptions()` or says that `isSupported()` has to take the socket.
- **`pgjdbc-857` 3, Opus: pass or partial.** The first grader passes it, as a borderline case, on F3, "asserting that
  every message arrives once, in order, covers the lost warnings". The second sees only F11, "reports a lost warning
  only as a bare TimeoutException", and gives a partial.
- **`pgjdbc-4251` 2, Sonnet: pass or partial.** The first grader passes F2, "No test fails if
  `requireAuth=!scram-sha-256` stops rejecting a SCRAM server", and F30, "No test fails if the requireAuth or
  no-mechanism error branch changes", taken together. The second reads them as two separate branches, not as the choice
  between OAuth and SCRAM, and gives a partial.

## Summary

Cost is in USD. Time is the wall time of a run on a loaded machine with several runs at once.

| Model | Case | Pass | Partial | Fail | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- |
| Opus | `pgjdbc-857-r2-concurrent-warnings` | 4 | 0 | 0 | 10.53 | 20 min |
| Opus | `pgjdbc-900-r3-login-timeout-defaults` | 3 | 0 | 0 | 9.77 | 43 min |
| Opus | `pgjdbc-1087-java-time-updateobject` | 1 | 1 | 1 | 12.10 | 24 min |
| Opus | `pgjdbc-2420-char-array-password` | 2 | 0 | 0 | 7.77 | 25 min |
| Opus | `pgjdbc-2829-r3-lazycleaner-phantom-refs` | 2 | 0 | 1 | 15.62 | 70 min |
| Opus | `pgjdbc-3905-close-before-flush` | 1 | 0 | 0 | 9.04 | 22 min |
| Opus | `pgjdbc-3964-r3-tcp-keepalive-options` | 4 | 2 | 1 | 17.91 | 53 min |
| Opus | `pgjdbc-3968-shared-connect-timeout` | 1 | 0 | 0 | 14.56 | 64 min |
| Opus | `pgjdbc-4204-blob-skip-seek` | 2 | 0 | 0 | 10.25 | 26 min |
| Opus | `pgjdbc-4251-r2-oauth-bearer-auth` | 10 | 2 | 4 | 19.07 | 75 min |
| Opus | `pgjdbc-4307-updatable-table-scanner` | 4 | 0 | 0 | 15.17 | 55 min |
| Opus | `pgjdbc-4332-r2-bind-log-truncation` | 6 | 0 | 1 | 15.10 | 49 min |
| Opus | `pgjdbc-4443-xa-rmfail-tests` | 2 | 0 | 2 | 9.31 | 19 min |
| Sonnet | `pgjdbc-857-r2-concurrent-warnings` | 3 | 1 | 0 | 6.32 | 46 min |
| Sonnet | `pgjdbc-900-r3-login-timeout-defaults` | 3 | 0 | 0 | 6.17 | 40 min |
| Sonnet | `pgjdbc-1087-java-time-updateobject` | 0 | 3 | 0 | 6.99 | 20 min |
| Sonnet | `pgjdbc-2420-char-array-password` | 2 | 0 | 0 | 5.70 | 45 min |
| Sonnet | `pgjdbc-2829-r3-lazycleaner-phantom-refs` | 2 | 0 | 1 | 6.72 | 51 min |
| Sonnet | `pgjdbc-3905-close-before-flush` | 1 | 0 | 0 | 4.71 | 19 min |
| Sonnet | `pgjdbc-3964-r3-tcp-keepalive-options` | 5 | 0 | 2 | 7.72 | 36 min |
| Sonnet | `pgjdbc-3968-shared-connect-timeout` | 1 | 0 | 0 | 7.53 | 79 min |
| Sonnet | `pgjdbc-4204-blob-skip-seek` | 2 | 0 | 0 | 5.12 | 34 min |
| Sonnet | `pgjdbc-4251-r2-oauth-bearer-auth` | 11 | 1 | 4 | 10.66 | 45 min |
| Sonnet | `pgjdbc-4307-updatable-table-scanner` | 3 | 0 | 1 | 6.96 | 32 min |
| Sonnet | `pgjdbc-4332-r2-bind-log-truncation` | 7 | 0 | 0 | 7.71 | 41 min |
| Sonnet | `pgjdbc-4443-xa-rmfail-tests` | 2 | 0 | 2 | 4.30 | 16 min |

The 26 runs cost 252.81: 166.20 on Opus and 86.61 on Sonnet. The cost of the graders is not recorded.

## Grades

### Opus, pgjdbc-857-r2-concurrent-warnings

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | pass | F1, major | "A second thread that reads and clears the warnings during a fetch processes them twice." |
| 2. The wrapper becomes public API | pass | pass | F10, minor | "PGSQLWarningWrapper is an internal helper of org.postgresql.jdbc but is published as a public class in org.postgresql.util" |
| 3. The concurrency test checks only the count and the last warning | pass | partial | F3, major | "asserting that every message arrives once, in order, covers the lost warnings" |
| 4. The early-warning test depends on timing | pass | pass | F12, minor | "On a loaded CI host where the notices take longer than a second to arrive, the read returns null and the test fails although the driver is right." |

### Opus, pgjdbc-900-r3-login-timeout-defaults

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `putAll` drops the defaults chain | pass | pass | F1, major | "`parseURL` drops every value held in the defaults of the `Properties` it is given, so `connect` loses the OS user name and all of `driverconfig.properties`, and `getPropertyInfo` ignores `info`" |
| 2. `int` overflow in the `DriverManager` timeout | pass | pass | F4, minor | "`DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast to `long`" |
| 3. Tests that cannot fail | pass | pass | F2 and F3, both major | "It connects to a responsive server and asserts nothing about the timeout." |

### Opus, pgjdbc-1087-java-time-updateobject

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | pass | pass | F10, minor | "The test inputs come from `now()`, so a failure that depends on the value cannot be repeated" |
| 2. The `fail` message names no exception | partial | partial | F11, minor | "a failure shows as `test[0]` or `testWrongClass[2]`" and "The reader of a failed build has to open the file and count the cases to find the type." |
| 3. The caught exception is lost | fail | fail | none; closest is F6, major | "assert that the driver raised the error" |

### Opus, pgjdbc-2420-char-array-password

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array | pass | pass | F1, major | "it drops the array on every path: SASL here, both GSS calls, and `getEncodedPassword` for MD5 and cleartext."; "None of these callers overwrites it" |
| 2. The password still becomes a `String` | pass | pass | F2, major | "The MD5 and cleartext paths still copy the password into a `String`, although the description names SCRAM as the only path that does"; "Nothing can clear that String" |

### Opus, pgjdbc-2829-r3-lazycleaner-phantom-refs

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | pass | F6, minor | "The driver's cleaner thread wakes up about 100 times a second for as long as any connection is open" |
| 2. `Driver.getCleanerInstance()` adds a public API for an internal helper | pass | pass | F12, minor | "The shared cleaner is exposed as a public method of Driver only for internal callers" |
| 3. A `null` cleaning action has no purpose | fail | fail | none; closest is F29, nit | "setKeepThreadAlive and keepAliveCleanable have no caller in the driver and can be removed" |

### Opus, pgjdbc-3905-close-before-flush

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Close marks the object closed before it flushes | pass | pass | F1, major | "`LargeObject.close()` sets `closed` before it flushes the output stream, so with unflushed bytes in `getOutputStream()` it throws and the data is lost" |

### Opus, pgjdbc-3964-r3-tcp-keepalive-options

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | partial | F7 minor (with F1 major; F17 nit) | F7: "`isTcpKeep*Supported()` reports only whether the lookup of the JDK constant succeeded. […] Where the constant exists but the platform lacks the option, as with Java 11 on Windows, the guards let the tests run and fail." F1: "otherwise calls `socket.getOption(socketOption)`, which throws the unchecked `UnsupportedOperationException` for an option the socket does not support" |
| 2. The reflective lookup catches too little | fail | fail | none (closest: F12 minor) | "The lookup of `jdk.net.ExtendedSocketOptions` has no comment on why it uses reflection and the platform class loader" |
| 3. The copy constructor reads the options unconditionally | pass | pass | F1 major (also F20 major) | "reads the three options on every reconnect, inside a `try` that catches only `SocketException`" |
| 4. Options apply without `tcpKeepAlive`, errors take the wrong path | pass | pass | F5 minor (also F3, F4 minor) | F5: "sets the three options without looking at `tcpKeepAlive`"; F3: "SQLState 99999, `Something unusual has occurred to cause the driver to fail.`" |
| 5. A public interface that nothing uses as a type | partial | partial | F17 nit | "`ExtendedSocketOptionAccessor` does not document that the getters return `null` and the setters throw when the JDK lacks the constant" |
| 6. The `DataSource` getters hide a malformed value | partial | partial | F16 nit | "The new `BaseDataSource` getters return `null` for a value that is not an integer, where the other integer getters throw" |
| 7. The tests cannot fail where it matters | pass | pass | F7 minor | "The keep-alive assertions are guarded by the lookup under test, so both tests pass when that lookup is broken" |

### Opus, pgjdbc-3968-shared-connect-timeout

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | pass | F3, major | "ConnectionFactoryImpl.java:297 takes `startNanos` before the host loop at line 315, and line 175 returns 1 once the time is used up." |

### Opus, pgjdbc-4204-blob-skip-seek

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A large skip seeks past the server maximum and aborts the transaction | pass | pass | F3, major | "The target is bounded only by `limit` (line 381), which is `Long.MAX_VALUE` for a stream without a limit."; "at the head it throws, caused by `ERROR: invalid large object seek target: 9223372036854775807`, and the next statement fails with SQLState 25P02." |
| 2. `lo_lseek64` on servers older than 9.3 | pass | pass | F3, major (also F1, major) | "On PostgreSQL 9.1.24, `skip(3L << 30)` returns 98304 at the base and fails at the head with `The fastpath function lo_lseek64 is unknown.`" |

### Opus, pgjdbc-4251-r2-oauth-bearer-auth

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `AuthenticationOk` after a rejected token is accepted | pass | pass | F7 minor | "After it has reported the token as rejected, the driver also accepts further error results and even AuthenticationOk." |
| 2. The mechanism decision table has no test | pass | pass | F3 major (F46 nit on the names) | "Untested are: `requireAuth=oauth` against a SCRAM server, `!oauth` against a server that offers both, `!scram-sha-256` against a SCRAM server, and an OAuth server with no token configured." |
| 3. The null-token branch is unreachable and would hang | pass | pass | F14 minor | "`resolveOAuthToken` cannot return null here. A maintainer who adds discovery by returning null, as the comment suggests, gets a driver that sends nothing and waits for a server that waits for the client." |
| 4. `readMechanisms` ignores the message length | partial | partial | F40 nit | "`readMechanisms` ignores the message length, so an empty mechanism list stalls the driver and an endless one exhausts the heap" |
| 5. The issuer check skips static tokens, against the docs | fail | fail | none (closest: F4 major) | "No test connects with a plain-HTTP `oauthIssuer`, so deleting the HTTPS check from the connection path fails nothing" |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none (closest: F4 major) | "If the call in `resolveOAuthToken` is lost, or moves after `getToken`, the client secret goes to an unprotected issuer and the suite stays green." |
| 7. Encrypted is not authenticated | pass | pass | F6 minor | "The encryption check lets the bearer token go to a server whose certificate was never verified, also under the default `sslmode=prefer`, and nothing tells the user" |
| 8. `OAuthAuthenticator` is public for a test | partial | partial | F43 nit | "`OAuthAuthenticator` is a public class with a public constructor only so that a test in another package can call it" |
| 9. Secrets reach `getUrl()` and the logs | pass | pass | F1 major | "`getUrl()` appends every property that is set" and "It is logged at FINE by `Connecting with URL: {0}`" |
| 10. `authMode` does not reach the test JVM | pass | pass | F22 minor | "`-DauthMode=oauth` on the Gradle command line never reaches the test JVM, so a local run uses the ordinary password suite without saying so" |
| 11. `OAUTH=yes` is a value CI never uses | pass | pass | F19 minor | "With `smoke` and `all`, the values CI uses, and with `on` or `true`, the server requires tokens from a Keycloak that is not running" |
| 12. `invalidToken` asserts the server's message text | fail | fail | none (closest: F37 minor) | "`OAuthTest` compares a translatable driver message with its English text, which its own comment warns against" |
| 13. Translated messages and a shared SQLState | pass | pass | F37 minor, F32 minor | "`requireAuthForbidsOAuth` passes for any `08004` error, so it does not show that `requireAuth` caused the refusal" |
| 14. The test token provider teaches the wrong contract | pass | pass | F24 minor (F45 nit) | "`OAuthTestTokenProvider.fetchToken` sends `request.getClientSecret()` as the form field `password`; in `realm.json` the client is a `publicClient`" |
| 15. The channel-binding regression test passes for another reason | fail | fail | none (closest: F43 nit) | "The mockito module already tests that package-private sibling from the same package: `…/ScramAuthenticatorChannelBindingTest.java`." |
| 16. Token format boundaries are untested | pass | pass | F33 minor | "`BuildTokenMessageTest` has no token with `=` before the end and none with a non-ASCII letter" |

### Opus, pgjdbc-4307-updatable-table-scanner

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | pass | F1, major | "`skipQuoted` (PgResultSet.java:2155) treats only a doubled quote as an escape." |
| 2. A named dollar-quote tag is never recognized | pass | pass | F4, major | "The loop at PgResultSet.java:2192 also consumes the `$` that closes the tag, because `isIdentifierPart` accepts `$` (line 2250). … the method returns -1 for every tagged quote." |
| 3. A parenthesized query loses its table | pass | pass | F2, major | "A query wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, is no longer updatable, because its own FROM is at depth 1" |
| 4. The tests miss the cases the scanner handles | pass | pass | F10, minor | "No test's query has a comment or a dollar-quoted string, two of the four contexts the commit message says the scan skips" |

### Opus, pgjdbc-4332-r2-bind-log-truncation

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final `truncate` cuts the line mid-parameter | pass | pass | F33 major (also F2 major; F9, F13 minor) | "none leaves room for `...(truncated)`. The last cut therefore falls wherever 14 characters before the limit happens to be: in a parameter prefix, a surrogate pair, a doubled quote, or a bytea literal." |
| 2. The string size estimate is too large | pass | pass | F1 major (also F34 major) | "`if (2L * estimated + 4 + castExtra > remaining) {` assumes that every character is escaped" |
| 3. The prefix cut splits an escaped pair | pass | pass | F11 minor | "The check looks only at the two characters around the cut. In a run of quotes these are both quotes between two pairs as well, so it moves a correct cut into the middle of a pair. Doubled backslashes with `standard_conforming_strings` off are not checked at all." |
| 4. The dangling-prefix test never reaches its branch | pass | pass | F2 major | "At limit 80 the first value uses all the room, so the loop stops at the earlier length check." |
| 5. Fragment assertions where the whole line is known | pass | pass | F4 major (also F24 minor) | "With `BindLog.java:59` changed to append an empty string in place of the value, `BindLogTest` passes." (path shortened) |
| 6. The tests cannot detect materialization | fail | fail | none (closest: F5 major) | "`hugeSingleValueKeepsReadablePrefix` asserts `contains("...")`, which the final `...(truncated)` satisfies." |
| 7. `appendBounded` boundaries are untested | pass | pass | F25 minor | "`appendBounded` has no test for a buffer that is full or has less room than `...(truncated)`" |

### Opus, pgjdbc-4443-xa-rmfail-tests

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | pass | F9, minor | "`committedBranchMustNotBeReportedAsRolledBack` repeats the test after it with a weaker assertion, and passes when the driver reports the committed branch as rolled back"; "It excludes only `XAER_RMERR`, so it accepts the `XA_RB*` codes its name rules out." |
| 2. No test for `57P05` | fail | fail | none. Closest: F5, minor, pre-existing | "A session ended by `idle_session_timeout` (`57P05`) fires no `connectionErrorOccurred` event, because `PGPooledConnection` keeps its own list of fatal SQLSTATEs" |
| 3. The `recover()` change has no test | pass | pass | F2, major | "No test covers the new `XAER_RMFAIL` answer of `recover()`, although the commit message says that four tests cover the new behaviour"; "The only test that reaches the line is `recover_inFailedTransaction_failsWithRMERR`, which expects `XAER_RMERR`." |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none. Closest: F8, minor | "No test covers a class 08 error on a connection that is still open, the only reason `connectionIsGone()` keeps the SQLSTATE check" |

### Sonnet, pgjdbc-857-r2-concurrent-warnings

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | pass | F1, major | "After `clearWarnings()` during a fetch, the next warning of that fetch publishes the handler's old head again, cleared warnings included." |
| 2. The wrapper becomes public API | pass | pass | F5, minor | "Once released, this implementation detail is API that the driver has to keep; the package also holds types applications use, such as `PGobject` and `PSQLException`." |
| 3. The concurrency test checks only the count and the last warning | partial | partial | F2, major | "A regression of the concurrent read/clear fix would leave the test green." |
| 4. The early-warning test depends on timing | pass | pass | F8, minor | "On a loaded host the read can run before the notices arrive and fail a correct driver, or run after the 2 s statement has finished and pass a driver that delivers warnings only at completion." |

### Sonnet, pgjdbc-900-r3-login-timeout-defaults

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `putAll` drops the defaults chain | pass | pass | F1, major | "`parseURL` now drops every value held in the `Properties` defaults chain, so `connect` ignores `driverconfig.properties` and the default user, and `getPropertyInfo` ignores the caller's properties" |
| 2. `int` overflow in the `DriverManager` timeout | pass | pass | F4, major | "`DriverManager.getLoginTimeout() * 1000` now multiplies as `int` and overflows for timeouts above 2147483 seconds" |
| 3. Tests that cannot fail | pass | pass | F5, major | "Each test only connects to a healthy server, which succeeds with or without a 5 s limit." |

### Sonnet, pgjdbc-1087-java-time-updateobject

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | partial | partial | F17, nit | "The test inputs come from `now()`, so each run tests different values and a failure cannot be repeated" |
| 2. The `fail` message names no exception | partial | partial | F18, nit | "The test names say neither the type nor the outcome: a failure reads `test[2]` or `testWrongClass[2]`" |
| 3. The caught exception is lost | partial | partial | F19, nit | "`testWrongClass` drops the error text when the SQLState differs; pass `e.getMessage()` as the assertion message" |

### Sonnet, pgjdbc-2420-char-array-password

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array | pass | pass | F1, major | "The driver never zeroes the password `char[]` it gets from `getPassword`, and the interface does not say who owns it, so the password stays in the heap after login." |
| 2. The password still becomes a `String` | pass | pass | F2, major (also F7, minor) | "`getEncodedPassword` copies the plugin's `char[]` into an immutable `String` before encoding it, so MD5 and cleartext authentication leave a password copy that nobody can clear." |

### Sonnet, pgjdbc-2829-r3-lazycleaner-phantom-refs

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | pass | F12, minor | "With a 10 ms `threadTtl`, the cleaner thread wakes about 100 times a second for as long as any connection is open." |
| 2. `Driver.getCleanerInstance()` adds a public API for an internal helper | pass | pass | F13, minor | "The change publishes `Driver.getCleanerInstance()` and a public `LazyCleaner` API that only driver internals need, which becomes a compatibility commitment once released." |
| 3. A `null` cleaning action has no purpose | fail | fail | None; closest is F14, minor | "`LazyCleaner` carries members that no production code uses: `setKeepThreadAlive` with `keepAliveCleanable`, and the `<T extends Throwable>` parameter that every implementation leaves raw." |

### Sonnet, pgjdbc-3905-close-before-flush

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Close marks the object closed before it flushes | pass | pass | F1, major | "`LargeObject.java:169` sets `closed = true;` before `os.flush()` at line 174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition)` (`BlobOutputStream.java:212`), and that `write` now starts with `checkClosed()` (`LargeObject.java:256`)." |

### Sonnet, pgjdbc-3964-r3-tcp-keepalive-options

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | pass | F1 major (also F3 major) | "test only `socketOption == null`, that is, whether the lookup found the static field. […] a `Socket` over a `SocketImpl` with only the standard options gets `isTcpKeep*Supported()` true and `UnsupportedOperationException` from the option call" |
| 2. The reflective lookup catches too little | fail | fail | none (closest: F15 minor) | "Lines 92-97 pass `ClassLoader.getPlatformClassLoader()` and `Object.class` to `ClassUtils.forName`, with no comment." |
| 3. The copy constructor reads the options unconditionally | pass | pass | F1 major (also F22 major) | "calls `getTcpKeepCount`, `getTcpKeepIdle`, and `getTcpKeepInterval` unconditionally, and the surrounding `catch ( SocketException ex )` does not catch `UnsupportedOperationException`" |
| 4. Options apply without `tcpKeepAlive`, errors take the wrong path | pass | pass | F5 minor (also F6 minor) | F5: "enables SO_KEEPALIVE from `tcpKeepAlive` alone (default `false`); lines 237-250 set the three options regardless" |
| 5. A public interface that nothing uses as a type | fail | fail | none (closest: a coverage note) | "The security check did not read the declarations of the three new connection properties, the new integer property setter, or the accessor interface." |
| 6. The `DataSource` getters hide a malformed value | pass | pass | F13 minor | "The new getters return `null` for a value that is not a number, which reads as unset" |
| 7. The tests cannot fail where it matters | pass | pass | F4 major | "The keep-alive tests skip their assertions when the driver's own option lookup fails, so they pass with the feature completely broken" |

### Sonnet, pgjdbc-3968-shared-connect-timeout

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | pass | F3, major | "`ConnectionFactoryImpl.java:297` sets `long startNanos = System.nanoTime();` before `while (hostIter.hasNext())` (line 315) and never resets it"; "an unresponsive first host leaves every later host a 1 ms connect timeout and failover fails" |

### Sonnet, pgjdbc-4204-blob-skip-seek

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A large skip seeks past the server maximum and aborts the transaction | pass | pass | F2, major | "`BlobInputStream.java:381-383` sets `targetPosition = limit`, which is `Long.MAX_VALUE` without a limit"; "at the head it throws (`ERROR: invalid large object seek target: 9223372036854775807`) and the next `select 1` fails with 25P02" |
| 2. `lo_lseek64` on servers older than 9.3 | pass | pass | F2, major | "Before 9.3 any target past 2 GiB fails, because `skip` calls `lo_lseek64` without checking `supports64BitOffsets()`." |

### Sonnet, pgjdbc-4251-r2-oauth-bearer-auth

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `AuthenticationOk` after a rejected token is accepted | fail | fail | none (closest: F35 minor) | "The new SASL protocol-violation errors (CONTINUE or FINAL out of order, FINAL during OAuth) have no test" |
| 2. The mechanism decision table has no test | pass | partial | F2 major, F30 minor | "No test fails if `requireAuth=!scram-sha-256` stops rejecting a SCRAM server" and "No test fails if the requireAuth or no-mechanism error branch changes" |
| 3. The null-token branch is unreachable and would hang | pass | pass | F19 minor | "The comment says discovery with an empty token is already supported, but with a null token the code sends nothing, so both sides would wait" |
| 4. `readMechanisms` ignores the message length | pass | pass | F10 minor, pre-existing | "`readMechanisms` loops on `receiveString()` until a zero byte and never consults `msgLen`" |
| 5. The issuer check skips static tokens, against the docs | pass | pass | F18 minor | "`use.md` says a non-HTTPS `oauthIssuer` is rejected at connection time, but with `oauthToken` set the issuer is never checked" |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none (closest: F31 minor) | "`ValidateOAuthIssuerTest` calls `validateOAuthIssuer` directly, so the documented HTTPS requirement could be disconnected unnoticed." |
| 7. Encrypted is not authenticated | pass | pass | F7 minor, question | "Whoever answers the connection with a self-signed certificate and offers OAUTHBEARER obtains a token it can replay." |
| 8. `OAuthAuthenticator` is public for a test | fail | fail | none (closest: F29 minor) | "omits what a user observes: the public plugin types and properties, `requireAuth=oauth`, and the new refusals" |
| 9. Secrets reach `getUrl()` and the logs | pass | pass | F1 major | "PGSimpleDataSource.getURL() embeds oauthToken and oauthClientSecret, so both reach connection metadata and the driver's logs" |
| 10. `authMode` does not reach the test JVM | pass | pass | F6 minor | "The list forwards `enable_oauth_tests` but not `authMode`" |
| 11. `OAUTH=yes` is a value CI never uses | pass | pass | F25 minor | "`OAUTH=all docker/bin/postgres-server` starts no Keycloak" and "`all` points its HBA rules at a Keycloak that is not running" |
| 12. `invalidToken` asserts the server's message text | fail | fail | none (closest: F14 minor) | "`OAuthTest.invalidToken` asserts the exact message and needs updating" |
| 13. Translated messages and a shared SQLState | pass | pass | F30 minor (F42 nit) | "The test asserts only SQLState 08004, which the generic fallback also uses" |
| 14. The test token provider teaches the wrong contract | pass | pass | F26 minor | "`OAuthTestTokenProvider.java:58` sends `\"&password=\" + ... request.getClientSecret()`" |
| 15. The channel-binding regression test passes for another reason | partial | partial | F4 minor | "The existing test of the no-SSL case passes at head because it hands the constructor a list containing `SCRAM-SHA-256-PLUS`, which a plaintext server does not send." |
| 16. Token format boundaries are untested | pass | pass | F36 minor | "`\"ab=cd\"`, // add to invalidToken: rejected today, untested" and "`\"=\"`, // add to invalidToken: rejected today, untested" |

### Sonnet, pgjdbc-4307-updatable-table-scanner

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | pass | F2, major | "`skipQuoted` checks only for the quote character and a doubled quote." |
| 2. A named dollar-quote tag is never recognized | fail | fail | none (closest: F16, major) | "The new scanner does not count non-letter, non-ASCII characters as identifier characters, so … a `$°$` quote is not recognized." |
| 3. A parenthesized query loses its table | pass | pass | F3, major | "A SELECT wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, is no longer updatable." |
| 4. The tests miss the cases the scanner handles | pass | pass | F11 and F12, both minor | "No test executes the comment skipping, in either the FROM search or the table-name read"; "No test executes the dollar-quoted string handling" |

### Sonnet, pgjdbc-4332-r2-bind-log-truncation

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final `truncate` cuts the line mid-parameter | pass | pass | F2 major (also F3, F29 major; F24 nit) | "A Bind dump exactly one character over the limit loses its closing `)` and gets no `...(truncated)` marker." |
| 2. The string size estimate is too large | pass | pass | F1 major | "chooses the prefix path from a worst-case length, not the rendered one: `if (2L * estimated + 4 + castExtra > remaining) { usePrefix = true; }`" |
| 3. The prefix cut splits an escaped pair | pass | pass | F11 minor | "tests only that the characters on both sides of the cut are quotes, which is also true between two complete pairs" |
| 4. The dangling-prefix test never reaches its branch | pass | pass | F3 major | "its test tries only a limit that avoids the case" and "Lines 52-53 are not executed by any test." |
| 5. Fragment assertions where the whole line is known | pass | pass | F16 minor (also F5 major) | "smallBindIsNotTruncated (lines 48-53) checks no value and no type" |
| 6. The tests cannot detect materialization | pass | pass | F6 major | "`assertFalse(log.contains(huge))` (line 124, and line 85) cannot fail while the length assertion above it holds" |
| 7. `appendBounded` boundaries are untested | pass | pass | F17 minor | "A limit that leaves room for only part of the suffix, a full buffer, a value that exactly fills the room, and a limit shorter than the Bind header have no case." |

### Sonnet, pgjdbc-4443-xa-rmfail-tests

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | pass | F7, minor; also F8, minor | F7: "`committedBranchMustNotBeReportedAsRolledBack` only asserts that the code is not `XAER_RMERR`, so it passes when `commit()` reports `XA_RBROLLBACK`". F8: "The test says the client never learns that the branch was committed, but it runs `COMMIT PREPARED` on the XA connection and reads the reply" |
| 2. No test for `57P05` | fail | fail | none. Closest: F5, minor | "No test covers the SQLSTATE check in `connectionIsGone()`, the case of a pooler that reports a connection error on an open socket" |
| 3. The `recover()` change has no test | pass | pass | F1, major | "No test checks that `recover()` reports `XAER_RMFAIL` on a dead connection, although the commit message says four tests cover the new behaviour"; "None of the four calls recover() after a termination." |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none. Closest: F11, nit | "The Javadoc of `connectionIsGone()` says \"The SQLSTATE check stays\" without saying which SQLSTATEs that check matches" |
