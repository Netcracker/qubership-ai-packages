# Review: BlobInputStream: reset relative to the LargeObject position, and skip by seeking

Result: REQUEST_CHANGES (7 major, 12 minor, 3 nit)
Revision: 40b6b0718410c09ef6316d9c66dfa490d9126d8e...070636d8653a912265d9d403d959eb659cfecc45

All 22 findings come from this change. A separate verification pass reproduced the runtime defects F1–F3 on PostgreSQL 18.7 and 9.1.24.

## Main problems

1. **`skip()` past the end of the large object** (major): `skip()` stops only at the stream's limit, never at the end of the object. The Javadoc and commit message justify this with a contract that does not permit it. Findings F3, F4.
2. **Seek and buffer bookkeeping in `skip()` and `reset()`** (major): each method does its own seek and drops the buffer before it knows the seek succeeded. The stream and server positions can then differ. Findings F1, F14.

## Findings

Paths: `BlobInputStream.java` is in `pgjdbc/src/main/java/org/postgresql/largeobject/`, and `BlobTest.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `BlobInputStream.java:391`: A failed seek in `skip()` or `reset()` drops the buffer but keeps the old position, so the next read silently returns bytes from the wrong offset. For `reset()` this is a regression.
- **F2 major** `BlobInputStream.java:430`: A very large limit overflows in `limit + absolutePosition` when the object is not at position 0. For example, `getBinaryStream(2049, Long.MAX_VALUE)` returns an empty stream.
- **F3 major** `BlobInputStream.java:380`: `skip` no longer stops at the end of the object.
  - It reports bytes that do not exist, so `skipNBytes` past the end no longer throws `EOFException`.
  - `skip(Long.MAX_VALUE)` throws, and on 18.7 it also aborts the transaction.
- **F4 major** `BlobInputStream.java:357`: The `skip` Javadoc and the commit message say the `InputStream.skip` contract permits counting bytes past the end, but it does not.
- **F5 major** `BlobInputStream.java:388`: No test fails if `skip()` reads and discards the bytes, or seeks when the target is already in the buffer.
- **F6 major** `BlobInputStream.java:394`: No test positions or skips a stream successfully beyond 2 GiB, so the `lo_tell64` and `lo_lseek64` paths are unverified.
- **F7 major** `BlobInputStream.java:422`: No test makes the first use of the stream fail on the server, so neither the checked `IOException` nor the non-throwing `mark()` is verified.
- **F8 minor** `BlobInputStream.java:361`: The `skip` Javadoc does not say that a skip stops at the stream's limit, or that a zero or negative `n` returns 0.
- **F9 minor** `BlobInputStream.java:308`: The `reset` Javadoc still says an unmarked stream moves "to the beginning", but it now returns to where the stream started.
- **F10 minor** `BlobInputStream.java:296`: `mark()` logs a SEVERE record with a stack trace for a closed stream, and for errors the caller gets anyway.
- **F11 minor** `BlobInputStream.java:418`: Every stream now costs an extra `lo_tell` round trip, even if it is only read from start to end.
- **F12 minor** `BlobInputStream.java:426`: "Failed to initialize BlobInputStream position" does not name the large object that failed.
- **F13 minor** `BlobInputStream.java:400`: The `skip` error message writes the position as `(currently @0)`, a notation no other driver message uses.
- **F14 minor** `BlobInputStream.java:392`: `skip()` repeats the choice between `seek` and `seek64`, and the buffer handling around it, that `reset()` already has.
- **F15 minor** `BlobInputStream.java:380`: No test covers the overflow guard in `skip()`, such as `skip(Long.MAX_VALUE)` on a limited stream.
- **F16 minor** `BlobTest.java:659`: `createMediumLargeObject()` leaves a 96 KiB large object in the test database for each test that commits.
- **F17 minor** `BlobTest.java:345`: `skip()` and `skipWithLimit()` each chain two scenarios under a name that states no outcome.
- **F18 minor** `BlobTest.java:652`: The `createMediumLargeObject` comment says tests can assert the exact byte they land on, but the data identifies only the 1024-byte block.
- **F19 minor, medium confidence** `CHANGELOG.md`: There is no entry for the `reset()` fix and the new `skip()` behavior.
- **F20 nit** `BlobInputStream.java:388`: A skip that ends exactly at the end of the buffer sends a seek the server does not need.
- **F21 nit** `BlobInputStream.java:416`: The lock assertion in `getLo()` passes when another thread holds the lock.
- **F22 nit** `BlobInputStream.java:33`: The comment on `absolutePosition` does not say that it differs from the server position of the `LargeObject`.

## Needed to complete the review

- **Issue text:** #3144 and #3149 were not available, so I judged the change against its commit messages. If #3144 records a decision that skipping past the end is wanted, F3 and F4 need to be weighed against it.

## How it was checked

- **Full test suite:** I ran the `:postgresql` tests on PostgreSQL 18.7, and 2 of 9,694 failed. `ConnectionValidTest` needs port 9009, which is in use on this machine. `LogicalReplicationTest` timed out once and passed on a rerun. I did not run either at the base.
- **Coverage:** the suite runs 37 of the 43 changed lines that coverage tracks. The large-object tests catch 20 of 37 deliberately introduced faults.
- **Trial fix:** with F1, F2, F3 and F20 fixed together, a randomized read/skip/mark/reset check found no mismatches. In `BlobTest`, only `skipPastEnd` and `skipPastMax` then fail, because they assert the behavior F3 asks to change.

**Side effect on your machine:** the verification step ran `./gradlew --stop`, which stops your user's Gradle daemons of that version. If another build died unexpectedly around then, rerun it.

The checkout is unchanged, and this review's worktrees and containers are removed. Nothing was published.

Files are in `/var/tmp/eval-247/tmp/tmp.ub5LWuxiwc/cache/adversarial-code-review/local-repo-070636d8/round-1-070636d8/`:
- `review.json`
- `ledger.md` (evidence, reproducers and proposed fixes)
