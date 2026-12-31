# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 5 minor, 1 nit)
Revision: `d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8`
Not checked: a successful Kerberos login with the new `char[]` password. No Kerberos server was available, so the GSS paths were checked by reading, with a fake server, and with unit tests of the callback handler.

## Main problems

1. **Ownership of the password array is undecided (major).** The driver now receives a password array that can be cleared, but the change never decides that the driver owns it. As a result, nothing clears the password or its encoded copy, and plugin authors aren't told what happens to their array. Findings F1, F2, F5; F1 carries the main fix.

## Findings

Paths are under `pgjdbc/src/main/java/org/postgresql/` unless they start with `pgjdbc/`.

- **F1 major** `core/v3/ConnectionFactoryImpl.java:778`: The driver never clears the `char[]` password it receives from a plugin, so the password stays in memory after authentication, as it did with `String`.
- **F2 major** `core/AuthenticationPluginManager.java:82`: `getEncodedPassword` copies the `char[]` into a `String` for MD5 and cleartext logins, although the commit message names SCRAM as the only place that still does.
- **F5 minor** `plugin/AuthenticationPlugin.java:12`: `AuthenticationPlugin.getPassword` does not say who owns the returned `char[]`.
- **F6 minor** `gss/GSSCallbackHandler.java:59`: No test checks that the GSS callback handler passes the `char[]` password to the JAAS `PasswordCallback`.
- **F7 minor** `core/AuthenticationPluginManager.java:82`: No test covers a non-ASCII password through the rewritten `char[]`-to-UTF-8 conversion in `getEncodedPassword`.
- **F8 minor** `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: The test plugin's `@Nullable char[]` marks the `char` elements as nullable, not the array.
- **F10 minor, medium confidence, question** `gss/MakeGSS.java:29`: Is the public method `MakeGSS.authenticate` internal, so that its `password` parameter may change from `String` to `char[]` without an overload or a note?
- **F11 nit** `core/v3/ConnectionFactoryImpl.java:791`: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null.

## Older than this change

These do not count towards the result.

- **F3 major, pre-existing** `core/AuthenticationPluginManager.java:54`: `authenticationPluginClassName` initializes and constructs any class on the classpath before checking that it is an `AuthenticationPlugin`. Follow-up issue: not filed.
- **F4 major, pre-existing** `jre7/sasl/ScramAuthenticator.java:147`: SCRAM authentication accepts any iteration count from the server, so a hostile server can keep a client thread computing for minutes, even after `loginTimeout` has expired. Follow-up issue: not filed.
- **F9 minor, pre-existing** `core/AuthenticationPluginManager.java:31`: The Javadoc of `AuthenticationPluginManager.getPassword` says it runs only when the server requests a password, but both GSS paths call it without such a request. Follow-up issue: not filed.
- **F12 minor, pre-existing** `core/v3/ConnectionFactoryImpl.java:684`: After a cleartext login, `PGStream` keeps the password in its output buffer while the connection is open, until later messages overwrite it. Follow-up issue: not filed.
- **F13 minor, pre-existing** `gss/GSSOutputStream.java:65`: On a GSS-encrypted connection, `GSSOutputStream` keeps a cleartext password in its buffer after sending it. Follow-up issue: not filed.

This review ran on a local revision, so there is no tracker to file these five in.

## Needed to complete the review

- Has `AuthenticationPlugin` really not been released yet? The changelog and the 42.3.2 development version agree with the commit message, but the clone has no tags and I had no released jar to check. If it was released, the signature change breaks existing plugins.

## Tests run

- **Full `:postgresql` suite at the head:** 7,176 tests ran against PostgreSQL 14, with 0 failures and 32 skipped. This used a substitute Gradle 8.14.4 build, because the coverage tool fails on the repository's Gradle 6.9.1.
- **Repository's own build:** the same tests had one failure, a 60-second timeout in `LogicalReplicationTest.testDuringSendBigTransactionReplicationStreamCloseNotActive`. That test passed in the substitute build. I did not run the base revision, so I can't say whether the test is flaky.
- **Coverage:** tests execute 11 of the 13 changed lines. The two missed lines are both on the GSS path: `ConnectionFactoryImpl.java:759` and `GSSCallbackHandler.java:59`.

The ledger has the evidence, reproducers and proposed fixes for every finding. The checkout is unchanged, the review's worktrees are removed, and nothing was published.

- `/var/tmp/eval-247/tmp/tmp.n6TW4O9GLM/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/review.json`
- `/var/tmp/eval-247/tmp/tmp.n6TW4O9GLM/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/ledger.md`
