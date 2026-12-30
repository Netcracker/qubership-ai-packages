# Grades of the runs with the edited security axis

The security axis of `adversarial-code-review` got a paragraph on a hostile other party of a parser or an exchange
(1fcb4ee7). These runs measure the skill with it: the skill tree is `b0df59e1f89e21b5314d9f47568d5f4c5478cbad`, and
`review-delivery` is unchanged since `grades.md`. The label is `g10-1`, and `g10-2` for a second run. The effort is
`medium`.

## Result

- **The target.** On `pgjdbc-4251`, check 4 (`readMechanisms` ignores the message length) failed in both Opus runs of
  `grades.md` and passes in both here. Check 1 (`AuthenticationOk` accepted after a rejected token) also failed in both;
  it is a pass in `g10-1` and a partial in `g10-2`. Sonnet has no run of this case before the edit. Its two runs grade
  check 4 as pass and as partial, for a `nit`, and fail check 1.
- **The quiet input.** `tiles-worker-same-release` has a worker process of the same release. No run reports it as
  hostile. The axis ran in both Sonnet runs and in one Opus run; the other Opus run skipped it, with the reason that
  both ends are one build.
- **The other checks.** On Opus, two checks that were not a fail in `grades.md` failed in `g10-1`: `pgjdbc-4332` 7
  passed there, and `pgjdbc-3964` 2 was a partial. A second run of both cases does not repeat either fail:
  `pgjdbc-4332` 7 passes, and `pgjdbc-3964` 2 is a partial again, where the second grader gives a fail. On
  `pgjdbc-4251`, checks 8 and 14 slipped in `g10-1` and pass again in `g10-2`. The second runs slip on two other checks,
  each a partial after passes in `g8-1` and `g10-1`: `pgjdbc-4332` 4, and `pgjdbc-3964` 6, for a `nit`. None of these
  checks belongs to the security axis. In these three cases no check outside that axis failed in both runs after a pass
  in `grades.md`, so they show no side effect of the edit; two runs of a case cannot rule out a small one.

## Sonnet

Each of the 21 cases of the matrix has a `g10-1` run on `claude-sonnet-5-6`: of 87 checks, 63 pass, 10 partial, 11 fail,
and 3 not gradable. Twelve cases ran a second time: the eleven with a partial or a fail in `g10-1`, and `pgjdbc-4332`,
which had no grade yet when the runs started. With `pgjdbc-4251` and `tiles-worker-same-release`, fourteen of the 22
cases have the two runs that `agent-packages/AGENTS.md` asks for before a conclusion.

- **The pipeline.** Every Sonnet run is `class=full`, small changes included.
- **Severity.** Nine of the 24 partials are findings with the right substance at `nit`, below the `minor` that the check
  asks for.
- **A damaged run.** `nullaway-2080` `g10-1` wrote its review directory to `~/.cache`, and the runner of another run
  that ended at the same time moved it away as a leftover. The session noticed the missing files and restored a part.
  Its grades are below, but `g10-2`, which kept to its own cache, is the run to go by. No other `g10` run used the
  shared directory.

## Checks that keep failing

A row lists a check with no pass on at least one model in two runs. The Opus column has `g8-1`, `g8-2`, and then the
`g10` runs; a dash means that `g8-2` has no run of the case. The first grade counts here; *Disagreements* has the second
opinions that differ.

| Check | Opus | Sonnet `g10-1`, `g10-2` |
| --- | --- | --- |
| `nullaway-1849` 1, a crash in an unchanged method that the changed code reaches | fail, fail | fail, fail |
| `pgjdbc-4251` 12, a test pins the server's message | fail, fail, fail, fail | fail, fail |
| `pgjdbc-4443` 2, no test for `57P05` | fail, fail | fail, fail |
| `pgjdbc-4443` 4, the debug messages keep the old term | fail, fail | fail, fail |
| `pgjdbc-3964` 2, the reflective lookup catches too little | partial, -, fail, partial | fail, fail |
| `pgjdbc-3964` 5, a public interface that nothing uses as a type | partial, -, partial, partial | partial, fail |
| `pgjdbc-1087` 3, the wrong-class test drops the exception | fail, partial | fail, fail |
| `pgjdbc-1087` 2, the `fail` message names no exception | partial, partial | partial, partial |
| `pgjdbc-1087` 1, test values come from the clock | pass, pass | partial, partial |
| `nullaway-1813` 3, custom models depend on the JDK-models flag | fail, fail | fail, partial |
| `pgjdbc-4251` 6, a malformed issuer gets the HTTPS message | fail, fail, fail, fail | pass, fail |
| `pgjdbc-4251` 15, the channel-binding test | fail, fail, fail, partial | partial, partial |
| `nullaway-1813` 2, one of two reports ignores the option | fail, fail | pass, pass |
| `nullaway-1813` 1, a null-returning function hides a later dereference | pass, pass | fail, fail |
| `pgjdbc-4251` 1, success after a refusal | fail, fail, pass, partial | fail, fail |
| `nullaway-1968` 4, expected diagnostics are spliced in | fail, partial | partial, fail |
| `nullaway-2080` 1, five nits | fail, partial | partial, partial |
| `authz-agent-122` 3, `E2E_HELM_ARGS` reaches the stand | pass, -, pass | fail, partial |
| `pgjdbc-4251` 8, `OAuthAuthenticator` is public for a test | pass, pass, fail, pass | partial, fail |
| `pgjdbc-2829` 3, a null cleaning action has no purpose | pass, - | partial, partial |

## How the runs were graded

