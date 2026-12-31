# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

/var/tmp/eval-247/tmp/tmp.n6TW4O9GLM/repo · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 5 minor, 1 nit)
Axes run: security (single, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 20 lines, scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), correctness (group-1, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-2, profile medium), intent-scope (group-2, profile medium), least-surprise (group-2, profile medium), simplicity (group-2, profile medium; not read: 0 of 18 lines, scanned only: 0, shards/unread.md (not in the read-gap pass)), problem-fit (group-2, profile medium), measurements (diff coverage 11 of 13 changed lines and 4 of 4 branches; mutation 6 of 7 mutants killed, 1 not reached; run in a substitute Gradle 8.14.4 build because the tool fails on Gradle 6.9.1), family-sweep (FAM1 (password copies left in memory) swept: 16 site rows, 11 wrong; root-cause finding F1); skipped: result-fidelity (no value reported to users is computed), concurrency-lifecycle (no thread, lock, shared state or closable resource is touched; ownership of the password array is covered by security and least surprise), reliability (no timeout, retry or limit is touched), telemetry (no signal and no new failure branch), performance (the code runs once per connection attempt, not per item), formats (no hand-written format is touched), helm-charts (no Helm chart), vocabulary (no added comment, new member name or output text), naive-reader (no added or changed doc comment or output text), agent-instructions (no instruction or decision record file); failed: none
Not checked: A successful Kerberos login with the new char[] password: no Kerberos server was available, so the GSS paths were checked by reading, with a fake server, and with unit tests of the callback handler

## Class C1: Ownership of the password array is undecided

Root cause: The change hands the driver a mutable password array without deciding that the driver owns it, so no single place clears the password or its encoded copy, and plugin authors are not told what happens to the array. F1 carries the fix.

### F1 major: The driver never clears the `char[]` password it receives from a plugin, so the password stays in memory after authentication as it did with `String` (security,correctness,problem-fit)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778-791` · Confidence: high

- Problem: Clearing the password is the stated reason for the interface change, and the driver is the caller of `AuthenticationPlugin.getPassword`. A plugin cannot clear the array itself, because it is not told when the driver has finished with it. This holds on every path (MD5, cleartext, SASL, and both GSS paths), whether authentication succeeds or fails.
- Evidence:
  - fact: The commit message says the change "allows for the caller to securely clear any provided password".
  - fact: The driver calls `AuthenticationPluginManager.getPassword` at `ConnectionFactoryImpl.java:500`, `:759`, and `:778`, and at `AuthenticationPluginManager.java:74`, and `getEncodedPassword` at `ConnectionFactoryImpl.java:663` and `:684`. No call site clears the `char[]` or the `byte[]` it gets, and neither does `MakeGSS.authenticate` or `GSSCallbackHandler`.
  - fact: Run at the reviewed head, the reproducer fails with `arrays first differed at element [0]`. The array also still held `secret` after `getConnection` threw, both for a server that requested SCRAM and for one that accepted GSS encryption with `gssEncMode=require`.
  - fact: The JDK documentation of `PasswordCallback.setPassword` says "The input password is cloned before it is stored", so JAAS does not clear the driver's array either. https://docs.oracle.com/en/java/javase/11/docs/api/java.base/javax/security/auth/callback/PasswordCallback.html#setPassword(char%5B%5D)
  - inference: Clearing the arrays does not remove every copy. The SCRAM library needs a `String`, and without a plugin the password is a `String` in the connection properties.
  - fact: After a cleartext login, the password is also in the output buffer of the connection's stream, which no caller of `getPassword` can reach. F12 and F13 report that older defect.
