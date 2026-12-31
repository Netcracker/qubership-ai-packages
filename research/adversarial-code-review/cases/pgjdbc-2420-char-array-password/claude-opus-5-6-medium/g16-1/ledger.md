# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

local:pgjdbc@a0cab93be327f9379533e27469f28821006cd5b8 · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 3 minor, 1 nit)
Axes run: security (single, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), correctness (single, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), tests (single, profile medium; not read: 0 of 20 lines, scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md); skipped: result-fidelity (no value users read as a result is computed), reliability (no timeout, retry, limit, or replaced mechanism touched), telemetry (no signal and no new failure branch touched), performance (the code runs once per connection, not per item or in a loop), formats (no hand-written format touched), helm-charts (no Helm chart touched), vocabulary (no comment, member name, or output text added or changed), naive-reader (no doc comment or output text added or changed), agent-instructions (no instructions or decision records touched), family-sweep (no defect family in this round, so none qualified); failed: measurements (cribro 1.4.1 is incompatible with the project's Gradle 6.9.1, so there was no mutation run; as a substitute, JaCoCo over the full :postgresql:test suite executed 9 of 13 executable changed lines, the 4 missed ones being the GSS paths)
Not checked: Whether the tests assert the changed lines: no mutation run was possible, because the mutation tool does not work with the project's Gradle version; a coverage run stood in for it and shows only which lines execute; A GSS login with the char[] password: no Kerberos server was run and no test executes those lines, so that path was checked only by reading and by a unit probe of the callback handler

## Class C1: Ownership of the returned password array

Root cause: The change makes the password a mutable array without deciding who owns it after `getPassword` returns, so nobody clears it and plugin authors are not told whether they may reuse it.

### F1 major: The driver never clears the `char[]` a plugin returns, so the password stays in memory as it did with `String` (correctness,security,architecture,problem-fit,tests)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778-791` · Confidence: high

- Problem: The driver is the caller that the description says can now "securely clear any provided password", and it drops the array on every path: SASL here, both GSS calls, and `getEncodedPassword` for MD5 and cleartext. The plugin cannot clear it instead, because nothing tells it when the driver has finished. If the driver starts clearing only after the interface is released, a plugin that returns a cached array will send a blanked password on its next connection.
- Evidence:
  - fact: The commit message gives the purpose: the change "allows for the caller to securely clear any provided password".
  - fact: The array is obtained at `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74` and `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500`, `:759`, and `:778`. None of these callers overwrites it: a search of `pgjdbc/src/main/java` for `Arrays.fill` and `clearPassword` finds only one call on a password, `pgjdbc/src/main/java/org/postgresql/ssl/LazyKeyManager.java:265`, for the SSL key.
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-15` has one method, `getPassword`, and no callback after use.
  - fact: The test in the reproducer fails at a0cab93 (JDK 11): the array still holds "secret".
  - fact: `PasswordCallback.setPassword`, called at `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59`, stores a copy: zeroing the source array after the call left the callback's password intact (JDK 11).
  - fact: The encoded `byte[]` copies used at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663` and `:684` are not cleared either.
- Reproducer:

  ```java
  public static class RetainingPlugin implements AuthenticationPlugin {
    static final char[] PASSWORD = "secret".toCharArray();

    @Override
    public char[] getPassword(AuthenticationRequestType type) {
      return PASSWORD;
    }
  }

  @Test
  public void passwordIsClearedAfterUse() throws Exception {
    Properties info = new Properties();
    info.setProperty("authenticationPluginClassName", RetainingPlugin.class.getName());
    AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info);
    // current:  PASSWORD still holds "secret"
    // expected: every element is '\0'
    assertArrayEquals(new char[6], RetainingPlugin.PASSWORD);
  }
  ```

- Proposed solution: Let the driver own the returned array and zero it in a `finally` on every path that obtains it, including when authentication fails. For GSS, clear it only after `MakeGSS.authenticate` returns or throws, since the callback handler reads the array during the login. Zero the encoded bytes of the MD5 and cleartext paths once they are used. Clearing breaks a plugin that returns the same array twice, so the contract in F3 has to be documented with it. The String that the SCRAM library needs remains, as the description says.
- Retest: A test with a plugin that keeps a reference to the array it returned finds every element '\0' after an MD5 login and after a SASL login, and also when the server rejects the password. The GSS callers clear the array after `MakeGSS.authenticate` returns or throws.

### F3 minor: `AuthenticationPlugin.getPassword` does not say who owns the returned array, or whether a plugin may return the same one twice (comments,concurrency-lifecycle,correctness,security,architecture,tests)

`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13` · Confidence: high

- Problem: A String could be shared safely; a `char[]` cannot. A plugin that returns a cached array sends a blanked password as soon as the driver clears it, and a plugin that clears its own array too early breaks the login that is still reading it.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-15` has no comment on the interface or the method. The Javadoc of the internal `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:29-39` does not mention ownership either.
  - fact: `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:30` keeps the plugin's array by reference and reads it at `:59` during the JAAS login.
  - fact: One connection attempt can ask for the password more than once: at `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:500` for GSS encryption and, with `gssEncMode=prefer` after a failure there (`:507-512`), again during authentication on the new stream.
- Proposed solution: The suggested text is true whether or not F1 is fixed in this change, and it keeps clearing possible after the interface is released.
- Suggestion:

  ```java
    /**
     * Returns the password to use for the given type of authentication.
     *
     * <p>The driver may request the password more than once while it opens a connection, and may
     * overwrite the returned array after using it. Return a new array from each call.</p>
     *
     * @param type the type of authentication the password is for
     * @return the password, or {@code null} if none is available
     * @throws PSQLException if the password cannot be obtained
     */
    char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException;
  ```

- Retest: The Javadoc of `AuthenticationPlugin.getPassword` states whether the driver may modify the returned array and whether each call must return a new one, and the driver's handling of the array agrees with it.

## Findings without a class

### F2 major: The MD5 and cleartext paths still copy the password into a `String`, although the description names SCRAM as the only path that does (correctness,change-description,security,intent-scope)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: Nothing can clear that String, so for these two authentication types the password stays on the heap until it is garbage-collected, even if the `char[]` is cleared.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:663` and `:684` call `getEncodedPassword` for `MD5_PASSWORD` and `CLEARTEXT_PASSWORD`.
  - fact: The commit message: "Call sites within the driver have been updated to use the char[] directly wherever possible." The only exception it names is the SASL library.
  - fact: Direct use is possible here: on JDK 11, `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))` gave the same bytes as the current expression for an empty, an ASCII, a non-ASCII, a surrogate-pair, and two unpaired-surrogate passwords. For "päss€" the buffer's backing array was longer than the encoded password (11 bytes, 8 used).
  - fact: The base also encoded a String here (`password.getBytes(StandardCharsets.UTF_8)`), so this path gains nothing from the change.
- Proposed solution: Encode with `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))`, copy exactly `remaining()` bytes into the result, and zero the buffer's backing array, which is another copy of the password.
- Retest: `getEncodedPassword` creates no String from the password and returns the same UTF-8 bytes as before for an empty, an ASCII, and a non-ASCII password; or the description says that the MD5 and cleartext paths convert the password to a String.

### F4 minor: No test checks that `GSSCallbackHandler` passes the `char[]` password on to JAAS (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59` · Confidence: high

- Problem: The change converts this path. If the handler supplied a wrong, empty, or already cleared array, a Kerberos login with a password would fail while every test stays green.
- Evidence:
  - fact: Commit message: "This includes direct usage in the GSS authentication code paths that internally were already converting the String password into a char[] for internal usage."
  - fact: A JaCoCo report of the full `:postgresql:test` run lists no executed line in `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java`.
  - fact: The separate `test-gss` build gets its ticket with `kinit test1` (`test-gss/src/main/groovy/Kerberos.groovy:186`), and `test-gss/jaas.conf` sets `doNotPrompt=true` and `useTicketCache=true`.
  - inference: With `doNotPrompt=true`, `Krb5LoginModule` does not ask the callback handler for a password, so `test-gss` does not reach line 59.
  - fact: The test in the reproducer needs neither a KDC nor a database. It passes at a0cab93 and fails with "actual array was null" when line 59 is changed to `pc.setPassword(null)` (JDK 11).
- Reproducer:

  ```java
  // in package org.postgresql.gss; no such test exists at a0cab93
  @Test
  public void passwordCallbackReceivesTheConfiguredPassword() throws Exception {
    PasswordCallback callback = new PasswordCallback("password", false);
    new GSSCallbackHandler("user", "secret".toCharArray()).handle(new Callback[]{callback});
    assertArrayEquals("secret".toCharArray(), callback.getPassword());
  }
  ```

- Proposed solution: Add the unit test in the package `org.postgresql.gss`.
- Retest: A test handles a `PasswordCallback` through `GSSCallbackHandler`, asserts the characters the callback received, and fails when line 59 supplies another array or `null`.

### F5 minor: `getEncodedPassword` is tested only with ASCII passwords, so no test would notice a wrong encoding (tests)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: The change rewrites the conversion from characters to UTF-8 bytes for MD5 and cleartext logins. ASCII bytes are the same in most charsets, so a mistake here would break only users with non-ASCII passwords.
- Evidence:
  - fact: `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:39` returns `"DUMMY-" + type.toString()`, which is ASCII. The non-ASCII passwords in `ScramTest` go through the SASL branch, which does not call `getEncodedPassword`.
  - fact: With line 82 changed to `getBytes(StandardCharsets.ISO_8859_1)`, the test in the reproducer fails with 4 bytes instead of 5; at a0cab93 it passes (JDK 11).
  - inference: `testAuthPluginMD5` stays green with that change, because `DUMMY-MD5_PASSWORD` has the same bytes in both charsets.
- Reproducer:

  ```java
  @Test
  public void nonAsciiPasswordIsEncodedAsUtf8() throws Exception {
    Properties info = new Properties();
    PGProperty.PASSWORD.set(info, "päss");
    assertArrayEquals(
        new byte[]{'p', (byte) 0xC3, (byte) 0xA4, 's', 's'},
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info));
  }
  ```

- Proposed solution: Add a unit test that calls `getEncodedPassword` directly; it needs no database.
- Retest: A test asserts the literal UTF-8 bytes of a non-ASCII password and fails when `getEncodedPassword` encodes with ISO-8859-1.

### F7 nit, pre-existing: `castNonNull` around `String.valueOf(password)` does nothing: `valueOf` never returns null, and `password` was checked above (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:779` throws when `password == null`, before this line.
  - fact: With the suggestion applied, `:postgresql:compileJava -PenableCheckerframework` passes (JDK 11).
  - fact: The cast was already redundant at the base: the same build of d281a78 passes with `castNonNull(password)` replaced by `password`.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The SASL branch passes the converted password without a redundant null cast, and the Checker Framework build still passes.
- Disposition: extend_scope
- Follow-up: not filed

### F8 nit: `@Nullable char[]` in the test plugin annotates the `char` element, not the array (tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Problem: This plugin is the only example implementation in the repository, so a plugin author is likely to copy the signature.
- Evidence:
  - fact: The interface declares `char @Nullable [] getPassword(AuthenticationRequestType type)` (`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13`).
  - fact: The build does not report the mismatch, because `build.gradle.kts:446` sets `excludeTests = true` for the Checker Framework.
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The override in `DummyAuthenticationPlugin` places `@Nullable` on the array, as the interface does, or omits it.

## Older than this change

### F6 minor, pre-existing: With `gssEncMode=require`, a failure to get the password or to authenticate over GSS is swallowed and reported as a protocol violation (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:507-517` (outside the diff) · Confidence: high

- Problem: The user sees only "An error occurred while setting up the GSS Encoded connection.", without the plugin's exception or the Kerberos cause.
- Evidence:
  - fact: `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:507-513` catches `PSQLException ex` and returns only when `gssEncMode == GSSEncMode.PREFER`. Otherwise it falls through to `default`, which throws a new `PSQLException` with `PROTOCOL_VIOLATION` and no cause.
  - fact: The `try` block covers `AuthenticationPluginManager.getPassword` (line 500), which throws `PSQLException` when the plugin cannot be instantiated (`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:58`) or itself throws one, and `MakeGSS.authenticate`, which wraps a failed JAAS login in a `PSQLException`.
  - fact: The catch block is the same at the base, d281a78.
- Proposed solution: Rethrow `ex` from the catch block when the mode is not `prefer`.
- Retest: With `gssEncMode=require` and a server that accepts GSS encryption, a `PSQLException` from the plugin and a failed JAAS login each reach the caller as the thrown exception or its cause.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Whether AuthenticationPlugin is unreleased, as the description says: the clone holds 10 commits and no release tags, so git cannot confirm it. If a release already ships the interface, this change breaks its implementations.
