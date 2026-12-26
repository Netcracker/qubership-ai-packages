# Review ledger: feat: add OAuth Bearer authentication support

/var/tmp/eval-247/tmp/tmp.Fm3t1dRlH8/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/workspace · revision 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

Result: REQUEST_CHANGES (2 major, 37 minor, 8 nit)
Axes run: security (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 1602 lines (0%), scanned only: 42, shards/unread.md; not in the read-gap pass), naive-reader (group-1, profile medium), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), reliability (group-1, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md), architecture (group-2, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass, nothing unread), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 814 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass, nothing unread), problem-fit (group-2, profile medium), measurements (diff coverage and mutation of :postgresql with the tests that need no PostgreSQL server, the two mockito test classes included: 67 of 203 changed lines executed; 32 mutants killed, 25 survived, 121 not reached (measure/README.md)), family-sweep (FAM1 (authentication outcome at AuthenticationOk), root-cause finding F3); skipped: performance (the changed code runs once per connection, on no per-request or per-item path), concurrency-lifecycle (the change adds no thread, lock, shared state, or resource ownership), result-fidelity (the change computes no value users read as a result), formats (the change defines no hand-written format), helm-charts (no Helm chart changed), agent-instructions (no agent instruction or decision record changed); failed: none

## Findings without a class

### F1 major: The driver sends the bearer token to any TLS server, because the encryption check accepts a connection whose certificate was never validated (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53-63` · Confidence: high

- Problem: With `sslmode=prefer` (the default) or `require`, someone who can intercept the connection answers with a self-signed certificate, asks for `OAUTHBEARER`, and receives a token they can replay against the real server until it expires. The user has not weakened any option and sees no warning. SCRAM does not hand over a reusable credential in the same position.
- Evidence:
  - fact: `OAuthAuthenticator.java:55` tests only `pgStream.getSocket() instanceof SSLSocket || pgStream.isGssEncrypted()`.
  - fact: `docs/content/documentation/use.md:152`: "`require` , `allow` and `prefer` all default to a non-validating SSL factory and do not check the validity of the certificate or the host name."
  - fact: Run against a fake TLS server with a self-signed certificate, once with the default `sslmode` and once with `sslmode=require`: both times the server received `n,,.auth=Bearer SECRET..`, the driver logged no warning, and `getConnection` returned a connection.
  - fact: The `oauthToken` and `oauthAllowUnencryptedConnection` entries (`use.md:544-546`, `574-577`) do not mention certificate validation.
  - inference: RFC 6750 also asks clients to validate the server's certificate chain before they send a bearer token. Its text was not available to check here.
- Reproducer:

  ```java
  // The server at `port` presents a self-signed certificate and requests OAUTHBEARER.
  Properties props = new Properties();
  props.setProperty("user", "u");
  props.setProperty("oauthToken", "SECRET");
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + port + "/db", props);
  // current:  the server receives "n,,\u0001auth=Bearer SECRET\u0001\u0001"
  // expected: PSQLException before the token is sent
  ```

- Proposed solution: The check decides whether the channel is encrypted. It should also decide whether the server at the other end was authenticated, and without an explicit opt-out refuse to send the token over TLS that does not validate the certificate. The type of the socket does not show this, so the TLS verification setting has to reach the authenticator, including the case of a custom `sslfactory` that validates. Document the `sslmode` that OAuth then needs, since `prefer` and `require` stop working for it without the opt-out.
- Retest: Against a TLS server with an untrusted certificate and with no opt-out set, both the default `sslmode` and `sslmode=require` fail before any token bytes are sent and before the token provider is called. `sslmode=verify-full` with a trusted certificate still authenticates.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F2 major: A `DataSource` puts `oauthToken` and `oauthClientSecret` in the JDBC URL, so `DatabaseMetaData.getURL()` and the driver's log reveal them (security,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572-1577` · Confidence: high

- Problem: Any code that holds a connection, and any pool or monitoring agent that records its URL as a label, gets the login token and the client secret in clear text. The `password` of the same `DataSource` does not leak this way.
- Evidence:
  - fact: The setter stores the token in `properties`, and `getUrl()` appends every present `PGProperty` to the query string (`BaseDataSource.java:1487-1497`). `getConnection` passes `user` and `password` separately (`BaseDataSource.java:99`).
  - fact: `PgConnection.getURL()` returns that URL, and `PgDatabaseMetaData.getURL()` returns `connection.getURL()` (`PgDatabaseMetaData.java:121-122`).
  - fact: The URL is also logged at `FINE` by `BaseDataSource.java:101-107` and by `Driver.java:294` (`Connecting with URL: {0}`).
  - fact: `sslpassword` already takes the same path at the merge base. The change adds two login credentials to it.
- Reproducer:

  ```java
  PGSimpleDataSource ds = new PGSimpleDataSource();
  ds.setPassword("PW");
  ds.setOAuthToken("SECRET-TOKEN");
  ds.setOAuthClientSecret("CLIENT-SECRET");
  ds.getUrl();
  // current:  jdbc:postgresql://localhost/?oauthClientSecret=CLIENT-SECRET&oauthToken=SECRET-TOKEN
  // expected: neither secret appears, as "PW" does not
  ```