- Reproducer:

  ```java
  static final char[] SUPPLIED = "secret".toCharArray();

  public static class Plugin implements AuthenticationPlugin {
    @Override
    public char[] getPassword(AuthenticationRequestType type) {
      return SUPPLIED;
    }
  }

  @Test
  public void clearedAfterEncoding() throws Exception {
    Properties info = new Properties();
    PGProperty.AUTHENTICATION_PLUGIN_CLASS_NAME.set(info, Plugin.class.getName());
    AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info);
    // current: SUPPLIED is still "secret"; expected: six '\0' characters
    assertArrayEquals(new char[6], SUPPLIED);
  }
  ```

- Proposed solution: Let `AuthenticationPluginManager` own the password. Instead of returning it, one method, for example `withPassword(type, info, action)`, fetches the array, passes it to the action, and overwrites it in a `finally` block. A second method for the encoded form builds on it and clears the `byte[]` the same way. All five uses in `ConnectionFactoryImpl` go through one of the two.
  
  For GSS, the action has to include the whole `MakeGSS.authenticate` call, because `GSSCallbackHandler` keeps a reference to the array. A plugin that returns the same array on every call then sends a blank password on its second connection, so document the ownership rule on `AuthenticationPlugin.getPassword` in the same change.
  
  Places that leave a copy and that this fixes (under `pgjdbc/src/main/java/org/postgresql/`):
  - `core/AuthenticationPluginManager.java:47`
  - `core/AuthenticationPluginManager.java:60`
  - `core/AuthenticationPluginManager.java:74`
  - `core/AuthenticationPluginManager.java:82` (the extra `String`, F2)
  - `core/v3/ConnectionFactoryImpl.java:500`
  - `core/v3/ConnectionFactoryImpl.java:663`
  - `core/v3/ConnectionFactoryImpl.java:684`
  - `core/v3/ConnectionFactoryImpl.java:759`
  - `core/v3/ConnectionFactoryImpl.java:778`
  
  Places that leave a copy and need a fix of their own, outside this change:
  - `core/PGStream.java:373` (F12)
  - `gss/GSSOutputStream.java:70` (F13)
  
  Places that need no change:
  - `gss/MakeGSS.java:48`
  - `gss/GSSCallbackHandler.java:59`
  - `jre7/sasl/ScramAuthenticator.java:147` (the SCRAM library needs a `String`)
  - `util/MD5Digest.java:35`
  - `Driver.java:704` (the connection property is a `String`)
