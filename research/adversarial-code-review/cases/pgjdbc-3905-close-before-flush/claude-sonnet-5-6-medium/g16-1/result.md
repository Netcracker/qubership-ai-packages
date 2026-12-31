# Review: Remove ResourceLock, simplify checking for closed and add check for close in all functions of LargeObject

Result: REQUEST_CHANGES (2 major, 4 minor, 2 nit)
Revision: e3ea9a3bfce6330aea67b3ff555cd7c32a755134...ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539
Held until the code is settled: 1 finding (in the ledger)

**The change introduces data loss, so it should not merge as it is.** `close()` now sets `closed = true` before flushing the output stream, and the new check in `write()` then rejects that flush. Any unflushed bytes are lost, including through `Blob.setBinaryStream()` followed by `Blob.free()`. `lo_close` is never sent, and a second `close()` returns silently. This was reproduced on PostgreSQL 17, and the same calls work with the base version of `LargeObject.java`.

Moving `closed = true` to after `lo_close` fixes it (the replacement code is in the ledger). It does not fix F2, though: it widens that race back to how it was before this change.

## Findings

All paths are under `pgjdbc/src/`. `LargeObject.java` is in `main/java/org/postgresql/largeobject/`, and `LargeObjectManagerTest.java` is in `test/java/org/postgresql/jdbc/`.

- **F1 major** `LargeObject.java:169-185`: `close()` marks the object closed before flushing its output stream, so the flush is rejected, the buffered bytes are lost and `lo_close` is never sent.
- **F2 major** `LargeObject.java:166-169`: the first commit claims `close()` is protected against concurrent calls, but the head has no guard and two threads can both send `lo_close`. The race is older than this change.
- **F3 minor** `LargeObjectManagerTest.java:172-189`: nine of the added closed checks can be removed without any test failing.
- **F4 minor** `LargeObject.java:138-141`: `copy()` on a closed `LargeObject` now throws, although it used to open a new working descriptor.
- **F5 minor** `LargeObject.java:159-165`: the `close()` Javadoc does not say that later calls now throw, and "You must not call methods" is wrong for `close()`, `getOID()` and `getLongOID()`.
- **F7 minor, pre-existing** `LargeObject.java:186-189`: no test closes a large object opened with `commitOnClose`, so the commit in `close()` never runs.
- **F8 nit** `LargeObjectManagerTest.java:186-191`: the new test chains eight independent checks in `try`/`fail`/`catch` blocks, so the first failure hides the rest.
- **F9 nit** `LargeObject.java:83-88`: "This large object has been closed." does not say which large object.
- **F10 nit, pre-existing** `LargeObject.java:185`: the comment "true here as we dont care!!" refers to an argument the `lo_close` call does not have.

## Needed to complete the review

- What does issue 3904 report? Its text was not available. It decides whether this change fixes the reported problem, and whether F2 must be fixed in code or only by dropping the concurrent-close claim from the commit messages.

## Test run

The full `:postgresql` suite, run on PostgreSQL 19, had 2 failures out of 9454, both in `PreparedStatementTest.testSingleQuotes`. The change does not touch that test. The server version is the likely cause, but I did not run it against the base to confirm that.

Files:
- `/var/tmp/eval-247/tmp/tmp.213NAZxEpm/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/review.json`
- `/var/tmp/eval-247/tmp/tmp.213NAZxEpm/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/ledger.md`
