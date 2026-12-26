# Review: feat: Change AuthenticationPlugin interface to use char[] rather than String

Result: REQUEST_CHANGES (2 major, 2 minor, 1 nit)
Revision: `d281a788b227b73e5a5236a10f3e5f5e73d011e7...a0cab93be327f9379533e27469f28821006cd5b8`
Not checked:
- No login was run to success, because there is no PostgreSQL or Kerberos server. `AuthenticationPluginTest` could not run, and the GSS paths were checked mostly by reading.
- The Checker Framework did not run, so the nullness annotations were checked by reading only.

## Main problems

1. Nobody owns the password array (major): the change makes the password a mutable array without deciding who owns it after `getPassword` returns. No code clears it or the copies made from it, and the interface states no rule. Findings F1, F2, F3; F1 carries the main fix, and F2 needs its own.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:40`: The driver never clears the `char[]` it gets from an `AuthenticationPlugin`, nor the bytes it encodes from it, so the password stays in memory as it did with `String`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: `getEncodedPassword` copies the `char[]` into a `String`, although the commit message says call sites use the `char[]` directly wherever possible.
- **F3 minor** `pgjdbc/src/main/java/org/postgresql/plugin/AuthenticationPlugin.java:12`: `AuthenticationPlugin.getPassword` does not say who owns the returned `char[]` or whether the driver may overwrite it.
- **F4 minor** `pgjdbc/src/main/java/org/postgresql/gss/GSSCallbackHandler.java:56`: No test checks that a `char[]` password reaches the JAAS `PasswordCallback` on the GSS path.
- **F5 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/AuthenticationPluginManager.java:82`: No test passes a non-ASCII password through the rewritten UTF-8 encoding in `getEncodedPassword`.
- **F6 nit** `pgjdbc/src/test/java/org/postgresql/test/plugin/AuthenticationPluginTest.java:35`: `@Nullable char[]` in the test plugin marks the elements as nullable, not the array; write `char @Nullable []`.
- **F7 nit, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:791`: `castNonNull` around `String.valueOf(password)` is redundant, because `String.valueOf(char[])` never returns null.

## Older than this change

- **F8 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/core/v3/ConnectionFactoryImpl.java:686`: After a cleartext login, the password bytes stay in `PGStream`'s output buffer while the connection is open. Follow-up issue: not filed.
- **F9 minor, medium confidence, pre-existing** `pgjdbc/src/main/java/org/postgresql/gss/GSSOutputStream.java:65`: `GSSOutputStream.flush` leaves the unencrypted password in its buffer after a cleartext login over a GSS-encrypted connection. Follow-up issue: not filed.

This review ran on a local range, so there is no tracker in which to file follow-up issues for F8 and F9.

## Needed to complete the review

- Is `AuthenticationPlugin` really unreleased, as the commit message says? The clone is shallow and has no tags, so this was not confirmed. If a release already has the `String` signature, the change breaks existing plugins.

## Files

Nothing was published. The checkout is unchanged, and all worktrees created for the review are removed. Four scratch items from the verification step remain in `/tmp`, because its cleanup command was denied: `build_review.py`, `vcp`, `vdir` and `vp.tQeh`.

The ledger has the evidence, proposed fix and acceptance check for each finding.

- `/var/tmp/eval-247/tmp/tmp.7hqW5bujuQ/cache/adversarial-code-review/local-repo-head-a0cab93b/round-1-a0cab93b/review.json`
- `/var/tmp/eval-247/tmp/tmp.7hqW5bujuQ/cache/adversarial-code-review/local-repo-head-a0cab93b/round-1-a0cab93b/ledger.md`
