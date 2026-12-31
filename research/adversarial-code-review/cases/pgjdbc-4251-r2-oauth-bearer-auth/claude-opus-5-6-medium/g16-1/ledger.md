# Review ledger: feat: add OAuth Bearer authentication support

https://github.com/pgjdbc/pgjdbc · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (4 major, 34 minor, 8 nit)
Axes run: correctness (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), security (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 1602 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), problem-fit (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), simplicity (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), concurrency-lifecycle (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (diff coverage and mutation on :postgresql: 179/203 changed lines executed, 78/102 branches; 178 mutants, 122 killed, 50 survived, 6 not reached; mutation narrowed to 27 test classes), family-sweep (fam-1 (authentication message bounds) swept, root-cause finding F49; no family failed or was left out); skipped: performance (the changed code runs once per connection attempt, beside network round trips, and adds no loop over items and no cache key), result-fidelity (the change computes no value that users read as a result), formats (the change defines no hand-written configuration format; the Compose and workflow files use existing ones), helm-charts (no Helm chart is touched), agent-instructions (no instruction file or decision record is touched); failed: none

## Class C1: OAuth decisions on the connection path have no test that runs without the Docker setup

Root cause: The new tests reach the connection path only through PostgreSQL 18 with Keycloak, so cases that need another server reply or a refused token were left out; a scripted local server would cover them all.

### F3 major: The choice between OAuth, SCRAM, and refusal is tested only where the server offers OAuth and a token is set (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1093` · Confidence: high

- Problem: Untested are: `requireAuth=oauth` against a SCRAM server, `!oauth` against a server that offers both, `!scram-sha-256` against a SCRAM server, and an OAuth server with no token configured. In the first, a regression would make the driver answer with the password although the user allowed only OAuth.
- Evidence:
  - fact: The full suite, OAuth tests included, never runs lines 1164-1171, and line 1129, `&& AuthMethod.isAllowed(authMethods, AuthMethod.SCRAM_SHA_256)`, has 1 of 2 branches covered.
  - fact: PIT at the reviewed head: the mutants that replace `isOAuthConfigured(info)` (line 1086), `scramOffered` (line 1128), and the `isAllowed` check for SCRAM (line 1129) with `true` survive.
  - fact: Against a scripted local server that offers only `SCRAM-SHA-256`, `requireAuth=oauth` is refused at the reviewed head with nothing sent. With the line 1129 check removed, the driver sends the SCRAM initial response, and a test asserting the refusal fails.
  - fact: The other three combinations also behave correctly at the reviewed head against a scripted server, so only the tests are missing.
- Reproducer:

  ```java
  // the server offers only SCRAM-SHA-256 and records what the client sends
  props.setProperty("password", "secret");
  props.setProperty("oauthToken", "static");
  props.setProperty("requireAuth", "oauth");
  assertThrows(PSQLException.class, () -> DriverManager.getConnection(url, props));
  assertEquals("", received);
  ```

- Proposed solution: Add a scripted server on a local `ServerSocket` that sends one `AuthenticationSASL` message and records what the client sends; it needs neither PostgreSQL 18 nor Keycloak, so its tests run in every build. With it, cover each combination of offered mechanisms, configured token, and `requireAuth` that leads to a different outcome, asserting what the driver sent or why it refused.
- Retest: Tests exist for: SCRAM only with `requireAuth=oauth` (refused, nothing sent); SCRAM only with `!scram-sha-256` (refused, nothing sent); both offered with a token and `!oauth` (SCRAM sent); `OAUTHBEARER` only with no token (refused, nothing sent). The first two fail when the `isAllowed` check for SCRAM is removed.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F4 major: No test connects with a plain-HTTP `oauthIssuer`, so deleting the HTTPS check from the connection path fails nothing (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377` · Confidence: high

- Problem: `ValidateOAuthIssuerTest` calls the helper directly. If the call in `resolveOAuthToken` is lost, or moves after `getToken`, the client secret goes to an unprotected issuer and the suite stays green.
- Evidence:
  - fact: PIT at the reviewed head, line 377: `survived: removed call to org/postgresql/core/v3/ConnectionFactoryImpl::validateOAuthIssuer, in resolveOAuthToken`; the only test that reaches it is `OAuthTest.tokenProvider`, which sets `oauthAllowInsecureIssuer=true`.
  - fact: `docs/content/documentation/use.md:558-559` promises `By default, a non-HTTPS issuer is rejected with an error at connection time`.
  - fact: The case below, run against a scripted local server, passes at the reviewed head and fails with the call removed (`expected: <22023> but was: <08001>`), while all 9 cases of `ValidateOAuthIssuerTest` still pass.
- Reproducer:

  ```java
  // the server offers OAUTHBEARER
  props.setProperty("oauthIssuer", "http://issuer.example");
  props.setProperty("oauthTokenProviderClassName", RecordingProvider.class.getName());
  PSQLException e = assertThrows(PSQLException.class, () -> DriverManager.getConnection(url, props));
  assertEquals("22023", e.getSQLState(), e.getMessage());
  assertFalse(RecordingProvider.called);
  ```

- Proposed solution: Test through a connection that the driver refuses before it calls `getToken`. The scripted server that F3 asks for covers this case; if F3 is deferred, this case is deferred with it.
- Retest: A test that connects with an `http://` issuer, a recording provider, and no `oauthAllowInsecureIssuer` asserts SQLState `22023` and that the provider was not called; it fails when the `validateOAuthIssuer(info)` call is removed or placed after `getToken`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F28 minor: No test sets both `oauthToken` and `oauthTokenProviderClassName`, so the documented precedence of the static token is unchecked (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-366` · Confidence: high

- Problem: A change that asks the provider first would pass the suite and authenticate users with a different token from the one they configured.
- Evidence:
  - fact: `docs/content/documentation/use.md:545-546` says `oauthToken` `Takes precedence over oauthTokenProviderClassName`, and the Javadoc of `OAUTH_TOKEN` says `Takes priority over token provider`.
  - fact: In `OAuthTest`, six tests set only `OAUTH_TOKEN`, one, `invalidToken`, sets an invalid one, and `tokenProvider` sets only the provider. The helpers in `TestUtil` add the provider only where neither property is set.
  - fact: The case below passes at the reviewed head against a scripted local server and fails when `resolveOAuthToken` prefers the provider (`expected: <false> but was: <true>`).
- Reproducer:

  ```java
  // the server offers OAUTHBEARER and records the SASLInitialResponse
  props.setProperty("oauthToken", "static");
  props.setProperty("oauthTokenProviderClassName", RecordingProvider.class.getName());
  assertThrows(PSQLException.class, () -> DriverManager.getConnection(url, props));
  assertFalse(RecordingProvider.called);
  assertTrue(received.contains("Bearer static"), received);
  ```

- Proposed solution: Add the case with both properties set, asserting the token the server received. The scripted server that F3 asks for covers this case; if F3 is deferred, this case is deferred with it.
- Retest: A test sets both properties and asserts that the token sent is the static one and that the provider was not called; it fails when `resolveOAuthToken` checks the provider first.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F29 minor: No test checks that the driver wipes the token array, which the `OAuthTokenProvider` contract promises (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1113-1116` · Confidence: high

- Problem: Implementers are told to return a new array on every call because of this. If the wipe is lost, the token stays in memory and nothing fails.
- Evidence:
  - fact: PIT at the reviewed head, line 1115: `survived: removed call to java/util/Arrays::fill, in doAuthentication`, reached by 5 tests.
  - fact: The Javadoc of `OAuthTokenProvider.getToken` says `the driver will wipe the contents of the array returned by this method after it has been used for authentication`.
  - fact: The case below passes at the reviewed head against a scripted local server and fails with the `Arrays.fill` removed (`array contents differ at index [0]`).
- Reproducer:

  ```java
  // the server offers OAUTHBEARER; KeepingProvider returns, and keeps, "provided".toCharArray()
  props.setProperty("oauthTokenProviderClassName", KeepingProvider.class.getName());
  assertThrows(PSQLException.class, () -> DriverManager.getConnection(url, props));
  assertArrayEquals(new char[8], KeepingProvider.returned);
  ```

- Proposed solution: Let a test provider keep the array it returns, and assert after the attempt that every element is zero. The scripted server that F3 asks for covers this case; if F3 is deferred, this case is deferred with it.
- Retest: A test keeps the array its provider returned and asserts that it holds only zeros after the attempt, for a token that was sent and for one that `buildTokenMessage` rejects, such as `has space`; it fails with the `Arrays.fill(oauthToken, (char) 0)` removed.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F30 minor: No test covers a provider that cannot be loaded or that returns no token (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:369-391` · Confidence: high

- Problem: These are the first mistakes a user of the plugin interface makes, and the messages for them can break unnoticed.
- Evidence:
  - fact: The full suite never runs lines 371-373 (`Unable to load OAuth token provider {0}`) or 388-389 (`OAuth token provider returned no token`).
  - fact: PIT, line 387: replacing the `token.length == 0` check with `false` survives.
  - fact: The interface says of the return value `the token; must not be null`.
- Reproducer:

  ```java
  // the server offers OAUTHBEARER; EmptyProvider returns new char[0]
  props.setProperty("oauthTokenProviderClassName", EmptyProvider.class.getName());
  PSQLException e = assertThrows(PSQLException.class, () -> DriverManager.getConnection(url, props));
  assertEquals("08004", e.getSQLState(), e.getMessage());
  assertEquals("", received);
  ```

- Proposed solution: Add one case each for an unknown class, a `null` token, and an empty token, asserting the SQLState and that nothing was sent. The scripted server that F3 asks for covers this case; if F3 is deferred, this case is deferred with it.
- Retest: Tests assert `22023` for an unknown provider class, and `08004` with nothing sent for a provider that returns `null` and for one that returns an empty array; the last two fail when the check on line 387 is removed.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F31 minor: The new protocol-order errors for SASL messages have no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1202` · Confidence: high

- Problem: A server that sends `AuthenticationSASLFinal` after the OAuth token, or a continue or final message before any mechanism was chosen, must get a protocol violation. The final message is what completes a SCRAM exchange, so accepting it for OAuth would be a wrong state transition.
- Evidence:
  - fact: The full suite never runs lines 1184-1185, 1195-1197, or 1200-1201.
  - fact: With a scripted local server, the driver fails with `08P01` as intended for `AuthenticationSASLFinal` after the token, and for a continue and a final message with no `AuthenticationSASL` before them; no test in the change records that.
- Proposed solution: Add one case per invalid transition, asserting `PROTOCOL_VIOLATION`. The scripted server that F3 asks for covers this case; if F3 is deferred, this case is deferred with it.
- Retest: Tests assert `08P01` for `AuthenticationSASLFinal` after the OAuth token, and for `AuthenticationSASLContinue` and `AuthenticationSASLFinal` sent with no `AuthenticationSASL` before them.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Findings without a class

### F1 major: A DataSource configured with `setOAuthToken` or `setOAuthClientSecret` exposes the secret in `DatabaseMetaData.getURL()` and in FINE logs (security)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577` · Confidence: high

- Problem: Any code that holds a connection, and any tool that records the JDBC URL (connection pools, tracing, monitoring), can read a reusable bearer token or the long-lived client secret. The data source's `password` does not leak this way.
- Evidence:
  - fact: `getUrl()` appends every property that is set: `for (PGProperty property : PGProperty.values()) { if (property.isPresent(properties)) {` (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1488). `password` is a separate field and is passed as an argument: `DriverManager.getConnection(getUrl(), user, password)` (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:99).
  - fact: The URL is then stored as `creatingURL` and returned by `PgConnection.getURL()` (pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:715) and `PgDatabaseMetaData.getURL()` (pgjdbc/src/main/java/org/postgresql/jdbc/PgDatabaseMetaData.java:122).
  - fact: It is logged at FINE by `Connecting with URL: {0}` (pgjdbc/src/main/java/org/postgresql/Driver.java:294) and by the created/failed messages (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:101-107).
  - fact: Run against a stub server with `PGSimpleDataSource`: `getMetaData().getURL()` returned a URL with `oauthClientSecret=CLIENT-SECRET&oauthToken=TOKEN-SECRET`; the password, also set, was absent.
  - fact: `setSslPassword` already puts `sslpassword` into the same URL, so the leak follows an older pattern, but the token and the client secret are new secrets that this change adds to it.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPassword("PASSWORD-SECRET");
  ds.setOAuthToken("TOKEN-SECRET");
  ds.setOAuthClientSecret("CLIENT-SECRET");
  String url = ds.getUrl(); // the same string DatabaseMetaData.getURL() returns
  // current:  ...?oauthClientSecret=CLIENT-SECRET&oauthToken=TOKEN-SECRET
  // expected: neither secret is present, as for the password
  ```

- Proposed solution: Keep `oauthToken` and `oauthClientSecret` out of the URL the data source builds, and hand them to the driver in the connection `Properties`, as `password` is handed over separately.
- Retest: With both `setOAuthToken` and `setOAuthClientSecret` set, `connection.getMetaData().getURL()` and the FINE records of `Driver` and `BaseDataSource` contain neither value, and the connection still authenticates with the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F2 major: The DataSource accessors are named `setOAuth…`, so pools and frameworks cannot set any of the nine `oauth…` properties by its documented name (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: `setOAuthToken` defines the bean property `OAuthToken`, not `oauthToken`. Once a release ships these public methods, they can only be fixed by adding aliases.
- Evidence:
  - fact: `HikariCP` 7.0.2 `PropertyElf.setTargetFromProperties(new PGSimpleDataSource(), {oauthToken=v})` throws `Property oauthToken does not exist on target class org.postgresql.ds.PGSimpleDataSource`; the same call with `sslMode` or with the undocumented name `OAuthToken` succeeds.
  - fact: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists `OAuthToken`, `OAuthIssuer`, `OAuthTokenProviderClassName`, and the other six under a capital `OA`.
  - fact: Most setters in `BaseDataSource` match their property name, such as `setSslMode` and `setGssEncMode`; `setUseSpNego` is an older exception. `PGPropertyTest.dataSourceProperties` compares the names with `String.CASE_INSENSITIVE_ORDER`, so it does not report the mismatch.
- Reproducer:

  ```java
  HikariConfig config = new HikariConfig();
  config.setDataSourceClassName("org.postgresql.ds.PGSimpleDataSource");
  config.addDataSourceProperty("oauthToken", token);
  new HikariDataSource(config);
  // current:  RuntimeException: Property oauthToken does not exist on target class ...PGSimpleDataSource
  // expected: the token is set, as it is for "sslMode" or "requireAuth"
  ```

- Proposed solution: Name the accessors after the properties: `getOauthToken`/`setOauthToken`, `setOauthIssuer`, `setOauthTokenProviderClassName`, and likewise for the other six.
- Retest: For each of the nine `oauth*` constants of `PGProperty`, `Introspector.getBeanInfo(PGSimpleDataSource.class)` has a writable property whose name equals `PGProperty.getName()`, for example `oauthToken` and `oauthAllowUnencryptedConnection`; HikariCP `dataSourceProperties` accepts both.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F5 minor: With `sslmode=allow`, OAuth is refused on the plaintext attempt and the driver never retries over TLS (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1099-1101` · Confidence: high

- Problem: This happens whenever a plain `host … oauth` rule accepts the plaintext startup, even if the server supports TLS. The error then advises `oauthAllowUnencryptedConnection=true`, although `sslmode=prefer` or `require` connects.
- Evidence:
  - fact: `checkTransportEncryption` throws `PSQLState.CONNECTION_REJECTED` (08004), while `openConnectionImpl` calls `tryConnectWithSsl` for `SslMode.ALLOW` only on `INVALID_AUTHORIZATION_SPECIFICATION` (28000) or an `IOException` (`ConnectionFactoryImpl.java:451-466`).
  - fact: Run against a stub server that accepts TLS and offers OAUTHBEARER: `sslmode=allow`, with `oauthToken` and with a token provider, opened one connection, sent no SSLRequest, and failed with 08004. `prefer` and `require` authenticated over TLS. When the server answered the plaintext attempt with 28000, `allow` did open a second connection with TLS.
  - fact: The comment on `tryConnectWithSsl` reads `plaintext is tried first, but if the server rejects it (e.g. the database requires SSL), the driver upgrades to SSL`.
- Reproducer:

  ```java
  // server: ssl=on, pg_hba.conf: host all all all oauth ...
  DriverManager.getConnection("jdbc:postgresql://localhost/test?user=testoauth&sslmode=allow&oauthToken=" + token);
  // current:  PSQLException: OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) ...
  // expected: connects over TLS, as sslmode=prefer does
  ```

- Proposed solution: The retry decision treats the driver's own refusal of an unencrypted transport as final. Under `allow`, it should count as a failed plaintext attempt and lead to the TLS attempt. Changing the SQLState to 28000 alone is not enough: under `prefer`, that adds a pointless plaintext retry.
- Retest: With a TLS-capable server and a `host all all all oauth` line, `sslmode=allow` with a valid token connects over TLS, both with `oauthToken` and with `oauthTokenProviderClassName`. If the TLS attempt also fails, the connection fails and no token was sent in plaintext; `sslmode=disable` still fails without sending the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F6 minor: The encryption check lets the bearer token go to a server whose certificate was never verified, also under the default `sslmode=prefer`, and nothing tells the user (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53-57` · Confidence: medium

- Problem: An attacker who can intercept the connection presents a self-signed certificate, offers OAUTHBEARER, and receives a token that can be replayed against the real server until it expires.
- Evidence:
  - fact: The check accepts any TLS socket: `if (pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()) {` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55).
  - fact: Without `sslmode` or `ssl`, `SslMode.of` returns `PREFER` (pgjdbc/src/main/java/org/postgresql/jdbc/SslMode.java:70), and `LibPQFactory` then installs a trust manager that validates nothing: `if (!sslMode.verifyCertificate()) {` ... `new NonValidatingTM()` (pgjdbc/src/main/java/org/postgresql/ssl/LibPQFactory.java:183-185).
  - fact: Run against a stub server with a self-signed `CN=attacker` certificate: with `sslmode` unset, `prefer`, and `require`, the server received `auth=Bearer TOKEN`, and the driver logged no warning.
  - fact: `use.md:152` documents that `require`, `allow`, and `prefer` do not check the certificate, and cleartext password authentication sends the password under the same modes. The behavior is thus consistent with the driver's `sslmode` contract, but the OAuth entries (`use.md:544-577`) state only the encryption requirement.
  - inference: RFC 6750 section 5.3 requires the client to validate the TLS certificate chain before it sends a bearer token (no local copy was available to quote).
- Reproducer:

  ```java
  // The server presents a self-signed certificate and offers OAUTHBEARER.
  Properties props = new Properties();
  props.setProperty("user", "u");
  props.setProperty("oauthToken", "TOKEN-SECRET");
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + port + "/db", props);
  // current:  the server receives "auth=Bearer TOKEN-SECRET"
  // expected: the driver refuses (or at least warns) before it sends the token
  ```

- Proposed solution: Tell users in the `oauthToken` and `oauthTokenProviderClassName` entries of `use.md` to set `sslmode=verify-full`, and log a warning when a token is sent over TLS without certificate verification, as the change does for a plaintext connection. Refusing such a connection by default is stricter, but needs an opt-out and a decision about custom `sslfactory` classes.
- Retest: With a self-signed certificate, `oauthToken` with `sslmode` unset, and separately with `sslmode=require`, either fails or logs a warning, and `use.md` names `verify-full` for OAuth; `sslmode=verify-full` with a trusted certificate authenticates without a warning.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F7 minor: The OAuth exchange accepts repeated and out-of-order SASL messages, so a server can make the driver request and send tokens without limit (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1096-1105` · Confidence: high

- Problem: A hostile or broken server that repeats AuthenticationSASL causes one `getToken` call to the identity provider per message within a single connection attempt. After it has reported the token as rejected, the driver also accepts further error results and even AuthenticationOk.
- Evidence:
  - fact: Each AUTH_REQ_SASL message creates a new authenticator and resolves the token again; nothing checks whether an exchange has started: `oauthAuthenticator = new OAuthAuthenticator(pgStream, allowUnencrypted);` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1101).
  - fact: AUTH_REQ_SASL_CONTINUE checks only `if (oauthAuthenticator != null) {` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1177), so it is accepted any number of times.
  - fact: Run against a stub server that sent AuthenticationSASL 100 times and then AuthenticationOk: the connection opened and the provider had been called 100 times.
  - fact: Run with `requireAuth=oauth` and a stub server that sent three error results and then AuthenticationOk: the connection opened, although the driver had logged `Server rejected OAuth bearer token` three times.
- Proposed solution: Track the state of the OAuth exchange: reject a second AuthenticationSASL, accept one error result after the token was sent, and after it accept only ErrorResponse. Report anything else as `PROTOCOL_VIOLATION`, as the change does for a SASL message with no exchange in progress.
- Retest: With a stub server, a second AuthenticationSASL fails with `PROTOCOL_VIOLATION` after one `getToken` call; a second AuthenticationSASLContinue, and an AuthenticationOk after an AuthenticationSASLContinue, also fail.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F9 minor: The unencrypted-connection error offers only the insecure override, not TLS (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-62` · Confidence: high

- Problem: The usual fix is to turn on TLS, but the only setting the message names is the one that sends the token in plaintext.
- Evidence:
  - fact: Rendered for `sslmode=disable&oauthToken=…`: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).`
- Proposed solution: Name the secure settings first: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS). Set sslmode=verify-full or gssEncMode=require. For testing only, oauthAllowUnencryptedConnection=true sends the token unencrypted.` `OAuthAuthenticatorTest` asserts the old text.
- Retest: The message for a plaintext connection names a setting that encrypts the connection as well as the override.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F10 minor: The reason the server rejects a token goes only to a `WARNING` log, and the exception does not carry it (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79-84` · Confidence: high

- Problem: The caller gets `OAuth bearer authentication failed` with no status or required scope, while the library writes a warning to the host's log for a failure it also throws. A pool with an expired token repeats that warning on every attempt.
- Evidence:
  - fact: Against a stub server that sends the RFC 7628 error result, the driver logs `WARNING: Server rejected OAuth bearer token: {"status":"invalid_token","openid-configuration":…,"scope":"db"}` and throws only `FATAL: OAuth bearer authentication failed for user "u"`.
  - fact: Other server authentication errors are logged at `FINEST` (`<=BE ErrorMessage({0})`) and thrown.
- Proposed solution: Keep the server's error result until its ErrorResponse arrives, attach it to the thrown exception, for example as a suppressed exception with the text `Server rejected the OAuth bearer token: {"status":"invalid_token","scope":"db"}`, and log it at `FINE` or lower. Escape control characters in the server's text in both places.
- Retest: After a rejected token, the `PSQLException` or one attached to it contains the server's `status` and `scope`, and the default logging configuration prints nothing.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F14 minor: The null-token branches cannot be reached, and the discovery support that their comment claims does not work (comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1126` · Confidence: high

- Problem: `resolveOAuthToken` cannot return null here. A maintainer who adds discovery by returning null, as the comment suggests, gets a driver that sends nothing and waits for a server that waits for the client.
- Evidence:
  - fact: The branch is entered only when `isOAuthConfigured(info)` is true, and `resolveOAuthToken` then returns the static token, returns a non-empty provider token, or throws.
  - fact: The comment says `Following code already has support for that, even though it's not used yet`, but `handleAuthenticationSASL`, the only call that sends SASLInitialResponse, runs only under `if (oauthToken != null)`.
  - fact: `BuildTokenMessageTest.nullToken` and `emptyToken` are the only callers that pass null or an empty token to `buildTokenMessage`.
  - inference: The wait follows from reading; no input reaches it today.
- Proposed solution: Make `resolveOAuthToken` return a non-null token, drop the three checks and the two comments about discovery, and make `buildTokenMessage` take a non-null token. Discovery can add its own message when it is implemented.
- Retest: The SASL branch has no path that sends no response, and no comment claims discovery support the code lacks.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F15 minor: The encryption requirement is cited as RFC 7628 §4, which holds the examples, and the CI comment cites `RFC 7632 Section 3` (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-67` · Confidence: medium

- Problem: The citation is the only reason the user is given for the refused connection, and it leads to a section that does not state the requirement.
- Evidence:
  - fact: §4 is cited in OAuthAuthenticator.java:61 and :66, PGProperty.java:495, and use.md:575, and in the expected strings of OAuthAuthenticatorTest and OAuthTest.
  - fact: .github/workflows/matrix.mjs:359 gives another source for the same rule: `OAuth requires SSL according to RFC 7632 Section 3.`
  - inference: From memory of the RFC, whose text was not available to this review: Section 4 is titled `Examples`, and Section 3 defines the mechanisms and ties OAUTHBEARER to TLS through RFC 6750.
- Proposed solution: Check the section in the RFC and cite the one that states the requirement, by memory §3, in all these places, including `matrix.mjs`, which names the wrong RFC. The error does not need the citation; the warning then reads `OAUTHBEARER is being used over an unencrypted connection. This violates RFC 7628 §3. DO NOT USE THIS CONFIGURATION IN PRODUCTION!`
- Retest: Every citation of the requirement names the same RFC and section, and that section states it; no `RFC 7632` remains.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F16 minor: The comments on the SASLContinue handling say that it `Parses` the payload and ends a `failed discovery exchange`, but the code logs a token rejection and answers it (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79-91` · Confidence: high

- Problem: The driver performs no discovery, and the comment of the method that sends the reply does not mention it.
- Evidence:
  - fact: `handleAuthenticationSASLContinue` reads the string, logs `Server rejected OAuth bearer token: {0}` at WARNING, and calls `sendDummyResponse()`; it parses nothing.
  - fact: The driver always sends a token before this message can arrive, so the exchange that failed is the authentication.
- Suggestion:

  ```java
     * Logs the server's OAuth error result and sends the reply that lets the server end the failed
     * exchange with an ErrorResponse. Per RFC 7628, the server sends AuthenticationSASLContinue only to
     * report such an error.
     */
    void handleAuthenticationSASLContinue(int length) throws IOException, PSQLException {
      String json = pgStream.receiveString(length);
      LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json);

      sendDummyResponse();
    }

    /**
     * Sends a SASLResponse with a single 0x01 byte, required by RFC 7628 section 3.2
     * to complete the client's side of the failed authentication exchange.
  ```

- Retest: The comments name the warning and the reply, and do not mention discovery.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F17 minor: The option entries leave out what else an OAuth connection needs: TLS, no `channelBinding=require`, and how to write a provider (docs-pages)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Problem: A user who sets only `oauthToken`, as the entry suggests, gets an error on a server without TLS, and one who has `channelBinding=require` gets another. A provider author is not told which constructor the class needs.
- Evidence:
  - fact: The `oauthToken` and `oauthTokenProviderClassName` entries do not mention encryption or `oauthAllowUnencryptedConnection`.
  - fact: With `channelBinding=require` the driver throws `Channel binding is not supported for OAuth authentication.` (`ConnectionFactoryImpl.java:1095`); neither the `channelBinding` entry nor the OAuth entries mention OAuth and channel binding together.
  - fact: `ObjectFactory.instantiate` looks for a public constructor that takes `Properties`, then for a no-argument one; the `socketFactory` entry in `use.md` states its constructor requirement.
  - fact: The documentation has no example `OAuthTokenProvider`.
- Proposed solution: State in the `oauthToken` and `oauthTokenProviderClassName` entries that the connection must use TLS or GSS encryption, say in the `channelBinding` entry that `require` rejects OAuth, and document the provider's constructor with a short example.
- Retest: A reader of the `oauthToken` entry learns that encryption is required, a reader of the `channelBinding` entry learns that `require` excludes OAuth, and a reader of the provider entry learns which constructors are accepted.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F18 minor: The connection property table in `README.md` lacks the nine `oauth*` properties, and its `requireAuth` row omits `oauth` (change-reach,docs-pages)

`README.md:160` (outside the diff) · Confidence: high

- Evidence:
  - fact: `README.md:160` says `Supported: password, md5, gss, sspi, scram-sha-256, none.`; the change adds `oauth` to the same list in `PGProperty` and `use.md`.
  - fact: `grep -i oauth README.md` finds nothing, while the comparable `authenticationPluginClassName` has a row at `README.md:161`. The table already lacks some older properties, such as `scramMaxIterations`.
- Proposed solution: Add `oauth` to the `requireAuth` row, and rows for the new properties beside `authenticationPluginClassName`.
- Retest: The `requireAuth` row lists `oauth`, and the table has the new properties.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F21 minor: `TESTING.md` lists the environment variables of the test server but not `OAUTH`, and nothing documents how to run the OAuth tests (change-reach,docs-pages)

`TESTING.md:56-61` (outside the diff) · Confidence: high

- Problem: The OAuth tests are skipped unless `enable_oauth_tests` is set, so a contributor who starts the OAuth server and runs `./gradlew test` sees them skipped with no hint. The mode that routes the suite through OAuth, `-DauthMode=oauth`, appears only in `matrix.mjs`.
- Evidence:
  - fact: TESTING.md repeats the header of docker/bin/postgres-server, to which this change adds `OAUTH` and an example; the copy has neither.
  - fact: TESTING.md §9 documents the equivalent setup for the SCRAM tests.
  - fact: `assumeOAuthTestsEnabled` checks the system property `enable_oauth_tests` and gives no skip message.
- Proposed solution: Add `OAUTH` to the list, and a short section beside `SCRAM authentication tests` with the server command, `-Denable_oauth_tests=true`, and the `authMode` flag.
- Retest: `TESTING.md` names `OAUTH`, `enable_oauth_tests`, `authMode`, and the commands that start the server and run the OAuth tests.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F22 minor: `-DauthMode=oauth` on the Gradle command line never reaches the test JVM, so a local run uses the ordinary password suite without saying so (tests,docs-pages)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: Against a server started for OAuth, a developer who copies the CI flag sees the suite pass without OAuth.
- Evidence:
  - fact: `TestUtil.isOAuthMode()` reads `System.getProperty("authMode", "default")` in the test JVM; the list in `build-logic.test-base.gradle.kts` holds `enable_oauth_tests` and no `authMode`.
  - fact: Run at the reviewed head with `-DauthMode=oauth -Denable_oauth_tests=true`: a test that prints both properties shows `authMode=null` and `enable_oauth_tests=true`.
  - fact: CI is not affected: it passes `-DauthMode=oauth` through `_JAVA_OPTIONS`, which every JVM reads.
- Suggestion:

  ```text
          "enable_oauth_tests", "authMode")) {
  ```

- Retest: A test run with `./gradlew :postgresql:test -DauthMode=oauth` has `TestUtil.isOAuthMode()` returning true, shown by `DriverTest.connect` being skipped.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F23 minor: The OAuth test setup installs a `.deb` from a mutable `latest` release as root, without checking its digest (security)

`docker/postgres-server/scripts/entrypoint.sh:61-66` · Confidence: high

- Problem: Whoever can replace that release asset runs code as root in the test container of every contributor and CI job that enables OAuth. A changed nightly build can also break CI with no change in this repository.
- Evidence:
  - fact: `local deb_url="https://github.com/Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb"`, then `wget` and `apt-get install -y /tmp/pg_oidc_validator.deb` (docker/postgres-server/scripts/entrypoint.sh:63-65); no checksum or signature is checked.
  - fact: The workflow pins its actions by commit, such as `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6.1.0` (.github/workflows/main.yml).
- Proposed solution: Download a fixed release and verify its SHA-256 before installing it. If the publisher offers only the rolling `latest` asset, check a recorded digest, so that a replaced file stops the setup instead of running.
- Retest: The script names an expected digest, and a downloaded file with other content stops the setup before `apt-get install`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F24 minor: In the only example of the new options, `oauthIssuer` holds the token endpoint and `oauthClientSecret` the user's password (naive-reader,vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:58-63` · Confidence: high

- Problem: The issuer is the authorization server's identifier URL, and the client secret authenticates the client. A user who copies the test provider or its configuration gets both meanings wrong; no comment warns of it.
- Evidence:
  - fact: `TestUtil.java:59` sets `OAUTH_ISSUER` to `http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token`, while the server's own rule in `entrypoint.sh:77` has `issuer=http://keycloak:8080/realms/pgjdbc`.
  - fact: `OAuthTestTokenProvider.fetchToken` sends `request.getClientSecret()` as the form field `password`; in `realm.json` the client is a `publicClient` and `testoidc-password` is the user's password.
  - fact: The change's own documentation defines `oauthIssuer` as `URL of the OAuth issuer (authorization server)`.
- Proposed solution: Set the issuer to `http://localhost:8080/realms/pgjdbc` and derive the token endpoint from it in the test provider. Read the user's password from a test property of its own. If the tests keep the shortcut, say so in the class comment of `OAuthTestTokenProvider`.
- Retest: `TestUtil.getOAuthIssuer()` returns the realm URL and no test sends the client secret as a user's password, or the class comment of `OAuthTestTokenProvider` states both substitutions.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F32 minor: `requireAuthForbidsOAuth` passes for any `08004` error, so it does not show that `requireAuth` caused the refusal (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174-179` · Confidence: high

- Problem: The generic `none of them configured or supported` error and the unencrypted-connection error carry the same SQLState. The code adds a branch only to report the specific reason, and a server without TLS would make this test pass even if `requireAuth` were ignored.
- Evidence:
  - fact: PIT at the reviewed head, line 1162: `survived: removed call to org/postgresql/core/AuthMethod::checkAuth`, reached only by `OAuthTest.requireAuthForbidsOAuth`; both mutants of `if (oauthOffered)` on line 1161 survive too.
  - fact: `ConnectionFactoryImpl.java:1158-1160` says the branch is there to `surface that specific reason instead of the generic "not configured or supported" message`.
  - fact: The test does not set `oauthAllowUnencryptedConnection`, and `OAuthAuthenticator` throws `PSQLState.CONNECTION_REJECTED` on a plaintext connection.
- Proposed solution: Compare the message with `GT.tr("Authentication method is not allowed by requireAuth")`, which holds in every locale, and set `oauthAllowUnencryptedConnection=true` so that `requireAuth` is the only reason left to refuse.
- Retest: The test fails when the `checkAuth(authMethods, AuthMethod.OAUTH)` call on line 1162 is removed, and, on a server without TLS, when `!oauth` is ignored.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F33 minor: `BuildTokenMessageTest` has no token with `=` before the end and none with a non-ASCII letter (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50` · Confidence: high

- Problem: Those are the two partitions where a loosened token pattern does harm: `=` is legal only as trailing padding, and the driver narrows each character with `(byte) c`, so an accepted `Ł` (U+0141) would be sent as `A`.
- Evidence:
  - fact: With the pattern changed to `[\\p{L}A-Za-z0-9._~+/=-]+`, which accepts both `a=b` and `Łbc`, all 11 cases of the class still pass.
  - fact: `OAuthAuthenticator.java` declares `Pattern.compile("[A-Za-z0-9._~+/-]+=*")` and writes `msg.put((byte) c)`.
- Suggestion:

  ```java
        "back\\slash",
        "pad=ding",
        "=",
        "\u0141bc",
  ```

- Retest: `invalidToken` has rows for `=` before another character, for `=` alone, and for a non-ASCII letter, and fails with the pattern `[\\p{L}A-Za-z0-9._~+/=-]+`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F34 minor: Every accepted connection in `OAuthTest` sets `oauthAllowUnencryptedConnection=true`, so the default setup over TLS is never shown to work (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:99-110` · Confidence: high

- Problem: The recommended production setup is TLS with the override unset. Only mocks cover it, so a defect in how the real socket is recognized as encrypted would refuse every secure connection with no test failing.
- Evidence:
  - fact: `staticToken`, `tokenProvider`, `requireAuthAllowsOAuth`, and `unencryptedConnectionAllowed` set the override. The tests that leave it unset all expect a refusal.
  - fact: `OAuthAuthenticatorTest` covers TLS with `when(pgStream.getSocket()).thenReturn(sslSocket)` on a mocked `PGStream`.
- Proposed solution: Add a case under `assumeSslTestsEnabled()` with `sslmode=require` and a valid token, leaving the override unset, that checks `current_user`.
- Retest: A test connects with `sslmode=require`, a valid token, and no `oauthAllowUnencryptedConnection`, and fails when `checkTransportEncryption` treats the real TLS socket as unencrypted.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F35 minor: No test reads back what the new `BaseDataSource` OAuth accessors store (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1565-1577` · Confidence: high

- Problem: A setter that writes the neighboring property, an easy slip in nine near-identical pairs, passes `PGPropertyTest`. The `oauth=all` CI job uses eight of the setters through `TestUtil.configureOAuthIfNeeded`, but never `setOAuthToken`, and no test asserts on a getter's value.
- Evidence:
  - fact: PIT at the reviewed head: removing the `PGProperty.set` call survives in all nine setters, and replacing the return value survives in all nine getters; the only test that reaches them is `PGPropertyTest.dataSourceProperties`.
  - fact: `PGPropertyTest.dataSourceProperties` writes back the default it has just read and asserts nothing about it.
  - fact: The `oauth=all` mode was not part of the mutation run.
- Proposed solution: Give each accessor pair a distinct value and assert it through both the getter and `getProperty(name)`, in one parameterized test or by extending the loop in `dataSourceProperties`.
- Retest: For each of the nine properties a test sets a non-default value through the setter and reads the same value from the getter and from `getProperty`; it fails when `setOAuthScope` writes `oauthUsername`, and when `setOAuthToken` stores nothing.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F36 minor: `WrapperTest` no longer passes credentials to `getConnection(user, password)`, and no other test does (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:96-99` · Confidence: high

- Problem: The edit was needed only for OAuth mode, but it removes the only case where the arguments, not the DataSource properties, identify the user. An overload that ignored its arguments would now pass.
- Evidence:
  - fact: The removed line was `dataSource.getConnection(TestUtil.getUser(), TestUtil.getPassword())` on a DataSource with no user set.
  - fact: A search of the test sources for a two-argument `getConnection` on anything but `DriverManager` finds no call at the reviewed head.
  - fact: `BaseDataSource` documents that the arguments `override the DataSource properties by the same name`.
- Proposed solution: Add a case for the overload that skips in OAuth mode.
- Retest: A test connects through `getConnection(user, password)` with no user, or a different one, set on the DataSource, and fails when `BaseDataSource` ignores the arguments.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F37 minor: `OAuthTest` compares a translatable driver message with its English text, which its own comment warns against (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197-200` · Confidence: high

- Problem: The CI matrix runs the tests in German, French, Russian, and Turkish. The assertion holds only until one of those catalogs translates the string, and then fails for whoever updates the translation.
- Evidence:
  - fact: `OAuthTest.java:178` says `Assert only on the SQL state: the message is localized via GT.tr and varies by JVM locale`; `channelBindingIncompatibleWithOAuth`, 20 lines below, asserts the literal text of a `GT.tr` message.
  - fact: `OAuthAuthenticatorTest.java:115-116` does the same with the unencrypted-connection message. No catalog translates either message today.
  - fact: The `locale` axis of `.github/workflows/matrix.mjs` holds `de_DE`, `fr_FR`, `ru_RU`, and `tr_TR`.
- Proposed solution: Build the expected text with `GT.tr(...)` in both tests, so that the check still tells this refusal from the other `08004` errors in every locale.
- Retest: Both tests pass with a translation of the message present in the catalog of the test locale, and still fail when another `08004` error is thrown.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F39 minor: Should OAuth over a Unix socket need `oauthAllowUnencryptedConnection=true`? (question) (least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:52-62` · Confidence: medium

- Problem: A Unix socket is local to the host, yet `checkTransportEncryption` treats it like plaintext TCP. A user of the documented junixsocket setup has to enable an option described as `do not enable it in production` and gets a warning on every connection.
- Evidence:
  - fact: The check accepts only `pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()`.
  - fact: `docs/content/documentation/use.md:595` documents Unix sockets through `socketFactory=org.newsclub.net.unix.AFUNIXSocketFactory$FactoryArg`; such a socket is not an `SSLSocket`.
- Proposed solution: Either let a custom local transport satisfy the check, or say in the `oauthAllowUnencryptedConnection` entry that Unix sockets need it and that this use is acceptable.
- Retest: The answer states whether Unix sockets are meant to need the option; the option's documentation or the check then matches it.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F42 nit: The server's OAuth error text is logged verbatim at WARNING, so a server can forge lines in the application's log (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-84` · Confidence: high

- Problem: The text comes from a server that may not be authenticated, and it is logged at a level that is on by default.
- Evidence:
  - fact: `LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json);` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:84).
  - fact: Run against a stub server whose error result contained a line break, with the default `java.util.logging` setup: the console showed `Dec 31, 2026 SEVERE forged` as a line of its own.
  - fact: `PSQLException` keeps line breaks of an `ErrorResponse` too, so an application that logs the exception is open to the same server already; the new part is that the driver logs the text itself.
- Proposed solution: Escape control characters in the server's text and cut it to a fixed length before logging it.
- Retest: An error result that contains `\n`, and one that contains `\r`, each produce a log message with no raw line break; an ordinary JSON error result remains readable.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F43 nit: `OAuthAuthenticator` is a public class with a public constructor only so that a test in another package can call it (intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30-46` · Confidence: high

- Problem: It becomes visible to every user of the driver, although no code outside `org.postgresql.core.v3` needs it.
- Evidence:
  - fact: The only production use is `ConnectionFactoryImpl` in the same package; its sibling is declared `final class ScramAuthenticator`.
  - fact: The mockito module already tests that package-private sibling from the same package: `pgjdbc-mockito-test/src/test/java/org/postgresql/core/v3/ScramAuthenticatorChannelBindingTest.java`.
  - fact: The other outside uses, in `OAuthAuthenticatorTest` and `OAuthTest`, are tests; `OAuthTest` needs only the logger name.
- Proposed solution: Make the class and constructor package-private, move `OAuthAuthenticatorTest` to `org.postgresql.core.v3`, and use the logger name as a string in `OAuthTest`.
- Retest: `OAuthAuthenticator` is not public and its tests still run.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F44 nit: The names of the new tests give the setup but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:82-88` · Confidence: high

- Problem: A failure line such as `tlsWithoutEncryptionRequirement` or `nullToken` does not say what should have happened, and `without encryption requirement` reads like a missing feature rather than the opt-out being set.
- Evidence:
  - fact: All six methods of `OAuthAuthenticatorTest` follow this form, as do `validToken`, `nullToken`, `emptyToken`, and `invalidToken` in `BuildTokenMessageTest`, and `staticToken`, `tokenProvider`, and `invalidToken` in `OAuthTest`.
  - fact: `ValidateOAuthIssuerTest` in the same change names the outcome: `httpIssuerRejected`, `httpAcceptedWhenInsecureIssuerAllowed`.
- Proposed solution: Name the outcome as `ValidateOAuthIssuerTest` does, for example `plaintextIsRefusedByDefault`, `plaintextWithOptOutLogsAWarning`, and `nullTokenBuildsAnEmptyAuthField`.
- Retest: Each listed test's name states both the input or setup and the outcome it asserts.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F45 nit: The error `oauthToken system property not set` describes a lookup the test provider does not make (comments)

`testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46-50` · Confidence: high

- Evidence:
  - fact: The token comes from `fetchToken(request)`, an HTTP request to Keycloak; the class reads no system property.
- Proposed solution: Report the empty response instead, or delete the branch: `ACCESS_TOKEN_PATTERN` requires at least one character, and `fetchToken` throws when it does not match.
- Retest: No message in the class refers to an `oauthToken` system property.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F47 nit: The new protocol errors say `SASL CONTINUE` and `SASL FINAL`, which are not the names of the messages (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1185-1201` · Confidence: high

- Evidence:
  - fact: The new texts are `SASL CONTINUE message received out of order.`, `SASL FINAL message received out of order.`, and `Unexpected SASL FINAL message received for OAuth authentication.`
  - fact: The new `readMechanisms` in the same file uses the protocol's name in `Received AuthenticationSASL message with 0 mechanisms!`, and `OAuthAuthenticator` calls the message `AuthenticationSASLContinue`.
- Proposed solution: Use the protocol's names: `AuthenticationSASLContinue message received out of order.`, `AuthenticationSASLFinal message received out of order.`, and `Unexpected AuthenticationSASLFinal message received for OAuth authentication.`
- Suggestion:

  ```java
                        GT.tr("AuthenticationSASLContinue message received out of order."),
                        PSQLState.PROTOCOL_VIOLATION);
                  }
                  break;

                case AUTH_REQ_SASL_FINAL:
                  if (scramAuthenticator != null) {
                    scramAuthenticator.handleAuthenticationSASLFinal(msgLen - 4 - 4);
                    saslHandshakeCompleted = true;
                    pgStream.setFinishedAuthenticationRequests();
                  } else if (oauthAuthenticator != null) {
                    throw new PSQLException(
                        GT.tr("Unexpected AuthenticationSASLFinal message received for OAuth authentication."),
                        PSQLState.PROTOCOL_VIOLATION);
                  } else {
                    throw new PSQLException(
                        GT.tr("AuthenticationSASLFinal message received out of order."),
  ```

- Retest: The three messages contain `AuthenticationSASLContinue` or `AuthenticationSASLFinal`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C2: The token provider contract is incomplete

Root cause: The Javadoc of the provider interface and its request covers the wiping of the token array and little else, so instance lifetime, token form, null fields, and time limits are undocumented.

### F11 minor: The `OAuthTokenProvider` Javadoc leaves out what an implementer must know: the form of the token, the accepted constructors, and that every authentication creates a new instance (naive-reader,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-30` · Confidence: high

- Problem: Users write providers against this Javadoc alone. One that returns the value of an `Authorization` header fails, and one that caches a token in an instance field gets no caching, so a pool calls the identity provider for each connection.
- Evidence:
  - fact: A provider that returns `Bearer abc` fails with `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.` (SQLState 08004).
  - fact: A provider that returns an empty array fails with `OAuth token provider returned no token`, while `@return` says only `must not be null`.
  - fact: `resolveOAuthToken` calls `ObjectFactory.instantiate(OAuthTokenProvider.class, providerClassName, info, false, null)` each time it needs a token (`ConnectionFactoryImpl.java:369`); `instantiate` looks for a public `Properties` constructor, then a public no-argument one. Two connections constructed the provider twice.
- Proposed solution: State in the interface Javadoc that the driver creates a new instance for each authentication through a public constructor that takes `java.util.Properties` (the connection's properties) or, failing that, no arguments, so a token cache has to live outside the instance and be thread-safe. State in `@return` that the array is the raw access token without the `Bearer ` prefix, neither null nor empty.
- Retest: The Javadoc states the token form without `Bearer `, that null and empty are both rejected, which constructors are accepted, how long an instance lives, and that state shared between instances must be thread-safe.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F12 minor: `Any field may be null or empty when the corresponding information is not yet known` does not say when a field is null: each one is the matching connection property, null when that property is unset (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15` · Confidence: high

- Problem: An implementer reads `not yet known` as a value that a later call supplies, and may wait for it or retry. In particular, `getUsername()` is null when `oauthUsername` is unset, even though the connection has a `user`.
- Evidence:
  - fact: `resolveOAuthToken` fills the request only from `oauthUsername`, `oauthIssuer`, `oauthClientId`, `oauthClientSecret`, and `oauthScope`, and calls `getToken` once per authentication.
  - fact: With `user=u` and no `oauthUsername`, a provider that prints `request.getUsername()` prints `null`.
  - fact: pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:25 repeats the phrase: `Individual fields may be null when not yet known`.
- Proposed solution: Say that each getter returns the value of its connection property and null where the property is not set, name the property on each getter, and state that `getUsername()` does not fall back to `user`. Fix the same phrase in the `@param request` text of `OAuthTokenProvider.getToken`.
- Retest: Neither Javadoc says `not yet known`; each getter names its connection property and its null case.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F13 minor: A token provider slower than the server's `authentication_timeout` fails with a bare `The connection attempt failed.`, and by default no driver timeout bounds the call (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107-1111` · Confidence: high

- Problem: `getToken` runs after the server has started its authentication clock, 60 seconds by default. An interactive login or a stalled identity provider outlasts it, the token arrives on a closed connection, and the error does not mention the provider. `loginTimeout` bounds the call, but its default is 0, and `socketTimeout` does not apply. Neither the interface nor `use.md` mentions this.
- Evidence:
  - fact: Run against postgres:18 with `authentication_timeout=3s` and a provider that sleeps 8 s: the connection failed after 8012 ms with SQLState 08001, `The connection attempt failed.`, cause `java.io.EOFException`. The server logged `FATAL:  canceling authentication due to timeout` 3 s after the connection opened.
  - fact: The same run with `socketTimeout=1` took 8034 ms; with `loginTimeout=1` it ended after 1066 ms with `Connection attempt timed out.` and the provider was interrupted.
  - fact: `select boot_val, unit from pg_settings where name='authentication_timeout'` on postgres:18 returns `60|s`.
- Reproducer:

  ```java
  // Server: authentication_timeout = 3s, pg_hba.conf rule with method oauth
  public class SlowProvider implements OAuthTokenProvider {
    @Override
    public char[] getToken(OAuthTokenRequest request) throws PSQLException {
      try {
        Thread.sleep(8000);
      } catch (InterruptedException e) {
        Thread.currentThread().interrupt();
      }
      return "abc".toCharArray();
    }
  }
  // Current: after 8 s, PSQLException "The connection attempt failed." caused by EOFException
  // Expected: the limit is documented for provider authors
  ```

- Proposed solution: Document in `OAuthTokenProvider.getToken` and under `oauthTokenProviderClassName` in `use.md` that the call blocks the connection attempt, that the server drops the connection after its `authentication_timeout` (60 seconds by default), and that `loginTimeout` interrupts the provider. Tell implementers to set their own HTTP timeouts and to obtain interactive tokens before connecting.
- Retest: The `getToken` Javadoc and use.md name `authentication_timeout` and `loginTimeout` as the limits on the provider, or the token is obtained before the server's clock starts.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C3: The commit messages do not describe the final change

Root cause: The messages were not updated after properties were renamed and added and the CI job became a matrix axis.

### F25 minor: The docs commit message names a property and a `requireAuth` value that do not exist: `oauthAllowUnencrypted` and `oauth-bearer` (correctness,change-description,intent-scope)

no line · Confidence: high

- Problem: The message stays in the history. A reader who copies `requireAuth=oauth-bearer` from it gets an error, and a search for the shipped names finds nothing.
- Evidence:
  - fact: Commit 71d1f28: `Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods.`
  - fact: The property is `oauthAllowUnencryptedConnection` (PGProperty.java:499) and the value is `oauth` (AuthMethod.java: `case "oauth": return OAUTH;`).
  - fact: Connecting with `requireAuth=oauth-bearer` fails with `22023 Invalid authentication method: oauth-bearer`.
  - fact: The commit documents six more properties that the message does not mention: `oauthIssuer`, `oauthAllowInsecureIssuer`, `oauthClientId`, `oauthClientSecret`, `oauthScope`, and `oauthUsername`.
- Proposed solution: Reword the body: `Add the nine oauth* connection properties to the connection parameters reference, and list oauth among the requireAuth methods.`
- Retest: Every property name and `requireAuth` value in the commit messages exists in `PGProperty` or `AuthMethod.fromString`.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F26 minor: The CI commit says it adds a separate job for the OAuth tests, but it adds an `oauth` matrix axis and runs the smoke tests inside the existing coverage job (change-description,intent-scope)

no line · Confidence: high

- Problem: A maintainer who looks for the OAuth job after reading `git log` finds none. The message hides that the coverage job now starts Keycloak and that one mode routes the whole suite through OAuth.
- Evidence:
  - fact: Commit 1d557ab: `ci: add job for OAuth tests run` / `OAuth tests require specific setup, so run them in separate job.`
  - fact: Its diff of matrix.mjs adds `matrix.addAxis({name: 'oauth', ...})` with `no`, `smoke`, and `all`, and sets `oauth: {value: 'smoke'}` in the coverage job's filter; main.yml gains two environment variables and no job.
- Proposed solution: Describe the axis, for example `ci: add an oauth axis to the test matrix`, with a body that names the modes `smoke` and `all` and says that the coverage job runs `smoke`.
- Retest: The message describes the `oauth` axis, its modes, and the coverage job, or the workflow has a separate OAuth job.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Class C4: Starting Keycloak depends on a second setting beside OAUTH

Root cause: The Compose profile that starts Keycloak is set apart from OAUTH, and each script, document, and CI step repeats or omits the link between them.

### F19 minor: `docker/bin/postgres-server` starts Keycloak only for `OAUTH=yes`, while the server scripts set up OAuth for every value but `no`, including `off` (correctness,change-reach)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: With `smoke` and `all`, the values CI uses, and with `on` or `true`, the server requires tokens from a Keycloak that is not running, so CI failures cannot be reproduced with this script. `OAUTH=off` still downloads the validator and adds the oauth rules, although the documented commands use `off` for the other switches (`SSL=off`).
- Evidence:
  - fact: `docker/bin/postgres-server:62` tests `[ "${OAUTH:-no}" = "yes" ]`; `entrypoint.sh:57` and `post-startup.sh:57,127` test `"${OAUTH:-no}" != "no"`, and `entrypoint.sh:79` has a branch for `all`. `common.sh` has `is_option_enabled` (true, on, yes) and `is_option_disabled` (false, off, no) for the other options.
  - fact: With a stub `docker` on PATH, the script sets `COMPOSE_PROFILES=oauth` for `yes` and leaves it empty for `on`, `true`, `off`, `false`, `smoke`, `all`, and `no`.
  - fact: `matrix.mjs` defines the values `no`, `smoke`, and `all`, and `main.yml` passes them as `OAUTH`. `TESTING.md` says that the script `respects all the same environment variables` used by the CI matrix.
- Reproducer:

  ```bash
  PGV=18 OAUTH=off docker/bin/postgres-server
  # current:  installs pg_oidc_validator and adds the oauth rule
  # expected: same server as OAUTH=no
  ```

- Proposed solution: Decide in one way everywhere: OAuth is off for the values of `is_option_disabled` and for an unset variable, and on for every other value. Use that in the two container scripts and for the Compose profile and platform in `docker/bin/postgres-server`, and list `smoke` and `all` in the script's header.
- Retest: Passed to `docker/bin/postgres-server`, `OAUTH=all`, `smoke`, `on`, and `true` start Keycloak as `yes` does, or are rejected; `OAUTH=off` and `false` start a server with no oauth rule in `pg_hba.conf`. The header explains `all`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F20 minor: The README documents `OAUTH=yes` for `docker compose up`, which configures OAuth in PostgreSQL but does not start Keycloak, and it omits the `all` mode (change-reach,docs-pages)

`docker/postgres-server/README.md:22` · Confidence: high

- Problem: With the README's form of command, the token request in `OAuthTest` has no server to reach. A contributor also cannot learn how to start the mode in which CI runs the whole suite through OAuth.
- Evidence:
  - fact: `OAUTH=yes docker compose config --services` prints only `pgdb`; `COMPOSE_PROFILES=oauth docker compose config --services` prints `keycloak` and `pgdb`.
  - fact: The README's example form is `docker compose down && PGV=10 SSL=no XA=yes SCRAM=yes docker compose up`.
  - fact: `docker/postgres-server/README.md:22` gives `yes|no`; `entrypoint.sh:79` has a separate branch for `all`, and CI passes `OAUTH=all`. The entry does not say that PostgreSQL 18 is required.
- Proposed solution: Document the whole form, `COMPOSE_PROFILES=oauth OAUTH=yes PGV=18 docker compose up`, with `PG_PLATFORM=linux/amd64` for arm64 hosts, the PostgreSQL 18 minimum, and what `all` does.
- Retest: The command the README gives for OAuth starts both services, and the entry names `all` and the PostgreSQL 18 minimum.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F48 nit: The CI step that prints the command to reproduce the server leaves out `OAUTH` and `COMPOSE_PROFILES` (change-reach)

`.github/workflows/main.yml:175` (outside the diff) · Confidence: high

- Problem: On an OAuth job, the printed command starts a server without OAuth. The step's name omits the value too.
- Evidence:
  - fact: main.yml:175 echoes `docker compose down; PGV=$PGV TZ=$TZ XA=$XA SSL=$SSL SCRAM=$SCRAM CREATE_REPLICAS=$CREATE_REPLICAS docker compose up`, while the step's environment now has `OAUTH`.
- Proposed solution: Add `OAUTH=$OAUTH COMPOSE_PROFILES=$COMPOSE_PROFILES` to the echoed command, and `OAUTH` to the step's name.
- Retest: The echoed command on an OAuth job contains `OAUTH` and `COMPOSE_PROFILES`.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Class C5: "Offered by the server" and "configured by the user" are one variable

Root cause: oauthOffered combines the server's mechanism list with the presence of a token, so neither its name nor the final error can tell the two apart.

### F8 minor: When the server requires OAuth and no token is configured, the error does not name `oauthToken` or `oauthTokenProviderClassName` (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: A user whose server moved to `oauth` cannot tell a missing setting from a driver that lacks OAuth support. `none of them configured` also lacks its verb.
- Evidence:
  - fact: With no OAuth property set, against a server that offers only OAUTHBEARER: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
  - fact: The text is the same with `requireAuth=!oauth`, where no setting of a token would help, and for an unknown mechanism `FOO`.
  - fact: `oauthOffered` is `saslMechanisms.contains(OAuthAuthenticator.SASL_MECHANISM) && isOAuthConfigured(info)` (`ConnectionFactoryImpl.java:1085-1086`), so the code has both answers and merges them.
- Proposed solution: Keep "the server offers OAUTHBEARER" apart from "a token is configured", and choose the message in this order. Where `requireAuth` forbids an offered mechanism the driver supports: `Authentication method is not allowed by requireAuth`, as today. Where OAUTHBEARER is offered without a configured token: `The server requested OAuth authentication (OAUTHBEARER), but no OAuth token is configured. Set oauthToken or oauthTokenProviderClassName.` Otherwise: `The server requested SASL authentication with mechanisms [FOO], but the driver supports none of them.`
- Retest: Against a server that offers only OAUTHBEARER, with no OAuth property set, the error names both properties; with `requireAuth=!oauth` it reports `requireAuth` instead. A server that offers only an unknown mechanism gives an error that does not suggest the properties.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F46 nit: `oauthOffered` means "offered and configured", while `scramOffered` beside it means only "offered" (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1088` · Confidence: high

- Evidence:
  - fact: `oauthOffered` is `saslMechanisms.contains(…) && isOAuthConfigured(info)`; `scramOffered` checks only the server's list.
- Proposed solution: F8 separates the two conditions, after which the name can say only what the server lists. If F8 is deferred, this is deferred with it.
- Retest: Each `…Offered` variable is true exactly when the server lists the mechanism.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C6: The declared length of an authentication message is not checked

Root cause: `doAuthentication` reads `msgLen` but neither validates it nor bounds the reading of the message body by it. The one mechanism that would do so for every login message, older ones included, is in F49, a follow-up.

### F40 nit, pre-existing: `readMechanisms` ignores the message length, so an empty mechanism list stalls the driver and an endless one exhausts the heap (correctness,security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250-1264` · Confidence: high

- Problem: The loop ends only at a zero byte that follows a name. An empty list makes the driver wait for bytes of the next message, so the `0 mechanisms` error cannot be thrown. Only a faulty or hostile server sends such lists.
- Evidence:
  - fact: `} while (stream.peekChar() != 0);` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1255) is the only bound; the caller has `msgLen` but passes only `pgStream` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1083).
  - fact: The first name is added before any check (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1253-1254), so `mechanisms.isEmpty()` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1259) is always false.
  - fact: Run against a stub server that declared a length of 23 and kept sending one-character names: `java.lang.OutOfMemoryError: Java heap space` with `-Xmx512m`. A body of a single zero byte with `loginTimeout=3` ended in `Connection attempt timed out.` after 3 seconds.
  - fact: The base revision has the same loop in `ScramAuthenticator.advertisedMechanisms`; the change moved it.
- Proposed solution: Pass the body length (`msgLen - 8`) to `readMechanisms`, parse only those bytes, and reject a body that is empty, unterminated, or has bytes after the terminator. The cap on the length itself is in F41; if F41 is deferred, only a list that runs past its declared length is fixed here.
- Retest: A list that runs past the declared length fails without reading further; a body of one zero byte fails at once with the "0 mechanisms" error; a normal `SCRAM-SHA-256`, `OAUTHBEARER` list still parses.
- Disposition: extend_scope
- Follow-up: not filed

### F41 nit: The bodies of the OAuth, SCRAM, and SSPI authentication messages are read with whatever length the server declares, so a few bytes can exhaust the client's heap and a negative length ends in a "please report this exception" error (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-84` · Confidence: high

- Problem: Any server the client reaches can trigger this during login. The OAuth read is new; the SCRAM and SSPI reads are older and take their length from the same place.
- Evidence:
  - fact: `String json = pgStream.receiveString(length);` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:83) receives `msgLen - 4 - 4` unchecked (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1178). `VisibleBufferedInputStream.readMore` doubles its buffer on each read while the wanted bytes do not fit (pgjdbc/src/main/java/org/postgresql/core/VisibleBufferedInputStream.java).
  - fact: Run against a stub server that declared a length of 1000000000 and sent the body one byte at a time: `java.lang.OutOfMemoryError: Java heap space` with `-Xmx512m`.
  - fact: Run with a declared length of -100: `Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `StringIndexOutOfBoundsException`.
  - fact: SCRAM reads its two messages the same way: `pgStream.receiveString(length)` (pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:158 and pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:190) receives `msgLen - 4 - 4` unchecked (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1182 and pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1192). Run with `-Xmx512m` and a declared length of 1000000000, the body sent one byte at a time: both end in `java.lang.OutOfMemoryError: Java heap space`, after 59 bytes from the server in all for AuthenticationSASLContinue and about 120 for AuthenticationSASLFinal. With -100, both end in the error above, caused by `StringIndexOutOfBoundsException`.
  - fact: SSPI allocates its token by the same length: `byte[] receivedToken = pgStream.receive(msgLength);` (pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:240) receives `msgLen - 8` unchecked (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1078), and `PGStream.receive` starts with `new byte[siz]` (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:647).
  - inference: SSPI was not run, since it needs Windows. The same `PGStream.receive(len - 8)` call in `GssAction` was run and failed with `OutOfMemoryError` for 1000000000 and `NegativeArraySizeException` for -100.
  - fact: At the merge base, the SCRAM and SSPI handlers already read `msgLen - 8` bytes unchecked, and there is no OAuth handler. This change adds the OAuth read as a third user of the unchecked length.
  - fact: The same server can exhaust the heap through an `ErrorResponse` with a declared length of 1000000000 (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:915-918), which `doAuthentication` read unchecked before this change too, so a check only in the OAuth code would not protect the client.
- Proposed solution: Check `msgLen` once, where `doAuthentication` reads it for an authentication message (`ConnectionFactoryImpl.java:925`): fail with `PROTOCOL_VIOLATION` where it is below 8 or above a limit. AuthenticationGSSContinue for SSPI passes this line too, so one limit for all messages has to admit an SSPI or Kerberos token, not only a SASL message. A check in `OAuthAuthenticator` alone would leave SCRAM and SSPI open. The messages this check does not reach, such as `ErrorResponse` and those of the GSS exchange, are older code and are in F49.
- Retest: AuthenticationSASLContinue in an OAuth and in a SCRAM exchange, and AuthenticationSASLFinal in a SCRAM exchange, each with a declared length of 1000000000 and of -100, fail with a `PSQLException` in state `PROTOCOL_VIOLATION` before the body is read; AuthenticationGSSContinue with these lengths does not reach `SSPIClient.continueSSPI`. A normal OAuth error result is still handled, and a normal SCRAM login still succeeds.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Held until the code is settled

### F27 minor: The feature commit message names none of the new connection properties, the plugin interface, or the encryption requirement, and misspells `Bearer` as `berarer` (change-description)

no line · Confidence: high

- Problem: A user or backporter who reads the history cannot learn from it what to set, or that a plaintext connection is refused by default.
- Evidence:
  - fact: Commit 0895f0f: `Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface`
  - fact: `checkTransportEncryption` throws unless the connection uses TLS or GSS, or `oauthAllowUnencryptedConnection=true`.
- Proposed solution: Name `oauthToken`, `oauthTokenProviderClassName` with `org.postgresql.plugin.OAuthTokenProvider`, and the `oauth` value of `requireAuth`. State that the driver refuses OAuth without TLS or GSS encryption unless `oauthAllowUnencryptedConnection=true`, and fix the typo.
- Retest: The commit body names both ways to supply a token by property, and the default refusal of an unencrypted connection.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Older than this change

### F38 minor, pre-existing: `requireAuth=oauth` rejects a successful OAuth authentication when the connection is GSS-encrypted, as `requireAuth=scram-sha-256` already does for SCRAM (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1207-1214` (outside the diff) · Confidence: high

- Problem: OAUTHBEARER accepts GSS encryption as its transport, but on that transport `requireAuth=oauth` fails after the server has accepted the token. The user has to add `gss` to the list, which also permits GSS authentication without OAuth.
- Evidence:
  - fact: On AuthenticationOk, `ConnectionFactoryImpl.java:1212` runs `if (pgStream.isGssEncrypted()) { AuthMethod.checkAuth(authMethods, AuthMethod.GSS); }`, whichever method authenticated the user.
  - fact: Calling `doAuthentication` by reflection on a `PGStream` with `gssEncrypted` set, against a fake server that offers OAUTHBEARER and then sends AuthenticationOk: no `requireAuth` succeeds, `requireAuth=oauth` throws `Authentication method is not allowed by requireAuth`, and `requireAuth=oauth,gss` succeeds.
  - fact: The check is in the base revision, unchanged (`ConnectionFactoryImpl.java:1042-1044` there).
  - fact: The same run with `requireAuth=gss` and a server that skips authentication also fails, because `none` is required as well.
  - inference: By reading, `requireAuth=scram-sha-256` over GSS encryption fails the same way.
- Proposed solution: The check on AuthenticationOk treats GSS encryption as the authentication method even when another method ran over the channel. When an authentication exchange has finished, it should not ask for `gss`; when none ran, a GSS-encrypted channel should satisfy `gss`, and otherwise `none` is required. This changes what `requireAuth` accepts for every method, so it belongs in a change of its own.
- Retest: Over a GSS-encrypted connection, `requireAuth=oauth` succeeds after OAuth and `requireAuth=scram-sha-256` succeeds after SCRAM, while `requireAuth=oauth` still fails when the server sends AuthenticationOk without requesting OAuth.
- Disposition: follow_up
- Follow-up: not filed

### F49 nit, pre-existing: Each place that reads a login message decides for itself how many bytes to read, and 14 of the 17 do not hold to the declared length or do not limit it (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:922-928` (outside the diff) · Confidence: high

- Problem: A check added to one place leaves the others open to a server that declares a huge, negative, or wrong length. This change adds one of the 14, the OAuth error result; the others are older.
- Evidence:
  - fact: `int msgLen = pgStream.receiveInteger4();` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:925) is followed by no check, and each branch then reads from `pgStream` directly.
  - fact: Run against a stub server: a declared length of 1000000000 causes `OutOfMemoryError` with `-Xmx512m` in the ErrorResponse, SCRAM, and GSS branches, and a wrong length is accepted in the MD5, cleartext, GSS request, and AuthenticationOk branches.
  - fact: For ErrorResponse (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:915-918), the heap is exhausted after 25 bytes from the server, and a declared length of -100 ends in `Something unusual has occurred to cause the driver to fail. Please report this exception.`, caused by `StringIndexOutOfBoundsException`.
  - fact: `GssAction` reads messages in its own loop (pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:144-161) and `GssEncAction` its own tokens (pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:143-145), so a check in `doAuthentication` alone does not reach them.
  - fact: The merge base has the same unchecked reads at every place listed except the OAuth one. The change does not touch `GssAction`, `GssEncAction`, `SSPIClient`, or `PGStream`; it moved the mechanism list out of `ScramAuthenticator`.
- Proposed solution: Give `PGStream` one method that takes the declared length with the smallest and largest length the message allows, fails with `PROTOCOL_VIOLATION` outside them before it reads on, and returns exactly the body. The callers then parse those bytes, not the stream, and reject a body they do not use up.
  
  The bounds depend on the message:
  - For an authentication message, check that the length is at least 8, read the request type, and take the bounds from the type. AuthenticationOk and the cleartext, MD5, GSS, and SSPI requests have one valid length each. Without that comparison, the driver would wait for the missing bytes of a length that is too large.
  - The limit for a GSS or SSPI token has to admit the tokens of real Kerberos and SSPI servers, and ErrorResponse can have a larger limit than the rest.
  - `SSPIClient.continueSSPI` takes a length and reads the stream itself, so it has to receive the body instead, or a length already checked.
  - `GssAction.run` has to return the exception, not let it escape: `MakeGSS` replaces what escapes with `GSS Authentication failed`.
  - `GssEncAction` uses the same length check without a message type.
  
  Places to change:
  - NegotiateProtocolVersion: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:892
  - ErrorResponse: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:915
  - MD5 request: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:951
  - cleartext request: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:979
  - GSS and SSPI requests: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:997
  - SSPI continuation: pgjdbc/src/main/java/org/postgresql/sspi/SSPIClient.java:240, called from pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1078
  - SASL mechanism list: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250
  - OAuth SASLContinue: pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:83
  - SCRAM SASLContinue: pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:158
  - SCRAM SASLFinal: pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:190
  - AuthenticationOk: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1206
  - GSS ErrorResponse: pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:148
  - GSS continuation: pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:157
  - GSS encryption token: pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:143
  
  Right today, since they refuse the message and read no body:
  - SASLContinue out of order: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183
  - SASLFinal out of order or during OAuth: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1195
  - unsupported request type: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1220
- Retest: Each of these with a declared length of 1000000000 and of -100 fails with a `PSQLException` in state `PROTOCOL_VIOLATION` before the body is read: ErrorResponse, NegotiateProtocolVersion, every authentication message, and both messages of the GSS exchange. A GSS encryption token with such a length ends the handshake before anything of that size is allocated. A fixed-size request, a mechanism list, or a NegotiateProtocolVersion whose declared length does not fit its content fails without waiting for more bytes or reading the next message. OAuth, SCRAM, MD5, cleartext, and GSS logins still succeed, and an ordinary ErrorResponse still reaches the user.
- Disposition: follow_up
- Follow-up: not filed

### F50 nit, pre-existing: The GSSAPI exchange reads its messages in a loop of its own and trusts the declared length of both the token and the error (security)

`pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:147-162` (outside the diff) · Confidence: high

- Problem: A server that requests GSS authentication can exhaust the client's heap, and a negative length is reported as a GSS failure. A length check in `doAuthentication` does not reach this loop.
- Evidence:
  - fact: `pgStream.receiveErrorString(elen - 4)` (pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:150) and `pgStream.receive(len - 8)` (pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:161) use the length unchecked.
  - fact: Run with a stub server, a stand-in `GSSManager` whose context is never established, and `-Xmx512m`. AuthenticationGSSContinue with a declared length of 1000000000 fails at the 9-byte header with `08006 GSS Authentication failed`, caused by `OutOfMemoryError`; ErrorResponse with that length does so after about 40 bytes from the server in all.
  - fact: With a declared length of -100, the causes are `NegativeArraySizeException` for the token and `StringIndexOutOfBoundsException` for the error.
- Proposed solution: Read both messages through the shared length-checked read of F49, with a limit for the token that admits the tokens of real Kerberos servers. `run` has to return the resulting `PSQLException`: `MakeGSS` replaces an exception that escapes with `GSS Authentication failed`.
- Retest: After AuthenticationGSS, an AuthenticationGSSContinue and an ErrorResponse, each with a declared length of 1000000000 and of -100, fail with `PROTOCOL_VIOLATION` before the body is read; a normal GSS login still succeeds.
- Disposition: follow_up
- Follow-up: not filed

### F51 nit, pre-existing: The GSS encryption handshake allocates the server's token with whatever length the server declares (security)

`pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:142-145` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` or `require` (the default is `allow`), a server that accepts GSS encryption can make the client allocate up to 2 GB with a 4-byte length.
- Evidence:
  - fact: `int len = pgStream.receiveInteger4();` and `inToken = pgStream.receive(len);` (pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:143-145), with no check between them. `PGStream.receive` starts with `new byte[siz]` (pgjdbc/src/main/java/org/postgresql/core/PGStream.java:647).
  - fact: Run with a stub server, a stand-in `GSSManager`, `gssEncMode=require`, and `-Xmx512m`: a declared length of 1000000000 and one of -100 both fail at once with `08P01 An error occurred while setting up the GSS Encoded connection.`
  - inference: By reading, these are the `OutOfMemoryError` and `NegativeArraySizeException` of the same `receive` call that was run in `GssAction`; the message does not carry the cause. With `gssEncMode=prefer`, `enableGSSEncrypted` catches the failure and reconnects without GSS encryption.
- Proposed solution: Reject a negative length and one above the limit for a GSS token before allocating, with the length check of F49. This token has a length but no message type, so it needs only the check, not the reader of a whole message.
- Retest: In the GSS encryption handshake, a token length of 1000000000 and one of -100 end the handshake with an exception that `GssEncAction` returns for the invalid length, before `new byte[…]` is reached; a normal handshake still succeeds.
- Disposition: follow_up
- Follow-up: not filed

### F52 nit, pre-existing: The NegotiateProtocolVersion message is read past its declared length, so an endless option name exhausts the heap (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:890-903` (outside the diff) · Confidence: high

- Problem: Any server the client reaches can send this message before authentication. A missing option name makes the driver wait for bytes of the next message.
- Evidence:
  - fact: `// read the length and ignore it.` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:891). The number of names comes from the server (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:894), and each `pgStream.receiveString()` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:899) reads to the next zero byte, wherever that is.
  - fact: Run with a stub server that declares a length of 12, which leaves no room for a name, and an option count of 1. An endless name ends in `java.lang.OutOfMemoryError: Java heap space` with `-Xmx64m`. No name ends in `Connection attempt timed out.` after the `loginTimeout` of 3 seconds.
  - fact: A declared length of -100 with a count of 0, and a count of -1, are both accepted without an error.
- Proposed solution: Read the body that the declared length delimits through the shared read of F49, and parse the version, the count, and the names from those bytes only. A body that is too short, has bytes left over, or has a negative count is a `PROTOCOL_VIOLATION`.
- Retest: NegotiateProtocolVersion with a declared length of 12 and an option count of 1 fails with `PROTOCOL_VIOLATION` at once, without waiting for a name; one with a declared length of -100, and one with a count of -1, fail too. A well-formed message that names one unknown option still reports that name.
- Disposition: follow_up
- Follow-up: not filed

### F53 nit, pre-existing: Authentication requests with a fixed size are accepted with any declared length, and the bytes left over are read as the next message (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:922-928` (outside the diff) · Confidence: high

- Problem: This holds for AuthenticationOk, the cleartext and MD5 password requests, and the GSS and SSPI requests. The driver answers the malformed request, with the password or its digest where one is asked for, and fails only later, with an error about another message. Only a faulty or hostile server sends such lengths.
- Evidence:
  - fact: `msgLen` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:925) is used only for GSSContinue, SASLContinue, and SASLFinal (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1078, pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1178, pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1182, pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1192). The MD5 branch reads 4 bytes whatever it says (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:951).
  - fact: Run with a stub server: the driver answers an MD5 request with a declared length of 8, 1000, or -100 as it does the correct 12, and a cleartext or GSS request with 1000 or -100 as it does the correct 8. It also accepts AuthenticationOk with 1000 or -100.
  - fact: A cleartext request with a declared length of 12 and four extra bytes: the driver sends the password, then fails with `Protocol error.  Session setup failed.`
  - inference: The SSPI request was not run, since it needs Windows; it shares the `case` of the GSS request.
- Proposed solution: Compare the declared length with the one length the request type allows (12 for MD5, 8 for the others) before the branch reads or sends anything. The shared read of F49 does this where it takes its bounds from the request type.
- Retest: AuthenticationCleartextPassword with a declared length of 12 and AuthenticationMD5Password with a declared length of 8 fail with `PROTOCOL_VIOLATION`, and the client sends no password message; AuthenticationOk with a declared length of 1000 fails too; the correct lengths 8 and 12 still work.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Does the suite pass with every test routed through OAuth (`-DauthMode=oauth`, CI `oauth: all`)? The review did not run this mode; a failing run would mean the new CI job is broken.
- Do the new constraints in `matrix.mjs` always yield a valid matrix? Its npm package was not installed, so the generator was read and not run; an unsatisfiable combination would break the CI job that builds the matrix.
- Which RFC 7628 section states the TLS requirement? The text was not available; if it is §4, F15 is reduced to the wrong RFC number in `matrix.mjs`.
