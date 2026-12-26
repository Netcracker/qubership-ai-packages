# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (2 major, 37 minor, 8 nit)
Revision: 15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6
Held until the code is settled: 1 finding (F32, in the ledger)

F1 and F2 block the merge: both expose credentials without the user opting in to anything. I showed F1 against a fake server. For F2, I ran only `getUrl()`; the rest of that path was read in the code.

## Main problems

1. **One flag stands for the outcome of authentication** (minor): GSS encryption, every method that answers, and the OAuth rejection all set the same "finished" flag. `AuthenticationOk` therefore can't be judged by the requested method and how it ended. Findings F3, F4.
2. **No test drives the authentication exchange without a real server** (minor): paths that the Docker setup doesn't produce are untested. Findings F9, F10, F11.
3. **The contract of the token provider is not written down** (minor): its lifecycle, inputs, and results are undocumented. Findings F12, F13, F14, F15.
4. **Leftovers of issuer discovery** (minor): code and comments describe an exchange the driver doesn't implement. Findings F21, F44.
5. **The OAuth test server depends on settings that only one script combines** (minor): the other scripts and pages read or describe them differently. Findings F26, F27, F28, F43.
6. **The commit messages don't describe what the commits contain** (minor). Findings F30, F31, F32.

## Findings

### Major

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53`: The driver sends the bearer token to any TLS server, because the encryption check accepts a connection whose certificate was never validated. The default `sslmode=prefer` is affected.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572`: A `DataSource` puts `oauthToken` and `oauthClientSecret` in the JDBC URL, so `DatabaseMetaData.getURL()` and the driver's log reveal them. The password is not exposed this way.

### Minor: driver behavior

- **F3 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1176`: One flag marks authentication as finished for every method. The driver therefore accepts `AuthenticationOk` after the server rejected the token, or before a SCRAM exchange has ended.
- **F4 minor** `ConnectionFactoryImpl.java:1212`: Over GSS encryption, `requireAuth` rejects a successful login by any other method, OAuth included, unless the list also allows `gss`.
- **F5 minor** `OAuthAuthenticator.java:58`: With `sslmode=allow`, OAuth always fails on the plaintext attempt and the driver never retries over TLS.
- **F6 minor, pre-existing** `ConnectionFactoryImpl.java:1250`: `readMechanisms` ignores the message length, so a server can make the driver read and store mechanism names until the heap is exhausted. The change moved this loop; fix it here or in a separate issue.
- **F7 minor** `BaseDataSource.java:1568`: The nine new data source properties are named `OAuthToken`, `OAuthIssuer`, and so on for JavaBeans, so a lookup of the documented name `oauthToken` finds no setter.
- **F8 minor** `ConnectionFactoryImpl.java:386`: When the token provider fails, the driver marks the database host as failed and calls the provider again for the next host.

### Minor: API, errors, and simplicity

- **F12 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15`: `connectTimeout` and `socketTimeout` do not bound `getToken`, and neither the interface nor the docs tell the implementer to set a time limit.
- **F13 minor** `OAuthTokenProvider.java:15`: Neither the Javadoc nor `use.md` says which constructor the driver needs, how often it creates the provider, or which tokens it rejects.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10`: The Javadoc says a field is null when "not yet known", but null means that the connection property is not set.
- **F15 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:553`: Neither the `oauthUsername` property nor its documentation says whose name it is or how it relates to `user`.
- **F16 minor** `ConnectionFactoryImpl.java:1167`: When the server offers only OAUTHBEARER and no token is configured, the error does not name the properties to set.
- **F17 minor** `OAuthAuthenticator.java:58`: The error for an unencrypted OAuth connection offers only the override, not the fix, which is to turn on TLS.
- **F18 minor** `ConnectionFactoryImpl.java:387`: The errors for a missing or malformed token do not say whether it came from `oauthToken` or from the provider class.
- **F19 minor** `OAuthAuthenticator.java:82`: The server's reason for rejecting a token goes only to a `WARNING` log record, and the exception leaves it out.
- **F20 minor** `ConnectionFactoryImpl.java:1183`: Three new error messages say "SASL CONTINUE" and "SASL FINAL" instead of `AuthenticationSASLContinue` and `AuthenticationSASLFinal`.
- **F21 minor** `ConnectionFactoryImpl.java:1102`: The comment says that the code already supports issuer discovery with an empty token, but the branches for it are unreachable and would hang the connection.
- **F34 minor** `OAuthAuthenticator.java:79`: The comment on `handleAuthenticationSASLContinue` says that it parses the payload, but the method logs it and sends the closing response.
- **F35 minor, medium confidence, question** `PGProperty.java:504`: Does the driver need five public properties that it only passes on to the user's own token provider?

### Minor: tests

- **F9 minor** `ConnectionFactoryImpl.java:358`: No test covers how the driver resolves the token. That includes `oauthToken` taking precedence over the provider class, the issuer check, a provider that returns nothing, and wiping the token.
- **F10 minor** `ConnectionFactoryImpl.java:1082`: No test covers the choice between OAUTHBEARER and SCRAM, or the errors when neither can be used.
- **F11 minor** `ConnectionFactoryImpl.java:1183`: No test sends a SASLContinue or SASLFinal message out of order, so the three new protocol errors are unchecked.
- **F36 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:170`: `requireAuthForbidsOAuth` passes without the `requireAuth` check when the server has no TLS, because the encryption check fails with the same SQLState.
- **F37 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41`: The invalid inputs leave out a token with `=` in the middle, a token with a non-ASCII character, and an issuer without a scheme.
- **F38 minor** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:115`: Two assertions compare a translated driver message with its English text, so they fail once the message is translated.
- **F39 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:65`: The new tests report a wrong SQLState as two codes, without the exception that carries them.
- **F40 minor** `BaseDataSource.java:1565`: No test reads back a value set through `setOAuthToken` or most of the other new `DataSource` accessors.