- Retest: With a plugin that keeps a reference to the array it returns, every element is `'\0'` after `getConnection` returns or throws, for an MD5, a cleartext, and a SASL request, including when the server rejects the password. The same holds after a GSS login that fails, both for a GSS authentication request and for GSS encryption. The `byte[]` that is hashed for MD5 or sent for a cleartext login holds only zeros afterwards.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F2 major: `getEncodedPassword` copies the `char[]` into a `String` for MD5 and cleartext logins, although the commit message names SCRAM as the only place that still does (change-description,intent-scope,security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: No library forces a `String` here, and nobody can clear this copy: it stays on the heap until it is garbage collected, even if the driver clears the array.
- Evidence:
  - fact: The commit message says "Call sites within the driver have been updated to use the char[] directly wherever possible" and names only "the entrypoint from the ConnectionFactoryImpl into the SASL library" as converting the array to a `String`.
  - fact: `AuthenticationPluginManager.java:82`: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`. MD5 (`ConnectionFactoryImpl.java:663`) and cleartext (`:684`) both get the password through this method.
  - fact: On JDK 11, `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))` gives the same bytes as `String.getBytes(UTF_8)` for an empty, an ASCII, and a non-ASCII password, a surrogate pair, and an unpaired surrogate.
  - fact: For the five characters of `päss€`, that call returns a buffer of capacity 11, while the encoder's initial estimate is 5.
  - inference: The encoder therefore replaced its first buffer, and the replaced one keeps part of the password where the caller cannot reach it.
- Proposed solution: Encode the array without a `String`, into a buffer the method allocates for the worst case (three bytes per `char`). Copy out exactly the encoded length, and clear the buffer. `Charset.encode` alone is not enough: for a non-ASCII password it can grow its buffer and leave the first one uncleared. A `CharsetEncoder` used directly must be set to `CodingErrorAction.REPLACE` to keep the result of `getBytes` for an unpaired surrogate. With the fix of F1, this encoding belongs in the method that passes on the encoded bytes; it can also be made without F1. If the conversion stays, name it in the commit message beside the SCRAM one.
- Retest: Either the driver creates no `String` from the password for MD5 and cleartext logins and gets the same bytes as `String.getBytes(UTF_8)` for an empty, an ASCII, and a non-ASCII (`päss€`) password, or the commit message names the MD5 and cleartext conversion as remaining.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F5 minor: `AuthenticationPlugin.getPassword` does not say who owns the returned `char[]` (comments,least-surprise,security)

`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-13` · Confidence: high

- Problem: A `String` could be cached and returned for every connection. With a mutable array, a plugin author has to know whether the driver may overwrite it, and so whether each call must return a new one. The rule is cheapest to set before the interface is released.
- Evidence:
  - fact: `AuthenticationPlugin.java:12-15` has no doc comment on the interface or on the method. `README.md:145` and `docs/documentation/head/connect.md:589` name the interface and do not describe the returned array.
  - fact: The `@return` of `AuthenticationPluginManager.getPassword` (`AuthenticationPluginManager.java:37`) reads "The password to use for authentication or null if none is available" and does not mention ownership either.
  - inference: A plugin that returns a cached array works today and sends a blank password on its second connection once the driver clears the array, because both hold the same object.
- Proposed solution: The rule to document follows from F1, which decides whether the driver clears the array. If F1 is deferred, this is deferred with it.
- Retest: The doc comment on `AuthenticationPlugin.getPassword` says whether a plugin may return the same array twice and who may modify it after the method returns, and the driver's handling of the array matches it.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

## Findings without a class

### F6 minor: No test checks that the GSS callback handler passes the `char[]` password to the JAAS `PasswordCallback` (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59` · Confidence: high

- Problem: The commit message names the GSS code paths as direct users of the `char[]`. If this line passed nothing or a wrong array, Kerberos logins that rely on a password would fail and the `:postgresql` tests would stay green.
- Evidence:
  - fact: In a coverage run of the full `:postgresql:test` suite (7176 tests), `GSSCallbackHandler.java:59`, `pc.setPassword(password);`, was not executed.
  - fact: `test-gss/jaas.conf:4` sets `doNotPrompt=true`, and lines 6-7 set `useTicketCache=true` and `useKeyTab=true`.
  - inference: With `doNotPrompt=true`, `Krb5LoginModule` does not ask the callback handler for a password, so the `test-gss` job would not reach line 59 either. That job was not run.
  - fact: The test in the reproducer needs no KDC and no database. It passes at the reviewed head and fails with `actual array was null` when the `setPassword` call is removed.
- Reproducer:

  ```java
  // in package org.postgresql.gss, because the handler is package-private
  @Test
  public void passwordCallbackReceivesThePassword() throws Exception {
    PasswordCallback callback = new PasswordCallback("Password: ", false);
    new GSSCallbackHandler("test1", "secret1".toCharArray()).handle(new Callback[]{callback});
    // current: no such test; removing setPassword fails nothing
    // expected: this test exists, and fails when setPassword is removed
    assertArrayEquals("secret1".toCharArray(), callback.getPassword());
  }
  ```

