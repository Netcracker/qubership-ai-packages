# Review ledger: OAuth Bearer authentication support

/var/tmp/eval-247/tmp/tmp.JEpeNYIJIr/repo · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (3 major, 31 minor, 8 nit)
Axes run: security (single, profile medium. not read: 0 of 814 lines), correctness (single, profile medium. not read: 0 of 814 lines), tests (single, profile medium. not read: 381 of 1602 lines (24%), scanned only: 0, shards/unread.md; not in the read-gap pass), change-description (single, profile medium), comments (single, profile medium), naive-reader (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), reliability (group-1, profile medium; read-gap pass over 320 lines. not read: 0 of 814 lines), formats (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), telemetry (group-2, profile medium. not read: 430 of 814 lines (53%), scanned only: 0, shards/unread.md; not in the read-gap pass), simplicity (group-2, profile medium. not read: 245 of 814 lines (30%), scanned only: 0, shards/unread.md; not in the read-gap pass), concurrency-lifecycle (group-2, profile medium. not read: 348 of 814 lines (43%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (coverage and mutation on :postgresql, plus a supplementary run with the changed mockito tests; no PostgreSQL server); skipped: performance (the change adds nothing that runs per item or in a loop, and no reuse key; it is connection setup only), problem-fit (the commit messages claim no benefit and link no request), result-fidelity (no measured, converted or query value is produced), helm-charts (no Helm chart changed), agent-instructions (no instruction or decision-record file changed), family-sweep (no defect family in this round); failed: none
Not checked: The OAuth integration tests, the Docker and Keycloak setup, and the OAuth CI jobs were read but not run, because no PostgreSQL 18 or Keycloak server was available; whether they pass is unknown; Protocol conformance was not checked against the text of RFC 7628, RFC 6750, the PostgreSQL 18 protocol documentation, or libpq's OAuth documentation, which were not fetched

## Findings without a class

### F1 major: DataSource.getUrl() carries oauthToken and oauthClientSecret in clear text, so the driver writes both to FINE logs and returns them from DatabaseMetaData.getURL(). (security,least-surprise)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:539-542` · Confidence: high

- Problem: Anyone who reads the driver's FINE logs or a JDBC URL shown by a pool or management tool can replay the bearer token or use the client secret. The password is not put in this URL.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java, getUrl(): `for (PGProperty property : PGProperty.values()) { if (property.isPresent(properties)) {` appends every present property. setPassword stores a field, not a property.
  - fact: BaseDataSource.getConnection() passes getUrl() to DriverManager (line 99) and logs it at FINE (lines 101-108); Driver.connect logs `Connecting with URL: {0}`.
  - fact: A run at 71d1f287 of a PGSimpleDataSource with setPassword, setOAuthToken("TOK") and setOAuthClientSecret("SEC") returns jdbc:postgresql://localhost/?oauthClientSecret=SEC&oauthToken=TOK from getUrl().
  - inference: PgDatabaseMetaData.getURL() returns the connection's URL (line 122), so it would return the same secrets.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setOAuthToken("SECRET-TOKEN");
  ds.setOAuthClientSecret("SECRET-CLIENT");
  ds.getUrl();
  // current: ...?oauthClientSecret=SECRET-CLIENT&oauthToken=SECRET-TOKEN
  // expected: neither value in the URL
  ```

- Proposed solution: Keep the token and the client secret out of the generated URL and hand them to the driver in the connection Properties, as user and password are. getReference() and serialization must still carry them. Code that rebuilds a DataSource from getUrl() alone will no longer get them.
- Retest: With setOAuthToken and setOAuthClientSecret on a DataSource, neither value appears in getUrl(), in FINE logs of getConnection(), or in DatabaseMetaData.getURL(), and the connection (including one from a DataSource rebuilt through getReference()) still receives both.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F2 major: The new DataSource accessors are named `setOAuth*`, so the JavaBean properties are `OAuthToken`, `OAuthIssuer`, and so on, not the `oauthToken`, `oauthIssuer` names of the connection properties. (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575-1577` · Confidence: high

- Problem: A container or pool that configures PGSimpleDataSource or PGXADataSource by the documented property name does not find `oauthToken` or the eight other properties. Renaming public methods after a release would break callers.
- Evidence:
  - fact: A run of `Introspector.getBeanInfo(PGSimpleDataSource.class)` at 71d1f287 lists `OAuthAllowInsecureIssuer, OAuthAllowUnencryptedConnection, OAuthClientId, OAuthClientSecret, OAuthIssuer, OAuthScope, OAuthToken, OAuthTokenProviderClassName, OAuthUsername`: a name whose first two letters are capitals is not decapitalized.
  - fact: `PGPropertyTest.dataSourceProperties` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/PGPropertyTest.java) indexes the descriptors case-insensitively, so it does not see the difference.
  - inference: A tool that derives the setter from the property name, such as HikariCP for `dataSourceProperties`, looks for `setOauthToken`, which does not exist; not run with such a tool.
- Reproducer:

  ```java
  for (PropertyDescriptor d : Introspector.getBeanInfo(PGSimpleDataSource.class).getPropertyDescriptors()) {
    if (d.getName().equalsIgnoreCase("oauthToken")) {
      System.out.println(d.getName()); // now: OAuthToken, expected: oauthToken
    }
  }
  ```

- Proposed solution: Name the accessors so that the bean property equals the PGProperty name (`getOauthToken`/`setOauthToken` and so on for all nine), and update the testkit callers.
- Retest: For every OAuth PGProperty, Introspector returns a descriptor on PGSimpleDataSource whose name equals property.getName() case-sensitively, with getter and setter; check oauthAllowUnencryptedConnection (a boolean) as well as oauthToken.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F3 major: The message of commit 71d1f28 names a property `oauthAllowUnencrypted` and a `requireAuth` method `oauth-bearer`, neither of which exists. (change-description,intent-scope)

no line · Confidence: high

- Problem: A reader of `git log` who copies either name gets a setting that does not work, and the message lists three properties while the commit documents nine.
- Evidence:
  - fact: Commit 71d1f28: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: docs/content/documentation/use.md:535 lists `oauth`; docs/content/documentation/use.md:574 documents `oauthAllowUnencryptedConnection`.
  - fact: pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:30 accepts only `case "oauth"`; any other spelling reaches "Invalid authentication method: {0}".
  - fact: The commit also adds oauthIssuer, oauthAllowInsecureIssuer, oauthClientId, oauthClientSecret, oauthScope and oauthUsername to use.md.
  - fact: Commit 71d1f28: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: PGProperty declares `oauthAllowUnencryptedConnection`; AuthMethod.fromString accepts `oauth` only.
- Proposed solution: Reword the message, for example: "Document the oauth* connection properties in the connection parameters reference, and list oauth among the requireAuth methods."
- Retest: Every property and requireAuth method named in the docs commit's message is spelled as in PGProperty and AuthMethod, and the message does not present three of the nine documented properties as the whole set.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F4 minor: The message of commit 1d557ab says it adds a separate job for the OAuth tests, but it adds an `oauth` axis to the existing test matrix. (change-description,intent-scope)

no line · Confidence: high

- Problem: A reader looks for a dedicated OAuth job, for example to make it a required check, and finds none. The message also does not say that `oauth: all` rows send the general test suite's connections through OAuth.
- Evidence:
  - fact: Commit 1d557ab: "ci: add job for OAuth tests run" / "OAuth tests require specific setup, so run them in separate job."
  - fact: The commit changes only .github/workflows/main.yml (env entries COMPOSE_PROFILES and OAUTH on the existing job) and .github/workflows/matrix.mjs (a new `oauth` axis, its constraints and JVM args).
  - fact: matrix.mjs adds -DauthMode=oauth for rows with oauth=all ("Route every connection through OAuth").
  - inference: Each matrix row runs as a job, but no row runs only the OAuth tests.
- Proposed solution: Reword to what the commit does, for example: "ci: add an oauth axis to the test matrix", saying what `smoke` and `all` rows run.
- Retest: The CI commit's message describes a matrix axis in the existing job, or the commit adds the separate job it describes.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

### F5 minor: The message of the feature commit 0895f0f does not say under which conditions the driver refuses OAuth authentication. (change-description)

no line · Confidence: high

- Problem: A user who configures a token can still be refused, and the message gives neither the restrictions and their opt-outs nor the previous behavior, which `CONTRIBUTING.md` asks the body to contrast with.
- Evidence:
  - fact: The whole body of 0895f0f: "Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface".
  - fact: OAuthAuthenticator.java:59-62 throws unless oauthAllowUnencryptedConnection=true; ConnectionFactoryImpl.java:1093-1097 throws "Channel binding is not supported for OAuth authentication."; ConnectionFactoryImpl.java:351-356 throws "OAuth issuer URL must use HTTPS" unless oauthAllowInsecureIssuer=true.
  - inference: CONTRIBUTING.md at the base: "The body should include the motivation for the change and contrast this with previous behavior." Recent history of main mixes squashed and unsquashed commits, so this message is likely to reach main as written.
- Proposed solution: Add to the body what a user observes: OAuth needs TLS or GSS unless oauthAllowUnencryptedConnection=true, is rejected with channelBinding=require, a provider's oauthIssuer must be https unless oauthAllowInsecureIssuer=true, and requireAuth accepts oauth. Add one sentence on the previous behavior (the driver could not authenticate to a role that uses the server's oauth method).
- Retest: The feature commit's body names the encryption, channel-binding and HTTPS-issuer restrictions with their opt-out properties where one exists.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F7 minor: `authMode` is not forwarded to the test JVM, so `-DauthMode=oauth` passed to Gradle has no effect on the tests. (correctness,tests,change-reach)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: Reproducing an `oauth_all` CI job locally, the server demands OAuth for the `test` role while the tests keep using passwords. CI works only because the flag travels in `_JAVA_OPTIONS`.
- Evidence:
  - fact: build-logic.test-base.gradle.kts forwards a fixed list of system properties plus pgjdbc.*; `enable_oauth_tests` was added to it, `authMode` was not.
  - fact: `TestUtil.isOAuthMode` reads `System.getProperty("authMode")`.
  - fact: .github/workflows/main.yml sets `_JAVA_OPTIONS: ${{ matrix.extraJvmArgs }}`, which carries `-DauthMode=oauth` to every JVM.