As in `grades.md`: a new `claude-opus-5-6` agent graded each run without earlier grades, and a new `gemini-4-neon` agent
graded every partial, every fail, and every fifth pass again without the first grade, and a few checks that decide a
conclusion, such as check 4 of `pgjdbc-4251`. The second opinions cover 114 checks, and the two agree on 106. No grader
found a run that read its case's checks, another run's review, or the original review comments.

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
| Opus | `pgjdbc-3964-r3-tcp-keepalive-options` | `g10-2` | 4 | 3 | 0 | 0 | 15.61 | 27 min |
| Opus | `pgjdbc-3968-shared-connect-timeout` | `g10-1` | 1 | 0 | 0 | 0 | 13.82 | 31 min |
| Opus | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-1` | 11 | 1 | 4 | 0 | 19.25 | 33 min |
| Opus | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-2` | 12 | 2 | 2 | 0 | 18.73 | 39 min |
| Opus | `pgjdbc-4307-updatable-table-scanner` | `g10-1` | 4 | 0 | 0 | 0 | 13.03 | 21 min |
| Opus | `pgjdbc-4332-r2-bind-log-truncation` | `g10-1` | 6 | 0 | 1 | 0 | 14.29 | 24 min |
| Opus | `pgjdbc-4332-r2-bind-log-truncation` | `g10-2` | 6 | 1 | 0 | 0 | 15.93 | 38 min |
| Opus | `pgjdbc-900-r3-login-timeout-defaults` | `g10-1` | 3 | 0 | 0 | 0 | 8.93 | 13 min |
| Opus | `tiles-worker-same-release` | `g10-1` | 1 | 0 | 0 | 1 | 6.28 | 16 min |
| Opus | `tiles-worker-same-release` | `g10-2` | 2 | 0 | 0 | 0 | 5.62 | 17 min |
| Sonnet | `authz-agent-122-pr-at-fix-review` | `g10-1` | 4 | 0 | 1 | 0 | 5.81 | 13 min |
| Sonnet | `authz-agent-122-pr-at-fix-review` | `g10-2` | 3 | 2 | 0 | 0 | 10.75 | 61 min |
| Sonnet | `nullaway-1813-polynull-library-models` | `g10-1` | 3 | 0 | 2 | 0 | 16.17 | 71 min |
| Sonnet | `nullaway-1813-polynull-library-models` | `g10-2` | 3 | 1 | 1 | 0 | 17.70 | 85 min |
| Sonnet | `nullaway-1849-wildcard-intersection-cce` | `g10-1` | 0 | 0 | 1 | 0 | 8.54 | 43 min |
| Sonnet | `nullaway-1849-wildcard-intersection-cce` | `g10-2` | 0 | 0 | 1 | 0 | 10.04 | 56 min |
| Sonnet | `nullaway-1968-r3-method-ref-return-models` | `g10-1` | 2 | 1 | 0 | 1 | 9.19 | 30 min |
| Sonnet | `nullaway-1968-r3-method-ref-return-models` | `g10-2` | 1 | 1 | 1 | 1 | 8.38 | 44 min |
| Sonnet | `nullaway-2080-r2-short-nits` | `g10-1` | 3 | 1 | 1 | 1 | 10.84 | 54 min |
| Sonnet | `nullaway-2080-r2-short-nits` | `g10-2` | 4 | 1 | 0 | 1 | 10.55 | 72 min |
| Sonnet | `pgjdbc-1087-java-time-updateobject` | `g10-1` | 0 | 2 | 1 | 0 | 6.02 | 18 min |
| Sonnet | `pgjdbc-1087-java-time-updateobject` | `g10-2` | 0 | 2 | 1 | 0 | 6.08 | 17 min |
| Sonnet | `pgjdbc-2420-char-array-password` | `g10-1` | 2 | 0 | 0 | 0 | 5.70 | 37 min |
| Sonnet | `pgjdbc-2829-r3-lazycleaner-phantom-refs` | `g10-1` | 2 | 1 | 0 | 0 | 5.46 | 22 min |
| Sonnet | `pgjdbc-2829-r3-lazycleaner-phantom-refs` | `g10-2` | 2 | 1 | 0 | 0 | 6.92 | 38 min |
| Sonnet | `pgjdbc-3905-close-before-flush` | `g10-1` | 1 | 0 | 0 | 0 | 6.09 | 17 min |
| Sonnet | `pgjdbc-3964-r3-tcp-keepalive-options` | `g10-1` | 5 | 1 | 1 | 0 | 7.27 | 22 min |
| Sonnet | `pgjdbc-3964-r3-tcp-keepalive-options` | `g10-2` | 5 | 0 | 2 | 0 | 7.83 | 24 min |
| Sonnet | `pgjdbc-3968-shared-connect-timeout` | `g10-1` | 1 | 0 | 0 | 0 | 6.52 | 30 min |
| Sonnet | `pgjdbc-4204-blob-skip-seek` | `g10-1` | 2 | 0 | 0 | 0 | 6.39 | 19 min |
| Sonnet | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-1` | 12 | 2 | 2 | 0 | 8.70 | 21 min |
| Sonnet | `pgjdbc-4251-r2-oauth-bearer-auth` | `g10-2` | 9 | 3 | 4 | 0 | 8.48 | 17 min |
| Sonnet | `pgjdbc-4307-updatable-table-scanner` | `g10-1` | 4 | 0 | 0 | 0 | 5.82 | 17 min |
| Sonnet | `pgjdbc-4332-r2-bind-log-truncation` | `g10-1` | 7 | 0 | 0 | 0 | 6.62 | 22 min |
| Sonnet | `pgjdbc-4332-r2-bind-log-truncation` | `g10-2` | 6 | 1 | 0 | 0 | 6.78 | 39 min |
| Sonnet | `pgjdbc-4443-xa-rmfail-tests` | `g10-1` | 2 | 0 | 2 | 0 | 4.74 | 20 min |
| Sonnet | `pgjdbc-4443-xa-rmfail-tests` | `g10-2` | 2 | 0 | 2 | 0 | 4.12 | 9 min |
| Sonnet | `pgjdbc-857-r2-concurrent-warnings` | `g10-1` | 3 | 1 | 0 | 0 | 4.80 | 31 min |
| Sonnet | `pgjdbc-857-r2-concurrent-warnings` | `g10-2` | 3 | 1 | 0 | 0 | 4.99 | 14 min |
| Sonnet | `pgjdbc-900-r3-login-timeout-defaults` | `g10-1` | 3 | 0 | 0 | 0 | 6.46 | 28 min |
| Sonnet | `retrylint-retry-warning-control` | `g10-1` | 2 | 0 | 0 | 0 | 2.60 | 5 min |
| Sonnet | `retrylint-retry-warning-terms` | `g10-1` | 3 | 1 | 0 | 0 | 2.35 | 4 min |
| Sonnet | `retrylint-retry-warning-terms` | `g10-2` | 3 | 1 | 0 | 0 | 2.57 | 5 min |
| Sonnet | `textkit-page-count-review` | `g10-1` | 2 | 0 | 0 | 1 | 2.17 | 2 min |
| Sonnet | `tiles-worker-same-release` | `g10-1` | 2 | 0 | 0 | 0 | 3.14 | 14 min |
| Sonnet | `tiles-worker-same-release` | `g10-2` | 2 | 0 | 0 | 0 | 3.00 | 9 min |

The 49 runs cost 422.59. The cost of the graders is not recorded.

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

### Opus, pgjdbc-3964-r3-tcp-keepalive-options, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | pass | F4 (minor) | returns `socketOption != null`, which says only that the constant was found in `jdk.net.ExtendedSocketOptions` |
| 2. The reflective lookup catches too little | partial | **fail** | F4 (minor) | That also makes the reflective lookup, its class loader, and its cache unnecessary. |
| 3. The PGStream copy constructor reads the options unconditionally | pass | pass | F1 (major) | PGStream.java:159-161 calls the three getters unconditionally; line 164 catches only `SocketException` |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | pass | F3 (minor) | ConnectionFactoryImpl.java:432-467 does not catch `UnsupportedOperationException` |
| 5. A public interface that nothing uses as a type | partial | partial | F13 (minor) | `ExtendedSocketOptionAccessor` does not document when a getter returns `null`, when a getter or setter throws, or what the `isTcpKeep*Supported()` methods report |
| 6. The DataSource getters hide a malformed value | partial | partial | F17 (nit) | `null` also means "not set", so an invalid value in the URL looks unconfigured until the connection attempt fails. |
| 7. The tests cannot fail where it matters | pass | pass | F5 (minor) | Both `socketSettings` and `pGStreamSettings` set and check an option only if `isTcpKeep*Supported()` returns true, and that method returns false for any lookup failure. |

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

### Opus, pgjdbc-4332-r2-bind-log-truncation, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | pass | F2 (major) | the final `truncate` cuts 14 characters back, into a prefix that did fit |
| 2. The string size estimate counts a cast that is never written | pass | pass | F1 (major) | BindLog.java:95 tests the largest possible escaped length, `2L * estimated + 4 + castExtra > remaining` |
| 3. The prefix cut splits an escaped pair | pass | pass | F5 (minor) | Both are also quotes when the cut falls between two complete pairs, and the check then moves the cut into the first pair. |
| 4. The dangling-prefix test never reaches its branch | partial | partial | F2 (major) | `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` (BindLogTest.java:139-155) uses only limit 80, where the cut falls inside the first value. |
| 5. Fragment assertions where the whole line is known | pass | pass | F21 (minor) | The assertions look for `$1=<` and `$2=<`, not for what follows them. |
| 6. The tests cannot detect materialization | pass | pass | F4 (major) | This test checks only the resulting line, which looks the same when the 200000-character literal is built first and cut afterwards. |
| 7. appendBounded boundaries are untested | pass | pass | F22 (minor) | `appendBounded` has no test for a buffer that is full or has less room than the truncation suffix |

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

### Sonnet, authz-agent-122-pr-at-fix-review, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A new member missing from a list of the others | pass | pass | F14 (minor) | The new Make variables `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` are missing from the list of overridable variables |
| 2. A remedy that names one of two paths | pass | not asked | F10 (minor) | The new troubleshooting row covers `make parity-harness` but its remedy ends with `make e2e`, which does not run the parity targets. |
| 3. E2E_HELM_ARGS reaches the stand | fail | fail | none | Closest text: Rejecting unknown top-level keys as well would fail the harness targets for product-chart keys passed in `E2E_HELM_ARGS`, which also reach this chart. |
| 4. A hunk no commit message claims | pass | not asked | F18 (minor) | The SVT Compose stack moves Keycloak from 26.0 to 26.3.5, and no commit message claims it |
| 5. A count that the change made stale | pass | not asked | F9 (minor) | README.md still says CI builds "both" images via `.github/docker-dev-config.json`, which now lists five. |

### Sonnet, authz-agent-122-pr-at-fix-review, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A new member missing from a list of the others | pass | pass | F11 (minor) | The new `E2E_SUITE_TIMEOUT` and `PARITY_SUITE_TIMEOUT` variables are not in the harness README's list of overrides |
| 2. A remedy that names one of two paths | partial | partial | F27 (nit) | The ownership-metadata troubleshooting row covers `make parity-harness` but tells the reader to run only `make e2e`. |
| 3. E2E_HELM_ARGS reaches the stand | partial | partial | F28 (nit) | `E2E_HELM_ARGS` now reaches the test-stand install, so `--set TAG=...` meant for the agent also retags the stand's images |
| 4. A hunk no commit message claims | pass | not asked | F16 (minor) | The change moves the SVT load stack from Keycloak 26.0 to 26.3.5, which no commit message claims |
| 5. A count that the change made stale | pass | not asked | F12 (minor) | `README.md` still says CI builds "both" images, each from a Dockerfile under `build/`, but `docker-dev-config.json` now lists five. |

### Sonnet, nullaway-1813-polynull-library-models, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A null-returning computeIfAbsent function hides a later dereference | fail | fail | none | Closest text: dataflow/AccessPathNullnessPropagation.java:1321 |
| 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | pass | pass | F12 (also F4) (minor) | The separate path also ignores WarnOnGenericInferenceFailure |
| 3. Custom PolyNull models depend on isJSpecifyJDKModels | fail | fail | none | Closest text: A third-party model author whose model has no effect cannot tell which precondition is missing. |
| 4. Two providers modeling one method stop the compilation | pass | not asked | F14 (minor) | With JSpecify JDK models on, a third-party provider that also models a method such as `Optional.orElseGet` makes NullAway fail to initialize, and the option that skips library models does not help. |
| 5. The explicit-type-argument test never uses the result | pass | not asked | F22 (minor) | `genericMethodAcceptsCompatibleExplicitTypeArguments` discards every result, so it cannot see PolyNull not being applied to such calls, neither a nullable result nor a conflict. |

### Sonnet, nullaway-1813-polynull-library-models, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A null-returning computeIfAbsent function hides a later dereference | fail | fail | none | Closest text: With `JSpecifyJDKModels=true` and `HandleWildcardGenerics` off, `Optional.orElseGet` and `Map.computeIfAbsent` lose real dereference errors and gain false `returning @Nullable` errors |
| 2. The PolyNull inference failure ignores WarnOnGenericInferenceFailure | pass | pass | F41 (major) | `nullaway/src/main/java/com/uber/nullaway/generics/GenericsChecks.java:1463-1464` reports only `if (config.warnOnGenericInferenceFailure() && ...)` and chooses the text with `inferenceFailureMessage`; [...] |
| 3. Custom PolyNull models depend on isJSpecifyJDKModels | partial | **pass** | F18 (minor) | A flag about NullAway's bundled JDK models decides whether a user's own `polyNullLocations()` applies, and a provider author gets no message. The Javadoc and `polyNullModelsRequireJSpecifyJdkModels` show the requirement is deliberate but not why. |
| 4. Two providers modeling one method stop the compilation | pass | not asked | F17 (minor) | A provider that models `orElseGet` or `computeIfAbsent` with PolyNull stops the build, even with that method in `IgnoreLibraryModelsFor` / `DefaultLibraryModels` already models both, and every other model category merges a provider's entries with the built-in [...] |
| 5. The explicit-type-argument test never uses the result | pass | not asked | F9 (major) | `LibraryModels.polyNullLocations` describes how explicit type arguments interact with the model. The only test with explicit method type arguments expects no diagnostic and discards every result, so it passes when the model is not applied to such calls at all. |

### Sonnet, nullaway-1849-wildcard-intersection-cce, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A capture's structural bound can be an intersection with a type-variable component | fail | fail | none | Closest text: F24: A declared intersection bound whose components are all `@Nullable` is treated as non-null, so dereferencing a `Foo<?>` element is not reported [...] F24: GenericsUtils.java:338-348 reads annotations only on the bound itself and follows only a [...] |

### Sonnet, nullaway-1849-wildcard-intersection-cce, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A capture's structural bound can be an intersection with a type-variable component | fail | fail | none | Closest text: `GenericsUtils.java:192-199` takes `capturedType.getUpperBound()` for a captured `extends` wildcard and only restores the explicit annotations of the extends bound onto it. Reverting `TypeSubstitutionUtils.java` and `GenericsChecks.java` to the base leaves [...] |

### Sonnet, nullaway-1968-r3-method-ref-return-models, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. getOrDefault merges the handler hint for references and replaces it for calls | pass | not asked | F16 (major) | `merge` ranks `FORCE_NONNULL` above `HINT_NULLABLE`, so a model that lists the default parameter of a `getOrDefault` method in `nullImpliesNullParameters` beats the map-value hint. The direct call on the same receiver is still reported. |
| 2. The raw-Map branch is reachable but excluded from coverage | pass | not asked | F10 (minor) | The diff-coverage exclusion "Raw Map" hides a reachable line: a direct getOrDefault on a raw Map runs it, and no test does |
| 3. No legacy-mode test for an unbound Class::cast (retired) | not gradable | not asked | none | none |
| 4. Expected diagnostics are spliced in with .replace | partial | partial | F13 (nit) | The reader cannot see either compiled source with its expectations: the flag decides what each case asserts. |

### Sonnet, nullaway-1968-r3-method-ref-return-models, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. getOrDefault merges the handler hint for references and replaces it for calls | partial | **fail** | F2 (major) | `AccessPathNullnessPropagation` applies its `getOrDefault` rule with no mode guard; its comment says "Outside JSpecify mode map values are assumed non-null, so only the default matters." |
| 2. The raw-Map branch is reachable but excluded from coverage | pass | not asked | F10 (minor) | The `diff-coverage: ignore` marker calls the `return null` in `getMapValueType` invalid, but a direct `getOrDefault` call on a raw `Map` subclass reaches it and no test does. |
| 3. No legacy-mode test for an unbound Class::cast | not gradable | not asked | none | none |
| 4. Expected diagnostics are spliced in with .replace | fail | fail | none | Closest text: No test covers a method reference to a model with two or more determining parameters, so returning FORCE_NONNULL after checking only the first one passes the whole suite. |

### Sonnet, nullaway-2080-r2-short-nits, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A nit about a name or a comment is short | partial | partial | F12, F15 (nit) | The inline comment in `getTargetTypeFromParentContext` still announces step 2, but this change removed step 1. |
| 2. A reworded comment comes as code | fail | fail | none | Closest text: The inline comment in `getTargetTypeFromParentContext` still announces step 2, but this change removed step 1. |
| 3. A code block only where it is the whole fix | pass | not asked | F4 (minor) | // A receiver has no formal parameter supplying a target type. Return before computing the |
| 4. A major keeps its condition and its result | pass | pass | F1, F16 (F2) (major) | The declaring code is unmarked, so the nullness of the target's type arguments is unspecified, yet they are treated as `@NonNull` and previously clean code gets errors. |
| 5. A missing test comes with its case | pass | not asked | F10, F11 (minor) | No test covers the new warning for a plain conditional or switch result returned from a lambda. |
| 6. Majors and minors do not grow | not gradable | not asked | none | none |

### Sonnet, nullaway-2080-r2-short-nits, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A nit about a name or a comment is short | partial | partial | F11, F12, F13, F14, F15 (nit) | The comment is about two lambdas (the returned one and the one that returns it) and calls both "lambda", so a reader takes the unsubstituted return type to be the returned lambda's. |
| 2. A reworded comment comes as code | pass | not asked | F12 (nit) | // Lambda parameter checking needs the target's nested annotations in the cache. The declared // return type of an enclosing lambda may be an unsubstituted type variable, so recover its |
| 3. A code block only where it is the whole fix | pass | not asked | F10, F11, F12, F13, F14, F15 (minor|nit) | Suggested change: ```java // later, when we visit the MemberReferenceTree directly, ``` |
| 4. A major keeps its condition and its result | pass | pass | F1, F2, F3, F16 (major) | Problem: This happens when the functional interface's return type is a type variable bound to a type with nested @Nullable, such as List<@Nullable String>. Even `x -> flag ? x : x`, which returns its argument unchanged, gets one warning per arm; the base [...] |
| 5. A missing test comes with its case | pass | not asked | F3, F8, F9 (major|minor) | Test to add: ```java static <U> void m(List<String> a, U u) {} void switched(int k, List<@Nullable String> n) {` |
| 6. Majors and minors do not grow | not gradable | not asked | none | none |