- Proposed solution: A second case for a `null` password, which must throw `IOException`, fits beside the test in the reproducer.
- Retest: A test exists that fails when `pc.setPassword(password)` is removed from `GSSCallbackHandler.handle`, and also when the callback receives an array with other contents.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F7 minor: No test covers a non-ASCII password through the rewritten `char[]`-to-UTF-8 conversion in `getEncodedPassword` (tests)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: MD5 and cleartext authentication send or hash these bytes. A later edit that encodes the `char[]` without the intermediate `String`, which the goal of this change invites, could break non-ASCII passwords unnoticed.
- Evidence:
  - fact: The only test that names the MD5 path, `AuthenticationPluginTest.testAuthPluginMD5`, uses the ASCII password `DUMMY-` plus the enum name (`AuthenticationPluginTest.java:39`).
  - fact: `ScramTest` has non-ASCII passwords, but SASL calls `getPassword` (`ConnectionFactoryImpl.java:778`), not `getEncodedPassword`, which is called only at lines 663 (MD5) and 684 (cleartext).
  - fact: The test in the reproducer needs no database. It passes at the reviewed head and fails with `expected.length=6 actual.length=3` when line 82 uses `ISO_8859_1`.
- Reproducer:

  ```java
  @Test
  public void nonAsciiPasswordIsEncodedAsUtf8() throws Exception {
    Properties info = new Properties();
    info.setProperty("password", "p\u00e9\u20ac");
    // current: no such test; expected: it exists, and fails for any other charset
    assertArrayEquals(
        new byte[]{'p', (byte) 0xC3, (byte) 0xA9, (byte) 0xE2, (byte) 0x82, (byte) 0xAC},
        AuthenticationPluginManager.getEncodedPassword(AuthenticationRequestType.MD5_PASSWORD, info));
  }
  ```

- Retest: A test with a non-ASCII password exists that fails when `getEncodedPassword` encodes with `ISO_8859_1`, or casts each `char` to a `byte`.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F8 minor: The test plugin's `@Nullable char[]` marks the `char` elements as nullable, not the array (comments,tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Problem: This class is the repository's only implementation of the interface, so plugin authors may copy the wrong form.
- Evidence:
  - fact: `AuthenticationPlugin.java:13` declares `char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException;`.
  - fact: `CONTRIBUTING.md:178-182` says that `String @Nullable [] x;` is "array: nullable, elements: non-nullable" and `@Nullable String[] x;` is "array: non-nullable, elements: nullable".
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The override in `AuthenticationPluginTest` carries no `@Nullable` on the `char` element type; its array annotation matches the interface or is absent.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F10 minor: Is the public method `MakeGSS.authenticate` internal, so that its `password` parameter may change from `String` to `char[]` without an overload or a note? (question) (compatibility)

`pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:29-30` · Confidence: medium

- Problem: The commit message covers only the unreleased `AuthenticationPlugin` interface. If code outside the driver calls this older method, it stops compiling, and code already compiled against the old signature fails with `NoSuchMethodError`.
- Evidence:
  - fact: At the base revision the method took `@Nullable String password`; the change keeps no `String` overload. Both the class and the method are `public`.
  - fact: The OSGi bundle exports the package: `-exportcontents: !org.postgresql.shaded.*, org.postgresql.*` (`pgjdbc/build.gradle.kts:200`).
  - fact: Other classes say when they are internal, such as `ObjectFactory.java:15`, "the class is <b>NOT</b> public API". `MakeGSS` has no such note.
  - inference: The `String` signature probably shipped in 42.3.1 or earlier, since GSS encryption support is in a released CHANGELOG section. The clone has no release tags, so this was not checked against a released tree.
  - inference: Outside callers are unlikely: the method needs a `PGStream`, a protocol-level class of the driver, and its only callers in the repository are `ConnectionFactoryImpl.java:501` and `:760`, both updated.
- Proposed solution: If the class is internal, no code change is needed. If it is supported API, keep a `String` overload that delegates to the `char[]` one.
- Retest: A maintainer's answer that `org.postgresql.gss.MakeGSS` is internal settles it. If the answer is that it is supported API, code compiled against the 42.3.1 signature must still link and run.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

### F11 nit: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:779` already throws when `password` is null, so the conversion always gets an array.
  - fact: `./gradlew -PenableCheckerframework :postgresql:compileJava` succeeds with the call removed.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The SCRAM call passes the converted password without `castNonNull`, and the Checker Framework build passes.
