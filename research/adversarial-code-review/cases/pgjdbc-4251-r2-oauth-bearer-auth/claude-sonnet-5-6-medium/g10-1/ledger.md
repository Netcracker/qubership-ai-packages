# Review ledger: feat: add OAuth Bearer authentication support

local:15df70efac3c..71d1f287c7dd · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (2 major, 29 minor, 10 nit)
Axes run: security (single, profile medium; not read: 0 of 814 lines, shards/unread.md), correctness (single, profile medium; not read: 0 of 814 lines, shards/unread.md), tests (single, profile medium; not read: 0 of 1602 lines, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines, shards/unread.md; not in the read-gap pass: nothing unread), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), problem-fit (group-2, profile medium), telemetry (group-2, profile medium; not read: 119 of 814 lines (15%), scanned only: 0, shards/unread.md; not in the read-gap pass), performance (group-2, profile medium; not read: 119 of 814 lines (15%), scanned only: 0, shards/unread.md; under the 200-line minimum of profile medium), simplicity (group-2, profile medium; not read: 0 of 814 lines, shards/unread.md), concurrency-lifecycle (group-2, profile medium; not read: 119 of 814 lines (15%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage and mutation ran; no PostgreSQL server, so server-backed tests did not run), family-sweep (swept family D1 (refusal error content): 46 sites, 17 wrong; root-cause finding F40); skipped: result-fidelity (the change computes and emits no value users read as a result), helm-charts (no Helm chart changed), agent-instructions (no instruction file or decision record changed); failed: none

## Findings without a class

### F1 major: A DataSource puts `oauthToken` and `oauthClientSecret` in clear text into its URL, which the driver writes to the log at FINE (security,correctness,change-reach,telemetry)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577` · Confidence: high

- Problem: Anyone who reads FINE logs or prints `getUrl()` gets a replayable bearer token or the client secret, although the application never put them in a URL. The password set with `setPassword` stays out.
- Evidence:
  - fact: `BaseDataSource.getUrl()` (`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1497`) appends every `PGProperty` present in `properties`, and `setOAuthToken` and `setOAuthClientSecret` store there. The password is a separate field.
  - fact: `Driver.java:294` logs `Connecting with URL: {0}` at FINE, and `BaseDataSource.getConnection` logs `getUrl()` at FINE on success and on failure.
  - fact: Run at the head with `org.postgresql` at FINE and a `PGSimpleDataSource` with a password, a token, and a client secret: `FINE: Connecting with URL: jdbc:postgresql://localhost:1/?oauthClientSecret=CLIENT-SECRET&oauthToken=TOKEN-SECRET`. The `Failed to create a ... DataSource` record and `getUrl()` show the same; the password is absent.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setOAuthToken("TOKEN-SECRET");
  ds.setOAuthClientSecret("CLIENT-SECRET");
  ds.getConnection(); // org.postgresql loggers at FINE
  // current: the log records and ds.getUrl() contain both values
  // expected: neither value appears
  ```

- Proposed solution: Keep both values out of `getUrl()`, and so out of the logs, and have `getConnection` hand them to the driver in the connection `Properties`, so that connections through the DataSource still receive them.
- Retest: With the `org.postgresql` loggers at FINE, `getConnection()` on a DataSource with a token and a client secret, succeeding and failing, logs neither value, `getUrl()` contains neither, and the driver still receives both. The same holds for a token set through `setProperty("oauthToken", ...)`.

### F2 major: The docs commit message names a property and a `requireAuth` method that do not exist (`oauthAllowUnencrypted`, `oauth-bearer`) (change-description)

no line · Confidence: high

- Problem: A user or backporter who copies them from `git log` fails: `requireAuth=oauth-bearer` is rejected as an invalid authentication method.
- Evidence:
  - fact: Commit 71d1f28: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: The diff adds `oauthAllowUnencryptedConnection` and `oauth`; AuthMethod.fromString has `case "oauth"` and no `oauth-bearer`.
- Proposed solution: Reword 71d1f28 to name `oauthAllowUnencryptedConnection` and the `oauth` method, and to say that it documents the OAuth connection properties (nine, not three).
- Retest: Every identifier in the commit message exists in the code.

### F3 minor: The OAuth encryption check accepts TLS whose certificate was never verified, so under the default `sslmode=prefer` an on-path attacker can receive the bearer token (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55-57` · Confidence: high

- Problem: Under `prefer`, `allow`, or `require` without a root certificate, whoever terminates TLS with any certificate can offer `OAUTHBEARER`, collect the token, and replay it. The error message and the `oauthAllowUnencryptedConnection` entry speak of a confidential channel, and nothing says that only a verified peer protects the token.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55`: `if (pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()) {`
  - fact: `SslMode.of` returns `PREFER` when neither `sslmode` nor `ssl` is set. `LibPQFactory` installs `NonValidatingTM` when `!sslMode.verifyCertificate()`, and `docs/content/documentation/use.md:152` says `require`, `allow` and `prefer` "do not check the validity of the certificate or the host name".
  - fact: The same default already lets an unverified peer ask for and receive a cleartext password, so requiring verification for OAuth alone is a design decision.
  - inference: RFC 6750 section 5.3 requires a client that sends a bearer token to validate the TLS certificate chain. Quoted from memory; the RFC was not fetched. https://www.rfc-editor.org/rfc/rfc6750#section-5.3
  - inference: No server with a forged certificate was run; the path follows from the code.
- Proposed solution: Either send the token only to a verified peer (GSS or `sslmode=verify-full`, with an explicit way out), or keep the current behavior and state at `oauthToken` and `oauthTokenProviderClassName` that only `sslmode=verify-full` protects the token against an active attacker.
- Retest: Against a TLS server with an untrusted or wrong-host certificate that offers OAUTHBEARER, with default `sslmode`, the client sends no token and fails; or, if the behavior is kept by decision, the documentation of `oauthToken` states that the token is exposed unless `sslmode=verify-full`.

### F4 minor: With `sslmode=allow`, OAuth fails on the plaintext attempt and never retries over TLS (correctness,reliability,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: Where the server's OAuth rule also matches plaintext connections (a `host` line), a client with `sslmode=allow` and default OAuth settings cannot connect, although the server accepts TLS.
- Evidence:
  - fact: The unencrypted check throws `CONNECTION_REJECTED` (`OAuthAuthenticator.java:59-62`). `openConnectionImpl` retries with SSL under `allow` only for `INVALID_AUTHORIZATION_SPECIFICATION` or an `IOException`.
  - fact: Run at the head against a stub server that offers OAUTHBEARER, with `sslmode=allow&oauthToken=abc`: SQLState 08004 `OAUTHBEARER authentication requires an encrypted connection ...`, one plaintext startup, no SSLRequest.
- Reproducer:

  ```text
  jdbc:postgresql://db/app?oauthToken=abc&sslmode=allow
  # server: SSL on, pg_hba `host all all all oauth`
  # current:  08004 OAUTHBEARER authentication requires an encrypted connection ...
  # expected: retries over TLS and connects
  ```

- Proposed solution: Under `sslmode=allow`, refusing to send the token in plaintext should lead to the TLS attempt, not end the connection.
- Retest: Against a server with SSL on and a `host ... oauth` rule, `sslmode=allow` connects over TLS with `oauthToken` and also with `oauthTokenProviderClassName`, and the token is never sent in plaintext.

### F6 minor: The OAuth test server installs, as root, a `.deb` from a mutable `latest` release tag without verifying a checksum or signature (security,reliability)

`docker/postgres-server/scripts/entrypoint.sh:63-65` · Confidence: high

- Problem: Whoever can replace the release asset runs code as root in the database container, on CI runners and on developer machines. A broken or missing build there also fails every OAuth row, the coverage row included.
- Evidence:
  - fact: `docker/postgres-server/scripts/entrypoint.sh:63`: `local deb_url="https://github.com/Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb"`, followed by `wget` and `apt-get install -y /tmp/pg_oidc_validator.deb`.
  - fact: `.github/workflows/matrix.mjs` sets `oauth: {value: 'smoke'}` on the coverage row, and `main.yml` passes `OAUTH` to the server.
- Proposed solution: Pin an immutable version of the package and check its SHA-256 before installing it.
- Retest: The download names a fixed build, and the script fails when the file does not match a checksum committed in the repository.

### F7 minor: `docker/bin/postgres-server` starts Keycloak only for `OAUTH=yes`, so `OAUTH=all` or `smoke` configures OAuth on the server with no issuer (correctness,change-reach,compatibility)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: The entrypoint and the CI matrix treat every value other than `no` as on. `OAUTH=yes docker compose up` also starts no Keycloak, because nothing sets the `oauth` profile.
- Evidence:
  - fact: `docker/bin/postgres-server:62` sets `COMPOSE_PROFILES=oauth` and `PG_PLATFORM` only for `"yes"`; `entrypoint.sh` tests `!= "no"` and `= "all"`; `matrix.mjs` uses `smoke` and `all`; `docker/postgres-server/README.md:22` documents `yes|no`.
  - fact: `docker-compose.yml` puts `keycloak` under `profiles: [oauth]` with `required: false`.
  - inference: Without the profile, compose skips Keycloak silently.
- Proposed solution: Treat every value other than `no` as on in the script, and document `all`, `smoke`, and the need for `COMPOSE_PROFILES=oauth` with `docker compose` in `docker/postgres-server/README.md`.
- Retest: `OAUTH=yes`, `smoke`, and `all` through `docker/bin/postgres-server` each start `keycloak`; the README says how to start it with `docker compose`.

### F13 minor: The matrix comment cites RFC 7632 for the OAuth TLS requirement; the OAUTHBEARER specification is RFC 7628. (comments)

`.github/workflows/matrix.mjs:359-360` · Confidence: high

- Evidence:
  - fact: matrix.mjs:359 "OAuth requires SSL according to RFC 7632 Section 3."; OAuthAuthenticator cites RFC 7628. RFC 7632 is a SCIM document.
- Suggestion:

  ```text
  // OAuth requires SSL according to RFC 7628.
  matrix.imply({oauth: {value: ['smoke', 'all']}}, {ssl: {value: 'yes'}})
  ```

- Retest: The comment cites RFC 7628.

### F14 minor: The comment says the code already supports discovery with an empty token, but `resolveOAuthToken` never yields one and a null token would send nothing (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1126` · Confidence: high

- Problem: Someone adding discovery who trusts the comment and returns null would leave the driver and the server each waiting for the other.
- Evidence:
  - fact: `oauthOffered` requires `isOAuthConfigured` (`:325-335`), which tests the same two properties `resolveOAuthToken` (`:359-394`) reads; a provider that returns null or empty throws at `:386-391`.
  - fact: So `return null` (`:394`), both `if (oauthToken != null)` blocks, and the `@Nullable` / empty-token branch of `buildTokenMessage` have no production input.
  - fact: `if (oauthToken != null) { oauthAuthenticator.handleAuthenticationSASL(oauthToken); }` has no else branch, and `handleAuthenticationSASLContinue` only logs the JSON and sends the dummy response; nothing reads the issuer or reconnects.
- Proposed solution: Make `resolveOAuthToken` return a non-null `char[]`, and drop the null handling and the discovery comment until discovery is added.
- Retest: The SASL branch has no condition on a null token and no comment claims discovery support, or a caller sends the empty token and uses the reply.

### F15 minor: The CI commit message says OAuth tests run in a separate job, but the commit adds a matrix axis to the existing `build-test` job (change-description)

no line · Confidence: high

- Problem: The OAuth tests run inside ordinary rows that also run the rest of the suite, including the coverage row, and `all` rows route the whole suite through OAuth.
- Evidence:
  - fact: Commit 1d557ab: "ci: add job for OAuth tests run" / "OAuth tests require specific setup, so run them in separate job."
  - fact: Its diff adds no entry under `jobs:` in main.yml; it adds `matrix.addAxis({name: 'oauth', ...` in matrix.mjs and two env entries.
- Proposed solution: Reword 1d557ab, for example `ci: add an oauth matrix axis`, and say what `smoke` and `all` rows do.
- Retest: The commit message describes a matrix axis, or the change adds a separate job.

### F19 minor: The test support calls the token endpoint URL `OAUTH_ISSUER` and the user's password `OAUTH_CLIENT_SECRET`, both terms OAuth defines for something else (vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:59-61` · Confidence: high

- Evidence:
  - fact: `TestUtil.java:59` `OAUTH_ISSUER = "http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token"`; the issuer in `entrypoint.sh`'s hba rule is `http://keycloak:8080/realms/pgjdbc`.
  - fact: `OAuthTestTokenProvider.fetchToken` posts to `request.getIssuer()` and sends `request.getClientSecret()` as the `password` parameter of `grant_type=password`; `realm.json` declares `pgjdbc-test` as `publicClient: true`, which has no secret.
  - inference: This provider is the only implementation in the repository, so authors of providers will copy its reading of `getIssuer()` and `getClientSecret()`, which contradicts the driver's `oauthIssuer` entry ("URL of the OAuth issuer"). RFC 8414 defines the issuer identifier and `token_endpoint` separately; RFC 6749 separates the client secret from the resource owner password.
- Proposed solution: Pass the realm URL as the issuer and append `/protocol/openid-connect/token` in the provider; read the password from a test-only system property instead of `oauthClientSecret`.
- Retest: The test provider's `oauthIssuer` is an issuer URL from which it derives or separately reads the token endpoint, and the user's password is passed under a name that says password.

### F20 minor: `./gradlew test -DauthMode=oauth` silently runs the suite without OAuth, because the build forwards `enable_oauth_tests` to the test JVM but not `authMode` (least-surprise)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:50-56` · Confidence: high

- Evidence:
  - fact: The `passProperty` list ends with `"enable_oauth_tests"` and has no `authMode`; `TestUtil.isOAuthMode()` reads `System.getProperty("authMode")`.
  - fact: CI works around it by passing `extraJvmArgs` through `_JAVA_OPTIONS` (`.github/workflows/main.yml:326`).
  - inference: A developer reproducing a failing `oauth_all` job with `-D` flags gets password authentication.
- Proposed solution: Add `authMode` to the forwarded properties.
- Retest: `./gradlew :postgresql:test -DauthMode=oauth` makes `TestUtil.isOAuthMode()` true in the test JVM.

### F28 minor: `invalidToken` has no misplaced `=` or non-ASCII case, so a looser token pattern passes all of `BuildTokenMessageTest` (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:40-50` · Confidence: high

- Problem: RFC 6750 allows `=` only as trailing padding after at least one token character. Non-ASCII matters because each char is then cast to one byte.
- Evidence:
  - fact: With TOKEN_REGEX changed to `[A-Za-z0-9._~+/=-]+`, `./gradlew :postgresql:test --tests '*BuildTokenMessageTest'` ran 11 tests with 0 failures.
- Reproducer:

  ```java
  "abc=def", // expected: CONNECTION_REJECTED
  "=",
  "abc\u00e9",
  ```

- Proposed solution: Add `abc=def`, `=`, and a non-ASCII letter such as `abc\u00e9` to the invalid values.
- Retest: BuildTokenMessageTest fails when the pattern allows `=` in any position.

### F29 minor, pre-existing: `readMechanisms` ignores the AuthenticationSASL message length, so a server can make the client read past the message and grow the mechanism list without bound before authentication. (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250-1256` · Confidence: high

- Problem: A hostile or impersonating server can stream non-empty strings until the client runs out of heap, and an unterminated list consumes the following messages.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java`: `do { mechanisms.add(stream.receiveString()); } while (stream.peekChar() != 0);` and the call is `readMechanisms(pgStream)`, which does not pass `msgLen`.
  - fact: The loop was moved from `ScramAuthenticator.advertisedMechanisms`, where it was the same.
  - fact: At the merge base `ScramAuthenticator.advertisedMechanisms` has the same `do ... while (stream.peekChar() != 0)` loop with no length bound.
- Reproducer:

  ```text
  server: 'R' len=23 areq=10 "SCRAM-SHA-256\0"   (no terminating \0 inside the declared length)
          then bytes "x\0x\0x\0..." with no empty string
  # current: every "x" is added to the list, indefinitely
  # expected: protocol violation at the end of the declared length
  ```

- Proposed solution: Bound the read by the declared body length (`msgLen - 8`) and fail with a protocol violation when the list does not end exactly there.
- Retest: An AuthenticationSASL message whose list is not terminated within its declared length, and one whose terminator comes before the declared end, are both rejected without reading beyond the message.
- Disposition: extend_scope
- Follow-up: not filed

### F30 nit: No test covers the relocated pre-check for `channelBinding=require` against a server that offers no `-PLUS` mechanism (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: A later check of the negotiated mechanism still rejects the downgrade, so only this message is unprotected.
- Evidence:
  - fact: ScramAuthenticatorChannelBindingTest.MECHANISMS = SCRAM-SHA-256, SCRAM-SHA-256-PLUS.
  - fact: Mutation report: every mutant on ScramAuthenticator.java:55-56 is reached by no test in `:postgresql`; the mockito tests PIT does not run never pass a list without `-PLUS`.
- Retest: A test with `ChannelBinding.REQUIRE`, an SSL socket, and only `SCRAM-SHA-256` asserts the `did not offer` rejection and fails when the pre-check is removed.

### F32 nit: `OAuthAuthenticator` is published as a public class with a public constructor only so that tests in other packages can reach it; make it package-private like `ScramAuthenticator` (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30-47` · Confidence: high

- Problem: Once released, callers can depend on the class and its constructor, and removing them is a compatibility break.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30` `public final class OAuthAuthenticator`, `:44` `public OAuthAuthenticator(PGStream pgStream, boolean allowUnencrypted)`; the sibling is `final class ScramAuthenticator` (package-private).
  - fact: Its only production caller is `ConnectionFactoryImpl` in the same package. The other users are `OAuthAuthenticatorTest` (package `org.postgresql.test.core.v3`) and `OAuthTest`, which reads `OAuthAuthenticator.class.getName()`.
- Proposed solution: Move `OAuthAuthenticatorTest` to `org.postgresql.core.v3`, drop both `public` modifiers, and have `OAuthTest` name the logger without the class literal.
- Retest: `OAuthAuthenticator` has no public modifier and the tests compile and pass.

### F33 nit: `unencryptedWithEncryptionRequirement` pins the whole translatable error message (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:115-116` · Confidence: high

- Problem: Any rewording, or a translation for the locale the tests run under, fails the test with no change in behavior.
- Evidence:
  - fact: pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:116-117 `assertEquals("OAUTHBEARER authentication requires ... (testing only).", ex.getMessage())`; the source string goes through GT.tr.
  - fact: build-logic.test-base.gradle.kts defaults user.language to TR for tests; pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:178 itself notes that GT.tr messages vary by locale.
- Proposed solution: Keep the SQLState assertion and match only the part that identifies the reason, such as `oauthAllowUnencryptedConnection`.
- Retest: The test still passes after an unrelated rewording of the message and fails if another CONNECTION_REJECTED error is thrown.

### F34 nit: The `OAuthAuthenticatorTest` method names give the setup but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108-109` · Confidence: high

- Problem: In a failure line, `unencryptedWithEncryptionRequirement` or `tlsWithoutEncryptionRequirement` does not say whether acceptance, rejection, or a warning was expected.
- Evidence:
  - fact: Methods: tlsWithEncryptionRequirement, tlsWithoutEncryptionRequirement, gssWithEncryptionRequirement, gssWithoutEncryptionRequirement, unencryptedWithEncryptionRequirement, unencryptedWithoutEncryptionRequirement.
- Proposed solution: Name the outcome, for example `unencryptedConnectionIsRejectedByDefault` and `unencryptedConnectionWarnsWhenAllowed`.
- Retest: Each name states the input and the expected result.

### F36 nit: "Some tests use their own props and are excluded with TLS" cannot be understood from the comment or the code below it. (naive-reader)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:468-472` · Confidence: high

- Evidence:
  - fact: The statement below only sets the property when the caller did not set it.
- Proposed solution: Say what the condition does: a value the caller already set for oauthAllowUnencryptedConnection is kept.
- Retest: The comment describes the preserved caller value or is removed.

### F37 nit: The Javadoc says handleAuthenticationSASLContinue "parses" the error payload, but it only logs it and sends the 0x01 reply. (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:78-82` · Confidence: high

- Evidence:
  - fact: The body is receiveString, LOGGER.log(WARNING, ...), sendDummyResponse().
- Proposed solution: Say that it logs the server's error result and completes the failed exchange. The same applies to "failed discovery exchange" on sendDummyResponse, which also runs when a token is rejected.
- Retest: Both Javadocs describe logging and completing a failed exchange.

### F39 nit: `TestUtil.configureOAuthIfNeeded` repeats the guard and the seven settings of `addOAuthProperties` (simplicity)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:417-439` · Confidence: high

- Evidence:
  - fact: Both check for an existing token or provider and for the default user, then set provider class, issuer, client id, client secret, username, scope, allow-insecure-issuer and allow-unencrypted.
- Proposed solution: Build the settings once as `Properties` and apply each entry to the data source with `setProperty`.
- Retest: The OAuth test settings are listed in one place that both the `Properties` and the data source paths use.

## Class C1: OAuth connection logic has tests only for a well-behaved setup

Root cause: The end-to-end tests need a real server with one valid configuration, and no fake-server or provider test double covers the other branches.

### F21 minor: No test checks that the driver wipes the token array returned by an OAuthTokenProvider (tests)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:18-22` · Confidence: high

- Problem: The interface promises this to implementers. If the `Arrays.fill` call were removed, the token would stay on the heap and every test would still pass.
- Evidence:
  - fact: OAuthTokenProvider.java:18-19: "the driver will wipe the contents of the array returned by this method after it has been used"
  - fact: `ConnectionFactoryImpl.java:1115` `Arrays.fill(oauthToken, (char) 0)`: no test run without a server reaches it, and no test inspects the returned array.
- Reproducer:

  ```java
  // RecordingProvider stores in `last` the very array it returns
  try (Connection c = TestUtil.openDB(props)) { }
  assertArrayEquals(new char[RecordingProvider.last.length], RecordingProvider.last); // no such test today
  ```

- Proposed solution: Add a test with a provider that keeps the array it returned, and assert after the connection attempt that every element is 0.
- Retest: A test with such a provider fails when the `Arrays.fill(oauthToken, (char) 0)` call is removed.

### F22 minor: No test sets both `oauthToken` and `oauthTokenProviderClassName`, so the documented precedence is unchecked (tests)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Problem: Swapping the two branches of `resolveOAuthToken` would make the provider override a static token with no test failing.
- Evidence:
  - fact: use.md:546 "Takes precedence over `oauthTokenProviderClassName`." and :550 "Ignored when `oauthToken` is set."
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java: `staticToken` sets only OAUTH_TOKEN and `tokenProvider` sets only OAUTH_TOKEN_PROVIDER_CLASS_NAME.
- Reproducer:

  ```java
  PGProperty.OAUTH_TOKEN.set(props, fetchTokenAsString());
  PGProperty.OAUTH_TOKEN_PROVIDER_CLASS_NAME.set(props, "no.such.Provider");
  try (Connection c = TestUtil.openDB(props)) { } // expected: connects; no test today
  ```

- Retest: A test that sets a static token and a provider class that throws (or does not exist) connects with the static token; it fails if the provider branch is tried first.

### F23 minor: No test checks that a connection with an `http` `oauthIssuer` is rejected; `ValidateOAuthIssuerTest` calls the validator directly (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377` · Confidence: high

- Problem: Removing the `validateOAuthIssuer(info)` call, which switches the HTTPS requirement off for every user, leaves the suite green.
- Evidence:
  - fact: use.md:558-559: "a non-HTTPS issuer is rejected with an error at connection time".
  - fact: The one test that reaches `ConnectionFactoryImpl.java:377` with a server, `OAuthTest.tokenProvider`, sets `oauthAllowInsecureIssuer=true`, and so does `TestUtil`'s `all` mode. `ValidateOAuthIssuerTest` calls `validateOAuthIssuer` directly.
- Reproducer:

  ```java
  PGProperty.OAUTH_TOKEN_PROVIDER_CLASS_NAME.set(props, TestUtil.getTokenProviderClassName());
  PGProperty.OAUTH_ISSUER.set(props, "http://localhost:8080/realms/pgjdbc");
  // expected: PSQLException INVALID_PARAMETER_VALUE; no test today
  ```

- Proposed solution: Add a connection-level case: provider configured, `http` issuer, insecure issuer not allowed.
- Retest: A test connecting with a provider and an `http://` issuer without oauthAllowInsecureIssuer gets SQLState INVALID_PARAMETER_VALUE and the provider is not called; it fails when line 377 is removed.

### F24 minor: The token provider failure paths (class cannot be loaded, provider returns null or an empty token) have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371-391` · Confidence: high

- Problem: These are errors the change adds for users who write or configure a provider; either check can be broken or removed unnoticed.
- Evidence:
  - fact: Mutation report: the conditionals on pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387 (`token == null || token.length == 0`) are reached by no test; lines 371-373 and 388-389 are not executed.
  - fact: OAuthTest configures only the working OAuthTestTokenProvider.
  - fact: OAuthTokenProvider.getToken documents "the token; must not be null".
- Retest: Tests for a nonexistent provider class (INVALID_PARAMETER_VALUE), and for providers returning null and `new char[0]` (CONNECTION_REJECTED, message about no token), each failing when its check is removed.

### F25 minor: No test covers how the driver chooses between OAUTHBEARER and SCRAM, or what it reports when it can use neither (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1090` · Confidence: high

- Problem: The test server offers either OAUTHBEARER or SCRAM to a role, never both, so the choice can be wrong (for example, OAuth picked without a token or against `requireAuth=scram-sha-256`) with every test green. The "none of them configured or supported" error is never produced either.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1175 selects on the offered list, the OAuth configuration, and requireAuth; OAuthTest adds no case with both mechanisms offered, with OAUTHBEARER offered and no OAuth property (or `oauthToken=""`), or with `requireAuth=scram-sha-256` against it.
  - fact: docker/postgres-server/scripts/entrypoint.sh adds `oauth` pg_hba rules, which offer only OAUTHBEARER.
  - inference: The both-offered cases need a fake server: a local socket that sends AuthenticationSASL with a chosen mechanism list, after which the test reads which mechanism name the driver sends. It needs no PostgreSQL.
- Proposed solution: Add fake-server cases for: both offered with a token (OAUTHBEARER); both offered without OAuth properties (SCRAM); both offered with a token and requireAuth=scram-sha-256 (SCRAM); only OAUTHBEARER offered without OAuth properties (the "none configured or supported" error).
- Retest: Those four cases exist and fail when `isOAuthConfigured` or `AuthMethod.isAllowed(..., OAUTH)` is dropped from the selection.

### F26 minor: `requireAuthForbidsOAuth` asserts only CONNECTION_REJECTED, so it cannot tell the `requireAuth` rejection from other rejections (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174-179` · Confidence: high

- Problem: Without the branch that reports the `requireAuth` reason, the driver throws the generic "none of them configured or supported" error with the same SQLState and the test still passes. On a server without TLS it would also pass with the `requireAuth` check ignored, through the unencrypted-connection rejection.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1161-1162 `if (oauthOffered) { AuthMethod.checkAuth(authMethods, AuthMethod.OAUTH); }` and :1167-1172 both throw PSQLState.CONNECTION_REJECTED.
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:171-172 sets no oauthAllowUnencryptedConnection; OAuthAuthenticator's unencrypted rejection is also CONNECTION_REJECTED.
  - inference: Removing lines 1161-1162 would leave this test green; not run, no server.
- Proposed solution: Assert the part of the message that names requireAuth, and allow unencrypted connections in this test so that only requireAuth can reject.
- Retest: The test fails when lines 1161-1162 are removed.

### F27 minor: The new SASL CONTINUE and FINAL protocol-violation branches have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1203` · Confidence: high

- Evidence:
  - fact: Coverage: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java lines 1184-1185 and 1196-1201 are not executed; OAuthTest runs only against a well-behaved server.
- Proposed solution: Cover them with a fake server: CONTINUE without a preceding SASL, FINAL without one, FINAL after OAUTHBEARER.
- Retest: Each of the three sequences yields SQLState PROTOCOL_VIOLATION.

## Class C2: The OAuth usage contract is not written down

Root cause: The property docs, Javadoc, and pages describe each name in a line and never say how the driver uses the values or a provider.

### F8 minor: The Javadoc of `oauthClientId`, `oauthClientSecret`, `oauthScope`, and `oauthUsername` speaks of a token request without saying that the driver sends none and only hands these values to a token provider (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:503-509` · Confidence: high

- Problem: A reader of the Javadoc or property description expects the driver to fetch a token once these are set. Without `oauthTokenProviderClassName`, or with `oauthToken` set, they have no effect.
- Evidence:
  - fact: PGProperty.java: "The OAuth client ID to use for the token request." with description "OAuth client ID."
  - fact: ConnectionFactoryImpl.resolveOAuthToken reads these properties only inside the provider branch, after returning early for a non-empty oauthToken. docs/content/documentation/use.md does say "passed to the `oauthTokenProviderClassName` implementation".
- Proposed solution: In each of these, and in `oauthIssuer`, say that the value is passed to the `oauthTokenProviderClassName` implementation through `OAuthTokenRequest` and that the driver sends no token request.
- Retest: The Javadoc and description of each of the properties say who consumes the value.

### F9 minor: The `OAuthTokenProvider` Javadoc does not say how the driver creates and calls a provider, what token form it accepts, or how long a call may take (naive-reader,reliability,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-30` · Confidence: high

- Problem: An implementer cannot tell which constructor is needed, that a new instance is created for every attempt (an instance-field cache never hits), that calls can be concurrent, that a `Bearer ` prefix is rejected, or that a slow call loses the connection to the server's `authentication_timeout`.
- Evidence:
  - fact: `ObjectFactory.instantiate` tries `getConstructor(Properties.class)`, then `getConstructor()`; `resolveOAuthToken` calls it on each authentication and calls `provider.getToken(request)` synchronously after the server's `AuthenticationSASL`. `OAuthTokenRequest` carries no deadline.
  - fact: `OAuthAuthenticator.TOKEN_REGEX` is `[A-Za-z0-9._~+/-]+=*`, which admits no space; an empty array is rejected like null, while the Javadoc says only `must not be null`.
  - fact: `loginTimeout` defaults to 0.
  - inference: PostgreSQL's `authentication_timeout` (1 minute by default) covers the client's time to answer.
- Proposed solution: State on the interface: the accepted constructors; a new instance per connection attempt, possibly concurrent; the bare token without `Bearer `, non-empty; and that the call runs during the handshake, so it must apply its own timeouts, honor interruption, and return well within `authentication_timeout`.
- Retest: The interface or `getToken` Javadoc states the constructors, instance lifetime, concurrency, token form, and time bound.

### F16 minor: The `README.md` connection property table lacks the nine new `oauth*` properties, and its `requireAuth` row does not list `oauth` (change-reach,docs-pages)

`README.md:160` (outside the diff) · Confidence: high

- Evidence:
  - fact: `grep -ri oauth README.md` finds nothing; README.md:160 ends "Supported: password, md5, gss, sspi, scram-sha-256, none."
  - fact: The table holds sibling properties such as requireAuth, authenticationPluginClassName and channelBinding.
- Proposed solution: Add rows for the nine properties and add `oauth` to the requireAuth row.
- Retest: README lists each new property, and `oauth` under `requireAuth`.

### F17 minor: No page says what OAuth needs or how to write a token provider: the server version, the encryption and `channelBinding` limits, the static token's expiry, and the provider contract (docs-pages)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Evidence:
  - fact: The added entries (`use.md:544-577`) state no server version, and nothing says that `channelBinding=require` rejects OAuth.
  - fact: The `oauthTokenProviderClassName` entry omits what the `socketFactory` entry states for its class: the accepted constructors and `classLoaderStrategy`. It also omits that the driver wipes the returned array and creates a new provider for each connection attempt.
  - fact: The `oauthToken` entry does not say that one fixed token is reused for every new connection, so a pool stops connecting once the token expires.
- Proposed solution: Add a short OAuth section to `use.md`: server version, TLS or GSS requirement, the `channelBinding` and `requireAuth` interactions, the static-token expiry caveat, and the provider contract with a minimal example.
- Retest: A reader of the page can configure OAuth against PostgreSQL 18 and write a working provider without reading the driver source.

### F18 minor: The `oauthIssuer` entries say a non-HTTPS issuer is rejected at connection time, but the driver checks the scheme only when it calls a token provider (docs-pages)

`docs/content/documentation/use.md:552-560` · Confidence: high

- Evidence:
  - fact: `use.md:554-555`: "Unless `oauthAllowInsecureIssuer` is enabled, this URL must use HTTPS." The `oauthAllowInsecureIssuer` entry adds "By default, a non-HTTPS issuer is rejected with an error at connection time."
  - fact: `ConnectionFactoryImpl.java:359-363` returns the static `oauthToken` before `validateOAuthIssuer(info)` at `:377`.
  - fact: Run against a stub server that requests OAUTHBEARER, `oauthToken=abc&oauthIssuer=http://idp` produces no issuer error and the driver proceeds past the SASL exchange.
- Reproducer:

  ```text
  jdbc:postgresql://db/app?sslmode=require&oauthToken=abc&oauthIssuer=http://idp
  # documented: rejected, issuer must use HTTPS
  # actual: the token is sent; no issuer error
  ```

- Proposed solution: State in both entries that the scheme check applies only when `oauthTokenProviderClassName` supplies the token, or validate on both paths.
- Retest: Either `oauthToken` plus `oauthIssuer=http://idp` fails with the issuer error, or both entries say the check applies only when `oauthTokenProviderClassName` supplies the token.

## Class C3: Connection errors do not tell the user what to change

Root cause: Each refusal site words its error on its own, from the failed check, so nothing makes it name the setting, class, or server detail the user needs or keep the caught exception; F40 asks for one place that does.

### F5 minor: `channelBinding=require` without TLS now reports that the server offers no channel binding, instead of that SSL is not in use (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: A PostgreSQL server offers `SCRAM-SHA-256-PLUS` only over TLS, so the new message blames the server when the cause is the client's connection.
- Evidence:
  - fact: At the base, `getChannelBindingData` ran before the `-PLUS` check and threw "Channel Binding is required, but SSL is not in use" (`ScramAuthenticator.java:134` at the head). The head moves the `-PLUS` check above that call.
  - fact: Run at the head with `sslmode=disable&channelBinding=require` against a stub offering only `SCRAM-SHA-256`: "Channel Binding is required, but server did not offer an authentication method that supports channel binding".
- Reproducer:

  ```text
  jdbc:postgresql://host/db?user=u&password=p&sslmode=disable&channelBinding=require
  # current:  Channel Binding is required, but server did not offer an authentication method that supports channel binding
  # expected: Channel Binding is required, but SSL is not in use
  ```

- Proposed solution: Call `getChannelBindingData` before the `-PLUS` check, as before; the message is then `Channel Binding is required, but SSL is not in use`.
- Retest: A plaintext connection with `channelBinding=require` to a SCRAM server fails with a message that names the missing SSL, and so does a GSS-encrypted one.

### F10 minor: A server that asks for OAuth from a client with no token configured gets an error that is missing a verb and does not name `oauthToken` or `oauthTokenProviderClassName` (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Evidence:
  - fact: Run at the head against a stub offering OAUTHBEARER, with only a password set: 08004 `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
  - fact: The driver supports OAUTHBEARER; it is skipped because `isOAuthConfigured` is false (`ConnectionFactoryImpl.java:1085-1086`).
  - fact: Run at the head with `channelBinding=require` and no OAuth property: the same generic message. With a token set, that connection fails again with `Channel binding is not supported for OAuth authentication.` (`ConnectionFactoryImpl.java:1093-1096`).
  - inference: With a `requireAuth` that excludes `oauth`, setting a token leads to `Authentication method is not allowed by requireAuth` (`ConnectionFactoryImpl.java:1161-1162`).
- Proposed solution: When OAUTHBEARER is offered and no token source is set, account for `channelBinding` and `requireAuth` in the same message. By default: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but no OAuth token is configured. Set oauthToken or oauthTokenProviderClassName.` With `channelBinding=require`: `The server requested OAuth authentication, which does not support channel binding, and no OAuth token is configured. Remove channelBinding=require and set oauthToken or oauthTokenProviderClassName.` With `requireAuth=scram-sha-256`: `The server requested OAuth authentication, which requireAuth=scram-sha-256 does not allow, and no OAuth token is configured. Allow oauth in requireAuth and set oauthToken or oauthTokenProviderClassName.` Where both settings apply, name both. When OAUTHBEARER is not offered: `The server requested SASL authentication with mechanisms [X], but the driver supports none of them.`
- Retest: A server offering only OAUTHBEARER to a connection with no OAuth property, with or without a password, yields a grammatical error that names both properties; with `channelBinding=require` or `requireAuth=scram-sha-256` added, it also names that setting.

### F11 minor: The unencrypted-connection error offers only the insecure override, never mentions `sslmode`, and is also attached to a token rejected over TLS (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62` · Confidence: high

- Problem: The usual fix is to encrypt the connection; a reader, or an agent, offered only the override takes it. Under the default `sslmode=prefer`, a plain bad token on a server that also accepts plaintext for that rule prints the same advice, although the connection was encrypted.
- Evidence:
  - fact: Rendered for `sslmode=prefer` against a server without SSL: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).`
  - fact: Run at the head against a stub that rejects the token over TLS with SQLSTATE 28000 and then accepts a plaintext connection, `oauthToken=abc`: `FATAL: OAuth bearer authentication failed for user "u"`, with a suppressed `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).`
  - fact: `ConnectionFactoryImpl.java:448-450` retries without SSL on 28000 under `prefer`, and `:160` adds the retry's failure as suppressed.
- Proposed solution: Lead with the safe fix: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Use an encrypted connection, for example sslmode=verify-full. For testing only, oauthAllowUnencryptedConnection=true sends the token unencrypted.` `OAuthAuthenticatorTest` asserts the current text and needs the same edit. The wording alone does not cover the second case: an error for a token rejected over TLS must not carry this refusal, so the plaintext retry must not happen or must not attach it.
- Retest: The error for an unencrypted OAuth attempt names `sslmode` or GSS encryption as the fix; with `sslmode=prefer` and a token rejected over TLS by a server that also accepts plaintext, neither the exception nor its suppressed exceptions advise sending the token unencrypted.