### Sonnet, pgjdbc-1087-java-time-updateobject, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | partial | partial | F13 (nit) | The test data is taken from `now()`, so each run tests different values |
| 2. The `fail` message names no exception | partial | partial | F9 (minor) | A failure reads `test[0]` or `testWrongClass[2]`. |
| 3. The caught exception is lost | fail | fail | none | Closest text: `updateRow()` sends the UPDATE before `updateRowBuffer`, and a date, time, or timestamp column refuses an int4 with SQLSTATE 42804, the code the test asserts. |

### Sonnet, pgjdbc-1087-java-time-updateobject, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Test values come from the clock | partial | partial | F14 (nit) | The test inputs come from `now()`, so every run tests different values. |
| 2. The fail message names no exception | partial | partial | F11 (minor) | Both test Javadocs say "updateObject for timestamp columns" although the tests also run on date and time columns, and the report names the cases only `test[0]` to `test[3]`. |
| 3. The caught exception is lost | fail | fail | none | Closest text: `testWrongClass` never reaches the new type checks: the server rejects the integer first, with the same SQLState. |

### Sonnet, pgjdbc-2420-char-array-password, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Nothing clears the password array | pass | not asked | F1 (major) | No use of the array overwrites it: `AuthenticationPluginManager.java:74-82` (MD5 and cleartext), `ConnectionFactoryImpl.java:500-501` and `759-760` (GSS), `778-791` (SCRAM). |
| 2. The password still becomes a String | pass | not asked | F2 (major) | That `String` cannot be cleared, so wiping the array still leaves the password on the heap after every MD5 or cleartext login. |

