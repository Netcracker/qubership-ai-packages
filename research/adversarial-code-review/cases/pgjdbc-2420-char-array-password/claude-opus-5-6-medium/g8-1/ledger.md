# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

local:d281a788..a0cab93b · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 2 minor, 1 nit)
Axes run: security (single, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), concurrency-lifecycle (single, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 20 lines, scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), measurements (coverage and mutation ran in a stand-in Gradle 8.14.3 build; without a PostgreSQL server no changed line was executed (0 of 13) and no test reached any of the 7 mutants), family-sweep (FA1 (password copies left in memory), root-cause finding F1); skipped: result-fidelity (the change computes no value users read as a result), reliability (no timeout, retry, limit, or recovery path touched), telemetry (no signal or new failure branch; existing error texts unchanged), performance (the changed code runs once per connection, not per request or item), formats (no format a person writes changed), helm-charts (no Helm chart), vocabulary (no comment, member name, or output text added or changed), naive-reader (no doc comment or output text added or changed), agent-instructions (no instruction or decision-record file changed); failed: none
Not checked: No login was run to success, because there is no PostgreSQL or Kerberos server: AuthenticationPluginTest could not run, and the GSS paths were checked mostly by reading; The Checker Framework did not run, so the nullness annotations were checked by reading only

## Class C1: Nobody owns the password array

Root cause: The change makes the password a mutable array without deciding who owns it after `getPassword` returns, so no code clears it or the copies made from it, and the interface states no rule; F1 carries the fix.

### F1 major: The driver never clears the `char[]` it gets from an `AuthenticationPlugin`, nor the bytes it encodes from it, so the password stays in memory as it did with `String` (correctness,intent-scope,security,concurrency-lifecycle,tests)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:40` · Confidence: high

- Problem: Clearing the password is the stated reason for the interface change, and it happens on no path: MD5, cleartext, SASL, or GSS. The plugin cannot do it instead, because `getPassword` has returned before the driver reads the array and nothing tells the plugin when the driver has finished.
- Evidence:
  - fact: The commit message says the change "allows for the caller to securely clear any provided password". The only code that calls a plugin is the driver (`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:60`, `return authPlugin.getPassword(type);`).
  - fact: `getPassword` hands the bare array to four callers, and none overwrites it: `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74` (MD5 and cleartext), `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500` and `:759` (GSS), and `:778` (SASL). Every `Arrays.fill` under `pgjdbc/src/main/java` is in `SimpleParameterList` or `BatchResultHandler`.
  - fact: The encoded `byte[]` is a second plaintext copy, and no code overwrites it after its last use: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663-665` (MD5) and `:684-690` (cleartext).
  - fact: Run against a scripted local server with a plugin that keeps the array it returns: after `Driver.connect` ended, the array still held the whole password for authentication requests 3 (cleartext), 5 (MD5), 10 (SASL), and 7 (GSS, with a JAAS login module that rejects the login).
  - fact: `PasswordCallback.setPassword` copies its argument: in the GSS run the login module still received the password when the driver overwrote its own array after `MakeGSS.authenticate`. The driver can therefore clear the array at that point.
  - fact: No test can notice: the test plugin returns `("DUMMY-" + type.toString()).toCharArray()` (`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:39`) without keeping a reference, and the test asserts only the request type and that the plugin was called.
  - fact: For SASL, a `String` copy remains even after the array is cleared: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` creates it and `pgjdbc/src/main/java/org/postgresql/jre7/sasl/ScramAuthenticator.java:55` keeps it in a field. The commit message discloses the conversion, and in `com.ongres.scram:client:2.1` the `clientFinalProcessor` overload that takes a password takes it as a `String`; the other one, `(byte[], byte[])`, takes keys already derived from it.
- Reproducer:

  ```java
  static char[] returned;

  public static class KeepingPlugin implements AuthenticationPlugin {
    @Override
    public char[] getPassword(AuthenticationRequestType type) {
      returned = "secret".toCharArray();
      return returned;
    }
  }

  Properties info = new Properties();
  PGProperty.AUTHENTICATION_PLUGIN_CLASS_NAME.set(info, KeepingPlugin.class.getName());
  AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info);
  // current:  returned still holds "secret"
  // expected: returned holds six '\0' characters
  ```

