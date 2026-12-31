# Review ledger: feat: Change AuthenticationPlugin interface to use char[] rather than String

local:repo@a0cab93be327f9379533e27469f28821006cd5b8 · revision a0cab93be327f9379533e27469f28821006cd5b8

Result: REQUEST_CHANGES (2 major, 2 minor, 2 nit)
Axes run: security (single, profile medium; added lines not read: 0 of 18 (0%), scanned only: 0, shards/unread.md), correctness (single, profile medium; added lines not read: 0 of 18 (0%), scanned only: 0, shards/unread.md), tests (single, profile medium; added lines not read: 0 of 20 (0%), scanned only: 0, shards/unread.md), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), least-surprise (group-2, profile medium), compatibility (group-2, profile medium), problem-fit (group-2, profile medium), simplicity (group-2, profile medium; added lines not read: 0 of 18 (0%), scanned only: 0, shards/unread.md), concurrency-lifecycle (group-2, profile medium; added lines not read: 0 of 18 (0%), scanned only: 0, shards/unread.md), measurements (coverage executed 11/13 changed lines and 4/4 branches (7176 tests, 0 failed, 32 skipped); PIT, narrowed to authentication tests, killed 6/7 mutants, 1 not reached; on an adjusted build (Gradle 8.0.1, JDK 11)), family-sweep (FAM1 swept, root-cause finding F1); skipped: result-fidelity (no value users read as a result changes), reliability (no timeout, retry, limit, replaced mechanism, or resume promise), telemetry (no signal, failure branch, or wait added or changed), performance (no per-item or loop path; authentication runs once per connection), formats (no hand-written format changes), helm-charts (no Helm chart), vocabulary (no comment, new member name, or output text added), naive-reader (no doc comment or output text added or changed), agent-instructions (no instructions or decision record files); failed: none

## Class C1: The password can still not be cleared from memory after the switch to `char[]`

Root cause: `AuthenticationPluginManager` hands out bare password arrays and forgets them, so each consumer has to wipe them and every copy itself, and none does (F1).

### F1 major: The driver never zeroes the password `char[]` it gets from `getPassword`, and the interface does not say who owns it, so the password stays in the heap after login. (security, correctness, comments, architecture, problem-fit, concurrency-lifecycle)

`pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-13` · Confidence: high