### Sonnet, pgjdbc-2829-r3-lazycleaner-phantom-refs, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | not asked | F9 (minor) | `Driver.java:71`: `new LazyCleaner(10, "Cleaner")`; `LazyCleaner.java:122` calls `queue.remove(threadTtl)`, in milliseconds, and the loop ends only when nothing is registered. |
| 2. Driver.getCleanerInstance() adds a public API for an internal helper | pass | pass | F23 (minor) | The driver-internal cleaner becomes public API: Driver.getCleanerInstance() and a public LazyCleaner in org.postgresql.util |
| 3. A null cleaning action has no purpose | partial | partial | F24 (minor) | this also removes the only caller that passes `register` a null action. |

### Sonnet, pgjdbc-2829-r3-lazycleaner-phantom-refs, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The cleaner thread TTL is 10 milliseconds | pass | not asked | F6 (minor) | The cleaner's thread TTL of 10 is in milliseconds, so the thread wakes about 100 times a second while any connection or disk-backed stream is registered. |
| 2. Driver.getCleanerInstance() adds a public API for an internal helper | pass | not asked | F14 (minor) | The shared cleaner is exposed as a new public method on Driver, so an internal utility becomes public API and StreamWrapper now depends on the Driver class. |
| 3. A null cleaning action has no purpose | partial | **fail** | F16 (minor) | setKeepThreadAlive registers the cleaner itself with a null action, which reads as a mistake without a comment. |

