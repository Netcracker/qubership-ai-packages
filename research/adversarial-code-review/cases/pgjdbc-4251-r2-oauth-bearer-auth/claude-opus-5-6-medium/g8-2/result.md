# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (4 major, 33 minor, 5 nit)
Revision: `15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6`

Not checked:
- **Real login:** no PostgreSQL 18 or Keycloak server was available, so `OAuthTest` was skipped. The driver ran only against a stub server.
- **Docker setup and CI matrix jobs:** neither could run here, so both were checked by reading only.
- **OAuth over GSS encryption:** there was no Kerberos setup, so only the driver's own check ran, with the encryption flags set by hand.
- **Specifications:** the texts of RFC 7628, RFC 6750 and the PostgreSQL 18 protocol documentation could not be read here.

Held until the code is settled: 1 finding (F24, in the ledger)

## Main problems

1. **No test reaches the OAuth login path without a PostgreSQL 18 server (major):** only `OAuthTest` covers these branches, against one server configuration. One fake server that sends `AuthenticationSASL` would make them all testable. Findings F2, F32, F33, F34.
2. **The commit messages do not match the final diff (major):** one pass of rewording fixes them. Findings F3, F4, F24.
3. **The contract of a token provider is not written down (minor):** the docs do not say what the driver passes to a provider, how it creates and calls one, or what it accepts back. Findings F15, F16, F17, F18, F19, F20.
4. **The OAuth test setup is documented only in the launcher script (minor):** the two pages that describe the same setup lack the needed steps. Findings F27, F28.
5. **The RFC citations for the encryption requirement disagree (minor):** the places that state it cite different RFC numbers and sections. Findings F22, F23.
6. **Comments and branches describe issuer discovery, which the driver does not do (minor):** they are left over from a planned exchange. Findings F13, F21, F42.
7. **The tests do not compare driver messages through `GT.tr` (minor):** they compare English text or skip the message. Findings F35, F40.

## Findings

**Major**

- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577`: A token or client secret set through the DataSource setters ends up in the connection URL, so `DatabaseMetaData.getURL()` and the driver's log records expose it.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`: No test fails if the driver stops refusing a plaintext `http` issuer when it connects.
- **F3 major** (commit message): The message of commit 71d1f28 names a property and a `requireAuth` value that do not exist: `oauthAllowUnencrypted` and `oauth-bearer`.
- **F4 major** (commit message): The message of commit 1d557ab says the OAuth tests run in a separate job, but the commit adds an axis to the existing test matrix and runs them in the coverage job.

**Minor**

- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63`: With `sslmode=allow`, OAuth fails on the plaintext attempt and the driver never tries TLS.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214`: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection.
- **F7 minor** `docs/content/documentation/use.md:544-550`: With the default `sslmode=prefer`, the driver sends the bearer token to a server whose certificate it never checked, and the OAuth documentation does not say so.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577`: The data source setters expose the bean properties as `OAuthToken`, `OAuthIssuer`, and so on, so a framework that binds the documented name `oauthToken` finds no such property.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171`: The error for an OAuth server with no token configured does not name the property to set.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62`: The error for an unencrypted connection offers only the insecure override, not the setting that turns encryption on.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87`: The reason the server gives for rejecting a token is only logged at `WARNING`; the exception the caller gets does not carry it.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:132-137`: The errors for a malformed or missing token do not say where the token came from.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1111`: The null-token branches cannot run, and the comment that says they already support discovery is wrong.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30-44`: `OAuthAuthenticator` is public in `org.postgresql.core.v3`, which exports an internal protocol handler; its sibling `ScramAuthenticator` is package-private.
- **F15 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-13`: Neither `OAuthTokenProvider` nor its `use.md` entry says which constructor the class needs or how often the driver creates an instance.
- **F16 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15`: The Javadoc of `OAuthTokenRequest` does not say where its values come from or what `null` means.
- **F17 minor** `pgjdbc/src/main/java/org/postgresql/PGProperty.java:503-517`: The Javadoc of the `oauthClientId`, `oauthClientSecret`, `oauthScope`, and `oauthUsername` properties suggests that the driver requests the token.
- **F18 minor** `docs/content/documentation/use.md:571-572`: The `oauthUsername` entry does not say whose name it is or how it differs from `user`.
- **F19 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-22`: The documentation does not say that `getToken` runs while the server waits for the login, and that the driver sets no time limit for it by default.
- **F20 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:27`: The `@return` of `getToken` allows an empty array and any characters, but the driver rejects both.
- **F21 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1121-1123`: The comment says no authentication request follows a sent token, but a rejected token is answered with one.
- **F22 minor** `.github/workflows/matrix.mjs:359`: The comment on the SSL constraint cites RFC 7632, which is not the OAuth SASL specification.
- **F23 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-67`: Which section of RFC 7628 requires an encrypted channel: §4, as the driver says, or Section 3, as the CI matrix says?
- **F25 minor** `README.md:160-161`: The connection property table still lists the `requireAuth` methods without `oauth`, and has no row for the OAuth properties.
- **F26 minor** `docker/bin/postgres-server:62-69`: The `OAUTH` variable of the test server is interpreted differently in each script: `OAUTH=all` starts no Keycloak, and `OAUTH=off` turns OAuth on.
- **F27 minor** `docker/postgres-server/README.md:22`: `OAUTH=yes docker compose up`, the usage the Docker README documents, configures OAuth but does not start Keycloak.
- **F28 minor** `TESTING.md:56-61`: The guide does not say how to run the OAuth tests, and its copy of the server variables lacks `OAUTH`.
- **F29 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: The build forwards `enable_oauth_tests` to the test JVM but not `authMode`, so `./gradlew test -DauthMode=oauth` runs the suite without OAuth.
- **F30 minor** `docker/postgres-server/scripts/entrypoint.sh:63-65`: The OAuth test setup installs a third-party `.deb` as root from the mutable `latest` release tag, with no checksum, and the coverage job depends on it.
- **F31 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:58-63`: The test kit calls the token endpoint the issuer and the user's password the client secret.
- **F32 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-366`: No test sets both `oauthToken` and `oauthTokenProviderClassName`, so the documented precedence of the token is untested.
- **F33 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386-392`: No test covers what the driver does with the provider's result: refusing a null or empty token, and wiping the array after use.
- **F34 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1090`: No test covers a server that offers both OAUTHBEARER and SCRAM, although the new code chooses between them.
- **F35 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:169-179`: `requireAuthForbidsOAuth` also passes when `requireAuth` is ignored on a connection without TLS.
- **F36 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50`: No test checks that `=` is accepted only at the end of a token.
- **F37 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:214`: The tests that check only the SQLSTATE of a failure do not print the exception, so a mismatch hides what went wrong.

**Nit**

- **F39 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:99-100`: The names of the new unit tests give the input but not the expected outcome.
- **F40 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:198-200`: The OAuth tests compare driver messages with the English text, so they break once these messages are translated.
- **F41 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:97-99`: `connectionUnwrapPGDataSource` no longer connects through `getConnection(user, password)` with credentials that only the arguments carry.
- **F42 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:91`: The Javadoc of `sendDummyResponse` calls the exchange a failed discovery, but the driver sends this reply when a token is rejected.
- **F43 nit** `testkit/src/main/java/org/postgresql/test/TestUtil.java:469`: The comment "Some tests use their own props and are excluded with TLS" does not say what is excluded from what.

## Older than this change

- **F38 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:520-529`: A token provider failure marks a healthy database host as failed and is repeated for every other host in the URL. Follow-up issue: not filed.

This review ran on a local clone, so there is no tracker here to file F38 in.

---

Nothing was published. Your checkout is unchanged, and the worktrees made for this review are removed. The ledger has the evidence, proposed fix and acceptance check for each finding.

Files are in /var/tmp/eval-247/tmp/tmp.jKUh58XjSQ/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287:
- review.json
- ledger.md
