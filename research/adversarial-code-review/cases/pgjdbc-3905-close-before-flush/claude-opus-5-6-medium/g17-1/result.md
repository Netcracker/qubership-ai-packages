# Review: Remove ResourceLock, simplify checking for closed and add check for close in all functions of LargeObject

Result: REQUEST_CHANGES (3 major, 6 minor, 1 nit)
Revision: e3ea9a3bfce6330aea67b3ff555cd7c32a755134...ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539
Held until the code is settled: 2 findings (in the ledger)

The blocker is data loss: closing a `LargeObject` while its output stream still holds unflushed bytes now throws and drops them. On PostgreSQL 17, the base commit stores the 3 test bytes and the head stores 0. The full `:postgresql` test suite still passes, because no test covers this case.

## Main problems

1. **`close()` uses one flag for two decisions (major).** The single `closed` flag decides both which call performs the close and when other calls are refused. The first has to be settled atomically when `close()` starts, the second only after its final flush. Findings F1, F2, F12.
   - **Full fix (F12):** separate the two decisions. A prototype stored the bytes and had no failures in 5,000 rounds of each concurrent-close test. The existing large object and `Blob` tests passed.
   - **Smaller way out:** restore `close()` as it was at the base, keep the new `checkClosed()` calls, and drop the claim about concurrent close.
   - **Not enough:** only moving `closed = true` below the flush. It saves the bytes, but after a failed flush and a rollback, a repeated `close()` can close another object's descriptor.
2. **The closed-object test copies a block per method (minor).** Further methods are costly to add, and the first failure hides the rest. Findings F3, F4.
3. **The commits do not yet carry the message that should land (minor).** They record the steps of the work, not the final change and its effect on callers. Findings F5, F8, F9.

## Findings

All `LargeObject.java` locations are in `pgjdbc/src/main/java/org/postgresql/largeobject/`, and `LargeObjectManagerTest.java` is in `pgjdbc/src/test/java/org/postgresql/jdbc/`.

- **F1 major** `LargeObject.java:169`: `close()` sets `closed` before it flushes the output stream, so the flush is refused and the buffered bytes are lost. `Blob.free()` after `setBinaryStream()` loses data the same way, and `lo_close` and the `commitOnClose` commit are skipped.
- **F2 major** `LargeObject.java:166`: Two concurrent `close()` calls can still both send `lo_close` and abort the transaction, although the first commit says the change protects against concurrent close. This happened in 210 of 5,000 rounds at the head, 3,792 at the base, and none with the first commit's lock. That lock can deadlock with `BlobOutputStream.close()`, so restoring it is not the answer.
- **F12 major** `LargeObject.java:166`: `close()` uses one flag for two decisions, so no place to set the flag is right. This is the shared cause of F1 and F2.
- **F3 minor** `LargeObjectManagerTest.java:185`: Nine of the methods that gained `checkClosed()` are not tested on a closed object, so removing their check fails no test.
- **F4 minor** `LargeObjectManagerTest.java:185`: `closedLargeObjectThrowsException` chains eight copies of one try/fail/catch block, so the first failure hides the other calls and does not name the method.
- **F5 minor** `LargeObject.java:138`: Neither commit message says that `copy()`, `getInputStream()` and `getOutputStream()`, which used to work on a closed `LargeObject`, now throw.
- **F6 minor** `LargeObject.java:160`: The Javadoc of `close()` says only that other methods must not be called afterwards, not that they now throw.
- **F7 minor, pre-existing** `LargeObject.java:186`: No test closes a `LargeObject` opened with `commitOnClose`, so the commit in the rewritten `close()` never runs in the suite.
- **F10 nit, medium confidence** `LargeObject.java:129` (removed lines): Removing the `finalize()` comment also removes the only explanation of why a cleaner must not close an abandoned `LargeObject`.
- **F11 nit, pre-existing** `LargeObject.java:185`: `// true here as we dont care!!` refers to an argument that the `lo_close` call does not have.

## Older than this change

- **F13 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/largeobject/BlobOutputStream.java:226`: When its flush fails, `BlobOutputStream.close()` leaves the stream and its `LargeObject` open, so a repeated `close()` can write the old bytes into another large object. The base commit does the same, so this does not count towards the result. Follow-up issue: not filed.

This was a local review, so there is no tracker to file F13 in.

## Needed to complete the review

- What does issue 3904 report? Its text was not available. It decides whether `close()` has to be safe against concurrent calls or only repeated ones, and so whether the change fixes the issue. It does not affect F1.

The tests and probes ran on PostgreSQL 17 with JDK 21 only. Nothing was published, your checkout is unchanged, and the worktrees and containers created for the review are removed.

The ledger has the evidence, reproducers and acceptance criteria for every finding. Files are in `/var/tmp/eval-247/tmp/tmp.4Iaei4bj8T/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9`:
- review.json
- ledger.md