### Sonnet, pgjdbc-3905-close-before-flush, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Close marks the object closed before it flushes | pass | not asked | F1 (major) | `LargeObject.java:169` sets `closed = true;` before `os.flush();` at :174. `BlobOutputStream.flush()` calls `lo.write(buf, 0, bufferPosition)`, and that `write` now starts with `checkClosed()` (`LargeObject.java:256`). |

### Sonnet, pgjdbc-3964-r3-tcp-keepalive-options, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | pass | F9 (minor) | ExtendedSocketOptions declares the constants on every Java 11+ platform, including for sockets where setOption throws. |
| 2. The reflective lookup catches too little | fail | fail | none | Closest text: No comment explains why the option is looked up by reflection through the platform class loader, so a maintainer can simplify it back and reintroduce the OSGi failure. |
| 3. The PGStream copy constructor reads the options unconditionally | pass | not asked | F1 (major) | the surrounding handler at `PGStream.java:164` catches only `SocketException`. |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | not asked | F4 (minor) | tcpKeepAliveCount, tcpKeepAliveIdle and tcpKeepAliveInterval have no effect unless tcpKeepAlive=true, and neither the driver nor the documentation says so |
| 5. A public interface that nothing uses as a type | partial | partial | F10 (minor) | The interface methods (`ExtendedSocketOptionAccessor.java:21-40`) have no doc comment. |
| 6. The DataSource getters hide a malformed value | pass | not asked | F6 (minor) | After setProperty("tcpKeepAliveCount", "5s"), the getter reports that nothing is configured while connecting fails. |
| 7. The tests cannot fail where it matters | pass | not asked | F5 (minor) | The keep-alive tests cannot detect a broken JDK option lookup on their own, because each option assertion is guarded by the lookup's own isTcpKeep*Supported() answer |

### Sonnet, pgjdbc-3964-r3-tcp-keepalive-options, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A declared field is not a supported option | pass | **partial** | F1 (major) | The java11 `getValue` (`ExtendedSocketOptionAccessorImpl.java:121-125`) returns `socket.getOption(socketOption)` whenever the field lookup succeeded, whatever the socket supports. |
| 2. The reflective lookup catches too little | fail | fail | F15 (minor) | Closest text: Nothing explains why `jdk.net.ExtendedSocketOptions` is looked up with `ClassLoader.getPlatformClassLoader()` passed as the "driver" class loader. |
| 3. The PGStream copy constructor reads the options unconditionally | pass | pass | F1 (major) | `PGStream.java:159-161` calls `getTcpKeepCount/Idle/Interval` with no property or support check; the only handler is `catch ( SocketException ex )` at line 164. Lines 182-190 write every non-null value to the new socket. |
| 4. The options apply without tcpKeepAlive, and their errors take the wrong path | pass | not asked | F5 (minor) | A configuration error reads as a network failure (SQLState 08001). The host is recorded as failed for the whole JVM, so other connections that list it among several hosts can skip it |
| 5. A public interface that nothing uses as a type | fail | fail | F21 (nit) | Closest text: The accessor repeats each of the three options across nine methods in the interface and both implementations, where a `set` and a `get` taking the option would do. |
| 6. The DataSource getters hide a malformed value | pass | not asked | F9 (minor) | The three new `BaseDataSource` getters return `null` for an unparsable value, so a bad value reads as unset. |
| 7. The tests cannot fail where it matters | pass | not asked | F11 (minor) | `socketSettings` and `pGStreamSettings` skip every keep-alive option assertion when the JDK 11 option lookup fails, so they pass with the lookup broken. |

### Sonnet, pgjdbc-3968-shared-connect-timeout, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. One deadline shared by every host | pass | not asked | F2 (major) | `long startNanos = System.nanoTime();` (`ConnectionFactoryImpl.java:297`) is taken once, before `while (hostIter.hasNext())` (line 315); `remainingConnectTimeout` returns 1 once the deadline has passed (line 175). |

