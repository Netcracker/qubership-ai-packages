# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 2 minor, 2 nit)
Revision: d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8
Not checked: No MD5, cleartext, SCRAM or GSS login was run against a real PostgreSQL server or KDC, because none is available. The login paths were checked by reading, and some behavior by probes against a stub server.

## Main problems

1. **Login password copies have no owner that clears them (major):** no single place owns the password's lifetime, so no login path clears its copies. Findings F1, F2.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12`: The driver never clears the login password arrays or the copy in its output buffer, and nothing says who owns the `char[]` that `getPassword` returns.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: MD5 and cleartext authentication copy the `char[]` password into an immutable `String`, although the commit message names only SCRAM as still doing so.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56`: No test drives a GSS password login, so passing the `char[]` to `PasswordCallback` can break without any test failing.
- **F5 minor, medium confidence, question** `pgjdbc/src/main/java/org/postgresql/gss/MakeGSS.java:29`: Is `org.postgresql.gss.MakeGSS.authenticate` internal, given that its public signature changes from `String` to `char[]`?
- **F8 nit** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: `castNonNull(String.valueOf(password))` wraps a value that cannot be null; drop `castNonNull`.
- **F9 nit** `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: The test plugin declares `@Nullable char[]`, which marks the elements nullable rather than the array; the interface declares `char @Nullable []`.

## Older than this change

These do not count toward the result. There is no issue tracker for a local review, so no follow-up issues were filed.

- **F3 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:52`: The class named by `authenticationPluginClassName` is constructed before the driver checks that it is an `AuthenticationPlugin`, so whoever controls the connection URL can run the constructor of any class on the classpath. Follow-up issue: not filed.
- **F6 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:812`: The login loop accepts `AuthenticationOk` in the middle of a SCRAM exchange, so the server need not prove it knows the password. Follow-up issue: not filed.
- **F7 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: The server's SCRAM iteration count has no limit, so a hostile server can keep a thread computing long after `loginTimeout` expires. Follow-up issue: not filed.
- **F10 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: SCRAM authentication passes the password to the SASL library as a `String`, which the driver cannot clear. Follow-up issue: not filed.
- **F11 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/Driver.java:699`: A `.pgpass` password is read into the connection properties as a `String` even when a plugin supplies the password. Follow-up issue: not filed.

## Needed to complete the review

- Has `AuthenticationPlugin` shipped in a release? The commit message says it has not, but the shallow clone has no tags to confirm it. If it has shipped, changing the return type breaks existing plugins and needs a compatibility decision.

## Notes

- **F1's severity:** I read "allows for the caller to securely clear" as a promise about the driver, which is what calls `getPassword`. Even if you meant only that clearing is now possible, a plugin is never told when it is safe to wipe the array.
- **Fixing F1:** if the driver starts zeroing the array, plugins must return a new array or a clone each time. A cached array would be all zeros on the next connection.
- **Build checks:** the style check and Checker Framework passed. Coverage and mutation testing ran on a substitute Gradle 9.8.2 build, because the coverage tool does not work with the repository's Gradle 6.9.1. None of the 13 changed lines in that report was executed, since the tests that reach them need a server.

Nothing was published, and your checkout is unchanged. The full evidence, suggested fixes and acceptance checks are here:
- Ledger: `/var/tmp/eval-247/tmp/tmp.xo1T1ghakV/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/ledger.md`
- Review data: `/var/tmp/eval-247/tmp/tmp.xo1T1ghakV/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/review.json`