### F12 minor: The server's OAuth failure status reaches only a WARNING log; the `SQLException` the caller receives carries neither the status nor the required scope (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-86` · Confidence: high

- Problem: An application that handles the exception cannot tell an expired token from a missing scope.
- Evidence:
  - fact: Run with a stub server, the log shows `Server rejected OAuth bearer token: {"status":"insufficient_scope","scope":"pgjdbc","openid-configuration":...}` at WARNING, and the exception is only `FATAL: OAuth bearer authentication failed for user "u"`.
  - fact: The driver then throws the server's error from the `ERROR_RESPONSE` branch, so one failure is both logged and thrown.
- Proposed solution: Keep the server's JSON and attach it as the cause of the exception raised for the following `ErrorResponse`, for example `FATAL: OAuth bearer authentication failed for user "u"` caused by `The server rejected the OAuth bearer token: {"status":"insufficient_scope","scope":"pgjdbc",...}`; log it at FINE instead of WARNING.
- Retest: The exception thrown for a rejected token exposes the server's `status` and `scope` (in its message or cause), and no WARNING repeats a failure the caller receives.

### F40 minor: What a refused connection says about the cause and the fix is composed separately at 46 places, and several drop the cause or name no usable remedy (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1093-1096` · Confidence: high

- Problem: Each site decides on its own whether to name the property, class, or method involved and whether to keep the underlying exception, so the answers differ between sibling sites, and the refusals this change adds for OAuth repeat the gaps.
- Evidence:
  - fact: Of 46 places that word or relay a refusal, 17 are wrong at the head: they drop the cause, leave an unchecked exception unwrapped, or name no usable remedy.
  - fact: 10 of the 17 are new or reworded by this change (the OAuth issuer, provider, token, transport, rejection, channel binding, and mechanism refusals, the SCRAM channel binding pre-check, and the test token provider). The other 7 fail the same way at the merge base `15df70ef` (GSS encryption, SSPI, SCRAM client initialization, plugin calls, `requireAuth`).