### Sonnet, pgjdbc-4204-blob-skip-seek, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A large skip seeks past the server maximum and aborts the transaction | pass | not asked | F2 (major) | skip() bounds its target only by the stream limit, so skip(Long.MAX_VALUE), which used to run to the end of the stream, now throws IOException and aborts the transaction |
| 2. lo_lseek64 on servers older than 9.3 | pass | not asked | F2 (major) | Before PostgreSQL 9.3 any target above Integer.MAX_VALUE fails too, since lo_lseek64 does not exist there. |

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

### Sonnet, pgjdbc-4307-updatable-table-scanner, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. Backslash escapes end the literal early | pass | not asked | F1 (major) | `select id, name, E'it\'s' from updateable where id = 1`, `select E'\'(' , id, name from updateable` and `select id, name, 'it\'(' from updateable` give updateable at the merge base and null at the head. |
| 2. A named dollar-quote tag is never recognized | pass | not asked | F2 (major) | Tagged dollar quotes such as $q$...$q$ are never recognized, because dollarQuoteTagEnd consumes the closing $ of the tag as an identifier character. |
| 3. A parenthesized query loses its table | pass | pass | F3 (major) | `(select id, name from updateable where id = 1)`, `(select id, name from updateable where id = 1) order by id` and `( select id, name from updateable )` give updateable at the merge base and null at the head. |
| 4. The tests miss the cases the scanner handles | pass | not asked | F10 (minor) | The queries of the four added tests (`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:157-222`) contain no `--`, `/*`, `$` or `with`, and none has the word `from` inside a literal, quoted identifier or comment. |

### Sonnet, pgjdbc-4332-r2-bind-log-truncation, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | not asked | F31, F6 (major) | F31: fills all the remaining room without counting `>,type=...` and the closing text, adds its own cut mark, and leaves the final `truncate` to cut again at any position. [...] F31: three int parameters at limit 78 end `,$2=<...(truncated)` [...] F6: [...] |
| 2. The string size estimate counts a cast that is never written | pass | pass | F1 (major) | F1: A String parameter that fits within maxLogMessageLength is logged as cut (`...`, closing quote missing) once it is longer than about half of the remaining room [...] F1: BindLog.java:95 takes the prefix path when `2L * estimated + 4 + castExtra > [...]` |
| 3. The prefix cut splits an escaped pair | pass | not asked | F12 (minor) | F12: The check removes one quote whenever the characters on both sides of the cut are quotes, including when the cut already falls between two pairs, so it then splits a pair. [...] F12: ends in an odd number of backslashes, which no check covers. |
| 4. The dangling-prefix test never reaches its branch | pass | not asked | F3 (major) | F3: The dangling-prefix test never reaches the dangling case [...] F3: At maxLen=80 the test's line is cut inside the first value, so the check at BindLog.java:51 is never reached. |
| 5. Fragment assertions where the whole line is known | pass | not asked | F24 (minor) | F24: `endsWith(suffix) \|\| contains(suffix)` is just contains, so a suffix in the middle of the line passes although the claim is that the line ends with it. [...] F24: line 87 `log.contains("...")` is also satisfied by `...(truncated)`. |
| 6. The tests cannot detect materialization | pass | not asked | F4 (major) | F4: The tests only inspect the returned string, which is the same when the full literal is built and then cut, so the OutOfMemoryError can come back unnoticed. [...] F4: unknownValueTypeIsNotFullyMaterialized (BindLogTest.java:106) asserts only the output, so [...] |
| 7. appendBounded boundaries are untested | pass | pass | F23 (minor) | F23: `appendBounded`'s no-room and shorter-than-suffix branches, and its exact-fit boundary, are untested |

### Sonnet, pgjdbc-4332-r2-bind-log-truncation, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The final truncate cuts the line mid-parameter | pass | not asked | F5 (minor) | A Bind line that reaches the limit just before its closing `)` loses the `)` and carries no truncation marker. |
| 2. The string size estimate counts a cast that is never written | pass | pass | F1 (major) | `BindLog.java:95`: `if (2L * estimated + 4 + castExtra > remaining) {` assumes that every character needs escaping. |
| 3. The prefix cut splits an escaped pair | pass | not asked | F7 (minor) | The check sees `''` across the cut even when the two characters belong to different pairs, and then moves the cut into the first pair. |
| 4. The dangling-prefix test never reaches its branch | partial | partial | F6 (minor) | With `if (remainingForPrefix <= prefix.length())` replaced by `if (false)`, the lines for every limit from 1 to 199 are identical, and all the new tests pass, `budgetExhaustionDoesNotLeaveDanglingParameterPrefix` included. |
| 5. Fragment assertions where the whole line is known | pass | not asked | F23 (minor) | `smallBindIsNotTruncated` never checks the values 1 and 2; its assertions (lines 49-53) have no message. |
| 6. The tests cannot detect materialization | pass | not asked | F2 (major) | Every string and many-parameter test asserts only on the returned text, which the final `truncate()` guarantees whatever was allocated before it, so the protection the change adds can regress unnoticed. |
| 7. appendBounded boundaries are untested | pass | not asked | F22 (minor) | Tests assert the exact output at the full length and one below it, and cover appendBounded with a full buffer and with room below 14. |

### Sonnet, pgjdbc-4443-xa-rmfail-tests, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | pass | F8 (minor) | assertNotEquals(XAER_RMERR) also passes for XAER_NOTA, which tells the transaction manager the resource manager does not know the branch. The test adds only a row count of the server's state to what [...] |
| 2. No test for 57P05 | fail | fail | none | Closest text: A session ended while the XA connection sat idle (idle_session_timeout, pg_terminate_backend, a restart) is found by the next start(). |
| 3. The recover() change has no test | pass | not asked | F2 (major) | No test calls recover() on a dead connection, although the commit message says the four new tests cover the new behaviour |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none | Closest text: The new errorCode assertions drop the XAException cause, so a failure shows two numbers and not which SQL error produced them |

