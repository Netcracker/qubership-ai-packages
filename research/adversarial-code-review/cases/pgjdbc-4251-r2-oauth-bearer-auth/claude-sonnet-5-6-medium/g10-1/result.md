# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (2 major, 29 minor, 10 nit)
Revision: 15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6
Held until the code is settled: 1 findings (in the ledger)

The two majors are a secret leak into logs (F1) and a commit message that names options that don't exist (F2). F3, a token sent over unverified TLS, was first rated major. It was lowered because the same default `sslmode` already lets an unverified server ask for a cleartext password, but check that judgment yourself.

There is no PostgreSQL server here, so the OAuth integration tests were skipped. Unit and mock tests execute 70 of the 203 changed driver lines.

## Main problems

1. **OAuth connection logic has tests only for a well-behaved setup** (minor): the end-to-end tests need a real server with one valid configuration, and no test double covers the other branches. Findings F21–F27.
2. **The OAuth usage contract is not written down** (minor): the docs never say how the driver uses the OAuth settings or a token provider. Findings F8, F9, F16, F17, F18.
3. **Connection errors don't tell the user what to change** (minor): each refusal writes its own message, often without the setting to change or the underlying cause. Findings F5, F10, F11, F12, F35, F38, F40, F42, F43, F44, F49. F40 proposes one shared place to build these errors.

## Findings

**Major**
- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572`: A DataSource puts `oauthToken` and `oauthClientSecret` in clear text into its URL, which the driver writes to the log at FINE.
- **F2 major** commit 71d1f28 message: it names a property and a `requireAuth` method that don't exist (`oauthAllowUnencrypted`, `oauth-bearer`).

**Minor**
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55`: The encryption check accepts TLS with an unverified certificate, so under the default `sslmode=prefer` an on-path attacker can receive the bearer token.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: With `sslmode=allow`, OAuth fails on the plaintext attempt and never retries over TLS.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55`: `channelBinding=require` without TLS now says the server offers no channel binding, instead of that SSL is not in use.
- **F6 minor** `docker/postgres-server/scripts/entrypoint.sh:63`: The test server installs, as root, a `.deb` from a mutable `latest` release tag without a checksum or signature check.
- **F7 minor** `docker/bin/postgres-server:62`: Keycloak starts only for `OAUTH=yes`, so `all` or `smoke` configures OAuth with no issuer.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:503`: The Javadoc of `oauthClientId`, `oauthClientSecret`, `oauthScope` and `oauthUsername` doesn't say the driver only hands these to a token provider and requests no token itself.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10`: The Javadoc doesn't say how a provider is created and called, what token form is accepted, or how long a call may take.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167`: With no token configured, the error for an OAuth request is missing a verb and names neither `oauthToken` nor `oauthTokenProviderClassName`.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59`: The unencrypted-connection error offers only the insecure override, never mentions `sslmode`, and is also attached to a token rejected over TLS.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The server's OAuth failure status and required scope reach only a warning log, not the `SQLException`.
- **F13 minor** `.github/workflows/matrix.mjs:359`: The comment cites RFC 7632; the OAUTHBEARER specification is RFC 7628.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102`: The comment says discovery with an empty token is supported, but none is ever produced and a null token would send nothing.
- **F15 minor** commit 1d557ab message: it says OAuth tests run in a separate job, but the commit adds a matrix axis to the existing `build-test` job.
- **F16 minor** `README.md:160`: The property table lacks the nine `oauth*` properties, and the `requireAuth` row lacks `oauth`.
- **F17 minor** `docs/content/documentation/use.md:544`: No page says what OAuth needs or how to write a token provider.
- **F18 minor** `docs/content/documentation/use.md:552`: The docs say a non-HTTPS `oauthIssuer` is rejected, but it is checked only when a token provider is called.
- **F19 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:59`: `OAUTH_ISSUER` holds the token endpoint URL and `OAUTH_CLIENT_SECRET` the user's password.
- **F20 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:50`: `./gradlew test -DauthMode=oauth` silently runs without OAuth, because `authMode` isn't forwarded to the test JVM.
- **F21 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:18`: No test checks that the driver wipes the provider's token array.
- **F22 minor** `docs/content/documentation/use.md:544`: No test checks which wins when both `oauthToken` and a provider are set.
- **F23 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`: No test checks that a connection with an `http` issuer is rejected.
- **F24 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371`: The provider failure paths (unloadable class, null or empty token) have no test.
- **F25 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085`: No test covers the choice between OAUTHBEARER and SCRAM, or the error when neither works.
- **F26 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174`: `requireAuthForbidsOAuth` can't tell the `requireAuth` rejection from other rejections.
- **F27 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: The new SASL CONTINUE and FINAL protocol-violation branches have no test.
- **F28 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:40`: There is no misplaced `=` or non-ASCII case, so a looser token pattern passes every test.
- **F29 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250`: `readMechanisms` ignores the message length, so a server can grow the list without bound before authentication.
- **F40 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1093`: Refusal messages are composed separately at 46 places, and several drop the cause or name no usable remedy.
- **F42 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:73`: The `requireAuth` rejection names neither the method the server asked for nor the configured value.
- **F43 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:346`: A malformed `https` issuer URL is reported as `must use HTTPS`, with the insecure override as the only way out.
- **F44 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386`: A runtime exception from a token provider is reported as `Something unusual has occurred ... Please report this exception`.

**Nit**
- **F30 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55`: No test covers the moved `channelBinding=require` check against a server without `-PLUS`.
- **F32 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30`: The class is public only so tests in other packages can reach it.
- **F33 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:115`: A test pins the whole translatable error message.
- **F34 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108`: Test names give the setup but not the expected outcome.
- **F35 nit** `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46`: An empty token is reported as "oauthToken system property not set".
- **F36 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:468`: The comment about tests "excluded with TLS" can't be understood from the comment or the code.
- **F37 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:78`: The Javadoc says the method "parses" the error payload, but it only logs it and replies.
- **F38 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:134`: Token errors don't name the token's source, and the channel binding error doesn't name `channelBinding=require`.
- **F39 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:417`: `configureOAuthIfNeeded` duplicates `addOAuthProperties`.
- **F49 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:84`: `Invalid SCRAM client initialization` drops the reason.

## Older than this change

- **F41 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:110`: A missing password is reported as `no password was provided by plugin null`. Follow-up issue: not filed.
- **F45 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:78`: A runtime exception from an authentication plugin is reported as a driver bug. Follow-up issue: not filed.
- **F46 minor, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:252`: A failed SSPI continuation step would not be reported as an authentication failure. Follow-up issue: not filed.
- **F47 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:710`: Under `gssEncMode=require`, the reason a GSS authentication failed is dropped. Follow-up issue: not filed.
- **F48 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1046`: The SSPI error tells the user to set `loglevel=2`, which the driver doesn't read. Follow-up issue: not filed.

This is a local review, so there is no tracker to file follow-up issues in.

## Needed to complete the review

- Do `jdbc4.OAuthTest` and the CI `oauth` matrix rows pass against a real PostgreSQL 18 and Keycloak? A failing row would be a further finding.
- Do the OAuth RFCs say what F3 and F19 rely on? Those claims come from memory, so the text could change their severity or drop them.

Nothing was published and the checkout's files are unchanged. The review's worktrees are removed. The ledger has the evidence, proposed fix and acceptance check for each finding.

- Ledger: `/var/tmp/eval-247/tmp/tmp.rJG4w7udGo/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/ledger.md`
- Review data: `/var/tmp/eval-247/tmp/tmp.rJG4w7udGo/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/review.json`
