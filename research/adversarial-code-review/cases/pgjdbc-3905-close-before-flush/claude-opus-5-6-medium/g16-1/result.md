# Review: Closed-state checks and `close()` rewrite in `LargeObject`

Result: REQUEST_CHANGES (3 major, 5 minor, 0 nit)
Revision: `e3ea9a3bfce6330aea67b3ff555cd7c32a755134...ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539`
Held until the code is settled: 1 finding (F5, in the ledger; included in the counts above)

The full `:postgresql` test suite passes at the head (18,928 tests, 0 failures), so no existing test catches F1. F1 was reproduced against live PostgreSQL servers: it fails at the head and passes at the base. With the fix suggested in the ledger, all the F1 cases store their data, and the existing large-object and Blob tests pass.

## Main problems

1. The closed-object test is a hand-written chain of calls (major): it repeats one block per method in a single test method, so each further method costs another copy and one failure hides the rest. Findings F3, F7.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169-180`: `close()` sets `closed` before it flushes the output stream, so with unflushed bytes in `getOutputStream()` it throws and the data is lost.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169`: The first commit claims to protect against concurrent `close()`, but the second removes the lock, and two threads can still both run `lo_close`.
- **F3 major** `pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:185-191`: `closedLargeObjectThrowsException` calls 8 of the 19 methods that check for a closed object, so the check can be removed from 9 of the others without a test failing.
- **F4 minor** (commit messages): Neither commit message says that calls which used to succeed on a closed `LargeObject`, such as `copy()` and the stream getters, now throw.
- **F6 minor** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:160`: The `close()` Javadoc still only forbids later calls and does not say that they now throw.
- **F7 minor** `pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:186-198`: `closedLargeObjectThrowsException` chains eight copies of one try/fail/catch block, so the first missing check hides the others, and the failure names neither the method nor the error.
- **F8 minor** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:166-169`: No test covers a second `close()` after `lo_close` failed, which the change turns from an error into a no-op.
- **F9 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:186-189`: No test closes an object opened with `commitOnClose`, so the rewritten `close()` could drop the commit unnoticed.

## Needed to complete the review

- Does issue 3904 report the concurrent `close()` race? Its text was not available to this review. If it does, dropping the claim from the commit message does not settle F2, and the code has to handle the race. In a two-thread stress test, 1,177 of 5,000 rounds still failed at the head, against all 5,000 at the base and none at the first commit.

Nothing was published, and the checkout is unchanged. The evidence, reproducers, proposed fixes, and acceptance checks are in the ledger.

Files are in `/var/tmp/eval-247/tmp/tmp.lLWMwugST8/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/`:
- `review.json`
- `ledger.md`
