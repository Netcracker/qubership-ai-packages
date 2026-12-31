# Review: Add OAuth Bearer authentication support

Result: REQUEST_CHANGES (2 major, 34 minor, 6 nit)
Revision: `15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6`

The two blockers are secrets exposed through `getURL()` (F1) and a `requireAuth` rejection that no test protects (F2). F7 also deserves an early answer: the security reviewer rated it major. I kept the lower rating because the driver already trusts an unverified TLS server with cleartext passwords, but a bearer token sent there can be replayed.

The test suites that ran had no failures, including a full `:postgresql:test` run in `oauth: all` mode. Of the changed lines in `:postgresql`, 179 of 203 are covered, and 33 of 178 mutants survived under a narrowed test set. The GitHub Actions workflow and `matrix.mjs` were not executed, only read.

## Main problems

1. **OAuth selection and failure paths are untested** (major): connection tests mainly cover successful Keycloak logins. F2, F30–F35.
2. **OAuth errors and warnings do not name the setting to change** (minor): F13, F15, F16, F17, F38, F39.
3. **Commit messages do not match the diff** (minor): F27–F29.
4. **The transport check looks only at the socket type** (minor): F7, F8.
5. **OAuth documentation stops at the property list** (minor): F21–F24.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575`: `PGSimpleDataSource.getURL()` embeds `oauthToken` and `oauthClientSecret`, so both reach connection metadata and the driver's logs
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1128`: No test fails if `requireAuth=!scram-sha-256` stops rejecting a SCRAM server
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: `sslmode=allow` cannot connect with OAuth to a TLS-capable server whose `oauth` rule also matches plaintext: the driver refuses the plaintext attempt and never tries TLS
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55`: `channelBinding=require` without TLS now reports that the server offered no channel-binding mechanism instead of that SSL is not in use
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: The DataSource accessors are named `setOAuth*`, so their bean properties are `OAuth*` and a pool that uses the documented name `oauthToken` cannot set them
- **F6 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: `authMode` is not forwarded to test JVMs, so `./gradlew test -DauthMode=oauth` connects with passwords; add it to the forwarded list
- **F7 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53`: Is it intended that the bearer token is sent over TLS to a server whose certificate is never verified (`sslmode=prefer`, the default, or `require`, even with `sslrootcert` set)?
- **F8 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55`: Should OAuth over a channel that is not an `SSLSocket`, such as a Unix-domain socket or an encrypting `socketFactory`, be refused unless the user sets a property documented as never for production?
- **F9 minor** `docker/postgres-server/scripts/entrypoint.sh:63`: The OAuth test server installs an unverified `.deb` as root from a moving `latest` release
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:13`: The `OAuthTokenProvider` contract does not say how the driver creates the provider, how often and on which thread it calls `getToken`, or what bounds that call
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:503`: The descriptions of `oauthClientId`, `oauthClientSecret`, `oauthScope`, `oauthUsername` and `oauthIssuer` do not say that the value only goes to the token provider
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167`: A server that requires OAuth, with no token configured, produces `none of them configured or supported by the driver`, which names nothing to set
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The server's OAuth error result (status, scope, discovery URL) goes only to a WARNING log; the `SQLException` does not carry it
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59`: The unencrypted-connection refusal offers only `oauthAllowUnencryptedConnection=true`, not the fix of turning TLS or GSS on
- **F16 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133`: `Invalid OAuth bearer token format` names neither where the token came from nor what a valid token looks like
- **F17 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387`: `OAuth token provider returned no token` names neither the provider class nor the property that selects it
- **F18 minor** `docs/content/documentation/use.md:552`: `use.md` says a non-HTTPS `oauthIssuer` is rejected at connection time, but with `oauthToken` set the issuer is never checked
- **F19 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102`: The comment says discovery with an empty token is already supported, but with a null token the code sends nothing, so both sides would wait
- **F20 minor** `.github/workflows/matrix.mjs:359`: The matrix comment cites RFC 7632 for the TLS requirement; the OAUTHBEARER specification is RFC 7628
- **F21 minor** `README.md:160`: `README.md` is not updated: the `requireAuth` row omits `oauth`, and the property table has none of the nine `oauth*` properties
- **F22 minor**: `TESTING.md` does not say how to run the new OAuth tests
- **F23 minor** `docs/content/documentation/use.md:544`: No page shows how to set up OAuth authentication or how to write an `OAuthTokenProvider`; the change adds only property entries
- **F24 minor** `docs/content/documentation/use.md:544`: The `channelBinding` and OAuth entries do not say that `channelBinding=require` makes OAuth connections fail
- **F25 minor** `docker/bin/postgres-server:62`: The scripts that read `OAUTH` accept different values: `OAUTH=all docker/bin/postgres-server` starts no Keycloak, while `OAUTH=false` still enables OAuth in the server container
- **F26 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:59`: The test settings call the token endpoint `oauthIssuer` and the user's password `oauthClientSecret`
- **F27 minor**: The `ci:` commit says OAuth tests run in a separate job, but the change adds an `oauth` axis to the existing matrix job
- **F28 minor**: The `docs:` commit names `oauthAllowUnencrypted` and an `oauth-bearer` `requireAuth` method, neither of which exists
- **F29 minor**: The `feat:` commit message says it introduces two options and omits what a user observes: the public plugin types and properties, `requireAuth=oauth`, and the new refusals
- **F30 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1157`: No test fails if the `requireAuth` or no-mechanism error branch changes: `requireAuthForbidsOAuth` passes without the `requireAuth` check
- **F31 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:376`: No test fails if `resolveOAuthToken` stops validating the issuer on the connection path
- **F32 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360`: The documented precedence of `oauthToken` over `oauthTokenProviderClassName` has no test
- **F33 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1112`: No test fails if the driver stops wiping the token array that `OAuthTokenProvider` promises to wipe
- **F34 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371`: The token-provider failure paths (class cannot be loaded, `getToken` returns null or empty) have no test
- **F35 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: The new SASL protocol-violation errors (CONTINUE or FINAL out of order, FINAL during OAuth) have no test
- **F36 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:42`: `BuildTokenMessageTest.invalidToken` has no token with `=` before the end, so the trailing-padding rule is untested
- **F37 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: `oauthToken` set through a `DataSource` has no test
- **F38 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:65`: The unencrypted-OAuth WARNING names neither the setting that allowed it nor the host
- **F39 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:372`: `Unable to load OAuth token provider {0}` does not name the property `oauthTokenProviderClassName` that supplied the class
- **F40 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:468`: The comment `Some tests use their own props and are excluded with TLS` cannot be understood; say that a value the caller set for `oauthAllowUnencryptedConnection` is kept
- **F41 nit, medium confidence**: The change adds OAuth authentication but no `CHANGELOG.md` entry
- **F42 nit, medium confidence** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:198`: New tests assert exact `GT.tr` messages, which will fail under CI's non-English locales once the strings are translated
- **F43 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:100`: Several new test names give only the input or setup, not the expected outcome

## Older than this change

- **F10 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250`: Authentication messages are read without checking their declared length, and the new OAuth challenge read and the moved mechanism-list loop inherit this. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F10 in.

Nothing was published, and the checkout is unchanged. Each finding's evidence, proposed fix and acceptance check is in the ledger. Files are in `/var/tmp/eval-247/tmp/tmp.jLh8MfKyYJ/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/`:
- `ledger.md`
- `review.json`
