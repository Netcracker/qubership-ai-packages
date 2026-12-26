# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (5 major, 31 minor, 5 nit)
Revision: `15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6`
Held until the code is settled: 1 finding (F21, in the ledger)

## Main problems

1. **The OAuth handshake is tested only on its main paths** (major): only `OAuthTest` drives the handshake, and it needs PostgreSQL 18 and Keycloak. No fake backend covers mechanism selection, refusal, and cleanup. Findings F4, F5, F22, F23, F24.
2. **The commit messages do not describe the change as it is** (major): they were not checked against the final names, CI setup, and behavior. Findings F3, F20, and F21 (held).
3. **The contract of the token provider API is incomplete** (minor): the Javadoc covers wiping the returned array and leaves the rest to be read from the driver's code. Findings F15, F16, F17.
4. **The contributor documentation does not cover the OAuth setup** (minor): the setup is described only in the header of `docker/bin/postgres-server`. Findings F33, F34.

## Findings

**Driver behavior and API**

- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572`: A DataSource puts `oauthToken` and `oauthClientSecret` in its JDBC URL, which `DatabaseMetaData.getURL()` returns and the driver logs.
- **F2 major, question** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53`: Should OAUTHBEARER also require a verified server certificate, given that the default `sslmode=prefer` sends the token to a server with any certificate?
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: `sslmode=allow` cannot connect with OAuth to a server that supports TLS, because the driver's refusal of the plaintext attempt does not trigger the TLS retry.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: The DataSource setters give bean properties named `OAuthToken`, not `oauthToken`, so configuration by the documented name does not find them.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The reason a token was rejected goes only to a WARNING log record, not into the exception the caller gets.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: The error for an unencrypted OAuth connection offers only the insecure override, not TLS, as the remedy.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167`: When the server offers only OAUTHBEARER, the SASL error does not tell the user whether to set a property or upgrade the driver.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133`: Two token errors do not say whether `oauthToken` or a provider supplied the bad value, or which provider class.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102`: The comments say the code already supports an empty token for discovery, but a null token sends nothing and both sides would wait.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:27`: `OAuthAuthenticator` and its constructor are public only so that a test in another package can call them.
- **F39 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: The out-of-order errors say `SASL CONTINUE` and `SASL FINAL`, which are not names of protocol messages.

**Tests**

- **F4 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`: No test checks that a connection attempt with an `http` issuer is refused before the token provider runs.
- **F5 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1108`: No test checks that the driver wipes the array that `OAuthTokenProvider.getToken` returns.
- **F22 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360`: No test checks that `oauthToken` takes precedence over `oauthTokenProviderClassName`.
- **F23 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386`: The new failure branches have no test: an unusable token provider, no configured mechanism, and SASL messages out of order.
- **F24 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085`: No test covers a server that offers both OAUTHBEARER and SCRAM.
- **F25 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41`: There is no case for `=` before the end of a token or for a non-ASCII character.
- **F26 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:170`: `requireAuthForbidsOAuth` passes without the `requireAuth` check when the connection has no TLS.
- **F27 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: No test checks that the OAuth accessors read and write their own property.
- **F28 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197`: Two tests compare a driver message with its English text, although `requireAuthForbidsOAuth` says the text varies by locale.
- **F29 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:96`: `connectionUnwrapPGDataSource` no longer calls `getConnection(user, password)`, and no other test passes credentials to it.
- **F36 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:58`: The test setup calls the token endpoint an issuer and a user's password a client secret.
- **F40 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108`: The test names give the setup but not the expected outcome.
- **F41 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:444`: `configureOAuthIfNeeded` and `addOAuthProperties` repeat the same guards and the same eight settings.

**Documentation, comments, and commit messages**

- **F3 major** commit message of 71d1f28: It names a property (`oauthAllowUnencrypted`) and a `requireAuth` value (`oauth-bearer`) that the driver does not have.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10`: The Javadoc does not say what form the token takes, which constructor the class needs, or how long an instance lives.
- **F16 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:16`: The contract of `getToken` does not say that the server's `authentication_timeout` limits the call, or that the driver sets no limit by default.
- **F17 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10`: "Not yet known" does not tell a provider author when a field is null.
- **F18 minor** `docs/content/documentation/use.md:544`: The `oauth*` entries never say when the driver uses OAuth, which server version it needs, or how a token provider is created.
- **F19 minor** `README.md:160`: The `requireAuth` methods are listed without `oauth`, and the property table has no row for the OAuth properties.
- **F20 minor** commit message of 1d557ab: It says the OAuth tests run in a separate job, but the commit adds a matrix axis and turns the tests on in the existing coverage job.
- **F37 minor** `.github/workflows/matrix.mjs:359`: The comment cites RFC 7632, which is not the OAuth SASL specification; the RFC is 7628.
- **F38 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:90`: `sendDummyResponse` says it completes a failed discovery exchange, but the driver sends it after the server rejects a token.

**Docker, build, and CI**

- **F30 minor** `docker/bin/postgres-server:62`: The scripts read `OAUTH` differently from the other switches and from each other: `off` turns OAuth on, and `on` or `all` leaves Keycloak out.
- **F31 minor** `docker/postgres-server/scripts/entrypoint.sh:63`: The OAuth test setup, and with it the CI coverage job, installs a `.deb` from a moving `latest` release as root without checking its hash.
- **F32 minor, medium confidence** `docker/postgres-server/scripts/entrypoint.sh:57`: The OAuth setup accepts any PostgreSQL from 18 on but always installs the validator built for 18.
- **F33 minor** `docker/postgres-server/README.md:22`: The documented `OAUTH=yes docker compose up` route starts the server without Keycloak.
- **F34 minor** `TESTING.md:59`: The page does not mention `OAUTH` or how to run the OAuth tests.
- **F35 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:53`: `./gradlew test -DauthMode=oauth` runs the suite without OAuth, because the build does not pass `authMode` to the test JVM.
- **F42 nit** `.github/workflows/main.yml:175`: The CI step that prints how to start the server leaves out `OAUTH`.

## Older than this change

- **F7 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212`: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F7 in.

## Needed to complete the review

- **No real OAuth login was run.** There was no PostgreSQL 18 server, Keycloak, or Docker, so `OAuthTest`, the container scripts, and the CI mode that runs all tests over OAuth were only read. A real login could show a defect that reading missed.
- **The specification texts were not available.** Whether RFC 7628, RFC 6750, or the PostgreSQL 18 documentation requires a verified server certificate decides the severity of F2.

The ledger has the evidence, proposed fixes, and acceptance checks for every finding. The checkout is unchanged, and the worktrees created for the review are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.hYyXMges89/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287`:
- review.json
- ledger.md
