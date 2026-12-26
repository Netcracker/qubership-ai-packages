# Review: Check for a closed LargeObject

Result: REQUEST_CHANGES (2 major, 6 minor, 2 nit)
Revision: `e3ea9a3bfce6330aea67b3ff555cd7c32a755134...ec7ce5e9f3bc3f09c4a1c53abb7ad3d5282ae539`
Not checked: whether the `close()` Javadoc and the new error message read clearly to someone who has not seen the code. The reviewer who checked them had already read the diff.
Held until the code is settled: 1 finding (in the ledger)

## Main problems

1. `close()` does not keep the closed state in step with releasing the descriptor (major). It marks the object closed before the flush and `lo_close` have succeeded, and nothing stops two threads doing this at once. Findings F1 and F2; fixing F1 addresses the root cause.

**F1 is a regression that loses data.** If the output stream holds unflushed bytes, `close()` now throws, because its own flush is rejected as a write to a closed object. The bytes are lost, `lo_close` and the `commitOnClose` commit never run, and a second `close()` reports success. A probe with a stub `Fastpath` showed this; the base commit writes, closes and commits normally.

Moving `closed = true` below the flush is not enough on its own. It must come after `lo_close` succeeds, and `os` must be kept until the flush succeeds.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/largeobject/LargeObject.java:169`: `close()` sets `closed` before flushing, so closing with buffered output throws, never sends `lo_close` or commits, and a second `close()` returns success.
- **F2 major, medium confidence, question** `LargeObject.java:166`: Does issue 3904 require `close()` to be safe against a concurrent `close()`? The first commit claims a lock for that, and the head has none.
- **F3 minor** `LargeObject.java:138`: `copy()` and other calls on a closed `LargeObject` now throw, and no commit message or changelog entry tells callers.
- **F4 minor** `LargeObject.java:163`: The `close()` Javadoc does not say that later calls throw, or that a second `close()` does nothing.
- **F6 minor** `pgjdbc/src/test/java/org/postgresql/jdbc/LargeObjectManagerTest.java:183`: No test checks the closed-object guard of `copy()`, two `write` overloads, `seek(int, int)`, `seek64`, `tell64`, `truncate64`, or the bounded `getInputStream` overloads.
- **F7 minor** `LargeObjectManagerTest.java:186`: The new test repeats one try/fail/catch block eight times, so the first failure hides the rest; use `assertThrows` inside `assertAll`.
- **F8 minor** `LargeObject.java:166`: No test calls `close()` twice or makes `close()` fail, although the change rewrites when `close()` does nothing.
- **F10 nit** `LargeObject.java:321`: `read(byte[], int, int)`, `seek(int)`, `size()` and `size64()` call `checkClosed()` although the method they call first already does.
- **F11 nit, medium confidence** `LargeObject.java:129`: Removing the finalizer comment drops the only note on why the driver does not close large objects automatically.

## Older than this change

- **F9 minor, pre-existing** `LargeObject.java:462`: A stream obtained before `close()` still accepts `write()` silently afterwards, while `lo.write()` now throws. Follow-up issue: not filed.
- **F12 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/PgPreparedStatement.java:1366`: `setClob()` leaves the descriptor open when reading the `Clob` fails (found by reading, not run). Follow-up issue: not filed.

This was reviewed as a local range, so there is no tracker to file these two in.

## Needed to complete the review

- **What does issue 3904 report?** Its text was not available. The answer decides whether `close()` must be thread-safe (F2) and whether this change fixes the reported problem.
- **Do the database tests pass?** There is no PostgreSQL server, so none ran, including the new `closedLargeObjectThrowsException`. None of the changed lines executed in the coverage run, and the server's response to a second `lo_close` was not observed.

## Notes on the run

- One reviewer had a setup command containing `rm -rf` on its own scratch folders denied. It ran a narrower version without the delete.
- Another accidentally created an empty `/tmp/nonexistent` and removed it.
- I removed the review's clone and worktrees. Your checkout is unchanged, and nothing was published.

Files are in `/var/tmp/eval-247/tmp/tmp.jUrFChOpf1/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/`:
- `/var/tmp/eval-247/tmp/tmp.jUrFChOpf1/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/ledger.md` (every finding with evidence and acceptance criteria)
- `/var/tmp/eval-247/tmp/tmp.jUrFChOpf1/cache/adversarial-code-review/local-repo-ec7ce5e9/round-1-ec7ce5e9/review.json`