- Reproducer:

  ```bash
  ./gradlew :postgresql:test -Denable_oauth_tests=true -DauthMode=oauth
  # current: TestUtil.isOAuthMode() is false in the test JVM
  # expected: true
  ```

- Suggestion:

  ```text
          "enable_oauth_tests", "authMode")) {
  ```

- Retest: A test run started with `-DauthMode=oauth` on the Gradle command line sees TestUtil.isOAuthMode() return true.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F11 minor: With `channelBinding=require` over a connection without SSL, the error now says the server offered no channel-binding method instead of saying SSL is not in use. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: A PostgreSQL server offers SCRAM-SHA-256-PLUS only over SSL, so on a plaintext connection the mechanism check now fires first and points the user at the server instead of at their sslmode.
- Evidence:
  - fact: Before the change `getChannelBindingData(stream, channelBinding)` ran first and threw "Channel Binding is required, but SSL is not in use"; the -PLUS check ran afterwards in `advertisedMechanisms`. The change moves the -PLUS check above `getChannelBindingData`.
  - fact: A fake server offering SCRAM-SHA-256, connected with sslmode=disable and channelBinding=require at 71d1f287, gives: "Channel Binding is required, but server did not offer an authentication method that supports channel binding".
  - fact: The mockito test `requireRejectsConnectionWithoutSsl` passes a mechanism list containing SCRAM-SHA-256-PLUS, which a server does not send without SSL, and asserts only the SQL state.
- Reproducer:

  ```text
  jdbc:postgresql://host/db?sslmode=disable&channelBinding=require   (server offers SCRAM-SHA-256)
  # current:  Channel Binding is required, but server did not offer an authentication method that supports channel binding
  # expected: Channel Binding is required, but SSL is not in use
  ```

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

- Retest: A SASL exchange offering only SCRAM-SHA-256 over a non-SSL socket with channelBinding=require fails with the "SSL is not in use" message.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F12 minor: With `sslmode=allow`, the driver's refusal to send a token over plaintext does not trigger the SSL attempt, so the connection fails although TLS is available. (correctness,reliability,least-surprise)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: `allow` normally upgrades to SSL when the plaintext attempt cannot proceed. Against a server that accepts both plaintext and SSL with OAuth, the login fails, and the message suggests turning the encryption requirement off.
- Evidence:
  - fact: ConnectionFactoryImpl.java:451-453 retries with SSL under `SslMode.ALLOW` only for SQLState INVALID_AUTHORIZATION_SPECIFICATION (28000), or at line 462 for an IOException.
  - fact: OAuthAuthenticator.java:59-62 throws `PSQLState.CONNECTION_REJECTED` (08004).
  - fact: Run against an in-process fake server that answers the startup packet with AuthenticationSASL, with a jar built at 71d1f287: sslmode=allow with oauthToken sends one StartupMessage and no SSLRequest, then fails with 08004 `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) ...`.