- Proposed solution: Make `AuthenticationPluginManager` the owner of the password. In place of the two methods that return it, pass it to a callback that returns the caller's result, and overwrite the array in a `finally`, for the encoded variant also the `byte[]`. No caller can then forget it, also when authentication throws. A `null` password still has to reach the GSS callers, which need none when a Kerberos ticket is cached. A plugin that returns the same array on every call would send a blanked password on the next one, so the interface has to state the rule (F3). Add a test whose plugin keeps the array it returned.
  
  Places this has to cover:
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:60`: returns the plugin's array with no owner
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74`: array for MD5 and cleartext
  - `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: encoded bytes; the `String` made on the way needs the encoder of F2
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500`: array for GSS encryption
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663`: encoded bytes for MD5
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:684`: encoded bytes for cleartext
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:759`: array for GSS authentication
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778`: array for SASL
  
  Places where a copy remains after this fix:
  - `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` and `pgjdbc/src/main/java/org/postgresql/jre7/sasl/ScramAuthenticator.java:55`: the `String` passed to the SCRAM library; the commit message leaves it to a separate change
  - `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:267` and `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:65`: output buffers, older than this change (F8, F9)
  
  Places that need no change:
  - `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59`: `PasswordCallback` makes its own copy, which the login module can clear
  - `pgjdbc/src/main/java/org/postgresql/util/MD5Digest.java:35`: the second digest overwrites the block buffer
- Retest: A plugin keeps a reference to the array it returns. After the connection attempt ends, the array no longer holds the password for cleartext, MD5, SASL, and GSS requests, both when authentication succeeds and when it fails, including a JAAS login that throws. The encoded `byte[]` for MD5 and cleartext is overwritten after its last use too, also when sending it throws. A test asserts the clearing of the array for one password that is encoded (MD5 or cleartext) and for SASL, and fails when the array is not cleared.

### F2 major: `getEncodedPassword` copies the `char[]` into a `String`, although the commit message says call sites use the `char[]` directly wherever possible (change-description,intent-scope,security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: Every MD5 and cleartext login with a plugin's password creates this copy, and nobody can clear it, so clearing the array would still leave the password in the heap. The commit message names only the SASL conversion as an exception.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`. MD5 (`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663`) and cleartext (`:684`) both get the password through this method.
  - fact: Commit message: "Call sites within the driver have been updated to use the char[] directly wherever possible." It describes a conversion to `String` only for SASL.
  - fact: A direct conversion is possible: on JDK 25, a UTF-8 `CharsetEncoder` that replaces malformed input gave the same bytes as `String.getBytes(UTF_8)` for an empty, an ASCII, and a non-ASCII password, a surrogate pair, and a lone surrogate.
  - fact: `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))` gives the same bytes, but starts with a buffer of about 1.1 bytes per character and replaces it when it is full: for the 5 characters of `päss€` the returned buffer had a capacity of 11 instead of 5. The first buffer, with part of the password, is out of the caller's reach.
- Proposed solution: Encode from `CharBuffer.wrap(password)` with a UTF-8 `CharsetEncoder` into a `ByteBuffer` allocated up front for `maxBytesPerChar()` bytes per character, copy only the encoded bytes into the result, and overwrite the buffer's backing array. Set the encoder to `CodingErrorAction.REPLACE`, since `newEncoder()` reports malformed input where `getBytes` replaces it. The shorter `StandardCharsets.UTF_8.encode(...)` is not enough: for a non-ASCII password it can drop a partly filled buffer that nobody can clear. This fix does not depend on F1, which overwrites the resulting `byte[]` after use.
- Retest: `getEncodedPassword`, or what replaces it, creates no `String` from a plugin's password and leaves no uncleared intermediate buffer, for an ASCII password and for a non-ASCII one such as `päss€`. It returns the same bytes as `new String(password).getBytes(UTF_8)` for both and for an empty password, with no trailing zero bytes.

### F3 minor: `AuthenticationPlugin.getPassword` does not say who owns the returned `char[]` or whether the driver may overwrite it (comments,least-surprise,concurrency-lifecycle,security)

`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-13` · Confidence: high

- Problem: A `String` could be shared safely; a mutable array cannot. A plugin that returns the same array for every connection, for example from a static cache, works only while the driver leaves the array alone, and sends a blanked password on the next connection once the driver clears it. The rule is cheapest to set before the interface is released.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-15` has no doc comment, and the Javadoc of `AuthenticationPluginManager.getPassword` does not mention ownership or clearing. This is the type users implement for the `authenticationPluginClassName` property (`docs/documentation/head/connect.md:589`).
  - fact: The commit message calls the interface "currently unreleased".
  - inference: The driver creates a new plugin instance for each request (`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:54`), so only an array cached outside the instance is shared between connections.
- Proposed solution: Settled by F1: once the driver owns the array, the Javadoc of `getPassword` states that the driver overwrites it after use and that an implementation returns a new array on each call. If F1 is deferred, this is deferred with it, since the text has to match what the driver does.
- Retest: The Javadoc of `AuthenticationPlugin.getPassword` states whether the driver overwrites the returned array and whether an implementation may return the same array twice, and the driver's behavior matches it.

## Findings without a class

### F4 minor: No test checks that a `char[]` password reaches the JAAS `PasswordCallback` on the GSS path (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56-59` · Confidence: high