- Proposed solution: Build refusals in one internal helper that `org.postgresql.core`, `core/v3`, `gss`, and `sspi` can all reach (a package-private class in `core/v3` cannot serve them). It takes what the server asked for, what the client has configured, including whether the connection is encrypted, the property or class to change, and the caught exception; every call into a plugin, token provider, or SSPI turns an unchecked exception into such a refusal. The test token provider in `testkit` keeps its own messages and names its source. Sites: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:352`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:372`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:389`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:720`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:920`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:933`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:939`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1047`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1095`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1133`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1143`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1149`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1168`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1222`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:158`, `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:183`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:57`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:74`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:85`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:115`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:127`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:134`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:165`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:172`, `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:196`, `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59`, `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:84`, `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:135`, `pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:73`, `pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:78`, `pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:112`, `pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:75`, `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:154`, `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:191`, `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:208`, `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:215`, `pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:252`, `pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:176`, `pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:184`, `pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:154`, `pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:176`, `pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:155`, `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:47`, `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:58`, `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:90`.
- Retest: For each refusal at the listed sites, the message names the requested method or failed step and the property, class, or server setting to change, any caught or thrown exception is in the cause chain, and no message contains `null` or an ignored property.

### F42 minor, pre-existing: `Authentication method is not allowed by requireAuth` names neither the method the server asked for nor the configured value (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:73-76` · Confidence: high