- Proposed solution: Treat both properties as `password` is treated: leave them out of the URL that `getUrl()` builds, and have `getConnection` pass them to the driver through `Properties`.
- Retest: For a `DataSource` with a token and a client secret set, neither value appears in `getUrl()`, in `getMetaData().getURL()` of its connection, or in `FINE` log records, and the connection still authenticates with the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F5 minor: With `sslmode=allow`, OAuth always fails on the plaintext attempt and the driver never retries over TLS (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: This happens when the server's `pg_hba.conf` accepts the plaintext connection and asks for OAuth, as a `host ... oauth` rule does. The server may well support TLS, but the only advice in the error is to set `oauthAllowUnencryptedConnection=true`, which sends the token in clear text.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:451-466`: in `ALLOW` mode the driver retries with TLS only for `INVALID_AUTHORIZATION_SPECIFICATION` (28000) or for an `IOException`. The new check throws `CONNECTION_REJECTED` (08004), so neither branch matches.
  - fact: Run against a fake server that supports TLS and offers `OAUTHBEARER`: the driver opened one connection, which began with a StartupMessage and not an SSLRequest, and then threw "OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) ..." with no suppressed exception from a second attempt.
- Reproducer:

  ```java
  // The server has ssl=on and "host all all all oauth ..." in pg_hba.conf
  props.setProperty("sslmode", "allow");
  props.setProperty("oauthToken", token);
  DriverManager.getConnection(url, props);
  // current:  PSQLException "OAUTHBEARER authentication requires an encrypted connection", one connection attempt
  // expected: a second attempt over TLS
  ```

- Proposed solution: In `ALLOW` mode, treat the driver's own refusal to send a token in clear text as a reason to try TLS, as a server's rejection of the plaintext connection already is. The check runs before the token provider is called, so the retry requests no second token. The retry does not validate the certificate, so where the fix of F1 refuses such a connection, OAuth cannot work with `sslmode=allow` without an opt-out, and the error has to name `sslmode` as the setting to change.
- Retest: With `sslmode=allow`, no opt-out, and a TLS-capable server that offers OAUTHBEARER on a plaintext connection, the driver either authenticates over a second connection that starts with an SSLRequest, or fails with an error that names `sslmode` as the setting to change. The same holds with `oauthTokenProviderClassName` instead of `oauthToken`. No token is sent on the plaintext connection.

### F6 minor, pre-existing: `readMechanisms` ignores the message length, so a server can make the driver read and store mechanism names until the heap is exhausted (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250-1257` · Confidence: high

- Problem: The loop ends only when the server sends an empty string, whatever length the `AuthenticationSASL` message declares. An empty list runs into the next message. The same missing check lets `AuthenticationSASLContinue` pass a negative length to `receiveString`.
- Evidence:
  - fact: `AUTH_REQ_SASL` calls `readMechanisms(pgStream)` without `msgLen` (`ConnectionFactoryImpl.java:1083`).
  - fact: Run against a fake server that declares 23 bytes and sends 2 MiB of one-letter names followed by `OAUTHBEARER`: the driver read all of them and sent the token. With an endless list, an earlier run ended in `java.lang.OutOfMemoryError: Java heap space` after about 60 MiB.
  - fact: Run with an empty list followed by `AuthenticationOk`: the driver reports `mechanisms [, R]`. The `mechanisms.isEmpty()` check at line 1259 can never be true, since the `do` loop always adds one entry.
  - fact: Run with an `AuthenticationSASLContinue` that declares a length of 4: `StringIndexOutOfBoundsException: Range [9, 9 + -4) out of bounds for length 8192`, reported as "Something unusual has occurred to cause the driver to fail".
  - fact: The same loop is in `ScramAuthenticator.advertisedMechanisms` at the merge base, and `AUTH_REQ_SASL_CONTINUE` passed `msgLen - 4 - 4` unchecked there too.
  - fact: Other reads before authentication are unbounded as well: `receiveErrorString(elen - 4)` (`ConnectionFactoryImpl.java:918`) and the option list at line 898. A hostile server therefore has other ways to fill the heap, which limits what this fix alone gains.
- Reproducer:

  ```java
  // Fake server, after the startup packet:
  out.writeByte('R');
  out.writeInt(23);   // declares 15 bytes of mechanism list
  out.writeInt(10);   // AuthenticationSASL
  for (int i = 0; i < 1_000_000; i++) {
    out.write(new byte[] {'A', 0});
  }
  out.write("OAUTHBEARER\0\0".getBytes(UTF_8));
  // current:  the driver reads the whole list and answers with the token
  // expected: PSQLException with PROTOCOL_VIOLATION after 15 bytes
  ```

- Proposed solution: Read the mechanism list from exactly the body the message declares: reject a length below 8 or above a small fixed limit, and parse the names inside that body, with a protocol error where the terminator is missing or bytes remain. Apply the same length check before `handleAuthenticationSASLContinue`.
- Retest: A mechanism list that runs past its declared length, an empty list, and an `AuthenticationSASL` or `AuthenticationSASLContinue` with a declared length below 8 or above the limit each fail with a `PSQLException` for a protocol violation, without reading past the declared length.
- Disposition: extend_scope
- Follow-up: not filed

### F7 minor: The nine new data source properties are named `OAuthToken`, `OAuthIssuer`, and so on for JavaBeans, so a lookup of the documented name `oauthToken` finds no setter (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568-1577` · Confidence: high

- Problem: Connection pools and application servers that configure a `DataSource` by bean property match the name exactly. A user who copies `oauthToken` from the documentation gets an unknown-property error or, depending on the framework, a setting that is ignored. The names become public API with the first release.
- Evidence:
  - fact: Run: `Introspector.getBeanInfo(PGSimpleDataSource.class)` lists `OAuthToken`, `OAuthTokenProviderClassName`, `OAuthIssuer`, `OAuthAllowInsecureIssuer`, `OAuthClientId`, `OAuthClientSecret`, `OAuthScope`, `OAuthUsername`, and `OAuthAllowUnencryptedConnection`, and none of the nine `oauth...` names.
  - fact: Of the other entries of `PGProperty`, only `ApplicationName`, `gsslib`, `service`, `stringtype`, `useSpnego`, and the `PG*` ones lack a bean property of the same name.
  - fact: `PGPropertyTest.dataSourceProperties` indexes the names with `String.CASE_INSENSITIVE_ORDER`, so it does not detect the difference.
  - inference: A framework that builds the setter name as `set` plus the capitalized property name looks for `setOauthToken` and finds none.
- Reproducer:

  ```java
  Arrays.stream(Introspector.getBeanInfo(PGSimpleDataSource.class).getPropertyDescriptors())
      .anyMatch(d -> d.getName().equals("oauthToken"));
  // current:  false (the property is "OAuthToken")
  // expected: true
  ```

- Proposed solution: Name the nine pairs after the connection properties: `getOauthToken`/`setOauthToken`, `getOauthIssuer`/`setOauthIssuer`, and so on. `TestUtil` calls the setters.
- Retest: For each `PGProperty` whose name starts with `oauth`, including `oauthToken` and `oauthAllowUnencryptedConnection`, `Introspector.getBeanInfo(PGSimpleDataSource.class)` has a property of exactly that name with a getter and a setter.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F8 minor: When the token provider fails, the driver marks the database host as failed and calls the provider again for the next host (reliability)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:386-391` · Confidence: high

- Problem: With a multi-host URL, an identity provider outage takes the provider's timeout once per host before the caller sees the error, and records healthy databases as `ConnectFail` in the host cache of the JVM for `hostRecheckSeconds`. A provider class that cannot be loaded and a rejected issuer URL take the same path.
- Evidence:
  - fact: The exception reaches `catch (SQLException se)` in `openConnectionImpl` (`ConnectionFactoryImpl.java:520-529`), which calls `reportHostStatus(hostSpec, HostStatus.ConnectFail)` and continues while `hostIter.hasNext()`.
  - fact: Run with two fake servers and the provider below: one `getConnection` call took 6076 ms, called the provider twice, contacted both servers, and left both hosts as `ConnectFail`. With a provider class that does not exist, the driver also contacted both hosts.
- Reproducer:

  ```java
  // FailingProvider.getToken sleeps 3 seconds, then throws PSQLException
  p.setProperty("oauthTokenProviderClassName", FailingProvider.class.getName());

  // port1 and port2: fake servers that answer the startup packet with AuthenticationSASL [OAUTHBEARER]
  DriverManager.getConnection("jdbc:postgresql://127.0.0.1:" + port1 + ",127.0.0.1:" + port2 + "/db", p);
  // current:  2 getToken calls, about 6 seconds, both hosts recorded as ConnectFail
  // expected: 1 getToken call, about 3 seconds, no host recorded as ConnectFail
  ```

- Proposed solution: Treat a failure to obtain a token as a failure of the connection attempt, not of the host: throw it without updating the host status or trying the next host.
- Retest: With two hosts that offer OAUTHBEARER and a provider whose `getToken` throws, one `getConnection` call invokes the provider once and records neither host as `ConnectFail`. A provider class that does not exist also contacts one host only and records none as `ConnectFail`.

### F16 minor: When the server offers only OAUTHBEARER and no token is configured, the error does not name the properties to set (naive-reader,telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167-1171` · Confidence: high

- Problem: This is the first error a user meets after the server switches to OAuth. It leaves open whether the driver lacks the mechanism or a setting is missing, although the driver knows which.
- Evidence:
  - fact: Run against a fake server that offers OAUTHBEARER, with only `user` set, and again with `requireAuth=oauth` and `requireAuth=!oauth`; all three print: `The server requested SASL authentication with mechanisms [OAUTHBEARER], but none of them configured or supported by the driver.`
  - fact: `ConnectionFactoryImpl.java:1085-1086` makes `oauthOffered` false both when the server does not offer OAUTHBEARER and when `isOAuthConfigured(info)` is false.
  - fact: The SCRAM branch names its cause: `The server requested SCRAM-based authentication, but no password was provided.`
- Proposed solution: Where the server offers OAUTHBEARER, `requireAuth` does not forbid OAuth, and neither property is set, say so: `The server requested OAuth authentication (OAUTHBEARER), but neither oauthToken nor oauthTokenProviderClassName is set.` Where `requireAuth` forbids OAuth, report that instead. For the other mechanisms: `The server requested SASL authentication with mechanisms [X], but the driver supports none of them.`
- Retest: With a server that offers only OAUTHBEARER and no OAuth property set, the message names `oauthToken` and `oauthTokenProviderClassName`, with and without `requireAuth=oauth`. With `requireAuth=!oauth`, or with a server that offers only an unknown mechanism, it does not.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F17 minor: The error for an unencrypted OAuth connection offers only the override and not the fix, which is to turn on TLS (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58-63` · Confidence: high

- Problem: The default `sslmode=prefer` falls back to plaintext when the server has no SSL, so users meet this error without having chosen an unencrypted connection. Someone who acts on the text alone sends the bearer token in cleartext.
- Evidence:
  - fact: Rendered at the head: `OAUTHBEARER authentication requires an encrypted connection (TLS or GSS) (RFC 7628 §4). Set oauthAllowUnencryptedConnection=true to override (testing only).` It names no setting that encrypts the connection, such as `sslmode` or `gssEncMode`.
- Proposed solution: Name the fix first: `OAUTHBEARER authentication requires a connection encrypted by TLS or GSS (RFC 7628). Enable SSL on the server and set sslmode=verify-full, or set gssEncMode=require. For testing only, oauthAllowUnencryptedConnection=true sends the token in cleartext.` `OAuthAuthenticatorTest.unencryptedWithEncryptionRequirement` asserts the current text and changes with it.
- Retest: With `sslmode=disable` and `oauthToken` set, the message names a setting that encrypts the connection before it names the override.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F18 minor: The errors for a missing or malformed token do not say whether it came from `oauthToken` or from the provider class (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:387-391` · Confidence: high

- Problem: A user with a pool or several data sources has to guess which setting to fix. The format error also sends them to an RFC for something the message could state, such as the trailing newline of a token file.
- Evidence:
  - fact: `OAuth token provider returned no token` (`ConnectionFactoryImpl.java:389`) leaves out `providerClassName`, which is in scope and which `Unable to load OAuth token provider {0}` prints a few lines above.
  - fact: Run with `oauthToken=a b`, and with a provider that returns `tok\n`: both print `Invalid OAuth bearer token format. See RFC 6750 §2.1 for details.` (`OAuthAuthenticator.java:135`).
- Proposed solution: Print the class: `OAuth token provider com.example.MyProvider returned no token.` For the format error, name the source and the format, never the token: `The OAuth bearer token from oauthToken is malformed. It must consist of letters, digits, and the characters - . _ ~ + /, optionally followed by = signs (RFC 6750 §2.1).` For a provider, `from oauthToken` becomes `from token provider com.example.MyProvider`. `buildTokenMessage` does not know the source, so it has to be passed in or the token checked in `resolveOAuthToken`.
- Retest: The error for an empty provider result names the class, and the format error names `oauthToken` or the class, for both sources, without printing the token.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F19 minor: The server's reason for rejecting a token goes only to a `WARNING` log record, and the exception leaves it out (telemetry)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82-87` · Confidence: high

- Problem: The caller gets no hint of an expired token or a missing scope. The log gets a second report of the same failure at a level that is on by default, with no user or host in it, and a pool that retries with an expired token repeats it on every attempt.
- Evidence:
  - fact: Run against a fake server that sends `{"status":"invalid_token"}` and then the ErrorResponse: the exception message is only `FATAL: OAuth bearer authentication failed for user "u"`, with no cause.
  - fact: `LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json)` (`OAuthAuthenticator.java:84`) is the only use of the JSON.
  - fact: `ScramAuthenticator` logs the same protocol message at `FINEST` (`ScramAuthenticator.java:159`), and `doAuthentication` logs the ErrorResponse at `FINEST` before it throws.
- Proposed solution: Keep the error result and attach it to the exception thrown for the ErrorResponse that follows, for example: `FATAL: OAuth bearer authentication failed for user "u". Server error result: {"status":"invalid_token","scope":"pgjdbc"}`. Log the received message at `FINEST`, like the SCRAM path. `OAuthTest.invalidToken` asserts the exact message, so it changes too, unless the result is attached as the cause.
- Retest: After a server sends an OAuth error result and an ErrorResponse, the exception or its cause carries the `status` value, and no record above `FINE` repeats the failure.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F20 minor: Three new error messages call the protocol messages "SASL CONTINUE" and "SASL FINAL" instead of `AuthenticationSASLContinue` and `AuthenticationSASLFinal` (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1202` · Confidence: high

- Problem: A user who searches the PostgreSQL protocol documentation for these names does not find them.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1185`, `1197`, and `1201`: `SASL CONTINUE message received out of order.`, `Unexpected SASL FINAL message received for OAuth authentication.`, `SASL FINAL message received out of order.`
  - fact: The driver uses the protocol names elsewhere: `Received AuthenticationSASL message with 0 mechanisms!` (line 1261), and `<=BE AuthenticationSASLContinue( {0} )` in `ScramAuthenticator.java:159`.
- Proposed solution: The messages become `AuthenticationSASLContinue message received out of order.`, `Unexpected AuthenticationSASLFinal message received for OAuth authentication.`, and `AuthenticationSASLFinal message received out of order.`
- Retest: The three messages name the protocol messages as `AuthenticationSASLContinue` and `AuthenticationSASLFinal`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F22 minor: use.md says that a non-HTTPS `oauthIssuer` is rejected at connection time, but the driver checks it only when it is about to call the token provider (docs-pages)

`docs/content/documentation/use.md:557-560` · Confidence: high

- Problem: With `oauthToken` set, or with a server that does not request OAuth, an `http` issuer is accepted without an error. A user who relies on this sentence as a guard does not have one.
- Evidence:
  - fact: `use.md:558-559`: "By default, a non-HTTPS issuer is rejected with an error at connection time."
  - fact: `validateOAuthIssuer(info)` has one call, in the provider branch of `resolveOAuthToken`, after the early return for a static token (`ConnectionFactoryImpl.java:359-377`).
  - fact: Run against a fake server that offers OAUTHBEARER, with `oauthToken=abc`, `oauthIssuer=http://x`, and `oauthAllowUnencryptedConnection=true`: the driver sent the token and connected, with no issuer error.
- Proposed solution: State the condition in the `oauthIssuer` and `oauthAllowInsecureIssuer` entries: the issuer is checked when the driver requests a token from `oauthTokenProviderClassName`, and is ignored when `oauthToken` is set.
- Retest: The entries for `oauthIssuer` and `oauthAllowInsecureIssuer` describe the outcome of `oauthToken` plus an `http` issuer as the driver behaves, or the driver rejects that combination.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F23 minor: use.md does not say that `channelBinding=require` rules out OAuth authentication (docs-pages)

`docs/content/documentation/use.md:544-546` · Confidence: high

- Problem: A user who hardened the connection with `channelBinding=require` and then switches to OAuth gets `Channel binding is not supported for OAuth authentication.` and finds no entry that explains it.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1093-1097` rejects every OAuth attempt when `channelBinding` is `require`. A run against a fake TLS server gives the message above.
  - fact: The `channelBinding` entry (`use.md:245-248`) says only that channel binding needs the SCRAM method. None of the nine OAuth entries names `channelBinding`.
- Proposed solution: Add one sentence to the `oauthToken` or the provider entry, and a mention of OAuth to the `channelBinding` entry.
- Retest: The OAuth entries or the `channelBinding` entry say that `channelBinding=require` rejects OAuth authentication.

### F24 minor: README.md still lists the `requireAuth` methods without `oauth`, and its connection property table has no row for the OAuth properties (change-reach,docs-pages)

`README.md:160-161` (outside the diff) · Confidence: high

- Problem: A reader of the README concludes that `requireAuth=oauth` is invalid and that the driver has no OAuth support.
- Evidence:
  - fact: `README.md:160`: `Supported: password, md5, gss, sspi, scram-sha-256, none.` The change updates the same sentence in `use.md:535` and in `PGProperty.REQUIRE_AUTH`.
  - fact: README.md contains no `oauth`. Its table does have rows for the other authentication properties, `requireAuth`, `authenticationPluginClassName`, and `channelBinding`. It is not complete: `scramMaxIterations` is also missing.
- Proposed solution: Add `oauth` to the `requireAuth` row, and rows at least for `oauthToken` and `oauthTokenProviderClassName`.
- Retest: The method list in the `requireAuth` row of README.md equals the one in `PGProperty.REQUIRE_AUTH`, and README.md names both token properties.

### F25 minor: The OAuth test setup installs whatever build is behind a mutable `latest` release URL, as root and without checking a checksum (security,reliability)

`docker/postgres-server/scripts/entrypoint.sh:61-66` · Confidence: high

- Problem: Whoever can replace that release asset runs code as root in the database container of CI jobs and of every developer who starts it with `OAUTH=yes`. A broken or missing build also stops the container, and with it the pinned coverage job, for every pull request and with no change in this repository.
- Evidence:
  - fact: `entrypoint.sh:63-65` downloads `releases/download/latest/pg-oidc-validator-pgdg18.deb` with `wget` and passes the file to `apt-get install -y`, under `set -euo pipefail`. No checksum or signature check comes between.
  - fact: `.github/workflows/matrix.mjs:402-403` pins `oauth: smoke` on the coverage row, and `main.yml:179` ends the job when the container does not start.
  - fact: The workflow pins its actions to commit hashes, such as `actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803`.
  - inference: `apt-get` checks signatures of repository indexes, not of a local `.deb` file. The release page was not opened; that the file changes under a fixed URL follows from the tag name and from `docker/bin/postgres-server:64`, which calls the packages `nightly builds`.
- Proposed solution: Download a fixed release or a mirrored copy, and verify it against a SHA-256 recorded in the script before installing it. A checksum alone is not enough: when the publisher overwrites `latest`, the job fails. If only the moving build exists, keep OAuth off the coverage row until a fixed one does.
- Retest: The setup fails before `apt-get install` when the downloaded file differs from the one recorded in the repository, and two CI runs of the same commit install the same package.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F29 minor: The test build forwards `enable_oauth_tests` but not `authMode`, so `./gradlew -DauthMode=oauth test` ignores the OAuth "all" mode (change-reach)

`build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54` · Confidence: high

- Problem: A contributor cannot reproduce a failure of the `oauth_all` CI row with the Gradle flag: the suite runs in the default mode, with no message.
- Evidence:
  - fact: Lines 50-56 of the file forward a fixed list of system properties to the test JVM, and `authMode` is not in it. `TestUtil.java:317` reads `System.getProperty("authMode", "default")` in the test JVM.
  - fact: CI is not affected: `main.yml:326` passes the flags through `_JAVA_OPTIONS`, which every JVM reads.
- Suggestion:

  ```text
          "enable_oauth_tests", "authMode")) {
  ```

- Retest: `./gradlew -DauthMode=oauth :postgresql:test` runs the tests with `TestUtil.isOAuthMode()` returning true.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F33 minor: The matrix comment takes the encryption rule from RFC 7632 Section 3, while the rest of the change takes it from RFC 7628 §4 (comments)

`.github/workflows/matrix.mjs:359` · Confidence: high

- Problem: A maintainer who checks the constraint opens the wrong document. The section numbers disagree too, so at least one citation sends the reader to the wrong place, and §4 also stands in the documentation and in two messages that users see.
- Evidence:
  - fact: `matrix.mjs:359`: `// OAuth requires SSL according to RFC 7632 Section 3.`
  - fact: `OAuthAuthenticator.java:28` names RFC 7628 as the specification of OAUTHBEARER. `PGProperty.java:495`, `OAuthAuthenticator.java:61` and `66`, and `use.md:575` cite `RFC 7628 §4` for the encryption rule.
  - inference: The RFC texts were not available in this review, so which section states the rule was not checked.
- Proposed solution: Write RFC 7628 here. Look up the section that states the rule, and use that number here and in the four other places.
- Retest: Every citation of the encryption rule in the change names RFC 7628 and the same section, and that section states the rule.

### F34 minor: The comment on `handleAuthenticationSASLContinue` says that it parses the payload, but the method logs it and sends the closing response (comments)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79-82` · Confidence: high

- Problem: The comment leaves out the reply on the wire, so a caller could send the response a second time.
- Evidence:
  - fact: `OAuthAuthenticator.java:83-86`: `String json = pgStream.receiveString(length);`, a WARNING record with the text, then `sendDummyResponse();`. Nothing is parsed.
- Suggestion:

  ```java
     * Logs the error result that the server sent for a rejected token, and sends the response that
     * ends the exchange. Per RFC 7628, AuthenticationSASLContinue carries only such an error result.
     */
    void handleAuthenticationSASLContinue(int length) throws IOException, PSQLException {
  ```

- Retest: The comment names the response that the method sends, and does not say that it parses the payload.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F35 minor: Does the driver need five public properties that it only passes on to the user's own token provider? (question) (simplicity)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:504-526` · Confidence: medium

- Problem: `oauthClientId`, `oauthClientSecret`, `oauthScope`, `oauthUsername`, and `oauthIssuer`, with `oauthAllowInsecureIssuer` beside them, have no effect without a custom class. They add a public request type, six `PGProperty` constants, and six `DataSource` property pairs that have to stay after the release. No commit message says why.
- Evidence:
  - fact: The driver reads the five only to build `OAuthTokenRequest` (`ConnectionFactoryImpl.java:379-384`) and to check the scheme of the issuer, a URL that it never opens. `oauthAllowInsecureIssuer` switches that check off.
  - fact: `ObjectFactory.instantiate` already passes all connection properties to a provider that has a `Properties` constructor, as it does for `AuthenticationPlugin`, whose interface has no such request type.
  - inference: libpq has settings for the issuer, client id, client secret, and scope because it runs a flow of its own, and has none for a username. Its documentation was not available to check here.
- Proposed solution: If a built-in flow is planned, say so in the commit message. Otherwise start with `oauthToken`, `oauthTokenProviderClassName`, and `oauthAllowUnencryptedConnection`, and let a provider read its own settings from the `Properties` it is constructed with.
- Retest: The author names the planned use in the driver, or the reason a provider cannot take these values from its `Properties` constructor, or removes the properties.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F36 minor: `requireAuthForbidsOAuth` passes without the `requireAuth` check when the server has no TLS, because the encryption check fails with the same SQLState (tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:170` · Confidence: high

- Problem: The gap opens in a local run with `SSL=no`. The CI matrix pins `ssl` to `yes` for OAuth jobs, where the test can fail.
- Evidence:
  - fact: The test does not set `OAUTH_ALLOW_UNENCRYPTED_CONNECTION`, unlike `requireAuthAllowsOAuth` (line 158), and asserts only the SQLState. `OAuthAuthenticator.checkTransportEncryption` and `AuthMethod.checkAuth` both throw `PSQLState.CONNECTION_REJECTED`.
  - fact: With `AuthMethod.isAllowed(…, OAUTH)` removed from `ConnectionFactoryImpl.java:1090`, the same properties against a scripted server without TLS still give 08004, now from the encryption check.
- Suggestion:

  ```java
      PGProperty.USER.set(props, TestUtil.getOAuthUsername());
      PGProperty.OAUTH_ALLOW_UNENCRYPTED_CONNECTION.set(props, "true");
  ```

- Retest: With the `isAllowed` condition for OAUTH removed from `doAuthentication`, the test fails both with and without TLS on the server.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F37 minor: The invalid inputs leave out a token with `=` in the middle, a token with a non-ASCII character, and an issuer without a scheme (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:41-56` · Confidence: high

- Problem: The driver refuses all three today, but a looser check would pass the tests. The non-ASCII character matters most, because `(byte) c` would silently change the token.
- Evidence:
  - fact: Run at the head: `buildTokenMessage` rejects `abc=def`, `=`, and `café`, and `validateOAuthIssuer` rejects `issuer.example.com`.
  - fact: With `TOKEN_REGEX` loosened to accept `=` anywhere and any character from U+0080 up, and the issuer check changed to refuse only the `http` scheme, all cases of `BuildTokenMessageTest` and `ValidateOAuthIssuerTest` still pass.
- Reproducer:

  ```java
  buildTokenMessage("abc=def".toCharArray());   // current: refused, but no test; expected: a test
  buildTokenMessage("caf\u00e9".toCharArray()); // the same
  validateOAuthIssuer(propsWithIssuer("issuer.example.com")); // the same
  ```

- Proposed solution: Add `abc=def` and a non-ASCII token to the `@ValueSource` of `invalidToken`, and `issuer.example.com` to the rejected issuers in `ValidateOAuthIssuerTest`.
- Retest: `BuildTokenMessageTest` fails when `TOKEN_REGEX` accepts `=` before the end or a character above U+007F, and `ValidateOAuthIssuerTest` fails when an issuer without a scheme is accepted.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F38 minor: Two assertions compare a translated driver message with its English text, so they fail once the message is translated (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:115-116` · Confidence: high

- Problem: The CI matrix runs the tests in several languages. No `.po` file has these messages yet, so both assertions pass today.
- Evidence:
  - fact: Both messages go through `GT.tr` (`OAuthAuthenticator.java:60` and `ConnectionFactoryImpl.java:1095`). The second assertion is `OAuthTest.java:198-200`.
  - fact: `OAuthTest.java:178` gives the reason itself: "Assert only on the SQL state: the message is localized via GT.tr and varies by JVM locale." `ScramTest.java:126` compares with `GT.tr(expectedMessage)` instead.
- Proposed solution: Wrap the expected text in `GT.tr(…)`, as `ScramTest` does, in both places.
- Retest: Both assertions hold when the message bundle of the running locale contains a translation of the message.

### F39 minor: The new tests report a wrong SQLState as two codes, without the exception that carries them (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/ValidateOAuthIssuerTest.java:65-67` · Confidence: high

- Problem: Several unrelated failures share 08004, so a red build shows `expected: <22023> but was: <08004>` and not which rejection happened.
- Evidence:
  - fact: The same form is in `ValidateOAuthIssuerTest.java:74`, `BuildTokenMessageTest.java:55`, `OAuthAuthenticatorTest.java:114`, and `OAuthTest.java:179`, `197`, and `214`.
  - fact: `CONNECTION_REJECTED` is thrown for a missing TLS layer, a `requireAuth` refusal, `channelBinding=require`, a malformed token, an empty provider token, and an unusable mechanism list.
- Proposed solution: Pass the exception as the message in each place, for example `assertEquals(PSQLState.INVALID_PARAMETER_VALUE.getState(), ex.getSQLState(), ex::toString);`.
- Retest: When the driver throws a different `PSQLException`, the failure report of each listed assertion shows the message of that exception.

### F40 minor: No test reads back a value set through `setOAuthToken` or most of the other new `DataSource` accessors (tests)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1565-1577` · Confidence: high

- Problem: A getter or setter bound to the wrong property, which is easy to do in nine copied pairs, would go unnoticed.
- Evidence:
  - fact: The mutation run reports 20 surviving mutants here, among them "removed call to org/postgresql/PGProperty::set, in setOAuthToken" and "replaced return value with \"\", in getOAuthIssuer". The test that reaches them, `PGPropertyTest.dataSourceProperties`, asserts nothing about a value it set.
  - fact: In the OAuth "all" CI mode, `TestUtil` calls every other new setter (lines 430-438), so a broken one there fails the login. No test calls `setOAuthToken`.
- Proposed solution: Set each property to a distinct value through its setter, and assert the value from the getter and from `getProperty` with the documented name.
- Retest: A test without a server exists that fails when `setOAuthToken` does nothing, and when any new getter reads another property.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F41 nit: The comment "Some tests use their own props and are excluded with TLS" does not say which tests are excluded from what (naive-reader)

`testkit/src/main/java/org/postgresql/test/TestUtil.java:469` · Confidence: high

- Evidence:
  - fact: `TestUtil.java:470-471` sets `oauthAllowUnencryptedConnection=true` only where the caller has not set the property. No test is excluded here.
- Suggestion:

  ```java
      // Keep the value if the caller has set this property itself.
  ```

- Retest: The comment describes the null check under it: a value the caller set is kept.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F42 nit: The "all" mode comment states the ident mapping backwards: the entry lets the token user `testoauth` log in as the role `test` (comments)

`docker/postgres-server/scripts/entrypoint.sh:81` · Confidence: high

- Evidence:
  - fact: `entrypoint.sh:70` gives the column order `# map-name    system-username    database-username`, and line 83 writes `oauthmap      testoauth          test`.
- Suggestion:

  ```bash
              # Let the token user "testoauth" log in as the default "test" role, and switch that role's auth to oauth.
  ```

- Retest: The comment names `testoauth` as the token user and `test` as the database role.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F45 nit: Test names such as `validToken`, `nullToken`, and `tlsWithEncryptionRequirement` give the input and not the expected result (tests)

`pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:22-39` · Confidence: high

- Problem: For `nullToken` and `emptyToken` the outcome is a surprise that the name hides: the message is built without `Bearer`, not refused.
- Evidence:
  - fact: `BuildTokenMessageTest`: `validToken`, `nullToken`, `emptyToken`, `invalidToken`. `OAuthAuthenticatorTest`: all six tests. `OAuthTest`: `staticToken`, `tokenProvider`, `invalidToken`. `ValidateOAuthIssuerTest` and the rest of `OAuthTest` do name the outcome, such as `httpIssuerRejected`.
- Proposed solution: Name the outcome too, for example `validTokenIsSentWithBearerScheme` and `unencryptedConnectionIsRefusedByDefault`.
- Retest: Each listed test that remains states the input or condition and the expected result in its name.

### F46 nit: Five tests in `OAuthAuthenticatorTest` fail on any new log line, although they are about the unencrypted-connection warning (tests)

`pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:75-80` · Confidence: high

- Problem: The logger is set to `Level.ALL`, so one added FINEST trace in the constructor turns them red.
- Evidence:
  - fact: `assertEquals(0, logHandler.records.size(), …)` at lines 79, 87, 96, 105, and 117; `oauthLogger.setLevel(Level.ALL)` at line 63. The sixth test already filters with `getRecordsMatching(UNENCRYPTED_WARNING_PATTERN)`.
- Proposed solution: Assert in the five tests that `getRecordsMatching(UNENCRYPTED_WARNING_PATTERN)` is empty.
- Retest: Adding a FINEST record to the `OAuthAuthenticator` constructor leaves the tests green; logging the warning over TLS turns them red.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F47 nit: `OAuthTestTokenProvider` reports a missing token as "oauthToken system property not set", but it reads no such property (tests)

`testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46-50` · Confidence: high

- Evidence:
  - fact: `fetchToken` posts to the issuer URL and returns the non-empty `access_token` of the response or throws, so this branch cannot run either. The file has no `System.getProperty` call.
- Proposed solution: Drop the branch, or say that Keycloak returned no access token.
- Retest: No message in the class names a system property it does not read.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F48 nit: In the OAuth "all" mode `ObjectFactoryTest.invalidAuthenticationPlugin` is skipped with a message that blames `trust` authentication (tests)

`pgjdbc/src/test/java/org/postgresql/test/util/ObjectFactoryTest.java:56-60` (outside the diff) · Confidence: medium

- Problem: The advice to change `pg_hba.conf` to a password method is wrong there: the mode uses OAuth on purpose.
- Evidence:
  - fact: `testInvalidInstantiation` connects with `TestUtil.openDB(props)`, which adds the OAuth provider for the default user when `authMode` is `oauth`. The `assumeFalse` message reads "The test database authenticated the test user via \"trust\"".
  - fact: The change adds `TestUtil.assumeNotOAuthMode()` to the comparable `LoginTimeoutInterruptTest`.
  - inference: With a successful OAuth login the plugin is never loaded, so the test reaches this assumption. It was not run, since the mode needs a server.
- Proposed solution: Call `TestUtil.assumeNotOAuthMode()` at the start of `invalidAuthenticationPlugin`.
- Retest: With `-DauthMode=oauth`, the test is skipped with a message that names OAuth.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

## Class C1: One flag stands for the outcome of authentication

Root cause: `doAuthentication` keeps a single "finished" flag, set by GSS encryption, by every method that answers, and by the OAuth rejection alike, so `AuthenticationOk` cannot be judged by the method the server requested and how it ended; F3 replaces the flag.

### F3 minor: One flag marks authentication as finished for every method, so the driver accepts `AuthenticationOk` after the server rejected the token, or before a SCRAM exchange has ended (security,correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1176-1180` · Confidence: high

- Problem: An `AuthenticationSASLContinue` in the OAuth exchange means that the login failed, yet `requireAuth=oauth` then returns a working connection if the server sends `AuthenticationOk`. The flag also stays set from an earlier method or from GSS encryption, so `requireAuth=oauth,scram-sha-256` accepts a SCRAM exchange in which the server never proved that it knows the password. A server can also repeat the OAuth error without end. Each copy is answered and written to the client's log at `WARNING` with text the server chooses, line breaks included, so it can fill the log and forge entries.
- Evidence:
  - fact: The branch calls `setFinishedAuthenticationRequests()`, and its comment says "we don't expect any more requests from the server", but nothing rejects a later request. The flag only satisfies the `requireAuth` check at `AUTH_REQ_OK` (`ConnectionFactoryImpl.java:1209`).
  - fact: `PGStream.finishedAuthenticationRequests` is only ever set, never cleared, and does not say which method set it (`PGStream.java:57-69`).
  - fact: Runs against a fake server that starts SCRAM and sends `AuthenticationOk` without `AuthenticationSASLContinue` or `AuthenticationSASLFinal`: `getConnection` returns a connection where the token was sent before (`requireAuth=oauth,scram-sha-256`), where a cleartext password was sent before (`password,scram-sha-256`), and over GSS encryption with a mocked `GSSManager` (`gss,scram-sha-256`). With `requireAuth=scram-sha-256` and nothing sent before, the same exchange is rejected.
  - fact: The same runs at the merge base: the password and the GSS encryption cases connect there too, and a server that offers only OAUTHBEARER is rejected with "Invalid SCRAM client initialization". The change adds the token and the rejection to what sets the flag.
  - fact: Run against a fake server with the message sequence below: `getConnection` returned a connection, and a line break in the payload started a new log line, `WARNING: forged`.
  - fact: In other runs, three error results in a row were each answered, a second `AuthenticationSASL` made the driver send the token again, and a cleartext password request after the rejection was answered with the configured password.
  - fact: `OAuthAuthenticator.java:84` logs the payload unescaped: `LOGGER.log(Level.WARNING, "Server rejected OAuth bearer token: {0}", json)`.
  - inference: A hostile server could send `AuthenticationOk` straight after the token or the password, so the accepted connection gives it no new access. The harm is the unbounded log that the server writes, and a login reported as successful after a rejection or an unfinished exchange.
- Reproducer:

  ```java
  // Fake server; the client sets oauthToken and requireAuth=oauth.
  sendAuth(10, "OAUTHBEARER\0\0");
  readMessage();                                  // the token
  sendAuth(11, "{\"status\":\"invalid_token\"}");  // rejected
  readMessage();                                  // the 0x01 response
  sendAuth(0, "");                                // AuthenticationOk
  // current:  getConnection returns a connection
  // expected: PSQLException with PROTOCOL_VIOLATION
  ```

- Proposed solution: Replace the flag with a record, kept in `doAuthentication`, of the method the server requested last and whether that exchange is in progress, completed, or failed. Each method reports its own completion: password and MD5 once the answer is sent, GSS and SSPI through Java GSSAPI once `MakeGSS.authenticate` returns, SCRAM once the server's signature is verified, and OAuth once the token is sent, with an error result marking it as failed. Decide `AuthenticationOk` in one place: reject it where the exchange is in progress or failed, and otherwise check the completed method against `requireAuth`. Where the server requested nothing, that method is `GSS` on a GSS-encrypted connection and `NONE` on any other.
  
  Once the token is sent, only one error result, `AuthenticationOk`, or `ErrorResponse` is valid; after the error result, only `ErrorResponse` is. Report anything else as a protocol violation. Escape control characters in the server's text and limit its length before logging it.
  
  Native SSPI cannot report its completion until F50 is fixed. Until then, keep today's rule for it: the first `AuthenticationGSSContinue` completes it, and an unfinished exchange is rejected only where `requireAuth` is set. Without this exception, an SSPI login that ends without that message fails for every user.
  
  Places that decide it wrongly:
  - `ConnectionFactoryImpl.java:1176-1180`: OAuth error result
  - `ConnectionFactoryImpl.java:1207-1211`: the flag on `AuthenticationOk`
  - `ConnectionFactoryImpl.java:1212-1214`: GSS encryption on `AuthenticationOk` (F4)
  - `PGStream.java:57-69`: the flag itself
  - `ConnectionFactoryImpl.java:997-1072`: GSS and SSPI through Java GSSAPI (F49, older than this change; the record covers it)
  - `ConnectionFactoryImpl.java:1074-1080`: native SSPI (F50, older than this change; needs its own fix)
  - `AuthMethod.java:66`: the set of allowed methods (F51, older than this change; needs its own fix)
  
  Places that decide it correctly:
  - `ConnectionFactoryImpl.java:682`, `714`, `775`: reconnects, which start with a new flag
  - `ConnectionFactoryImpl.java:708`: GSS encryption
  - `ConnectionFactoryImpl.java:931-937`: the channel binding check
  - `ConnectionFactoryImpl.java:949-977`: MD5
  - `ConnectionFactoryImpl.java:979-995`: cleartext password
  - `ConnectionFactoryImpl.java:1085-1090`, `1128-1129`, `1157-1172`: the choice of the SASL mechanism
  - `ConnectionFactoryImpl.java:1119-1126`: OAuth token sent
  - `ConnectionFactoryImpl.java:1181-1187`: SCRAM continue
  - `ConnectionFactoryImpl.java:1190-1204`: SCRAM final
  - `AuthMethod.java:69-77`: the check of one method
  - `GssAction.java:155-163`: messages inside the GSS exchange
- Retest: After an OAuth error result, `AuthenticationOk`, a second `AuthenticationSASLContinue`, a new `AuthenticationSASL`, and a password request each fail with a protocol violation, and a line break in the error payload does not start a new log line. `AuthenticationOk` is rejected where SCRAM has started and `AuthenticationSASLFinal` has not arrived, also after a cleartext password with `requireAuth=password,scram-sha-256`, after an OAuth token with `requireAuth=oauth,scram-sha-256`, and over GSS encryption with `requireAuth=gss,scram-sha-256`.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F4 minor: Over GSS encryption, `requireAuth` rejects a successful login by any other method, OAuth included, unless the list also allows `gss` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1212-1214` (outside the diff) · Confidence: high

- Problem: `OAuthAuthenticator` accepts GSS encryption as a confidential channel, so with `requireAuth=oauth` the driver sends the token and the server accepts it. The driver then drops the connection with "Authentication method is not allowed by requireAuth", although OAuth is the method that ran.
- Evidence:
  - fact: On `AuthenticationOk`, `if (pgStream.isGssEncrypted()) { AuthMethod.checkAuth(authMethods, AuthMethod.GSS); }` runs whichever method authenticated the user.
  - fact: `OAuthAuthenticator.java:55` accepts `pgStream.isGssEncrypted()` as an encrypted transport, and `use.md:535` now lists `oauth` as a `requireAuth` method.
  - fact: Runs against a fake server over GSS encryption that the driver negotiated, with `GSSManager` mocked: completed OAuth, SCRAM, MD5, and cleartext password logins are each rejected where `requireAuth` names only that method. OAuth, SCRAM, and MD5 connect once `gss` is added to the list.
  - fact: At the merge base, the SCRAM, MD5, and cleartext password logins are rejected in the same way, and `requireAuth=oauth` was an invalid value. At the head that value is accepted and fails only after the token was sent.
- Reproducer:

  ```java
  props.setProperty("gssEncMode", "require");
  props.setProperty("oauthToken", token);
  props.setProperty("requireAuth", "oauth");
  DriverManager.getConnection(url, props); // pg_hba.conf: hostgssenc all all all oauth ...
  // current:  PSQLException "Authentication method is not allowed by requireAuth", after the token was sent
  // expected: connected
  ```

- Proposed solution: F3 asks the driver to record which method the server requested. From that record, `gss` has to be allowed only where GSS encryption itself authenticated the user, that is, where the server sent `AuthenticationOk` without requesting a method. If F3 is deferred, this is deferred with it, and the `requireAuth` entry says that a GSS-encrypted connection needs `gss` in the list as well.
- Retest: On a GSS-encrypted connection, `requireAuth=oauth`, `scram-sha-256`, `md5`, and `password` each connect where the server requests that method and it completes. `requireAuth=oauth` still fails where the server sends `AuthenticationOk` without requesting any method.

## Class C2: No test drives the authentication exchange without a real server

Root cause: The change has no scripted server for `doAuthentication`, so every path that the Docker setup does not produce is untested.

### F9 minor: No test covers how the driver resolves the token: `oauthToken` over the provider class, the issuer check before the provider runs, a provider that returns nothing, and the wiping of the token (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:358-382` · Confidence: high

- Problem: The documentation promises most of these, and breaking any of them leaves the suite green. A regression could send the wrong credential, or hand the client secret to a provider that talks to a plain-HTTP issuer.
- Evidence:
  - fact: `use.md` says that `oauthToken` "Takes precedence over `oauthTokenProviderClassName`" and that a non-HTTPS issuer "is rejected with an error at connection time". The `OAuthTokenProvider` Javadoc says that "the driver will wipe the contents of the array returned by this method after it has been used for authentication".
  - fact: `OAuthTest.java:100-131` sets either `OAUTH_TOKEN` or `OAUTH_TOKEN_PROVIDER_CLASS_NAME`, never both, and its only provider test sets `OAUTH_ALLOW_INSECURE_ISSUER` to "true" (line 123). `ValidateOAuthIssuerTest` calls `validateOAuthIssuer` directly, so nothing checks that a connection calls it.
  - fact: With the provider preferred over the static token, the call `validateOAuthIssuer(info)` deleted, `Arrays.fill(oauthToken, (char) 0)` deleted, and `token.length == 0` dropped, `BuildTokenMessageTest`, `ValidateOAuthIssuerTest`, `PGPropertyTest`, `OAuthAuthenticatorTest`, and `ScramAuthenticatorChannelBindingTest` still pass.
  - inference: By reading, `OAuthTest` would pass with these four changes too, since no case sets the inputs that show them. It was not run: it needs PostgreSQL 18 and Keycloak.
- Reproducer:

  ```java
  // fakeServerReply() connects to a ServerSocket that offers OAUTHBEARER and returns SASLInitialResponse
  @Test
  void staticTokenTakesPrecedenceOverProvider() {
    PGProperty.OAUTH_TOKEN.set(props, "static");
    PGProperty.OAUTH_TOKEN_PROVIDER_CLASS_NAME.set(props, RecordingProvider.class.getName());
    // current:  the driver does this, but no test fails when it sends the provider's token instead
    // expected: this test
    assertTrue(fakeServerReply(props).contains("auth=Bearer static\u0001"));
    assertEquals(0, RecordingProvider.calls);
  }
  ```

- Proposed solution: Test token resolution through a connection to a `ServerSocket` that sends `AuthenticationSASL` with `OAUTHBEARER` and records the reply. This needs neither PostgreSQL nor Keycloak, so it runs in every build. Give each case its own test: both sources set, an `http` issuer without `oauthAllowInsecureIssuer`, a provider that returns null or an empty array, a provider class that cannot be loaded, and the array after use.
- Retest: Tests exist that run without PostgreSQL and fail when any one of these is broken: with both sources set, the token sent is `oauthToken` and the provider is not called; with an `http` issuer, the connection fails with SQLState 22023 and `getToken` is not called; a null and an empty provider token each fail with 08004; an unloadable provider class fails with 22023; the array the provider returned holds only zeros afterwards.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F10 minor: No test covers the choice between OAUTHBEARER and SCRAM, or the errors when neither can be used (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1082-1091` · Confidence: high

- Problem: The new branch now decides the mechanism for every SASL login, SCRAM included. If it picks OAUTHBEARER where `requireAuth` forbids it, or stops falling back to SCRAM, no test fails.
- Evidence:
  - fact: Every `OAuthTest` case connects as `testoauth`, whose `pg_hba.conf` rule is `oauth` alone (`entrypoint.sh:77`), and always sets a token or a provider. So no test offers both mechanisms, and none reaches OAUTHBEARER with no token configured.
  - fact: With `AuthMethod.isAllowed(authMethods, AuthMethod.OAUTH)` removed from line 1090, the tests of the change that need no server still pass, while a scripted server that offers both mechanisms to a client with `requireAuth=scram-sha-256` gets `OAUTHBEARER`.
- Reproducer:

  ```java
  // Server offers SCRAM-SHA-256 and OAUTHBEARER
  PGProperty.OAUTH_TOKEN.set(props, "t");
  PGProperty.PASSWORD.set(props, "p");
  PGProperty.REQUIRE_AUTH.set(props, "scram-sha-256");
  // current:  the driver names SCRAM-SHA-256 in SASLInitialResponse, but no test asserts it
  // expected: a test that does
  ```

- Proposed solution: The scripted server that F9 asks for reaches this branch; add the cases of the retest to it. If F9 is deferred, these cases are deferred with it.
- Retest: Tests assert which mechanism the client names in SASLInitialResponse when the server offers SCRAM-SHA-256 and OAUTHBEARER: OAUTHBEARER with a token; SCRAM-SHA-256 with `requireAuth=scram-sha-256`; SCRAM-SHA-256 with no token. A further test asserts the error when only OAUTHBEARER is offered and no token is configured.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F11 minor: No test sends a SASLContinue or SASLFinal message out of order, so the three new protocol errors are unchecked (tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183-1203` · Confidence: high

- Problem: These branches replace `castNonNull(scramAuthenticator)`. A server that sends such a message should get a `PROTOCOL_VIOLATION`, not a failed null check.
- Evidence:
  - fact: The coverage run without a server reports lines 1184-1186 and 1195-1203 as not executed.
  - inference: A real PostgreSQL server does not send these messages out of order, and no test in the change scripts a server, so `OAuthTest` cannot reach them either.
- Proposed solution: The scripted server that F9 asks for reaches these branches: `AuthenticationSASLContinue` first, `AuthenticationSASLFinal` first, and `AuthenticationSASLFinal` after an OAuth token. If F9 is deferred, these cases are deferred with it.
- Retest: Three tests exist, one per message sequence, that assert SQLState 08P01.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C3: The contract of the token provider is not written down

Root cause: The Javadoc and the documentation of the new extension point describe neither its lifecycle nor what its inputs and results mean.

### F12 minor: `connectTimeout` and `socketTimeout` do not bound `getToken`, and neither the interface nor the docs tell the implementer to set a time limit (reliability)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-30` · Confidence: high

- Problem: The driver calls `getToken` after the server has asked for the token, with the connection open. With the default `loginTimeout=0`, a provider that waits on an unresponsive identity provider blocks `getConnection` for as long as it waits.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1107` calls `resolveOAuthToken(info)` while handling `AuthenticationSASL`. No timeout wraps the call.
  - fact: Run with `connectTimeout=1` and `socketTimeout=1` and a provider that sleeps 3 seconds: the driver waited the full 3 seconds per host and reported the provider's own exception. With `loginTimeout=1`, `getConnection` failed after 1 second and the provider's thread was interrupted.
  - inference: PostgreSQL's `authentication_timeout`, one minute by default, starts before the provider is called and would end a longer token request. The server documentation was not available to check here.
- Proposed solution: State in the `getToken` comment and in the `oauthTokenProviderClassName` entry that the call blocks the connection attempt while the server waits, that of the driver's timeouts only `loginTimeout` covers it, by interrupting the thread, and that the implementation has to set its own time limit.
- Retest: The Javadoc and the docs entry say what bounds `getToken`, or a provider that sleeps longer than a documented driver timeout makes `getConnection` fail when that timeout ends.

### F13 minor: Neither the `OAuthTokenProvider` Javadoc nor use.md says which constructor the driver needs, how often it creates the provider, or which tokens it rejects (naive-reader,docs-pages)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:15-30` · Confidence: high

- Problem: This is a public extension point. From its documentation an implementer cannot tell that the class needs a public constructor, that an instance field cannot cache a token between connections, or that an empty token fails the connection.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:369` creates a provider with `ObjectFactory.instantiate(OAuthTokenProvider.class, providerClassName, info, false, null)` inside every OAuth authentication. That method uses a public constructor that takes `Properties`, and otherwise the public no-argument one. Two `getConnection` calls created two instances.
  - fact: `ConnectionFactoryImpl.java:387` rejects an empty array: `if (token == null || token.length == 0)`. The comment says only `must not be null`.
  - fact: `OAuthAuthenticator.java:40` accepts only tokens that match `[A-Za-z0-9._~+/-]+=*`.
  - fact: The `socketFactory` entry states this kind of contract: "This class must have a zero-argument constructor, a single-argument constructor taking a String argument, or a single-argument constructor taking a Properties argument." (`use.md:459-460`). The `oauthTokenProviderClassName` entry (`use.md:548-550`) does not.
- Proposed solution: State in the interface comment and in the `oauthTokenProviderClassName` entry the two accepted constructors, and that the driver creates a new instance for each authentication attempt, so a token cache has to live outside the instance. Say on `@return` that the token is not empty and which characters it may contain, and in the docs entry that each call must return a new array.
- Retest: From the Javadoc alone, and from the use.md entry alone, a reader can tell which constructor is needed and whether an instance field survives to the next connection. The Javadoc says what happens to an empty token.

### F14 minor: `OAuthTokenRequest` says a field is null when "not yet known", but null means that the connection property is not set (naive-reader)

`pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10-15` · Confidence: high

- Problem: "Not yet known" suggests that a later call will supply the value. An implementer who waits for it never gets it.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:379-384` fills each field from its own property with `getOrDefault(info)`, and all five properties default to null.
  - fact: `OAuthTokenProvider.java:25` repeats the phrase: `Individual fields may be null when not yet known`.
- Proposed solution: Say that each field holds the value of its connection property and is null when that property is not set, and name the property on each getter. Correct the same phrase on `getToken`.
- Retest: The comments of `OAuthTokenRequest` and `OAuthTokenProvider.getToken` give "not set" as the meaning of null, and name the property behind each field.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F15 minor: Neither the `oauthUsername` property nor its documentation says whose name it is or how it relates to `user` (vocabulary,naive-reader)

`pgjdbc/src/main/java/org/postgresql/PGProperty.java:553-559` · Confidence: medium

- Problem: "OAuth username" is not a term of OAuth, so a user cannot tell the property from `user` or decide whether to set it. A provider that relies on it gets null for a user who set only `user`.
- Evidence:
  - fact: The whole description is "OAuth username." in `PGProperty.java:559`, "OAuth username, passed to the `oauthTokenProviderClassName` implementation." in `use.md:572`, and "the OAuth username" in `OAuthTokenRequest.getUsername`. `BaseDataSource` adds nothing to it.
  - fact: With `user=u` and no `oauthUsername`, a provider received `getUsername() == null`.
  - fact: In the "all" mode of the tests the two names differ: the driver connects as the default test user while the token is requested for `testoauth` (`TestUtil.addOAuthProperties`).
  - inference: RFC 6749 calls the account that grants access the resource owner. Its text was not available to check here.
- Proposed solution: Say in each of the four places that it is the username of the resource owner at the authorization server, that it can differ from the database user in `user`, and that the driver does not fall back to `user`.
- Retest: The description of `oauthUsername` says whose name it is and what a provider receives when only `user` is set.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C4: Leftovers of issuer discovery, which the driver does not implement

Root cause: Code and comments were written for a discovery exchange that is not part of the change.

### F21 minor: The comment says that the code already supports issuer discovery with an empty token, but the branches for it are unreachable and would hang the connection (correctness,comments,simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102-1126` · Confidence: high

- Problem: Whoever adds discovery on the strength of this comment gets a hang: for a null token the driver sends nothing and goes back to reading while the server waits. With an empty array it marks authentication as finished before the discovery reply, against the second comment. Until discovery exists, readers have to follow branches that no input reaches.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:1109-1111`: `if (oauthToken != null) { oauthAuthenticator.handleAuthenticationSASL(oauthToken); }` is the only call that sends the initial response, and lines 1119-1125 call `setFinishedAuthenticationRequests()` for every non-null array.
  - fact: The block runs only when `isOAuthConfigured(info)` holds. `resolveOAuthToken` then returns a non-empty token or throws (line 387), so its final `return null` (line 394) is unreachable.
  - fact: `@Nullable` on `handleAuthenticationSASL` and `buildTokenMessage`, and the empty-token arithmetic in `OAuthAuthenticator.java:121-132`, exist only for this case. The only callers that pass null or an empty token are in `BuildTokenMessageTest`.
  - inference: After the skipped call, the loop returns to `pgStream.receiveChar()` and blocks until the server or a socket timeout closes the connection.
- Proposed solution: Make the token non-null from `resolveOAuthToken` to `buildTokenMessage`, and drop the null checks, both claims about discovery, and the tests of the empty message. Discovery can add its own path when it is implemented.
- Retest: No branch or comment in the `AUTH_REQ_SASL` handling refers to a missing token or to discovery, or a test shows that a connection without a token sends an initial response with an empty `auth=` value and completes the exchange.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

### F44 nit: The comment on `sendDummyResponse` calls a rejected token a "failed discovery exchange", but no discovery takes place (vocabulary)

`pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:91` · Confidence: high

- Problem: In OAuth, discovery means fetching the metadata of the authorization server. This method answers the error result that the server sends after it rejects a token.
- Evidence:
  - fact: The only caller is `handleAuthenticationSASLContinue`, which logs `Server rejected OAuth bearer token`. The comment in `ConnectionFactoryImpl.java:1103-1105` says that discovery is not supported yet.
- Suggestion:

  ```java
     * to complete the client's side of the failed authentication exchange.
  ```

- Retest: The comment names the failed authentication exchange, or the error result, and not discovery.
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Class C5: The OAuth test server depends on settings that only one script combines

Root cause: `OAUTH`, `COMPOSE_PROFILES`, `PG_PLATFORM`, and `enable_oauth_tests` have to match, only `docker/bin/postgres-server` combines the first three, and the other scripts and pages read or describe them differently.

### F26 minor: `OAUTH=off` and `OAUTH=false` turn OAuth on in the test server, and `OAUTH=on` or `OAUTH=all` turns it on without starting Keycloak (change-reach,least-surprise)

`docker/postgres-server/scripts/entrypoint.sh:57` · Confidence: high

- Problem: The scripts decide "OAuth is on" by two different rules. In each of these cases the server requires OAuth for `testoauth`, but no token can be obtained. On a server older than 18, `OAUTH=yes` is silently ignored, whereas an unsupported `SSL` stops with an error.
- Evidence:
  - fact: `entrypoint.sh:57` and `post-startup.sh:57` and `127` test `[[ "${OAUTH:-no}" != "no" ]]`, so any value except `no` enables OAuth.
  - fact: `docker/bin/postgres-server:62` sets `COMPOSE_PROFILES=oauth` and `PG_PLATFORM` only for `[ "${OAUTH:-no}" = "yes" ]`, although its header says that it "respects all the same environment variables used by the CI matrix", whose values are `smoke` and `all`.
  - fact: `is_option_enabled` in `scripts/common.sh` accepts `true`, `on`, and `yes`, and `is_option_disabled` accepts their opposites. The header of `docker/bin/postgres-server` shows `SSL=off` and `CREATE_REPLICAS=on`.
  - fact: `entrypoint.sh:48` stops for `SSL` on an old version: `SSL testing requires a minimum of 9.3 but PG_MAJOR=${PG_MAJOR}. Disable with SSL=off`.
  - inference: The containers were not started; the behavior is read from the scripts.
- Proposed solution: Decide in one way everywhere whether OAuth is on: the values that `is_option_enabled` accepts, plus the CI values `smoke` and `all`. Where it is on and the server is older than 18, stop with `OAuth testing requires a minimum of 18 but PG_MAJOR=17. Disable with OAUTH=no`.
- Retest: `OAUTH=off` and `OAUTH=false` leave `pg_hba.conf` without an `oauth` line; `OAUTH=on` and `OAUTH=all` through `docker/bin/postgres-server` start Keycloak too; `PGV=17 OAUTH=yes` ends with an error that names OAuth and the version.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F27 minor: docker/postgres-server/README.md documents `OAUTH=yes` for `docker compose up`, which starts no Keycloak (docs-pages,change-reach)

`docker/postgres-server/README.md:22` · Confidence: high

- Problem: The server is configured to trust `http://keycloak:8080`, but that service belongs to the `oauth` profile, which is not enabled, so no OAuth login can succeed. On an arm64 host the amd64-only validator package cannot be installed either.
- Evidence:
  - fact: `docker-compose.yml:63-64` puts the `keycloak` service under `profiles: [oauth]`, and the `depends_on` entry (lines 58-61) has `required: false`.
  - fact: Only `docker/bin/postgres-server:62-69` sets `COMPOSE_PROFILES=oauth` and `PG_PLATFORM=linux/amd64`. The CI job sets `COMPOSE_PROFILES` on its own (`main.yml:154`).
  - fact: The page shows `docker compose up` as its typical usage.
- Proposed solution: Give the command that works, `PGV=18 OAUTH=yes COMPOSE_PROFILES=oauth docker compose up`, or point to `docker/bin/postgres-server`. Mention PostgreSQL 18, the value `all`, and `PG_PLATFORM=linux/amd64` for arm64 hosts.
- Retest: The command the page gives for OAuth starts both `pgdb` and `keycloak`.
- Introduced by: 1cccabffa8d5206aeee10828e51c3f6bb3c7fd2f

### F28 minor: TESTING.md does not say how to run the OAuth tests, which are skipped by default, and its copy of the server's variables lacks `OAUTH` (change-reach,docs-pages)

`TESTING.md:56-61` (outside the diff) · Confidence: high

- Problem: A contributor who changes the OAuth code and follows TESTING.md sees a green build that ran no OAuth test, and has to find the server option and the system property in the build scripts.
- Evidence:
  - fact: `docker/bin/postgres-server:14` adds `OAUTH = "yes" | "no"`. The copy of that list in TESTING.md goes from `SCRAM` to `TZ` and `CREATE_REPLICAS`.
  - fact: `OAuthTest.setUp` skips unless the system property `enable_oauth_tests` is set (`TestUtil.java:313`), and no Markdown file names that property.
  - fact: TESTING.md documents the comparable suite in "9 - SCRAM authentication tests".
- Proposed solution: Add `OAUTH` to the list, and a section with the two commands: `PGV=18 OAUTH=yes docker/bin/postgres-server` and `./gradlew -Denable_oauth_tests=true :postgresql:test --tests "*OAuthTest"`.
- Retest: TESTING.md lists every variable in the header of `docker/bin/postgres-server`, and following it runs `OAuthTest` instead of skipping it.

### F43 nit: The CI step prints a command to reproduce the server but leaves out `OAUTH` and `COMPOSE_PROFILES` (change-reach)

`.github/workflows/main.yml:175` (outside the diff) · Confidence: high

- Evidence:
  - fact: `main.yml:175` echoes `PGV=$PGV TZ=$TZ XA=$XA SSL=$SSL SCRAM=$SCRAM CREATE_REPLICAS=$CREATE_REPLICAS docker compose up`, while lines 154 and 168 now also set `COMPOSE_PROFILES` and `OAUTH` for that command. The step name on line 159 lists the same old set.
- Proposed solution: Add `OAUTH=$OAUTH COMPOSE_PROFILES=$COMPOSE_PROFILES` to the echoed command and `OAUTH` to the step name.
- Retest: For an OAuth row, the echoed command contains `OAUTH` and `COMPOSE_PROFILES`.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Class C6: The commit messages do not describe what the commits contain

Root cause: The messages name properties, methods, and a job that differ from the final diff, or leave out what a user can observe.

### F30 minor: The message of commit 71d1f287 names a property and a `requireAuth` method that do not exist: `oauthAllowUnencrypted` and `oauth-bearer` (change-description,correctness,intent-scope)

no line · Confidence: high

- Problem: The names in the code are `oauthAllowUnencryptedConnection` and `oauth`. A reader who copies them from the history gets a property that is ignored and `Invalid authentication method: oauth-bearer`. The project's CONTRIBUTING.md says that commit messages are used to generate the change log.
- Evidence:
  - fact: Commit 71d1f287: "Add oauthToken, oauthTokenProviderClassName and oauthAllowUnencrypted to the connection parameters reference, and list oauth-bearer among the requireAuth methods."
  - fact: `PGProperty.java:499` declares `"oauthAllowUnencryptedConnection"`, and `AuthMethod.java:30` accepts `"oauth"`. A run with `requireAuth=oauth-bearer` fails with the message above.
  - fact: The same commit documents nine properties (`use.md:544-577`); the message lists three.
- Proposed solution: Correct both names, and either list all nine properties or say "the oauth* connection properties".
- Retest: Every property and method name in the commit messages, or in the message that replaces them on merge, exists in `PGProperty` or `AuthMethod`.
- Introduced by: 71d1f287c7dd94e75038246fe3a8e47c8c61ead6

### F31 minor: The CI commit says that OAuth tests run in a separate job, but the diff adds a matrix axis and puts them on the shared coverage job (change-description)

no line · Confidence: high

- Problem: A reader who looks for the OAuth job finds none. The message also hides that the coverage job now depends on Keycloak and the validator download.
- Evidence:
  - fact: Message of 1d557aba: `ci: add job for OAuth tests run` and `OAuth tests require specific setup, so run them in separate job.`
  - fact: `matrix.mjs:201-209` adds an `oauth` axis with `no`, `smoke`, and `all`, and lines 402-403 pin `oauth: {value: 'smoke'}` on the coverage row, next to SSL, GSS, and replication. `main.yml` gains no job.
- Proposed solution: Describe the axis, for example `ci: add an oauth axis to the test matrix`, with a body that says what `smoke` and `all` run and that the coverage job runs `smoke`.
- Retest: The commit message describes a matrix axis and names the coverage job, or the diff adds a separate job.
- Introduced by: 1d557abaae39c44838b266a3312c376d1ca57c73

## Held until the code is settled

### F32 minor: The feature commit does not say what a user can now set or which connections the driver refuses (change-description)

no line · Confidence: high

- Problem: This commit is the record of a new public API. It mentions "two options" and leaves out the property names, the plugin interface, the `oauth` value of `requireAuth`, and the refusal to send a token over an unencrypted connection. It also misspells "bearer".
- Evidence:
  - fact: The whole body of 0895f0f6: `Add OAuth berarer authentication support introduced in PostgreSQL 18. Introduce two options for that flow: 1. Static token 2. Token provider interface`.
  - fact: The commit adds nine connection properties (`PGProperty.java:484-559`), two public types in `org.postgresql.plugin`, and `requireAuth=oauth`. It fails without TLS or GSS encryption unless `oauthAllowUnencryptedConnection=true`, and under `channelBinding=require`.
- Proposed solution: Add what a user observes: `oauthToken` and `oauthTokenProviderClassName` as the two token sources, `requireAuth=oauth`, the encryption requirement and the property that turns it off, and the conflict with `channelBinding=require`. Fix "berarer".
- Retest: The commit body names both token properties, `requireAuth=oauth`, and the encryption requirement, and has no "berarer".
- Introduced by: 0895f0f6b0696470420fe44cbbe99a8eedbdb66d

## Older than this change

### F49 major, pre-existing: Without GSS encryption, `requireAuth=gss` and `requireAuth=sspi` reject every successful login that goes through Java GSSAPI (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1060-1072` (outside the diff) · Confidence: high

- Problem: The driver completes the GSSAPI exchange, and the server accepts it. The driver then takes the login for one without authentication and drops the connection with "Authentication method is not allowed by requireAuth". A list that only forbids `none`, such as the documented example `requireAuth=!password,!none`, fails the same way.
- Evidence:
  - fact: The `AUTH_REQ_GSS`/`AUTH_REQ_SSPI` branch returns from `MakeGSS.authenticate(false, …)` without calling `setFinishedAuthenticationRequests()`. `GssAction` reads the `AuthenticationGSSContinue` messages itself (`GssAction.java:155-163`), so the call in the `AUTH_REQ_GSS_CONTINUE` branch (`ConnectionFactoryImpl.java:1079`) does not run for them either.
  - fact: On `AuthenticationOk`, `ConnectionFactoryImpl.java:1209-1210` then runs `AuthMethod.checkAuth(authMethods, AuthMethod.NONE)`.
  - fact: Run against a fake server that requests GSS, sends one `AuthenticationGSSContinue`, and sends `AuthenticationOk`, with `GSSManager` mocked to return a context that is established after one reply: `requireAuth` unset, `gss,none`, and `!password` connect; `gss`, `!none`, and `!password,!none` throw. The same exchange started by an SSPI request connects with `sspi,none` and throws with `sspi`.
  - fact: Over GSS encryption, the same GSS login connects with `requireAuth=gss`, because the encryption has already set the flag.
  - fact: The change does not touch this branch. The same runs give the same results at the merge base.
  - inference: The run used a mocked GSS context, not a Kerberos server. By reading, a real exchange with mutual authentication takes the same path, because the loop in `GssAction` reads every reply until the context is established.
- Reproducer:

  ```java
  // Fake server; GSSManager is mocked so that the context is established after one reply.
  // The client sets requireAuth=gss.
  sendAuth(7, "");      // AuthenticationGSS
  readMessage();        // the GSS token
  sendAuth(8, token);   // AuthenticationGSSContinue
  sendAuth(0, "");      // AuthenticationOk
  // current:  PSQLException "Authentication method is not allowed by requireAuth"
  // expected: connected
  ```

- Proposed solution: In the Java GSSAPI branch, record that GSS or SSPI completed when `MakeGSS.authenticate(false, …)` returns normally, that is, when the security context is established. If this change replaces the flag as F3 proposes, the new record covers this case.
- Retest: With a GSS exchange that completes, `requireAuth=gss` and `requireAuth=!none` connect; with an SSPI request answered through Java GSSAPI, `requireAuth=sspi` connects. `requireAuth=gss` still fails where the server sends `AuthenticationOk` without requesting any method.
- Disposition: follow_up
- Follow-up: not filed

### F50 minor, pre-existing: For native SSPI, the driver judges completion by the first `AuthenticationGSSContinue` message and not by the state of the security context (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1074-1080` · Confidence: medium

- Problem: A login that needs no reply from the server never sets the flag, so `requireAuth=sspi` rejects it after the server accepted it. A login that needs more than one reply is marked as finished after the first, so an early `AuthenticationOk` passes `requireAuth=sspi`.
- Evidence:
  - fact: `setFinishedAuthenticationRequests()` follows every `continueSSPI` call and nothing else in the SSPI path. `ISSPIClient.continueSSPI` returns `void`, so the caller cannot learn whether the context is complete.
  - fact: Run against a fake server with `SSPIClient` mocked: SSPI request, one continue, `AuthenticationOk` connects with `requireAuth=sspi`; SSPI request and `AuthenticationOk` without a continue throws "Authentication method is not allowed by requireAuth", and connects where `requireAuth` is unset.
  - fact: waffle-jna 1.9.1, which the build resolves, passes only the request flag 2048 to `InitializeSecurityContext` in `WindowsSecurityContextImpl.initialize`, and reports through `isContinue()` whether another round is needed. The driver does not call it.
  - inference: 2048 is `ISC_REQ_CONNECTION`, so the driver does not request mutual authentication. Kerberos can then complete with the client's first token, and the server has no token to send back. This was not run: native SSPI needs Windows.
  - fact: The change does not touch the SSPI logic. The same runs give the same results at the merge base.
  - inference: The early `AuthenticationOk` in a longer exchange was not run with a real security context. It follows from the flag being set after the first `continueSSPI`, whatever the context reports.
- Reproducer:

  ```java
  // Fake server; SSPIClient is mocked. The client sets requireAuth=sspi.
  sendAuth(9, "");      // AuthenticationSSPI
  readMessage();        // the only token of a one-step exchange
  sendAuth(0, "");      // AuthenticationOk
  // current:  PSQLException "Authentication method is not allowed by requireAuth"
  // expected: connected, if the security context is complete
  ```

- Proposed solution: Decide completion from the security context: after `startSSPI` and after each `continueSSPI`, ask the client whether the context needs another round, and record the method as completed once it does not. `ISSPIClient` has to expose that state, which `SSPIClient` can read from `isContinue()`.
- Retest: With `requireAuth=sspi`: an SSPI context complete after its first token connects when `AuthenticationOk` follows directly, and a context that still needs a round after the first `AuthenticationGSSContinue` is rejected when `AuthenticationOk` follows.
- Disposition: follow_up
- Follow-up: not filed

### F51 minor, pre-existing: `requireAuth` accepts every authentication method when its value forbids all of them (security)

`pgjdbc/src/main/java/org/postgresql/core/AuthMethod.java:66` · Confidence: high

- Problem: A value that rejects all seven methods, or one that names none, such as `,`, turns the check off. The driver then sends a cleartext password, or accepts a server that skips authentication, although the setting forbids both.
- Evidence:
  - fact: `parseRequireAuth` returns `null` for an empty set, and `isAllowed` reads `null` as "no restriction" (`AuthMethod.java:70`).
  - fact: Run against a fake server with `requireAuth=!none,!password,!md5,!gss,!sspi,!scram-sha-256,!oauth`: a trust login, a cleartext password login, and an OAuth login all connect. With `requireAuth=,`, the trust and the password login connect.
  - fact: The merge base has the same line. There, forbidding the six methods that existed before `oauth` let a trust login connect; at the head that value rejects it.
- Reproducer:

  ```java
  props.setProperty("requireAuth", "!none,!password,!md5,!gss,!sspi,!scram-sha-256,!oauth");
  DriverManager.getConnection(url, props); // the server requests a cleartext password
  // current:  the password is sent, and the connection succeeds
  // expected: PSQLException "Authentication method is not allowed by requireAuth"
  ```

- Proposed solution: Return the set also when it is empty: `return allowedMethods;`. `null` then means only that `requireAuth` is not set.
- Retest: With all seven methods negated, a cleartext password request, an OAUTHBEARER request, and an `AuthenticationOk` without a request are each rejected. `requireAuth=,` does not allow a cleartext password login or a login without authentication.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- The texts of RFC 7628, RFC 6750, and the PostgreSQL 18 documentation, and libpq's behavior, were not available: a finding that turns on their exact wording could change.
- The integration tests against PostgreSQL 18 and Keycloak, the Docker setup, and the CI matrix were read, not run: a failure there would be a further finding.
