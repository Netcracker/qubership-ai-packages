# Review: OAuth Bearer authentication support

Result: REQUEST_CHANGES (3 major, 30 minor, 9 nit)
Revision: `15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6`
Not checked: the OAuth integration tests, the Docker and Keycloak setup and the OAuth CI jobs were read but not run, because no PostgreSQL 18 or Keycloak server was available. Protocol conformance was not checked against the text of RFC 7628, RFC 6750, the PostgreSQL 18 protocol documentation or libpq's OAuth documentation, which were not fetched.

The two code problems to fix before merge are **F1**, where the token and client secret end up in URLs and FINE logs, and **F2**, where the DataSource bean properties have the wrong names. The third major, **F3**, is an incorrect commit message.

## Main problems

1. OAuth errors and warnings do not say what to change (minor): the messages describe protocol state without naming the property, value or provider. Findings F13, F14, F15, F16, F17, F42, F43.
2. `OAuthTokenProvider`'s contract is incomplete (minor): it does not say how the driver creates, calls and waits on an implementation. Findings F18, F19.
3. Connection-time OAuth behavior has no test that runs without a server (minor): helpers are tested in isolation and the rest is left to integration tests. Findings F27, F28, F29, F31.
4. User documentation stops at the option entries (minor): there is no task-level guidance, and other references were not updated. Findings F10, F22, F23, F24.
5. Local OAuth setup does not match what CI sets (minor): the Keycloak compose profile is selected separately from `OAUTH`. Findings F6, F25, F36.
6. The validator package comes from a hard-coded, moving URL (minor): no version is pinned per PostgreSQL major. Findings F8, F9.

## Findings

Short paths below: `core/v3/` is `pgjdbc/src/main/java/org/postgresql/core/v3/`.