- Problem: The reader cannot tell what to add to `requireAuth`, or that the server asked for no authentication. This change sends OAuth refusals through the same text.
- Evidence:
  - fact: Run at the head against a stub server, `sslmode=disable` unless stated: `requireAuth=scram-sha-256` against an MD5 request, the same against a server offering OAUTHBEARER with `oauthToken` set, and `requireAuth=oauth` against a `trust` server all give 08004 `Authentication method is not allowed by requireAuth`.
  - inference: `ConnectionFactoryImpl.java:1212-1213` also raises it for `GSS` whenever the connection is GSS-encrypted, so `requireAuth=oauth` over GSS encryption, which `OAuthAuthenticator.java:55` accepts, would fail with the same text after the token was accepted.
  - fact: `AuthMethod.checkAuth` at the merge base `15df70ef` throws the same text; the change adds `OAUTH` and routes OAuth refusals to it.
- Proposed solution: Pass what the server asked for and the configured value to the message: `The server requested oauth authentication, which requireAuth=scram-sha-256 does not allow.`; against `trust`: `The server requested no authentication, which requireAuth=oauth does not allow.`; over GSS encryption: `The connection uses GSS encryption, which requireAuth=scram-sha-256 does not allow. Allow gss in requireAuth.`
- Retest: Each of the three probes above yields a message that names the requested method (or that none was requested) and `requireAuth`; so does a GSS-encrypted connection under `requireAuth=scram-sha-256`.
- Disposition: extend_scope
- Follow-up: not filed