### Minor: docs, build, and commit messages

- **F22 minor** `docs/content/documentation/use.md:557`: The page says that a non-HTTPS `oauthIssuer` is rejected at connection time, but the driver checks it only when it is about to call the token provider.
- **F23 minor** `docs/content/documentation/use.md:544`: The page does not say that `channelBinding=require` rules out OAuth authentication.
- **F24 minor** `README.md:160`: The `requireAuth` methods are still listed without `oauth`, and the property table has no row for the OAuth properties.
- **F25 minor** `docker/postgres-server/scripts/entrypoint.sh:61`: The OAuth test setup installs whatever build is behind a mutable `latest` release URL, as root and without checking a checksum.
- **F26 minor** `docker/postgres-server/scripts/entrypoint.sh:57`: `OAUTH=off` and `OAUTH=false` turn OAuth on in the test server, and `OAUTH=on` or `OAUTH=all` turns it on without starting Keycloak.
- **F27 minor** `docker/postgres-server/README.md:22`: The page documents `OAUTH=yes` for `docker compose up`, which starts no Keycloak.
- **F28 minor** `TESTING.md:56`: The page does not say how to run the OAuth tests, which are skipped by default, and its copy of the server's variables lacks `OAUTH`.
- **F29 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: The test build forwards `enable_oauth_tests` but not `authMode`, so `./gradlew -DauthMode=oauth test` ignores the OAuth "all" mode.
- **F30 minor**: The message of commit 71d1f287 names a property and a `requireAuth` method that do not exist: `oauthAllowUnencrypted` and `oauth-bearer`.
- **F31 minor**: The CI commit says that OAuth tests run in a separate job, but the diff adds a matrix axis and puts them on the shared coverage job.
- **F33 minor** `.github/workflows/matrix.mjs:359`: The matrix comment takes the encryption rule from RFC 7632 Section 3, while the rest of the change takes it from RFC 7628 §4.

### Nits

- **F41 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:469`: The comment "Some tests use their own props and are excluded with TLS" does not say which tests are excluded from what.
- **F42 nit** `docker/postgres-server/scripts/entrypoint.sh:81`: The "all" mode comment states the ident mapping backwards: the entry lets the token user `testoauth` log in as the role `test`.
- **F43 nit** `.github/workflows/main.yml:175`: The CI step prints a command to reproduce the server but leaves out `OAUTH` and `COMPOSE_PROFILES`.
- **F44 nit** `OAuthAuthenticator.java:91`: The comment on `sendDummyResponse` calls a rejected token a "failed discovery exchange", but no discovery takes place.
- **F45 nit** `BuildTokenMessageTest.java:22`: Test names such as `validToken` and `nullToken` give the input and not the expected result.
- **F46 nit** `OAuthAuthenticatorTest.java:75`: Five tests fail on any new log line, although they are about the unencrypted-connection warning.
- **F47 nit** `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46`: It reports a missing token as "oauthToken system property not set", but it reads no such property.
- **F48 nit, medium confidence** `pgjdbc/src/test/java/org/postgresql/test/util/ObjectFactoryTest.java:56`: In the OAuth "all" mode, `invalidAuthenticationPlugin` is skipped with a message that blames `trust` authentication.

## Older than this change

These don't count toward the result.

- **F49 major, pre-existing** `ConnectionFactoryImpl.java:1060`: Without GSS encryption, `requireAuth=gss` and `requireAuth=sspi` reject every successful login that goes through Java GSSAPI. I saw this with a mocked GSS layer, not a real Kerberos server. Follow-up issue: not filed.
- **F50 minor, medium confidence, pre-existing** `ConnectionFactoryImpl.java:1074`: For native SSPI, the driver judges completion by the first `AuthenticationGSSContinue` message and not by the state of the security context. Follow-up issue: not filed.
- **F51 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:66`: `requireAuth` accepts every authentication method when its value forbids all of them. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker to file these in.

## Needed to complete the review

- **Specifications:** The texts of RFC 7628, RFC 6750, and the PostgreSQL 18 documentation, and libpq's behavior, were not available. A finding that depends on their exact wording could change.
- **Integration tests:** The PostgreSQL 18 and Keycloak tests, the Docker setup, and the CI matrix were read, not run. A failure there would be a further finding.

The tests that need no database passed (1310, with 3 skipped in the main run). They executed 67 of the 203 changed lines measured in the driver module; the server-dependent tests may cover more. Your checkout is unchanged, and the review's worktrees are removed.

The ledger has the evidence, proposed fix, and acceptance check for each finding:
- `/var/tmp/eval-247/tmp/tmp.Fm3t1dRlH8/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/review.json`
- `/var/tmp/eval-247/tmp/tmp.Fm3t1dRlH8/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/ledger.md`
