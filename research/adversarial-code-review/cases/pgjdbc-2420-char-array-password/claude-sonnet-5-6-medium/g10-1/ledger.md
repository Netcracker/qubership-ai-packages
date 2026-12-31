# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

 · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 2 minor, 2 nit)
Axes run: security (single, profile medium, not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium, not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), tests (single, profile medium, not read: 0 of 20 lines (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), simplicity (group-2, profile medium, not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), problem-fit (group-2, profile medium), concurrency-lifecycle (group-2, profile medium, not read: 0 of 18 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage and mutation ran on a stand-in Gradle build; 0 of 13 changed lines executed because the tests that reach them need a PostgreSQL server; style check and Checker Framework passed), family-sweep (D1 (password copies left in memory) swept, root cause F1); skipped: result-fidelity (no value users read as a result is computed or emitted), reliability (no timeout, retry, limit, replaced mechanism or resume promise touched), telemetry (no signal, failure branch or wait added or changed in behavior), performance (runs once per connection, not per request, item or loop), formats (no hand-written format touched), helm-charts (no chart touched), vocabulary (no comment, new member name or output text changed), naive-reader (no doc comment or output text added or changed), agent-instructions (no instruction or decision record files changed); failed: none
Not checked: No MD5, cleartext, SCRAM or GSS login was run against a real PostgreSQL server or KDC, because none is available: the login paths were checked by reading, and some behavior by probes against a stub server

## Class C1: Login password copies have no owner that clears them

Root cause: No one place owns the lifetime of the password the driver obtains for login, so each path would have to clear its own copies and none does.

### F1 major: The driver never clears the login password arrays or the copy in its output buffer, and nothing says who owns the `char[]` that `getPassword` returns. (correctness,security,concurrency-lifecycle,comments)

`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-13` · Confidence: high

- Problem: The commit message says `char[]` lets the caller clear the password, and the caller is the driver. The plugin gets no signal when the driver is done with the array, so it cannot clear it safely either, and the password stays on the heap. After a cleartext login it also stays in the stream's buffer until a later message overwrites it, for up to the life of the connection, even if the arrays are zeroed. An implementer cannot tell whether returning a cached array is safe, which a later change that starts wiping would break.
- Evidence:
  - fact: `AuthenticationPlugin.java:12-13` declares `char @Nullable [] getPassword(AuthenticationRequestType type)` with no doc comment on the interface or the method.
  - fact: `AuthenticationPluginManager.java:52-60` instantiates the plugin on every call and returns `authPlugin.getPassword(type)`.
  - fact: No use of the array overwrites it: `AuthenticationPluginManager.java:74-82` (MD5 and cleartext), `ConnectionFactoryImpl.java:500-501` and `759-760` (GSS), `778-791` (SCRAM). The encoded `byte[]` sent at `ConnectionFactoryImpl.java:663-689` is not overwritten either. The same holds for the array the default path creates from the `password` property.
  - fact: `PasswordCallback.setPassword` stores a copy (run: zeroing the source array after the call leaves `getPassword()` unchanged), so the driver can wipe its array after `MakeGSS.authenticate` returns.
  - fact: Commit message: "allows for the caller to securely clear any provided password".
  - fact: No single place owns the array's lifetime: MD5, cleartext, SCRAM and both GSS paths each take it, directly or through `getEncodedPassword`, from `AuthenticationPluginManager.getPassword` (`core/v3/ConnectionFactoryImpl.java:500`, `663`, `684`, `759`, `778`).
  - fact: `core/PGStream.java:267`: `pgOutput = new BufferedOutputStream(connection.getOutputStream(), 8192);`, `core/PGStream.java:373`: `pgOutput.write(buf);`, and `core/v3/ConnectionFactoryImpl.java:688` sends `encodedPassword` through it.
  - fact: Run against a stub server that asks for a cleartext password (`sslmode=disable`, `gssEncMode=disable`, `assumeMinServerVersion=9.4`): after `connect` returned, the buffer of the open connection still held the password, with `count=0`.
  - inference: On a GSS-encrypted connection `gss/GSSOutputStream.java:44-57` would copy the password into its own `buffer` in the same way, and `flush` does not overwrite it (read, not run: no KDC).
- Reproducer:

  ```java
  static final char[] LAST = "secret".toCharArray();
  public char[] getPassword(AuthenticationRequestType type) {
    return LAST;
  }
  // after DriverManager.getConnection(...):
  // current:  LAST still holds "secret", and nothing says who should wipe it
  // expected: LAST is overwritten, as a documented contract says

  // cleartext login, no later message sent:
  // current:  the connection's output buffer still contains the password bytes
  // expected: no copy of the password in the buffer
  ```

- Proposed solution: Make the driver the owner, in one place: `AuthenticationPluginManager` hands the `char[]`, or the bytes encoded from it, to a callback and zeroes them in a `finally`, so that no caller has to remember to. The GSS callbacks cover the whole `MakeGSS.authenticate` call, at both sites. Encode the bytes straight from the array, with no `String`: keep the bytes sent unchanged (replace malformed input, as `getBytes` does), size the intermediate buffer by `maxBytesPerChar` so that it is not reallocated, and zero it. Once the password message is flushed, also overwrite the bytes it occupied in the stream's buffer, in both the `BufferedOutputStream` and `GSSOutputStream`, or send it without keeping it in a long-lived buffer. Document on `AuthenticationPlugin.getPassword` that the driver zeroes the array, so an implementation must return a new array or a clone on each call (a cached array would be all zeros on the next connection attempt), what a `null` return means, and that SCRAM still keeps a `String` copy that cannot be cleared. Places to cover, under `pgjdbc/src/main/java/org/postgresql/`: `core/AuthenticationPluginManager.java:45-47`, `60` and `82`; `core/v3/ConnectionFactoryImpl.java:500`, `663`, `684`, `759` and `778`; `core/PGStream.java:373`; `gss/GSSOutputStream.java:44`.
- Retest: With a plugin that keeps a reference to the returned array, the array is overwritten after MD5, cleartext, SCRAM and GSS attempts, including a failed one (by the driver, or by the plugin on a documented notification). After a cleartext login with no later message sent, neither the output stream's buffer nor any other array the driver built holds the password bytes, on a plain and on a GSS-encrypted stream. The doc comment on `getPassword` says who clears the array and whether the plugin may reuse it.

### F2 major: MD5 and cleartext authentication copy the `char[]` password into an immutable `String`, although the commit message names only SCRAM as still doing so. (correctness,security,intent-scope,change-description)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: That `String` cannot be cleared, so wiping the array still leaves the password on the heap after every MD5 or cleartext login.
- Evidence:
  - fact: `AuthenticationPluginManager.java:82`: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`. `getEncodedPassword` serves `MD5_PASSWORD` (`ConnectionFactoryImpl.java:663`) and `CLEARTEXT_PASSWORD` (`ConnectionFactoryImpl.java:684`).
  - fact: Commit message: "Call sites within the driver have been updated to use the char[] directly wherever possible." The only conversion back to `String` it mentions is at the entry to the SASL library.
  - fact: `StandardCharsets.UTF_8.encode(CharBuffer.wrap(password))` gives the same bytes as the current line for empty, ASCII, non-ASCII, surrogate-pair and unpaired-surrogate input (run). For eight euro signs it grows its buffer while encoding, which leaves an earlier partial copy behind.
- Proposed solution: Fixed with F1, which encodes the bytes straight from the array in the place that owns and zeroes the password. If F1 is deferred, this is deferred with it, and the commit message then says that MD5 and cleartext authentication still copy the password into a `String`.
- Retest: On both the MD5 and the cleartext path no `String` is built from the password, any intermediate buffer is zeroed, and the bytes equal the UTF-8 encoding produced before, for an ASCII, a non-ASCII and a surrogate-pair password.

## Findings without a class

### F4 minor: No test drives a GSS password login, so the changed hand-off of the `char[]` password to `PasswordCallback` can break without any test failing. (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56-59` · Confidence: high

- Problem: A dropped or wrong password here would show only to users who log in through JAAS with a password and no cached ticket.
- Evidence:
  - fact: Diff coverage run without a PostgreSQL server and without the `test-gss` project: the changed lines of `GSSCallbackHandler.java` are not executed.
  - fact: No test under `pgjdbc/src/test` references `GSSCallbackHandler` or `MakeGSS`.
  - fact: `test-gss/jaas.conf` sets `doNotPrompt=true` and `useTicketCache=true`, `test-gss/src/main/groovy/Kerberos.groovy` runs `kinit test1` before connecting, and `TestPostgres.groovy` catches `Exception` from each connection attempt and prints it.
  - inference: With `doNotPrompt=true`, `Krb5LoginModule` should never ask the callback handler for a password, so the `test-gss` CI job would not reach line 59 either.
- Reproducer:

  ```java
  // package org.postgresql.gss
  @Test
  void passwordCallbackReceivesTheSuppliedPassword() throws Exception {
    PasswordCallback callback = new PasswordCallback("password", false);

    new GSSCallbackHandler("test1", "secret1".toCharArray()).handle(new Callback[] {callback});

    // current:  no such test exists
    // expected: passes, and fails if the setPassword call is removed
    assertArrayEquals("secret1".toCharArray(), callback.getPassword());
  }
  ```

- Proposed solution: Add a unit test of `GSSCallbackHandler.handle` that asserts the password the `PasswordCallback` receives; it needs no server or KDC.
- Retest: A test run by CI supplies a password to `GSSCallbackHandler` (or performs a JAAS password login), asserts that the `PasswordCallback` receives it, and fails when the `setPassword` call is removed.

### F5 minor: Is `org.postgresql.gss.MakeGSS.authenticate` internal, given that its public signature changes from `String` to `char[]`? (question) (compatibility)

`pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:29-30` · Confidence: medium

- Problem: The class and method are public and the OSGi bundle exports the package, so code compiled against the old signature would fail with `NoSuchMethodError`. The commit message justifies only the change to the unreleased `AuthenticationPlugin`.
- Evidence:
  - fact: MakeGSS.java:26 and 29-30: `public class MakeGSS`, `public static void authenticate(boolean encrypted, PGStream pgStream, String host, String user, char @Nullable [] password, ...)`; the parameter was `@Nullable String password` at d281a788b.
  - fact: pgjdbc/build.gradle.kts:200: `-exportcontents: !org.postgresql.shaded.*, org.postgresql.*`.
  - fact: The only callers in the repository are ConnectionFactoryImpl.java:501 and 760.
  - inference: The method takes the driver's `PGStream`, so outside callers are unlikely.
- Proposed solution: If it is internal, no code change is needed. If outside callers are supported, keep a `String` overload that delegates; note that a call passing a literal `null` for the password would then no longer compile, as ambiguous.
- Retest: The author confirms that `MakeGSS` is not supported API, or a `String` overload of `authenticate` exists.

### F8 nit: `castNonNull(String.valueOf(password))` wraps a value that cannot be null; drop `castNonNull` (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Evidence:
  - fact: `String.valueOf(char[])` always returns a String, and `password == null` already throws at ConnectionFactoryImpl.java:779-784.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The SCRAM authenticator is constructed without a `castNonNull` around `String.valueOf(password)`.

### F9 nit: The test plugin declares `@Nullable char[]`, which marks the elements nullable rather than the array, unlike the interface's `char @Nullable []`. (correctness,tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Evidence:
  - fact: `AuthenticationPlugin.java:13`: `char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException;`. `AuthenticationPluginTest.java:35`: `public @Nullable char[] getPassword(AuthenticationRequestType type) throws PSQLException {`.
  - fact: `build.gradle.kts:446` sets `excludeTests = true`, so the Checker Framework does not report it.
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The override's return type annotates the array, as the interface does.

## Older than this change

### F3 major, pre-existing: authenticationPluginClassName is instantiated before the driver checks that it implements AuthenticationPlugin, so whoever controls the connection URL can run the constructor of any class on the classpath. (security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:52-59` (outside the diff) · Confidence: high

- Problem: An application that builds the JDBC URL or properties from untrusted input lets that party load an arbitrary class (static initializer) and call its (Properties) or no-argument constructor. The ClassCastException comes only afterwards. It is reached once the server asks for a password, and the same party chooses the server.
- Evidence:
  - fact: `AuthenticationPluginManager.java:54-55` casts the result of `ObjectFactory.instantiate`; `util/ObjectFactory.java` calls `Class.forName(classname)` and `ctor.newInstance(args)` with no type check. The same code is at the merge base d281a788b.
  - fact: Run at a0cab93: `getPassword` with `authenticationPluginClassName` naming a class that is not a plugin ran its constructor, then threw `PSQLException` "... cannot be cast to class org.postgresql.plugin.AuthenticationPlugin".
- Reproducer:

  ```java
  public static class NotAPlugin {
    public NotAPlugin(Properties p) { System.out.println("ran"); }
  }
  Properties p = new Properties();
  p.setProperty("authenticationPluginClassName", NotAPlugin.class.getName());
  AuthenticationPluginManager.getPassword(AuthenticationRequestType.MD5_PASSWORD, p);
  // current: prints "ran", then PSQLException (ClassCastException text)
  // expected: PSQLException, nothing printed
  ```

- Proposed solution: Load the class without initializing it, require Class.asSubclass(AuthenticationPlugin.class), then construct. Doing this in ObjectFactory, with the expected type as a parameter, covers its other callers too.
- Retest: getPassword with authenticationPluginClassName naming a non-plugin class whose static initializer and constructor each set a flag throws PSQLException and leaves both flags unset.
- Disposition: follow_up
- Follow-up: not filed

### F6 minor, pre-existing: The login loop accepts AuthenticationOk in the middle of a SCRAM exchange, so a server that never sends SASLFinal is not asked to prove it knows the password. (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:812-815` (outside the diff) · Confidence: high

- Problem: A hostile or intercepting server completes a connection after receiving the client proof, without a server signature. The added harm is limited today because the driver also accepts AuthenticationOk with no SCRAM exchange at all and has no option to require one; the SCRAM mutual-authentication step is still silently skipped.
- Evidence:
  - fact: `ConnectionFactoryImpl.java:812-815`: `AUTH_REQ_OK` only logs and leaves the loop; nothing records whether `ScramAuthenticator.verifyServerSignature` ran. The same code is at the merge base d281a788b.
  - fact: Run at a0cab93 against a loopback fake server sending AuthenticationSASL, AuthenticationSASLContinue, then AuthenticationOk: the connection was established.
- Proposed solution: Once a SASL exchange has started, fail on AuthenticationOk unless the server signature was verified, and reject a second AuthenticationSASL.
- Retest: A fake server that sends AuthenticationOk after SASLContinue, or straight after AuthenticationSASL, gets a PSQLException; a complete SCRAM exchange still connects.
- Disposition: follow_up
- Follow-up: not filed

### F7 minor, pre-existing: The SCRAM iteration count sent by the server is not bounded, so a hostile server leaves a thread computing PBKDF2 long after loginTimeout has expired. (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Problem: The server chooses i up to about 2^31 before it has authenticated. With loginTimeout the caller gets an error, but the abandoned connection thread keeps a core busy, and repeated attempts accumulate such threads; with no loginTimeout the connect call blocks in the computation.
- Evidence:
  - fact: `jre7/sasl/ScramAuthenticator.java`, `processServerFirstMessage`, calls `serverFirstProcessor.clientFinalProcessor(password)` without any check of `getIteration()`. The same code is at the merge base d281a788b.
  - fact: Run at a0cab93 against a loopback fake server with `i=2000000000` and `loginTimeout=3`: "Connection attempt timed out." after 3 s, and the connection thread was still inside `com.ongres.scram.common.util.CryptoUtil`.
- Proposed solution: Reject a server-first-message whose iteration count exceeds a documented maximum (configurable) before deriving the key.
- Retest: A fake server sending i=2000000000 gets a prompt PSQLException and no thread remains in the key derivation; i=4096 still works.
- Disposition: follow_up
- Follow-up: not filed

### F10 minor, pre-existing: SCRAM authentication passes the password to the SASL library as a `String`, which the driver cannot clear. (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Problem: On this path, wiping the `char[]` still leaves the password on the heap. The commit message leaves this to a later change.
- Evidence:
  - fact: `core/v3/ConnectionFactoryImpl.java:791`: `new org.postgresql.jre7.sasl.ScramAuthenticator(user, castNonNull(String.valueOf(password)), pgStream)`.
  - fact: `jre7/sasl/ScramAuthenticator.java:35` keeps it in `private final String password`, and line 147 passes it to `clientFinalProcessor(password)`.
  - fact: `javap` on `com.ongres.scram:client:2.1` shows `clientFinalProcessor(java.lang.String)` and `clientFinalProcessor(byte[], byte[])` on `ScramSession.ServerFirstProcessor`.
  - fact: At the merge base d281a788b the password reached `ScramAuthenticator` as a `String` too: `new ...ScramAuthenticator(user, castNonNull(password), pgStream)` with `String password`.
- Proposed solution: Derive the client and stored keys from the `char[]` in the driver and use the `clientFinalProcessor(byte[], byte[])` overload, with SASLprep applied without leaving a `String`; or have the SASL library accept a `char[]`.
- Retest: A SCRAM login, with an ASCII password and with one that SASLprep changes, succeeds without the driver building a `String` from the password.
- Disposition: follow_up
- Follow-up: not filed

### F11 nit, pre-existing: A `.pgpass` password is read into the connection properties as a `String` even when an authentication plugin supplies the password. (security)

`pgjdbc/src/main/java/org/postgresql/Driver.java:699-706` (outside the diff) · Confidence: high

- Problem: A plugin user with a matching `.pgpass` entry gets an unused copy of that password that cannot be cleared.
- Evidence:
  - fact: `Driver.java:699-704` calls `PGPropertyPasswordParser.getPassword(...)` when `PASSWORD` is null and stores the result with `PGProperty.PASSWORD.set(result, password)`, without looking at `authenticationPluginClassName`.
  - fact: `util/PGPropertyPasswordParser.java:159` reads each line as a `String`, and `extractPassword` (line 199) builds the password as another.
- Proposed solution: Skip the `.pgpass` lookup when `authenticationPluginClassName` is set, or defer it to the default branch of `AuthenticationPluginManager.getPassword`.
- Retest: With a plugin configured, no `password` property, and a matching `.pgpass` line, the connection properties hold no password.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Has AuthenticationPlugin shipped in a release? The commit message says it has not, and the shallow clone has no tags to confirm it. If it has, the return-type change breaks existing plugins and needs a compatibility decision.