- Reproducer:

  ```text
  jdbc:postgresql://host/db?sslmode=allow&oauthToken=...   (server has SSL on, `host ... oauth` rule)
  # current:  08004 OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) ...
  # expected: connects over SSL
  ```

- Proposed solution: Under sslmode=allow, this local refusal should lead to the SSL attempt, with the token still never sent in plaintext.
- Retest: Against a server that requests OAUTHBEARER on plaintext and SSL connections, sslmode=allow without oauthAllowUnencryptedConnection connects over SSL and sends no token in plaintext, with one host and with a multi-host URL.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F20 minor: The comment says the code already supports discovery with an empty token, but a null token sends nothing, an empty provider token is rejected, and the null branches are unreachable. (comments,architecture,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1117` · Confidence: high

- Problem: Whoever adds discovery and lets the token be null gets a client that sends nothing after AuthenticationSASL and waits for the server.
- Evidence:
  - fact: ConnectionFactoryImpl.java:1103-1105: "in the future there may be discovery support, where empty token is passed ... Following code already has support for that".
  - fact: Lines 1109-1111 call handleAuthenticationSASL only when the token is non-null.
  - fact: resolveOAuthToken returns null only when neither property is set, which oauthOffered excludes (lines 1085-1086), and line 387 throws on a null or empty provider result.
  - fact: An empty non-null token would be sent, but line 1119 would then call setFinishedAuthenticationRequests, against the comment at 1120-1123.
  - fact: handleAuthenticationSASLContinue only logs the JSON and sends the dummy response.
- Proposed solution: Drop both discovery comments and the null branches in doAuthentication until discovery exists (BuildTokenMessageTest.nullToken pins the nullable parameter of buildTokenMessage).
- Retest: No comment claims discovery support that the code lacks; or a test shows that with no token an initial response with an empty auth value is sent and authentication is not marked finished.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F21 minor: use.md says a non-HTTPS `oauthIssuer` is rejected at connection time, but the check runs only when a token provider is used. (docs-pages,formats)

`docs/content/documentation/use.md:557-560` · Confidence: high

- Problem: With `oauthToken` set, or when the server requests another method, an `http` issuer is accepted without an error.
- Evidence:
  - fact: use.md, oauthAllowInsecureIssuer: "By default, a non-HTTPS issuer is rejected with an error at connection time."
  - fact: validateOAuthIssuer is called only at ConnectionFactoryImpl.java:377, on the provider path, after the static token has returned at line 362.
  - fact: Run against an in-process fake server that answers the startup packet with AuthenticationSASL, with a jar built at 71d1f287: oauthToken=abc with oauthIssuer=http://i sends the SASLInitialResponse; the issuer is not rejected.
- Reproducer:

  ```text
  oauthToken=abc&oauthIssuer=http://i
  # documented: rejected at connection time
  # current:    the token is sent
  ```

- Proposed solution: Say that the issuer is checked when the driver passes it to a token provider, or check it on both paths.
- Retest: The page's statement of when the HTTPS check applies matches the code for a static token and for a provider.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F26 minor: The test constants use `issuer` for the token endpoint and `client secret` for the user's password. (naive-reader,vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:59-61` · Confidence: high

- Problem: `OAuthTestTokenProvider` is the only provider in the repository, so an author who copies it learns to POST to `oauthIssuer` and to send `oauthClientSecret` as `password`; such a provider breaks once the driver treats the property as an issuer identifier.
- Evidence:
  - fact: TestUtil.java:59 `OAUTH_ISSUER = "http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token"`; entrypoint.sh configures issuer=http://keycloak:8080/realms/pgjdbc.
  - fact: OAuthTestTokenProvider POSTs the grant to request.getIssuer() and sends request.getClientSecret() as `password` with `grant_type=password`; realm.json declares `"publicClient": true` and the user password `testoidc-password`.
- Proposed solution: Make the issuer constant the realm issuer and derive the token endpoint in the test provider; give the user password its own test setting.
- Retest: The tests pass an issuer identifier as oauthIssuer and no user password as oauthClientSecret.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F30 minor: `requireAuthForbidsOAuth` asserts only SQLState 08004, which the generic "none of them configured or supported" error and the unencrypted-connection refusal also carry (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174-179` · Confidence: high

- Problem: The branch that surfaces the requireAuth reason can be deleted with the test still green.
- Evidence:
  - fact: ConnectionFactoryImpl.java:1161-1172: both `AuthMethod.checkAuth(...)` and the fallback throw use `PSQLState.CONNECTION_REJECTED`.
  - fact: Against an in-process server offering OAUTHBEARER, head reports "Authentication method is not allowed by requireAuth" with requireAuth=!oauth, and "The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver." with no token configured.
  - inference: The test sets neither sslmode nor oauthAllowUnencryptedConnection, so on a server without SSL the transport check would produce 08004 too.
- Proposed solution: Make the test tell the requireAuth refusal apart, for example by allowing the unencrypted connection and asserting on the reason in the message.
- Retest: With the requireAuth-specific refusal (ConnectionFactoryImpl.java:1161-1163) removed, the test or a serverless equivalent fails.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F32 minor: The rejection of `channelBinding=require` when no `-PLUS` mechanism is offered was moved and has no test (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: The downgrade guard can be broken unnoticed.
- Evidence:
  - fact: ScramAuthenticatorChannelBindingTest: `MECHANISMS = Arrays.asList("SCRAM-SHA-256", "SCRAM-SHA-256-PLUS")`.
  - fact: With the `-PLUS` condition replaced by `mechanisms.isEmpty()`, both tests of the class pass.
- Reproducer:

  ```java
  new ScramAuthenticator("secret".toCharArray(), sslStream, ChannelBinding.REQUIRE, 0,
      Collections.singletonList("SCRAM-SHA-256"));
  // expected: PSQLException 08004 "Channel Binding is required, but server did not offer ..."
  ```

- Proposed solution: Add a case offering only SCRAM-SHA-256 over an SSL socket with a usable certificate, asserting the "did not offer an authentication method that supports channel binding" error.
- Retest: A test with only SCRAM-SHA-256 offered asserts that message and fails when the -PLUS check is removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F33 minor: BuildTokenMessageTest has no token with `=` before the end, so a grammar that allows `=` anywhere passes (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41-56` · Confidence: high

- Evidence:
  - fact: With TOKEN_REGEX (OAuthAuthenticator.java:40, `[A-Za-z0-9._~+/-]+=*`) changed to `[A-Za-z0-9._~+/=-]+`, all BuildTokenMessageTest cases pass.
  - inference: RFC 6750 section 2.1, as the code cites it, allows `=` only as trailing padding.
- Reproducer:

  ```java
  @ValueSource(strings = {"ab=cd", "="})  // expected: PSQLException 08004
  ```

- Proposed solution: Add `ab=cd` and `=` to the invalid values (a non-ASCII letter such as `tok\u00e9n` is a further partition).
- Retest: Invalid cases with a non-trailing `=` exist and fail under a regex that allows `=` anywhere.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F34 minor: ValidateOAuthIssuerTest has no issuer without a scheme or with a scheme other than http, so a check that only rejects `http` passes (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:58-73` · Confidence: high

- Evidence:
  - fact: With line 347 changed to `isHttps = !"http".equalsIgnoreCase(new URI(issuer).getScheme());`, all ValidateOAuthIssuerTest cases pass.
  - fact: The malformed case `ht!tp://bad url` is rejected through URISyntaxException, not through the scheme comparison.
- Reproducer:

  ```java
  @ValueSource(strings = {"issuer.example.com", "ftp://issuer.example.com"})  // expected: 22023
  ```

- Proposed solution: Add `issuer.example.com` and `ftp://issuer.example.com` to the rejected values.
- Retest: Rejected cases for a schemeless and a non-http URL exist and fail under the `!http` check.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F37 nit: The matrix comment cites RFC 7632 for the TLS requirement; the OAUTHBEARER RFC is 7628 (comments,naive-reader)

`.github/workflows/matrix.mjs:359` · Confidence: high

- Evidence:
  - fact: matrix.mjs:359 `// OAuth requires SSL according to RFC 7632 Section 3.`
  - fact: The driver cites RFC 7628 §4 for the same requirement (OAuthAuthenticator.java:61).
  - inference: RFC 7632 is a SCIM document (from reviewer knowledge; not fetched).
- Suggestion:

  ```text
  // OAuth requires SSL: RFC 7628 (OAUTHBEARER) requires a confidential channel.
  ```

- Retest: The comment cites RFC 7628 or no RFC.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

### F38 nit: The Javadocs of the OAuth error-handling methods say the message is parsed and tie the dummy response to a discovery exchange (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:78-92` · Confidence: high

- Evidence:
  - fact: Body: `String json = pgStream.receiveString(length); LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json); sendDummyResponse();` (OAuthAuthenticator.java:82-86).
- Proposed solution: Say that the method logs the server's error payload and completes the failed exchange, and drop "discovery" from sendDummyResponse.
- Retest: Neither Javadoc claims parsing or a discovery exchange that the code does not perform.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F39 nit: The test-helper comment "Some tests use their own props and are excluded with TLS" does not say what is excluded or why (comments)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:468-469` · Confidence: high

- Evidence:
  - fact: TestUtil.java:470-471 sets the property to "true" only when it is null.
- Proposed solution: State that a value set by the caller is kept.
- Retest: The comment describes the null check.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F40 nit: New test names state the input but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:75-88` · Confidence: high

- Problem: A failure line such as `tlsWithEncryptionRequirement` or `nullToken` does not say what should have happened.
- Evidence:
  - fact: OAuthAuthenticatorTest: tlsWithEncryptionRequirement, tlsWithoutEncryptionRequirement, gssWithEncryptionRequirement, gssWithoutEncryptionRequirement, unencryptedWithEncryptionRequirement, unencryptedWithoutEncryptionRequirement.
  - fact: BuildTokenMessageTest: validToken, nullToken, emptyToken, invalidToken.
- Proposed solution: Name scenario and outcome, for example `unencryptedConnectionIsRefusedByDefault` or `nullTokenBuildsAnEmptyAuthValue`.
- Retest: Each of these test names states the expected result.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F41 nit: `configureOAuthIfNeeded` and `addOAuthProperties` set the same eight OAuth settings in two places, and already differ (simplicity)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:417-437` · Confidence: high

- Problem: A new setting has to be added twice, and the two paths already differ on `oauthAllowUnencryptedConnection`.
- Evidence:
  - fact: TestUtil.java:417-437 and :444-472 list provider class, issuer, client id, secret, username, scope, allow-unencrypted, allow-insecure-issuer.
- Proposed solution: Build the OAuth defaults once as a Properties and apply it to either target (BaseDataSource.setProperty accepts property names).
- Retest: The OAuth test defaults are listed in one place and used for both DataSource and Properties connections.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Class C1: OAuth errors and warnings do not say what to change

Root cause: The new messages describe the protocol state without naming the property, value or provider that caused it.

### F13 minor: The encryption error names only the insecure override as the remedy, not enabling TLS or GSS. (naive-reader)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:59-62` · Confidence: high

- Problem: A user with `sslmode=disable` who reads it turns on `oauthAllowUnencryptedConnection`, which sends the bearer token in clear text, when enabling TLS is the fix for a server that offers it.
- Evidence:
  - fact: Rendered: "OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only)."
  - fact: The only property the message names is oauthAllowUnencryptedConnection.
- Proposed solution: Name a way to encrypt before the override, and update the exact-message assertion in OAuthAuthenticatorTest. For a plaintext attempt the error would read: "OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set sslmode=require or stronger, or gssEncMode=require. For testing only, oauthAllowUnencryptedConnection=true sends the token unencrypted."
- Retest: The message for a plaintext OAuth attempt names a way to encrypt the connection before any override.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F14 minor: A server that offers only OAUTHBEARER to a connection with no token configured fails with an error that names no property to set. (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1172` · Confidence: high

- Problem: A user who sets libpq's usual `oauthIssuer` and `oauthClientId` cannot tell from "none of them configured or supported" which applies or that `oauthToken` or `oauthTokenProviderClassName` is missing.
- Evidence:
  - fact: oauthOffered is false when neither property is set (ConnectionFactoryImpl.java:1085-1086), so the flow reaches the generic throw at 1167.
  - fact: Run against an in-process fake server that answers the startup packet with AuthenticationSASL, with a jar built at 71d1f287: with oauthIssuer and oauthClientId set it gives `08004 The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
- Reproducer:

  ```text
  jdbc:postgresql://host/db?user=u&oauthIssuer=https://i&oauthClientId=c   (server offers OAUTHBEARER)
  # current:  ... mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.
  # expected: an error naming oauthToken and oauthTokenProviderClassName
  ```

- Proposed solution: When OAUTHBEARER is offered and no token source is set, say: "The server requested OAUTHBEARER authentication, but no token is configured. Set oauthToken or oauthTokenProviderClassName." Keep the generic text for other mechanisms, with "none of them is configured or supported".
- Retest: Connecting without a token or provider to a server that offers only OAUTHBEARER gives an error naming oauthToken and oauthTokenProviderClassName.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F15 minor: The server's OAuth error result is only logged; the `SQLException` carries none of its status, scope, or discovery URL. (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-86` · Confidence: high

- Problem: An application that keeps only the exception cannot tell an expired token from a missing scope, and the warning names no host or user to join it to the failure.
- Evidence:
  - fact: OAuthAuthenticator.java:83-86 receives the JSON, logs `Server rejected OAuth bearer token: {0}` at WARNING and sends the 0x01 response; nothing keeps the JSON.
  - inference: The SQLException is then built from the server's ErrorResponse alone, such as `FATAL: OAuth bearer authentication failed for user "u"`.
- Reproducer:

  ```text
  # server sends AuthenticationSASLContinue {"status":"insufficient_scope","scope":"db:read"}, then ErrorResponse
  # current:  SQLException 28000 FATAL: OAuth bearer authentication failed for user "u"   (no status, no scope)
  # expected: the exception or its cause carries status and scope
  ```

- Proposed solution: Keep the JSON result and attach it as the cause of the exception raised for the following ErrorResponse, leaving that exception's message and SQLState (28000, which the sslmode retry reads) unchanged, and lower the warning. The cause would read: "The server rejected the OAuth bearer token: {"status":"insufficient_scope","scope":"db:read"}".
- Retest: For an AuthenticationSASLContinue carrying `insufficient_scope`, the thrown SQLException or its cause chain exposes that status and scope.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F16 minor: `Invalid OAuth bearer token format` names neither where the token came from nor the usual mistake (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:134-136` · Confidence: high

- Problem: `oauthToken=Bearer abc` or a token read with a trailing newline gets this text, which does not say to drop the prefix or whitespace, or whether the property or the provider supplied the value.
- Evidence:
  - fact: OAuthAuthenticator.java:135 `GT.tr("Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.")`.
  - fact: Run against an in-process fake server that answers the startup packet with AuthenticationSASL, with a jar built at 71d1f287: oauthToken=`Bearer abc` gives `08004 Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.`
- Reproducer:

  ```text
  oauthToken=Bearer%20abc
  # current:  Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.
  # expected: an error naming oauthToken and the "Bearer " prefix or whitespace
  ```

- Proposed solution: Say what is allowed and where the token came from, passing the source to the check. For the property: "The OAuth bearer token from oauthToken is not valid: only ASCII letters, digits and ._~+/- are allowed, optionally followed by = (RFC 6750 section 2.1). Pass the token without the Bearer prefix or whitespace." For a provider, replace "from oauthToken" with "returned by <provider class name>".
- Retest: The error for oauthToken=`Bearer abc` names oauthToken and says to omit the prefix or whitespace; for a provider returning that value it names the provider class.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F17 minor: `Channel binding is not supported for OAuth authentication.` does not name `channelBinding` or the value to set (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1093-1097` · Confidence: high

- Problem: The reader has to know that the refusal comes from `channelBinding=require` and that `prefer` allows the login.
- Evidence:
  - fact: Run against an in-process fake server that answers the startup packet with AuthenticationSASL, with a jar built at 71d1f287: channelBinding=require gives `08004 Channel binding is not supported for OAuth authentication.`
- Proposed solution: Change the text and the exact-message assertion in OAuthTest. The error would read: "channelBinding=require cannot be used with OAuth authentication, which has no channel binding. Set channelBinding=prefer."
- Retest: The error for channelBinding=require with OAuth names channelBinding and a value that works.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F42 nit: `OAuth token provider returned no token` does not name the provider class (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:389` · Confidence: high

- Evidence:
  - fact: ConnectionFactoryImpl.java:389 `GT.tr("OAuth token provider returned no token")`.
- Proposed solution: The error would read: "OAuth token provider com.example.MyProvider returned no token".
- Suggestion:

  ```java
              GT.tr("OAuth token provider {0} returned no token", providerClassName),
  ```

- Retest: The error for a provider that returns null or an empty array contains its class name.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F43 nit: The unencrypted-OAuth warning names neither the host nor the property that allowed it (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:65-67` · Confidence: high

- Problem: It repeats on every connection, and an operator with several data sources cannot tell which one to change.
- Evidence:
  - fact: The record is `OAUTHBEARER is being used over an unencrypted connection. This violates RFC 7628 §4. DO NOT USE THIS CONFIGURATION IN PRODUCTION!`.
- Proposed solution: Include the host and the property, and update the patterns in OAuthAuthenticatorTest and OAuthTest. The warning would read: "OAUTHBEARER is being used over an unencrypted connection to db.example.com:5432 because oauthAllowUnencryptedConnection=true. This violates RFC 7628 §4. DO NOT USE THIS CONFIGURATION IN PRODUCTION!"
- Retest: The warning names the host and oauthAllowUnencryptedConnection.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C2: OAuthTokenProvider's contract is incomplete

Root cause: The new public interface documents array wiping but not how the driver creates, calls and waits on an implementation.

### F18 minor: The `OAuthTokenProvider` contract does not say what string `getToken` returns, which constructor is needed, or that a new instance is created for every authentication. (comments,naive-reader,concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10-30` · Confidence: high

- Problem: An implementer can return `Bearer <token>`, which the driver rejects, or keep a token cache or HTTP client in instance fields, which is never reused or closed; a static cache must be thread-safe because pools connect in parallel.
- Evidence:
  - fact: OAuthTokenProvider.java:15-29 says only "Returns a token for OAuth authentication", "the token; must not be null" and the array-wiping rule.
  - fact: OAuthAuthenticator.java:139 writes "Bearer " before the token, and TOKEN_REGEX (line 40) admits no space.
  - fact: ConnectionFactoryImpl.java:369 calls `ObjectFactory.instantiate(..., info, false, null)` on each token resolution and keeps no instance; ObjectFactory looks for a Properties constructor, then a no-argument one.
  - fact: ConnectionFactoryImpl.java:387 also rejects an empty array.
- Proposed solution: State that the result is the bare access token (no `Bearer ` prefix) and non-empty, that the class needs a `(Properties)` or no-argument public constructor, and that each authentication creates a new instance that is never closed, so shared state must be thread-safe.
- Retest: The interface Javadoc states the token form (no scheme prefix, non-empty), the accepted constructors, the instance lifetime and the threading rule.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F19 minor: The driver calls OAuthTokenProvider.getToken mid-authentication with no time bound by default, and the contract does not tell implementers to bound it. (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107` · Confidence: medium

- Problem: A provider that blocks on its identity provider hangs getConnection, since loginTimeout defaults to 0, and the server's authentication_timeout runs meanwhile. With several hosts the call is repeated for each host tried, so the delay adds up.
- Evidence:
  - fact: ConnectionFactoryImpl.java:1107 resolves the token after AuthenticationSASL, on the open connection; line 386 calls provider.getToken with no deadline.
  - fact: PGProperty: connectTimeout is "used for socket connect operations"; loginTimeout and socketTimeout default to 0.
  - fact: OAuthTokenProvider.java says nothing about time limits or interruption.
  - inference: PostgreSQL's authentication_timeout (60s by default) closes a connection that has not finished authenticating; not checked against a server.
  - fact: openConnectionImpl loops over the candidate hosts and, on SQLException (line 520) or IOException (line 509), continues with the next one, so each attempt calls provider.getToken again (read, not run).
  - fact: Driver.java:412 cancels a timed-out login attempt with `futureTask.cancel(true)`, which interrupts it.
- Proposed solution: Say in OAuthTokenProvider that getToken must apply its own timeouts, respond to interruption, finish within the server's authentication_timeout, and is called once per host tried, so loginTimeout is what bounds the whole attempt.
- Retest: The OAuthTokenProvider Javadoc states the time bound an implementation owes and that the call repeats per host; or the driver bounds the call and a test with a never-returning provider fails with a token error.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C3: Connection-time OAuth behavior has no serverless test

Root cause: The new tests exercise helpers in isolation and leave the doAuthentication and resolveOAuthToken paths to integration tests that need a server.

### F27 minor: No test checks that a connection applies the HTTPS-issuer rule: deleting the `validateOAuthIssuer(info)` call leaves every test of the change able to pass (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377` · Confidence: high

- Problem: The documented rejection of an http issuer at connection time could be lost with a green build, and the client secret would go to a provider with a plaintext URL.
- Evidence:
  - fact: ValidateOAuthIssuerTest calls the helper directly; `OAuthTest.tokenProvider`, the only integration test that reaches line 377, sets `PGProperty.OAUTH_ALLOW_INSECURE_ISSUER.set(props, "true")`, so the helper returns early.
  - fact: With line 377 removed (together with the other mutants of this review), BuildTokenMessageTest, ValidateOAuthIssuerTest, OAuthAuthenticatorTest and ScramAuthenticatorChannelBindingTest pass: ./gradlew :postgresql:test and :pgjdbc-mockito-test:test on those classes.
  - fact: docs/content/documentation/use.md: "a non-HTTPS issuer is rejected with an error at connection time".
- Reproducer:

  ```java
  // server without PostgreSQL: answer the startup packet with AuthenticationSASL "OAUTHBEARER"
  p.setProperty("oauthAllowUnencryptedConnection", "true");
  p.setProperty("oauthTokenProviderClassName", RecordingProvider.class.getName());
  p.setProperty("oauthIssuer", "http://issuer.example.com");
  // expected: SQLState 22023 and the provider is not called; no existing test asserts it
  ```

- Proposed solution: Add this connection-level test.
- Retest: A test connects with a provider and an http issuer (allowInsecure unset), asserts the rejection and that the provider was not called; it fails with the call at line 377 removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F28 minor: The token provider path has no test for its failures or for `oauthToken` taking precedence over the provider (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360-375` · Confidence: high

- Problem: The documented precedence could be reversed, and the failures of a missing provider class or an empty result broken, with a green build.
- Evidence:
  - fact: Coverage: ConnectionFactoryImpl lines 360-394 not executed by the serverless tests.
  - fact: PIT: lines 361, 366, 387, 392 `no test reaches it`.
  - fact: OAuthTest sets either OAUTH_TOKEN or OAUTH_TOKEN_PROVIDER_CLASS_NAME, never both, and no test uses a missing class or a provider that returns no token.
  - fact: docs/content/documentation/use.md: oauthToken "Takes precedence over `oauthTokenProviderClassName`."
- Reproducer:

  ```java
  // In-process server, no PostgreSQL needed (verified to run at 71d1f287):
  //   accept(); read the startup packet (int32 length, length-4 bytes);
  //   write 'R', int32 8+m.length, int32 10, m = "OAUTHBEARER\0\0"; flush.
  // Client: sslmode=disable, gssEncMode=disable, oauthAllowUnencryptedConnection=true.
  // 1. oauthToken=abc + oauthTokenProviderClassName=Recording -> provider not called, token "abc" sent
  // 2. oauthTokenProviderClassName=no.such.Class -> 22023 "Unable to load OAuth token provider no.such.Class"
  // 3. provider returns null      -> 08004 "OAuth token provider returned no token"
  // 4. provider returns new char[0] -> same
  ```

- Proposed solution: Add connection-level cases for these four inputs.
- Retest: Tests exist for the four cases and each fails when the corresponding branch at lines 361-391 is removed or the two sources are swapped.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F29 minor: No test checks that the driver wipes the token array returned by `OAuthTokenProvider` (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1108-1117` · Confidence: high

- Evidence:
  - fact: OAuthTokenProvider Javadoc: "the driver will wipe the contents of the array returned by this method after it has been used for authentication."
  - fact: With `Arrays.fill(oauthToken, (char) 0)` at ConnectionFactoryImpl.java:1115 removed, the serverless OAuth test classes pass; OAuthTest never inspects the array.
- Reproducer:

  ```java
  // the provider keeps a reference to the char[] it returns
  // after getConnection succeeds or fails, every element must be '\0'; no test asserts it
  ```

- Retest: A test whose provider retains the returned array asserts it is all zeros after the connection attempt; it fails with line 1115 removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F31 minor: No test covers the other SASL dispatch outcomes: no token configured, SASL FINAL during OAuth, and CONTINUE or FINAL out of order (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1190-1203` · Confidence: high

- Problem: These new error paths replaced `castNonNull` and can be broken unnoticed.
- Evidence:
  - fact: PIT reports no coverage for lines 1167-1172, 1181-1202; OAuthTest has no case for them.
- Reproducer:

  ```java
  // In-process server, no PostgreSQL needed (verified to run at 71d1f287):
  //   accept(); read the startup packet (int32 length, length-4 bytes);
  //   write 'R', int32 8+m.length, int32 10, m = "OAUTHBEARER\0\0"; flush.
  // Client: sslmode=disable, gssEncMode=disable, oauthAllowUnencryptedConnection=true.
  // OAUTHBEARER offered, no oauthToken/provider -> 08004 "... none of them configured or supported ..."
  // after the client's SASLInitialResponse send 'R' code 12 (SASL FINAL) -> 08P01 "Unexpected SASL FINAL ..."
  // send 'R' code 11 or 12 before code 10 -> 08P01 "... received out of order."
  ```

- Retest: Tests exist for these inputs and assert the SQLState and which error was raised.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C4: User documentation stops at the option entries

Root cause: The docs commit added only property entries to use.md, with no task-level OAuth guidance and no update to the other references.

### F10 minor: With the default sslmode=prefer (or require), the bearer token is sent to a server whose certificate was never verified, and the oauthToken documentation does not say so. (security)

`docs/content/documentation/use.md:544-546` · Confidence: high

- Problem: An attacker on the network path can terminate TLS with a self-signed certificate, offer OAUTHBEARER, and receive a token it can replay against the real server.
- Evidence:
  - fact: OAuthAuthenticator.java:55 accepts any `pgStream.getSocket() instanceof SSLSocket`. ssl/LibPQFactory.java:183-185 installs NonValidatingTM when sslMode does not verify certificates, and ssl/MakeSSL.java:61 checks the host name only for verify-full.
  - fact: docs/content/documentation/use.md:544-550 documents oauthToken and oauthTokenProviderClassName without mentioning sslmode or certificate verification.
  - inference: RFC 6750 requires a client that sends a bearer token to validate the server certificate; the RFC text was not available to this review. libpq may accept the same configurations, so requiring verification is a design choice.
- Proposed solution: At least say in the OAuth documentation that `sslmode=verify-full` is needed to protect the token from an active attacker; alternatively require certificate and host name verification (or GSS) unless the user opts out.
- Retest: The OAuth documentation names sslmode=verify-full as needed against an active attacker, or a connection with sslmode=require to a server with an untrusted certificate fails before the token is sent.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F22 minor: The README connection-property table lacks the nine `oauth*` properties, and its `requireAuth` row omits `oauth`. (change-reach,intent-scope)

`README.md:160` (outside the diff) · Confidence: high

- Problem: A reader of this second property reference concludes that `requireAuth=oauth` is unsupported.
- Evidence:
  - fact: README.md:160: "Supported: password, md5, gss, sspi, scram-sha-256, none." PGProperty.java:746 now lists oauth too.
  - fact: `grep -i oauth README.md` finds nothing, while the table lists sibling properties such as authenticationPluginClassName.
- Proposed solution: Add `oauth` to the `requireAuth` row and a row for each new property.
- Retest: README.md lists all nine oauth* properties and `oauth` among the requireAuth methods.

### F23 minor: The documentation adds the oauth* entries but no OAuth section that says what is required, how to write a provider, or which errors to expect. (docs-pages)

`docs/content/documentation/use.md:544-546` · Confidence: high

- Problem: A reader cannot learn from the page that OAuth needs PostgreSQL 18 with an oauth rule, that no password is used, that the connection must be encrypted, that channelBinding=require fails, or how to implement and register `OAuthTokenProvider`.
- Evidence:
  - fact: The only OAuth text in docs/content/documentation is the option entries in use.md and `oauth` in requireAuth.
  - fact: No entry mentions PostgreSQL 18, channelBinding, or quotes the errors, such as "Channel binding is not supported for OAuth authentication."
  - fact: OAuthTokenProvider and OAuthTokenRequest are new public types with no page that shows the task.
- Proposed solution: Add a short OAuth authentication section: server requirement, the static-token and provider paths with a minimal provider, TLS and channelBinding limits, and the literal errors; link the entries to it.
- Retest: A documentation section under a searchable heading covers the requirements, a provider example and the quoted errors.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F24 minor: TESTING.md does not say how to run the OAuth tests. (docs-pages)

`TESTING.md:256` (outside the diff) · Confidence: high

- Problem: A contributor sees OAuthTest skipped and cannot learn that it needs `-Denable_oauth_tests=true` and a PG 18 server started with Keycloak.
- Evidence:
  - fact: `grep -i oauth TESTING.md` finds nothing; it has sections for SSL, SCRAM and authentication plugin tests.
  - fact: TestUtil.assumeOAuthTestsEnabled() reads the enable_oauth_tests system property.
- Proposed solution: Add an OAuth tests section beside the SCRAM one.
- Retest: TESTING.md gives the server start command and the test property for OAuth.

## Class C5: Local OAuth setup does not match what CI sets

Root cause: Keycloak's compose profile is selected separately from OAUTH, and each consumer of the setup handles it differently.

### F6 minor: `docker/bin/postgres-server` starts Keycloak only for `OAUTH=yes`, while the server enables OAuth for every value but `no`, including CI's `smoke` and `all`. (correctness,change-reach,formats,comments)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: Running `PGV=18 OAUTH=all docker/bin/postgres-server` to reproduce a CI job configures OAuth rules with no Keycloak (and no amd64 platform on arm64), so OAuth logins cannot succeed. The header and the compose README list only `yes|no`, although the header says the script honors the CI matrix's variables.
- Evidence:
  - fact: docker/bin/postgres-server:62 tests `[ "${OAUTH:-no}" = "yes" ]`; docker/postgres-server/scripts/entrypoint.sh:57 tests `"${OAUTH:-no}" != "no"` and :79 `"$OAUTH" = "all"`.
  - fact: .github/workflows/main.yml passes `OAUTH: ${{ matrix.oauth }}`, whose values are no, smoke and all.
  - fact: docker-compose.yml puts keycloak under `profiles: [oauth]` and pgdb depends on it with `required: false`, so without the profile the server starts without it.
  - fact: docker/bin/postgres-server:14 `OAUTH = "yes" | "no"`; docker/postgres-server/README.md:22 `OAUTH=yes|no`.
- Reproducer:

  ```bash
  PGV=18 OAUTH=all docker/bin/postgres-server
  # current: no oauth profile, no linux/amd64, no Keycloak
  # expected: Keycloak starts, as with OAUTH=yes
  ```

- Proposed solution: Accept the same values as CI in the script and the entrypoint (every value but `no` enables the profile), and document `yes`, `smoke` and `all`, with what `all` does, in the header and the README.
- Retest: `OAUTH=all` and `OAUTH=smoke` with docker/bin/postgres-server both start the keycloak service.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F25 minor: The compose README says OAUTH=yes configures OAuth, but `docker compose up` also needs COMPOSE_PROFILES=oauth, or Keycloak does not start. (docs-pages)

`docker/postgres-server/README.md:22` · Confidence: high

- Problem: A reader of this page, whose commands are `docker compose up`, gets an OAuth-configured server with no identity provider; on an arm64 host `PG_PLATFORM=linux/amd64` is also needed.
- Evidence:
  - fact: docker-compose.yml: keycloak has profiles: [oauth], and pgdb depends_on it with required: false.
  - fact: Only docker/bin/postgres-server and main.yml set COMPOSE_PROFILES.
  - fact: The compose file comment says OAuth runs set PG_PLATFORM to linux/amd64 because the validator is amd64 only.
- Proposed solution: Give the full command, for example `COMPOSE_PROFILES=oauth PG_PLATFORM=linux/amd64 PGV=18 OAUTH=yes docker compose up`.
- Retest: The command the README gives for OAuth starts both pgdb and keycloak.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F36 nit: The CI step's printed reproduction command omits OAUTH and COMPOSE_PROFILES. (change-reach)

`.github/workflows/main.yml:175` (outside the diff) · Confidence: high

- Evidence:
  - fact: main.yml echoes PGV, TZ, XA, SSL, SCRAM and CREATE_REPLICAS; the step now also sets OAUTH, and the job sets COMPOSE_PROFILES.
- Proposed solution: Add both variables to the echo (and OAUTH to the step name).
- Retest: The echoed command of an OAuth job includes OAUTH and COMPOSE_PROFILES.

## Class C6: The validator package is fetched by a hard-coded moving URL

Root cause: entrypoint.sh downloads a fixed pgdg18 asset of the `latest` release at container start instead of selecting a pinned version per major.

### F8 minor: The validator package is fixed to `pgdg18` while OAuth is enabled for every server of version 18 or later, so the OAuth jobs will break when `MAX_PG` moves to 19. (correctness,change-reach)

`docker/postgres-server/scripts/entrypoint.sh:63` · Confidence: medium

- Problem: Once a job runs OAuth on PostgreSQL 19 or later, for example when Renovate raises `MAX_PG` (the coverage job pins `pg_version: MAX_PG` with `oauth: smoke`) or when `OAUTH=yes` is run on the `latest` image after it moves past 18, an 18 package is installed for a newer server, which then cannot load the validator.
- Evidence:
  - fact: entrypoint.sh:57 gates on `is_pg_version_at_least "18"` and line 63 downloads `pg-oidc-validator-pgdg18.deb`.
  - fact: matrix.mjs implies `pg_version: greaterThanOrEqual('18')` for oauth; `const MAX_PG = '18';` is bumped by Renovate.
  - inference: A library packaged for 18 is not installed in another major's library directory, so `oauth_validator_libraries=pg_oidc_validator` would fail there.
- Proposed solution: Choose the package by `PG_MAJOR`, or restrict the matrix and the entrypoint to the majors a package exists for and fail with a clear message otherwise.
- Retest: With PG_MAJOR=19 the script either installs a validator built for 19 or refuses OAuth with a message saying so, and the matrix generates no oauth row the script cannot serve.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F9 minor: OAuth server start downloads a .deb from a moving GitHub `latest` release with no checksum and installs it as root, including in the CI coverage job. (security,reliability)

`docker/postgres-server/scripts/entrypoint.sh:63-65` · Confidence: high

- Problem: Whoever can replace the release asset gets code running as root in the CI database container and on a developer's machine. A changed, broken or slow download also fails the server start, and with it every test of the job, without any change in this repository.
- Evidence:
  - fact: entrypoint.sh:63-65: `.../Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb`, then `wget` and `apt-get install -y`, with no digest check, on every start of an OAuth server.
  - fact: The download runs inside the pgdb healthcheck window (docker-compose.yml: interval 5s, retries 30, start_period 30s; CI runs `docker compose up -d --wait`).
  - fact: matrix.mjs pins `oauth: smoke` on the coverage job.
- Proposed solution: Install a fixed version verified against a sha256 recorded in the repository, preferably at image build time; if upstream publishes only the moving tag, pin the digest or build from a pinned source commit.
- Retest: Starting an OAuth server either installs a package whose digest is recorded in the repository or fails on a mismatch.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Older than this change

### F35 minor, pre-existing: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection (intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` · Confidence: medium

- Problem: Under `requireAuth=oauth`, a login over GSS transport encryption, which the driver accepts as the confidential channel for OAuth, is refused because `gss` is not listed. SCRAM behaves the same before this change.
- Evidence:
  - fact: ConnectionFactoryImpl.java:1212-1214: `if (pgStream.isGssEncrypted()) { AuthMethod.checkAuth(authMethods, AuthMethod.GSS); }`; the same check exists at 15df70ef.
  - inference: With gssEncMode=require, a hostgssenc oauth rule and requireAuth=oauth this throws `Authentication method is not allowed by requireAuth`; not run.
- Proposed solution: Decide whether GSS transport encryption counts as an authentication method; if not, do not check it against `requireAuth` after another method has authenticated, and otherwise document that `gss` must be listed.
- Retest: Over a GSS-encrypted connection, requireAuth=oauth (and requireAuth=scram-sha-256) either connects, or the requireAuth documentation says that gss must be listed too.
- Disposition: follow_up
- Follow-up: not filed

### F44 nit, pre-existing: The `mechanisms.isEmpty()` check in `readMechanisms` cannot be true after a do-while that always adds one element (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1259-1263` · Confidence: high

- Evidence:
  - fact: ConnectionFactoryImpl.java:1253-1259: `do { mechanisms.add(stream.receiveString()); } while (stream.peekChar() != 0);` precedes `if (mechanisms.isEmpty())`.
  - fact: The same loop and check exist at 15df70ef in ScramAuthenticator.advertisedMechanisms; the change moved them.
- Proposed solution: Drop the check, or test for an empty first name, if an empty list is meant to be rejected.
- Retest: The dead check is gone, or an empty mechanism list is rejected with that error.
- Disposition: follow_up
- Follow-up: not filed