- Introduced by: a0cab93be327f9379533e27469f28821006cd5b8

## Older than this change

### F3 major, pre-existing: `authenticationPluginClassName` initializes and constructs any class on the classpath before checking that it is an `AuthenticationPlugin` (security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:54-55` (outside the diff) · Confidence: high

- Problem: Where an application accepts a JDBC URL or connection properties from a less trusted user, that user can name any class with a public no-argument or `Properties` constructor and point the URL at their own server, which requests a password. The class's static initializer and constructor then run with the application's rights.
- Evidence:
  - fact: `AuthenticationPluginManager.java:54-55` casts the result of `ObjectFactory.instantiate(authPluginClassName, info, false, null)`, so the type is checked only after construction.
  - fact: `ObjectFactory.java:46` calls `Class.forName(classname)` and `:62` calls `ctor.newInstance(args)`, with no check of the type between them.
  - fact: Run at the reviewed head through `AuthenticationPluginManager.getPassword` with an unrelated class whose only constructor takes `Properties`: its static initializer and its constructor both ran, and only then came `PSQLException: class ... cannot be cast to class org.postgresql.plugin.AuthenticationPlugin`.
  - fact: The base revision has the same cast and the same `ObjectFactory`.
  - fact: The other callers of `instantiate` have the same order: `SocketFactoryFactory.java:39` and `:64`, `LibPQFactory.java:59`, and `MakeSSL.java:67`.
- Reproducer:

  ```java
  public class NotAPlugin {
    static { System.out.println("static initializer"); }
    public NotAPlugin() { System.out.println("constructor"); }
  }

  // The server requests a password:
  DriverManager.getConnection("jdbc:postgresql://host/db?user=u&authenticationPluginClassName=NotAPlugin");
  // current:  prints both lines, then throws PSQLException (cannot be cast)
  // expected: throws PSQLException and prints nothing
  ```

- Proposed solution: Decide the type before any code of the class runs: have `ObjectFactory.instantiate` take the expected type, load the class without initializing it, and reject it with `asSubclass` before looking up a constructor. Pass the expected type at all five call sites. The exception `asSubclass` throws names only the rejected class, so give the connection error a text of its own, for the reproducer:
  
  `The class NotAPlugin, set in authenticationPluginClassName, does not implement org.postgresql.plugin.AuthenticationPlugin. Set the property to a class that implements it, or remove it to use the password from the connection properties.`
- Retest: Connecting with `authenticationPluginClassName` set to a class that does not implement `AuthenticationPlugin` throws a `PSQLException`, and neither the static initializer nor the constructor of the class runs. The same holds for a class whose only public constructor takes `Properties`, and for an unrelated class named in `socketFactory`.
- Disposition: follow_up
- Follow-up: not filed

### F4 major, pre-existing: SCRAM authentication accepts any iteration count from the server, so a hostile server can keep a client thread computing for minutes, even after `loginTimeout` has expired (security)

`pgjdbc/src/main/java/org/postgresql/jre7/sasl/ScramAuthenticator.java:147` (outside the diff) · Confidence: high

- Problem: The count arrives before the server has proved that it knows the password, so anyone who controls the server, or who can alter a connection without TLS, can choose it. `loginTimeout` returns control to the caller but leaves the connection thread computing, so a pool that retries adds one busy thread per attempt.
- Evidence:
  - fact: `ScramAuthenticator.java:140-147` reads the iteration count only to log it, then calls `serverFirstProcessor.clientFinalProcessor(password)`. The file is unchanged from the base revision.
  - fact: With com.ongres.scram:client 2.1, the version in `gradle.properties`, `ScramFunctions.saltedPassword` took 322 ms for 1000000 iterations and 2736 ms for 10000000. The library imposed no limit.
  - fact: Against a local fake server that sent i=2147483647, with `loginTimeout=2`, `connect` threw `Connection attempt timed out.` after 2034 ms, and the thread `PostgreSQL JDBC driver connection thread` was still RUNNABLE in the SHA-256 code.
  - inference: At the measured rate, i=2147483647 takes roughly ten minutes of CPU time per attempt, and i=100000000 roughly half a minute.
