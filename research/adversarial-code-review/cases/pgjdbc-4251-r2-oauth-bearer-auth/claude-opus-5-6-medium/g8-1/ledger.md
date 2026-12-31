# Review ledger: feat: add OAuth Bearer authentication support

git range 15df70e..71d1f28 · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (5 major, 31 minor, 5 nit)
Axes run: security (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 1602 lines (0%), scanned only: 0, shards/unread.md), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), measurements (cribro: 61 of 203 changed lines of the driver covered; 178 mutants, 23 killed, 21 survived, 134 not reached. No PostgreSQL server, so tests that need one failed or were skipped.); skipped: result-fidelity (the change computes no value a user reads as a result), performance (no code on a per-request, per-item, or loop path; authentication runs once per connection), formats (the change defines no format a person writes by hand; the Compose file and realm file are test fixtures of existing formats), helm-charts (no Helm chart), agent-instructions (no instruction or decision record files), family-sweep (no family qualified: first round, and no two findings about code behavior share a property and its sites); failed: none

## Class C2: The OAuth handshake is tested only on its main paths

Root cause: Only `OAuthTest` drives the handshake, and it needs PostgreSQL 18 and Keycloak; no fake backend exists for the selection, refusal, and cleanup cases.

### F4 major: No test checks that a connection attempt with an `http` issuer is refused before the token provider runs (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377` · Confidence: high

- Problem: `ValidateOAuthIssuerTest` calls the helper directly, so removing its only production call leaves every test green. The client secret would then go to the provider together with a plaintext issuer URL.
- Evidence:
  - fact: `docs/content/documentation/use.md:558-559`: "By default, a non-HTTPS issuer is rejected with an error at connection time."
  - fact: `OAuthTest.tokenProvider`, the only test that connects with a provider and an issuer it sets itself, also sets `oauthAllowInsecureIssuer=true` (`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:123`).
  - fact: In a JUnit test against a local `ServerSocket` that sends `AuthenticationSASL(OAUTHBEARER)`, the head refuses the issuer `http://i.example` and does not call the provider. With line 377 removed, the provider is called, and all `ValidateOAuthIssuerTest` cases still pass.
- Reproducer:

  ```java
  // the properties of tokenProvider() without OAUTH_ALLOW_INSECURE_ISSUER;
  // getOAuthIssuer() is an http URL by default
  PSQLException ex = assertThrows(PSQLException.class, () -> TestUtil.openDB(props));
  assertEquals(PSQLState.INVALID_PARAMETER_VALUE.getState(), ex.getSQLState());
  ```