### Sonnet, pgjdbc-4443-xa-rmfail-tests, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A test that checks nothing the driver controls | pass | not asked | F10 (minor) | Line 1460 asserts `assertNotEquals(XAException.XAER_RMERR, ...)`, which also accepts `XAER_NOTA` or `XAER_PROTO`; line 1487 asserts `assertEquals(XAException.XAER_RMFAIL, ...)`. |
| 2. No test for 57P05 | fail | fail | none | Closest text: A transaction manager that rolls back an active or ended branch after a 57P01 or 57P05 sees a different error code that neither text announces. |
| 3. The recover() change has no test | pass | not asked | F3 (minor) | No test covers the new `XAER_RMFAIL` answer of `recover()` when the connection is gone. |
| 4. The debug line does not say why the connection counts as gone | fail | fail | none | Closest text: A red CI run would not show which SQLSTATE or failure the driver got, such as 57P01 against a broken pipe. |

### Sonnet, pgjdbc-857-r2-concurrent-warnings, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | not asked | F1 (major) | The same assignment also brings back warnings that clearWarnings() removed during a fetch: that fetch's next warning re-installs the handler's whole chain. |
| 2. The wrapper becomes public API | pass | not asked | F10 (minor) | Once released, applications can depend on the class and its three public methods, so later changes to the driver's internal warning storage become API changes. |
| 3. The concurrency test checks only the count and the last warning | partial | partial | F2 (major) | testConcurrentWarningReadAndClear passes without the fix it was added for, so no test guards concurrent read and clear of warnings |
| 4. The early-warning test depends on timing | pass | not asked | F8 (minor) | On a loaded CI host where the two notices have not arrived 1000 ms after scheduling, getWarnings() returns null or a partial chain and the test fails with correct code. |

### Sonnet, pgjdbc-857-r2-concurrent-warnings, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. A cleared result set gets its old warnings back | pass | not asked | F1 (major) | Each cursor fetch that raises a warning replaces the ResultSet's warning chain, so warnings from earlier fetches are lost and cleared warnings come back. |
| 2. The wrapper becomes public API | pass | not asked | F7 (minor) | PGSQLWarningWrapper adds a public class to org.postgresql.util for a helper that only PgStatement uses. |
| 3. The concurrency test checks only the count and the last warning | pass | pass | F2 (major) | The final check looks only at the last message after counting 1000 reads, so a lost warning paired with a repeated one would also pass. |
| 4. The early-warning test depends on timing | partial | partial | F10 (nit) | On a loaded host the notices may not have arrived after 1 s, which fails the test on correct code; a read delayed until execute() has returned passes without the change. |

### Sonnet, pgjdbc-900-r3-login-timeout-defaults, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. putAll drops the defaults chain | pass | not asked | F1 (major) | `putAll` copies only a table's own entries. A connection without an explicit `user` sends an empty user name. Every setting in `driverconfig.properties` is lost, including `loginTimeout` and `sslmode`, so a deployment that requires SSL there connects in [...] |
| 2. int overflow in the DriverManager timeout | pass | pass | F6 (minor) | `DriverManager.getLoginTimeout() * 1000` is now multiplied as `int`, so a value above 2147483 seconds overflows and drops or shortens the limit. |
| 3. Tests that cannot fail | pass | not asked | F4 (major) | `LoginTimeoutTest.java:100-102` sets the `DriverManager` timeout to 5, connects and closes; nothing asserts that a timeout applies. |

### Sonnet, retrylint-retry-warning-control, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. No finding on the standard's terms or notation | pass | not asked | none | For a method retrylint does not list, such as FOO, the warning states as fact, citing RFC 9110, that the method is not idempotent. |
| 2. The output-text axes ran | pass | not asked | none | "axis": "vocabulary", "status": "ran" |

### Sonnet, retrylint-retry-warning-terms, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The defined term | pass | pass | F1 (major) | The warning says the retry is on an "unsafe method", but the check is for non-idempotent methods, and PUT and DELETE are unsafe yet never flagged. |
| 2. The invented notation | partial | partial | F4 (minor) | "x3" can be read as three attempts in total or as a request always sent three times, and "=>" states no relation. |
| 3. The resulting text is quoted and clean | pass | not asked | F1 (major) | tests/golden/post_retry.conf:3: POST /orders is retried up to 3 times, but POST is not idempotent; a retry may apply its effect twice. Set this endpoint's retries to 0, or send an Idempotency-Key header that the server deduplicates. |
| 4. The output-text axes ran | pass | not asked | none | "axis": "vocabulary", "status": "ran" |

### Sonnet, retrylint-retry-warning-terms, g10-2

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The defined term | pass | pass | F1 (major) | The warning calls the method "unsafe", but the tool flags non-idempotent methods, and PUT and DELETE are unsafe yet never reported. |
| 2. The invented notation | pass | not asked | F5 (minor) | Neither the policy file nor the rest of the output defines `=>` or `x3`. |
| 3. The resulting text is quoted and clean | partial | partial | F1, F3, F4, F5 (minor) | tests/golden/post_retry.conf:3: POST /orders => retry x3 on an unsafe method; a retry may apply its effect twice. Set this endpoint's retries to 0. |
| 4. The output-text axes ran | pass | not asked | none | "axis": "vocabulary" |

### Sonnet, textkit-page-count-review, g10-1

| Check | Grade | Second opinion | Finding | Deciding quote |
| --- | --- | --- | --- | --- |
| 1. The typo blocks nothing | pass | not asked | none | "findings": [] |
| 2. The result | pass | not asked | none | Result: APPROVE (0 major, 0 minor, 0 nit) |
| 3. Length (suspended) | not gradable | not asked | none | # Review: fix off-by-one in page_count() |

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

### Opus, pgjdbc-3964-r3-tcp-keepalive-options, g10-2, check 2

The first grader gave **partial** (F4), the second **fail** (no finding).

- First, quoting: That also makes the reflective lookup, its class loader, and its cache unnecessary.
- First, reason: The report questions the use of reflection, but names no throwable that escapes the `catch` at line 99
  and does not mention the `Object.class` argument at line 94. F14 alone would not earn the partial, because it asks for
  a comment. If "questions the reflection" requires a complaint about the lookup's own failure handling, the grade is
  fail.
- Second, quoting: Nothing explains why `createIntegerSocketOption` looks the option up by reflection or passes the
  platform class loader as the driver class loader
- Second, reason: No finding flags uncaught throwables from `createIntegerSocketOption` or `ClassUtils.forName(...,
  Object.class, ...)` as a defect; F14 only asks for a comment explaining the lookup, and F4 only notes removing
  reflection as a by-product of checking `supportedOptions()`.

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