- Reproducer:

  ```text
  AuthenticationSASLContinue from the server:
    r=<client nonce>x,s=c2FsdHNhbHRzYWx0c2E=,i=2147483647

  current:  the client derives the key with 2147483647 iterations
  expected: PSQLException before the key derivation starts
  ```

- Proposed solution: Reject a server-first-message whose iteration count is above a limit before deriving the key. Make the limit configurable, since a server may legitimately use a count above PostgreSQL's default of 4096. With a limit of 1000000 and a property named `scramMaxIterations`, both only examples, the error for the reproducer reads:
  
  `The server requested 2147483647 SCRAM iterations, but the driver accepts at most 1000000. If you trust this server, raise the limit with the connection property scramMaxIterations.`
- Retest: A server-first-message with i=2147483647 makes `connect` throw a `PSQLException` before the key derivation starts and leaves no connection thread running. The same holds for i=100000000 under the default settings, and i=4096 still authenticates.
- Disposition: follow_up
- Follow-up: not filed

### F9 minor, pre-existing: The Javadoc of `AuthenticationPluginManager.getPassword` says it runs only when the server requests a password, but both GSS paths call it without such a request (comments)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:31-33` (outside the diff) · Confidence: high

- Problem: With `gssEncMode=prefer` or `require`, the password is fetched as soon as the server accepts GSS encryption, before it has sent any authentication request. A maintainer or plugin author who relies on the comment does not expect the plugin to run for a connection that then authenticates with a cached Kerberos ticket or `trust`.
- Evidence:
  - fact: `AuthenticationPluginManager.java:31-33`: "This method will only be invoked if the server actually requests a password, e.g. trust authentication will skip it entirely."
  - fact: `ConnectionFactoryImpl.java:497-500` calls `getPassword(GSS)` on the `G` reply to the GSS encryption request.
  - fact: Against a socket that replies only `G`, with `gssEncMode=require`, the plugin was called with type `GSS`.
  - fact: `GSSCallbackHandler.java:54-59` uses the password only if the JAAS login module asks for one.
  - fact: The comment and both GSS calls are the same at the base revision.
- Proposed solution: State the GSS case: for GSS authentication and GSS encryption, the password is fetched before the Kerberos login and may go unused.
- Retest: The comment is true for a server that accepts GSS encryption and for a GSS authentication request answered with a cached ticket, or the code fetches the password only when it is asked for.
- Disposition: follow_up
- Follow-up: not filed

### F12 minor, pre-existing: After a cleartext login, `PGStream` keeps the password in its output buffer while the connection is open (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:684-690` (outside the diff) · Confidence: high

- Problem: `flush` sends the buffered bytes but does not erase them. The password stays until later messages overwrite it, so a connection opened with `assumeMinServerVersion=9.0` holds all of it until its first query, and a long password keeps its end even with default settings. Anyone who can read a heap dump of the application can read it, even if the plugin's array and the encoded `byte[]` are cleared.
- Evidence:
  - fact: `PGStream.java:267`: `pgOutput = new BufferedOutputStream(connection.getOutputStream(), 8192);`, and `PGStream.java:373`, in `send(byte[] buf)`: `pgOutput.write(buf);`. `BufferedOutputStream` copies an array smaller than its buffer into that buffer.
  - fact: Run on JDK 11 against PostgreSQL 14 with `password` authentication, a plugin that returns `secret`, and `assumeMinServerVersion=9.0`: after `getConnection`, the buffer starts with `p....secret` (dots are non-printing bytes).
  - fact: Same run with default settings: the driver's initial queries overwrite `secret`, but the last 28 characters of a 107-character password are still in the buffer, also after `select 1`.
  - fact: `PGStream.java` and `ConnectionFactoryImpl.java:684-690` are the same at the base revision.