- Proposed solution: Add a connection test with a provider and an `http` issuer.
- Retest: A test that opens a connection with an `http` issuer and a provider fails when the `validateOAuthIssuer(info)` call is removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F5 major: No test checks that the driver wipes the array that `OAuthTokenProvider.getToken` returns (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1108-1117` · Confidence: high

- Problem: If the wipe stopped, the token would stay in memory, and no test would fail.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:18-19`: "For security reasons, the driver will wipe the contents of the array returned by this method after it has been used for authentication."
  - fact: `OAuthTest` runs the `Arrays.fill` call at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1115`, but keeps no reference to the array.
  - fact: In a JUnit test against a local `ServerSocket` that sends `AuthenticationSASL(OAUTHBEARER)`, a provider that keeps its array finds it zeroed on the head, and finds the token in it with the `Arrays.fill` call removed.
- Reproducer:

  ```java
  public static class RecordingProvider implements OAuthTokenProvider {
    static char[] returned;

    @Override
    public char[] getToken(OAuthTokenRequest request) {
      returned = "invalid-bearer-token".toCharArray();
      return returned;
    }
  }

  // after a connection attempt that uses RecordingProvider:
  assertArrayEquals(new char[RecordingProvider.returned.length], RecordingProvider.returned);
  ```

- Proposed solution: Assert the wipe with a provider that keeps its array. Cover also an attempt that fails before the token is sent, since the wipe is in a `finally` block.
- Retest: A test asserts that the provider's array holds only zeros after the attempt, and fails when the `Arrays.fill` call is removed. A second case does the same for a token that `buildTokenMessage` rejects.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F22 minor: No test checks that `oauthToken` takes precedence over `oauthTokenProviderClassName` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-366` · Confidence: high

- Problem: A change that consults the provider first would leave the suite green.
- Evidence:
  - fact: `docs/content/documentation/use.md:546`: "Takes precedence over `oauthTokenProviderClassName`."
  - fact: No test sets both properties: `OAuthTest.tokenProvider` is the only one that sets a provider, and it sets no `oauthToken`.
  - fact: In a JUnit test against a local `ServerSocket` that sends `AuthenticationSASL(OAUTHBEARER)`, the head sends `Bearer static-token` when both are set. With the provider checked first, it sends `Bearer provider-token`.
- Reproducer:

  ```java
  @Test
  void staticTokenIsUsedWhenAProviderIsAlsoConfigured() throws Exception {
    String username = TestUtil.getOAuthUsername();
    Properties props = new Properties();
    PGProperty.USER.set(props, username);
    PGProperty.OAUTH_ALLOW_UNENCRYPTED_CONNECTION.set(props, "true");
    PGProperty.OAUTH_TOKEN.set(props, fetchTokenAsString());
    // Loading this class would fail the connection.
    PGProperty.OAUTH_TOKEN_PROVIDER_CLASS_NAME.set(props, "no.such.Provider");
    try (Connection c = TestUtil.openDB(props)) {
      assertCurrentUser(c, username);
    }
  }
  ```

- Retest: A test that sets both `oauthToken` and `oauthTokenProviderClassName` passes, and fails when `resolveOAuthToken` consults the provider first.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F23 minor: The new failure branches of the SASL exchange have no test: an unusable token provider, no configured mechanism, and SASL messages out of order (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386-391` · Confidence: high

- Problem: A regression in any of them would reach users as a `NullPointerException` or a misleading error.
- Evidence:
  - fact: No test in the change makes the provider fail to load (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371`) or return null or an empty array (387), makes the server offer only mechanisms that are not configured (1167), or sends a SASL continue or final message out of order (1184, 1196, 1200).
  - fact: In JUnit tests against a local `ServerSocket` that plays the server, five of these are reachable without PostgreSQL and behave as written on the head: a missing class (22023), a null token (08004), no configured mechanism (08004), a first `SASLContinue` (08P01), and a `SASLFinal` after the OAuth response (08P01).
- Proposed solution: Test each branch by its SQL state. The provider and mechanism cases fit `OAuthTest`; the out-of-order messages need a small fake backend, which would also let the rest of the OAuth handshake be tested without Docker.
- Retest: For a missing provider class, a provider that returns null, one that returns an empty array, a server that offers only OAUTHBEARER to a client without OAuth settings, and an out-of-order SASL message, a test asserts the SQL state and fails when that branch is removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F24 minor: No test covers a server that offers both OAUTHBEARER and SCRAM (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1090` · Confidence: high

- Problem: The new code chooses between them from the configuration and `requireAuth`, and a wrong choice would send a token the user forbade.
- Evidence:
  - fact: `docker/postgres-server/scripts/entrypoint.sh:77` gives the `testoauth` user an `oauth` rule alone, so no `OAuthTest` case sees two usable mechanisms.
  - fact: In a JUnit test against a local `ServerSocket` that offers both, the head falls back to SCRAM with `requireAuth=!oauth`. With the `isAllowed` check on line 1090 removed, it sends the token.
  - inference: A PostgreSQL server offers one method per `pg_hba.conf` line, so this input would come from a proxy or another server that speaks the protocol.
- Proposed solution: Cover the choice with a fake backend, or with a method that takes the mechanism list and the properties.
- Retest: For `[OAUTHBEARER, SCRAM-SHA-256]`, tests assert OAUTHBEARER with a token set, SCRAM-SHA-256 with a token and `requireAuth=!oauth`, and SCRAM-SHA-256 with only a password.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C3: The commit messages do not describe the change as it is

Root cause: The commit messages were not checked against the final names, CI setup, and behavior.

### F3 major: The docs commit message names a property and a `requireAuth` value that the driver does not have (change-description, intent-scope)

no line · Confidence: high

- Problem: A reader who copies `oauthAllowUnencrypted` from the history sets a property that does nothing, and one who copies `oauth-bearer` gets `Invalid authentication method: oauth-bearer`.
- Evidence:
  - fact: 71d1f28: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: `pgjdbc/src/main/java/org/postgresql/PGProperty.java` declares `oauthAllowUnencryptedConnection`, and `pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:30` accepts `oauth`.
  - fact: The commit documents nine properties; the message names three.
- Proposed solution: Reword the body: `Add the nine oauth* connection properties to the connection parameters reference, and list oauth among the requireAuth methods.`
- Retest: Every property name and `requireAuth` value in the commit messages exists in `PGProperty` and `AuthMethod.fromString`.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F20 minor: The CI commit message says the OAuth tests run in a separate job, but the commit adds a matrix axis and turns the tests on in the existing coverage job (change-description, intent-scope)

no line · Confidence: high

- Problem: A maintainer who looks for an OAuth job to rerun or to disable finds none. The message also omits the `all` mode, which routes the general test suite through OAuth.
- Evidence:
  - fact: 1d557ab: "ci: add job for OAuth tests run" and "OAuth tests require specific setup, so run them in separate job."
  - fact: `.github/workflows/matrix.mjs:201-209` adds the axis `oauth` with `no`, `smoke`, and `all`, and line 403 sets `smoke` on the coverage row; `.github/workflows/main.yml` gains no job.
- Proposed solution: Describe the axis, for example `ci: add an oauth axis to the test matrix`, with a body that says what `smoke` and `all` do and that the coverage job runs `smoke`.
- Retest: The commit message describes a matrix axis with its values, and does not mention a separate job.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Findings without a class

### F1 major: A DataSource puts `oauthToken` and `oauthClientSecret` in its JDBC URL, which `DatabaseMetaData.getURL()` returns and the driver logs (security, telemetry)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577` · Confidence: high

- Problem: Any code that holds a pooled connection, and anyone who reads the `FINE` log, gets a reusable bearer token and the client secret.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487-1495`: `getUrl()` appends every `PGProperty` present in `properties`. The password is a separate field, so it is not appended.
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:99` connects with `DriverManager.getConnection(getUrl(), user, password)`; `PgConnection.getURL()` (`pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:714-716`) returns that string, and `DatabaseMetaData.getURL()` returns it in turn.
  - fact: `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:101-107` logs `getUrl()` at `FINE` for a successful and for a failed connection, and `pgjdbc/src/main/java/org/postgresql/Driver.java:294` logs `Connecting with URL: {0}`.
  - fact: Run with password `pw0rd` against a local stub server, the log had `Connecting with URL: jdbc:postgresql://127.0.0.1:36231/?oauthClientSecret=s3cr3t&oauthToken=tok3n&sslmode=disable`, and `Failed to create a Non-Pooling DataSource ... for u at` the same URL. `pw0rd` appeared in no record.
  - fact: `sslpassword` is kept in the same `properties`, so it already has this exposure.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPassword("pw0rd");
  ds.setOAuthToken("tok3n");
  ds.setOAuthClientSecret("s3cr3t");
  ds.getUrl();
  // current:  jdbc:postgresql://localhost/?oauthClientSecret=s3cr3t&oauthToken=tok3n
  // expected: no tok3n and no s3cr3t, as for pw0rd
  ```

- Proposed solution: `getUrl()` decides what goes into the URL by whether a property is set. It should leave out properties that hold a secret, a fact `PGProperty` can carry for each property. `getConnection` then has to pass those values to `DriverManager.getConnection(String, Properties)`: without that, OAuth logins through a DataSource stop working. A caller who connects with the string from `getUrl()` has to supply the token separately, as for the password today.
- Retest: With `setOAuthToken("tok3n")` and `setOAuthClientSecret("s3cr3t")` on a `PGSimpleDataSource`, neither value appears in `getUrl()`, in `getConnection().getMetaData().getURL()`, or in the `org.postgresql` log records at `FINE` for a successful or a failed connection, and the server still receives the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F2 major: Should OAUTHBEARER also require a verified server certificate, given that the default `sslmode=prefer` sends the token to a server with any certificate? (question) (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53-63` · Confidence: high

- Problem: With `sslmode=prefer` or `require`, an attacker who can intercept the connection presents a self-signed certificate, asks for OAUTHBEARER, and receives a token to replay against the real server until it expires. No warning is logged.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55`: `if (pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()) {`
  - fact: `docs/content/documentation/use.md:152`: "`require` , `allow` and `prefer` all default to a non-validating SSL factory and do not check the validity of the certificate or the host name." The default is `prefer`.
  - fact: Run against a local TLS stub whose certificate the client does not trust: with the default `sslmode` and with `require`, the stub received `n,,\x01auth=Bearer tok3n\x01\x01`; with `verify-full`, it received no token.
  - fact: `docs/content/documentation/use.md:574-577` describes only encryption, and does not say that the certificate has to be verified to protect the token.
  - inference: From memory, since the text was not available: RFC 6750 requires the client to validate the TLS certificate chain when it sends a bearer token.
- To check:

  ```java
  // The server on this port presents a self-signed certificate and requests OAUTHBEARER.
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPortNumbers(new int[]{stubPort});
  ds.setOAuthToken("tok3n");
  ds.getConnection();
  // current:  the stub reads "n,,\u0001auth=Bearer tok3n\u0001\u0001", and no warning is logged
  // if verification is required: the driver refuses before it sends the token
  ```

- Proposed solution: If verification is meant to be required, the check should also require `sslmode=verify-ca` or `verify-full`, or GSS, with an explicit opt-out like the existing one. That opt-out is also needed for a custom `sslfactory` that validates certificates, because the driver cannot tell that it does. If encryption alone is meant to be enough, the documentation of `oauthToken` and `oauthTokenProviderClassName` should say that only `sslmode=verify-full` protects the token from an attacker who intercepts the connection.
- Retest: The author states whether TLS without certificate verification is meant to satisfy the check. If not, a server with an untrusted certificate receives no token under the default `sslmode` or `sslmode=require` unless the user opted out. If so, the OAuth documentation names the exposure and `sslmode=verify-full`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F6 minor: `sslmode=allow` cannot connect with OAuth to a server that supports TLS, because the driver's refusal of the plaintext attempt does not trigger the TLS retry (correctness, change-reach)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: The TLS attempt would satisfy the check, but the user gets an error that suggests `oauthAllowUnencryptedConnection=true` instead.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:62` throws with `PSQLState.CONNECTION_REJECTED` (08004).
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:451-453` calls `tryConnectWithSsl` for a `SQLException` only where its state is `INVALID_AUTHORIZATION_SPECIFICATION` (28000).
  - fact: Run with `sslmode=allow` against a socket that offers OAUTHBEARER and logs what it receives: one startup packet, no SSLRequest, and no second connection, then SQLState 08004. The result is the same with `oauthTokenProviderClassName`, and the provider is not called.
- Reproducer:

  ```java
  // The server supports TLS and asks for OAUTHBEARER on both transports
  DriverManager.getConnection(
      "jdbc:postgresql://host/db?user=u&sslmode=allow&oauthToken=abc");
  // current:  SQLState 08004 after the plaintext attempt; no SSLRequest is sent
  // expected: the driver reconnects with TLS and sends the token there
  ```

- Proposed solution: For `sslmode=allow`, the decision to try TLS should also hold when the driver itself refused the attempt because the connection was not encrypted. The SQLState cannot carry that: other refusals that TLS does not cure, such as a method that `requireAuth` forbids, use 08004 too, and 28000 makes `sslmode=prefer` retry without TLS. If `allow` is meant to stay unsupported, say so in the `oauthAllowUnencryptedConnection` entry.
- Retest: With `sslmode=allow`, a TLS-capable server that offers OAUTHBEARER receives no token on the first connection and an SSLRequest on a second one, both with `oauthToken` and with `oauthTokenProviderClassName`; `sslmode=disable` still fails. Or the documentation states that `allow` does not work with OAuth.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F8 minor: The DataSource setters give bean properties named `OAuthToken`, not `oauthToken`, so configuration by the documented name does not find them (least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: Pools and containers that set DataSource properties by name look for `setOauthToken`. All nine properties are affected, and the accessors cannot be renamed once released.
- Evidence:
  - fact: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists `OAuthToken`, `OAuthClientId`, and so on, because the name keeps its case where the first two letters are upper case. It lists `requireAuth` for the sibling `setRequireAuth`.
  - fact: `PGPropertyTest.dataSourceProperties` compares the names with `String.CASE_INSENSITIVE_ORDER`, so it does not notice.
  - inference: A container that maps a property name to `set` plus the capitalized name finds no `setOauthToken`, and reports an unknown property.
- Reproducer:

  ```java
  java.beans.Introspector.decapitalize("OAuthToken");
  // current:  "OAuthToken"
  // expected: "oauthToken", the documented property name
  ```

- Proposed solution: Name the accessors `getOauthToken`/`setOauthToken` and so on.
- Retest: For every `oauth*` entry of `PGProperty`, `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists a writable property with exactly that name.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F9 minor: A rejected token's reason goes only to a WARNING log record, not into the exception the caller gets (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87` · Confidence: high

- Problem: The caller sees only that OAuth authentication failed, without the status or the scope the server reported. A pool that retries with an expired token also writes one WARNING per attempt beside the exception it already reports.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:84`: `LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json);`; the string is then dropped.
  - fact: `doAuthentication` builds the exception from the ErrorResponse alone: `throw new PSQLException(errorMsg, ...)`. In a run, a server that sent `{"status":"invalid_token"}` and then an ErrorResponse gave an exception with only the ErrorResponse's text.
  - fact: The SCRAM code puts the failure into the exception: `SCRAM authentication failed: {0}` (`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:165`).
- Proposed solution: Keep the server's error result, and attach it as the cause of the exception raised for the ErrorResponse that follows, so that the main message stays the server's. Lower the log record to `FINEST`, like the other protocol messages. For an expired token the user would see `FATAL: OAuth bearer authentication failed for user "app"`, caused by `The server rejected the OAuth bearer token: {"status":"invalid_token"}`.
- Retest: With a server that answers the token with an error result and then an ErrorResponse, the thrown exception or its cause contains the result's status, and no WARNING record is emitted.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F10 minor: The error for an unencrypted OAuth connection offers only the insecure override and not TLS as the remedy (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: Users with a server without TLS, or with `sslmode=disable` or `allow`, read this message, and the only setting it names sends the bearer token in clear text.
- Evidence:
  - fact: Rendered text: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).`
- Proposed solution: Name the secure setting first. Full message: `OAUTHBEARER authentication requires a connection encrypted with TLS or GSS (RFC 7628). Set sslmode=verify-full, or at least sslmode=require. For testing only, oauthAllowUnencryptedConnection=true disables this check.` `OAuthAuthenticatorTest.unencryptedWithEncryptionRequirement` asserts the old text and changes with it.
- Retest: The message for an unencrypted connection names a setting that encrypts it before any setting that turns the check off.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F11 minor: A user whose server offers only OAUTHBEARER cannot tell from the SASL error whether to set a property or to upgrade the driver (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: This is the first error a user meets on connecting to an `oauth` server without a token. "None of them configured or supported" joins two causes with different fixes, and lacks its verb.
- Evidence:
  - fact: Rendered with no OAuth property set: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1086` computes both facts that tell the causes apart: whether the server offers OAUTHBEARER, and `isOAuthConfigured(info)`.
- Proposed solution: Report the two causes separately. For an offered but unconfigured OAUTHBEARER: `The server requested OAuth authentication (OAUTHBEARER), but no token is configured. Set oauthToken or oauthTokenProviderClassName.` For the rest: `The server requested SASL authentication with mechanisms [X], but the driver supports none of them.`
- Retest: With mechanisms `[OAUTHBEARER]` and no `oauth*` property set, the message names `oauthToken` and `oauthTokenProviderClassName`; with `[UNKNOWN-MECH]`, it says that the driver does not support the mechanism and names neither property.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F12 minor: Two token errors do not say whether `oauthToken` or a provider supplied the bad value, or which provider class (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133-137` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:135`: `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.` In a run, `oauthToken=Bearer abc` gives this text, which does not hint that the prefix is the mistake.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:389`: `OAuth token provider returned no token`, although `providerClassName` is in scope and the load error above prints it.
- Proposed solution: Render, without ever printing the token, for `oauthToken=Bearer abc`: `The OAuth bearer token from oauthToken does not match the format in RFC 6750 §2.1. Supply the bare access token, without a "Bearer " prefix, spaces, or line breaks.` For a provider, the first sentence reads `The OAuth bearer token from provider com.example.MyProvider does not match the format in RFC 6750 §2.1.` For an empty result: `OAuth token provider com.example.MyProvider returned no token.` `buildTokenMessage` sees only the token, so the source has to be passed to it or the check made where the source is known.
- Retest: Both errors name `oauthToken` or the provider class the value came from, and neither prints the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F13 minor: The comments say the code already supports an empty token for discovery, but a null token sends nothing and both sides would wait (correctness, comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1111` · Confidence: high

- Problem: No input reaches these branches today. A maintainer who adds discovery and trusts the comment gets a login that hangs until a timeout.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1104-1105`: "Following code already has support for that, even though it's not used yet." The comment at 1120-1124 describes the same flow.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1109-1111` calls `handleAuthenticationSASL` only inside `if (oauthToken != null)`, so the message that `buildTokenMessage(null)` builds is never sent.
  - fact: `resolveOAuthToken` returns null only when neither OAuth property is set, and `isOAuthConfigured` excludes that case before this branch.
  - inference: With a null token, the loop would return to `receiveChar()` while the server still waits for SASLInitialResponse.
- Proposed solution: Drop the null branches, both comments, and the nullable token parameters of `handleAuthenticationSASL` and `buildTokenMessage` with their two tests, and add them when discovery is written. If the hooks stay, call `handleAuthenticationSASL` for a null token too.
- Retest: Either no comment claims support for an empty token, or a null token makes the driver send the initial response `n,,\x01auth=\x01\x01`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F14 minor: `OAuthAuthenticator` and its constructor are public only so that a test in another package can call them (intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:27-30` · Confidence: high

- Problem: A caller outside the package can construct it and do nothing with it, since its other methods are package-private, yet the published driver exposes the type.
- Evidence:
  - fact: The sibling is package-private: `pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:37` `final class ScramAuthenticator {`. Its mock test, `ScramAuthenticatorChannelBindingTest`, is in `org.postgresql.core.v3`.
  - fact: The constructor is called outside the package only by `org.postgresql.test.core.v3.OAuthAuthenticatorTest`; `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:60` uses the class only for its logger name.
- Proposed solution: Make the class and the constructor package-private, move the mock test to `org.postgresql.core.v3`, and name the logger by string in `OAuthTest`.
- Retest: `OAuthAuthenticator` is package-private, and its tests still compile and run.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F18 minor: The `oauth*` entries never say when the driver uses OAuth, which server version it needs, or how a token provider is created (docs-pages)

`docs/content/documentation/use.md:544-555` · Confidence: high

- Problem: A user who sets `oauthToken` learns neither that it takes effect only when the server offers OAUTHBEARER (PostgreSQL 18 or later, `oauth` in `pg_hba.conf`), nor that `channelBinding=require` makes the connection fail.
- Evidence:
  - fact: `docs/content/documentation/use.md:544-577` mentions neither PostgreSQL 18, `pg_hba.conf`, nor `channelBinding`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1128` uses OAuth only where the server offers OAUTHBEARER and a token or provider is configured, and otherwise continues with SCRAM.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1093-1096` throws `Channel binding is not supported for OAuth authentication.` under `channelBinding=require`.
  - fact: `docs/content/documentation/use.md:558-559` says that a non-HTTPS issuer "is rejected with an error at connection time", but `validateOAuthIssuer` runs only on the token-provider path (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`).
  - fact: `pgjdbc/src/main/java/org/postgresql/util/ObjectFactory.java` accepts a public constructor that takes `Properties`, or a public no-argument one.
- Proposed solution: State in the `oauthToken` and `oauthTokenProviderClassName` entries when OAuth is used, which server version it needs, and the `channelBinding=require` conflict. Name the accepted constructors, and limit the issuer check to connections that call a provider.
- Retest: The page states the server requirement, the `channelBinding=require` conflict, the constructors a provider may have, and that the HTTPS check applies only when a provider is used.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F19 minor: README.md lists the `requireAuth` methods without `oauth`, and its property table has no row for the OAuth properties (change-reach, docs-pages)

`README.md:160-161` (outside the diff) · Confidence: high

- Evidence:
  - fact: `README.md:160`: "Supported: password, md5, gss, sspi, scram-sha-256, none." The change adds `oauth` to the same list in `PGProperty.REQUIRE_AUTH` and at `docs/content/documentation/use.md:535`.
  - fact: `README.md:161` has a row for the sibling `authenticationPluginClassName`, and nothing in the file mentions `oauth`.
- Proposed solution: Add `oauth` to the list, and rows for at least `oauthToken` and `oauthTokenProviderClassName`; the others can be left to the documentation page, as for `scramMaxIterations`.
- Retest: The `requireAuth` row of README.md lists the same methods as `PGProperty.REQUIRE_AUTH`, and the table names `oauthToken` and `oauthTokenProviderClassName`.

### F25 minor: `BuildTokenMessageTest` has no case for `=` before the end of a token or for a non-ASCII character (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41-52` · Confidence: high

- Problem: A pattern that accepts both passes the whole class. `buildTokenMessage` narrows each character with `(byte) c`, so a non-ASCII character that got past the check would be sent as a different byte.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:40` allows `=` only as a suffix: `[A-Za-z0-9._~+/-]+=*`.
  - fact: With the pattern changed to `[A-Za-z0-9._~+/=\\u0080-\\uffff-]+`, `./gradlew :postgresql:test --tests '*BuildTokenMessageTest'` still passes, although that pattern accepts `ab=cd`, `====`, and `café`, which the head rejects.
- Reproducer:

  ```java
  // rows to add to invalidToken
  "ab=cd",      // padding before the end
  "====",       // padding only
  "caf\u00e9",  // non-ASCII letter
  ```

- Retest: `invalidToken` has a row with `=` before the end, a row with only `=`, and a row with a non-ASCII character. The first two fail when `=` moves into the character class, and the third fails when non-ASCII characters are accepted.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F26 minor: `requireAuthForbidsOAuth` passes without the `requireAuth` check when the connection has no TLS (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:170` · Confidence: high

- Problem: The test does not allow an unencrypted connection, and the refusal for that has the same SQL state. CI pairs the OAuth tests with `ssl=yes`, so this affects runs against a server started with `SSL=no`.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:179` asserts only `PSQLState.CONNECTION_REJECTED`, which `OAuthAuthenticator.checkTransportEncryption` throws as well.
  - fact: With `isAllowed(authMethods, AuthMethod.OAUTH)` removed at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1090`, a plaintext attempt with this test's properties still fails with 08004, now with the message `OAUTHBEARER authentication requires an encrypted connection ...`.
- Suggestion:

  ```java
      PGProperty.USER.set(props, TestUtil.getOAuthUsername());
      PGProperty.OAUTH_ALLOW_UNENCRYPTED_CONNECTION.set(props, "true");
  ```

- Retest: Without TLS, the test fails when the `requireAuth` check for OAuth is removed.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F27 minor: No test checks that the OAuth accessors of `BaseDataSource` read and write their own property (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: Nine near-identical pairs are easy to cross, such as a scope setter that writes the username.
- Evidence:
  - fact: In a mutation run, 20 mutants survive on these accessors, for example the removal of `PGProperty::set` in `setOAuthToken`. `PGPropertyTest.dataSourceProperties`, which reaches them, writes each default value back and does not check the result.
  - fact: `TestUtil.configureOAuthIfNeeded` (`testkit/src/main/java/org/postgresql/test/TestUtil.java:417`) calls the other eight setters, but only with `authMode=oauth`; no test calls `setOAuthToken`.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setOAuthToken("token");
  ds.setOAuthScope("scope");
  // ...one distinct value per property
  assertAll(
      () -> assertEquals("token", ds.getOAuthToken()),
      () -> assertEquals("token", ds.getProperty("oauthToken")),
      () -> assertEquals("scope", ds.getOAuthScope()),
      () -> assertEquals("scope", ds.getProperty("oauthScope")));
  ```

- Proposed solution: Set each property to a distinct value through its setter, and compare both the getter and the matching `PGProperty` with that value.
- Retest: A test without a server fails when any one of the nine setters or getters is emptied or pointed at another OAuth property.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F28 minor: Two OAuth tests compare a driver message with its English text, although `requireAuthForbidsOAuth` says the text varies by locale (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197-200` · Confidence: high

- Problem: Translating a message would break these tests with no change in behavior.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:178`: "Assert only on the SQL state: the message is localized via GT.tr and varies by JVM locale."
  - fact: `OAuthAuthenticatorTest.unencryptedWithEncryptionRequirement` (lines 115-116) compares the English text too. `pgjdbc/src/test/java/org/postgresql/jdbc/ScramTest.java` compares with `GT.tr(expectedMessage)` for this reason.
  - fact: `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:41` defaults the test JVM to `user.language=TR`, and the driver ships a Turkish translation.
  - inference: The tests pass at this head because the new messages have no translations yet.
- Proposed solution: Compare with the `GT.tr` result, as `ScramTest` does.
- Retest: Both tests still pass when the messages are translated for the test locale, and each still fails when its check is removed.

### F29 minor: `connectionUnwrapPGDataSource` no longer calls `getConnection(user, password)`, and no other test passes credentials to it (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:96-99` · Confidence: high

- Problem: A data source that ignored the arguments and used its own user would now pass the suite.
- Evidence:
  - fact: At 15df70e, the test left the user unset and called `dataSource.getConnection(TestUtil.getUser(), TestUtil.getPassword())`.
  - fact: A search of the test sources finds no other call to `BaseDataSource.getConnection(String, String)` with arguments.
- Proposed solution: Keep a case that leaves the data source's credentials unset and passes them as arguments. In OAuth mode it can skip with `assumeNotOAuthMode()`, as the `DriverTest` cases do.
- Retest: A test fails when `getConnection(String, String)` ignores its arguments and uses the data source's own user and password.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F30 minor: The Docker scripts read `OAUTH` differently from the other switches and from each other: `off` turns OAuth on, and `on` or `all` leaves Keycloak out (correctness, change-reach, architecture)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: `OAUTH=off` and `false` install the validator and add the OAuth rules. `OAUTH=on`, `true`, or `all` through `docker/bin/postgres-server` gives a server that requires tokens and no Keycloak to issue them.
- Evidence:
  - fact: `docker/bin/postgres-server:62` starts Keycloak only for `[ "${OAUTH:-no}" = "yes" ]`.
  - fact: `docker/postgres-server/scripts/entrypoint.sh:57` and `docker/postgres-server/scripts/post-startup.sh:57,127` test `[[ "${OAUTH:-no}" != "no" ]]`.
  - fact: `docker/postgres-server/scripts/common.sh` defines `is_option_enabled` (`true`, `on`, `yes`) and `is_option_disabled` (`false`, `off`, `no`) for the other switches.
  - fact: Evaluated in bash, `off`, `false`, `on`, `true`, and `all` each give server OAuth on and Keycloak off; only `yes` gives both on.
- Reproducer:

  ```bash
  PGV=18 OAUTH=off docker/bin/postgres-server
  # current:  pg_oidc_validator is installed and the oauth pg_hba rule is added; Keycloak is not started
  # expected: OAuth stays off, as SSL=off and SCRAM=off do for their options
  ```

- Proposed solution: Decide in all four places by the same rule: on for the `is_option_enabled` values and for the CI values `smoke` and `all`, off otherwise. List `all` in the header of `docker/bin/postgres-server`.
- Retest: `OAUTH=off` and `OAUTH=false` install no validator and add no `oauth` rule; `OAUTH=on`, `OAUTH=true`, and `OAUTH=all` passed to `docker/bin/postgres-server` start Keycloak as `yes` does; `smoke` and `all` still work in CI.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F31 minor: The OAuth test setup, and with it the CI coverage job, installs a `.deb` from a moving `latest` release as root without checking its hash (security, reliability)

`docker/postgres-server/scripts/entrypoint.sh:63-66` · Confidence: high

- Problem: Whoever can replace that release asset runs code as root in the database container, on CI runners and on the machine of each developer who sets `OAUTH=yes`. A missing or broken nightly also fails the coverage job of unrelated pull requests, and `wget -q` prints no reason for a failed download.
- Evidence:
  - fact: `docker/postgres-server/scripts/entrypoint.sh:63-65` downloads `https://github.com/Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb` and runs `apt-get install -y` on it, with no version and no checksum. The script runs under `set -euo pipefail`.
  - fact: `.github/workflows/matrix.mjs:403` sets `oauth: {value: 'smoke'}` on the coverage row.
  - fact: The repository pins comparable inputs: `docker/postgres-head/Dockerfile` uses `FROM debian:trixie-slim@sha256:...`, and the actions in `.github/workflows/main.yml` are pinned to commit hashes.
- Proposed solution: Store the expected SHA-256 in the script, and verify the file before `apt-get install`. Because the `latest` build changes, this needs a fixed release or a copy of the package at a stable address. Replace `wget -q` with `wget -nv`, so that a failed download prints its URL and status.
- Retest: The script names one fixed build of the package; a downloaded file with other content makes it stop before `apt-get install`; and a download that returns 404 prints the URL and the status.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F32 minor: The OAuth setup accepts any PostgreSQL from 18 on but always installs the validator built for 18 (correctness)

`docker/postgres-server/scripts/entrypoint.sh:57-65` · Confidence: medium

- Problem: With PostgreSQL 19, the server would be told to load a library installed for another major version. That affects a local `OAUTH=yes` run once the default tag `latest` is 19, and the CI coverage job once `MAX_PG` is raised.
- Evidence:
  - fact: `docker/postgres-server/scripts/entrypoint.sh:57` tests `is_pg_version_at_least "18"`, and `:63` downloads `pg-oidc-validator-pgdg18.deb`.
  - fact: `.github/workflows/matrix.mjs:357` allows `greaterThanOrEqual('18')`, and the coverage row uses `pg_version: MAX_PG` (`'18'` at this head) with `oauth: smoke`.
  - inference: The `pgdg18` package installs into the PostgreSQL 18 library directory, which a version 19 server does not search. The package was not downloaded to confirm this.
- Proposed solution: Choose the package by `PG_MAJOR`, or limit the OAuth setup and the matrix rule to the versions a package exists for, and fail with a message for the others.
- Retest: For `PG_MAJOR=19`, the entrypoint either installs a validator built for 19 or stops with a message that names the supported version; the matrix generates no OAuth job for a version without a package.

### F35 minor: `./gradlew test -DauthMode=oauth` runs the suite without OAuth, because the build does not pass `authMode` to the test JVM (change-reach, least-surprise)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:53-54` · Confidence: high

- Problem: The change adds two switches and forwards only `enable_oauth_tests`. A developer who reproduces an `all` job locally gets password authentication and no warning.
- Evidence:
  - fact: `testkit/src/main/java/org/postgresql/test/TestUtil.java:317` reads the system property `authMode` in the test JVM; the forwarded names are the `pgjdbc.*` properties and those in the `passProperty` calls, and `authMode` is in neither.
  - fact: CI is not affected: `.github/workflows/main.yml:326` sets both through `_JAVA_OPTIONS`, which every JVM reads.
- Reproducer:

  ```bash
  ./gradlew :postgresql:test -DauthMode=oauth
  # current:  TestUtil.isOAuthMode() is false in the test JVM, and the tests use the password
  # expected: the tests authenticate through OAuth
  ```

- Proposed solution: Forward `authMode` too, and the `oauth*` properties that `TestUtil.getOAuthIssuer` and its siblings read, since those overrides are lost in the same way.
- Retest: `./gradlew test -DauthMode=oauth -DoauthIssuer=x` makes `TestUtil.isOAuthMode()` true and `TestUtil.getOAuthIssuer()` return `x` in the test JVM.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F36 minor: The test setup calls the token endpoint an issuer and a user's password a client secret (vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:58-63` · Confidence: high

- Problem: `OAuthTestTokenProvider` is the only sample implementation in the repository, so a provider author who copies it misreads `oauthIssuer` and `oauthClientSecret`.
- Evidence:
  - fact: `testkit/src/main/java/org/postgresql/test/TestUtil.java:59` sets `OAUTH_ISSUER` to `http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token`; the issuer the server is configured with in `docker/postgres-server/scripts/entrypoint.sh` is `http://keycloak:8080/realms/pgjdbc`.
  - fact: `OAuthTestTokenProvider.fetchToken` sends `getClientSecret()` as `&password=`. In `keycloak/realm.json` the value is the password of user `testoauth`, and the client is `"publicClient": true`, so it has no secret.
  - inference: From memory of RFC 6749 and RFC 8414: a client secret authenticates the client, the resource owner password authenticates the user, and the token endpoint is a separate URL that the issuer publishes.
- Proposed solution: Set `OAUTH_ISSUER` to the realm URL and derive the token endpoint from it in the test provider, and pass the user's password under its own name, or use a confidential client with a real secret.
- Retest: The test issuer is an issuer URL, and no user password is passed through `oauthClientSecret`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F37 minor: The matrix comment cites RFC 7632, which is not the OAuth SASL specification; the RFC is 7628 (comments)

`.github/workflows/matrix.mjs:359` · Confidence: high

- Evidence:
  - fact: The driver and the docs cite RFC 7628 for the same rule, for example `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:61` and `docs/content/documentation/use.md:575`.
  - inference: From memory: RFC 7632 is "Endpoint Security Posture Assessment: Enterprise Use Cases".
  - inference: The driver and the docs cite §4 where this comment cites Section 3. From memory, §4 of RFC 7628 holds the examples and Section 3 defines the mechanisms, so the section in the driver's texts is worth checking against the RFC.
- Suggestion:

  ```text
  // OAuth requires SSL according to RFC 7628 Section 3.
  ```

- Retest: The comment above the `oauth` to `ssl` rule cites RFC 7628.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

### F38 nit: `sendDummyResponse` says it completes a failed discovery exchange, but the driver sends it after the server rejects a token (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:90-93` · Confidence: high

- Evidence:
  - fact: Its only caller is `handleAuthenticationSASLContinue` (`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87`), which first logs `Server rejected OAuth bearer token`; the driver never starts a discovery exchange.
- Suggestion:

  ```java
     * Sends a SASLResponse with a single 0x01 byte, required by RFC 7628 section 3.2
     * after the server reports an error, so that it can end the exchange.
     */
    void sendDummyResponse() throws IOException {
  ```

- Retest: The Javadoc of `sendDummyResponse` names the server's error result as the trigger, not discovery.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F39 nit: The out-of-order errors say `SASL CONTINUE` and `SASL FINAL`, which are not names of protocol messages (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1203` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1185,1197,1201`: `SASL CONTINUE message received out of order.`, `Unexpected SASL FINAL message received for OAuth authentication.`, `SASL FINAL message received out of order.`
  - fact: The driver already uses the protocol's names elsewhere, as in `Received AuthenticationSASL message with 0 mechanisms!`.
- Proposed solution: Use the protocol names: `AuthenticationSASLContinue message received out of order.`, `Unexpected AuthenticationSASLFinal message received for OAuth authentication.`, `AuthenticationSASLFinal message received out of order.`
- Retest: The three messages name AuthenticationSASLContinue and AuthenticationSASLFinal.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F40 nit: The names in `OAuthAuthenticatorTest` give the setup but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108-109` · Confidence: high

- Problem: A failure report for `unencryptedWithEncryptionRequirement` does not say whether the connection should be refused or accepted with a warning.
- Evidence:
  - fact: All six tests follow the pattern `<transport>With[out]EncryptionRequirement`. `ValidateOAuthIssuerTest`, in the same change, names the outcome: `httpIssuerRejected`, `httpsIssuerPasses`.
- Proposed solution: Put the outcome in each name, for example `unencryptedConnectionIsRefusedByDefault`, `unencryptedConnectionLogsAWarningWhenAllowed`, and `tlsConnectionIsAcceptedWithoutAWarning`.
- Retest: Each test name in the class states the scenario and the outcome it asserts.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F41 nit: `configureOAuthIfNeeded` and `addOAuthProperties` repeat the same guards and the same eight settings (simplicity)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:444-468` · Confidence: high

- Problem: A new OAuth setting has to be added twice, and the copies already differ: only one keeps a caller's `oauthAllowUnencryptedConnection`.
- Evidence:
  - fact: `configureOAuthIfNeeded` (`testkit/src/main/java/org/postgresql/test/TestUtil.java:417-437`) always calls `setOAuthAllowUnencryptedConnection(true)`; `addOAuthProperties` sets it only where it is null.
- Proposed solution: Build the default OAuth properties in one method, and have the DataSource helper apply each through `BaseDataSource.setProperty(PGProperty, String)`.
- Retest: The OAuth test settings are listed in one place, and both paths treat a caller's `oauthAllowUnencryptedConnection` alike.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F42 nit: The CI step that prints how to start the server leaves out `OAUTH` (change-reach)

`.github/workflows/main.yml:175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `.github/workflows/main.yml:175` and the step name at 159 list `PGV`, `TZ`, `XA`, `SSL`, `SCRAM`, and `CREATE_REPLICAS`; the change passes `OAUTH` to the same step.
- Proposed solution: Add `OAUTH=$OAUTH COMPOSE_PROFILES=$COMPOSE_PROFILES` to the printed command, and `OAUTH` to the step name.
- Retest: The printed command of an `oauth_smoke` job includes the variables that start Keycloak.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Class C1: The contract of the token provider API is incomplete

Root cause: The Javadoc of the new plugin interface documents the wiping of the returned array and leaves the rest of the contract to be read from the driver's code.

### F15 minor: `OAuthTokenProvider` does not say what form the token takes, which constructor the class needs, or how long an instance lives (naive-reader, concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-30` · Confidence: high

- Problem: An author who returns `Bearer <token>`, the form of the HTTP header, or whose class has only a constructor with other arguments, gets a failed connection. One who caches the token in an instance field fetches a new one for every connection.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133-139` adds `Bearer ` itself, and rejects a token that does not match `[A-Za-z0-9._~+/-]+=*`.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387` rejects a null or empty array; the Javadoc excludes only null.
  - fact: `pgjdbc/src/main/java/org/postgresql/util/ObjectFactory.java` requires a public constructor that takes `Properties`, or a public no-argument one.
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:369-386` creates an instance for each authentication attempt and calls `getToken` on it once.
- Proposed solution: State in the Javadoc: the class needs a public constructor that takes `Properties` or none; the driver creates an instance for each authentication attempt and calls `getToken` once; several attempts can run at the same time, so state shared between instances must be thread-safe; the array holds the bare access token, without the `Bearer ` prefix, and is neither null nor empty.
- Retest: The Javadoc of `OAuthTokenProvider` answers, without the code: is the `Bearer ` prefix included, may the array be empty, which constructor does the class need, and how long does an instance live.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F16 minor: The contract of `getToken` does not say that the server's `authentication_timeout` limits the call, or that the driver sets no limit by default (reliability)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:16-30` · Confidence: high

- Problem: A provider that waits for a person, such as one for the device flow, loses the connection when the server's limit expires. A provider that hangs blocks `getConnection` without end at the default `loginTimeout=0`.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107` calls the provider while the driver handles the server's authentication request, with the connection open.
  - fact: `docs/content/documentation/use.md:301`: `loginTimeout` defaults to `0`. When it is set, `pgjdbc/src/main/java/org/postgresql/Driver.java:412` interrupts the attempt with `futureTask.cancel(true)`.
  - inference: From memory of the PostgreSQL documentation: `authentication_timeout` defaults to one minute, after which the server closes a connection that has not authenticated.
- Proposed solution: State in the Javadoc and in the `oauthTokenProviderClassName` entry that the call must finish within the server's `authentication_timeout`, that `loginTimeout` interrupts it, that a provider needs its own network timeouts, and that a slow or interactive flow should obtain and cache the token before connecting.
- Retest: The Javadoc of `getToken` names `authentication_timeout` and `loginTimeout` as the limits on the call.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F17 minor: "Not yet known" does not tell a provider author when an `OAuthTokenRequest` field is null (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15` · Confidence: high

- Problem: "Yet" suggests that the driver learns the value later, for example from the server, and calls the provider again with it. That call never comes.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:379-384` fills every field from a connection property, and `getToken` is called once per authentication attempt.
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:25` repeats the phrase: "Individual fields may be null when not yet known".
- Proposed solution: Say which connection property each field carries, and that the field is null when that property is not set, here and in the `@param request` text of `OAuthTokenProvider.getToken`.
- Retest: Neither `OAuthTokenRequest` nor `OAuthTokenProvider` says "not yet known", and the documentation of each field names the connection property it carries.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C4: The contributor documentation does not cover the OAuth setup

Root cause: The OAuth setup was documented in the header of `docker/bin/postgres-server`, and not on the pages that describe the other routes.

### F33 minor: The documented `OAUTH=yes docker compose up` route starts the server without Keycloak (change-reach, docs-pages)

`docker/postgres-server/README.md:22` · Confidence: high

- Problem: The server then has OAuth rules in `pg_hba.conf`, and nothing issues tokens. On an arm64 host, the amd64-only validator package also does not match the platform.
- Evidence:
  - fact: `docker/postgres-server/docker-compose.yml` puts `keycloak` under `profiles: [oauth]`, and `pgdb` depends on it with `required: false`.
  - fact: This README starts the server with `docker compose up`. `COMPOSE_PROFILES=oauth` is set only by `docker/bin/postgres-server` and `.github/workflows/main.yml`, and `PG_PLATFORM` only by the former.
  - inference: Read from the Compose file, not run, because Docker was not available.
- Proposed solution: Name the full command, `COMPOSE_PROFILES=oauth OAUTH=yes PGV=18 docker compose up`, with `PG_PLATFORM=linux/amd64` on arm64, or point to `docker/bin/postgres-server` for OAuth.
- Retest: The command the README gives for OAuth starts both `pgdb` and `keycloak`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F34 minor: TESTING.md does not mention `OAUTH` or how to run the OAuth tests (change-reach, docs-pages)

`TESTING.md:59-61` (outside the diff) · Confidence: high

- Problem: `OAuthTest` skips without `-Denable_oauth_tests=true`, which no page names, so a contributor sees skipped tests and no way to run them.
- Evidence:
  - fact: `TESTING.md:56-61` copies the option list of `docker/bin/postgres-server`, which this change extends with `OAUTH`.
  - fact: A search for `enable_oauth_tests` finds the Gradle script, `matrix.mjs`, and `TestUtil`, and no documentation.
  - fact: The SCRAM tests have their own section, "9 - SCRAM authentication tests".
- Proposed solution: Add the `OAUTH` line to the list, and a section beside the SCRAM one that gives the server command, `PGV=18 OAUTH=yes docker/bin/postgres-server`, and the Gradle property.
- Retest: TESTING.md lists `OAUTH` and gives a command that runs `OAuthTest` without skipping it.

## Held until the code is settled

### F21 minor: The feature commit message leaves out what a user can observe: the refusal over unencrypted connections, the precedence over SCRAM, and the property names (change-description)

no line · Confidence: high

- Problem: CONTRIBUTING.md says the change log is generated from the commit messages. This one names no property to search for, and misspells "bearer" as "berarer".
- Evidence:
  - fact: 0895f0f: "Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface"
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1090` selects OAuth before SCRAM when both are offered and OAuth is configured; `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58` refuses an unencrypted connection unless `oauthAllowUnencryptedConnection=true`.
  - fact: `CONTRIBUTING.md:424`: "we use the git commit messages to **generate the change log**"
- Proposed solution: Add the outcomes to the body: OAUTHBEARER is used when the server offers it and `oauthToken` or `oauthTokenProviderClassName` is set, ahead of SCRAM; it is refused without TLS or GSS unless `oauthAllowUnencryptedConnection=true`; `requireAuth` accepts `oauth`.
- Retest: The feature commit body names the two token properties, the encryption requirement with its override, and the order relative to SCRAM.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Older than this change

### F7 minor, pre-existing: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` (outside the diff) · Confidence: high

- Problem: The server accepts the token, and the driver then rejects the connection. The only way through is `requireAuth=oauth,gss`, which also permits GSS authentication.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1213`: `if (pgStream.isGssEncrypted()) { AuthMethod.checkAuth(authMethods, AuthMethod.GSS); }` runs for every AuthenticationOk, whichever method authenticated.
  - fact: Run of `doAuthentication` against a local socket, with a `PGStream` whose `isGssEncrypted()` returns true. OAuth login: `requireAuth=oauth` gives `Authentication method is not allowed by requireAuth` after the token is sent; `requireAuth=oauth,gss` authenticates.
  - fact: The check is older than this change: at 15df70e, the same run with a cleartext password gives the same error for `requireAuth=password`, and authenticates with `requireAuth=password,gss`.
- Reproducer:

  ```java
  Properties info = new Properties();
  info.setProperty("oauthToken", "abc");
  info.setProperty("requireAuth", "oauth");
  // stream.isGssEncrypted() == true; the server offers OAUTHBEARER, then sends AuthenticationOk
  doAuthentication(stream, "host", "user", info);
  // current:  PSQLException: Authentication method is not allowed by requireAuth
  // expected: returns normally
  ```

- Proposed solution: The check should ask whether another method authenticated the session, and count GSS encryption as the authentication method only where the server sent AuthenticationOk without completing one. `isFinishedAuthenticationRequests()` cannot tell the two apart, because the driver also sets it once GSS encryption is established.
- Retest: Over a GSS-encrypted stream, an OAuth login succeeds with `requireAuth=oauth`, and a password login with `requireAuth=password`. A server that sends AuthenticationOk over that stream without requesting authentication is still rejected with `requireAuth=oauth`.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL 18 server, Keycloak, or Docker was available, so OAuthTest, the container scripts, and the CI mode that runs all tests over OAuth were read and not run; a real login could show a defect that reading missed.
- The texts of RFC 7628, RFC 6750, and the PostgreSQL 18 documentation were not available; whether they require a verified server certificate decides the severity of the question about TLS without certificate verification.
