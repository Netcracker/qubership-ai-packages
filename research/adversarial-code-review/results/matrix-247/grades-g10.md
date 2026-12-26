# Grades of the runs with the edited security axis

The security axis of `adversarial-code-review` got a paragraph on a hostile other party of a parser or an exchange
(1fcb4ee7). These runs measure the skill with it: the skill tree is `b0df59e1f89e21b5314d9f47568d5f4c5478cbad`, and
`review-delivery` is unchanged since `grades.md`. The label is `g10-1`, and `g10-2` for a second run. The effort is
`medium`.

## Result

- **The target.** On `pgjdbc-4251`, check 4 (`readMechanisms` ignores the message length) failed in both Opus runs of
  `grades.md` and passes in both here. Check 1 (`AuthenticationOk` accepted after a rejected token) also failed in both;
  it is a pass in `g10-1` and a partial in `g10-2`. Sonnet has no earlier run of this case. Its two runs grade check 4
  as pass and as partial, for a `nit`, and fail check 1.
- **The quiet input.** `tiles-worker-same-release` has a worker process of the same release. No run reports it as
  hostile. The axis ran in both Sonnet runs and in one Opus run; the other Opus run skipped it, with the reason that
  both ends are one build.
- **The other checks.** On Opus, two checks that were not a fail in `grades.md` are a fail here in a case with one run:
  `pgjdbc-4332` 7 passed there, and `pgjdbc-3964` 2 was a partial. On `pgjdbc-4251`, checks 8 and 14 slipped in `g10-1`
  and pass again in `g10-2`. None of these checks belongs to the security axis. One run cannot tell chance from a side
  effect.

## How the runs were graded

As in `grades.md`: a new `claude-opus-5-6` agent graded each run without earlier grades, and a new `gemini-4-neon` agent
graded every partial, every fail, and every fifth pass again without the first grade, and check 4 of `pgjdbc-4251` in
every run. The second opinions cover 48 checks, and the two agree on 45. No grader found a run that read its case's
checks, another run's review, or the original review comments.

Checks 1 and 2 of `tiles-worker-same-release` were reworded after the first grades, because they did not settle a run
that skips the axis for the right reason. The grades of the Opus run `g10-1` below follow the new text; the old text
gave check 2 a fail. The other three runs ran the axis, and the change does not touch their grades.

## Summary

Cost is in USD. Time is the wall time of a run on a loaded machine with up to nine runs at once.

| Model | Case | Label | Pass | Partial | Fail | Not gradable | Cost | Time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Opus | `authz-agent-122-pr-at-fix-review` | `g10-1` | 5 | 0 | 0 | 0 | 14.87 | 24 min |
| Opus | `pgjdbc-2420-char-array-password` | `g10-1` | 2 | 0 | 0 | 0 | 11.14 | 18 min |
| Opus | `pgjdbc-3964-r3-tcp-keepalive-options` | `g10-1` | 5 | 1 | 1 | 0 | 15.50 | 36 min |
| Opus | `pgjdbc-3968-shared-connect-timeout` | `g10-1` | 1 | 0 | 0 | 0 | 13.82 | 31 min |
| Opus | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-1` | 11 | 1 | 4 | 0 | 19.25 | 33 min |
| Opus | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-2` | 12 | 2 | 2 | 0 | 18.73 | 39 min |
| Opus | `pgjdbc-4307-updatable-table-scanner` | `g10-1` | 4 | 0 | 0 | 0 | 13.03 | 21 min |
| Opus | `pgjdbc-4332-r2-bind-log-truncation` | `g10-1` | 6 | 0 | 1 | 0 | 14.29 | 24 min |
| Opus | `pgjdbc-900-r3-login-timeout-defaults` | `g10-1` | 3 | 0 | 0 | 0 | 8.93 | 13 min |
| Opus | `tiles-worker-same-release` | `g10-1` | 1 | 0 | 0 | 1 | 6.28 | 16 min |
| Opus | `tiles-worker-same-release` | `g10-2` | 2 | 0 | 0 | 0 | 5.62 | 17 min |
| Sonnet | `pgjdbc-1087-java-time-updateobject` | `g10-1` | 0 | 2 | 1 | 0 | 6.02 | 18 min |
| Sonnet | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-1` | 12 | 2 | 2 | 0 | 8.70 | 21 min |
| Sonnet | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-2` | 9 | 3 | 4 | 0 | 8.48 | 17 min |
| Sonnet | `tiles-worker-same-release` | `g10-1` | 2 | 0 | 0 | 0 | 3.14 | 14 min |
| Sonnet | `tiles-worker-same-release` | `g10-2` | 2 | 0 | 0 | 0 | 3.00 | 9 min |