- Reproducer:

  ```java
  // The server uses "password" authentication; Plugin returns "secret".
  props.setProperty("authenticationPluginClassName", Plugin.class.getName());
  props.setProperty("assumeMinServerVersion", "9.0");
  try (Connection con = DriverManager.getConnection(url, props)) {
    // field() reads a private field by reflection; run with --add-opens java.base/java.io=ALL-UNNAMED
    Object stream = field(field(con, "queryExecutor"), "pgStream");
    byte[] buffer = (byte[]) field(field(stream, "pgOutput"), "buf");
    // current: the buffer contains "secret"; expected: it does not
    assertFalse(new String(buffer, StandardCharsets.ISO_8859_1).contains("secret"));
  }
  ```

- Proposed solution: Erase everything the password message put into the output buffer once it has been flushed, also when the write or the flush throws. `BufferedOutputStream` keeps its buffer in a protected field, so this needs a subclass or a buffer that `PGStream` owns.
- Retest: After a cleartext login with `assumeMinServerVersion=9.0`, the output buffer of `PGStream` holds no part of the password `secret`. With default settings, it also holds no part of a 107-character password. Both fail at the reviewed head.
- Disposition: follow_up
- Follow-up: not filed

### F13 minor, pre-existing: On a GSS-encrypted connection, `GSSOutputStream` keeps a cleartext password in its buffer after sending it (security)

`pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:65-75` (outside the diff) · Confidence: high

- Problem: This applies when the server accepts GSS encryption and then requests a cleartext password. `flush` only resets `index`, so the password stays in the 16384-byte buffer until later messages overwrite it, and the end of a long one can stay as long as the connection. A heap dump of the application then shows it, even if the driver clears its arrays.
- Evidence:
  - fact: `GSSOutputStream.java:50` copies the data: `System.arraycopy(b, pos,buffer, index, len);`. After the send, `GSSOutputStream.java:70` only sets `index = 0;`.
  - fact: `PGStream.java:67` installs this stream as `pgOutput`, which `PGStream.send` writes the encoded password to.
  - fact: Run with a stub `GSSContext`: after writing `p....secret` and `flush()`, `buffer` still holds it. After `p....this-is-the-start-of-a-long-password-TAIL1234` and then `Q....select 1`, it reads `Q....select 1.he-start-of-a-long-password-TAIL1234.` (dots are non-printing bytes).
  - inference: With a real Kerberos context the result is the same, because `flush` does not write to `buffer`. No login against a KDC was run.
  - fact: `GSSOutputStream.java` is the same at the base revision.
- Reproducer:

  ```java
  // context: a stub GSSContext whose wrap() returns a byte[] of the given length
  GSSOutputStream out =
      new GSSOutputStream(new ByteArrayOutputStream(), context, new MessageProp(0, true), 16384);
  out.write("secret".getBytes(StandardCharsets.UTF_8));
  out.flush();
  // "buffer" read by reflection
  // current: starts with "secret"; expected: only zero bytes
  assertArrayEquals(new byte[16384], buffer);
  ```

- Proposed solution: Overwrite the used part of `buffer` after `wrap`, also when `wrap` or the write throws. Reset `index` in the same place: today it keeps its value after a failure, and a later `flush` would then send the erased bytes.
- Retest: After `write` of a password and `flush`, the buffer of `GSSOutputStream` holds none of its bytes. The same holds after a long password followed by a shorter message. Both fail at the reviewed head.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Whether AuthenticationPlugin is in no released version: the clone has no tags and no released jar was available. The changelog and the 42.3.2 development version agree with the commit message's claim. If it was released, the signature change breaks plugin authors.
