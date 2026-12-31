# Review ledger: feat: add OAuth Bearer authentication support

/var/tmp/eval-247/tmp/tmp.jKUh58XjSQ/repo · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (4 major, 33 minor, 5 nit)
Axes run: correctness (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), security (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md; diff coverage and mutation reports in measure/), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), formats (group-2, profile medium), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), measurements (diff coverage and mutation ran for pgjdbc without a PostgreSQL server: 63 of 203 changed lines executed, 23 of 178 mutants killed; tests of pgjdbc-mockito-test count in neither report); skipped: result-fidelity (the change computes no value users read as a result), concurrency-lifecycle (no thread, lock, executor, or shared state changes, and socket ownership is as before), performance (the changed code runs once per connection attempt, on no per-request or per-item path), helm-charts (no Helm chart in the change), agent-instructions (no instruction or decision record file in the change), family-sweep (no family qualified: no two findings about what the code does share a property and sites); failed: none
Not checked: A login against a real PostgreSQL 18 server with Keycloak, including how the server validates and rejects tokens: no server was available, so OAuthTest was skipped, and the driver ran only against a stub server; The Docker setup and the jobs the CI matrix generates: neither could run here, so both were checked by reading only; OAuth over a real GSS-encrypted connection: no Kerberos setup was available, so only the driver's own check was run, with the encryption flags set by hand; Agreement with the text of RFC 7628, RFC 6750, and the PostgreSQL 18 protocol documentation: the documents could not be read here

## Class C1: No test reaches the OAuth login path without a PostgreSQL 18 server

Root cause: The branches of `doAuthentication` and `resolveOAuthToken` are tested only by `OAuthTest`, which is skipped without PostgreSQL 18 and Keycloak and covers one server configuration; one fake server that sends `AuthenticationSASL` lets all of these cases be tested.

### F2 major: No test fails if the driver stops refusing a plaintext `http` issuer when it connects (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377` · Confidence: high

- Problem: If the call here were lost, or moved after `getToken`, the client secret would go to a provider with an unprotected URL, and every test would stay green.
- Evidence:
  - fact: `docs/content/documentation/use.md:558-559`: "By default, a non-HTTPS issuer is rejected with an error at connection time."
  - fact: `ValidateOAuthIssuerTest` calls `ConnectionFactoryImpl.validateOAuthIssuer` directly, so it does not depend on this call.
  - fact: `OAuthTest.tokenProvider`, the only test that connects with a provider in its own properties, sets `PGProperty.OAUTH_ALLOW_INSECURE_ISSUER.set(props, "true")` (`OAuthTest.java:123`), and `TestUtil.addOAuthProperties` sets the same property for the "all" mode.
  - fact: The path needs no PostgreSQL: against a `ServerSocket` that sends one `AuthenticationSASL` message, the login failed with SQLState 22023 and the provider was not called. `LoginTimeoutTest` already fakes a listening server.
- Reproducer:

  ```java
  // A fake server offers OAUTHBEARER; RecordingProvider notes whether getToken ran.
  props.setProperty("oauthTokenProviderClassName", RecordingProvider.class.getName());
  props.setProperty("oauthIssuer", "http://issuer.example.com");
  props.setProperty("oauthAllowUnencryptedConnection", "true");

  SQLException ex = assertThrows(SQLException.class, () -> DriverManager.getConnection(url, props));
  assertEquals("22023", ex.getSQLState()); // holds at the head, but no test in the change asserts it
  assertFalse(RecordingProvider.called);
  ```

- Proposed solution: Add a connection test with a provider and an `http` issuer that asserts the SQLState and that the provider was not called.
- Retest: A test connects with a token provider and the issuer `http://issuer.example.com`, and fails when `resolveOAuthToken` no longer checks the issuer, or checks it only after `getToken`.

### F32 minor: No test sets both `oauthToken` and `oauthTokenProviderClassName`, so the documented precedence of the token is untested (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-366` · Confidence: high

- Evidence:
  - fact: `docs/content/documentation/use.md:546`: "Takes precedence over `oauthTokenProviderClassName`." and `:550`: "Ignored when `oauthToken` is set."
  - fact: `OAuthTest.staticToken` sets only the token and `OAuthTest.tokenProvider` only the provider; `TestUtil.addOAuthProperties` leaves properties alone that already have either.
  - fact: Against a stub server with both set, the driver sent the static token and did not call the provider.
- Reproducer:

  ```java
  props.setProperty("oauthToken", "static");
  props.setProperty("oauthTokenProviderClassName", RecordingProvider.class.getName());
  // expected: SASLInitialResponse carries "auth=Bearer static", and getToken is not called
  ```

- Proposed solution: Add a login test with both properties set to different tokens.
- Retest: A test with both properties set fails when the provider's token is sent, or when `getToken` is called at all.

### F33 minor: No test covers what the driver does with the provider's result: refusing a null or empty token, and wiping the array after use (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386-392` · Confidence: high

