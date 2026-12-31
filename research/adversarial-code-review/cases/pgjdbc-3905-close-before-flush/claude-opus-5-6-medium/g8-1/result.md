# Review: LargeObject: check for closed in all functions

Result: REQUEST_CHANGES (3 major, 6 minor, 1 nit)
Revision: `e3ea9a3bfce6330aea67b3ff555cd7c32a755134...ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539`
Not checked: with no PostgreSQL server available, the large-object tests did not run, including the new `closedLargeObjectThrowsException`. The server's response to a second `lo_close` is also unchecked. `LargeObject` was run against a fake `Fastpath` instead.

## Main problems

1. **Closing a large object with unflushed output** (major): `close()` sets `closed` before its own flush. The flush writes through a method that now rejects a closed object, and no test closes an object in that state. Findings F1, F4.
2. **The claimed protection against concurrent `close()`** (major): the second commit removes the lock on which the first commit's claim rests, so neither the code nor a test backs the claim. Findings F2, F3.

## Findings

`LargeObject.java` is in `pgjdbc/src/main/java/org/postgresql/largeobject/`, and `LargeObjectManagerTest.java` is in `pgjdbc/src/test/java/org/postgresql/jdbc/`.

- **F1 major** `LargeObject.java:169`: `LargeObject.close()` throws and loses the buffered data when its output stream holds unflushed bytes, because it sets `closed` before it flushes.
- **F2 major** `LargeObject.java:166`: Two threads that call `LargeObject.close()` at the same time can still both send `lo_close`, although the first commit message says a lock protects against concurrent close.
- **F3 major** `LargeObject.java:166`: No test covers the fix for concurrent close that the first commit claims: a second `close()` while the first is still running.
- **F4 minor** `LargeObject.java:169`: No test closes a `LargeObject` whose output stream still holds buffered bytes, so the suite does not report that `close()` fails there.
- **F5 minor** `LargeObjectManagerTest.java:172`: The new test leaves eight of the added closed checks untested, although the commit claims a check "in all functions of LargeObject".
- **F6 minor** `LargeObjectManagerTest.java:186`: `closedLargeObjectThrowsException` chains eight copies of the same try/fail/catch block, so the first failure hides the methods after it.
- **F7 minor** (commit messages): Neither commit message says what callers now get after `close()`, including that `copy()` stops working.
- **F8 minor** (first commit message): `Fixes #Issue 3904` does not reference the issue; write `Fixes #3904`.
- **F9 minor** `LargeObject.java:160`, outside the diff: The Javadoc of `close()` does not say that later calls now throw an `SQLException`.
- **F10 nit, medium confidence** `LargeObject.java:132`, removed lines: Deleting the `finalize` comment also deletes the package's only explanation of why a large object must not be closed during garbage collection.

## Needed to complete the review

- **What does issue 3904 report?** Its text was not available. If it reports two threads closing the same object, removing the lock leaves that defect unfixed. If not, F2 is settled by dropping the claim from the commit message, and F3 needs no test.
- **Do the large-object tests pass at this head?** They need a PostgreSQL server, and a failure there would add a finding.

The ledger has the evidence for each finding, plus reproducers and proposed fixes where they apply, including a ready-to-apply reordering for F1.

Files are in `/var/tmp/eval-247/tmp/tmp.Re11r4Ke0n/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/`:
- `review.json`
- `ledger.md`
