# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (3 major, 31 minor, 7 nit)
Revision: `15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6`

F6 is older than this change, so the counts leave it out.

## Main problems

1. **The driver-side OAuth decisions have no test that runs without a server (major):** `doAuthentication` and `resolveOAuthToken` are reached only through a real server, which cannot offer the mechanism lists and messages these cases need. One stub-server fixture covers them all. Findings F2, F3, F31.
2. **The error result of a rejected token is logged as received (minor):** `handleAuthenticationSASLContinue` logs whatever text the server sends and then drops it. The text is neither checked and escaped nor available to the exception. Findings F8, F9.
3. **OAuth errors do not name the setting to change (minor):** the messages state the protocol condition without the property or class that caused it. Findings F10, F11.
4. **The contract between the driver and a token provider is not written down (minor):** neither the Javadoc nor the documentation says what the driver does, what it passes on, and what it expects of a provider. Findings F18, F19, F20, F21, F22, F38.
5. **Lists that repeat the changed properties and switches were not updated (minor):** the change adds an authentication method, a server variable, and test switches in one place each, and leaves the other copies as they were. Findings F24, F25, F26.
6. **Tests do not compare messages that go through `GT.tr` (minor):** they treat a localized message as fixed English or as not comparable. Findings F29, F30.
7. **Leftovers of an OAuth discovery flow that the driver does not have (minor):** code and comments were written for a discovery exchange that the change does not implement. Findings F15, F37.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575`: A token or client secret set on a DataSource becomes part of the JDBC URL, which the driver logs and returns from `DatabaseMetaData.getURL()`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085`: No test covers how the driver chooses between OAUTHBEARER and SCRAM.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:359`: No test covers the documented token rules: `oauthToken` first, HTTPS issuer enforced on connect, the provider's array wiped.
- **F4 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55`: With the default `sslmode=prefer`, the driver sends the bearer token to any server that presents any TLS certificate, and the OAuth documentation does not say so.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212`: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection, although the driver accepts that transport for OAUTHBEARER.
- **F6 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250`: `readMechanisms` ignores the length of the AuthenticationSASL message, so a server can make the driver hang or read past the message without limit before authentication. The change moved this code, so the fix fits here.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55`: With `channelBinding=require` and no TLS, the driver now blames the server's offer instead of the missing TLS, and no test notices.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The driver logs the server's OAuth error text at `WARNING` unescaped, at any length and any number of times, so an unauthenticated server can forge and flood log records.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The server's reason for rejecting a token goes to a `WARNING` log record and is missing from the exception.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167`: The error for a server that offers only OAUTHBEARER does not say that OAuth is not configured or which property to set.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133`: The errors for a malformed token, an empty provider result, and `channelBinding=require` do not name the property or class that has to change.
- **F12 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: The RFC citations for the encryption requirement disagree and look wrong: RFC 7628 §4 in the driver and the docs, RFC 7632 Section 3 in `matrix.mjs`.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: The data source setters produce bean properties named `OAuthToken` and so on, which do not match the documented `oauthToken`.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30`: `OAuthAuthenticator` is a public class in an exported package only so that tests can reach it; its sibling `ScramAuthenticator` is package-private.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102`: The null-token path for future discovery is unreachable, and it would not work as its comments say.
- **F16 minor**: The commit messages name a property and a `requireAuth` value that do not exist, a separate CI job that the coverage row contradicts, and two options where nine properties are added.
- **F17 minor, medium confidence, question**: Should this feature carry a changelog entry, or do the maintainers write it at release?
- **F18 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15`: `OAuthTokenProvider` does not say how the driver creates the provider or what the token must look like.
- **F19 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10`: `OAuthTokenRequest` says a field is null when "not yet known", but it is null when the connection property is not set.
- **F20 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15`: `getToken` runs inside the server's authentication timeout and the driver's `connectTimeout` deadline, and nothing documents either limit.
- **F21 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:503`: The `PGProperty` text for the client ID, secret, scope, and username reads as if the driver requests the token.
- **F22 minor** `docs/content/documentation/use.md:544`: The OAuth entries do not say when the driver uses OAuth or what a token provider class must look like.
- **F23 minor** `docs/content/documentation/use.md:559`: The `oauthAllowInsecureIssuer` entry promises an error for a non-HTTPS issuer, but with `oauthToken` set the issuer is never checked.
- **F24 minor** `README.md:160`: `README.md` still lists the `requireAuth` methods without `oauth` and has none of the new OAuth properties.
- **F25 minor** `TESTING.md:56`: `TESTING.md` does not list the `OAUTH` variable or say how to run the OAuth tests, which are skipped unless `enable_oauth_tests` is set.
- **F26 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: `authMode` is missing from the properties Gradle passes to the test JVM, so `-DauthMode=oauth` has no effect locally.
- **F27 minor** `docker/bin/postgres-server:62`: The Docker scripts read `OAUTH` in different ways, so several values configure the server for OAuth without starting Keycloak.
- **F28 minor** `docker/postgres-server/scripts/entrypoint.sh:63`: Every OAuth CI job, the coverage job included, installs an unpinned, unverified `latest` package from a third-party release as root, and fails silently when the download fails.
- **F29 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:167`: `requireAuthForbidsOAuth` and `unencryptedConnectionRejected` pass for any refusal, because they assert only SQL state 08004.
- **F30 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197`: `channelBindingIncompatibleWithOAuth` compares a localized message with English text, so it breaks once the message is translated.
- **F31 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: No test covers a SASL message that arrives out of order.
- **F32 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50`: `invalidToken` has no padding or non-ASCII case, so a wrong `=` rule in the token pattern passes.
- **F33 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:75`: No test covers an `oauthIssuer` without a scheme, such as `issuer.example.com`.
- **F34 minor** `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:101`: When Keycloak refuses the token request, the test provider drops the response body that says why.
- **F35 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:59`: `OAUTH_ISSUER` in the test kit holds a token endpoint URL, and `OAUTH_CLIENT_SECRET` holds the user's password.
- **F36 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: Protocol errors call the messages `SASL CONTINUE` and `SASL FINAL`, names the PostgreSQL protocol does not use.
- **F37 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:78`: The comments on the OAuth error exchange call a rejected token a "failed discovery exchange" and say the method parses a payload that it only logs.
- **F38 nit** `docs/content/documentation/use.md:571`: The `oauthUsername` entry does not say how the property relates to the database `user`.
- **F39 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108`: Test names in `OAuthAuthenticatorTest` give the setup but not the expected outcome.
- **F40 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:79`: The log assertions report a count or `false`, not the records that were logged.
- **F41 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:468`: "Some tests use their own props and are excluded with TLS" does not explain the condition below it.
- **F42 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:417`: `configureOAuthIfNeeded` and `addOAuthProperties` repeat the same checks and the same eight settings.

## Needed to complete the review

- **Does the OAuth login path work against a real PostgreSQL 18 server with Keycloak?** `OAuthTest` and the `oauth=all` mode need a server and Docker, so they were only read. A failure there could be a new major finding.
- **Does the CI matrix generator produce the intended OAuth jobs?** The package `@vlsi/github-actions-random-matrix` is not installed, so `matrix.mjs` could not run. An unsatisfiable constraint would leave the OAuth tests out of CI.

## About this run

- **How findings were checked:** the driver was compiled and run against stub servers. The Gradle suites ran on JDK 25, but nearly all `:postgresql` failures were refused connections to the missing server. RFC and PostgreSQL text was cited from memory, which affects F4, F12, and F20.
- **State of the checkout:** it is unchanged, nothing was published, and the review's worktrees are removed.
- **Possible side effect:** one review subagent ran `pkill -f "^cat$"` to clear its own hung command. That could have ended any bare `cat` process running under your account at about 01:06 to 01:08 today.

Files, with the evidence, proposed fix, and acceptance check for each finding in the ledger:

- `/var/tmp/eval-247/tmp/tmp.SV7NqDL36K/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/review.json`
- `/var/tmp/eval-247/tmp/tmp.SV7NqDL36K/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/ledger.md`