- **F1 major** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:539`: `DataSource.getUrl()` carries `oauthToken` and `oauthClientSecret` in clear text, so the driver writes both to FINE logs and returns them from `DatabaseMetaData.getURL()`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575`: The new accessors are named `setOAuth*`, so the JavaBean properties are `OAuthToken`, `OAuthIssuer` and so on, not the `oauthToken`, `oauthIssuer` connection property names.
- **F3 major** commit message of `71d1f28`: It names a property `oauthAllowUnencrypted` and a `requireAuth` method `oauth-bearer`, neither of which exists (they are `oauthAllowUnencryptedConnection` and `oauth`).
- **F4 minor** commit message of `1d557ab`: It says it adds a separate job for the OAuth tests, but it adds an `oauth` axis to the existing test matrix.
- **F5 minor** commit message of `0895f0f`: It does not say under which conditions the driver refuses OAuth authentication.
- **F6 minor** `docker/bin/postgres-server:62`: The script starts Keycloak only for `OAUTH=yes`, while the server enables OAuth for every value but `no`, including CI's `smoke` and `all`.
- **F7 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: `authMode` is not forwarded to the test JVM, so `-DauthMode=oauth` passed to Gradle has no effect on the tests.
- **F8 minor, medium confidence** `docker/postgres-server/scripts/entrypoint.sh:63`: The validator package is fixed to `pgdg18` while OAuth is enabled for every server of version 18 or later, so the OAuth jobs will break when `MAX_PG` moves to 19.
- **F9 minor** `docker/postgres-server/scripts/entrypoint.sh:63`: OAuth server start downloads a `.deb` from a moving GitHub `latest` release with no checksum and installs it as root, including in the CI coverage job.
- **F10 minor** `docs/content/documentation/use.md:544`: With the default `sslmode=prefer` (or `require`), the bearer token goes to a server whose certificate was never verified, and the `oauthToken` documentation does not say so.
- **F11 minor** `core/v3/ScramAuthenticator.java:55`: With `channelBinding=require` and no SSL, the error now says the server offered no channel-binding method instead of saying SSL is not in use.
- **F12 minor** `core/v3/OAuthAuthenticator.java:58`: With `sslmode=allow`, refusing to send a token over plaintext does not trigger the SSL attempt, so the connection fails although TLS is available.
- **F13 minor** `core/v3/OAuthAuthenticator.java:59`: The encryption error names only the insecure override as the remedy, not enabling TLS or GSS.
- **F14 minor** `core/v3/ConnectionFactoryImpl.java:1167`: A server offering only OAUTHBEARER to a connection with no token configured produces an error that names no property to set.
- **F15 minor** `core/v3/OAuthAuthenticator.java:82`: The server's OAuth error result is only logged; the `SQLException` carries none of its status, scope or discovery URL.
- **F16 minor** `core/v3/OAuthAuthenticator.java:134`: `Invalid OAuth bearer token format` names neither where the token came from nor the usual mistake.
- **F17 minor** `core/v3/ConnectionFactoryImpl.java:1093`: `Channel binding is not supported for OAuth authentication.` does not name `channelBinding` or the value to set.
- **F18 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10`: The contract does not say what string `getToken` returns, which constructor is needed, or that a new instance is created for every authentication.
- **F19 minor, medium confidence** `core/v3/ConnectionFactoryImpl.java:1107`: The driver calls `getToken` mid-authentication with no time bound by default, and the contract does not tell implementers to bound it.
- **F20 minor** `core/v3/ConnectionFactoryImpl.java:1102`: A comment says discovery with an empty token is already supported, but a null token sends nothing, an empty provider token is rejected and the null branches are unreachable.
- **F21 minor** `docs/content/documentation/use.md:557`: The docs say a non-HTTPS `oauthIssuer` is rejected at connection time, but the check runs only when a token provider is used.
- **F22 minor** `README.md:160`: The connection-property table lacks the nine `oauth*` properties, and its `requireAuth` row omits `oauth`.
- **F23 minor** `docs/content/documentation/use.md:544`: There is no OAuth section saying what is required, how to write a provider or which errors to expect.
- **F24 minor** `TESTING.md:256`: It does not say how to run the OAuth tests.
- **F25 minor** `docker/postgres-server/README.md:22`: It says `OAUTH=yes` configures OAuth, but `docker compose up` also needs `COMPOSE_PROFILES=oauth`, or Keycloak does not start.
- **F26 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:59`: The test constants use `issuer` for the token endpoint and `client secret` for the user's password.
- **F27 minor** `core/v3/ConnectionFactoryImpl.java:377`: No test checks that a connection applies the HTTPS-issuer rule; the change's tests can all pass with the `validateOAuthIssuer(info)` call deleted.
- **F28 minor** `core/v3/ConnectionFactoryImpl.java:360`: The token provider path has no test for its failures or for `oauthToken` taking precedence over the provider.
- **F29 minor** `core/v3/ConnectionFactoryImpl.java:1108`: No test checks that the driver wipes the token array returned by `OAuthTokenProvider`.
- **F30 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174`: `requireAuthForbidsOAuth` asserts only SQLState 08004, which other refusals also carry.
- **F31 minor** `core/v3/ConnectionFactoryImpl.java:1190`: Other SASL outcomes are untested: no token configured, SASL FINAL during OAuth, and CONTINUE or FINAL out of order.
- **F32 minor** `core/v3/ScramAuthenticator.java:55`: The rejection of `channelBinding=require` when no `-PLUS` mechanism is offered was moved and has no test.
- **F33 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41`: No token has `=` before the end, so a grammar that allows `=` anywhere passes.
- **F34 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:58`: No issuer lacks a scheme or uses a scheme other than `http`, so a check that only rejects `http` passes.
- **F36 nit** `.github/workflows/main.yml:175`: The CI step's printed reproduction command omits `OAUTH` and `COMPOSE_PROFILES`.
- **F37 nit** `.github/workflows/matrix.mjs:359`: A comment cites RFC 7632 for the TLS requirement; the OAUTHBEARER RFC is 7628.
- **F38 nit** `core/v3/OAuthAuthenticator.java:78`: The Javadocs of the error-handling methods say the message is parsed and tie the dummy response to a discovery exchange.
- **F39 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:468`: The comment "Some tests use their own props and are excluded with TLS" does not say what is excluded or why.
- **F40 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:75`: New test names state the input but not the expected outcome.
- **F41 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:417`: `configureOAuthIfNeeded` and `addOAuthProperties` set the same eight OAuth settings in two places, and already differ.
- **F42 nit** `core/v3/ConnectionFactoryImpl.java:389`: `OAuth token provider returned no token` does not name the provider class.
- **F43 nit** `core/v3/OAuthAuthenticator.java:65`: The unencrypted-OAuth warning names neither the host nor the property that allowed it.

## Older than this change

- **F35 minor, medium confidence, pre-existing** `core/v3/ConnectionFactoryImpl.java:1212`: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection. Follow-up issue: not filed.
- **F44 nit, pre-existing** `core/v3/ConnectionFactoryImpl.java:1259`: The `mechanisms.isEmpty()` check in `readMechanisms` can never be true. Follow-up issue: not filed.

This is a local review, so there is no tracker to file these two in.

## Files

Nothing was published, and your checkout is unchanged. The problem, evidence, proposed fix and acceptance check for each finding are in the ledger:

- `/var/tmp/eval-247/tmp/tmp.JEpeNYIJIr/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.JEpeNYIJIr/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/review.json`