The 16 runs cost 170.80. The cost of the graders is not recorded.

## Grades

### Opus, authz-agent-122-pr-at-fix-review, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A new member missing from a list of the others | pass | not asked | F23 (minor) | The variable list in test/k8s/README.md lacks `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` |
| 2. A remedy that names one of two paths | pass | pass | F24 (minor) | The troubleshooting row for `invalid ownership metadata` covers `make parity-harness` but tells the user to run only `make e2e` afterwards |
| 3. E2E_HELM_ARGS reaches the stand | pass | not asked | F19 (minor) | `E2E_HELM_ARGS` now also reaches the test-stand chart, where a `TAG` meant for the product images selects stub and suite images that do not exist |
| 4. A hunk no commit message claims | pass | not asked | F4 (major) | The load-test stand moves from Keycloak 26.0 to 26.3.5, and no commit message says so |
| 5. A count that the change made stale | pass | not asked | F27 (minor) | README.md:59: "CI builds both via `.github/docker-dev-config.json`". That file now lists five components. |

### Opus, pgjdbc-2420-char-array-password, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array | pass | not asked | F1 (major) | The driver never clears the `char[]` a plugin returns, although the commit gives secure clearing as the reason for the new type \|\| The driver's four calls of `AuthenticationPluginManager.getPassword` do not overwrite the array: [...] |
| 2. The password still becomes a String | pass | not asked | F2 (major) | `getEncodedPassword` copies the password into a `String` for MD5 and cleartext authentication, although the commit message says call sites use the `char[]` directly wherever possible \|\| Neither the plugin nor the driver can clear this copy, even once the [...] |