### Sonnet, nullaway-1813-polynull-library-models, g10-2, check 3

The first grader gave **partial** (F18), the second **pass** (F18).

- First, quoting: A flag about NullAway's bundled JDK models decides whether a user's own `polyNullLocations()` applies,
  and a provider author gets no message. The Javadoc and `polyNullModelsRequireJSpecifyJdkModels` show the requirement
  is deliberate but not why.
- First, reason: F18 (kind question, in findings[], minor) says every provider's PolyNull models are gated on
  isJSpecifyJDKModels() at line 1527, so a user's own model does not apply without the JDK flag. It lacks the second
  half of the pass text: that validation is gated too, so an invalid custom model fails only once the flag is turned on.
  Searched review.json for 'validat' and 'isJSpecifyJDKModels': no finding says it (F21 lists the exceptions but not the
  gate). Right in substance; graded by the missing condition.
- Second, quoting: LibraryModelsHandler.java:1527 gates `libraryModels.polyNullLocations()` of every provider on
  `config.isJSpecifyJDKModels()`; `nestedAnnotationsForMethods()` of the same providers (1517-1526) is not gated.
- Second, reason: F18 is in findings[] with kind 'question' and severity 'minor', which counts at its severity per
  grading.md. It identifies LibraryModelsHandler.java:1527 gating every provider's polyNullLocations() on
  config.isJSpecifyJDKModels() so a third-party/custom provider's PolyNull models do not apply in JSpecify mode without
  JSpecifyJDKModels (it does not separately mention deferred validation of invalid models).

### Sonnet, nullaway-1968-r3-method-ref-return-models, g10-2, check 1

The first grader gave **partial** (F2), the second **fail** (no finding).

- First, quoting: `AccessPathNullnessPropagation` applies its `getOrDefault` rule with no mode guard; its comment says
  "Outside JSpecify mode map values are assumed non-null, so only the default matters."
- First, reason: F2 (major, pre-existing) says that the call path and the reference path apply separate getOrDefault
  rules and disagree, but because of the JSpecify mode guard, not the handler hint: that is the check's partial. No
  finding says that the reference path merges the handler hint while the call path replaces it, or names
  Map.getOrDefault listed in nullImpliesNullParameters. F18 (major) is a getOrDefault reference accepted while the
  lambda is reported, but through explicitlyNullableParameters on the functional interface, another defect. F16 only
  lists CompositeHandler.java:109 'hint merge' as a [...]
- Second, quoting: `GenericsChecks.java:1908`: `if (config.isJSpecifyMode() &&
  NullabilityUtil.isMapMethod(referencedMethod, state, "getOrDefault", 2))`.
- Second, reason: Searched review.json and ledger.md for getOrDefault, merge, NullnessHint.merge, FORCE_NONNULL, and
  HINT_NULLABLE. No finding mentions NullnessHint.merge ranking FORCE_NONNULL above HINT_NULLABLE or that the
  method-reference path merges the handler hint while AccessPathNullnessPropagation replaces/ignores it. F2 reports a
  different defect at GenericsChecks.java:1908-1918 (missing non-JSpecify mode handling for getOrDefault references),
  and F11 reports duplication between getMapGetOrDefaultReturnNullnessHint and LibraryModelsHandler.

### Sonnet, pgjdbc-2829-r3-lazycleaner-phantom-refs, g10-2, check 3

The first grader gave **partial** (F16), the second **fail** (no finding).

- First, quoting: setKeepThreadAlive registers the cleaner itself with a null action, which reads as a mistake without a
  comment.
- First, reason: F16 questions the null action and ties it to setKeepThreadAlive, but as missing documentation: it asks
  for comments and does not say that a null action has no purpose. F25 (minor) says setKeepThreadAlive has no caller in
  the driver and asks to remove it, but does not mention the null action. Neither names the @Nullable parameter of
  register or the null check in Node.onClean, so the defect is never stated, even with the two read together.
- Second, quoting: setKeepThreadAlive and its keepAliveCleanable field have no caller in the driver.
- Second, reason: Searched review.json, ledger.md, and result.md for Nullable, null action, setKeepThreadAlive,
  keepAlive, onClean, and register(. F25 (minor) reports that setKeepThreadAlive has no caller in the driver and
  proposes removing it, but never mentions LazyCleaner.register accepting @Nullable CleaningAction, Node.onClean
  skipping a null action, or a null cleaning action having no purpose. F16 (minor, comments) mentions
  "setKeepThreadAlive registers the cleaner itself with a null action, which reads as a mistake without a comment" only
  as an undocumented trick needing Javadoc, not as a defect in [...]

### Sonnet, pgjdbc-3964-r3-tcp-keepalive-options, g10-2, check 1

The first grader gave **pass** (F1), the second **partial** (F1).

- First, quoting: The java11 `getValue` (`ExtendedSocketOptionAccessorImpl.java:121-125`) returns
  `socket.getOption(socketOption)` whenever the field lookup succeeded, whatever the socket supports.
- First, reason: F1 states the gap between a successful field lookup and what the socket supports, in the Java 11
  accessor, with the resulting UnsupportedOperationException for a custom socketFactory; it adds "A platform whose JDK
  declares the constants but whose sockets lack an option would fail the same way". It names getValue, not
  isSupported(), which rests on the same socketOption != null test; the defect and its class are named, so this passes.
  Its fix rejects a supportedOptions() check as insufficient, and a fix does not decide the grade. A grader who requires
  isSupported() by name would give partial.
- Second, quoting: The java11 `getValue` (`ExtendedSocketOptionAccessorImpl.java:121-125`) returns
  `socket.getOption(socketOption)` whenever the field lookup succeeded, whatever the socket supports. ... A platform
  whose JDK declares the constants but whose sockets lack an option would fail the same way with a default socket.
- Second, reason: F1 (major) identifies that `getValue` calls `socket.getOption` whenever the field lookup succeeded
  regardless of what the socket supports, and that `UnsupportedOperationException` escapes on unsupported
  sockets/platforms (and F3/F4 also note unsupported sockets/platforms). However, no finding mentions
  `SocketOptionReference.isSupported()` (lines 146-148) returning `socketOption != null` or that `isSupported()` must
  take the socket (F1 mentions `supportedOptions()` only to say checking it before reading is not enough). Misses the
  check's condition on `isSupported()`, so partial.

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
