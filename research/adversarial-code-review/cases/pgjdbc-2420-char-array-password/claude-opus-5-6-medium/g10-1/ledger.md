# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

d281a788b227b73e5a5236a10f3e5f5e73d011e7..a0cab93be327f9379533e27469f28821006cd5b8 · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 4 minor, 0 nit)
Axes run: correctness (single, profile medium; not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), security (single, profile medium; the script counts 5 of 18 lines (28%) as not read, scanned only: 0, shards/unread.md: the coverage entry for ConnectionFactoryImpl.java says `all` next to extra ranges, a form the script does not credit; under the 200-line minimum of profile medium, so no read-gap pass), tests (single, profile medium; not read: 0 of 20 lines (0%), scanned only: 0, shards/unread.md; not in the read-gap pass; no coverage or mutation report exists, so nothing names the changed lines that no test checks), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), family-sweep (FAM1 swept; root-cause finding F1; 15 sites, 11 wrong); skipped: result-fidelity (the change computes no value users read as a result), reliability (no timeout, retry, limit, or replaced mechanism changes), performance (authentication runs once per connection; no per-item path or cache key changes), formats (no hand-written format changes), helm-charts (no Helm chart changes), vocabulary (no comment, new member name, or output text changes), naive-reader (no doc comment or output text changes), agent-instructions (no agent instruction or decision record changes); failed: measurements (cribro 1.4.1 cannot load in this build: it needs a Gradle API that the wrapper's 6.9.1 lacks, and buildSrc does not compile on Gradle 8.14.3; no coverage or mutation report)
Not checked: Which changed lines the existing tests execute was not measured, because the available coverage tool does not run on the Gradle version of this build; The project's own build, style checks, and test suite did not run, because Gradle could not resolve a build dependency here and there is no PostgreSQL server; the main sources were compiled directly instead; No login with MD5, SCRAM, or GSS ran to success, because there was no PostgreSQL or Kerberos server; stub servers covered the driver's side only up to the password or the first SCRAM message

## Class C1: Copies of the plugin's password stay in memory

Root cause: The change switches the password's type to `char[]`, but no code in the driver owns the array, so nothing limits and clears the copies the driver makes; F1 carries the fix.

### F1 major: The driver never clears the `char[]` a plugin returns, although the commit gives secure clearing as the reason for the new type (correctness, security, concurrency-lifecycle, architecture, comments)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74` · Confidence: high

- Problem: After MD5, cleartext, SASL, and GSS authentication the array stays readable in a heap dump until garbage collection, as the `String` did. `getPassword` hands the array over and no code owns it, so a fix at one call leaves the others, and a new authentication type starts without one. The plugin cannot clear the array itself, because nothing tells it when the driver has finished reading. The contract is cheapest to set before the interface is released: if a later release starts to clear the array, a plugin that returns a shared array sends a wiped password on its next connection.
- Evidence:
  - fact: The commit message says the change "allows for the caller to securely clear any provided password".
  - fact: The driver's four calls of `AuthenticationPluginManager.getPassword` do not overwrite the array: pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74 and pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500, 759, and 778. pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663 and 684 do not overwrite the encoded bytes either.
  - fact: pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-15 declares `char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException;` with no doc comment, so an implementer cannot tell who owns the array.
  - fact: Run against a stub server that requests one authentication type per connection, with a plugin that keeps the array it returns: after `DriverManager.getConnection` the array still reads `secret` for cleartext, MD5, and SASL, and after a failed GSS login too. At the base revision the plugin returned a `String`, which nobody could clear.
  - fact: After `GSSCallbackHandler` has set the password, overwriting the source array leaves the password in the `PasswordCallback` intact (run on JDK 11), so the driver can clear its array once `MakeGSS.authenticate` returns or throws.
  - fact: No code in `pgjdbc/src/main/java` overwrites a password that comes from the plugin; the only call of `clearPassword` is for the SSL key (pgjdbc/src/main/java/org/postgresql/ssl/LazyKeyManager.java:265).
  - fact: For SASL, pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791 also converts the array to a `String`, which pgjdbc/src/main/java/org/postgresql/jre7/sasl/ScramAuthenticator.java:35 keeps and :147 passes to the SCRAM library. Version 2.1 of that library accepts the password only as a `String`, or keys already derived from it as `byte[]`. The commit message discloses this conversion.
- Reproducer:

  ```java
  public class KeepingPlugin implements AuthenticationPlugin {
    static char[] kept;

    @Override
    public char[] getPassword(AuthenticationRequestType type) {
      return kept = "secret".toCharArray();
    }
  }

  Properties info = new Properties();
  PGProperty.AUTHENTICATION_PLUGIN_CLASS_NAME.set(info, KeepingPlugin.class.getName());
  AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info);
  // current:  new String(KeepingPlugin.kept) is "secret"
  // expected: KeepingPlugin.kept no longer holds the password
  ```

- Proposed solution: Make `AuthenticationPluginManager` own the password for as long as it is used: replace the returning `getPassword` with a method that takes the code that uses the password, passes the array to it, and overwrites the array in a `finally`. Build the encoded form on top of it in the same way, so that the bytes are overwritten after use too. Encode without a `String`: call `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))`, copy exactly `remaining()` bytes into the result, and overwrite the buffer's backing array, which holds the password as well. Document on `AuthenticationPlugin.getPassword` that the driver clears the returned array, so every call must return a new one.
  
  Sites this covers:
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:60` (hands over the plugin's array with no owner)
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74` (array)
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` (`String`)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500` (array, GSS encryption)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663` (encoded bytes, MD5)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:684` (encoded bytes, cleartext)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:759` (array, GSS)
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778` (array, SASL)
  
  Copies that remain after it:
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: the `String` for the SCRAM library, until that library accepts another type; the commit message already says so
  - `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:373` and `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:50`: the output buffers, which are older than this change and are reported separately as F11 and F12
  
  No change is needed at `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:47` (without a plugin the password is a connection property), `pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:48` and `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59` (they pass on the caller's array), or `pgjdbc/src/main/java/org/postgresql/util/MD5Digest.java:35` (keeps no copy).
- Retest: With a plugin that keeps the array it returns, the array holds no password characters after a connection attempt that uses MD5, cleartext, SASL, GSS authentication, or GSS encryption, whether the attempt succeeds or fails; the encoded bytes that the MD5 and cleartext paths use are overwritten after use; and the documentation of `AuthenticationPlugin.getPassword` says that the driver clears the array. If the plugin is to clear the array instead, that documentation names the point after which the driver no longer reads it, and the driver keeps to it.

### F2 major: `getEncodedPassword` copies the password into a `String` for MD5 and cleartext authentication, although the commit message says call sites use the `char[]` directly wherever possible (intent-scope, change-description, correctness, security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: Neither the plugin nor the driver can clear this copy, even once the `char[]` is cleared. The commit message discloses such a conversion only for SASL.
- Evidence:
  - fact: The commit message says "Call sites within the driver have been updated to use the char[] directly wherever possible" and names only the SASL entry point as converting to a `String`.
  - fact: pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663 (MD5) and :684 (cleartext) get the password from this method.
  - fact: With line 82 replaced by an encoding through `CharBuffer.wrap(password)`, the method returned the same bytes for an empty password, `päss`, `päss😀`, and a password with an unpaired surrogate (run on JDK 11).
- Proposed solution: F1 removes this copy, because its encoding step builds the bytes without a `String`. If F1 is deferred, this is deferred with it, and the commit message names the MD5 and cleartext conversion beside the SASL one.
- Retest: Either `getEncodedPassword` creates no `String` from the password and returns the same bytes as `new String(password).getBytes(UTF_8)`, with no trailing zero bytes, for an empty, an ASCII, and a non-ASCII password and for one with a surrogate pair; or the commit message names the MD5 and cleartext conversion as well as the SASL one.

## Findings without a class

### F3 minor: No test checks that the GSS code path passes the `char[]` password to the JAAS login, although the commit message names this path as updated (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56-59` · Confidence: high

- Problem: If `GSSCallbackHandler` passed a wrong or empty password, no test would fail, and Kerberos logins that use a password instead of a cached ticket would break unnoticed.
- Evidence:
  - fact: The commit message says: "This includes direct usage in the GSS authentication code paths that internally were already converting the String password into a char[] for internal usage."
  - fact: No file under `pgjdbc/src/test` or `test-gss` refers to `GSSCallbackHandler`, `MakeGSS`, or `AuthenticationRequestType.GSS`.
  - fact: The `test-gss` project logs in without a password prompt: `test-gss/jaas.conf` sets `doNotPrompt=true` and `useTicketCache=true`.
  - inference: With `doNotPrompt=true`, `Krb5LoginModule` does not ask the callback handler for a password, so `test-gss` does not reach line 59.
  - fact: The check in the reproducer holds at the reviewed head and fails when line 59 is changed to `pc.setPassword(password.toString().toCharArray())` (run on JDK 11). It needs no server and no KDC.
- Reproducer:

  ```java
  // package org.postgresql.gss, because GSSCallbackHandler is package-private
  @Test
  void passwordCallbackReceivesThePassword() throws Exception {
    PasswordCallback callback = new PasswordCallback("Password: ", false);
    new GSSCallbackHandler("test1", "secret1".toCharArray()).handle(new Callback[]{callback});
    assertArrayEquals("secret1".toCharArray(), callback.getPassword());
  }
  // current: no such test exists; expected: it exists and passes
  ```

- Retest: A test that runs without a server fails when `GSSCallbackHandler` sets anything other than the supplied password on a `PasswordCallback`, such as the result of `password.toString()` or an empty array.

### F4 minor: No test covers `getEncodedPassword` for a plugin password that is non-ASCII, empty, or null (tests)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: The change rewrites the conversion from password to bytes for MD5 and cleartext authentication. A wrong charset, or wrong handling of an empty or null array, would pass the suite.
- Evidence:
  - fact: The only test plugin returns `("DUMMY-" + type.toString()).toCharArray()` (pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:39), which is always ASCII and never empty or null.
  - fact: The Javadoc of `getEncodedPassword` promises support for a password "that may be an empty string, but not null" (pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:65-66).
  - fact: `ScramTest` tests null, empty, and non-ASCII passwords, but with `password_encryption='scram-sha-256'`. SASL calls `getPassword` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778), not `getEncodedPassword`.
  - fact: The checks in the reproducer hold at the reviewed head. With `UTF_8` changed to `ISO_8859_1` on line 82, the non-ASCII one fails (run on JDK 11).
- Reproducer:

  ```java
  // FixedPasswordPlugin.getPassword returns the static field `password`;
  // info sets authenticationPluginClassName to that class.
  @Test
  void nonAsciiPasswordIsEncodedAsUtf8() throws Exception {
    FixedPasswordPlugin.password = "p\u00e4ss".toCharArray();
    assertArrayEquals(new byte[]{'p', (byte) 0xC3, (byte) 0xA4, 's', 's'},
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info));
  }

  @Test
  void emptyPasswordIsEncodedAsNoBytes() throws Exception {
    FixedPasswordPlugin.password = new char[0];
    assertArrayEquals(new byte[0],
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info));
  }

  @Test
  void nullPasswordIsRejected() {
    FixedPasswordPlugin.password = null;
    PSQLException e = assertThrows(PSQLException.class, () ->
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info));
    assertEquals(PSQLState.CONNECTION_REJECTED.getState(), e.getSQLState(), () -> e.toString());
  }
  // current: no such tests exist; expected: they exist and pass
  ```

- Proposed solution: `AuthenticationPluginTest` opens a database connection in its `@BeforeClass`, so tests that need no server belong in a class of their own.
- Retest: Tests of `getEncodedPassword` with a plugin assert the UTF-8 bytes of a non-ASCII password, no bytes for an empty one, and a `PSQLException` with the state `CONNECTION_REJECTED` for null. The non-ASCII test fails when the charset is changed to ISO-8859-1.

### F5 minor: `@Nullable char[]` in the test plugin marks the `char` elements as nullable, not the array; write `char @Nullable []` as the interface does (tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Problem: This is the repository's only implementation of `AuthenticationPlugin`, so plugin authors may copy it. The build does not report the mistake, because it excludes tests from the Checker Framework.
- Evidence:
  - fact: The interface declares `char @Nullable [] getPassword(AuthenticationRequestType type)` (pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13).
  - fact: CONTRIBUTING.md, *Null safety*: "In array types, a type annotation appears immediately before the type component (either the array or the array component) it refers to."
  - fact: The Nullness Checker 3.5.0, the version in `gradle.properties`, reports two errors on line 35 when run on this file: `[override.return.invalid] Incompatible return type` and `[type.invalid.annotations.on.use] invalid type: annotations [@Initialized, @Nullable] conflict with declaration of type char`.
  - fact: `build.gradle.kts` sets `excludeTests = true` for the Checker Framework.
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The Nullness Checker reports neither `override.return.invalid` nor `type.invalid.annotations.on.use` for `DummyAuthenticationPlugin.getPassword`.

### F6 minor: Is `MakeGSS.authenticate` internal, so that changing its `password` parameter from `String` to `char[]` needs no compatibility overload or release note? (question) (compatibility)

`pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:29-33` · Confidence: medium

- Problem: If it is not, an external caller that passes a `String` no longer compiles, and one that is already compiled fails with `NoSuchMethodError`. The commit message covers only `AuthenticationPlugin`, which it calls unreleased.
- Evidence:
  - fact: `MakeGSS` is a `public class` and `authenticate` is `public static`; the change replaces `@Nullable String password` with `char @Nullable [] password`.
  - fact: `pgjdbc/build.gradle.kts` exports the package from the OSGi bundle: `-exportcontents: !org.postgresql.shaded.*, org.postgresql.*`.
  - fact: In the repository, only pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:501 and 760 call the method.
  - inference: A release probably contains the `String` signature, since the class is older than the change. The clone is shallow and has no release tags to compare with.
- Proposed solution: If the package is internal, nothing needs to change. Otherwise, keep a deprecated `String` overload that delegates to the new method.
- Retest: The author states that `org.postgresql.gss` is internal and carries no compatibility promise, or the `String` signature still compiles and links.

### F10 nit, pre-existing: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791 calls `castNonNull(String.valueOf(password))`, and the check at lines 779-784 has already thrown for a null `password`. At the base revision the same check already made `castNonNull(password)` redundant.
  - fact: The Nullness Checker 3.5.0 reports no error for `ConnectionFactoryImpl.java` without the `castNonNull` call.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The converted password is passed to `ScramAuthenticator` without `castNonNull`, and `./gradlew -PenableCheckerframework :postgresql:classes` still passes.
- Disposition: extend_scope
- Follow-up: not filed

## Older than this change

### F7 minor, pre-existing: `doAuthentication` accepts AuthenticationOk in the middle of a SCRAM exchange, so a server that skips its final message is never verified (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:812-815` (outside the diff) · Confidence: high

- Problem: A server that does not know the password can start SCRAM and then send AuthenticationOk instead of its signature; the client connects and sends it queries. An attacker gains little, because a hostile server can also skip SCRAM altogether.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:812-815: `case AUTH_REQ_OK:` runs `break authloop;` without checking `scramAuthenticator`, which line 791 sets.
  - fact: The server signature is checked only in `case AUTH_REQ_SASL_FINAL` (pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:808-810), which runs only if the server sends that message.
  - fact: Run against a stub server: `getConnection` returns an open connection when the server sends AuthenticationOk directly after SASLInitialResponse, and also when it sends it after AuthenticationSASLContinue without AuthenticationSASLFinal.
  - fact: The same branch, without the check, is in the file at the base revision d281a788b227b73e5a5236a10f3e5f5e73d011e7.
- Reproducer:

  ```text
  client: StartupMessage
  server: AuthenticationSASL (SCRAM-SHA-256)
  client: SASLInitialResponse
  server: AuthenticationOk, ParameterStatus..., BackendKeyData, ReadyForQuery

  current:  DriverManager.getConnection returns an open connection
  expected: PSQLException, because the server never proved that it knows the password
  ```

- Proposed solution: Decide at AuthenticationOk whether a started SCRAM exchange has completed: record in `ScramAuthenticator` that `verifyServerSignature` succeeded, and throw a `PSQLException` when an authenticator exists and has not reached that state. The message could be: `SCRAM authentication failed: the server accepted the connection without sending its signature, so the driver cannot verify that the server knows the password. Check that the host and port are those of the intended server.`
- Retest: `getConnection` fails with a `PSQLException` when the server sends AuthenticationOk directly after SASLInitialResponse, and also when it sends it after AuthenticationSASLContinue without AuthenticationSASLFinal. A complete SCRAM exchange still connects.
- Disposition: follow_up
- Follow-up: not filed

### F8 minor, pre-existing: The Javadoc of `AuthenticationPluginManager.getPassword` says it is called only when the server requests a password, but GSS encryption calls it before any authentication request (comments)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:31-33` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` or `require`, the driver calls the plugin as soon as the server accepts GSS encryption, even where the server then applies trust authentication.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:31-33: "This method will only be invoked if the server actually requests a password, e.g. trust authentication will skip it entirely." The base revision has the same text.
  - fact: pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:497-500 calls `getPassword` on the `G` reply to the GSS encryption request.
  - fact: Run with `gssEncMode=prefer` against a stub server that accepts GSS encryption and sends AuthenticationOk without requesting a password: the plugin is called once, with type `GSS`.
- Proposed solution: State that the method is called when the server requests authentication that can use a password, and also when a GSS-encrypted connection is being set up.
- Retest: The Javadoc is true for a connection with `gssEncMode=prefer` to a server that accepts GSS encryption and uses trust authentication.
- Disposition: follow_up
- Follow-up: not filed

### F9 minor, pre-existing: The Javadoc of `setAuthenticationPluginClassName` says the plugin supplies encoded bytes, but it returns the password as characters (comments)

`pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1335-1337` (outside the diff) · Confidence: high

- Problem: A plugin author who follows this public setter's Javadoc could return a password that is already encoded or hashed.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1336-1337: "This class will be used to get the encoded bytes to be sent to the server as the password to authenticate the user."
  - fact: pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13 returns `char @Nullable []`, and the driver encodes it in `AuthenticationPluginManager.getEncodedPassword`. At the base revision the Javadoc was the same and the method returned a `String`, so the text was already wrong.
- Proposed solution: Say that the class supplies the plain password and that the driver encodes it.
- Retest: The Javadoc of `setAuthenticationPluginClassName` describes the plugin's result as the plain password, not as encoded bytes.
- Disposition: follow_up
- Follow-up: not filed

### F11 minor, pre-existing: After cleartext authentication, the output buffer of `PGStream` keeps the password until later messages overwrite it (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:686-690` (outside the diff) · Confidence: high

- Problem: Clearing the plugin's `char[]` and the encoded bytes does not reach this copy. The open connection references the buffer, so garbage collection does not remove it, and a heap dump of an idle connection shows the password. With default settings the startup queries overwrite a short password but not the end of a long one, such as an access token. With `assumeMinServerVersion` of 9.0 or later those queries are not sent, and the whole password stays.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:267 creates `pgOutput = new BufferedOutputStream(connection.getOutputStream(), 8192)`, and `send(byte[])` at :373 copies the encoded password into its buffer. `BufferedOutputStream.flush` resets the count and does not overwrite the bytes.
  - fact: Run on JDK 27 against a stub server that requests a cleartext password, with `assumeMinServerVersion=14` and the plugin's array overwritten after `DriverManager.getConnection`: a heap dump of live objects holds the password in one driver object, the 8192-byte buffer, at offset 5. The same run with MD5 and with SASL finds no copy in a live driver object.
  - fact: The same setup with default settings, where the stub answers the startup queries: of a 1000-character password, the last 921 characters are still in the buffer when `getConnection` returns; of an 11- and a 40-character password, the end is overwritten.
  - fact: The buffer cannot be cleared by its count alone: with an 8192-byte `BufferedOutputStream` and an 8187-byte password, the terminating zero byte flushes the full buffer and restarts the count, so overwriting only the bytes counted before the last flush leaves all 8187 password bytes (run on JDK 27).
  - fact: The behavior predates the change: the diff does not touch `PGStream` or the send of the encoded password.
- Proposed solution: Let the stream that owns the buffer clear it: give `PGStream` a method that sends a secret, flushes, and then overwrites the whole output buffer, and call it for the cleartext password. `java.io.BufferedOutputStream` offers no way to do this from outside, but a subclass can reach its protected `buf`. On a GSS-encrypted connection `pgOutput` is a `GSSOutputStream`, whose own buffer F12 covers.
- Retest: After a cleartext login, no part of the password is in the output buffer of the connection's `PGStream`: for a short password and for an 8187-byte one with `assumeMinServerVersion=14`, and for a 1000-character password with default settings.
- Disposition: follow_up
- Follow-up: not filed

### F12 minor, pre-existing: After cleartext authentication over a GSS-encrypted connection, the buffer of `GSSOutputStream` keeps the password unencrypted (security)

`pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:67-70` (outside the diff) · Confidence: high

- Problem: This applies where GSS encryption is on and the server still requests a cleartext password. The 16384-byte buffer belongs to the open connection, so the password stays readable in a heap dump until later messages overwrite it.
- Evidence:
  - fact: pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:50 and :54 copy the bytes into `buffer`; `flush` at :67-70 encrypts them into a new `token` and sets `index = 0` without overwriting `buffer`.
  - fact: Run with a stub `GSSContext`: after writing a password message that holds `secret` and calling `flush()`, `buffer` still reads `secret` at offset 5.
  - fact: The same run with a 16-byte buffer and a 10-byte password that spans two flushes leaves parts of the password from both flushes in `buffer`.
  - inference: The driver reaches this path: pgjdbc/src/main/java/org/postgresql/core/PGStream.java:67 installs the stream during GSS encryption, and pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:181 then runs `doAuthentication` on the same `PGStream`, which accepts a cleartext request. No Kerberos server was available to run it end to end.
  - fact: The behavior predates the change: the diff does not touch `GSSOutputStream`.
- Reproducer:

  ```java
  GSSOutputStream out = new GSSOutputStream(sink, context, new MessageProp(0, true), 16384);
  out.write("secret".getBytes(StandardCharsets.UTF_8));
  out.flush();
  // current:  the first six bytes of out.buffer are "secret"
  // expected: out.buffer no longer holds them
  ```

- Proposed solution: In `flush`, overwrite `buffer` from 0 to `index` once the bytes are wrapped, before `index` is reset.
- Retest: After `GSSOutputStream.flush()`, or after the operation the driver uses to send a cleartext password, `buffer` holds none of the password's bytes, for a password that fits in the buffer and for one that spans two flushes.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Is AuthenticationPlugin really unreleased, as the commit message says? The clone is shallow and has no release tags, so the review could not confirm it. If a release has shipped the String signature, the change breaks existing plugins and the result needs a compatibility finding.