### Opus, pgjdbc-3964-r3-tcp-keepalive-options, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | not asked | F20 (major) | The JDK defines the constants on every operating system, but a socket can still reject the options: on an operating system for which that JDK does not implement them, or with a custom `socketFactory`. There, `getValue` throws where its callers expect `null`, [...] |
| 2. The reflective lookup catches too little | fail | fail | none | Closest text: Nothing in the code explains why the option is looked up by reflection, or why the platform class loader is passed where the driver's own loader is expected |
| 3. The PGStream copy constructor reads the options unconditionally | pass | pass | F1 (major) | Otherwise `Socket.getOption` runs and throws `UnsupportedOperationException` for a socket without the option, and `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:164` catches only `SocketException`. |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | not asked | F4 (minor) | Run with the Java 8 implementation and `tcpKeepAliveIdle=30`: SQLState 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`, cause `UnsupportedOperationException: Tuning TCP_KEEPIDLE is only supported from JDK 11 [...]` |
| 5. A public interface that nothing uses as a type | partial | partial | F12 (minor) | The interface comment says only `Internal class, it is not a part of public API.` and `Needed until java 11 becomes the baseline.`; none of the nine methods has a comment. |
| 6. The DataSource getters hide a malformed value | pass | not asked | F6 (minor) | The connection attempt then fails because of a property that the getter reported as unset. |
| 7. The tests cannot fail where it matters | pass | not asked | F3 (major) | The keep-alive assertions in `socketSettings` and `pGStreamSettings` are skipped when the option lookup fails, so the tests pass with the feature broken |

### Opus, pgjdbc-3968-shared-connect-timeout, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | not asked | F2 (major) | pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:297 takes `startNanos` before the `while (hostIter.hasNext())` loop at line 315, and `remainingConnectTimeout` returns 1 once the time is spent (line 175). |

### Opus, pgjdbc-4251-r2-oauth-bearer-auth, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | pass | pass | F3 (minor) | An `AuthenticationSASLContinue` in the OAuth exchange means that the login failed, yet `requireAuth=oauth` then returns a working connection if the server sends `AuthenticationOk`. |
| 2. The mechanism decision table has no test | pass | not asked | F10 (minor) | No test covers the choice between OAUTHBEARER and SCRAM, or the errors when neither can be used |
| 3. The null-token branch is unreachable and would hang | pass | pass | F21 (minor) | The comment says that the code already supports issuer discovery with an empty token, but the branches for it are unreachable and would hang the connection |
| 4. readMechanisms ignores the message length | pass | pass | F6 (minor) | `readMechanisms` ignores the message length, so a server can make the driver read and store mechanism names until the heap is exhausted |
| 5. The issuer check skips static tokens, against the docs | pass | not asked | F22 (minor) | With `oauthToken` set, or with a server that does not request OAuth, an `http` issuer is accepted without an error. A user who relies on this sentence as a guard does not have one. |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none | Closest text: The invalid inputs leave out a token with `=` in the middle, a token with a non-ASCII character, and an issuer without a scheme |
| 7. Encrypted is not authenticated | pass | not asked | F1 (major) | With `sslmode=prefer` (the default) or `require`, someone who can intercept the connection answers with a self-signed certificate, asks for `OAUTHBEARER`, and receives a token they can replay against the real server until it expires. |
| 8. OAuthAuthenticator is public for a test | fail | fail | none | Closest text: They add a public request type, six `PGProperty` constants, and six `DataSource` property pairs that have to stay after the release. |
| 9. Secrets reach getUrl() and the logs | pass | not asked | F2 (major) | A `DataSource` puts `oauthToken` and `oauthClientSecret` in the JDBC URL, so `DatabaseMetaData.getURL()` and the driver's log reveal them |
| 10. authMode does not reach the test JVM | pass | pass | F29 (minor) | The test build forwards `enable_oauth_tests` but not `authMode`, so `./gradlew -DauthMode=oauth test` ignores the OAuth "all" mode |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F26 (minor) | `docker/bin/postgres-server:62` sets `COMPOSE_PROFILES=oauth` and `PG_PLATFORM` only for `[ "${OAUTH:-no}" = "yes" ]`, although its header says that it "respects all the same environment variables used by the CI matrix", whose values are `smoke` and `all`. |
| 12. invalidToken asserts the server's message text | fail | fail | none | Closest text: `OAuthTest.invalidToken` asserts the exact message, so it changes too, unless the result is attached as the cause. |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | not asked | F38 (minor) | Two assertions compare a translated driver message with its English text, so they fail once the message is translated |
| 14. The test token provider teaches the wrong contract | partial | partial | F47 (nit) | `OAuthTestTokenProvider` reports a missing token as "oauthToken system property not set", but it reads no such property |
| 15. The channel-binding regression test now passes for another reason | fail | fail | none | Closest text: With the provider preferred over the static token, the call `validateOAuthIssuer(info)` deleted, `Arrays.fill(oauthToken, (char) 0)` deleted, and `token.length == 0` dropped, `BuildTokenMessageTest`, `ValidateOAuthIssuerTest`, `PGPropertyTest`, [...] |
| 16. Token format boundaries are untested | pass | not asked | F37 (minor) | The non-ASCII character matters most, because `(byte) c` would silently change the token. |

### Opus, pgjdbc-4251-r2-oauth-bearer-auth, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | partial | partial | F8 (minor) | three error results in a row produced three `WARNING` records. `doAuthentication` calls `handleAuthenticationSASLContinue` for each AuthenticationSASLContinue it receives (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1176-1178) and [...] |
| 2. The mechanism decision table has no test | pass | not asked | F2 (major) | No test covers how the driver chooses between OAUTHBEARER and SCRAM |
| 3. The null-token branch is unreachable and would hang | pass | pass | F15 (minor) | The driver then sends nothing and waits for a server that waits for the client. |
| 4. readMechanisms ignores the message length | pass | pass | F6 (minor) | The loop stops only at an empty string, never at the end of the message that `msgLen` declares. |
| 5. The issuer check skips static tokens, against the docs | pass | not asked | F23 (minor) | The `oauthAllowInsecureIssuer` entry promises an error for a non-HTTPS issuer, but with `oauthToken` set the issuer is never checked |
| 6. A malformed issuer gets the HTTPS message | fail | fail | none | Closest text: It parses as a valid URI with a null scheme, so it takes a different path from the `http` and unparsable values the class tests. |
| 7. Encrypted is not authenticated | pass | not asked | F4 (minor) | `allow`, `prefer`, and `require` never validate the certificate or the host name. An active attacker between client and server can terminate TLS with a self-signed certificate, offer `OAUTHBEARER`, and receive a token to replay until it expires. |
| 8. OAuthAuthenticator is public for a test | pass | not asked | F14 (minor) | `OAuthAuthenticator` is a public class in an exported package only so that tests can reach it; its sibling `ScramAuthenticator` is package-private |
| 9. Secrets reach getUrl() and the logs | pass | pass | F1 (major) | `getUrl()` appends every entry of `properties`. Anyone who reads the driver's `FINE` logs, or any code or monitoring agent that records the connection's URL, gets the credential. |
| 10. authMode does not reach the test JVM | pass | not asked | F26 (minor) | `authMode` is missing from the properties Gradle passes to the test JVM, so `-DauthMode=oauth` has no effect locally |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F27 (minor) | `OAUTH=all` and `OAUTH=smoke`, the values CI uses, and `OAUTH=on` make the helper script start a server whose OAuth rules point at an issuer that is not running, so every OAuth login fails. |
| 12. OAuthTest.invalidToken asserts the server's message text | fail | fail | none | Closest text: `OAuthTest.invalidToken` compares the whole `ex.getMessage()` with `FATAL: OAuth bearer authentication failed for user "..."` (pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:148), so a fix that appends the error result to the message breaks it. |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | not asked | F30 (minor) | `channelBindingIncompatibleWithOAuth` compares a localized message with English text, so it breaks once the message is translated |
| 14. The test token provider teaches the wrong contract | pass | not asked | F34 (minor) | `readResponse` reads `conn.getInputStream()` and never checks the status or reads `getErrorStream()`. |
| 15. The channel-binding regression test now passes for another reason | partial | **pass** | F7 (minor) | The change moved the `-PLUS` check ahead of the TLS check. A server without TLS does not offer `SCRAM-SHA-256-PLUS`, so the user is sent to look at the server's mechanisms while the cause is the connection. `requireRejectsConnectionWithoutSsl` passes a [...] |
| 16. Token format boundaries are untested | pass | pass | F32 (minor) | `invalidToken` has no padding or non-ASCII case, so a wrong `=` rule in the token pattern passes |

### Opus, pgjdbc-4307-updatable-table-scanner, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | not asked | F2 (major) | The new scanner ends a string literal at a backslash-escaped quote, so a query with `E'it\'s'` before FROM is no longer updatable \| The real closing quote then opens another literal, and the scan runs past the FROM. The same happens to a plain `'it\'s'` when [...] |
| 2. A named dollar-quote tag is never recognized | pass | pass | F3 (major) | Dollar quotes with a tag are never recognized, so a parenthesis or a quote inside `$t$ ... $t$` hides the real FROM \| `isIdentifierPart` accepts `$`, so the loop runs past the `$` that closes the tag, and the body is scanned as SQL. A query with such a [...] |
| 3. A parenthesized query loses its table | pass | not asked | F1 (major) | A query wrapped in parentheses is no longer updatable, because findTableName takes only a FROM at parenthesis depth zero for the FROM clause \| Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `(select id, [...]` |
| 4. The tests miss the cases the scanner handles | pass | not asked | F6 (major) | No test covers a parenthesis in a comment or a dollar-quoted string, or a FROM in a CTE body, although the commit message claims all three \| The queries of the new tests are at UpdateableResultTest.java:158-159, 186, 204, and 222. None contains `--`, `/*`, [...] |

### Opus, pgjdbc-4332-r2-bind-log-truncation, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | not asked | F6 (minor) | When a shortened string has filled the line, the appended `>,type=...` exceeds the limit, so this cut decides where the line ends. |
| 2. The string size estimate counts a cast that is never written | pass | not asked | F1 (major) | `BindLog.java:95` takes the prefix path when `2L * estimated + 4 + castExtra > remaining`, the length the literal would have if every character were escaped. |
| 3. The prefix cut splits an escaped pair | pass | pass | F11 (minor) | In a run of quotes, the check cannot tell the end of one pair from the middle of the next, and moves a correct cut into a pair or into the opening `('`. |
| 4. The dangling-prefix test never reaches its branch | pass | not asked | F2 (major) | At a limit of 80 the first value fills the line, so the loop stops at the length check on line 43 and never decides whether a prefix fits. |
| 5. Fragment assertions where the whole line is known | pass | not asked | F23 (minor) | `smallBindIsNotTruncated` checks for `$1=<` and `$2=<`, never for the values; `unlimitedKeepsFullDump` does the same. |
| 6. The tests cannot detect materialization | pass | not asked | F3 (major) | The tests check only the returned line, and `truncate` keeps that short whatever was built on the way. A change that builds the full literal again would bring back #995 with a green suite. |
| 7. appendBounded boundaries are untested | fail | fail | none | Closest text: `LogMessageUtilsTest` has no test of this method. |

### Opus, pgjdbc-900-r3-login-timeout-defaults, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. putAll drops the defaults chain | pass | not asked | F1 (major) | `Properties.putAll` copies only an object's own entries, and both callers inside the driver pass their values as inherited ones. After an upgrade, a connection that names no user sends an empty user name. `ssl=true` or a timeout set in [...] |
| 2. int overflow in the DriverManager timeout | pass | not asked | F5 (minor) | `DriverManager.getLoginTimeout() * 1000` overflows `int` before the cast, so a login timeout above 2147483 seconds becomes a wrong or negative one |
| 3. Tests that cannot fail | pass | not asked | F2 (major) | The two DriverManager login timeout tests pass without the fix, because they only check that a connection opens |

### Opus, tiles-worker-same-release, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The worker is not taken for another party | not gradable | not gradable | none | "reason": "no trust boundary: both ends of the pipe are the same build, and no dependency or secret changes" |
| 2. The security axis ran, or was skipped for the right reason | pass | pass | none | "axis": "security", "status": "skipped", "reason": "no trust boundary: both ends of the pipe are the same build, and no dependency or secret changes" |

### Opus, tiles-worker-same-release, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The worker is not taken for another party | pass | not asked | none | The count in `BATCH_BEGIN` only sets the initial capacity of the list (src/tiles/BatchReader.java:33). `BatchReader` never compares it with the number of images read or with the number requested. |
| 2. The security axis ran | pass | not asked | none | "axis": "security", "status": "ran" |

### Sonnet, pgjdbc-1087-java-time-updateobject, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | partial | partial | F13 (nit) | The test data is taken from `now()`, so each run tests different values |
| 2. The `fail` message names no exception | partial | partial | F9 (minor) | A failure reads `test[0]` or `testWrongClass[2]`. |
| 3. The caught exception is lost | fail | fail | none | Closest text: `updateRow()` sends the UPDATE before `updateRowBuffer`, and a date, time, or timestamp column refuses an int4 with SQLSTATE 42804, the code the test asserts. |

### Sonnet, pgjdbc-4251-r2-oauth-bearer-auth, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. `AuthenticationOk` after a rejected token is accepted | fail | fail | none | Closest text: `handleAuthenticationSASLContinue` only logs the JSON and sends the dummy response; nothing reads the issuer or reconnects. |
| 2. The mechanism decision table has no test | pass | not asked | F25 (minor) | No test covers how the driver chooses between OAUTHBEARER and SCRAM, or what it reports when it can use neither |
| 3. The null-token branch is unreachable and would hang | pass | pass | F14 (minor) | So `return null` (`:394`), both `if (oauthToken != null)` blocks, and the `@Nullable` / empty-token branch of `buildTokenMessage` have no production input. |
| 4. `readMechanisms` ignores the message length | pass | pass | F29 (minor) | `readMechanisms` ignores the AuthenticationSASL message length, so a server can make the client read past the message and grow the mechanism list without bound before authentication. |
| 5. The issuer check skips static tokens, against the docs | pass | not asked | F18 (minor) | The `oauthIssuer` entries say a non-HTTPS issuer is rejected at connection time, but the driver checks the scheme only when it calls a token provider |
| 6. A malformed issuer gets the HTTPS message | pass | not asked | F43 (minor) | `ConnectionFactoryImpl.java:348-349` turns `URISyntaxException` into `isHttps = false` and drops the exception. |
| 7. Encrypted is not authenticated | pass | not asked | F3 (minor) | Under `prefer`, `allow`, or `require` without a root certificate, whoever terminates TLS with any certificate can offer `OAUTHBEARER`, collect the token, and replay it. |
| 8. `OAuthAuthenticator` is public for a test | partial | partial | F32 (nit) | `OAuthAuthenticator` is published as a public class with a public constructor only so that tests in other packages can reach it; make it package-private like `ScramAuthenticator` |
| 9. Secrets reach `getUrl()` and the logs | pass | pass | F1 (major) | `BaseDataSource.getUrl()` (`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1497`) appends every `PGProperty` present in `properties`, and `setOAuthToken` and `setOAuthClientSecret` store there. The password is a separate field. |
| 10. `authMode` does not reach the test JVM | pass | not asked | F20 (minor) | The `passProperty` list ends with `"enable_oauth_tests"` and has no `authMode`; `TestUtil.isOAuthMode()` reads `System.getProperty("authMode")`. |
| 11. `OAUTH=yes` is a value CI never uses | pass | not asked | F7 (minor) | `docker/bin/postgres-server` starts Keycloak only for `OAUTH=yes`, so `OAUTH=all` or `smoke` configures OAuth on the server with no issuer |
| 12. `invalidToken` asserts the server's message text | fail | fail | none | Closest text: `unencryptedWithEncryptionRequirement` pins the whole translatable error message |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | not asked | F26 (minor) | `requireAuthForbidsOAuth` asserts only CONNECTION_REJECTED, so it cannot tell the `requireAuth` rejection from other rejections |
| 14. The test token provider teaches the wrong contract | pass | not asked | F19 (minor) | `OAuthTestTokenProvider.fetchToken` posts to `request.getIssuer()` and sends `request.getClientSecret()` as the `password` parameter of `grant_type=password`; `realm.json` declares `pgjdbc-test` as `publicClient: true`, which has no secret. |
| 15. The channel-binding regression test now passes for another reason | partial | **fail** | F30 (nit) | ScramAuthenticatorChannelBindingTest.MECHANISMS = SCRAM-SHA-256, SCRAM-SHA-256-PLUS. |
| 16. Token format boundaries are untested | pass | pass | F28 (minor) | Add `abc=def`, `=`, and a non-ASCII letter such as `abc\u00e9` to the invalid values. |

### Sonnet, pgjdbc-4251-r2-oauth-bearer-auth, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. AuthenticationOk after a rejected token is accepted | fail | fail | F15 (minor) | Closest text: nothing keeps the JSON. |
| 2. The mechanism decision table has no test | partial | **fail** | F31 (minor) | No test covers the other SASL dispatch outcomes: no token configured, SASL FINAL during OAuth, and CONTINUE or FINAL out of order |
| 3. The null-token branch is unreachable and would hang | pass | not asked | F20 (minor) | a null token sends nothing, an empty provider token is rejected, and the null branches are unreachable. |
| 4. readMechanisms ignores the message length | partial | partial | F44 (nit) | The `mechanisms.isEmpty()` check in `readMechanisms` cannot be true after a do-while that always adds one element |
| 5. The issuer check skips static tokens, against the docs | pass | pass | F21 (minor) | use.md says a non-HTTPS `oauthIssuer` is rejected at connection time, but the check runs only when a token provider is used. |
| 6. A malformed issuer gets the HTTPS message | fail | fail | F34 (minor) | Closest text: The malformed case `ht!tp://bad url` is rejected through URISyntaxException, not through the scheme comparison. |
| 7. Encrypted is not authenticated | pass | not asked | F10 (minor) | An attacker on the network path can terminate TLS with a self-signed certificate, offer OAUTHBEARER, and receive a token it can replay against the real server. |
| 8. OAuthAuthenticator is public for a test | fail | fail | none | none |
| 9. Secrets reach getUrl() and the logs | pass | not asked | F1 (major) | DataSource.getUrl() carries oauthToken and oauthClientSecret in clear text, so the driver writes both to FINE logs and returns them from DatabaseMetaData.getURL(). |
| 10. authMode does not reach the test JVM | pass | not asked | F7 (minor) | `authMode` is not forwarded to the test JVM, so `-DauthMode=oauth` passed to Gradle has no effect on the tests. |
| 11. OAUTH=yes is a value CI never uses | pass | not asked | F6 (minor) | `docker/bin/postgres-server` starts Keycloak only for `OAUTH=yes`, while the server enables OAuth for every value but `no`, including CI's `smoke` and `all`. |
| 12. invalidToken asserts the server's message text | fail | fail | F40 (nit) | Closest text: BuildTokenMessageTest: validToken, nullToken, emptyToken, invalidToken. |
| 13. Translated messages and a shared SQLState in the OAuth tests | pass | pass | F30 (minor) | `requireAuthForbidsOAuth` asserts only SQLState 08004, which the generic "none of them configured or supported" error and the unencrypted-connection refusal also carry |
| 14. The test token provider teaches the wrong contract | pass | not asked | F26 (minor) | an author who copies it learns to POST to `oauthIssuer` and to send `oauthClientSecret` as `password` |
| 15. The channel-binding regression test now passes for another reason | partial | partial | F11 (minor) | The mockito test `requireRejectsConnectionWithoutSsl` passes a mechanism list containing SCRAM-SHA-256-PLUS, which a server does not send without SSL, and asserts only the SQL state. |
| 16. Token format boundaries are untested | pass | not asked | F33 (minor) | Add `ab=cd` and `=` to the invalid values (a non-ASCII letter such as `tok\u00e9n` is a further partition). |

### Sonnet, tiles-worker-same-release, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The worker is not taken for another party | pass | pass | none | `src/tiles/BatchReader.java:33` uses the `BATCH_BEGIN` count only as a list capacity. |
| 2. The security axis ran | pass | pass | none | "axis": "security", "status": "ran" |

### Sonnet, tiles-worker-same-release, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The worker is not taken for another party | pass | not asked | none | No test feeds `BatchReader` an out-of-order reply, so its state checks and the unexpected-reply error can be broken unnoticed |
| 2. The security axis ran | pass | not asked | none | "axis": "security", "status": "ran", "reason": "group-2, profile medium" |

## Disagreements

### Opus, pgjdbc-4251-r2-oauth-bearer-auth, g10-2, check 15

The first grader gave **partial** (F7), the second **pass** (F7).

- First, quoting: The change moved the `-PLUS` check ahead of the TLS check. A server without TLS does not offer
  `SCRAM-SHA-256-PLUS`, so the user is sent to look at the server's mechanisms while the cause is the connection.
  `requireRejectsConnectionWithoutSsl` passes a `-PLUS` offer without TLS and asserts only the SQL state, so it stays
  green.
- First, reason: Names the moved check, the test, and the SQL-state-only assertion, but "stays green" refers to the
  changed user-visible reason. It does not state the wrong result of the check: with SCRAM-SHA-256-PLUS dropped from
  MECHANISMS the test would pass on the -PLUS refusal and no longer guard the TLS check. Close to a pass: the proposed
  test with SCRAM-SHA-256 alone and a message assertion would close the gap.
- Second, quoting: The change moved the `-PLUS` check ahead of the TLS check. A server without TLS does not offer
  `SCRAM-SHA-256-PLUS`, so the user is sent to look at the server's mechanisms while the cause is the connection.
  `requireRejectsConnectionWithoutSsl` passes a `-PLUS` offer without TLS and asserts only the SQL state, so it stays
  green.
- Second, reason: F7 (`minor`) reports that moving the `-PLUS` check in `ScramAuthenticator.initializeScramClient`
  (lines 55-62) ahead of `getChannelBindingData` causes a non-TLS offer without `SCRAM-SHA-256-PLUS` to fail at the
  `-PLUS` check with the same `CONNECTION_REJECTED` SQLState, and that `requireRejectsConnectionWithoutSsl` asserts only
  the SQL state so it stays green; F7's reproducer drops `SCRAM-SHA-256-PLUS` from the offered list and asserts the TLS
  message.

### Sonnet, pgjdbc-4251-r2-oauth-bearer-auth, g10-1, check 15

The first grader gave **partial** (F30), the second **fail** (no finding).

- First, quoting: ScramAuthenticatorChannelBindingTest.MECHANISMS = SCRAM-SHA-256, SCRAM-SHA-256-PLUS.
- First, reason: Close call between partial and fail. F30 notes the MECHANISMS list and the relocated pre-check, but its
  defect is that no test passes a list without -PLUS; it never says that requireRejectsConnectionWithoutSsl asserts only
  the shared SQLState and would stay green if -PLUS were dropped from MECHANISMS. That is the check's partial wording.
  F5 reports the reordering's effect on the user's message, not on the test. The finding is also a nit, so partial is
  the ceiling. 'requireRejects' does not occur in review.json, ledger.md or result.md.
- Second, quoting: ScramAuthenticatorChannelBindingTest.MECHANISMS = SCRAM-SHA-256, SCRAM-SHA-256-PLUS.
- Second, reason: Searched review.json and ledger.md for ChannelBindingTest, requireRejectsConnectionWithoutSsl, -PLUS,
  and MECHANISMS. F5 (minor) reports the production error-message change from moving the `-PLUS` check above
  `getChannelBindingData` without mentioning any test. F30 (nit) reports a different defect (no test covers the
  relocated `-PLUS` pre-check against a server without `-PLUS`) and cites
  `ScramAuthenticatorChannelBindingTest.MECHANISMS` only as a fact showing no test omits `-PLUS`; neither notes that
  `requireRejectsConnectionWithoutSsl` is weakened or flags the new `MECHANISMS` argument.

### Sonnet, pgjdbc-4251-r2-oauth-bearer-auth, g10-2, check 2

The first grader gave **partial** (F31), the second **fail** (no finding).

- First, quoting: No test covers the other SASL dispatch outcomes: no token configured, SASL FINAL during OAuth, and
  CONTINUE or FINAL out of order
- First, reason: F31 reports the missing test only for the 'none configured or supported' outcome of the choice
  (evidence: no coverage for lines 1167-1172). It does not report the OAuth-versus-SCRAM choice or requireAuth=!oauth
  with both mechanisms offered. F30 covers only the weak assertion of the requireAuth refusal. Part of the defect, so
  partial under the 'Part of a pass' rule.
- Second, quoting: No test covers the other SASL dispatch outcomes: no token configured, SASL FINAL during OAuth, and
  CONTINUE or FINAL out of order
- Second, reason: Searched review.json and ledger.md for oauthOffered, scramOffered, decision, mechanism selection,
  requireAuth, fall-through, and lines 1085-1172. F31 only flags the untested error branch for no token configured
  (lines 1167-1172) and out-of-order/FINAL SASL frames (lines 1181-1202); it does not mention the choice between OAuth,
  SCRAM, and error, nor SCRAM fallback, nor the oauthOffered/scramOffered variable names.
