# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 4 minor, 0 nit)
Revision: `d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8`

Not checked:
- **Build and tests:** the project's own build, style checks and test suite did not run. Gradle could not resolve a build dependency here, and there is no PostgreSQL server. The main sources were compiled directly instead.
- **Real logins:** no MD5, SCRAM or GSS login ran to success, because there was no PostgreSQL or Kerberos server. Stub servers covered the driver's side only up to the password or the first SCRAM message.
- **Test coverage of the changed lines:** this was not measured, because the available coverage tool does not run on this build's Gradle version.

The review found no functional regression in how passwords are encoded or sent.

## Main problems

1. Copies of the plugin's password stay in memory (major): the change switches the password's type to `char[]`, but no code in the driver is responsible for limiting and clearing the copies it makes. Findings F1, F2. The fix for F1 also resolves F2.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:74`: The driver never clears the `char[]` a plugin returns, although the commit gives secure clearing as the reason for the new type.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `getEncodedPassword` copies the password into a `String` for MD5 and cleartext authentication, although the commit message says call sites use the `char[]` directly wherever possible.
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56`: No test checks that the GSS code path passes the `char[]` password to the JAAS login, although the commit message names this path as updated.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: No test covers `getEncodedPassword` for a plugin password that is non-ASCII, empty, or null.
- **F5 minor** `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: `@Nullable char[]` in the test plugin marks the `char` elements as nullable, not the array; write `char @Nullable []` as the interface does.
- **F6 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:29`: Is `MakeGSS.authenticate` internal, so that changing its `password` parameter from `String` to `char[]` needs no compatibility overload or release note?
- **F10 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null.

## Older than this change

- **F7 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:812`: `doAuthentication` accepts AuthenticationOk in the middle of a SCRAM exchange, so a server that skips its final message is never verified. Follow-up issue: not filed.
- **F8 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:31`: The Javadoc of `AuthenticationPluginManager.getPassword` says it is called only when the server requests a password, but GSS encryption calls it before any authentication request. Follow-up issue: not filed.
- **F9 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/ds/common/BaseDataSource.java:1335`: The Javadoc of `setAuthenticationPluginClassName` says the plugin supplies encoded bytes, but it returns the password as characters. Follow-up issue: not filed.
- **F11 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:686`: After cleartext authentication, the output buffer of `PGStream` keeps the password until later messages overwrite it. Follow-up issue: not filed.
- **F12 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:67`: After cleartext authentication over a GSS-encrypted connection, the buffer of `GSSOutputStream` keeps the password unencrypted. Follow-up issue: not filed.

This review ran on a local range, so there is no tracker to file these follow-ups in.

One more old defect is outside this change and has no finding number. `GSSOutputStream.write(byte[], int, int)` never advances `pos`, so a write that crosses the end of the buffer sends wrong bytes. In a probe with a 16-byte buffer already holding 10 bytes, `ABCDEFGHIJ` went out as `ABCDEFABCD`. It corrupts data on GSS-encrypted connections, so it probably deserves its own issue.

## Needed to complete the review

- Is `AuthenticationPlugin` really unreleased, as the commit message says? The clone is shallow and has no release tags, so the review could not confirm it. If a release has shipped the `String` signature, this change breaks existing plugins, and the review needs a compatibility finding.

The ledger has the evidence, proposed fixes and acceptance checks for the numbered findings. Nothing was published, the checkout is unchanged, and the review's worktrees are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.vRo85UYZLY/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b`:
- `/var/tmp/eval-247/tmp/tmp.vRo85UYZLY/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/review.json`
- `/var/tmp/eval-247/tmp/tmp.vRo85UYZLY/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/ledger.md`
