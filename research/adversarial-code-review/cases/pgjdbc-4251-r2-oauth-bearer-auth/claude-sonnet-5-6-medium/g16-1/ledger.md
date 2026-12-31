# Review ledger: Add OAuth Bearer authentication support

15df70efac3cd70419e42f4e75307c6bfe5a9f06..71d1f287c7dd94e75038246fe3a8e47c8c61ead6 · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (2 major, 34 minor, 6 nit)
Axes run: correctness (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), security (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 182 of 1602 lines (11%), scanned only: 0, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), telemetry (run again alone because the group-2 coverage lacked the checklist section, profile medium; not read: 16 of 814 lines (2%), scanned only: 0, shards/unread.md; not in the read-gap pass), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), problem-fit (group-2, profile medium), result-fidelity (group-2, profile medium), simplicity (group-2, profile medium; not read: 367 of 814 lines (45%), scanned only: 0, shards/unread.md; not in the read-gap pass), concurrency-lifecycle (group-2, profile medium; not read: 418 of 814 lines (51%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (diff coverage 179/203 changed lines and 78/102 branches in :postgresql; diff mutation 115 killed, 33 survived, 30 unreached of 178); skipped: performance (no changed code runs per request, per item, or in a hot loop; the change touches connection setup only), helm-charts (no Helm chart in the change), agent-instructions (no instruction or decision-record file changed); failed: none

## Class C2: OAuth selection and failure paths are untested

Root cause: Connection-level tests cover mainly successful Keycloak logins; no test drives the enforcement and failure branches, for example through a scripted backend.

### F2 major: No test fails if `requireAuth=!scram-sha-256` stops rejecting a SCRAM server (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1128-1129` · Confidence: high

- Problem: The change moved SCRAM's requireAuth enforcement from an unconditional `checkAuth` into this mechanism-selection condition. If the clause is lost, a client that forbids SCRAM authenticates with SCRAM and the suite stays green.
- Evidence:
  - fact: Diff mutation run, `ConnectionFactoryImpl.java:1129`: `survived: removed conditional - replaced equality check with true`, reached by 58 tests.
  - fact: `RequireAuthTest` forbids SCRAM only in `!password,!scram-sha-256` for the user `pword`, which does not authenticate with SCRAM; its other SCRAM cases allow it.
- Proposed solution: Add a case that connects as a SCRAM user with `requireAuth=!scram-sha-256` (and one with `requireAuth=md5`) and asserts the requireAuth rejection.
- Retest: A test connecting to a scram-sha-256 account with `requireAuth=!scram-sha-256` and with `requireAuth=password` expects the requireAuth rejection, and fails when the `isAllowed(..., SCRAM_SHA_256)` clause is removed.

### F30 minor: No test fails if the requireAuth or no-mechanism error branch changes: `requireAuthForbidsOAuth` passes without the requireAuth check (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1157-1172` · Confidence: high

- Problem: The test asserts only SQLState 08004, which the generic fallback also uses, and no test connects to an OAuth account with no OAuth settings.
- Evidence:
  - fact: Removing `AuthMethod.checkAuth(authMethods, AuthMethod.OAUTH)` leaves `OAuthTest` green (run with several mutants applied together: 55 completed, 0 failed).
  - fact: Diff coverage lists lines 1165 and 1167-1168 as not executed.
- Proposed solution: Assert which rejection `requireAuthForbidsOAuth` gets (for example that the message contains `requireAuth`), and add a case with neither `oauthToken` nor `oauthTokenProviderClassName`.
- Retest: `requireAuthForbidsOAuth` fails when the `checkAuth(..., OAUTH)` call is removed, and a test with no OAuth settings against an OAuth account asserts the fallback error.

### F31 minor: No test fails if `resolveOAuthToken` stops validating the issuer on the connection path (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:376-377` · Confidence: high

- Problem: `ValidateOAuthIssuerTest` calls `validateOAuthIssuer` directly, so the documented HTTPS requirement could be disconnected unnoticed.
- Evidence:
  - fact: Diff mutation run, line 377: `survived: removed call to ...::validateOAuthIssuer`; the only connection with a provider, `OAuthTest.tokenProvider`, sets `oauthAllowInsecureIssuer=true`.
- Proposed solution: Add a connection case with a token provider, an `http://` issuer and `oauthAllowInsecureIssuer` unset.
- Retest: Opening a connection with a provider and `oauthIssuer=http://...` fails with the HTTPS error before `getToken` is called; the test fails when the call is removed.

### F32 minor: The documented precedence of `oauthToken` over `oauthTokenProviderClassName` has no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-366` · Confidence: high

- Evidence:
  - fact: `use.md:546` says `Takes precedence over oauthTokenProviderClassName.`; making a configured provider override `oauthToken`, together with other mutants, left the OAuth, requireAuth and SCRAM tests green (55 completed, 0 failed).
- Proposed solution: Add a case with a valid `oauthToken` and a provider that would fail if called.
- Retest: A connection with both set, where the provider class throws or does not exist, succeeds, and fails when the provider is consulted first.

### F33 minor: No test fails if the driver stops wiping the token array that `OAuthTokenProvider` promises to wipe (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1112-1117` · Confidence: high

- Evidence:
  - fact: Diff mutation run: `removed call to java/util/Arrays::fill` survived at `ConnectionFactoryImpl.java:1115`.
- Proposed solution: Use a provider that keeps a reference to the array it returned, and assert it is all zeros after the connection, on success and on a rejected token.
- Retest: Such a test fails when the `Arrays.fill` call is removed.

### F34 minor: The token-provider failure paths (class cannot be loaded, `getToken` returns null or empty) have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371-390` · Confidence: high

- Problem: These are the errors a user with a faulty provider sees.
- Evidence:
  - fact: Diff coverage: lines 371-373 and 388-389 not executed; both conditions on line 387 survived mutation.
- Proposed solution: Add one case each: an unknown class name, a provider returning null, a provider returning an empty array.
- Retest: Each of the three inputs has a test asserting the SQLState and the error.

### F35 minor: The new SASL protocol-violation errors (CONTINUE or FINAL out of order, FINAL during OAuth) have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1202` · Confidence: high

- Problem: They are reachable only from a misbehaving server, so a scripted backend is needed to show the driver fails with them.
- Evidence:
  - fact: Diff coverage: lines 1184-1185, 1196-1197 and 1200-1201 not executed.
- Retest: A scripted server sending each out-of-order message gets SQLState 08P01.

## Findings without a class

### F1 major: PGSimpleDataSource.getURL() embeds oauthToken and oauthClientSecret, so both reach connection metadata and the driver's logs (security)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575-1577` · Confidence: high

- Problem: The data source connects through this URL, so DatabaseMetaData.getURL() and the FINE log records carry the live token and client secret to whoever reads logs or diagnostics. The password is kept out of this URL.
- Evidence:
  - fact: `setOAuthToken` and `setOAuthClientSecret` store into `properties`, and `BaseDataSource.getUrl()` appends every present `PGProperty` to the query string; `password` is a separate field.
  - fact: `getConnection` calls `DriverManager.getConnection(getUrl(), user, password)` and logs `getUrl()` at FINE (`BaseDataSource.java:99-107`).
  - fact: `sslpassword` is also a property and is already appended this way; the two OAuth secrets are new with this change.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPassword("pw");
  ds.setOAuthToken("SECRET.token");
  ds.setOAuthClientSecret("CSECRET");
  ds.getURL();
  // current:  jdbc:postgresql://localhost/?oauthClientSecret=CSECRET&oauthToken=SECRET.token
  // expected: neither value appears
  ```

- Proposed solution: Leave the two secrets out of the generated URL. getConnection() builds its connection from that URL, so it then has to pass them to the driver another way (for example as connection properties), and JNDI references must keep them.
- Retest: For a data source with oauthToken and oauthClientSecret set, getURL(), conn.getMetaData().getURL() and the driver's log records contain neither value, and getConnection() still authenticates with them.

### F3 minor: `sslmode=allow` cannot connect with OAuth to a TLS-capable server whose `oauth` rule also matches plaintext: the driver refuses the plaintext attempt and never tries TLS (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: `allow` retries over TLS only on SQLState 28000. The new refusal uses 08004, so the connection fails although the server offers TLS, while `sslmode=prefer` works against the same server.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:451-453` calls `tryConnectWithSsl` only for `INVALID_AUTHORIZATION_SPECIFICATION`; `checkTransportEncryption` throws `PSQLState.CONNECTION_REJECTED`.
  - fact: Run against PostgreSQL 18 with SSL on and `host all testoauth all oauth`: `sslmode=prefer` connects, `sslmode=allow` fails with 08004 `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS)`.
- Reproducer:

  ```java
  p.setProperty("user", "testoauth");
  p.setProperty("oauthToken", token);
  p.setProperty("sslmode", "allow");
  // server: ssl=on, pg_hba: host all testoauth all oauth ...
  DriverManager.getConnection(url, p);
  // current:  SQLState 08004, requires an encrypted connection
  // expected: connects over TLS, as sslmode=prefer does
  ```

- Proposed solution: Under `sslmode=allow`, a refusal because the transport is plaintext should lead to the TLS attempt, as a server-side rejection of the plaintext connection does. The token must still not be sent over plaintext.
- Retest: With SSL enabled and a `host` oauth rule, a valid token connects over TLS with `sslmode=allow` and oauthAllowUnencryptedConnection unset, whether it comes from oauthToken or from oauthTokenProviderClassName.

### F4 minor: `channelBinding=require` without TLS now reports that the server offered no channel-binding mechanism instead of that SSL is not in use (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: A server offers `SCRAM-SHA-256-PLUS` only over TLS, so on a plaintext connection the now-earlier mechanism check fires first and points the user at the server, while the cause is the client connecting without SSL.
- Evidence:
  - fact: At the base, `initializeScramClient` called `getChannelBindingData`, which reports missing SSL, before `advertisedMechanisms`, which held the `-PLUS` check. The head runs the `-PLUS` check first.
  - fact: Run at head with a SCRAM role, `sslmode=disable&channelBinding=require`: `08004 Channel Binding is required, but server did not offer an authentication method that supports channel binding`.
  - fact: With the suggested order, `./gradlew :pgjdbc-mockito-test:test --tests '*ScramAuthenticatorChannelBindingTest'` passes.
  - inference: The existing test of the no-SSL case passes at head because it hands the constructor a list containing `SCRAM-SHA-256-PLUS`, which a plaintext server does not send.
- Suggestion:

  ```java
        final byte[] cbindData = getChannelBindingData(stream, channelBinding);
        if (channelBinding == ChannelBinding.REQUIRE
            && !mechanisms.stream().anyMatch(m -> m.endsWith("-PLUS"))) {
          throw new PSQLException(
              GT.tr("Channel Binding is required, but server did not offer an "
                  + "authentication method that supports channel binding"),
              PSQLState.CONNECTION_REJECTED);
        }
  ```

- Retest: With channelBinding=require on a plaintext socket and a server list of only SCRAM-SHA-256, the error says SSL is not in use.

### F5 minor: The DataSource accessors are named `setOAuth*`, so their bean properties are `OAuth*` and a pool that uses the documented name `oauthToken` cannot set them (correctness,formats)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: This holds for all nine OAuth properties, and the names become hard to change once released.
- Evidence:
  - fact: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists `OAuthToken`, `OAuthIssuer`, `OAuthClientId` and the six others with a capital `OA`.
  - fact: With HikariCP 7.0.2, `dataSourceClassName=org.postgresql.ds.PGSimpleDataSource` plus `addDataSourceProperty("oauthToken", "abc")` throws `Property oauthToken does not exist on target class`.
  - fact: `PGPropertyTest.dataSourceProperties` indexes descriptors with `String.CASE_INSENSITIVE_ORDER`, so it does not catch the difference.
- Reproducer:

  ```java
  HikariConfig c = new HikariConfig();
  c.setDataSourceClassName("org.postgresql.ds.PGSimpleDataSource");
  c.addDataSourceProperty("oauthToken", "abc");
  new HikariDataSource(c);
  // current:  Property oauthToken does not exist on target class
  // expected: the property is applied
  ```

- Proposed solution: Name the accessors so that the bean property matches the connection property exactly (`getOauthToken`/`setOauthToken` and so on), and update the callers in `TestUtil`.
- Retest: For each oauth* PGProperty, Introspector lists a read-write property with exactly that name, case included.

### F6 minor: `authMode` is not forwarded to test JVMs, so `./gradlew test -DauthMode=oauth` connects with passwords; add it to the forwarded list (correctness,change-reach)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: Against an `OAUTH=all` server most tests then fail. CI works only because it passes the flag through `_JAVA_OPTIONS`.
- Evidence:
  - fact: The list forwards `enable_oauth_tests` but not `authMode`; `TestUtil.isOAuthMode()` reads `System.getProperty("authMode")`, and `main.yml` sets `_JAVA_OPTIONS: ${{ matrix.extraJvmArgs }}`.
  - fact: `./gradlew :postgresql:test -Denable_oauth_tests=true -DauthMode=oauth` against an OAUTH=all server: 6944 completed, 5565 failed; with the flags in `_JAVA_OPTIONS`: 19244 completed, 0 failed.
- Suggestion:

  ```text
          "enable_oauth_tests", "authMode")) {
  ```

- Retest: `./gradlew :postgresql:test -Denable_oauth_tests=true -DauthMode=oauth` without _JAVA_OPTIONS gives `TestUtil.isOAuthMode() == true` in the test JVM.

### F9 minor: The OAuth test server installs a `.deb` as root from a moving `latest` release, unverified (security,reliability,telemetry)

`docker/postgres-server/scripts/entrypoint.sh:63-65` · Confidence: high

- Problem: Whoever can replace the asset runs code as root in the database container, in CI and on developer machines; an upstream rebuild or outage changes or fails OAuth jobs, the coverage job included, with no commit here. `wget -q` also prints nothing when the download fails, so the log ends at `Installing pg_oidc_validator for OAuth testing...`.
- Evidence:
  - fact: `entrypoint.sh:63-65` downloads `.../releases/download/latest/pg-oidc-validator-pgdg18.deb` with `wget -q` and runs `apt-get install -y` on it under `set -euo pipefail`, with no checksum or signature check.
  - fact: `matrix.mjs` pins the coverage row to `oauth: {value: 'smoke'}`, and `docker-compose.yml` calls the validator builds nightly.
- Proposed solution: Pin an immutable version and verify its SHA-256 before installing (if only the moving nightly asset is published, host or build a fixed copy), and use `wget -nv` so that a failed download is reported.
- Retest: The download names an immutable version, the install fails when the checksum differs from the one in the repository, and a missing asset leaves the URL and HTTP error in the container log.

### F11 minor: The `OAuthTokenProvider` contract does not say how the driver creates the provider, how often and on which thread it calls `getToken`, or what bounds that call (naive-reader,reliability,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:13-30` · Confidence: high

- Problem: A token cached in an instance field is never reused, a static cache needs thread safety, and a resource held by the instance is never closed. A provider slower than the server's `authentication_timeout` gets only `The connection attempt failed.`, and one that hangs blocks `getConnection` unless `loginTimeout` is set.
- Evidence:
  - fact: `resolveOAuthToken` calls `ObjectFactory.instantiate` on every attempt, calls `getToken` once and keeps no reference; it runs after AuthenticationSASL has arrived.
  - fact: Against a fake server rejecting the token under the default sslmode, one `getConnection` called the provider twice, on two instances.
  - fact: Fake server: `connectTimeout=1&socketTimeout=1` did not cut off a 4 s provider; with the server closing after 2 s the result was `08001 The connection attempt failed.` (EOFException); `loginTimeout=2` interrupted the worker.
  - fact: `OAuthTokenRequest.java:13` says `Any field may be null or empty when the corresponding information is not yet known.`, which reads as if a later call could supply it.
- Proposed solution: Document on the interface: the accepted public constructors (`(Properties)` or no-argument); a new, never closed instance per authentication attempt, including an sslmode retry; concurrent calls from concurrent connections; that `getToken` runs within `authentication_timeout`, that `connectTimeout` and `socketTimeout` do not bound it, and that the provider needs its own timeouts. In `OAuthTokenRequest`, say that each getter returns the matching `oauth*` property, null when unset (`getUsername()` is `oauthUsername`, not the database user).
- Retest: The Javadoc of the two types answers: which constructor, instance lifetime, concurrency, the time budget and which settings bound the call, and which property each getter returns.

### F12 minor: The descriptions of `oauthClientId`, `oauthClientSecret`, `oauthScope`, `oauthUsername` and `oauthIssuer` do not say that the value only goes to the token provider (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:503-509` · Confidence: high

- Problem: A user of libpq or of a JDBC tool that shows these descriptions expects the driver to fetch a token with them; without `oauthTokenProviderClassName` they are silently unused.
- Evidence:
  - fact: The runtime descriptions are `OAuth client ID.`, `OAuth client secret.`, `OAuth token scope.`, `OAuth username.`, `OAuth issuer URL.`; the Javadoc of client ID, client secret and username speaks of `the token request` (`PGProperty.java:503-560`).
  - fact: `resolveOAuthToken` only copies these values into `OAuthTokenRequest`, apart from the HTTPS check of the issuer.
- Proposed solution: Use these descriptions, and align the Javadoc of the five constants:
  - `OAuth client ID, passed to the oauthTokenProviderClassName implementation. The driver does not use it itself.`
  - `OAuth client secret, passed to the oauthTokenProviderClassName implementation. The driver does not use it itself.`
  - `OAuth token scope, passed to the oauthTokenProviderClassName implementation. The driver does not use it itself.`
  - `OAuth username, passed to the oauthTokenProviderClassName implementation. It is not the database user.`
  - `OAuth issuer URL, passed to the oauthTokenProviderClassName implementation. The driver does not contact it and only checks that it uses HTTPS (see oauthAllowInsecureIssuer).`
- Retest: The five `PGProperty` descriptions name the token provider as the consumer.

### F14 minor: The server's OAuth error result (status, scope, discovery URL) goes only to a WARNING log; the `SQLException` does not carry it (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-86` · Confidence: high

- Problem: An application that reports only the exception cannot tell which scope or issuer the server expects, and each rejected attempt also writes a WARNING that names no host or user.
- Evidence:
  - fact: `handleAuthenticationSASLContinue` logs `Server rejected OAuth bearer token: {0}` at WARNING, sends the dummy response, and keeps nothing; the exception is built from the server's ErrorResponse alone.
  - fact: The server's challenge carries `status`, `openid-configuration` and `scope` (`src/backend/libpq/auth-oauth.c`, `generate_error_response`, REL_18_STABLE).
- Proposed solution: Carry the challenge into the exception raised for the following ErrorResponse, keep the server's SQLState, and lower the log record to FINE (`OAuthTest.invalidToken` asserts the exact message and needs updating). The user would see:
  `FATAL: OAuth bearer authentication failed for user "testoauth"`
  `The server rejected the token (status invalid_token). Use a token with scope "pgjdbc" from the issuer described at http://keycloak:8080/realms/pgjdbc/.well-known/openid-configuration.`
- Retest: Connecting with a token the server rejects throws an exception whose message contains the scope and the openid-configuration URL, and no WARNING record duplicates it.

### F18 minor: `use.md` says a non-HTTPS `oauthIssuer` is rejected at connection time, but with `oauthToken` set the issuer is never checked (comments,docs-pages)

`docs/content/documentation/use.md:552-560` · Confidence: high

- Problem: The check runs only on the token-provider path.
- Evidence:
  - fact: `resolveOAuthToken` returns the static token at line 362, before `validateOAuthIssuer(info)` at line 377.
  - fact: `oauthToken=abc&oauthIssuer=http://i` against a stub server sends the token and reports only the server's failure.
- Proposed solution: Say that the check applies when `oauthTokenProviderClassName` supplies the token, or validate the issuer on every OAuth path.
- Retest: Either `oauthToken` with an `http` issuer fails with the HTTPS error, or the page states that the check applies to the provider path only.

### F19 minor: The comment says discovery with an empty token is already supported, but with a null token the code sends nothing, so both sides would wait (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1126` · Confidence: high

- Problem: A maintainer adding discovery would trust the comment and return null from `resolveOAuthToken`. The three null checks describe a second protocol path that never runs.
- Evidence:
  - fact: `handleAuthenticationSASL` is called only when `oauthToken != null` (lines 1109-1111), the only send on this path.
  - fact: `oauthOffered` requires `isOAuthConfigured(info)`, which tests the same two properties `resolveOAuthToken` reads, and the provider branch throws on a null or empty token, so null cannot occur here.
- Proposed solution: Make `resolveOAuthToken` return a non-null token or throw, send it and mark authentication finished unconditionally, and drop both discovery comments.
- Retest: No comment claims discovery support that a null token does not get: either the null branches are gone, or a test shows a null token producing a SASLInitialResponse with an empty auth value.

### F20 minor: The matrix comment cites RFC 7632 for the TLS requirement; the OAUTHBEARER specification is RFC 7628 (comments)

`.github/workflows/matrix.mjs:359` · Confidence: high

- Evidence:
  - fact: `matrix.mjs:359`: `// OAuth requires SSL according to RFC 7632 Section 3.`; the driver sources cite RFC 7628 for the same rule.
- Suggestion:

  ```text
  // OAuth requires SSL according to RFC 7628.
  ```

- Retest: The comment cites RFC 7628.

### F25 minor: The scripts that read `OAUTH` accept different values: `OAUTH=all docker/bin/postgres-server` starts no Keycloak, while `OAUTH=false` still enables OAuth in the server container (formats)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: A typo or `false` turns OAuth on inside the container, and `all` points its HBA rules at a Keycloak that is not running.
- Evidence:
  - fact: `docker/bin/postgres-server:62` tests `= "yes"`; `entrypoint.sh:57` and `post-startup.sh` test `!= "no"`; `entrypoint.sh` also tests `= "all"`.
  - fact: The README documents `OAUTH=yes|no`, `matrix.mjs` passes `no`, `smoke`, `all`, and `docker-compose.yml` puts `keycloak` behind `profiles: [oauth]` with `required: false`.
- Proposed solution: Accept one closed set of values (`no`, `yes`/`smoke`, `all`) in the script and the entrypoint, reject anything else, and document the set, including that plain `docker compose` also needs `COMPOSE_PROFILES=oauth`.
- Retest: `OAUTH=all docker/bin/postgres-server` starts Keycloak, and `OAUTH=false` either leaves OAuth off or stops with an error naming `OAUTH`.

### F26 minor: The test settings call the token endpoint `oauthIssuer` and the user's password `oauthClientSecret` (vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:59-61` · Confidence: high

- Problem: OAuth defines both differently (issuer identifier, RFC 8414; client password, RFC 6749). `OAuthTestTokenProvider` is the only provider example in the repository, so a reader copies this meaning, and no test passes an issuer URL through the property.
- Evidence:
  - fact: `TestUtil.java:59`: `OAUTH_ISSUER = "http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token"`; line 61: `OAUTH_CLIENT_SECRET = "testoidc-password"`, the password of user `testoauth` in `realm.json`.
  - fact: `OAuthTestTokenProvider.java:58` sends `"&password=" + ... request.getClientSecret()` and line 62 posts to `request.getIssuer()`.
  - fact: `libpq.sgml`, `oauth_client_secret`: `The client password, if any, to use when contacting the OAuth authorization server.`
- Proposed solution: Pass the realm issuer URL as `oauthIssuer` and derive the token endpoint in the provider; give the user's password its own test setting.
- Retest: `oauthIssuer` in the tests is the issuer identifier, and `oauthClientSecret` is never sent as a user password.

### F36 minor: `BuildTokenMessageTest.invalidToken` has no token with `=` before the end, so the trailing-padding rule is untested (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:42-52` · Confidence: high

- Problem: A pattern that allows `=` anywhere passes every case.
- Evidence:
  - fact: The valid token ends in one `=`, and none of the eight invalid values contains `=`; the pattern is `[A-Za-z0-9._~+/-]+=*`.
- Reproducer:

  ```java
  "ab=cd",  // add to invalidToken: rejected today, untested
  "=",      // add to invalidToken: rejected today, untested
  ```

- Retest: `ab=cd` and `=` are rejected by a test that fails for `[A-Za-z0-9._~+/=-]+`.

### F37 minor: `oauthToken` set through a `DataSource` has no test (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: A getter or setter bound to the wrong property would break DataSource users unnoticed.
- Evidence:
  - fact: Diff mutation run: `getOAuthToken` and `setOAuthToken` are not reached by the targeted tests; `PGPropertyTest.dataSourceProperties` only writes back the unset value it reads.
- Proposed solution: Add a round trip: set a value, read it through the getter and through `getProperty("oauthToken")`.
- Retest: A test fails when `setOAuthToken` stores nothing or stores under another key.

### F40 nit: The comment `Some tests use their own props and are excluded with TLS` cannot be understood; say that a value the caller set for `oauthAllowUnencryptedConnection` is kept (naive-reader)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:468-469` · Confidence: high

- Evidence:
  - fact: `TestUtil.java:470-472` sets the property to `true` only when the caller did not set it.
- Retest: The comment states that a caller's value is kept.

### F41 nit: The change adds OAuth authentication but no `CHANGELOG.md` entry (change-description,docs-pages)

no line · Confidence: medium

- Evidence:
  - fact: The top section of `CHANGELOG.md` is the released 42.7.13 and lists features with their new properties; `CONTRIBUTING.md` says release notes are created manually, so the author may not be expected to add one.
- Retest: An entry names OAUTHBEARER support and its properties, or a maintainer states entries are written at release.

### F42 nit: New tests assert exact `GT.tr` messages, which will fail under CI's non-English locales once the strings are translated (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:198-200` · Confidence: medium

- Evidence:
  - fact: `OAuthTest.java:178` says `Assert only on the SQL state: the message is localized via GT.tr and varies by JVM locale.`; lines 198-200 compare the channel-binding message, and `OAuthAuthenticatorTest.java:115-116` compares the whole encryption message.
  - inference: The new strings have no translations yet, so the assertions pass today.
- Proposed solution: Assert the SQLState plus an untranslatable part such as a property name, or pin the locale.
- Retest: The tests pass with a translation catalog that translates these two strings.

### F43 nit: Several new test names give only the input or setup, not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:100` · Confidence: high

- Problem: A failure line such as `gssWithoutEncryptionRequirement` or `nullToken` does not say what broke.
- Evidence:
  - fact: `validToken`, `nullToken`, `emptyToken`, `invalidToken`, `tlsWithEncryptionRequirement`, `gssWithoutEncryptionRequirement`, `unencryptedWithEncryptionRequirement`, `staticToken`, `tokenProvider`.
- Proposed solution: Name the outcome, for example `unencryptedConnectionIsRefusedByDefault`.
- Retest: Each listed name states its expected outcome.

## Class C1: OAuth errors and warnings do not name the setting to change

Root cause: The new messages state the failure without the connection property that caused it or that fixes it.

### F13 minor: A server that requires OAuth, with no token configured, produces `none of them configured or supported by the driver`, which names nothing to set (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: The user cannot tell whether the driver lacks OAUTHBEARER or only lacks a setting. The general sentence also lacks its verb.
- Evidence:
  - fact: `oauthOffered` is false when `isOAuthConfigured(info)` is false, so this case falls through to the generic message.
  - fact: Against a server offering only OAUTHBEARER with no OAuth property set: `08004 The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
- Proposed solution: For an offered OAUTHBEARER with no token source, render:
  `The server requested OAuth authentication (SASL mechanism OAUTHBEARER), but no token is configured. Set oauthToken or oauthTokenProviderClassName.`
  Otherwise keep the general message as `The server requested SASL authentication with mechanisms [X], but none of them is configured or supported by the driver.`
- Retest: Connecting with no oauth property to a server requiring oauth yields a message naming oauthToken and oauthTokenProviderClassName.

### F15 minor: The unencrypted-connection refusal offers only `oauthAllowUnencryptedConnection=true`, not the fix of turning TLS or GSS on (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62` · Confidence: high

- Problem: A user whose connection is plaintext because of `sslmode=disable` or `allow`, or because `prefer` fell back, is steered to sending the token in cleartext.
- Evidence:
  - fact: The message is `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).`
- Proposed solution: Render (`OAuthAuthenticatorTest` asserts the exact text and needs updating):
  `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set sslmode=require or stricter, and enable SSL on the server if it is off. For testing only, oauthAllowUnencryptedConnection=true sends the token unencrypted.`
- Retest: Connecting with sslmode=disable and a token yields a message that names a setting that encrypts the connection, ahead of the testing override.

### F16 minor: `Invalid OAuth bearer token format` names neither where the token came from nor what a valid token looks like (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133-136` · Confidence: high

- Problem: The usual mistakes (a trailing newline read from a file, a leading `Bearer `, surrounding quotes) stay invisible.
- Evidence:
  - fact: The message is `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.`; the accepted form is `[A-Za-z0-9._~+/-]+=*` (`OAuthAuthenticator.java:40`).
  - fact: The token comes from `oauthToken` or from the provider class.
- Proposed solution: Name the source and the accepted form without echoing the token. For `oauthToken`:
  `Invalid OAuth bearer token from oauthToken: a token may contain only ASCII letters, digits, and the characters - . _ ~ + /, and may end with = characters (RFC 6750 §2.1). Remove any "Bearer " prefix, quotes, spaces, or line breaks.`
  For a provider, replace `from oauthToken` with `from the provider com.example.MyProvider (oauthTokenProviderClassName)`.
- Retest: `oauthToken="Bearer abc"`, and a provider returning `abc\n`, each give a message naming its own source and the accepted characters, without the token.

### F17 minor: `OAuth token provider returned no token` names neither the provider class nor the property that selects it (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387-390` · Confidence: high

- Evidence:
  - fact: The message at `ConnectionFactoryImpl.java:389` takes no parameter, although `providerClassName` is in scope.
- Proposed solution: Render:
  `OAuth token provider com.example.MyProvider (oauthTokenProviderClassName) returned a null or empty token. Its getToken method must return the token or throw PSQLException.`
- Retest: A provider returning null gives a message containing its class name and `oauthTokenProviderClassName`.

### F38 nit: The unencrypted-OAuth WARNING names neither the setting that allowed it nor the host (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:65-67` · Confidence: high

- Problem: It repeats on every such connection, and a reader of an application log cannot tell which data source to fix.
- Evidence:
  - fact: The record is `OAUTHBEARER is being used over an unencrypted connection. This violates RFC 7628 §4. DO NOT USE THIS CONFIGURATION IN PRODUCTION!`, with no parameters.
- Proposed solution: For example (the tests match the current text and need updating):
  `Sending an OAuth bearer token to db.example.com:5432 over an unencrypted connection because oauthAllowUnencryptedConnection=true (RFC 7628 §4 requires TLS or GSS). Use this setting only for testing.`
- Retest: The WARNING record contains `oauthAllowUnencryptedConnection` and the host and port.

### F39 nit: `Unable to load OAuth token provider {0}` does not name the property `oauthTokenProviderClassName` that supplied the class (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:372-374` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:372-374` passes only the class name and chains the cause.
- Proposed solution: Render:
  `Unable to load OAuth token provider com.example.MyProvider named by oauthTokenProviderClassName. Check that the class is on the classpath, implements org.postgresql.plugin.OAuthTokenProvider, and has a public constructor that takes Properties or no arguments.`
- Retest: Setting oauthTokenProviderClassName to a missing class gives a message that names the property.

## Class C3: Commit messages do not match the diff

Root cause: The commit messages were not checked against the final names and changes.

### F27 minor: The `ci:` commit says OAuth tests run in a separate job, but the change adds an `oauth` axis to the existing matrix job (change-description,intent-scope)

no line · Confidence: high

- Problem: A maintainer would look for a job that does not exist, and the message hides that `oauth=all` reroutes the general suite and that the coverage row is pinned to `smoke`.
- Evidence:
  - fact: Commit 1d557ab: `ci: add job for OAuth tests run` / `OAuth tests require specific setup, so run them in separate job.`
  - fact: `main.yml` gains only the `COMPOSE_PROFILES` and `OAUTH` env entries; `matrix.mjs` adds `matrix.addAxis({ name: 'oauth', ...`.
- Proposed solution: Reword, for example `ci: add an oauth axis to the test matrix`, with a body naming the `smoke` and `all` modes.
- Retest: The commit message describes a matrix axis and claims no separate job definition.

### F28 minor: The `docs:` commit names `oauthAllowUnencrypted` and an `oauth-bearer` requireAuth method, neither of which exists (change-description,intent-scope)

no line · Confidence: high

- Problem: A reader of `git log` who copies either name gets an ignored property or `Invalid authentication method: oauth-bearer`. The message also lists three of the nine documented properties.
- Evidence:
  - fact: Commit 71d1f28: `Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods.`
  - fact: `AuthMethod.fromString` accepts `oauth`; `PGProperty` defines `oauthAllowUnencryptedConnection`.
- Proposed solution: Use `oauthAllowUnencryptedConnection` and `oauth`, and say that all `oauth*` properties are documented.
- Retest: Every name the commit message gives is one the code accepts.

### F29 minor: The `feat:` commit message says it introduces two options and omits what a user observes: the public plugin types and properties, `requireAuth=oauth`, and the new refusals (change-description)

no line · Confidence: high

- Problem: A reader of `git log` cannot learn that OAuth is refused on an unencrypted connection by default, that a non-HTTPS `oauthIssuer` is refused for a provider, or that `channelBinding=require` is refused with OAuth.
- Evidence:
  - fact: Commit 0895f0f: `Add OAuth berarer authentication support ... Introduce two options for that flow: 1. Static token 2. Token provider interface`. It adds nine `PGProperty` constants, `OAuthTokenProvider`, `OAuthTokenRequest` and `AuthMethod.OAUTH`.
- Proposed solution: Add the user-visible outcomes to the body, and fix the typo `berarer`.
- Retest: The body states the encryption requirement, `requireAuth=oauth` and the public plugin interface.

## Class C4: The transport check looks only at the socket type

Root cause: checkTransportEncryption treats an SSLSocket or GSS stream as the only and sufficient measure of a safe channel.

### F7 minor: Is it intended that the bearer token is sent over TLS to a server whose certificate is never verified (`sslmode=prefer`, the default, or `require`, even with `sslrootcert` set)? (question) (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53-57` · Confidence: medium

- Problem: Whoever answers the connection with a self-signed certificate and offers OAUTHBEARER obtains a token it can replay. This is the trust model the driver has for cleartext passwords; unlike SCRAM, the exchange does not authenticate the server. Neither the `oauthToken` documentation nor the error texts say that `verify-full` is needed.
- Evidence:
  - fact: `checkTransportEncryption` returns when the socket is an `SSLSocket` or GSS-encrypted; nothing looks at `sslmode` or at whether the peer was verified.
  - fact: A run against a fake server with a freshly generated self-signed certificate, connecting with only `user` and `oauthToken`, received `n,,\x01auth=Bearer SECRET.token\x01\x01`.
  - fact: libpq's `fe-auth-oauth.c` (REL_18_STABLE) has no transport encryption check either.
  - fact: `LibPQFactory.java:183-185` installs `NonValidatingTM` whenever `!sslMode.verifyCertificate()`, which is true only for `verify-ca` and `verify-full`; `use.md:152` says that `require`, `allow` and `prefer` "do not check the validity of the certificate or the host name". Unlike libpq, a root certificate does not make `require` verify.
  - fact: Against a fake server with a self-signed certificate for CN=localhost: `sslmode=require` with `sslrootcert` naming an unrelated CA sent `n,,\x01auth=Bearer SECRET.token\x01\x01`; `sslmode=verify-full` with the same `sslrootcert` failed the handshake and sent nothing.
  - fact: Against the same server, `sslmode=verify-full` with `sslfactory=org.postgresql.ssl.NonValidatingFactory` also sent the token.
- To check:

  ```java
  // server: TLS with a self-signed certificate that other.crt did not sign
  p.setProperty("oauthToken", token);
  p.setProperty("sslmode", "require");
  p.setProperty("sslrootcert", "other.crt");
  DriverManager.getConnection(url, p);
  // current:  the server receives auth=Bearer <token>
  // expected, if a verified peer is required: the connection fails and no token is sent
  ```

- Proposed solution: Either require a peer whose certificate chain and host name were both verified (`verify-full` or GSS), with an explicit opt-out, or keep the behaviour and tell users in the OAuth documentation to set `sslmode=verify-full` with the default `sslfactory`. A check of `sslmode` alone does not establish a verified peer: `sslfactory=org.postgresql.ssl.NonValidatingFactory` replaces the certificate validation under `verify-full`, and `verify-ca` skips the host name.
- Retest: The author's answer: verification is required (then a server with an untrusted certificate never receives the token under the default sslmode, or under sslmode=require with or without an sslrootcert that did not sign it), or the trust model is intended (then the OAuth documentation tells users to set sslmode=verify-full).

### F8 minor: Should OAuth over a channel that is not an `SSLSocket`, such as a Unix-domain socket or an encrypting `socketFactory`, be refused unless the user sets a property documented as never for production? (question) (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55-57` · Confidence: medium

- Problem: The check goes by the Java type of the socket. A junixsocket connection to a `local ... oauth` rule, which the server accepts without TLS, and a tunnel or proxy `socketFactory` that encrypts inside its own `Socket` both work only with `oauthAllowUnencryptedConnection=true`, which logs `DO NOT USE THIS CONFIGURATION IN PRODUCTION` on every connection.
- Evidence:
  - fact: The check accepts only `pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()`; `use.md` documents Unix sockets through junixsocket.
  - inference: A junixsocket socket is not an `SSLSocket`, and the server does not offer SSL over a Unix socket, so the refusal applies.
  - fact: libpq's `fe-auth-oauth.c` (REL_18_STABLE) applies no such refusal.
  - fact: A `socketFactory` whose `Socket` subclass delegates to an `SSLSocket`, used with `sslmode=disable`, got `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS)`, and the server received no token.
- To check:

  ```java
  // TunnelFactory returns a Socket that runs TLS inside and is not an SSLSocket
  p.setProperty("oauthToken", token);
  p.setProperty("sslmode", "disable");
  p.setProperty("socketFactory", TunnelFactory.class.getName());
  DriverManager.getConnection(url, p);
  // current: OAUTHBEARER authentication requires an encrypted connection; no token is sent
  ```

- Proposed solution: Decide whether a local socket, and a channel that a custom `socketFactory` encrypts, count as confidential; where one does not, say so in the property's documentation. Exempting Unix-domain sockets alone would still refuse the encrypting `socketFactory`.
- Retest: The author's answer, for both a local socket and a socketFactory that encrypts inside a Socket that is not an SSLSocket: it is accepted without the unsafe flag, or it is refused on purpose and the documentation says that it needs the flag and why.

## Class C5: OAuth documentation stops at the property list

Root cause: The documentation commit added property entries to use.md and did not update the other pages a user or contributor reads.

### F21 minor: `README.md` is not updated: the `requireAuth` row omits `oauth`, and the property table has none of the nine `oauth*` properties (change-reach,docs-pages)

`README.md:160` (outside the diff) · Confidence: high

- Evidence:
  - fact: `README.md:160` lists `Supported: password, md5, gss, sspi, scram-sha-256, none.`; `grep -i oauth README.md` finds nothing.
- Proposed solution: Add `oauth` to the `requireAuth` row and add rows for the OAuth properties, or a short entry that links to `use.md`.
- Retest: The README lists `oauth` for requireAuth and names the OAuth properties.

### F22 minor: `TESTING.md` does not say how to run the new OAuth tests (change-reach,docs-pages)

no line · Confidence: high

- Problem: Without `-Denable_oauth_tests=true` and a PostgreSQL 18 server with Keycloak they are silently skipped.
- Evidence:
  - fact: `TestUtil.assumeOAuthTestsEnabled` reads `enable_oauth_tests`; `TESTING.md` documents the SSL, SCRAM and authentication-plugin tests and has no occurrence of `OAuth`.
- Proposed solution: Add an OAuth section beside the SCRAM one with the server command, the test property, and `authMode=oauth`.
- Retest: `TESTING.md` gives the server setup and system properties that make `OAuthTest` run rather than skip.

### F23 minor: No page shows how to set up OAuth authentication or how to write an `OAuthTokenProvider`; the change adds only property entries (docs-pages)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Problem: A user needs the server side (PostgreSQL 18 with an `oauth` HBA line), the encrypted-connection requirement, and the provider contract.
- Evidence:
  - fact: `use.md:544-577` holds only option entries; `docs/content/documentation` has no other OAuth text.
- Proposed solution: Add a short OAuth section with a provider example and link the property entries to it.
- Retest: A reader of the docs can configure OAuth and implement a provider without reading driver source.

### F24 minor: The `channelBinding` and OAuth entries do not say that `channelBinding=require` makes OAuth connections fail (docs-pages)

`docs/content/documentation/use.md:544-546` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:1093-1097` throws `Channel binding is not supported for OAuth authentication.`; the `channelBinding` entry in `use.md` speaks only of SCRAM.
- Proposed solution: State the interaction in the `channelBinding` entry and in the OAuth text.
- Retest: Both entries name the interaction.

## Older than this change

### F10 minor, pre-existing: Authentication messages are read without checking their declared length, and the new OAuth challenge read and the moved mechanism-list loop inherit this (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250-1256` · Confidence: high

- Problem: Before authentication, a hostile or impersonating server can make the client accumulate mechanism strings until it runs out of memory, or declare a huge or negative AuthenticationSASLContinue length that goes straight to `receiveString`.
- Evidence:
  - fact: `readMechanisms` loops on `receiveString()` until a zero byte and never consults `msgLen`; `AUTH_REQ_SASL_CONTINUE` passes `msgLen - 4 - 4` to `receiveString(length)` with no range check.
  - fact: At the base, `ScramAuthenticator.advertisedMechanisms` has the same loop and `handleAuthenticationSASLContinue` the same unchecked `receiveString(length)`.
  - fact: libpq rejects an AuthenticationRequest with a length below 8 or above 2000 (`src/interfaces/libpq/fe-connect.c`, REL_18_STABLE).
- Proposed solution: In a follow-up: reject an authentication request whose length is out of range before reading its body (libpq allows 8 to 2000), and parse the mechanism list only within that length.
- Retest: A fake server sending AuthenticationSASL whose strings run past the declared length, and one sending AuthenticationSASLContinue with length 0x7fffffff or below 8 during OAuth, each get a PSQLException with a protocol violation at once.
- Disposition: follow_up
- Follow-up: not filed