### F43 minor: A malformed `https` issuer URL is reported as `must use HTTPS`, with the insecure override as the only way out (telemetry,correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:346-356` · Confidence: high

- Problem: A URL with a stray space already uses HTTPS. The reader is sent to `oauthAllowInsecureIssuer=true`, which turns the check off and lets the malformed URL reach the provider.
- Evidence:
  - fact: Run at the head against a stub server with a token provider and `sslmode=disable&oauthAllowUnencryptedConnection=true`: `oauthIssuer` with a trailing space, a space inside the path, or a `|` in the path each gives 22023 `OAuth issuer URL must use HTTPS: https://idp.example.com/realms/my realm. Set oauthAllowInsecureIssuer=true to disable this check for development.` (shown for the second), with no cause.
  - fact: `ConnectionFactoryImpl.java:348-349` turns `URISyntaxException` into `isHttps = false` and drops the exception.
- Proposed solution: Report the parse failure on its own and keep the exception as the cause: `oauthIssuer is not a valid URL: https://idp.example.com/realms/my realm (Illegal character in path at index 33).`
- Retest: An `https` issuer with a space fails with a message that says the URL is invalid and does not say it must use HTTPS; the same for one with a `|` in the path.

### F44 minor: A runtime exception from an `OAuthTokenProvider` reaches the caller as `Something unusual has occurred ... Please report this exception` (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386` · Confidence: high