- Problem: The commit message names the GSS paths as call sites that now use the `char[]` directly. If the handler stopped passing the password on, every existing test would pass and Kerberos logins by password would fail.
- Evidence:
  - fact: Commit message: "This includes direct usage in the GSS authentication code paths that internally were already converting the String password into a char[] for internal usage."
  - fact: No file under `pgjdbc/src/test` mentions `GSSCallbackHandler`, `MakeGSS`, or `AuthenticationRequestType.GSS`. The mutation run, made without a PostgreSQL server, reports for line 59: "no test reaches it: removed call to javax/security/auth/callback/PasswordCallback::setPassword".
  - inference: The separate `test-gss` build logs in through GSS, but `test-gss/jaas.conf` sets `doNotPrompt=true` and `useTicketCache=true`, so `Krb5LoginModule` should not ask the handler for a password.
  - fact: The reproducer needs no server or KDC. It passes at the reviewed head, and fails with "actual array was null" when `pc.setPassword(password)` is removed.
- Reproducer:

  ```java
  // package org.postgresql.gss
  @Test
  public void suppliesThePasswordToThePasswordCallback() throws Exception {
    PasswordCallback callback = new PasswordCallback("Password: ", false);
    new GSSCallbackHandler("test1", "secret1".toCharArray()).handle(new Callback[]{callback});
    // passes at the reviewed head; no existing test fails if setPassword is removed
    assertArrayEquals("secret1".toCharArray(), callback.getPassword());
  }
  ```

- Proposed solution: Add the reproducer as a test in `org.postgresql.gss`, and a second case in which a `null` password is refused with an `IOException`.
- Retest: A test fails when `GSSCallbackHandler.handle` does not set the supplied password on a `PasswordCallback`, and another case asserts that a `null` password is refused with an `IOException`.

### F5 minor, pre-existing: No test passes a non-ASCII password through the rewritten UTF-8 encoding in `getEncodedPassword` (tests)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: MD5 and cleartext authentication depend on this conversion. A wrong charset would lock out users with non-ASCII passwords while the suite stays green, and it is a likely mistake when a direct `char[]` encoder replaces this line (F2).
- Evidence:
  - fact: The MD5 case in `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:65` uses the ASCII password `DUMMY-MD5_PASSWORD`. The non-ASCII login passwords are in `pgjdbc/src/test/java/org/postgresql/jdbc/ScramTest.java:61` and `:85`, and SCRAM does not call `getEncodedPassword`.
  - fact: The gap is older than the change: the base has the same tests and encoded with `password.getBytes(StandardCharsets.UTF_8)`.
  - fact: The reproducer needs no server. It passes at the reviewed head and fails when `UTF_8` on line 82 is replaced by `ISO_8859_1`.
- Reproducer:

  ```java
  // RetainingPlugin.getPassword returns the static field `supplied`
  @Test
  public void aNonAsciiPluginPasswordIsEncodedAsUtf8() throws Exception {
    RetainingPlugin.supplied = "p\u00e4\u20ac".toCharArray();
    Properties props = new Properties();
    PGProperty.AUTHENTICATION_PLUGIN_CLASS_NAME.set(props, RetainingPlugin.class.getName());
    // passes at the reviewed head; no existing test fails if the charset changes
    assertArrayEquals(
        new byte[]{'p', (byte) 0xC3, (byte) 0xA4, (byte) 0xE2, (byte) 0x82, (byte) 0xAC},
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, props));
  }
  ```

- Proposed solution: Add the reproducer to a test class that runs without a server; `AuthenticationPluginTest` needs one in its `@BeforeClass`.
- Retest: A test asserts the literal UTF-8 bytes of a password with a two-byte and a three-byte character, and fails when the encoding of MD5 and cleartext passwords uses another charset.
- Disposition: extend_scope
- Follow-up: not filed

### F6 nit: `@Nullable char[]` in the test plugin marks the elements as nullable, not the array; write `char @Nullable []` (correctness,tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Evidence:
  - fact: `CONTRIBUTING.md:181-182` gives `@Nullable String[] x` as "array: non-nullable, elements: nullable".
  - fact: The interface method it overrides is declared `char @Nullable []` (`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13`).
  - fact: `build.gradle.kts:446` sets `excludeTests = true` for the Checker Framework, so the build does not report the difference.
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The override's nullness annotation is on the array, as in the interface, or is absent.

### F7 nit, pre-existing: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: medium

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:779-784` throws when `password` is null, before this line, and `String.valueOf(char[])` creates a new `String`.
  - fact: The base had the same redundant call after the same null check: `castNonNull(password)`.
  - inference: The Checker Framework should accept the shorter form; its run was not possible offline.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The SASL branch passes the converted password without `castNonNull`, and `./gradlew -PenableCheckerframework :postgresql:classes` passes.
- Disposition: extend_scope
- Follow-up: not filed

## Older than this change

### F8 minor, pre-existing: After a cleartext login, the password bytes stay in `PGStream`'s output buffer while the connection is open (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:686-690` (outside the diff) · Confidence: high