- Problem: The wipe is a security promise to implementers of `OAuthTokenProvider`. Nothing would fail if it were removed, or skipped when the driver refuses the token's format.
- Evidence:
  - fact: `OAuthTokenProvider.java:18-19`: "the driver will wipe the contents of the array returned by this method after it has been used for authentication"; line 27: "@return the token; must not be null".
  - fact: `OAuthTestTokenProvider`, the only provider in the tests, returns a non-empty `token.toCharArray()` and keeps no reference to it, so the server tests cannot observe either behavior.
  - fact: Against a stub server, the head wipes the array after a login and after a format error, and refuses null and empty with SQLState 08004.
  - fact: The branch for a provider class that cannot be loaded (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:371-374`) has no test either.
- Reproducer:

  ```java
  public static class KeepingProvider implements OAuthTokenProvider {
    static char[] token;
    @Override public char[] getToken(OAuthTokenRequest request) {
      return token = "secret".toCharArray();
    }
  }
  // after the login attempt, expected:
  assertArrayEquals(new char[6], KeepingProvider.token);
  ```

- Proposed solution: Add login tests with small providers: one that keeps the array it returned, one that returns null, one that returns an empty array, and a class name that does not exist.
- Retest: Tests fail when the `Arrays.fill` of the token is removed, also for a login where the driver refuses the token's format, and when a null or an empty token from the provider is not refused with `CONNECTION_REJECTED`.

### F34 minor: No test covers a server that offers both OAUTHBEARER and SCRAM, although the new code chooses between them (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1090` · Confidence: high

- Problem: The integration server offers one mechanism per `pg_hba.conf` rule, so neither the preference for OAuth nor the fallback to SCRAM is ever exercised. A server that offers only OAUTHBEARER to a client without a token is untested as well.
- Evidence:
  - fact: All eight tests of `OAuthTest` configure a token or a provider and log in as `testoauth`, whose only rule is `oauth`; the change's other new tests make no login.
  - fact: Against a stub server, each row of the reproducer gave the result shown at the head.
- Reproducer:

  ```java
  // offered: OAUTHBEARER, SCRAM-SHA-256; password=pw
  // oauthToken=tok                                -> client sends OAUTHBEARER
  // oauthToken=tok, requireAuth=scram-sha-256     -> client sends SCRAM-SHA-256
  // no OAuth property                             -> client sends SCRAM-SHA-256
  // offered: OAUTHBEARER only, no OAuth property  -> CONNECTION_REJECTED
  ```

- Proposed solution: Cover the selection as a table of offered mechanisms, configured credentials, and `requireAuth` against the mechanism the client sends, or the error, with a fake server.
- Retest: Tests cover each row of the reproducer, and fail when `isOAuthConfigured` always returns true or when `requireAuth` is ignored in the choice.

## Class C3: The commit messages do not match the final diff

Root cause: The messages were not brought in line with what the commits add; one reword pass fixes them.

### F3 major: The message of commit 71d1f28 names a property and a `requireAuth` value that do not exist: `oauthAllowUnencrypted` and `oauth-bearer` (change-description, intent-scope)

no line · Confidence: high

- Problem: Someone who takes `oauth-bearer` from the history gets `Invalid authentication method: oauth-bearer`. The message also lists three properties where the commit documents nine.
- Evidence:
  - fact: The message says "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: The commit adds `oauthAllowUnencryptedConnection` and lists `oauth` (`docs/content/documentation/use.md:574`, `:535`), and `AuthMethod.fromString` accepts only `"oauth"`.
  - fact: It also documents `oauthIssuer`, `oauthAllowInsecureIssuer`, `oauthClientId`, `oauthClientSecret`, `oauthScope`, and `oauthUsername`.
- Proposed solution: Reword the body, for example: "Add the nine oauth* properties to the connection parameters reference, and list oauth among the requireAuth methods."
- Retest: Every property name and `requireAuth` value in the message exists in `PGProperty` and `AuthMethod`, and the message does not present a partial list as the whole.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F4 major: The message of commit 1d557ab says the OAuth tests run in a separate job, but the commit adds an axis to the existing test matrix and runs them in the coverage job (change-description, intent-scope)

no line · Confidence: high

- Problem: A reader who looks for an OAuth job finds none, and does not learn that the coverage job now starts Keycloak and installs the OAuth validator, or that an `all` mode routes the whole suite through OAuth.
- Evidence:
  - fact: The message reads "ci: add job for OAuth tests run" and "OAuth tests require specific setup, so run them in separate job."
  - fact: The commit adds no job to `.github/workflows/main.yml`, only `COMPOSE_PROFILES` and `OAUTH` on the existing matrix job. It adds the `oauth` axis (`.github/workflows/matrix.mjs:201-209`), pins `oauth: {value: 'smoke'}` on the coverage row (`:402-403`), and requires a row for each of `no`, `smoke`, and `all` (`:436`).
- Proposed solution: Reword it, for example "ci: add an oauth axis to the test matrix", with a body that says that the coverage job runs the smoke tests and that the `all` mode routes the whole suite through OAuth. If a separate job was the intent, move the tests there instead.
- Retest: The message describes where the OAuth tests run in `main.yml` and `matrix.mjs` at that commit, and names the `all` mode if the commit still adds it.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Findings without a class

### F1 major: A token or client secret set through the DataSource setters ends up in the connection URL, so `DatabaseMetaData.getURL()` and the driver's log records expose it (security)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577` · Confidence: high

- Problem: Anyone who logs or displays the connection's URL, or reads the driver's `FINE` log, gets a bearer token that can be replayed and a client secret that is usually long-lived. The DataSource keeps the password out of both, so a user who moves from `setPassword` to `setOAuthToken` loses that protection without notice.
- Evidence:
  - fact: `setOAuthToken` and `setOAuthClientSecret` store the value in `properties` (`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1576`, `:1648`), and `getUrl()` appends every property present there to the URL (`:1487-1497`). The password is a separate field, passed as an argument: `DriverManager.getConnection(getUrl(), user, password)` (`:99`).
  - fact: The URL is logged at `Driver.java:294` (`"Connecting with URL: {0}"`) and at `BaseDataSource.java:101` and `:106`. `PgDatabaseMetaData.getURL()` returns `PgConnection.creatingURL` (`PgDatabaseMetaData.java:121-123`, `PgConnection.java:714-716`).
  - fact: Run at the reviewed head against a stub server that accepts the token: `getMetaData().getURL()` returned `jdbc:postgresql://127.0.0.1:33165/d?...&oauthClientSecret=CLIENT-SECRET&oauthToken=TOKEN-SECRET&...`, and the `Connecting with URL` and `Created a ...` records held the same URL. When the server refused the login, the `Failed to create a ...` record held it too. The password appeared in none of them.
  - fact: `sslPassword` already reaches the URL the same way (`BaseDataSource.java:800-802`).
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setUser("u");
  ds.setPassword("PASSWORD-SECRET");
  ds.setOAuthToken("TOKEN-SECRET");
  ds.setOAuthClientSecret("CLIENT-SECRET");
  try (Connection c = ds.getConnection()) { // server that authenticates with OAUTHBEARER
    c.getMetaData().getURL();
    // current:  jdbc:postgresql://.../?oauthClientSecret=CLIENT-SECRET&oauthToken=TOKEN-SECRET
    // expected: neither secret in the URL, as for PASSWORD-SECRET
  }
  ```

- Proposed solution: `BaseDataSource.getConnection` decides what goes into the URL and what goes beside it. It should pass a property that holds a secret as it passes the password: in the `Properties` given to `DriverManager.getConnection(url, props)`, with a URL that omits it, and log that same URL. Whether a property holds a secret is best stated once, on `PGProperty`; that would also cover `sslPassword`. The public `getUrl()` can keep its round trip with `setUrl()`. Masking only the log calls is not enough, because `DatabaseMetaData.getURL()` would still return the secrets.
- Retest: Connect through a `PGSimpleDataSource` on which `setOAuthToken` and `setOAuthClientSecret` were called, with the `org.postgresql` logger at `FINE`: OAuth authentication still succeeds, and neither value appears in `getMetaData().getURL()` or in any log record. The same holds for a connection attempt that fails, and for a token set with `setProperty("oauthToken", ...)`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F5 minor: With `sslmode=allow`, OAuth fails on the plaintext attempt and the driver never tries TLS (correctness, least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: `sslmode=allow` connects in plaintext first and upgrades to TLS when that attempt is refused. Here the driver itself refuses to send the token, so the connection fails even against a server that offers TLS.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62` throws with `PSQLState.CONNECTION_REJECTED` (08004), while `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:451-453` retries with TLS only for `INVALID_AUTHORIZATION_SPECIFICATION` (28000).
  - fact: Run against a stub server that offers TLS and `OAUTHBEARER`: one connection, no SSLRequest, and 08004 at the client, with `oauthToken` and with `oauthTokenProviderClassName`. When the same stub refuses a SCRAM login with 28000, the driver opens a second connection over TLS.
  - fact: The Javadoc of `tryConnectWithSsl` states the expectation: "plaintext is tried first, but if the server rejects it (e.g. the database requires SSL), the driver upgrades to SSL."
- Reproducer:

  ```java
  // The server accepts plaintext and TLS, and its pg_hba.conf has: host all testoauth all oauth ...
  props.setProperty("user", "testoauth");
  props.setProperty("sslmode", "allow");
  props.setProperty("oauthToken", token);
  DriverManager.getConnection(url, props);
  // current:  08004 "OAUTHBEARER authentication requires an encrypted connection ...", TLS never tried
  // expected: the driver reconnects with TLS and authenticates
  ```

- Proposed solution: The retry decision in `openConnectionImpl` should upgrade when the plaintext attempt failed because the mechanism needs an encrypted connection, and the failure should carry that reason, for example as an exception type of its own. Changing the SQLState to 28000 is not the way: the state would misreport the cause, and `sslmode=prefer` would also reconnect on it.
- Retest: With `sslmode=allow` and a server that offers TLS and OAUTHBEARER, the driver opens a second connection with SSLRequest and sends the token only there, with `oauthToken` and with `oauthTokenProviderClassName`. With `sslmode=disable` the connection still fails without sending the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F6 minor: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` (outside the diff) · Confidence: high

- Problem: The change accepts GSS encryption as a transport for OAuth, but `AuthenticationOk` then also requires `gss` in `requireAuth`. The user sees "Authentication method is not allowed by requireAuth" although OAuth was the method used.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55` accepts the transport when `pgStream.isGssEncrypted()`; `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` runs `AuthMethod.checkAuth(authMethods, AuthMethod.GSS)` whether or not another method finished authentication.
  - fact: `doAuthentication` run on a stream with its GSS flags set, without Kerberos, against a stub that accepts the token: `requireAuth=oauth` fails with "Authentication method is not allowed by requireAuth", and `requireAuth=oauth,gss` is accepted.
  - fact: At the merge base the `gss` check is the same and `requireAuth=oauth` is an invalid value; the change adds the value and the claim that OAuth works over GSS.
  - fact: `enableGSSEncrypted` already calls `setFinishedAuthenticationRequests()` (`ConnectionFactoryImpl.java:708`), so that flag is true before the server sends any authentication request.
  - inference: `requireAuth=scram-sha-256` over GSS encryption takes the same path and fails the same way, at the merge base too.
- Proposed solution: At `AuthenticationOk`, GSS encryption should count as the authentication method only when the server requested no other authentication after the encryption was set up. `isFinishedAuthenticationRequests()` cannot tell that, because GSS setup already sets it: `doAuthentication` has to record on its own that it answered a request. Skipping the `gss` check whenever the flag is set would let `requireAuth=oauth` accept a connection on which no token was sent.
- Retest: With a GSS-encrypted stream and a completed OAUTHBEARER exchange, `requireAuth=oauth` accepts `AuthenticationOk`; `requireAuth=scram-sha-256` does the same after a completed SCRAM exchange. `requireAuth=oauth` still rejects a GSS-encrypted connection on which the server requested no authentication.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F7 minor: With the default `sslmode=prefer`, the driver sends the bearer token to a server whose certificate it never checked, and the OAuth documentation does not say so (security)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Problem: An attacker on the network path who can remove TLS, which the driver's encryption check guards against, can also terminate TLS with a self-signed certificate. The check then passes and the attacker reads a token that can be replayed. The error message and the docs name encryption as the only requirement.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55-57` accepts any `SSLSocket`. Below `verify-ca`, `LibPQFactory.java:183-185` installs `new NonValidatingTM()`, and `SslMode.of` returns `PREFER` when neither `sslmode` nor `ssl` is set.
  - fact: Run at the reviewed head: a stub server with a self-signed certificate for `CN=evil.example` offered OAUTHBEARER to a client that connected to `localhost` with only `oauthToken` set. It received the token, and the driver logged no warning. `sslmode=require` gave the same result; with `sslmode=verify-full` the connection failed before the token was sent.
  - fact: The `sslmode` entry (`docs/content/documentation/use.md:152`) says that `require`, `allow`, and `prefer` do not check the certificate, but no OAuth entry (`:544-577`) mentions it.
  - inference: RFC 6750 and RFC 7628 are expected to require the client to validate the server's certificate before it sends a bearer token. Their text was not available to this review.
- Proposed solution: Say in the `oauthToken` and `oauthTokenProviderClassName` entries that only `sslmode=verify-full` keeps the token from an impostor server. Whether the driver should also warn, or refuse, when the certificate was not verified is a choice for the maintainers: a warning would appear on every connection of a pool that uses `sslmode=require`.
- Retest: The OAuth entries of `use.md` name the `sslmode` that protects the token from an impostor server, or the driver does not send the token to a server whose certificate it did not verify.

### F8 minor: The data source setters expose the bean properties as `OAuthToken`, `OAuthIssuer`, and so on, so a framework that binds the documented name `oauthToken` finds no such property (formats)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: Connection pools and application servers that configure `PGSimpleDataSource` by bean property name fail for all nine OAuth properties when given the documented spelling. Once released, the accessor names are public API.
- Evidence:
  - fact: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists `OAuthToken`, `OAuthTokenProviderClassName`, `OAuthIssuer`, `OAuthAllowInsecureIssuer`, `OAuthClientId`, `OAuthClientSecret`, `OAuthScope`, `OAuthUsername`, and `OAuthAllowUnencryptedConnection`, but `requireAuth` and `gssEncMode` for their neighbors.
  - fact: `PGProperty` and `docs/content/documentation/use.md:544` spell the property `oauthToken`.
  - fact: The class keeps aliases for this reason (`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:2052-2053`): "to help with ease-of-use with other database tools / frameworks which expect normal java bean getters / setters to exist for the property names."
- Reproducer:

  ```java
  new PropertyDescriptor("requireAuth", PGSimpleDataSource.class); // works
  new PropertyDescriptor("oauthToken", PGSimpleDataSource.class);
  // current:  IntrospectionException: Method not found: isOauthToken
  // expected: resolves the getter and the setter
  ```

- Proposed solution: Name the accessors `getOauthToken`/`setOauthToken`, and the same for the other eight, as `getGssEncMode` does.
- Retest: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists a readable and writable property spelled exactly like each `oauth*` connection property, for example `oauthToken` and `oauthAllowInsecureIssuer`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F9 minor: The error for an OAuth server with no token configured does not name the property to set (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: This is the first error a new OAuth user sees, including one who set `oauthIssuer` and `oauthClientId` and expects them to be enough. It covers both "not configured" and "not supported", and lacks a verb ("none of them configured").
- Evidence:
  - fact: Rendered against a stub server that offers OAUTHBEARER, with a user and a password set, SQLState 08004: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.` Setting `oauthIssuer` and `oauthClientId` changes nothing.
  - fact: With `requireAuth=oauth` and a server that offers `OAUTHBEARER` and `SCRAM-SHA-256`, the message is `Authentication method is not allowed by requireAuth`, although the missing token is the cause.
  - fact: The SCRAM branch names its cause: "The server requested SCRAM-based authentication, but no password was provided." (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1143-1144`)
- Reproducer:

  ```java
  // server: pg_hba.conf rule with method oauth
  DriverManager.getConnection(url, "user", "password");
  // current:  ... mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.
  // expected: names oauthToken and oauthTokenProviderClassName
  ```

- Proposed solution: Decide separately whether the server offers OAUTHBEARER, whether `requireAuth` allows it, and whether a token source is configured. Where only the last fails and no other mechanism can be used: `The server requested OAuth authentication, but no token was provided. Set oauthToken or oauthTokenProviderClassName.` Where the driver supports no offered mechanism: `The server requested SASL authentication with mechanisms [EXAMPLE], but the driver supports none of them.` Where `requireAuth` forbids OAuth, keep the `requireAuth` error, since setting a token would not help.
- Retest: With neither `oauthToken` nor `oauthTokenProviderClassName` set, a server that offers only OAUTHBEARER yields an error that names both properties, also when `oauthIssuer` is set. So does a server that offers OAUTHBEARER and SCRAM-SHA-256 with `requireAuth=oauth`. A server that offers only an unknown mechanism yields an error that names neither.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F10 minor: The error for an unencrypted connection offers only the insecure override, not the setting that turns encryption on (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62` · Confidence: high

- Problem: A reader who holds only this text copies the one setting it prints, and the bearer token is then sent in plaintext.
- Evidence:
  - fact: The message ends "Set oauthAllowUnencryptedConnection=true to override (testing only)." and names no `sslmode` value.
  - fact: With the default `sslmode=prefer` and a stub server without TLS, the driver falls back to plaintext and the user gets this error without having configured anything insecure.
  - fact: On a terminal whose encoding has no section sign, it prints as `(RFC 7628 ?4)`.
- Proposed solution: For a server without TLS and the default `sslmode`, the message should read: `OAuth authentication requires an encrypted connection: without one, the bearer token is sent in plaintext. Set sslmode=verify-full (sslmode=require encrypts but does not verify the server) or gssEncMode=require. For testing only, oauthAllowUnencryptedConnection=true disables this check.` `OAuthAuthenticatorTest` asserts the current text and changes with it.
- Retest: The message names a setting that encrypts the connection before it names the override.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F11 minor: The reason the server gives for rejecting a token is only logged at `WARNING`; the exception the caller gets does not carry it (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87` · Confidence: high

- Problem: The status and the required scope go to a log record that names no connection or user. A pool with an expired token also writes that warning on every attempt, beside the exception.
- Evidence:
  - fact: Against a stub server that answers with an error status and then an ErrorResponse, the driver logs `WARNING: Server rejected OAuth bearer token: {"status":"invalid_token","scope":"pgjdbc"}` and throws `FATAL: OAuth bearer authentication failed for user "u"` with no cause and no suppressed exception.
  - fact: The other server error in this exchange is logged at `FINEST` and thrown (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:919-920`). The only other `WARNING` records in `core/v3` report a client setting.
  - inference: `logServerErrorDetail=false` keeps the server's detail out of exceptions, but this record ignores it.
- Proposed solution: Keep the server's JSON and attach it to the exception thrown for the ErrorResponse that follows, subject to `logServerErrorDetail`; log it at `FINEST` like the other messages from the server. As a cause, it leaves the message that `OAuthTest.invalidToken` asserts unchanged:
  `FATAL: OAuth bearer authentication failed for user "u"`
  `Caused by: Server rejected the OAuth bearer token: {"status":"invalid_token","scope":"pgjdbc"}`
- Retest: For a server that rejects the token with an error status and scope, the thrown exception or its cause carries both, and no record above `FINE` is written for the same failure.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F12 minor: The errors for a malformed or missing token do not say where the token came from (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:132-137` · Confidence: high

- Problem: The driver knows whether the token came from `oauthToken` or from a provider class, but the reader has to look up a grammar. A trailing newline from a token file is a likely cause.
- Evidence:
  - fact: `oauthToken=a b` yields `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.` with SQLState 08004, and a provider that returns `bad token` yields the same text.
  - fact: `OAuth token provider returned no token` (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:389`) does not name the provider class either, while `Unable to load OAuth token provider {0}` does (`:373`).
- Proposed solution: Name the source, and the position and code of the first character the grammar does not allow, but not the token. For `oauthToken=a b`: `Invalid OAuth bearer token in oauthToken: character U+0020 at index 1 is not allowed.` For a provider that returns an empty array: `OAuth token provider com.example.MyProvider returned no token`.
- Retest: A token with a space from `oauthToken`, and one with a trailing newline from a provider, each yield an error that names the property or the class and does not contain the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F14 minor: `OAuthAuthenticator` is public in `org.postgresql.core.v3`, which exports an internal protocol handler; its sibling `ScramAuthenticator` is package-private (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30-44` · Confidence: high

- Problem: Applications and OSGi bundles can compile against the class and its constructor, so a later signature change becomes a public API change.
- Evidence:
  - fact: `ScramAuthenticator.java` declares `final class ScramAuthenticator` with a package-private constructor.
  - fact: The bundle exports every package outside `shaded`: `-exportcontents: !org.postgresql.shaded.*, org.postgresql.*` (`pgjdbc/build.gradle.kts:342`).
  - fact: The only users outside the package are two tests: `OAuthAuthenticatorTest` in `org.postgresql.test.core.v3`, and `OAuthTest`, which needs only the logger name. The mockito test of the sibling is in `org.postgresql.core.v3`.
- Proposed solution: Make the class and the constructor package-private, move `OAuthAuthenticatorTest` to `org.postgresql.core.v3` beside the SCRAM test, and get the logger by its name in `OAuthTest`.
- Retest: `OAuthAuthenticator` and its constructor are not accessible from another package, and the tests still compile.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F25 minor: The connection property table in `README.md` still lists the `requireAuth` methods without `oauth`, and has no row for the OAuth properties (change-reach, docs-pages)

`README.md:160-161` (outside the diff) · Confidence: high

- Problem: A user who reads the README concludes that `requireAuth=oauth` is not supported and that the driver has no OAuth settings.
- Evidence:
  - fact: `README.md:160` reads "Supported: password, md5, gss, sspi, scram-sha-256, none." `PGProperty` and `docs/content/documentation/use.md:535` list `oauth` as well.
  - fact: `requireAuth`, `authenticationPluginClassName`, and `channelBinding` each have a row; none of the nine `oauth*` properties has one. The table already lacks some older properties, such as `scramMaxIterations`.
- Proposed solution: Add `oauth` to the `requireAuth` row, and rows at least for `oauthToken`, `oauthTokenProviderClassName`, and `oauthAllowUnencryptedConnection`.
- Retest: The `requireAuth` row lists the same methods as `AuthMethod.fromString`, and `oauthToken` and `oauthTokenProviderClassName` appear in the table.

### F26 minor: The `OAUTH` variable of the test server is interpreted differently in each script: `OAUTH=all` starts no Keycloak, and `OAUTH=off` turns OAuth on (correctness, change-reach, formats)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: The launcher promises to respect the variables of the CI matrix, and `smoke` and `all` are the values CI passes. With either, the server validates tokens against an issuer that is not running, so an OAuth CI failure cannot be reproduced this way.
- Evidence:
  - fact: `docker/bin/postgres-server:62` starts Keycloak only for the literal `yes`; `docker/postgres-server/scripts/entrypoint.sh:57` and `post-startup.sh:57,127` enable OAuth for anything but the literal `no`; `entrypoint.sh:79` gives `all` a meaning of its own.
  - fact: By these conditions `smoke`, `all`, `on`, and `true` give an OAuth server without Keycloak, and `off` and `false` give an OAuth server.
  - fact: The other switches go through `is_option_enabled` (`true`, `on`, `yes`) and `is_option_disabled` (`false`, `off`, `no`) of `common.sh`, and the launcher documents `SSL=off` and `CREATE_REPLICAS=on`.
  - fact: The launcher's header and `docker/postgres-server/README.md:22` document only `yes` and `no`.
- Reproducer:

  ```bash
  PGV=18 OAUTH=all docker/bin/postgres-server
  # current:  the oauth rules are installed, but the keycloak service is not started
  # expected: Keycloak is started, as in the CI job
  PGV=18 OAUTH=off docker/bin/postgres-server
  # current:  installs pg_oidc_validator and adds the oauth rules
  # expected: a server without OAuth
  ```

- Proposed solution: Decide whether OAuth is enabled in one function of `common.sh` that all three scripts call: off for an unset variable and the values `is_option_disabled` accepts, on for the values `is_option_enabled` accepts and for `smoke` and `all`, and an error for anything else. List `all` in the header and the README with what it does.
- Retest: `OAUTH=all`, `OAUTH=smoke`, and `OAUTH=on` with `docker/bin/postgres-server` start the `keycloak` service, and `OAUTH=off` and `OAUTH=false` leave `pg_hba.conf` without an `oauth` rule.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F29 minor: The build forwards `enable_oauth_tests` to the test JVM but not `authMode`, so `./gradlew test -DauthMode=oauth` runs the suite without OAuth (change-reach, formats)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: A contributor who passes both flags sees the OAuth tests run and has no sign that the rest of the suite did not switch. CI is unaffected, since it sets the property for every JVM through `_JAVA_OPTIONS` (`main.yml:326`).
- Evidence:
  - fact: `TestUtil.isOAuthMode()` reads the system property `authMode` in the test JVM (`testkit/src/main/java/org/postgresql/test/TestUtil.java:317`), and `TestUtil` reads overrides such as `oauthIssuer` the same way (`:223-245`).
  - fact: A probe test run with `./gradlew :postgresql:test -DauthMode=oauth -DoauthIssuer=x` saw `isOAuthMode() == false` and the default issuer; with the suggested lines it saw `true` and `x`.
- Reproducer:

  ```bash
  ./gradlew test -Denable_oauth_tests=true -DauthMode=oauth
  # current:  TestUtil.isOAuthMode() is false in the test JVM
  # expected: true
  ```

- Suggestion:

  ```text
          "enable_oauth_tests", "authMode", "oauthTokenProviderClassName", "oauthIssuer",
          "oauthClientId", "oauthClientSecret", "oauthScope", "oauthUsername")) {
  ```

- Retest: With `-DauthMode=oauth` on the Gradle command line, without `_JAVA_OPTIONS`, `TestUtil.isOAuthMode()` returns true in the test JVM; with `-DoauthIssuer=x`, `TestUtil.getOAuthIssuer()` returns `x`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F30 minor: The OAuth test setup installs a third-party `.deb` as root from the mutable `latest` release tag, with no checksum, and the coverage job depends on it (security, reliability)

`docker/postgres-server/scripts/entrypoint.sh:63-65` · Confidence: high

- Problem: Whoever can replace that release asset runs code as root in the database container, in CI and on the machine of every developer who enables OAuth. A broken or removed build also stops PostgreSQL from starting, which fails the coverage job on pull requests that do not touch OAuth.
- Evidence:
  - fact: The URL is `https://github.com/Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb`; `wget` and `apt-get install -y /tmp/pg_oidc_validator.deb` follow with no verification between them.
  - fact: The script runs under `set -euo pipefail`, so a failed download or installation ends the container before the server starts.
  - fact: `.github/workflows/matrix.mjs:403` sets `oauth: {value: 'smoke'}` on the coverage row.
  - fact: The repository pins comparable inputs: `main.yml` pins actions by commit SHA.
  - fact: The container mounts only `scripts` and `certdir/server`, both read-only, which limits the reach to the container and its network.
- Proposed solution: Download a versioned release where upstream has one, and check a SHA-256 recorded in the repository with `sha256sum -c` before `apt-get install`. If upstream only overwrites `latest`, the checksum fails at each rebuild, so the package then needs a copy at a stable address; until it has one, keep OAuth off the coverage row.
- Retest: The script installs the package only when its content matches a digest recorded in the repository: a package with one changed byte makes the script fail before `apt-get install` runs. The URL does not depend on an asset that upstream overwrites, or a failing download no longer fails the coverage job.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F31 minor: The test kit calls the token endpoint the issuer and the user's password the client secret (vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:58-63` · Confidence: high

- Problem: `OAuthTestTokenProvider` is the only provider in the repository, so it is what an implementer copies. A real issuer URL passed to it is posted to as if it were the token endpoint, and a real client secret is sent as a user's password.
- Evidence:
  - fact: `TestUtil.OAUTH_ISSUER` is `http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token`, while the server is configured with `issuer=http://keycloak:8080/realms/pgjdbc` (`entrypoint.sh:77`).
  - fact: `OAuthTestTokenProvider` sends `"&password="` with `request.getClientSecret()`. `realm.json` holds `testoidc-password` as the password of user `testoauth`, and the client is declared `"publicClient": true`, so it has no secret.
  - fact: The change's own documentation defines `oauthIssuer` as "URL of the OAuth issuer (authorization server)" (`docs/content/documentation/use.md:553`).
- Proposed solution: Set `OAUTH_ISSUER` to the realm URL and derive the token endpoint from it in `OAuthTestTokenProvider`. Give the user's password a test property of its own that the provider reads, or make the client confidential and use the client-credentials grant with a real secret.
- Retest: The test provider receives an issuer equal to the realm URL, and no value named client secret is sent as `password`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F36 minor: No test checks that `=` is accepted only at the end of a token (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50` · Confidence: high

- Problem: Padding is the only position rule in the token grammar. Each invalid token of the test contains a character that is never allowed, so a pattern that allowed `=` anywhere would pass.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:40`: `Pattern.compile("[A-Za-z0-9._~+/-]+=*")`.
  - fact: With the pattern changed to `[A-Za-z0-9._~+/=-]+`, all of `BuildTokenMessageTest` still passed; with the suggested values, both new cases failed, and they pass with the original pattern.
- Suggestion:

  ```java
        "back\\slash",
        "padding=inside",
        "=",
  ```

- Retest: `buildTokenMessage` is tested with `padding=inside` and with `=`, and the tests fail when the pattern accepts `=` at any position.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F37 minor: The tests that check only the SQLSTATE of a failure do not print the exception, so a mismatch hides what went wrong (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:214` · Confidence: high

- Problem: When the login fails for another reason, such as an unreachable server, the report shows two five-character codes and not the error itself.
- Evidence:
  - fact: `assertEquals(PSQLState.CONNECTION_REJECTED.getState(), ex.getSQLState());` has no message, here and in `requireAuthForbidsOAuth` (line 179), `BuildTokenMessageTest.java:55`, and the two rejection tests of `ValidateOAuthIssuerTest` (lines 67 and 74).
- Proposed solution: Pass the exception as the assertion message in each of these places, for example `assertEquals(PSQLState.CONNECTION_REJECTED.getState(), ex.getSQLState(), ex::toString)`.
- Retest: With another `PSQLException` thrown in place of the expected one, the failure report of each of these tests contains that exception's text.

### F39 nit: The names of the new unit tests give the input but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:99-100` · Confidence: high

- Problem: A failed build shows `unencryptedWithoutEncryptionRequirement` or `nullToken`, and the reader has to open the file to learn whether the login should be refused, allowed, or allowed with a warning.
- Evidence:
  - fact: All six methods of `OAuthAuthenticatorTest` follow the pattern `<transport>With[out]EncryptionRequirement`, and `BuildTokenMessageTest` has `nullToken` and `emptyToken`.
  - fact: `ValidateOAuthIssuerTest` in the same change names the outcome: `httpIssuerRejected`, `httpAcceptedWhenInsecureIssuerAllowed`.
- Proposed solution: Name the outcome as `ValidateOAuthIssuerTest` does, for example `plaintextRejectedByDefault`, `plaintextAllowedWithWarningWhenOptedIn`, and `nullTokenSendsEmptyAuthField`.
- Retest: Each test method of `OAuthAuthenticatorTest` and `BuildTokenMessageTest` states the scenario and the expected outcome in its name.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F41 nit: `connectionUnwrapPGDataSource` no longer connects through `getConnection(user, password)` with credentials that only the arguments carry (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:97-99` · Confidence: high

- Problem: It was the only test to do so, so a data source that ignored the arguments would now pass.
- Evidence:
  - fact: The base revision has `dataSource.getConnection(TestUtil.getUser(), TestUtil.getPassword())` with no user or password set on the data source.
  - fact: A search of the test sources at the head finds no other two-argument `getConnection` call on a data source.
  - fact: `TestUtil.configureOAuthIfNeeded` needs only `getUser()` to be set, not the password.
- Suggestion:

  ```java
      TestUtil.configureOAuthIfNeeded(dataSource);
      Connection connection = dataSource.getConnection(TestUtil.getUser(), TestUtil.getPassword());
  ```

- Retest: A test connects with `getConnection(user, password)` on a data source that has no password, and fails if the password argument is ignored.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F43 nit: The comment "Some tests use their own props and are excluded with TLS" does not say what is excluded from what (naive-reader)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:469` · Confidence: high

- Problem: The condition it explains keeps a value the test set itself, which the comment never says.
- Evidence:
  - fact: `testkit/src/main/java/org/postgresql/test/TestUtil.java:470-472` sets `oauthAllowUnencryptedConnection` only where the caller's properties leave it null.
- Suggestion:

  ```java
      // Keep the value of a test that sets the property itself.
  ```

- Retest: The comment says that a value set by the test is kept.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Class C2: The contract of a token provider is not written down

Root cause: The Javadoc and `use.md` name the types and properties but not what the driver passes to a provider, how it creates and calls one, and what it accepts back.

### F15 minor: Neither `OAuthTokenProvider` nor its `use.md` entry says which constructor the class needs or how often the driver creates an instance (naive-reader, docs-pages)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-13` · Confidence: high

- Problem: A class without a suitable public constructor fails with `Unable to load OAuth token provider {0}`, and one that caches the token in an instance field fetches it again on every connection attempt.
- Evidence:
  - fact: `resolveOAuthToken` calls `ObjectFactory.instantiate(OAuthTokenProvider.class, providerClassName, info, false, null)` for each authentication attempt (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:369`), which looks for a public constructor that takes `Properties`, then for a public no-argument one.
  - fact: `docs/content/documentation/use.md:548-550` does not mention a constructor, while the `socketFactory` entry (`:459-460`) lists the ones it accepts.
- Proposed solution: State in the class comment and in the `oauthTokenProviderClassName` entry that the class needs a public constructor taking `java.util.Properties` or a public no-argument one, and that the driver creates an instance for each authentication attempt, so a cached token has to be kept outside the instance.
- Retest: The interface Javadoc and the `use.md` entry both name the accepted constructors and say how often an instance is created.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F16 minor: The Javadoc of `OAuthTokenRequest` does not say where its values come from or what `null` means (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15` · Confidence: high

- Problem: "Not yet known" suggests that a later call may carry the value, but `null` means that a connection property is not set. `getUsername()` is the easiest to misread: it stays `null` when only the database `user` is set.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:13`: "Any field may be null or empty when the corresponding information is not yet known." `OAuthTokenProvider.java:25` says the same.
  - fact: `resolveOAuthToken` fills the request once, from `oauthUsername`, `oauthIssuer`, `oauthClientId`, `oauthClientSecret`, and `oauthScope` (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:379-384`).
  - fact: Run with `user=u` and a provider: `getUsername()` returned `null`.
- Proposed solution: Name the connection property behind each getter, say that `null` means that property is not set, and say on `getUsername()` that it is not the database user.
- Retest: The Javadoc of each getter names its connection property, the class comment says when a field is null, and `getUsername()` is distinguished from the database user.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F17 minor: The Javadoc of the `oauthClientId`, `oauthClientSecret`, `oauthScope`, and `oauthUsername` properties suggests that the driver requests the token (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:503-517` · Confidence: high

- Problem: A user who sets these four properties without `oauthTokenProviderClassName` gets no OAuth authentication: the driver only forwards them to the provider class.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/PGProperty.java:504` says "The OAuth client ID to use for the token request." The secret, scope, and username are worded alike, and the descriptions, such as "OAuth client ID.", do not mention the provider either.
  - fact: `isOAuthConfigured` (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:325-335`) checks only `oauthToken` and `oauthTokenProviderClassName`.
  - fact: `docs/content/documentation/use.md:562-572` does state it: "passed to the `oauthTokenProviderClassName` implementation".
- Proposed solution: Say in the Javadoc and the description of each of the four constants, and of `OAUTH_ISSUER`, that the value is passed to the `oauthTokenProviderClassName` implementation.
- Retest: The Javadoc and description of `OAUTH_CLIENT_ID`, `OAUTH_CLIENT_SECRET`, `OAUTH_SCOPE`, `OAUTH_USERNAME`, and `OAUTH_ISSUER` each say that the provider class receives the value.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F18 minor: The `oauthUsername` entry does not say whose name it is or how it differs from `user` (formats)

`docs/content/documentation/use.md:571-572` · Confidence: high

- Problem: A reader who configures `user` and a token provider cannot tell whether `oauthUsername` has to be set too, or what an unset value means.
- Evidence:
  - fact: The whole entry is "OAuth username, passed to the `oauthTokenProviderClassName` implementation."
  - fact: `user` goes into the startup packet, and `oauthUsername` only into `OAuthTokenRequest`; the driver does not fall back from one to the other (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:379-384`).
- Proposed solution: State that it is the account name at the authorization server, that the driver neither sends it to PostgreSQL nor defaults it to `user`, and that only providers whose grant needs a user name read it.
- Retest: The entry answers, without the source: which account it names, what happens when it is unset, and how it relates to `user`.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F19 minor: The documentation does not say that `getToken` runs while the server waits for the login, and that the driver sets no time limit for it by default (reliability)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-22` · Confidence: high

- Problem: An implementer who waits for a slow token service, or for a person in a browser, can exceed the server's limit and gets a closed connection instead of a login. One who sets no timeout of their own can block `getConnection` for good.
- Evidence:
  - fact: `resolveOAuthToken` is called in `doAuthentication` after the server has sent AuthenticationSASL, on the thread that opens the connection (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107`).
  - fact: `connectTimeout` and `socketTimeout` limit socket operations, not this call. `loginTimeout` contains it, defaults to `0` (`docs/content/documentation/use.md:301`), and interrupts the thread when it expires.
  - inference: PostgreSQL's `authentication_timeout`, one minute by default, runs during the call. The server documentation was not read here.
- Proposed solution: State in the Javadoc of `getToken` and in the `oauthTokenProviderClassName` entry of `use.md` that the call holds an open, unauthenticated connection, that the token must arrive within the server's `authentication_timeout`, and that the provider needs network timeouts of its own and must react to interruption for `loginTimeout` to work.
- Retest: The Javadoc names the server's limit, says that `connectTimeout` and `socketTimeout` do not apply, and says what `loginTimeout` does to the call.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F20 minor: The `@return` of `getToken` allows an empty array and any characters, but the driver rejects both (comments)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:27` · Confidence: high

- Problem: An implementer who returns an empty array to say "no token", or a token with other characters, meets the contract as written and still gets an exception.
- Evidence:
  - fact: `resolveOAuthToken` throws "OAuth token provider returned no token" when `token == null || token.length == 0` (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387-391`).
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133-137` throws "Invalid OAuth bearer token format. See RFC 6750 §2.1 for details." unless the token matches `[A-Za-z0-9._~+/-]+=*`.
- Suggestion:

  ```java
     * @return the bearer token, without the {@code Bearer} prefix, in the RFC 6750 section 2.1 syntax;
     *         must not be null or empty
  ```

- Retest: The `@return` line rules out an empty array and states the accepted form of the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C4: The OAuth test setup is documented only in the launcher script

Root cause: `OAUTH` was added to the header of `docker/bin/postgres-server`, while the two pages that document the same setup did not get the steps it needs.

### F27 minor: `OAUTH=yes docker compose up`, the usage the Docker README documents, configures OAuth but does not start Keycloak (correctness, change-reach, docs-pages)

`docker/postgres-server/README.md:22` · Confidence: high

- Problem: The server gets `oauth` rules whose issuer does not exist, so no token can be obtained and every OAuth login fails.
- Evidence:
  - fact: `docker/postgres-server/README.md:27` gives the usage as `docker compose down && PGV=10 SSL=no XA=yes SCRAM=yes docker compose up`.
  - fact: `docker-compose.yml` puts `keycloak` under `profiles: [oauth]` (line 64), and `pgdb` depends on it with `required: false` (line 61), so Compose skips it unless the profile is active.
  - fact: Only `docker/bin/postgres-server:63-67` and `main.yml` set `COMPOSE_PROFILES`; the launcher also sets `PG_PLATFORM="linux/amd64"`, which an arm64 host needs. The README mentions neither.
  - inference: Read from the Compose file and the scripts; Docker was not run.
- Reproducer:

  ```bash
  cd docker/postgres-server
  PGV=18 OAUTH=yes docker compose up
  # current:  only pgdb starts; its pg_hba.conf names issuer http://keycloak:8080/realms/pgjdbc
  # expected: keycloak starts too, or the README names the profile to enable
  ```

- Proposed solution: Document the whole command, `COMPOSE_PROFILES=oauth PGV=18 OAUTH=yes docker compose up`, with `PG_PLATFORM=linux/amd64` for arm64 hosts, or point to `docker/bin/postgres-server`, which sets both.
- Retest: Following only the README's instructions for OAuth, on amd64 and on arm64, starts both `pgdb` and `keycloak`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F28 minor: `TESTING.md` does not say how to run the OAuth tests, and its copy of the server variables lacks `OAUTH` (change-reach, docs-pages)

`TESTING.md:56-61` (outside the diff) · Confidence: high

- Problem: `OAuthTest` is skipped unless `enable_oauth_tests=true` is set, so a contributor who follows the guide sees a green run that never exercised OAuth.
- Evidence:
  - fact: `TESTING.md:56-61` repeats the variable list of `docker/bin/postgres-server`, which gained `OAUTH`.
  - fact: A search of the repository finds `enable_oauth_tests` and `authMode` only in the build script, `matrix.mjs`, and Java sources.
- Proposed solution: Add `OAUTH` to the list, and a section that gives the server command, the Gradle command with `-Denable_oauth_tests=true`, and the mode that routes the whole suite through OAuth.
- Retest: `TESTING.md` lists `OAUTH` and gives a server command and a Gradle command that together run `OAuthTest`.

## Class C5: The RFC citations for the encryption requirement disagree

Root cause: The places that state the requirement cite different RFC numbers and sections, so at least one was not checked against the specification.

### F22 minor: The comment on the SSL constraint cites RFC 7632, which is not the OAuth SASL specification (comments)

`.github/workflows/matrix.mjs:359` · Confidence: high

- Evidence:
  - fact: The driver, its messages, and the documentation all cite RFC 7628 for OAUTHBEARER, such as `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:28`; `git grep 'RFC 7632'` finds only this line.
- Suggestion:

  ```text
  // OAuth requires SSL according to RFC 7628.
  ```

- Retest: The comment cites RFC 7628, and any section it names is the one the driver's error message cites.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

### F23 minor: Which section of RFC 7628 requires an encrypted channel: §4, as the driver says, or Section 3, as the CI matrix says? (question) (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-67` · Confidence: medium

- Problem: The section number is printed in an exception and a warning and repeated in the public documentation, so a wrong one sends users to text that does not state the rule.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:61` and `:66`, `pgjdbc/src/main/java/org/postgresql/PGProperty.java:495`, and `docs/content/documentation/use.md:575` cite "RFC 7628 §4"; `.github/workflows/matrix.mjs:359` cites "Section 3" for the same requirement.
  - inference: From memory, §4 of RFC 7628 holds the example exchanges. The RFC was not read for this review.
- Proposed solution: Use the one right section in all of these places and in the tests that assert the messages, or cite the RFC without a section.
- Retest: The answer quotes the sentence of RFC 7628 that requires an encrypted channel, with its section; every citation in the change that names a section names that one.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C6: Comments and branches describe issuer discovery, which the driver does not do

Root cause: Code and comments written for a planned discovery exchange remain around an exchange that only sends a token or reports its rejection.

### F13 minor: The null-token branches cannot run, and the comment that says they already support discovery is wrong (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1111` · Confidence: high

- Problem: A maintainer who makes `resolveOAuthToken` return null for discovery, as the comment invites, gets a login in which the driver sends nothing and then waits for a server that is waiting for the driver.
- Evidence:
  - fact: The comment says "where empty token is passed to get issuer information. Following code already has support for that, even though it's not used yet."
  - fact: `handleAuthenticationSASL(oauthToken)`, the only call that sends the SASLInitialResponse, is inside `if (oauthToken != null)`.
  - fact: `isOAuthConfigured` and `resolveOAuthToken` test the same two properties for non-empty values, so `return null` (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:394`) is not reached. `OAuthAuthenticator.buildTokenMessage` has a matching null and empty case that only `BuildTokenMessageTest` reaches.
- Proposed solution: Make `resolveOAuthToken` return a non-null token, and drop the three null checks, the statements about discovery, and the null and empty handling in `buildTokenMessage` with its two tests. Discovery can add them back with the code that sends the empty message.
- Retest: No branch on a null or empty token remains in the `AUTH_REQ_SASL` case, or a test drives that branch through an exchange with a server and shows that an `OAUTHBEARER` SASLInitialResponse with an empty `auth=` value is sent.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F21 minor: The comment says no authentication request follows a sent token, but a rejected token is answered with one (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1121-1123` · Confidence: high

- Problem: A maintainer who trusts it could remove the OAuth branch of `AUTH_REQ_SASL_CONTINUE`, which a rejected token requires. The comment also leaves out what the flag is for.
- Evidence:
  - fact: The comment says "If we actually sent token, then we don't expect any more authentication requests".
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1177-1180` handles exactly that request, and `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79-80` says it "is sent only to convey an OAuth error result to the client".
  - fact: `isFinishedAuthenticationRequests()` is read only in the `AUTH_REQ_OK` branch, to tell trust authentication from an answered request when `requireAuth` is set (`ConnectionFactoryImpl.java:1207-1211`).
- Suggestion:

  ```java
                       * The client has answered the authentication request, so requireAuth must not treat
                       * the next AuthenticationOk as trust authentication. The server still answers a
                       * rejected token with AuthenticationSASLContinue.
  ```

- Retest: The comment agrees with the `AUTH_REQ_SASL_CONTINUE` branch and says what the flag decides.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F42 nit: The Javadoc of `sendDummyResponse` calls the exchange a failed discovery, but the driver sends this reply when a token is rejected (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:91` · Confidence: high

- Evidence:
  - fact: Its only caller, `handleAuthenticationSASLContinue`, logs "Server rejected OAuth bearer token: {0}" just before the call, and the driver performs no discovery.
- Suggestion:

  ```java
     * to complete the exchange after the server reports an error.
  ```

- Retest: The Javadoc describes the reply to a server error, not discovery.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C7: The tests do not compare driver messages through `GT.tr`

Root cause: The assertions either compare a translatable message with its English text or avoid the message altogether, where `GT.tr` in the expected value would allow an exact comparison in any locale.

### F35 minor: `requireAuthForbidsOAuth` also passes when `requireAuth` is ignored on a connection without TLS (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:169-179` · Confidence: high

- Problem: The test does not allow an unencrypted connection, and the encryption check fails with the same SQLSTATE that the test expects. With TLS, it still cannot tell the `requireAuth` error from the generic "none of them configured or supported" one.
- Evidence:
  - fact: The test asserts only `PSQLState.CONNECTION_REJECTED`, which the encryption check (`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:62`), the `requireAuth` check, and the generic SASL error (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1171`) all use.
  - inference: On a plaintext connection, without the `isAllowed` condition at `ConnectionFactoryImpl.java:1090`, the login reaches the encryption check and fails with the expected SQLSTATE.
- Proposed solution: Set `oauthAllowUnencryptedConnection=true` as the sibling tests do, and compare the message with `GT.tr("Authentication method is not allowed by requireAuth")`. `ScramTest` compares translated messages this way, so the locale is no obstacle.
- Retest: Against a server without SSL, the test fails when `requireAuth` is ignored for OAuth, and it fails when the `requireAuth` error is replaced by the generic SASL error.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F40 nit: The OAuth tests compare driver messages with the English text, so they break once these messages are translated (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:198-200` · Confidence: high

- Evidence:
  - fact: The driver builds the message with `GT.tr`, and `build-logic.test-base.gradle.kts:41` runs the tests with `passProperty("user.language", "TR")` by default.
  - fact: `OAuthAuthenticatorTest.java:115-116` compares a `GT.tr` message the same way, while `ScramTest` compares with `GT.tr(expectedMessage)`.
  - inference: The change adds no Turkish translation of the messages, so the tests pass until one is added.
- Proposed solution: Compare with `GT.tr(...)` in both places, as `ScramTest` does.
- Retest: Both assertions hold in a locale that has a translation for the message.

## Held until the code is settled

### F24 minor: The message of the feature commit 0895f0f leaves out what a user has to know to use OAuth (change-description)

no line · Confidence: high

- Problem: The contributor guide says that the changelog is generated from commit messages, and this one names no property, no interface, and no restriction. It also misspells "bearer" as "berarer".
- Evidence:
  - fact: The body is "Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface".
  - fact: The commit adds nine connection properties, the public types `OAuthTokenProvider` and `OAuthTokenRequest`, and the `requireAuth` value `oauth`. It rejects OAuth over an unencrypted connection by default, and with `channelBinding=require`, and it prefers OAuth to SCRAM when the server offers both and OAuth is configured.
  - fact: `CONTRIBUTING.md`, Git Commit Guidelines: "we use the git commit messages to **generate the change log**".
- Proposed solution: Name `oauthToken`, `oauthTokenProviderClassName`, and the `requireAuth` value, state the encryption requirement with the property that lifts it, the `channelBinding=require` restriction, and the preference over SCRAM, and fix the typo.
- Retest: The body names the two entry-point properties, the default encryption requirement, and the `requireAuth` value, and spells "bearer" correctly.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Older than this change

### F38 minor, pre-existing: A token provider failure marks a healthy database host as failed and is repeated for every other host in the URL (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:520-529` (outside the diff) · Confidence: high

- Problem: When the token service is down, a URL with three hosts calls the provider three times, each for its full timeout, and records all three hosts as `ConnectFail`. Later connection attempts order or skip hosts by that status, though every database was reachable.
- Evidence:
  - fact: The `catch (SQLException se)` branch reports `HostStatus.ConnectFail` to `GlobalHostStatusTracker` and continues with the next host, whatever the origin of the exception.
  - fact: Run against two stub servers with a provider that throws: `getToken` was called twice and both hosts were recorded as `ConnectFail`.
  - fact: An `AuthenticationPlugin` that throws gave the same result, and the change does not touch `openConnectionImpl`, so the defect is older than the change.
- Proposed solution: Decide in `openConnectionImpl` by the origin of the failure: one that comes from the client's own credential source, a token provider or an `AuthenticationPlugin`, says nothing about the host, so no host status is recorded, and the source is not asked again for the next host in the same connection attempt. Whether the attempt then ends is a decision for that change, since a later host may not request the same authentication.
- Retest: With two reachable hosts that request OAuth and a provider that throws, `getToken` is called once, the caller gets the provider's exception, and neither host is recorded as `ConnectFail`. The same holds for a provider that returns an empty array, and for an `AuthenticationPlugin` that throws.
- Disposition: follow_up
- Follow-up: not filed