- Problem: A provider does network calls, so an `UncheckedIOException` or a NullPointerException in it is an ordinary authentication failure. The message names neither the provider nor the token and sends the user to report a driver bug.
- Evidence:
  - fact: Run at the head against a stub server: a provider whose `getToken` throws `UncheckedIOException` gives 99999 `Something unusual has occurred to cause the driver to fail. Please report this exception.`, with and without `loginTimeout=10`.
  - fact: `ConnectionFactoryImpl.java:386` calls `provider.getToken(request)` with no handler; the load failure above it is wrapped with the class name (`:371-374`).
- Proposed solution: Wrap a runtime exception from `getToken` in a `PSQLException` with the cause, for example `OAuth token provider com.example.P failed to return a token`.
- Retest: A provider that throws `IllegalStateException` yields an error that names the provider class and keeps the exception as cause.

### F35 nit: The test provider reports an empty token as "oauthToken system property not set" (tests)

`testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46-49` · Confidence: high

- Problem: The provider fetches the token from Keycloak and reads no such property, so the message would send a reader of a failed build the wrong way.
- Evidence:
  - fact: `OAuthTestTokenProvider.getToken` calls `fetchToken(request)` and reports an empty result as `oauthToken system property not set` (`:48`).
- Retest: The message says that the token endpoint returned no token.

