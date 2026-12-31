# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 2 minor, 2 nit)
Revision: d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8

The switch to `char[]` changes the types, but the password still can't be fully cleared from memory: the driver never wipes it and makes `String` copies of it.

## Main problems

1. The password can still not be cleared from memory after the switch to `char[]` (major): `AuthenticationPluginManager` hands out bare password arrays and forgets them, so each caller has to wipe them and every copy, and none does. Findings F1, F2, F7.

## Findings

All paths are under `pgjdbc/src/`.

- **F1 major** `main/java/org/postgresql/plugin/AuthenticationPlugin.java:12-13`: The driver never zeroes the password `char[]` it gets from `getPassword`, and the interface does not say who owns it, so the password stays in the heap after login.
- **F2 major** `main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `getEncodedPassword` copies the plugin's `char[]` into an immutable `String` before encoding it, so MD5 and cleartext authentication leave a password copy that nobody can clear.
- **F3 minor** `main/java/org/postgresql/gss/GSSCallbackHandler.java:59`: No test runs the GSS password hand-off `pc.setPassword(password)`, so dropping the new `char[]` there would go unnoticed.
- **F7 minor** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: SCRAM authentication still copies the password into a `String` that cannot be cleared, and `getPassword` does not tell a plugin author.
- **F4 nit** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: `castNonNull(String.valueOf(password))` is redundant, since `String.valueOf` never returns null.
- **F5 nit** `test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: The test plugin declares `@Nullable char[]`, which marks the `char` elements nullable; the interface's form is `char @Nullable []`.

F1 is best settled before the interface ships. If plugins are first allowed to return a cached array, adding the wipe later would zero their stored passwords.

## Older than this change

- **F6 minor, pre-existing** `main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:684-690`: The cleartext password can stay in the driver's output buffer after it is sent, so clearing the `char[]` and the encoded `byte[]` does not remove it from memory. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F6 in.

## Needed to complete the review

- Is `AuthenticationPlugin` really unreleased, as the commit message says? The clone is shallow with no tags. If it has shipped, changing its return type breaks existing plugins and needs a compatibility note, which this review did not ask for.

## Also worth knowing

- **Tests:** all 7176 tests in the main test task passed (32 skipped). They ran 11 of 13 changed lines, and mutation testing on the authentication tests killed 6 of 7 mutants. The Kerberos suite (`test-gss`) was not run.
- **Build:** as committed, the build did not run here because a Gradle plugin dependency (`grgit-core:4.0.1`) could not be resolved. The test numbers come from a temporary copy adjusted to Gradle 8.0.1 and JDK 11.
- **Possible older SCRAM weakness, not verified:** the security reviewer saw the driver accept `AuthenticationOk` after a SCRAM exchange had started, without checking the server's final signature. It predates this change, was not filed as a finding and does not affect the result. It may deserve a separate look.

Nothing was posted, and the files and commit in your checkout are unchanged. The review's temporary worktrees have been removed.

Files are in `/var/tmp/eval-247/tmp/tmp.XeZ8Dlr7QB/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/`:
- `ledger.md`: each finding with its evidence, proposed fix and acceptance check
- `review.json`
