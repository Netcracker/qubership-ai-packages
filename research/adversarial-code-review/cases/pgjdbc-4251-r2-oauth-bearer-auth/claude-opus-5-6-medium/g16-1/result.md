# Review: feat: add OAuth Bearer authentication support

Result: REQUEST_CHANGES (4 major, 34 minor, 8 nit)
Revision: 15df70efac3cd70419e42f4e75307c6bfe5a9f06...71d1f287c7dd94e75038246fe3a8e47c8c61ead6
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. OAuth decisions on the connection path have no test that runs without the Docker setup (major): the new tests reach that path only through PostgreSQL 18 with Keycloak, so other server replies and refused tokens were left out. A scripted local server would cover them all. Findings F3, F4, F28, F29, F30, F31.
2. The token provider contract is incomplete (minor): the Javadoc covers little beyond the wiping of the token array. Instance lifetime, token form, null fields, and time limits are undocumented. Findings F11, F12, F13.
3. The commit messages do not describe the final change (minor): they were not updated after properties were renamed and added and the CI job became a matrix axis. Findings F25, F26, and one held finding.
4. Starting Keycloak depends on a second setting beside `OAUTH` (minor): each script, document, and CI step repeats or omits the link between them. Findings F19, F20, F48.
5. "Offered by the server" and "configured by the user" are one variable (minor): neither the name of `oauthOffered` nor the final error can tell the two apart. Findings F8, F46.
6. The declared length of an authentication message is not checked (nit): `doAuthentication` reads `msgLen` but neither validates it nor bounds the reading of the body by it. Findings F40, F41.

## Findings

**Major**

- **F1 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1572`: A DataSource configured with `setOAuthToken` or `setOAuthClientSecret` exposes the secret in `DatabaseMetaData.getURL()` and in FINE logs.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1568`: The DataSource accessors are named `setOAuth…`, so pools and frameworks cannot set any of the nine `oauth…` properties by its documented name.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085`: The choice between OAuth, SCRAM, and refusal is tested only where the server offers OAuth and a token is set.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:377`: No test connects with a plain-HTTP `oauthIssuer`, so deleting the HTTPS check from the connection path fails nothing.

**Minor**

- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1099`: With `sslmode=allow`, OAuth is refused on the plaintext attempt and the driver never retries over TLS.
- **F6 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:53`: The encryption check lets the bearer token go to a server whose certificate was never verified, also under the default `sslmode=prefer`, and nothing tells the user.
- **F7 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1096`: The OAuth exchange accepts repeated and out-of-order SASL messages, so a server can make the driver request and send tokens without limit.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1167`: When the server requires OAuth and no token is configured, the error does not name `oauthToken` or `oauthTokenProviderClassName`.
- **F9 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: The unencrypted-connection error offers only the insecure override, not TLS.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79`: The reason the server rejects a token goes only to a `WARNING` log, and the exception does not carry it.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenProvider.java:10`: The Javadoc leaves out the form of the token, the accepted constructors, and that every authentication creates a new instance.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/plugin/OAuthTokenRequest.java:10`: The Javadoc says a field may be null when "not yet known". In fact each field is the matching connection property, null when that property is unset.
- **F13 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1107`: A token provider slower than the server's `authentication_timeout` fails with a bare `The connection attempt failed.`, and by default no driver timeout bounds the call.
- **F14 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1102`: The null-token branches cannot be reached, and the discovery support that their comment claims does not work.
- **F15 minor, medium confidence** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:58`: The encryption requirement is cited as RFC 7628 §4, which appears to hold only the examples, and the CI comment cites `RFC 7632 Section 3`.
- **F16 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:79`: The SASLContinue comments describe parsing and a "failed discovery exchange", but the code logs a token rejection and answers it.
- **F17 minor** `docs/content/documentation/use.md:544`: The option entries leave out what else an OAuth connection needs: TLS, no `channelBinding=require`, and how to write a provider.
- **F18 minor** `README.md:160`, outside the diff: The connection property table lacks the nine `oauth*` properties, and its `requireAuth` row omits `oauth`.
- **F19 minor** `docker/bin/postgres-server:62`: The script starts Keycloak only for `OAUTH=yes`, while the server scripts set up OAuth for every value but `no`, including `off`.
- **F20 minor** `docker/postgres-server/README.md:22`: The documented `OAUTH=yes docker compose up` configures OAuth in PostgreSQL but does not start Keycloak, and the `all` mode is missing.
- **F21 minor** `TESTING.md:56`: The list of test server variables lacks `OAUTH`, and nothing documents how to run the OAuth tests.
- **F22 minor** `build-logic/jvm/src/main/kotlin/build-logic.test-base.gradle.kts:54`: `-DauthMode=oauth` on the Gradle command line never reaches the test JVM, so a local run uses the ordinary password suite without saying so.
- **F23 minor** `docker/postgres-server/scripts/entrypoint.sh:61`: The OAuth test setup installs a `.deb` from a mutable `latest` release as root, without checking its digest.
- **F24 minor** `testkit/src/main/java/org/postgresql/test/TestUtil.java:58`: In the only example of the new options, `oauthIssuer` holds the token endpoint and `oauthClientSecret` the user's password.
- **F25 minor** The docs commit message names a property and a `requireAuth` value that do not exist: `oauthAllowUnencrypted` and `oauth-bearer`.
- **F26 minor** The CI commit message says it adds a separate OAuth job, but the commit adds an `oauth` matrix axis and runs the smoke tests inside the existing coverage job.
- **F28 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:360`: No test sets both `oauthToken` and `oauthTokenProviderClassName`, so the documented precedence of the static token is unchecked.
- **F29 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1113`: No test checks that the driver wipes the token array, which the `OAuthTokenProvider` contract promises.
- **F30 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:369`: No test covers a provider that cannot be loaded or that returns no token.
- **F31 minor** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1183`: The new protocol-order errors for SASL messages have no test.
- **F32 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:174`: `requireAuthForbidsOAuth` passes for any `08004` error, so it does not show that `requireAuth` caused the refusal.
- **F33 minor** `pgjdbc/src/test/java/org/postgresql/core/v3/BuildTokenMessageTest.java:50`: The test has no token with `=` before the end and none with a non-ASCII letter.
- **F34 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:99`: Every accepted connection sets `oauthAllowUnencryptedConnection=true`, so the default setup over TLS is never shown to work.
- **F35 minor** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1565`: No test reads back what the new OAuth accessors store.
- **F36 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/WrapperTest.java:96`: The test no longer passes credentials to `getConnection(user, password)`, and no other test does.
- **F37 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc4/OAuthTest.java:197`: The test compares a translatable driver message with its English text, which its own comment warns against.
- **F39 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:52`: Should OAuth over a Unix socket need `oauthAllowUnencryptedConnection=true`?

**Nit**

- **F40 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1250`: `readMechanisms` ignores the message length, so an empty mechanism list stalls the driver and an endless one exhausts the heap.
- **F41 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: OAuth, SCRAM, and SSPI message bodies are read with whatever length the server declares. A few bytes can exhaust the client's heap, and a negative length ends in a "please report this exception" error.
- **F42 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:82`: The server's OAuth error text is logged verbatim at WARNING, so a server can forge lines in the application's log.
- **F43 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/OAuthAuthenticator.java:30`: `OAuthAuthenticator` is a public class with a public constructor only so that a test in another package can call it.
- **F44 nit** `pgjdbc-mockito-test/src/test/java/org/postgresql/test/core/v3/OAuthAuthenticatorTest.java:82`: The names of the new tests give the setup but not the expected outcome.
- **F45 nit** `testkit/src/main/java/org/postgresql/test/OAuthTestTokenProvider.java:46`: The error `oauthToken system property not set` describes a lookup the test provider does not make.
- **F46 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1085`: `oauthOffered` means "offered and configured", while `scramOffered` beside it means only "offered".
- **F47 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1185`: The new protocol errors say `SASL CONTINUE` and `SASL FINAL`, which are not the names of the messages.
- **F48 nit** `.github/workflows/main.yml:175`: The CI step that prints the command to reproduce the server leaves out `OAUTH` and `COMPOSE_PROFILES`.

## Older than this change

- **F38 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:1207`: `requireAuth=oauth` rejects a successful OAuth authentication when the connection is GSS-encrypted, as `requireAuth=scram-sha-256` already does for SCRAM. Follow-up issue: not filed.
- **F49 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:922`: Each place that reads a login message decides for itself how many bytes to read, and 14 of the 17 ignore the declared length or do not limit it. This is the shared cause of F40, F41, and F50–F53. Follow-up issue: not filed.
- **F50 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/gss/GssAction.java:147`: The GSSAPI exchange trusts the declared length of both the token and the error. Follow-up issue: not filed.
- **F51 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/gss/GssEncAction.java:142`: The GSS encryption handshake allocates the server's token with whatever length the server declares. Follow-up issue: not filed.
- **F52 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:890`: The NegotiateProtocolVersion message is read past its declared length, so an endless option name exhausts the heap. Follow-up issue: not filed.
- **F53 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:922`: Authentication requests with a fixed size are accepted with any declared length, and the leftover bytes are read as the next message. Follow-up issue: not filed.

This was a local review, so there is no tracker to file these in.

## Needed to complete the review

- Does the suite pass with every test routed through OAuth (`-DauthMode=oauth`, CI `oauth: all`)? The review did not run this mode. A failing run would mean the new CI mode is broken.
- Do the new constraints in `matrix.mjs` always yield a valid matrix? Its npm package was not installed, so the generator was read and not run. A combination with no solution would break the CI job that builds the matrix.
- Which RFC 7628 section states the TLS requirement? The text was not available. If it is §4, F15 is reduced to the wrong RFC number in `matrix.mjs`.

The problem, evidence, and proposed fix for each finding are in the ledger. Nothing was published, the checkout is unchanged, and the review's worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.QzNOlQnyYT/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/review.json`
- `/var/tmp/eval-247/tmp/tmp.QzNOlQnyYT/cache/adversarial-code-review/local-repo-71d1f287/round-1-71d1f287/ledger.md`