### F38 nit: The token errors do not say whether the token came from `oauthToken` or from which provider class, and the channel binding error does not name `channelBinding=require` (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:134-136` · Confidence: high

- Evidence:
  - fact: Rendered for `oauthToken` with a trailing newline: `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.`
  - fact: `ConnectionFactoryImpl.java:389` `OAuth token provider returned no token` omits the provider class that the load error beside it names; `:1095` renders `Channel binding is not supported for OAuth authentication.`
- Proposed solution: For example: `The token from oauthToken is not a valid bearer token (RFC 6750 §2.1). Check for spaces, line breaks, or a "Bearer " prefix.` (for a provider, `The token from OAuth token provider com.example.P is not ...`); `OAuth token provider com.example.P returned no token`; and `Channel binding is not supported for OAuth authentication. Remove channelBinding=require.`
- Retest: Each of the three messages names the property (and for the provider, the class) the reader has to change.

### F49 nit, pre-existing: `Invalid SCRAM client initialization` drops the reason the SCRAM client gave (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:84-86` · Confidence: high

- Evidence:
  - fact: Run at the head against a stub server, `sslmode=disable` unless stated: a server offering only `SCRAM-SHA-256-PLUS` with `channelBinding=disable` gives 08004 `Invalid SCRAM client initialization`, cause null.
  - fact: `ScramAuthenticator.java:85` passes `e` as a `GT.tr` argument to a pattern with no placeholder and does not pass it as the cause.
  - fact: The merge base `15df70ef` also drops the exception (`ScramAuthenticator.java:78-80`); the change edits the `catch` line of this block.