- Problem: Clearing the plugin's `char[]` and the encoded `byte[]` does not reach this copy. `flush()` leaves the contents of the buffer in place, and only later messages overwrite them, from the start. A long password, such as an access token, outlasts the driver's initial queries.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:688`, `pgStream.send(encodedPassword);`, writes to `pgOutput`, which is `new BufferedOutputStream(connection.getOutputStream(), 8192)` (`pgjdbc/src/main/java/org/postgresql/core/PGStream.java:267`). A password shorter than the buffer is copied into it.
  - fact: Run against a scripted local server that requests a cleartext password, with the plugin's array overwritten after the login: on the open connection, the buffer held 1421 consecutive bytes of a 1500-byte password and 121 of a 200-byte one, and still did after another statement. The result was the same on JDK 11 and 25.
  - fact: With `assumeMinServerVersion=9.0`, which skips the initial queries, the buffer held the whole password for lengths of 12, 40, 200, and 1500 bytes until the first statement.
  - fact: With the default settings, the initial queries overwrote passwords of 12 and 40 bytes. A 9000-byte password bypassed the buffer, and an MD5 login left no password bytes in it.
  - fact: The gap is older than the change: `pgjdbc/src/main/java/org/postgresql/core/PGStream.java` is unchanged, and the base sends the cleartext password with the same lines. The commit message speaks only of the supplied `char[]`.
- Reproducer:

  ```java
  // The server requests a cleartext password; the plugin returns 1500 characters.
  Connection con = DriverManager.getConnection(url, info);
  // Read by reflection: QueryExecutorBase.pgStream -> PGStream.pgOutput -> BufferedOutputStream.buf
  byte[] buf = outputBuffer(con);
  // current:  buf holds 1421 consecutive bytes of the password
  // expected: buf holds no part of the password
  ```

- Proposed solution: Give `PGStream` one method that sends a secret, flushes, and then overwrites the output buffer, and send the cleartext password through it. `BufferedOutputStream` offers no way to clear its buffer, so `PGStream` needs a subclass that overwrites all of `buf` on request. Do not write the message straight to the socket stream instead: on a GSS-encrypted connection that would send the password unencrypted.
- Retest: After a cleartext login with a 1500-byte password, the output buffer of the open connection holds no fragment of the password longer than a chance match of a few bytes. The same holds for a 12-byte password with `assumeMinServerVersion=9.0`, before the first statement runs.
- Disposition: follow_up
- Follow-up: not filed

### F9 minor, pre-existing: `GSSOutputStream.flush` leaves the unencrypted password in its buffer after a cleartext login over a GSS-encrypted connection (security)

`pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:65-75` (outside the diff) · Confidence: medium

- Problem: This applies when the server accepts GSS encryption and then asks for a cleartext password. `flush` only resets `index`, so the plaintext stays in the 16384-byte buffer until later messages overwrite it. Clearing the buffer of the underlying socket stream does not help, because that one holds only wrapped tokens.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:67-70` wraps `buffer` from 0 to `index` and then sets `index = 0`; nothing overwrites `buffer`. `pgjdbc/src/main/java/org/postgresql/core/PGStream.java:67` puts this stream in front of `pgOutput` for the rest of the connection.
  - fact: Run on the class alone, with a stub `GSSContext`: after `write` of a 200-byte password and `flush()`, `buffer` still held all 200 bytes.
  - inference: A cleartext login reaches it: after GSS encryption is set up, `doAuthentication` still handles the server's authentication request, and `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:688` sends the password through this stream. No GSS-enabled server was available to run the whole path.
  - fact: The gap is older than the change, which does not touch `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java`.
- Reproducer:

  ```java
  GSSOutputStream out = new GSSOutputStream(sink, stubContext, new MessageProp(0, true), 16384);
  out.write(password); // 200 bytes
  out.flush();
  // current:  out.buffer still holds all 200 bytes
  // expected: out.buffer holds none of them
  ```

- Proposed solution: In `flush`, overwrite `buffer` from 0 to `index` and reset `index`, both in a `finally`, so that a failing `wrap` or write also clears the plaintext. Without the reset, a later flush after a failure would send the zeroed bytes.
- Retest: After `write` of a 200-byte password and `flush()`, the buffer of `GSSOutputStream` holds none of its bytes. The same holds when `GSSContext.wrap` throws, and a later `flush()` then sends none of the earlier bytes, zeroed or not.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Is AuthenticationPlugin really unreleased, as the commit message says? The clone is shallow and has no tags, so this was not confirmed; if a release already has the String signature, the change breaks existing plugins.
