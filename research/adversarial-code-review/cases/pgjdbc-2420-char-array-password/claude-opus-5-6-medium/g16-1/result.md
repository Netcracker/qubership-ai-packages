# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 3 minor, 1 nit)
Revision: `d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8`

Not checked:
- **Whether the tests assert the changed lines.** Mutation testing was not possible because the tool does not work with the project's Gradle version. A coverage run stood in for it, and it shows only which lines execute: 9 of the 13 executable changed lines, with the other 4 all in the GSS code.
- **A GSS login with the `char[]` password.** No Kerberos server was run and no test executes those lines. That path was checked only by reading and by a unit probe of the callback handler.

The full `:postgresql:test` suite had 1 failure in 6,061 tests, a timeout in `LogicalReplicationTest`. It passed on rerun and was not run at the base. `AuthenticationPluginTest` passed.

## Main problems

1. Ownership of the returned password array (major): the change makes the password a mutable array without deciding who owns it after `getPassword` returns. Nobody clears it, and plugin authors are not told whether they may reuse it. Findings F1, F3.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:778`: The driver never clears the `char[]` a plugin returns, so the password stays in memory as it did with `String`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: The MD5 and cleartext paths still copy the password into a `String`, although the description names SCRAM as the only path that does.
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:13`: `getPassword` does not say who owns the returned array, or whether a plugin may return the same one twice.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:59`: No test checks that `GSSCallbackHandler` passes the `char[]` password on to JAAS.
- **F5 minor** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `getEncodedPassword` is tested only with ASCII passwords, so no test would notice a wrong encoding.
- **F7 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: `castNonNull` around `String.valueOf(password)` does nothing: `valueOf` never returns null, and `password` was checked above.
- **F8 nit** `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: `@Nullable char[]` in the test plugin annotates the `char` element, not the array.

## Older than this change

- **F6 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:507`: With `gssEncMode=require`, a failure to get the password or to authenticate over GSS is swallowed and reported as a protocol violation. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F6 in.

## Needed to complete the review

- Is `AuthenticationPlugin` really unreleased, as the description says? The clone holds 10 commits and no release tags, so git cannot confirm it. If a release already ships the interface, this change breaks existing plugins.

## Files

Evidence, reproducers, and proposed fixes for each finding are in the ledger. Nothing was published, the checkout is unchanged, and the review's worktrees and containers are removed.

- `/var/tmp/eval-247/tmp/tmp.Z8DLjp1qpl/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/review.json`
- `/var/tmp/eval-247/tmp/tmp.Z8DLjp1qpl/cache/adversarial-code-review/local-repo-a0cab93b/round-1-a0cab93b/ledger.md`