- Suggestion:

  ```java
        throw new PSQLException(
            GT.tr("Invalid SCRAM client initialization"),
            PSQLState.CONNECTION_REJECTED, e);
  ```

- Retest: The exception for that input has the `IllegalArgumentException` as its cause.
- Disposition: extend_scope
- Follow-up: not filed

## Held until the code is settled

### F31 nit: The feature commit does not tell a user what OAuth requires: TLS or GSS, no channelBinding=require, and the new properties and requireAuth=oauth. (change-description)

no line · Confidence: high

- Problem: The commit message is the only description of the change; someone whose OAuth connection is refused cannot learn from it that the refusal is deliberate.
- Evidence:
  - fact: Commit 0895f0f body: "Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface"
- Proposed solution: In the body of 0895f0f, list the user-visible outcomes: the oauth* properties, requireAuth=oauth, refusal over an unencrypted connection unless oauthAllowUnencryptedConnection=true, and refusal with channelBinding=require. Fix "berarer" while there.
- Retest: The message of the feature commit states these outcomes.

## Older than this change

### F41 minor, pre-existing: A password request with no password configured is reported as `no password was provided by plugin null` (telemetry,naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:110-117` (outside the diff) · Confidence: high

- Problem: Without `authenticationPluginClassName`, which is the default, the message names a plugin that does not exist and not the `password` property. A client that set only `oauthToken` gets it from a server whose `pg_hba.conf` asks for `password` or `md5`.
- Evidence:
  - fact: Run at the head against a stub server, `sslmode=disable` unless stated: an MD5 request with no password, and a cleartext request with only `oauthToken` set, both give 08004 `The server requested password-based authentication, but no password was provided by plugin null`.
  - fact: `AuthenticationPluginManager.java:113-114` passes `PGProperty.AUTHENTICATION_PLUGIN_CLASS_NAME.getOrDefault(info)` whether or not it is set.
  - fact: `AuthenticationPluginManager.java:110-115` at the merge base `15df70ef` has the same message and argument.
- Reproducer:

  ```text
  jdbc:postgresql://host/db?user=u   (server asks for md5)
  # current:  ... no password was provided by plugin null
  # expected: ... no password was provided. Set the password property.
  ```

- Proposed solution: Name the plugin only when one is configured. Without one: `The server requested password-based authentication, but no password was provided. Set the password property.`
- Retest: With no password and no plugin, the error for an MD5 or cleartext request names `password` and contains no `null`; with a plugin that returns null, it names the plugin class.
- Disposition: follow_up
- Follow-up: not filed

### F45 minor, pre-existing: A runtime exception from `AuthenticationPlugin.getPassword` is reported as a driver bug, without naming the plugin (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/AuthenticationPluginManager.java:78` (outside the diff) · Confidence: high

- Evidence:
  - fact: Run at the head against a stub server that asks for a cleartext password: a plugin whose `getPassword` throws `IllegalStateException` gives 99999 `Something unusual has occurred to cause the driver to fail. Please report this exception.`
  - fact: `AuthenticationPluginManager.java:78` calls `authPlugin.getPassword(type)` with no handler, as it does at the merge base `15df70ef`.
- Proposed solution: Wrap it in a `PSQLException` that names the plugin class and keeps the cause.
- Retest: A plugin whose `getPassword` throws `IllegalStateException` yields an error that names the plugin class.
- Disposition: follow_up
- Follow-up: not filed

### F46 minor, pre-existing: A failed SSPI continuation step would be reported as `Something unusual has occurred`, not as an authentication failure (telemetry)

`pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:252` (outside the diff) · Confidence: medium

- Problem: The two earlier SSPI steps wrap `Win32Exception` in an SSPI error; this one does not, so a ticket the server side rejects in a later round would read as a driver bug.
- Evidence:
  - fact: `SSPIClient.java:252` calls `sspiContext.initialize(...)` outside any `try`; `startSSPI` catches `Win32Exception` around the same call and throws `Could not initialize SSPI security context`.
  - inference: `Win32Exception` is unchecked, so it would reach the catch-all in `Driver.java:322-329`. Not run: needs Windows.
  - fact: The call has no handler at the merge base `15df70ef` either.
- Proposed solution: Catch `Win32Exception` here as `startSSPI` does.
- Retest: A `Win32Exception` from the continuation step yields an SSPI authentication error with that cause.
- Disposition: follow_up
- Follow-up: not filed

### F47 minor, pre-existing: Under `gssEncMode=require`, a failed GSS authentication is reported as `An error occurred while setting up the GSS Encoded connection`, with the reason dropped (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:710-721` (outside the diff) · Confidence: high

- Problem: A missing ticket, a wrong service principal, and a server error all read the same, and the exception has no cause.
- Evidence:
  - fact: Run at the head against a stub server, `sslmode=disable` unless stated: the server accepts GSS encryption and the client has no Kerberos credentials, `gssEncMode=require`: 08P01 `An error occurred while setting up the GSS Encoded connection.`, cause null.
  - fact: `ConnectionFactoryImpl.java:710-721` catches `PSQLException ex`, reconnects only for `PREFER`, and otherwise falls through to a new exception that does not carry `ex`.
  - fact: The same catch and fallthrough are at the merge base `15df70ef`.
- Proposed solution: Rethrow `ex`, or attach it as the cause, when the mode is not `prefer`.
- Retest: With `gssEncMode=require` and no ticket, the exception chain contains the `GSSException` or `LoginException`; a server `ErrorResponse` during the GSS exchange reaches the caller with its message.
- Disposition: follow_up
- Follow-up: not filed

### F48 minor, pre-existing: `SSPI forced with gsslib=sspi, but SSPI not available` tells the user to set `loglevel=2`, which the driver does not read (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1046-1048` (outside the diff) · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:1047`: `"SSPI forced with gsslib=sspi, but SSPI not available; set loglevel=2 for details"`.
  - fact: No `loglevel` property exists; its successor `loggerLevel` is documented as ignored (`PGProperty.java:428-437`), and logging is configured through `java.util.logging`.
  - fact: The message is the same at the merge base `15df70ef`.
- Proposed solution: For example: `gsslib=sspi was requested, but SSPI is not available: it needs Windows with Waffle and JNA on the classpath. Remove gsslib=sspi, or set gsslib=gssapi, to use Java GSSAPI.`
- Retest: The message names no property the driver ignores.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Do `jdbc4.OAuthTest` and the CI `oauth` matrix rows pass against a real PostgreSQL 18 and Keycloak? Neither was run for lack of a server, and a failing row would be a further finding.
- Do the OAuth RFCs say what F3 and F19 rely on? The RFC claims behind them come from memory, not from the text, and could change their severity or drop them.
