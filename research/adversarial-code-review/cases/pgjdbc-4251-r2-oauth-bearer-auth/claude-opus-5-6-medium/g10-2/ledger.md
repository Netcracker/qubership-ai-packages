# Review ledger: feat: add OAuth Bearer authentication support

/var/tmp/eval-247/tmp/tmp.SV7NqDL36K/repo · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (3 major, 31 minor, 7 nit)
Axes run: correctness (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), security (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), tests (single, profile medium; not read: 0 of 1602 lines (0%), scanned only: 0, shards/unread.md; coverage and mutation reports exist for the tests that run without a server), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; no read-gap pass needed), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass), measurements (diff coverage and mutation testing ran on the tests that need no server; tests that need PostgreSQL could not run), family-sweep (FAM1 (report of the server's OAuth error result): one site, wrong, already reported by F8 and F9; no root-cause finding, because one site computes the property); skipped: problem-fit (the commit messages claim no speed, memory, or usability benefit and link no feature request), result-fidelity (no code computes or reports a value users read as a result), concurrency-lifecycle (no thread, executor, lock, shared state, or change of resource ownership), performance (the added code runs once per connection attempt, not per request, item, or loop), formats (no configuration file format or schema a user writes by hand), helm-charts (no Helm chart), agent-instructions (no instruction or decision-record file changed); failed: none

## Class C1: The driver-side OAuth decisions have no test that runs without a server

Root cause: `doAuthentication` and `resolveOAuthToken` are reached only through a real server, which cannot offer the mechanism lists and messages these cases need; one stub-server fixture covers them all.

### F2 major: No test covers how the driver chooses between OAUTHBEARER and SCRAM (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085-1090` · Confidence: high

- Problem: The choice depends on the offered mechanisms, on whether OAuth is configured, and on `requireAuth`. `OAuthTest` only connects to a role whose server rule is OAuth, always with a token, so a change that picks the wrong mechanism, or gives the wrong reason for refusing, leaves every test green.
- Evidence:
  - fact: `OAuthTest` sets `OAUTH_TOKEN` or the provider class in all 8 tests. No test offers both mechanisms, and none reaches an OAUTHBEARER offer with OAuth unconfigured.
  - fact: Diff coverage without a server: `1085: not executed; 0 of 2 branches covered`, `1086: not executed; 0 of 2 branches covered`, `1090: not executed; 0 of 4 branches covered`, `1161: not executed; 0 of 2 branches covered`.
  - fact: With `isOAuthConfigured(info)` no longer deciding `oauthOffered`, and the `checkAuth(authMethods, AuthMethod.OAUTH)` call at line 1162 removed, the existing tests of `BuildTokenMessageTest`, `ValidateOAuthIssuerTest`, `OAuthAuthenticatorTest`, and `ScramAuthenticatorChannelBindingTest` still pass. The reproducer passes at the reviewed head, and its second and fourth tests fail with these two edits.
  - fact: The comment at line 1158 claims the refusal reason: "surface that specific reason instead of the generic \"not configured or supported\" message". `OAuthTest.requireAuthForbidsOAuth` asserts only the SQL state 08004, which both messages carry.
  - inference: PostgreSQL selects one authentication method per `pg_hba.conf` line, so the Docker setup would not offer both mechanisms at once; a socket stub reaches these cases, as `LoginTimeoutTest` already does with a `ServerSocket`.
- Reproducer:

  ```java
  // connect(offered, props...): a ServerSocket that reads the startup message, answers with
  // AuthenticationSASL listing `offered`, and records the client's SASLInitialResponse.
  // Needs no PostgreSQL. The url uses sslmode=disable and oauthAllowUnencryptedConnection=true.
  @Test void oauthIsChosenWhenConfigured() throws Exception {
    assertEquals("OAUTHBEARER", mech(connect("SCRAM-SHA-256,OAUTHBEARER",
        "oauthToken", "tok", "password", "pw")));
  }
  @Test void scramIsChosenWhenOAuthIsNotConfigured() throws Exception {
    assertEquals("SCRAM-SHA-256", mech(connect("SCRAM-SHA-256,OAUTHBEARER", "password", "pw")));
  }
  @Test void scramIsChosenWhenRequireAuthForbidsOAuth() throws Exception {
    assertEquals("SCRAM-SHA-256", mech(connect("SCRAM-SHA-256,OAUTHBEARER",
        "oauthToken", "tok", "password", "pw", "requireAuth", "!oauth")));
  }
  @Test void forbiddenOAuthNamesRequireAuth() throws Exception {
    assertEquals(GT.tr("Authentication method is not allowed by requireAuth"),
        connect("OAUTHBEARER", "oauthToken", "tok", "requireAuth", "!oauth").error.getMessage());
  }
  // current: no such test exists; all four pass at the reviewed head
  ```

- Proposed solution: Add tests over a stub server for each outcome of the choice: both offered with OAuth configured, both offered without OAuth, both offered with `requireAuth=!oauth`, only OAUTHBEARER offered and forbidden, and only OAUTHBEARER offered and not configured.
- Retest: Tests exist that fail when OAUTHBEARER is chosen without OAuth configured, when `requireAuth=!oauth` does not fall back to an offered SCRAM mechanism, and when a forbidden OAUTHBEARER offer reports anything other than the `requireAuth` refusal.

### F3 major: No test covers the documented token rules: `oauthToken` first, HTTPS issuer enforced on connect, the provider's array wiped (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:359-377` · Confidence: high

- Problem: Each rule is promised to users or to provider authors, and removing any of them leaves the suite green. The issuer check and the wipe protect secrets, so losing them would go unnoticed.
- Evidence:
  - fact: `use.md` says of `oauthToken`: "Takes precedence over `oauthTokenProviderClassName`." No test sets both; `OAuthTest.staticToken` sets only the token and `tokenProvider` only the provider.
  - fact: `use.md` says "a non-HTTPS issuer is rejected with an error at connection time". `ValidateOAuthIssuerTest` calls the helper directly, and the only test that connects with an issuer sets `oauthAllowInsecureIssuer=true` (`OAuthTest.java`:121), so nothing asserts that line 377 calls it.
  - fact: The `OAuthTokenProvider` Javadoc says "the driver will wipe the contents of the array returned by this method". No test reads the array after the connection attempt.
  - fact: With the provider preferred over the token, the call at line 377 removed, and `Arrays.fill(oauthToken, (char) 0)` at line 1115 removed, all existing tests of the OAuth classes that run without a server pass. The three tests in the reproducer pass at the reviewed head and fail with these edits.
  - fact: The two provider failures have no test either: `372: not executed` ("Unable to load OAuth token provider") and `388: not executed` ("OAuth token provider returned no token"). `OAuthTest` has no case for them.
- Reproducer:

  ```java
  // connect(offered, props...): a ServerSocket that reads the startup message, answers with
  // AuthenticationSASL listing `offered`, and records the client's SASLInitialResponse.
  // Needs no PostgreSQL. The url uses sslmode=disable and oauthAllowUnencryptedConnection=true.
  @Test void aStaticTokenIsSentInsteadOfTheProvidersToken() throws Exception {
    String sent = connect("OAUTHBEARER", "oauthToken", "tok",
        "oauthTokenProviderClassName", Fixed.class.getName()).sent;
    assertTrue(sent.endsWith("Bearer tok\1\1"), sent);
  }
  @Test void anHttpIssuerIsRejectedOnConnect() throws Exception {
    assertEquals("22023", connect("OAUTHBEARER", "oauthTokenProviderClassName", Fixed.class.getName(),
        "oauthIssuer", "http://x").error.getSQLState());
  }
  @Test void theProvidersArrayIsWipedAfterUse() throws Exception {
    connect("OAUTHBEARER", "oauthTokenProviderClassName", Fixed.class.getName());
    assertArrayEquals(new char["fromprovider".length()], Fixed.last); // the array getToken returned
  }
  // current: no such test exists; all three pass at the reviewed head
  ```

- Proposed solution: Cover each rule through a connection to a stub server, and add the two provider failures: a class that cannot be loaded, and a provider that returns null or an empty array.
- Retest: Tests exist that fail when the provider is asked although `oauthToken` is set, when a connection with an `http` issuer and a provider is not rejected, when the provider's array keeps the token after the attempt, and when a missing provider class or an empty token gives another error.

### F31 minor: No test covers a SASL message that arrives out of order (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1202` · Confidence: high

- Problem: The change adds three protocol errors for a misbehaving server: SASLContinue before any mechanism was chosen, SASLFinal before any, and SASLFinal during OAuth. None is asserted, so a regression to a null dereference or to accepting the message would pass.
- Evidence:
  - fact: Diff coverage: lines 1184, 1185, 1196, 1197, 1200, and 1201 are not executed, and `OAuthTest` has no case that reaches them, since a real server does not send these messages.
  - fact: The base used `castNonNull(scramAuthenticator)` here, so these branches are new behavior.
- Proposed solution: Send each of the three messages from a stub server and assert SQL state `PSQLState.PROTOCOL_VIOLATION`.
- Retest: A test for each of the three messages asserts `PROTOCOL_VIOLATION` and fails when its branch is removed.

## Findings without a class

### F1 major: A token or client secret set on a DataSource becomes part of the JDBC URL, which the driver logs and returns from `DatabaseMetaData.getURL()` (security)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1575-1577` · Confidence: high

- Problem: Every value set on the data source other than host, port, database, user, and password is stored in `properties`, and `getUrl()` appends every entry of `properties`. Anyone who reads the driver's `FINE` logs, or any code or monitoring agent that records the connection's URL, gets the credential. A bearer token is enough to log in until it expires.
- Evidence:
  - fact: `PGProperty.OAUTH_TOKEN.set(properties, token);` (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1576); `setOAuthClientSecret` does the same with `OAUTH_CLIENT_SECRET`
  - fact: `for (PGProperty property : PGProperty.values()) { if (property.isPresent(properties)) {` builds the query string of `getUrl()` (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1487)
  - fact: `Connection con = DriverManager.getConnection(getUrl(), user, password);` (pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:99); the `FINE` records at lines 101 and 106 carry `getUrl()`
  - fact: `LOGGER.log(Level.FINE, "Connecting with URL: {0}", url);` (pgjdbc/src/main/java/org/postgresql/Driver.java:294) logs the same URL a second time.
  - fact: `PgDatabaseMetaData.getURL()` returns `connection.getURL()`, which returns `creatingURL` (pgjdbc/src/main/java/org/postgresql/jdbc/PgDatabaseMetaData.java:121, pgjdbc/src/main/java/org/postgresql/jdbc/PgConnection.java:714)
  - fact: Run: a failed `getConnection()` logged `FINE: Failed to create a Non-Pooling DataSource ... at jdbc:postgresql://127.0.0.1:39401/d?loginTimeout=10&oauthClientSecret=CLIENTSECRET&oauthToken=SECRET.TOKEN`; the password set on the same data source was not in the URL.
  - fact: The base already does this with one secret: `setSslPassword` stores it in `properties` (BaseDataSource.java:801), and a run with it set gives `?sslpassword=SSLSEC` in `getUrl()` and in the `FINE` records. That value only decrypts a client key file, which an attacker needs as well, while the token and the client secret are usable on their own.
  - fact: Run: a token set by `setOAuthToken`, by `setProperty("oauthToken", ...)`, or by `setURL`, and one copied through `getReference()` or `initializeFrom`, is in `getUrl()` in each case and reaches the server only through that URL.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPassword("PASSWORD");
  ds.setOAuthToken("SECRET.TOKEN");
  ds.setOAuthClientSecret("CLIENTSECRET");
  ds.getUrl();
  // current:  jdbc:postgresql://localhost/?oauthClientSecret=CLIENTSECRET&oauthToken=SECRET.TOKEN
  // expected: neither secret is in the URL, as the password is not
  ```

- Proposed solution: Leave `oauthToken` and `oauthClientSecret` out when `getUrl()` builds the query string, and have `getConnection(user, password)` pass both to `DriverManager.getConnection(url, Properties)` beside the user and the password. Both parts are needed, because the URL is the only way the values reach the driver today. Filter in `getUrl()` and keep the values in `properties`: `setProperty`, `setURL`, `getReference`, `setFromReference`, serialization, and `initializeFrom` all go through `properties`, so moving only the two setters to separate fields would leave the other ways open or lose the values in a copy. Code that connects with the result of `getUrl()` itself then has to supply the two values, as it already does the password. `sslpassword` can follow in a separate change.
- Retest: For a data source whose `oauthToken` and `oauthClientSecret` were set by the setters, by `setProperty`, or by `setURL`, or copied through `getReference()` or `initializeFrom`, neither value appears in `getUrl()`, in any `FINE` record of `BaseDataSource` or `Driver`, or in `getMetaData().getURL()` of its connection. In each case the connection still authenticates with the token, and a token provider still receives the client secret.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F4 minor: With the default `sslmode=prefer`, the driver sends the bearer token to any server that presents any TLS certificate, and the OAuth documentation does not say so (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55-57` · Confidence: medium

- Problem: `allow`, `prefer`, and `require` never validate the certificate or the host name. An active attacker between client and server can terminate TLS with a self-signed certificate, offer `OAUTHBEARER`, and receive a token to replay until it expires. A user who reads that OAuth requires an encrypted connection can take the token to be protected.
- Evidence:
  - fact: `if (pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()) { return; }` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:55)
  - fact: "`require` , `allow` and `prefer` all default to a non-validating SSL factory and do not check the validity of the certificate or the host name." (docs/content/documentation/use.md:152)
  - fact: Run: a fake server with a self-signed certificate for CN=attacker.invalid, a `PGSimpleDataSource` with `oauthToken=SECRET.TOKEN` and no `sslmode`. The server received `n,,.auth=Bearer SECRET.TOKEN..` (control bytes shown as dots), and the driver logged no warning about the connection.
  - fact: `docs/content/documentation/use.md:574-577` says only that an unencrypted connection is refused by default; no `oauth*` entry mentions `sslmode`.
  - fact: A cleartext password has the same exposure under these modes, which the `sslmode` entry documents, so the gap is in what the OAuth entries promise.
  - inference: RFC 6750 section 5.3 requires a client to validate the TLS certificate chain when it makes requests to protected resources, because failing to do so lets an attacker steal the token. Cited from memory; the text was not available locally.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setServerNames(new String[]{"127.0.0.1"}); // TLS server with a self-signed certificate for another host
  ds.setUser("u");
  ds.setOAuthToken("SECRET.TOKEN");             // sslmode is left at its default, prefer
  ds.getConnection();
  // current:  the server receives "auth=Bearer SECRET.TOKEN", without a warning
  // expected: the token is withheld, or the user is warned that the server is not verified
  ```

- Proposed solution: State in the `oauthToken` and `oauthAllowUnencryptedConnection` entries that `sslmode=verify-full` is needed to protect the token from an active attacker, and log a warning when a token is sent over TLS without that verification. Withholding the token by default is stricter, but it stops OAuth from working at the default `sslmode`, so it needs an opt-out.
- Retest: With `oauthToken` set and a server that presents a self-signed certificate for another host, `sslmode=prefer` and `sslmode=require` either withhold the token or log a warning, and the OAuth documentation names the `sslmode` that protects the token. `sslmode=verify-full` with a valid certificate still authenticates.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F5 minor: `requireAuth=oauth` rejects a successful OAuth login over a GSS-encrypted connection, although the driver accepts that transport for OAUTHBEARER (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` or `require` and an established GSS security context, the driver sends the bearer token, the server accepts it, and the driver then drops the connection with "Authentication method is not allowed by requireAuth". Listing `gss` as well avoids the error, but then a server that skips OAuth passes the check too.
- Evidence:
  - fact: ConnectionFactoryImpl.java:1212-1213, on AuthenticationOk: `if (pgStream.isGssEncrypted()) { AuthMethod.checkAuth(authMethods, AuthMethod.GSS); }`. It runs whatever authentication exchange took place.
  - fact: OAuthAuthenticator.java:55 accepts the same transport: `if (pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()) { return; }`.
  - fact: Ran `doAuthentication` against a scripted server that offers OAUTHBEARER and answers AuthenticationOk, with the stream marked as GSS-encrypted. `oauthToken` alone connects; with `requireAuth=oauth` the token is sent and the call then throws `Authentication method is not allowed by requireAuth`; `requireAuth=oauth,gss` connects. No real GSS server was used.
  - fact: The GSS check itself is in the base revision, where OAuth does not exist. The change adds `oauth` as a `requireAuth` value and accepts GSS encryption for it, so the combination is new.
  - inference: By reading, `requireAuth=scram-sha-256` after SCRAM over GSS encryption fails the same way, at the base too.
  - inference: `ConnectionFactoryImpl.java:708` marks authentication as finished once GSS encryption is set up, so with `requireAuth=oauth,gss` an AuthenticationOk without an OAuth exchange passes both checks.
- Reproducer:

  ```java
  // Server: hostgssenc all all all oauth ...; a valid Kerberos ticket is available
  Properties p = new Properties();
  p.setProperty("user", "testoauth");
  p.setProperty("gssEncMode", "require");
  p.setProperty("oauthToken", token);
  p.setProperty("requireAuth", "oauth");
  DriverManager.getConnection(url, p);
  // current:  PSQLException: Authentication method is not allowed by requireAuth (after the token is sent)
  // expected: connected
  ```

- Proposed solution: At AuthenticationOk, decide from the authentication exchange that completed: require GSS to be allowed only when GSS encryption is the sole authentication, and accept the connection when an allowed exchange such as OAuth completed over it. Removing the GSS check alone is not enough: line 708 already marks authentication as finished, so requireAuth=oauth would then accept a server that skips OAuth on a GSS-encrypted connection.
- Retest: On a GSS-encrypted stream with requireAuth=oauth: a completed OAUTHBEARER exchange followed by AuthenticationOk connects, and AuthenticationOk without any exchange is rejected. On the same stream, requireAuth=scram-sha-256 with a completed SCRAM exchange connects.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F6 minor, pre-existing: `readMechanisms` ignores the length of the AuthenticationSASL message, so a server can make the driver hang or read past the message without limit before authentication (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250-1262` · Confidence: high

- Problem: The loop stops only at an empty string, never at the end of the message that `msgLen` declares. An unauthenticated or impersonated server can stream mechanism names until the client runs out of memory. A message with an empty list makes the driver wait for a byte after the message, so the "0 mechanisms" error is unreachable and the connection hangs until a timeout, if one is set.
- Evidence:
  - fact: `do { mechanisms.add(stream.receiveString()); } while (stream.peekChar() != 0);` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1253); the caller passes only `pgStream`
  - fact: Run: after a message that declared 20 bytes, the driver consumed over 6 MB of further bytes as mechanism names and then sent its response.
  - fact: Run: a message whose only body byte is the list terminator ended in `Connection attempt timed out.` after the 4 s `loginTimeout`, not in `Received AuthenticationSASL message with 0 mechanisms!`
  - fact: The base has the same loop in `ScramAuthenticator.advertisedMechanisms`, and the empty list times out there too. The change moves the loop here and runs it for OAuth as well, before `requireAuth` is checked.
- Reproducer:

  ```java
  // AuthenticationSASL with no mechanisms: 'R', length 9, type 10, terminator
  byte[] message = {'R', 0, 0, 0, 9, 0, 0, 0, 10, 0};
  // current:  the driver blocks waiting for more data until loginTimeout
  // expected: PSQLException "Received AuthenticationSASL message with 0 mechanisms!"
  ```

- Proposed solution: Pass the body length (`msgLen - 8`) to `readMechanisms` and parse the list within exactly that many bytes. A list that is empty, or not terminated inside the message, is a protocol violation.
- Retest: An AuthenticationSASL message with an empty list fails at once with a `PSQLException`. A message that declares 20 bytes and is followed by further strings fails without reading those strings as mechanisms, and so does one whose last mechanism has no terminator within the declared length.
- Disposition: extend_scope
- Follow-up: not filed

### F7 minor: With `channelBinding=require` and no TLS, the driver now blames the server's offer instead of the missing TLS, and no test notices (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ScramAuthenticator.java:55-62` · Confidence: high

- Problem: The change moved the `-PLUS` check ahead of the TLS check. A server without TLS does not offer `SCRAM-SHA-256-PLUS`, so the user is sent to look at the server's mechanisms while the cause is the connection. `requireRejectsConnectionWithoutSsl` passes a `-PLUS` offer without TLS and asserts only the SQL state, so it stays green.
- Evidence:
  - fact: Run with `channelBinding=require` and `sslmode=disable` against a stub that offers only `SCRAM-SHA-256`. Base: `Channel Binding is required, but SSL is not in use`. Head: `Channel Binding is required, but server did not offer an authentication method that supports channel binding`.
  - fact: At the base, `initializeScramClient` called `getChannelBindingData`, which holds the TLS check, before `advertisedMechanisms`, which held the `-PLUS` check.
  - fact: Mutation testing: 4 mutants of ScramAuthenticator.java:55-56 survive, among them "replaced equality check with false", and no test executes the throw at lines 57-60.
  - fact: `SslTest.assertChannelBinding` asserts only `CONNECTION_REJECTED` for these cases, so it accepts either message.
  - inference: PostgreSQL advertises `SCRAM-SHA-256-PLUS` only on a TLS connection.
- Reproducer:

  ```java
  @Test
  void requireRejectsConnectionWithoutSsl() throws Exception {
    PGStream stream = mock(PGStream.class);
    when(stream.getSocket()).thenReturn(mock(Socket.class));

    PSQLException ex = assertThrows(PSQLException.class,
        () -> new ScramAuthenticator("secret".toCharArray(), stream, ChannelBinding.REQUIRE, 0,
            Collections.singletonList("SCRAM-SHA-256")));

    // expected (base): Channel Binding is required, but SSL is not in use
    // current: Channel Binding is required, but server did not offer an authentication method ...
    assertEquals(GT.tr("Channel Binding is required, but SSL is not in use"), ex.getMessage());
  }
  ```

- Proposed solution: Check for a `-PLUS` mechanism after `getChannelBindingData`, as before. Offer `SCRAM-SHA-256` alone in the no-TLS test and assert the message, and add a case over TLS with no `-PLUS` mechanism.
- Retest: Without TLS and with only `SCRAM-SHA-256` offered, the refusal says that SSL is not in use, and a test asserts it. A test over TLS with only `SCRAM-SHA-256` offered fails when the `-PLUS` check is removed.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F12 minor: The RFC citations for the encryption requirement disagree and look wrong: RFC 7628 §4 in the driver and the docs, RFC 7632 Section 3 in matrix.mjs (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-67` · Confidence: medium

- Problem: The citation reaches users in the exception, the log warning, and the documentation. A reader who follows it would not find the requirement.
- Evidence:
  - fact: "RFC 7628 §4" appears in pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:61 and :66, pgjdbc/src/main/java/org/postgresql/PGProperty.java:495, and docs/content/documentation/use.md:575, and in two tests that assert the text.
  - fact: .github/workflows/matrix.mjs:359 gives a different source for the same rule: "OAuth requires SSL according to RFC 7632 Section 3."
  - inference: From memory of the RFC, not checked against its text here: section 3 is "OAuth SASL Mechanism Specifications", section 4 "Examples", and section 5 "Security Considerations". RFC 7632 is about endpoint security assessment, not OAuth. https://www.rfc-editor.org/rfc/rfc7628
- Proposed solution: Check the RFC and cite, in every copy, the section that states the TLS requirement; RFC 6750 section 5.3 is another candidate for bearer tokens. The exception and the log warning can leave the citation to the documentation: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS). Set oauthAllowUnencryptedConnection=true to override (testing only).` and `OAUTHBEARER is being used over an unencrypted connection. DO NOT USE THIS CONFIGURATION IN PRODUCTION!` The two tests that assert these texts change with them.
- Retest: Every citation for the encryption requirement names the same RFC and a section whose text states it.

### F13 minor: The data source setters produce bean properties named `OAuthToken` and so on, which do not match the documented `oauthToken` (least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: A framework that configures the data source by bean property name and matches it case-sensitively cannot set the property under its documented name. After a release the accessors cannot be renamed without breaking callers.
- Evidence:
  - fact: `java.beans.Introspector` on `PGSimpleDataSource` reports `OAuthToken`, `OAuthClientId`, `OAuthIssuer`, and so on for all nine properties, since a name that starts with two capitals is not decapitalized. No writable bean property is named `oauthToken`.
  - fact: `gssEncMode`, `requireAuth`, `channelBinding`, and `authenticationPluginClassName` introspect to exactly their `PGProperty` names. A few older properties do not, such as `useSpnego` (`useSpNego`) and `stringtype` (`stringType`).
  - fact: `PGPropertyTest.dataSourceProperties` does not catch this, because it indexes the descriptors with `String.CASE_INSENSITIVE_ORDER`.
  - inference: A connection pool that turns `dataSource.oauthToken` into a call of `setOauthToken`, as HikariCP does, would report that the property does not exist.
- Reproducer:

  ```java
  Set<String> names = new HashSet<>();
  for (PropertyDescriptor d : Introspector.getBeanInfo(PGSimpleDataSource.class).getPropertyDescriptors()) {
    names.add(d.getName());
  }
  names.contains("requireAuth"); // true
  names.contains("oauthToken");  // current: false ("OAuthToken" is present), expected: true
  ```

- Proposed solution: Name the accessors after the properties: `getOauthToken` and `setOauthToken`, and likewise for the other eight.
- Retest: `Introspector.getBeanInfo(PGSimpleDataSource.class)` reports writable properties named exactly `oauthToken` and `oauthClientId`, and the same holds for the other seven.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F14 minor: `OAuthAuthenticator` is a public class in an exported package only so that tests can reach it; its sibling `ScramAuthenticator` is package-private (architecture)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30` · Confidence: high

- Problem: Once released, the class and its constructor become API that later changes, such as OAuth discovery, have to keep.
- Evidence:
  - fact: `OAuthAuthenticator.java:30`: `public final class OAuthAuthenticator {`, with a public constructor at line 44. `ScramAuthenticator` is declared `final class ScramAuthenticator`.
  - fact: The only uses outside `org.postgresql.core.v3` are two tests: `pgjdbc-mockito-test/.../test/core/v3/OAuthAuthenticatorTest.java` and `pgjdbc/src/test/.../test/jdbc4/OAuthTest.java:60`, which needs only the logger name.
  - fact: `pgjdbc/build.gradle.kts` exports the package in the OSGi bundle: `-exportcontents: !org.postgresql.shaded.*, org.postgresql.*`.
  - fact: The SCRAM counterpart test, `ScramAuthenticatorChannelBindingTest`, sits in `org.postgresql.core.v3` of `pgjdbc-mockito-test` and reaches a package-private class.
- Proposed solution: Make the class and its constructor package-private, move `OAuthAuthenticatorTest` to `org.postgresql.core.v3` beside `ScramAuthenticatorChannelBindingTest`, and look the logger up by its name string in `OAuthTest`.
- Retest: `OAuthAuthenticator` and its constructor are not public, and `OAuthAuthenticatorTest` and `OAuthTest` compile.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F16 minor: The commit messages name a property and a `requireAuth` value that do not exist, a separate CI job that the coverage row contradicts, and two options where nine properties are added (change-description, intent-scope)

no line · Confidence: high

- Problem: Someone who copies a name from the history gets one that the driver rejects or ignores. The feature commit also leaves out what a user will observe: OAuth is refused on an unencrypted connection by default, `requireAuth` accepts `oauth`, and OAuth is preferred over SCRAM.
- Evidence:
  - fact: 71d1f287: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods." The property is `oauthAllowUnencryptedConnection` (PGProperty.java:499), the method is `oauth` (AuthMethod.java:30), and the commit documents nine properties.
  - fact: 1d557aba: "OAuth tests require specific setup, so run them in separate job." The commit adds an `oauth` axis to the existing matrix in `.github/workflows/matrix.mjs` and pins `oauth: {value: 'smoke'}` on the existing coverage row, so a Keycloak or validator failure fails that job too.
  - fact: 0895f0f6: "Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow". The commit adds nine `OAUTH_*` constants to `PGProperty`, two of which switch off safety checks.
  - fact: CONTRIBUTING.md:424: "we use the git commit messages to **generate the change log**."
- Proposed solution: Docs commit: use the names the code accepts and cover all nine properties. CI commit: describe the matrix axis, what `smoke` and `all` do, and that the coverage job runs `smoke`. Feature commit: name `oauthToken` and `oauthTokenProviderClassName`, state the encryption default, the HTTPS check on `oauthIssuer`, and `requireAuth=oauth`, and correct "berarer".
- Retest: Every property name and `requireAuth` value in the commit messages exists in `PGProperty` or `AuthMethod`. The CI message and the workflow agree on where OAuth tests run. The feature message names both token sources and states the encryption default.

### F17 minor: Should this feature carry a changelog entry, or do the maintainers write it at release? (question) (change-description)

no line · Confidence: medium

- Problem: Users find a new authentication method and nine new properties through the release notes.
- Evidence:
  - fact: The change does not touch CHANGELOG.md, whose newest section is the released 42.7.13, with no Unreleased section.
  - fact: 42.7.13 lists new connection properties such as `connectExecutor` and `classLoaderStrategy` under "Added".
  - fact: CONTRIBUTING.md:182 says "Currently release notes are created manually", while CONTRIBUTING.md:424 says that commit messages generate the change log.
- Proposed solution: If entries belong in the pull request, add one under "Added" that names `oauthToken`, `oauthTokenProviderClassName`, `requireAuth=oauth`, the PostgreSQL 18 requirement, and the encryption default.
- Retest: A maintainer confirms that entries are written at release, or CHANGELOG.md has an entry for the feature.

### F23 minor: The `oauthAllowInsecureIssuer` entry promises an error for a non-HTTPS issuer, but with `oauthToken` set the issuer is never checked (docs-pages)

`docs/content/documentation/use.md:559-560` · Confidence: high

- Problem: A user who sets both `oauthToken` and an `http` issuer sees no error and may conclude that the issuer was accepted as secure.
- Evidence:
  - fact: `use.md:558-559`: `By default, a non-HTTPS issuer is rejected with an error at connection time.`
  - fact: `ConnectionFactoryImpl.resolveOAuthToken` returns the static token before the only call of `validateOAuthIssuer(info)`.
  - fact: Run against a stub server that offers `OAUTHBEARER`, with `oauthToken=abc` and `oauthIssuer=http://x`: the driver sends the token and reports no issuer error. With `oauthTokenProviderClassName` and the same issuer it fails with `OAuth issuer URL must use HTTPS: http://x. ...`.
- Suggestion:

  ```markdown
  rejected with an error before the driver calls the token provider. The issuer is not checked when `oauthToken` is set.
  Enabling this is intended for development and testing only; do not enable it in production.
  ```

- Retest: The entry's statement about when a non-HTTPS issuer is rejected holds for `oauthToken` with `oauthIssuer=http://x` and for a token provider with the same issuer.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F27 minor: The Docker scripts read `OAUTH` in different ways, so several values configure the server for OAuth without starting Keycloak (change-reach, least-surprise)

`docker/bin/postgres-server:62-69` · Confidence: high

- Problem: `OAUTH=all` and `OAUTH=smoke`, the values CI uses, and `OAUTH=on` make the helper script start a server whose OAuth rules point at an issuer that is not running, so every OAuth login fails. `OAUTH=yes docker compose up`, the form the README describes, does the same. `OAUTH=off` turns OAuth on.
- Evidence:
  - fact: `docker/bin/postgres-server:62` starts the `oauth` profile only for `yes`: `if [ "${OAUTH:-no}" = "yes" ]; then`.
  - fact: `entrypoint.sh:57` and `post-startup.sh:57` and `:127` enable OAuth for anything but `no`: `[[ "${OAUTH:-no}" != "no" ]]`. `entrypoint.sh:79` also gives `all` a meaning of its own.
  - fact: `OAUTH=yes docker compose -f docker/postgres-server/docker-compose.yml config --services` prints only `pgdb`; with `COMPOSE_PROFILES=oauth` it prints `keycloak` and `pgdb`.
  - fact: The other switches go through `is_option_enabled` or `is_option_disabled` in `common.sh`, which treat `false`, `off`, and `no` alike. The header of `docker/bin/postgres-server` shows `SSL=off`.
  - fact: The same header says that the script "respects all the same environment variables used by the CI matrix", and `main.yml` passes `OAUTH: ${{ matrix.oauth }}` with `no`, `smoke`, or `all`.
  - fact: `docker/postgres-server/README.md:22` documents `OAUTH=yes|no` and mentions neither the profile nor PostgreSQL 18.
  - inference: The outcomes for a running server come from reading the scripts; no container was started.
- Reproducer:

  ```bash
  OAUTH=yes docker compose -f docker/postgres-server/docker-compose.yml config --services
  # current:  pgdb
  # expected: keycloak, pgdb (or a README that says to set COMPOSE_PROFILES=oauth)
  ```

- Proposed solution: Decide in one way whether OAuth is on: on unless the value is unset or `is_option_disabled` holds, in the entrypoint, the post-startup script, and the helper, so that every enabling value also starts Keycloak. Document `all`, the PostgreSQL 18 requirement, and `COMPOSE_PROFILES=oauth` for a direct `docker compose up`.
- Retest: `OAUTH=all docker/bin/postgres-server` and `OAUTH=on docker/bin/postgres-server` select the `oauth` profile. `OAUTH=off` neither installs the validator nor adds an `oauth` rule to `pg_hba.conf`. The README states what a direct `docker compose up` needs to start Keycloak.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F28 minor: Every OAuth CI job, the coverage job included, installs an unpinned, unverified `latest` package from a third-party release as root, and fails silently when the download fails (reliability, security)

`docker/postgres-server/scripts/entrypoint.sh:63-66` · Confidence: high

- Problem: Whoever can replace that asset runs code as root in the database container of CI and of developers, and no change in this repository would show it. A changed, broken, or removed build stops PostgreSQL from starting, so all tests of the coverage job fail on unrelated pull requests, and the log does not say why.
- Evidence:
  - fact: entrypoint.sh:63 downloads `https://github.com/Percona-Lab/pg_oidc_validator/releases/download/latest/pg-oidc-validator-pgdg18.deb`, and line 65 runs `apt-get install -y /tmp/pg_oidc_validator.deb` with no checksum in between.
  - fact: `wget -q` prints no error, and `set -euo pipefail` ends the entrypoint, so the last line of the container log would be from the package installation before it.
  - fact: .github/workflows/matrix.mjs pins `oauth: {value: 'smoke'}` on the coverage row.
  - inference: `wget` has a read timeout of 900 seconds by default, while the container health check (30 s start period, then 30 retries every 5 s) gives up after about 3 minutes. A stalled download therefore ends as an unhealthy container with no download error.
  - fact: The workflow pins its actions to commit hashes, for example `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803 # v6.1.0` (.github/workflows/main.yml)
  - inference: `apt-get` checks no repository signature for a package given as a local file.
- Proposed solution: Install a file whose content is fixed: a versioned release asset where upstream publishes one, otherwise a copy the project hosts, checked against a SHA-256 kept in the repository. A checksum on the `latest` asset itself is not enough, since it fails whenever upstream rebuilds the asset. Give the download a timeout and a few retries that fit within the health check, and report a failure as `Could not download pg_oidc_validator from <url>`.
- Retest: A modified package makes the setup fail before `apt-get install` runs. A new upstream build neither changes what CI installs nor breaks the setup without a change in this repository. With an unreachable download URL, the container log names the URL and the failure before the health check gives up.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F32 minor: `invalidToken` has no padding or non-ASCII case, so a wrong `=` rule in the token pattern passes (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50` · Confidence: high

- Problem: RFC 6750 allows `=` only at the end of a token and only after another character. The parameterized test covers neither boundary.
- Evidence:
  - fact: With `TOKEN_REGEX` changed to `[A-Za-z0-9._~+/=-]+`, every test in `BuildTokenMessageTest` passes. With the suggested rows, `pad=inside` and `=` fail under that pattern, and all rows pass at the reviewed head.
  - fact: `buildTokenMessage` casts each `char` to `byte`, so the pattern is the only thing that stops a non-ASCII character from being sent as a different byte.
- Suggestion:

  ```java
        "back\\slash",
        "pad=inside",
        "=",
        "non-ascii-\u00e9",
  ```

- Retest: `BuildTokenMessageTest` fails when the pattern accepts `=` before the end of the token, a token of `=` alone, or a non-ASCII letter.

### F33 minor: No test covers an `oauthIssuer` without a scheme, such as `issuer.example.com` (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:75` · Confidence: high

- Problem: It parses as a valid URI with a null scheme, so it takes a different path from the `http` and unparsable values the class tests. It is also a likely user mistake.
- Evidence:
  - fact: With the check rewritten as `new URI(issuer).getScheme().equalsIgnoreCase("https")`, which throws `NullPointerException` for this input, every test in `ValidateOAuthIssuerTest` passes. The suggested test passes at the reviewed head and fails with that edit.
- Suggestion:

  ```java
    }

    @Test
    void issuerWithoutSchemeRejected() {
      PSQLException ex = assertThrows(PSQLException.class,
          () -> ConnectionFactoryImpl.validateOAuthIssuer(propsWithIssuer("issuer.example.com")));
      assertEquals(PSQLState.INVALID_PARAMETER_VALUE.getState(), ex.getSQLState());
    }
  ```

- Retest: A test passes `issuer.example.com` and expects a `PSQLException` with `INVALID_PARAMETER_VALUE`.

### F34 minor: When Keycloak refuses the token request, the test provider drops the response body that says why (tests)

`testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:101-106` · Confidence: high

- Problem: A failed OAuth job then shows only an HTTP status and a URL, not Keycloak's `error_description`. Every OAuth test depends on this request, so one bad realm setting fails them all without a reason.
- Evidence:
  - fact: `readResponse` reads `conn.getInputStream()` and never checks the status or reads `getErrorStream()`. `HttpURLConnection.getInputStream()` throws an `IOException` for a 4xx or 5xx status.
  - fact: `getToken` also ends in a check that cannot fire and names the wrong cause, "oauthToken system property not set": `fetchToken` returns a match of `[^\"]+` or throws.
- Proposed solution: For a status of 400 or higher, read `getErrorStream()` and put the status and the body in the exception. Remove the unreachable check.
- Retest: A token request that Keycloak answers with status 400 or 401 fails with an exception that contains the response body.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F35 minor: `OAUTH_ISSUER` in the test kit holds a token endpoint URL, and `OAUTH_CLIENT_SECRET` holds the user's password (vocabulary)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:59-61` · Confidence: high

- Problem: OAuth defines issuer, token endpoint, client secret, and resource owner password as separate things. This is the repository's only provider implementation, and an author who copies it would POST credentials to an issuer URL that real configurations fill with the issuer.
- Evidence:
  - fact: `TestUtil.java:59`: `http://localhost:8080/realms/pgjdbc/protocol/openid-connect/token`. The server side of the same setup names the issuer as `http://keycloak:8080/realms/pgjdbc` (`docker/postgres-server/scripts/entrypoint.sh`).
  - fact: `OAuthTestTokenProvider.fetchToken` posts to `request.getIssuer()` directly and sends `request.getClientSecret()` as `&password=`. `realm.json` defines `testoidc-password` as the password of the user `testoauth`, and the client as `"publicClient": true`, so it has no secret.
  - fact: `docs/content/documentation/use.md:553` defines `oauthIssuer` as `URL of the OAuth issuer (authorization server)`.
- Proposed solution: Set `OAUTH_ISSUER` to `http://localhost:8080/realms/pgjdbc` and derive the token endpoint in `OAuthTestTokenProvider`. Give the provider the user's password under its own name, for example from a test system property, instead of through the client secret.
- Retest: `TestUtil.OAUTH_ISSUER` is the realm's issuer URL, and no value named client secret is sent as the `password` parameter.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F36 nit: Protocol errors call the messages `SASL CONTINUE` and `SASL FINAL`, names the PostgreSQL protocol does not use (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1202` · Confidence: high

- Problem: A user who searches the protocol documentation for the text of the error finds nothing.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1185`, `1197`, and `1201`: `SASL CONTINUE message received out of order.`, `Unexpected SASL FINAL message received for OAuth authentication.`, `SASL FINAL message received out of order.`
  - fact: The PostgreSQL protocol names these messages AuthenticationSASLContinue and AuthenticationSASLFinal. The change uses those names itself: the Javadoc at `OAuthAuthenticator.java:79` says `AuthenticationSASLContinue message payload`.
  - fact: Neither spelling, `SASL CONTINUE` or `SASL FINAL`, occurs in the repository at the base revision.
- Proposed solution: Use the protocol's names: `AuthenticationSASLContinue message received out of order.`, `Unexpected AuthenticationSASLFinal message received for OAuth authentication.`, and `AuthenticationSASLFinal message received out of order.`
- Retest: The three messages name AuthenticationSASLContinue and AuthenticationSASLFinal.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F39 nit: Test names in `OAuthAuthenticatorTest` give the setup but not the expected outcome (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:108-120` · Confidence: high

- Problem: `unencryptedWithEncryptionRequirement` expects a rejection and `unencryptedWithoutEncryptionRequirement` a warning, but a failure report shows only the setup. The reader has to open the file to learn what broke.
- Evidence:
  - fact: All six names have this form, for example `tlsWithEncryptionRequirement` and `gssWithoutEncryptionRequirement`. `BuildTokenMessageTest` has the same gap in `validToken`, `nullToken`, and `emptyToken`.
  - fact: The neighbor `ScramAuthenticatorChannelBindingTest` names the outcome: `requireRejectsConnectionWithoutSsl`.
- Proposed solution: Name the outcome, for example `unencryptedConnectionIsRejectedByDefault`, `unencryptedConnectionIsAllowedWithAWarning`, and `validTokenIsSentAsBearer`. The null-token and empty-token cases need new names only if the driver keeps those inputs.
- Retest: Each test name in the two classes states the scenario and the expected outcome.

### F40 nit: The log assertions report a count or `false`, not the records that were logged (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:79` · Confidence: high

- Problem: When a driver change logs something unexpected, the report says `expected: <0> but was: <1>` and the reader has to rerun the test to see the message.
- Evidence:
  - fact: Four tests in `OAuthAuthenticatorTest` and the rejection test compare `logHandler.records.size()` with 0. `OAuthTest.unencryptedConnectionAllowed` uses `assertFalse(....isEmpty(), ...)`.
- Proposed solution: Compare the list of logged messages with the expected list, so that a failure prints the messages.
- Retest: When the constructor logs an extra record over TLS, the failure report shows its message.

### F41 nit: "Some tests use their own props and are excluded with TLS" does not explain the condition below it (comments)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:468-469` · Confidence: high

- Evidence:
  - fact: The condition sets `oauthAllowUnencryptedConnection=true` only where the caller has not set the property. It does not look at TLS and excludes no test.
- Suggestion:

  ```java
      // Most tests connect without TLS, so let OAuth work without TLS,
      // unless the test sets the property itself.
  ```

- Retest: The comment states that a value the caller set is kept.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F42 nit: `configureOAuthIfNeeded` and `addOAuthProperties` repeat the same checks and the same eight settings (simplicity)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:417-439` · Confidence: high

- Problem: A property added to one of them, or a changed test default, has to be added to the other by hand.
- Evidence:
  - fact: `TestUtil.java:417-439` and `TestUtil.java:444-474` both skip a caller that has a token or a provider, skip a non-default user, and set the provider, issuer, client id, client secret, username, scope, and both allow flags.
  - fact: `BaseDataSource.setProperty(PGProperty, String)` is public and sets any of these from a string.
  - fact: They differ in one point: `addOAuthProperties` keeps a value of `oauthAllowUnencryptedConnection` that the caller set, and `configureOAuthIfNeeded` overwrites it.
- Proposed solution: Keep the eight values in one `Map<PGProperty, String>` that `addOAuthProperties` copies into the `Properties` and `configureOAuthIfNeeded` passes to `setProperty`.
- Retest: Each OAuth test setting is listed once in `TestUtil`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Class C2: Tests do not compare messages that go through `GT.tr`

Root cause: The tests treat a localized message as either fixed English or not comparable, instead of comparing it with `GT.tr` of the expected text.

### F29 minor: `requireAuthForbidsOAuth` and `unencryptedConnectionRejected` pass for any refusal, because they assert only SQL state 08004 (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:167-180` · Confidence: high

- Problem: The driver uses 08004 for at least four different refusals before it sends the token. Against a server without TLS, `requireAuthForbidsOAuth` passes even if `requireAuth` is ignored, since it does not set `oauthAllowUnencryptedConnection` and the encryption check then refuses the connection.
- Evidence:
  - fact: Against a stub server that offers OAUTHBEARER, `requireAuth=!oauth`, an unencrypted connection, a missing OAuth configuration, and an empty provider token all give SQL state 08004, each with its own message.
  - fact: The comment at line 178 gives the reason for checking only the state: "the message is localized via GT.tr and varies by JVM locale". `ScramTest.invalidPasswords` solves this with `assertEquals(GT.tr(expectedMessage), e.getMessage())`.
  - fact: `docker/bin/postgres-server` accepts `SSL=no` together with `OAUTH=yes`, so a local run without TLS is possible; CI pairs OAuth with `ssl: yes`.
- Proposed solution: Compare the message with `GT.tr(...)` of the expected text in both tests, and set `oauthAllowUnencryptedConnection=true` in `requireAuthForbidsOAuth` so that only `requireAuth` can refuse it.
- Retest: `requireAuthForbidsOAuth` fails when `requireAuth=!oauth` is ignored, over TLS and without it, and when the refusal gives the generic mechanism message. `unencryptedConnectionRejected` fails when the refusal has a reason other than encryption.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F30 minor: `channelBindingIncompatibleWithOAuth` compares a localized message with English text, so it breaks once the message is translated (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197-200` · Confidence: high

- Problem: The build runs tests in the Turkish locale by default, and CI picks random locales. `OAuthAuthenticatorTest` has the same assertion for the encryption error.
- Evidence:
  - fact: The driver builds the message with `GT.tr("Channel binding is not supported for OAuth authentication.")`; the test asserts the English literal.
  - fact: `build-logic.test-base.gradle.kts` sets `passProperty("user.language", "TR")`, and `translation/messages_tr.java` exists. The test passes now only because the new messages have no translations yet.
  - fact: `OAuthAuthenticatorTest.java`:115 asserts the English text of another `GT.tr` message. `OAuthTest.java`:178 itself says that the message "varies by JVM locale".
- Proposed solution: Wrap the expected text in `GT.tr(...)` in both tests, as `ScramTest.invalidPasswords` does.
- Retest: Both assertions hold when the message has a translation for the locale the test runs in, and still fail for a different message.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Class C3: The error result of a rejected token is logged as received

Root cause: `handleAuthenticationSASLContinue` takes whatever text the server sends, writes it to the log, and then drops it, so it is neither checked and escaped nor available to the exception.

### F8 minor: The driver logs the server's OAuth error text at `WARNING` unescaped, at any length and any number of times, so an unauthenticated server can forge and flood log records (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87` · Confidence: high

- Problem: The text comes from a peer that has not proved its identity, and `WARNING` is visible with the default logging configuration. The driver also buffers the whole text in memory first. A declared message length below 8 is not rejected either: the user sees an internal error that asks for a bug report.
- Evidence:
  - fact: `String json = pgStream.receiveString(length);` and `LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json);` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:83)
  - fact: Run: a server that answered the token with `{}\nDec 26, 2026 1:00:00 PM app.Login\nINFO: forged` produced a separate, genuine-looking `INFO: forged` record in the `java.util.logging` console output.
  - fact: Run: `\r` and an ANSI escape sequence in the text reach the log record as raw characters too.
  - fact: Run: an 8 MiB text produced one `WARNING` record of 8388644 characters.
  - fact: Run: three error results in a row produced three `WARNING` records. `doAuthentication` calls `handleAuthenticationSASLContinue` for each AuthenticationSASLContinue it receives (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1176-1178) and keeps no state that would reject a second one.
  - fact: Run: a declared message length of 4 or 0 makes `length` negative (`msgLen - 4 - 4`). `receiveString` throws `StringIndexOutOfBoundsException`, and the user gets SQL state 99999, `Something unusual has occurred to cause the driver to fail. Please report this exception.`
  - inference: The SCRAM branch and the ErrorResponse branch pass such a length on unchecked in the same way, and did so at the base.
- Reproducer:

  ```text
  // AuthenticationSASLContinue body: {}\nDec 26, 2026 1:00:00 PM app.Login\nINFO: forged
  // current log:
  WARNING: Server rejected OAuth bearer token: {}
  Dec 26, 2026 1:00:00 PM app.Login
  INFO: forged
  // expected: wherever the text is reported, it is on one line with its line breaks escaped
  ```

- Proposed solution: In `handleAuthenticationSASLContinue`, before reading the text, reject a length that is negative or above a fixed limit of a few KiB, and reject a second error result, each as `PSQLState.PROTOCOL_VIOLATION`. For a declared length of 4 the user sees `The server sent an AuthenticationSASLContinue message with an invalid length: 4.`, and for a second result `AuthenticationSASLContinue message received out of order.` A limit per message alone does not bound what one connection can write. Escape control characters once, when the text is received, so that the exception and the protocol trace that F9 asks for both use the escaped text.
- Retest: An error result that contains `\n`, and one that contains `\r` or an ANSI escape sequence, each reach a log record or an exception message on one line with the control characters escaped. An 8 MiB result is rejected or truncated. A second error result on the same connection fails with `PROTOCOL_VIOLATION` and writes no further `WARNING` record. A declared message length of 4, and one of 0, each fail with `PROTOCOL_VIOLATION`, not with SQL state 99999.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F9 minor: The server's reason for rejecting a token goes to a `WARNING` log record and is missing from the exception (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87` · Confidence: high

- Problem: The caller receives only a generic failure, or, when the server closes the connection after the error result, only `The connection attempt failed.` The scope and the discovery URL that the server asks for reach only someone who also reads the driver's log. Each rejected attempt, such as each retry of a connection pool, writes at least one more warning beside the exception.
- Evidence:
  - fact: Run against a stub server that rejects the token. Exception: `FATAL: OAuth bearer authentication failed for user "u"`. Log: `WARNING: Server rejected OAuth bearer token: {"status":"invalid_token","openid-configuration":"https://issuer/.well-known/openid-configuration","scope":"pgjdbc"}`.
  - fact: `handleAuthenticationSASLContinue` drops `json` after logging it. The `ERROR_RESPONSE` branch of `doAuthentication` then throws a `PSQLException` built only from the server's error message.
  - fact: `doAuthentication` logs a server error it is about to throw at `FINEST`: `LOGGER.log(Level.FINEST, " <=BE ErrorMessage({0})", errorMsg)`.
  - fact: Run: a server that sends the error result and closes the connection without an ErrorResponse. Exception: `The connection attempt failed.` (SQL state 08001), caused by `java.io.EOFException`. The error result is only in the log.
  - fact: Run: `sslmode=prefer` with `oauthAllowUnencryptedConnection=true` and a rejection with SQL state 28000. `openConnectionImpl` retries without TLS, so one `getConnection` call writes two warnings; the second attempt's exception is a suppressed exception of the first.
  - fact: `OAuthTest.invalidToken` compares the whole `ex.getMessage()` with `FATAL: OAuth bearer authentication failed for user "..."` (pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:148), so a fix that appends the error result to the message breaks it.
  - fact: Run: when `loginTimeout` expires while the driver waits after the error result, `Driver` throws a new `Connection attempt timed out.` on the calling thread, without a cause.
- Proposed solution: Keep the error result in the authenticator and attach it to whatever exception ends `doAuthentication` after it: the ErrorResponse, a closed connection, a read timeout, or a protocol violation. Attach it as the cause, or as a suppressed exception where the exception already has a cause, and leave the message as it is. After an ErrorResponse the user then sees `FATAL: OAuth bearer authentication failed for user "u"`, caused by `Server rejected the OAuth bearer token: {"status":"invalid_token","openid-configuration":"https://issuer/.well-known/openid-configuration","scope":"pgjdbc"}`. After a closed connection, `The connection attempt failed.` is caused by the `EOFException`, which is caused by that same text. Lower the log record to the `FINEST` protocol trace. Use the checked and escaped text of F8 in both places. An attempt that `loginTimeout` abandons fails on another thread and does not carry the result; there only the trace has it.
- Retest: With a server that answers a token with an error result of ordinary size, the thrown exception, its causes, or its suppressed exceptions contain the error result, and the driver writes no `WARNING` record for the same failure, both when an ErrorResponse follows and when the server closes the connection instead. With `sslmode=prefer`, `oauthAllowUnencryptedConnection=true`, and a rejection with SQL state 28000 on both attempts, the results of both attempts are in the exception. `getMessage()` for the ErrorResponse stays the server's text.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C4: OAuth errors do not name the setting to change

Root cause: The messages state the protocol condition without the property or class that caused it.

### F10 minor: The error for a server that offers only OAUTHBEARER does not say that OAuth is not configured or which property to set (naive-reader, telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: This is what a user sees on the first connection to a server with an `oauth` rule. The text suggests that the driver may lack OAuth support, although only a property is missing.
- Evidence:
  - fact: Run against a stub server that offers only `OAUTHBEARER`, with no OAuth property set: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
  - fact: `oauthOffered` is false when the server offers `OAUTHBEARER` and no token source is configured (`ConnectionFactoryImpl.java:1085-1086`), so this case ends in the same branch as an unknown mechanism.
  - fact: The SCRAM counterpart names the missing input: `The server requested SCRAM-based authentication, but no password was provided.`
- Proposed solution: When OAUTHBEARER is offered, no token source is configured, and `requireAuth` allows OAuth, throw: `The server requested OAuth authentication (OAUTHBEARER), but no OAuth token is configured. Set oauthToken or oauthTokenProviderClassName.` Where `requireAuth` forbids OAuth, report `Authentication method is not allowed by requireAuth` instead, because a token would not help. For a server that offers only an unknown mechanism `X`: `The server requested SASL authentication with mechanisms [X], but the driver supports none of them.`
- Retest: A connection with no OAuth property to a server that offers only `OAUTHBEARER` fails with a message that names `oauthToken` and `oauthTokenProviderClassName`; with `requireAuth=scram-sha-256` as well, the message names `requireAuth`. A server that offers only an unknown mechanism gets a message that does not suggest OAuth.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F11 minor: The errors for a malformed token, an empty provider result, and `channelBinding=require` do not name the property or class that has to change (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:133-137` · Confidence: high

- Problem: A user who holds only the text of `Invalid OAuth bearer token format` cannot tell whether the token came from `oauthToken` or from a provider, or that a trailing newline from a token file is enough to cause it.
- Evidence:
  - fact: `OAuthAuthenticator.java:135`: `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.` Run with `oauthToken="abc\n"`.
  - fact: `ConnectionFactoryImpl.java:389`: `OAuth token provider returned no token`, although `providerClassName` is in scope and the load error a few lines above prints it.
  - fact: `ConnectionFactoryImpl.java:1095`: `Channel binding is not supported for OAuth authentication.` It does not name `channelBinding=require`, the setting that triggers it.
  - fact: Run with a non-UTF-8 console, the first message prints `§` as `?`: `See RFC 6750 ?2.1 for details.`
- Proposed solution: Name the source, never the token:
  - `Invalid OAuth bearer token in oauthToken: a token may contain only letters, digits, and the characters - . _ ~ + /, optionally followed by = characters (RFC 6750 section 2.1).`
  - `Invalid OAuth bearer token returned by com.example.MyProvider: a token may contain only letters, digits, and the characters - . _ ~ + /, optionally followed by = characters (RFC 6750 section 2.1).`
  - `OAuth token provider com.example.MyProvider returned no token.`
  - `Channel binding is not supported for OAuth authentication, but channelBinding=require is set. Set channelBinding to prefer or disable to use OAuth.`
- Retest: The malformed-token message names `oauthToken` or the provider class, the empty-result message names the provider class, and the channel binding message names `channelBinding`. All contain only ASCII characters, and none contains the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C5: Leftovers of an OAuth discovery flow that the driver does not have

Root cause: Code and comments were written for a discovery exchange that the change does not implement.

### F15 minor: The null-token path for future discovery is unreachable, and it would not work as its comments say (comments, simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1126` · Confidence: high

- Problem: A maintainer who adds discovery on the strength of the comments makes `resolveOAuthToken` return null. The driver then sends nothing and waits for a server that waits for the client.
- Evidence:
  - fact: The comment at `ConnectionFactoryImpl.java:1103-1105` says: `For now oauthToken is always non-null.` and `Following code already has support for that, even though it's not used yet.`
  - fact: The branch is entered only when `isOAuthConfigured(info)` is true. `resolveOAuthToken` then returns a non-empty token or throws, so its `return null` is never reached.
  - fact: With `oauthToken == null`, `handleAuthenticationSASL` is skipped, so no SASLInitialResponse is sent. Discovery needs one with an empty token.
  - fact: Only `BuildTokenMessageTest.nullToken` and `emptyToken` reach the null and empty cases in `OAuthAuthenticator.buildTokenMessage`.
  - fact: The second `setFinishedAuthenticationRequests()` call, in the `AUTH_REQ_SASL_CONTINUE` branch, exists only for this flow, since the first call has already run once a token was sent.
  - fact: The comment at `ConnectionFactoryImpl.java:1120-1124` repeats the claim: "If token was empty, then server will send discovery information".
- Proposed solution: Make `resolveOAuthToken`, `handleAuthenticationSASL`, and `buildTokenMessage` work with a non-null token, and drop the null checks, both comments, the second `setFinishedAuthenticationRequests()` call, and the tests `nullToken` and `emptyToken`. The empty-token request can come together with discovery.
- Retest: No comment in the SASL code claims behavior for a null or empty token that the driver does not have: either the null path is gone, or a null token makes the driver send an empty-token SASLInitialResponse.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F37 nit: The comments on the OAuth error exchange call a rejected token a "failed discovery exchange" and say the method parses a payload that it only logs (comments, vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:78-93` · Confidence: high

- Problem: The exchange runs when the server rejects a token, and the driver has no discovery. The comment also leaves out that the method answers the server.
- Evidence:
  - fact: The body of `handleAuthenticationSASLContinue` reads the string, logs it at WARNING, and calls `sendDummyResponse()`. It parses nothing.
  - fact: Its own log text is "Server rejected OAuth bearer token: {0}".
- Suggestion:

  ```java
    /**
     * Handles the error result the server sends in AuthenticationSASLContinue when it rejects the
     * token (RFC 7628), and answers it so that the server can finish the exchange.
     */
    void handleAuthenticationSASLContinue(int length) throws IOException, PSQLException {
      String json = pgStream.receiveString(length);
      LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json);

      sendDummyResponse();
    }

    /**
     * Sends a SASLResponse with a single 0x01 byte, required by RFC 7628 section 3.2
     * to complete the exchange after the server has sent an error result.
     */
    void sendDummyResponse() throws IOException {
  ```

- Retest: The two comments say that the server rejected the token and that the driver answers with a 0x01 response. Neither mentions discovery or parsing.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C6: The contract between the driver and a token provider is not written down

Root cause: Neither the Javadoc nor the documentation says what the driver does, what it passes on, and what it expects of a provider.

### F18 minor: `OAuthTokenProvider` does not say how the driver creates the provider or what the token must look like (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-30` · Confidence: high

- Problem: An implementer reading "each time this method is invoked" can assume one long-lived instance and cache tokens in a field. The driver creates a new instance for every authentication attempt, so that cache never hits. The interface also leaves out the constructor it requires and the token form it accepts.
- Evidence:
  - fact: `resolveOAuthToken` calls `ObjectFactory.instantiate(OAuthTokenProvider.class, providerClassName, info, false, null)` on each call (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java, `resolveOAuthToken`).
  - fact: `ObjectFactory.instantiate` looks for a public constructor taking `Properties`, then a no-argument one.
  - fact: An empty array is rejected with "OAuth token provider returned no token", although `@return` only says "must not be null".
  - fact: `buildTokenMessage` adds `Bearer ` itself and rejects a token that does not match `[A-Za-z0-9._~+/-]+=*` (pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:40, 133-139), so a value with the prefix or a trailing newline fails.
- Proposed solution: State on the interface that the driver creates a new instance for each authentication attempt, so state shared between connections must be static or external, and that the class needs a public constructor with a `Properties` argument or none. State in `@return` that the token is the bare access token, not empty, without the `Bearer ` prefix.
- Retest: A reader of the interface alone can say when an instance is created, which constructors are accepted, and that an empty or prefixed token is refused.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F19 minor: `OAuthTokenRequest` says a field is null when "not yet known", but it is null when the connection property is not set (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15` · Confidence: high

- Problem: A provider author may wait for a later call that fills the field in, and cannot learn from the type which property supplies each value or that `getUsername()` is not the database user.
- Evidence:
  - fact: Every field is copied from one property: `oauthUsername`, `oauthIssuer`, `oauthClientId`, `oauthClientSecret`, `oauthScope` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java, `resolveOAuthToken`). Nothing fills a field later, and `username` does not fall back to `user`.
  - fact: pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:24-26 repeats "Individual fields may be null when not yet known".
- Proposed solution: Say that each field holds the value of the matching `oauth*` connection property and is null when that property is unset, and name the property in each getter. Use the same wording in the `@param request` of `getToken`.
- Retest: The class comment and the `@param request` tag state that null means the property is unset, and `getUsername()` says where its value comes from.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F20 minor: `getToken` runs inside the server's authentication timeout and the driver's `connectTimeout` deadline, and nothing documents either limit (reliability)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-30` · Confidence: medium

- Problem: A provider that waits for a user, such as a device or browser login, or for a slow identity provider can outlast the server, which closes the connection before the token arrives. With several hosts, the time spent in the provider also uses up the connect budget of the next host. The user sees a connection failure, not a token timeout.
- Evidence:
  - fact: `resolveOAuthToken` is called after the server has sent AuthenticationSASL, on the open connection (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107).
  - fact: `openConnectionImpl` takes `startNanos` once for all hosts, and `remainingConnectTimeout` returns 1 ms once `connectTimeout` (10 seconds by default) has elapsed, so a provider call of over 10 seconds that ends in a failure leaves the next host 1 ms to connect.
  - inference: PostgreSQL's `authentication_timeout` limits the whole authentication and defaults to 1 minute. This is from its documentation and was not run here. https://www.postgresql.org/docs/18/runtime-config-connection.html
- Proposed solution: State on `getToken`, and beside `oauthTokenProviderClassName` in use.md, that the call must finish well within the server's `authentication_timeout`, that `connectTimeout` covers the call when the driver tries further hosts, and that `loginTimeout` interrupts it. Tell implementers to set their own network timeouts and to obtain interactive tokens before connecting.
- Retest: The `getToken` contract names the server-side limit and the driver timeouts that apply while it runs.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F21 minor: The `PGProperty` text for the client ID, secret, scope, and username reads as if the driver requests the token (naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:503-509` · Confidence: high

- Problem: A user who sets `oauthClientId` and `oauthClientSecret` without a provider class expects a client-credentials request. The driver ignores the values, and authentication fails. The descriptions are also what `DriverPropertyInfo` shows in database tools.
- Evidence:
  - fact: `OAUTH_CLIENT_ID` says "The OAuth client ID to use for the token request" with the description "OAuth client ID."; `OAUTH_CLIENT_SECRET`, `OAUTH_SCOPE`, and `OAUTH_USERNAME` use the same form.
  - fact: The values are only passed to the `oauthTokenProviderClassName` implementation, as docs/content/documentation/use.md:562-572 says.
- Proposed solution: Say in the comment and the description of these properties, and of `oauthIssuer`, that the value is passed to the class named by `oauthTokenProviderClassName` and that the driver makes no token request itself.
- Retest: The descriptions of `oauthClientId`, `oauthClientSecret`, `oauthScope`, `oauthUsername`, and `oauthIssuer` each say that the value goes to the token provider.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F22 minor: The OAuth entries do not say when the driver uses OAuth or what a token provider class must look like (docs-pages)

`docs/content/documentation/use.md:544-550` · Confidence: high

- Problem: A user cannot tell from the page that OAuth also takes precedence over SCRAM, that `channelBinding=require` makes it fail, or which constructor their provider class needs.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1085-1090` uses OAuth only when the server offers `OAUTHBEARER`, a token or a provider is configured, and `requireAuth` allows it. That branch comes before SCRAM.
  - fact: With `channelBinding=require` the same branch throws `Channel binding is not supported for OAuth authentication.` (run against a stub server).
  - fact: `ObjectFactory.instantiate(OAuthTokenProvider.class, providerClassName, info, false, null)` requires a public constructor that takes `java.util.Properties`, or a public no-argument one. Neither `use.md` nor the Javadoc of `OAuthTokenProvider` states this.
  - fact: The driver calls the provider on every connection attempt that reaches OAuth and wipes the returned array; only the Javadoc says so.
- Proposed solution: State in the `oauthToken` entry when OAuth is chosen and that it cannot be combined with `channelBinding=require`. State in the `oauthTokenProviderClassName` entry the accepted constructors and that `getToken` runs for each connection attempt and returns a new array, or link to a short provider example.
- Retest: The page answers three questions: which server and driver settings make the driver use OAuth, what `channelBinding=require` does with it, and which constructor a provider class needs.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F38 nit: The `oauthUsername` entry does not say how the property relates to the database `user` (docs-pages)

`docs/content/documentation/use.md:571-572` · Confidence: high

- Problem: A reader can take it for the role to connect as, or expect it to default to `user`.
- Evidence:
  - fact: `use.md:572`: `OAuth username, passed to the oauthTokenProviderClassName implementation.` (code formatting dropped)
  - fact: `resolveOAuthToken` passes `PGProperty.OAUTH_USERNAME.getOrDefault(info)`, whose default is `null`; it never reads `PGProperty.USER`.
- Proposed solution: Say that it names the account at the OAuth issuer, that it does not change the database `user`, and that it does not default to `user`.
- Retest: The entry distinguishes `oauthUsername` from `user` and states what the provider receives when it is unset.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

## Class C7: Lists that repeat the changed properties and switches were not updated

Root cause: The change adds an authentication method, a server variable, and test switches in one place each, and leaves the other copies as they were.

### F24 minor: README.md still lists the `requireAuth` methods without `oauth` and has none of the new OAuth properties (change-reach, docs-pages)

`README.md:160` (outside the diff) · Confidence: high

- Problem: The README is a second reference for connection properties beside use.md, and its `requireAuth` row now contradicts both the code and use.md.
- Evidence:
  - fact: README.md:160: "Supported: password, md5, gss, sspi, scram-sha-256, none."
  - fact: `PGProperty.REQUIRE_AUTH` and docs/content/documentation/use.md:535 both list `oauth`.
  - fact: README.md:161 lists `authenticationPluginClassName`, the password counterpart of `oauthTokenProviderClassName`. The table already lacks some older properties, such as `scramMaxIterations`.
- Proposed solution: Add `oauth` to the `requireAuth` row, and a row for each new property: name, type, default, and one sentence.
- Retest: The README `requireAuth` row lists the same methods as `AuthMethod.fromString`, and the table has a row for every `oauth*` constant of `PGProperty` or leads the reader to the page that lists them.

### F25 minor: TESTING.md does not list the `OAUTH` variable or say how to run the OAuth tests, which are skipped unless `enable_oauth_tests` is set (change-reach, docs-pages)

`TESTING.md:56-61` (outside the diff) · Confidence: high

- Problem: A contributor who follows the guide gets a green run in which every test of `OAuthTest` was skipped.
- Evidence:
  - fact: TESTING.md:53-61 copies the variable list from the header of docker/bin/postgres-server, to which the change adds `OAUTH` and an example.
  - fact: TESTING.md has sections for SSL and SCRAM tests; a search for `oauth` in the file finds nothing.
  - fact: `TestUtil.java:313`: `assumeTrue(Boolean.parseBoolean(System.getProperty("enable_oauth_tests")));` gives no skip message, and neither `TESTING.md` nor `docker/postgres-server/README.md` mentions the property.
- Proposed solution: Add `OAUTH` to the variable list and an OAuth section beside the SCRAM one: PostgreSQL 18 or later, `PGV=18 OAUTH=yes docker/bin/postgres-server`, and `-Denable_oauth_tests=true` on the Gradle command line.
- Retest: TESTING.md names the `OAUTH` variable and the `enable_oauth_tests` property, with the commands that start the server and run `OAuthTest` without a skip.

### F26 minor: `authMode` is missing from the properties Gradle passes to the test JVM, so `-DauthMode=oauth` has no effect locally (change-reach)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: The change adds two test switches and forwards one. A developer who reproduces the CI `all` mode with `./gradlew test -Denable_oauth_tests=true -DauthMode=oauth` gets the default mode without a hint.
- Evidence:
  - fact: The list contains `enable_oauth_tests` and not `authMode`. A search of the build files finds no other place that forwards it.
  - fact: `TestUtil.isOAuthMode()` and `DataSourceFactoryTest` read the system property `authMode`.
  - fact: CI passes both through `_JAVA_OPTIONS` (`extraJvmArgs`), which reaches every JVM, so CI does not show the gap.
  - fact: Run: `./gradlew -DauthMode=oauth -Denable_oauth_tests=true :postgresql:test` with a test that prints both properties gives `authMode=null` and `enable_oauth_tests=true`; with the suggested line it gives `authMode=oauth`.
- Suggestion:

  ```text
          "enable_oauth_tests", "authMode")) {
  ```

- Retest: A test task started with `-DauthMode=oauth` on the Gradle command line has `System.getProperty("authMode")` equal to `oauth` in the test JVM.

## Needed to complete the review

- Does the OAuth login path work against a real PostgreSQL 18 server with Keycloak? OAuthTest and the oauth=all mode need a server and Docker, so they were only read; a failure there could be a new major finding.
- Does the CI matrix generator produce the intended OAuth jobs? The package @vlsi/github-actions-random-matrix is not installed, so matrix.mjs could not run; an unsatisfiable constraint would leave the OAuth tests out of CI.