- Problem: The driver is the caller and the plugin is not told when the driver has finished with the array, so the plugin cannot know when to wipe it. The interface is unreleased according to the commit message: once it ships with plugins free to return a cached array, adding the wipe later would zero those plugins' passwords. `AuthenticationPluginManager` hands out the array and forgets it, so each caller also has to remember to wipe it and every copy it derives, and a new authentication method starts without the wipe.
- Evidence:
  - fact: No code on the authentication paths overwrites the array or the encoded `byte[]`: `AuthenticationPluginManager.java:60` and `:82`, the MD5, cleartext, GSS and SASL branches of `ConnectionFactoryImpl.java` (`:663`, `:684`, `:500`, `:759`, `:778-791`), `MakeGSS`, and `GSSCallbackHandler` contain no `Arrays.fill` or other write.
  - fact: `plugin/AuthenticationPlugin.java:12-13` has no Javadoc on the interface or on `getPassword`.
  - fact: The commit message says the change "allows for the caller to securely clear any provided password."
  - fact: The places that handle a password copy, under `pgjdbc/src/main/java/org/postgresql/`: `core/AuthenticationPluginManager.java:45-47` (array made from the `password` property), `:60` (plugin's array), `:82` (`String` and encoded `byte[]`); `core/v3/ConnectionFactoryImpl.java:500` (GSS encryption), `:663` (MD5 `byte[]`), `:684` (cleartext `byte[]`), `:688` (output buffer), `:759` (GSS), `:791` (SCRAM `String`); `gss/GSSCallbackHandler.java:59` (`PasswordCallback` copy) and `util/MD5Digest.java:35` (digest block). The last two need no change.
  - inference: Nothing ties a copy's lifetime to its use, since `getPassword` and `getEncodedPassword` return bare arrays.
- Reproducer:

  ```java
  static char[] last;
  public char[] getPassword(AuthenticationRequestType type) {
    return last = "s3cret".toCharArray();
  }
  // after connecting with this plugin to a server that asks for a cleartext or SCRAM password:
  new String(last); // current: "s3cret"; expected: every element is '\0'
  ```

- Proposed solution: Let `AuthenticationPluginManager` own the lifetime: a caller passes it the action that needs the password (one form lends the `char[]`, passing on `null` for GSS; one lends the UTF-8 bytes), and it wipes in a `finally` every array it created or received. Use it for the MD5 and cleartext branches, both GSS call sites (`ConnectionFactoryImpl.java:500` and `:759`), and SASL (`:778-791`). Encode without a `String`, for example with a `CharsetEncoder` over `CharBuffer.wrap(password)` into a buffer sized by `maxBytesPerChar` (`StandardCharsets.UTF_8.encode` can reallocate for non-ASCII input and leave the first buffer unzeroed), lend an array of exactly the encoded length, and zero the buffer too. SCRAM still needs a `String` while the library requires one. The copy in the send buffer is older than this change and is reported separately (F6). Document on `getPassword` that the driver overwrites the array, so an implementation must return a new one on each call rather than a cached one, and what `null` means.
- Retest: With a plugin that keeps a reference to each array it returned, every such array is all '\0' after both a successful and a failed (wrong password) login with cleartext, MD5 and SCRAM authentication, and after a GSS attempt; the Javadoc of `getPassword` states that the driver overwrites the array.

### F2 major: `getEncodedPassword` copies the plugin's `char[]` into an immutable `String` before encoding it, so MD5 and cleartext authentication leave a password copy that nobody can clear. (correctness, change-description, intent-scope, security)

`pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82` · Confidence: high

- Problem: Clearing the array does not remove this copy. The commit message says call sites use the `char[]` directly wherever possible and names only SASL as converting it to a `String`, but this conversion is avoidable.
- Evidence:
  - fact: `AuthenticationPluginManager.java:82`: `return String.valueOf(password).getBytes(StandardCharsets.UTF_8);`
  - fact: `ConnectionFactoryImpl.java:663` (MD5) and `:684` (cleartext) obtain the password through this method.
  - fact: Commit message: "Call sites within the driver have been updated to use the char[] directly wherever possible."
- Proposed solution: Fix it with F1, whose password owner encodes from the array and wipes what it creates. If F1 is deferred, this is deferred with it.
- Retest: No `String` is built from the password on the cleartext and MD5 paths (neither `String.valueOf`, `new String`, nor `String.copyValueOf`), and a non-ASCII password, including a surrogate pair, yields exactly its UTF-8 bytes with no trailing zeros.

### F7 minor: SCRAM authentication still copies the password into a `String` that cannot be cleared, and `getPassword` does not tell a plugin author. (correctness)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Problem: A plugin that clears its array after login still leaves the password in the heap on SCRAM servers. The commit message says so, but a plugin author reads the interface.
- Evidence:
  - fact: `core/v3/ConnectionFactoryImpl.java:791` passes `String.valueOf(password)` to `ScramAuthenticator`, which keeps it in `private final String password` (`jre7/sasl/ScramAuthenticator.java:35`) and passes it to `clientFinalProcessor(password)` (line 147). At d281a788b227b73e5a5236a10f3e5f5e73d011e7 the driver passed on the `String` it received; the change adds the copy.
  - fact: Commit message: "The SASL (i.e. \"SCRAM\") internals have not been updated to use a char[] array as the entirety of that library uses String types for provided passwords."
  - fact: `ScramSession.ServerFirstProcessor` in scram client 2.1 has `clientFinalProcessor(String)` and `clientFinalProcessor(byte[], byte[])` (client key, stored key), and no `char[]` password overload.
  - fact: `plugin/AuthenticationPlugin.java:12-13` has no Javadoc.
- Proposed solution: State in the Javadoc of `getPassword` that SCRAM authentication keeps a copy of the password that the caller cannot clear.
- Retest: Either no `String` is built from the password on the SCRAM path, or the Javadoc of `getPassword` states that SCRAM authentication keeps a copy that the caller cannot clear.

## Findings without a class

### F3 minor: No test runs the GSS password hand-off `pc.setPassword(password)`, so dropping the new `char[]` there would go unnoticed. (tests)

`pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59` · Confidence: high

- Problem: A GSS login that needs the password (JAAS with no cached ticket) could break with the suite still green.
- Evidence:
  - fact: Coverage of `:postgresql:test` (7176 tests, 0 failed, 32 skipped) does not execute `GSSCallbackHandler.java:59`, and the mutant that removes the `setPassword` call is reached by no test.
  - fact: `test-gss/jaas.conf` sets `doNotPrompt=true`.
  - inference: With `doNotPrompt=true`, `Krb5LoginModule` would not ask the callback handler for a password, so the `test-gss` program would not reach this line either.
- Reproducer:

  ```java
  PasswordCallback pc = new PasswordCallback("password", false);
  new GSSCallbackHandler("user", "secret".toCharArray()).handle(new Callback[]{pc});
  // passes at the head; with pc.setPassword(password) removed, getPassword() is null
  assertArrayEquals("secret".toCharArray(), pc.getPassword());
  ```

- Proposed solution: Add a unit test in package `org.postgresql.gss` that passes a `PasswordCallback` to the handler; it needs no Kerberos server.
- Retest: A test in the suite gives `GSSCallbackHandler` a password, handles a `PasswordCallback`, and asserts that the callback holds that password; it fails when the `setPassword` call is removed.

### F4 nit: `castNonNull(String.valueOf(password))` is redundant: `String.valueOf` never returns null. (simplicity)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791` · Confidence: high

- Evidence:
  - fact: `ConnectionFactoryImpl.java:779` throws when `password == null`, and `:791` still wraps `String.valueOf(password)` in `castNonNull`.
- Suggestion:

  ```java
                  scramAuthenticator = new org.postgresql.jre7.sasl.ScramAuthenticator(user, String.valueOf(password), pgStream);
  ```

- Retest: The argument is passed without `castNonNull` and the nullness check still passes.

### F5 nit: The test plugin declares `@Nullable char[]`, which marks the `char` elements nullable; the interface's form is `char @Nullable []`. (least-surprise, tests)

`pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35` · Confidence: high

- Evidence:
  - fact: `AuthenticationPlugin.java:13` declares `char @Nullable [] getPassword(...)`.
  - fact: `CONTRIBUTING.md:167`: "In array types, a type annotation appears immediately before the type component (either the array or the array component) it refers to."
- Suggestion:

  ```java
      public char @Nullable [] getPassword(AuthenticationRequestType type) throws PSQLException {
  ```

- Retest: The override does not annotate the `char` element type.

## Older than this change

### F6 minor, pre-existing: The cleartext password can stay in the driver's output buffer after it is sent, so clearing the `char[]` and the encoded `byte[]` does not remove it from memory. (security)

`pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:684-690` (outside the diff) · Confidence: high

- Problem: `PGStream.send` copies the bytes into the 8192-byte buffer of a `BufferedOutputStream` (with GSS encryption, into the buffer of `GSSOutputStream`), and `flush` does not erase it. Later messages overwrite only as many bytes as they are long, so most of a long password, such as an access token, can survive for as long as the connection lives. TLS does not help, because this buffer holds the plaintext.
- Evidence:
  - fact: `core/v3/ConnectionFactoryImpl.java:688-690` calls `pgStream.send(encodedPassword)` and `flush()` and nothing overwrites the buffer; `core/PGStream.java:267` creates `new BufferedOutputStream(connection.getOutputStream(), 8192)`. The same lines send the password at d281a788b227b73e5a5236a10f3e5f5e73d011e7.
  - fact: Run at the head against PostgreSQL 16 with `password` authentication, a plugin, and `sslmode=disable`, reading `pgOutput.buf` by reflection: with a 1006-character password, 927 of its bytes are still at their offset after connect and after `select 1`; with `assumeMinServerVersion=12`, the whole password (1006 characters, and also a 20-character one) is in the buffer after connect.
  - inference: By reading `gss/GSSOutputStream.java`, its `flush` wraps and sends the buffer and resets the index without erasing it; the GSS case was not run.
- Reproducer:

  ```java
  // connect with password auth and assumeMinServerVersion=12, then read by reflection
  // (--add-opens java.base/java.io=ALL-UNNAMED): connection.queryExecutor.pgStream.pgOutput.buf
  // current: the password bytes start at buf[5]; expected: they appear nowhere in buf
  ```

- Proposed solution: Once the password message has been flushed, no buffer the driver owns should still hold its bytes, on a plain, TLS, or GSS-encrypted stream. This needs an erase operation on the stream: `BufferedOutputStream` offers none, and writing zeros through it would send them to the server.
- Retest: After connecting with cleartext password authentication, no output buffer of the connection's PGStream contains the password bytes, both for a short password with `assumeMinServerVersion=12` and for a password of 1000 characters with default settings.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- Is AuthenticationPlugin really unreleased, as the commit message says? The clone is shallow with no tags. If it shipped in a release, changing its return type breaks existing plugins and owes a compatibility note.
