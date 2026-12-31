# Review: BlobInputStream seek-based skip, reset relative to the LargeObject position, server version for 64-bit LO API

Result: REQUEST_CHANGES (3 major, 12 minor, 7 nit)
Revision: `40b6b0718410c09ef6316d9c66dfa490d9126d8e...070636d8653a912265d9d403d959eb659cfecc45`

The three `major` findings were each reproduced against a live PostgreSQL server:

- **F1:** a huge stream limit overflows, and the stream looks empty.
- **F2:** `skip(Long.MAX_VALUE)` now throws.
- **F3:** after a failed seek, later reads silently return the wrong bytes.

The full `pgjdbc` suite passed at the head on PostgreSQL 18 (19167 tests, 0 failures, 59 skipped), so no existing test catches them.

## Main problems

1. `mark()` performs a fallible position initialization (minor): it treats every failure, including a closed stream, as a logged error that a later call will report. Findings F7, F17.

## Findings

- **F1 major** `BlobInputStream.java:430`: A very large explicit limit such as `Long.MAX_VALUE` overflows when the `LargeObject` is not at position 0, so the stream reports end of data at once.
- **F2 major** `BlobInputStream.java:380-398`: `skip(n)` to a target the server cannot seek to, such as `skip(Long.MAX_VALUE)`, now throws and can abort the transaction instead of skipping to the end.
- **F3 major** `BlobInputStream.java:319-320`: A failed seek in `skip` or `reset` drops the read buffer but keeps the old position, so later reads silently return bytes from the wrong offset.
- **F4 minor** `BlobInputStream.java:357-359`: The `skip` Javadoc says the returned count reflects the requested distance, but a stream with a limit clamps it.
- **F5 minor** `BlobInputStream.java:309`: The `reset` Javadoc still says that without `mark` the stream moves to the beginning, but it now returns to the position the `LargeObject` had at first use.
- **F6 minor**: `skip` past the end now returns the requested distance instead of the bytes left, and no changelog entry says so.
- **F7 minor** `BlobInputStream.java:298-303`: `mark()` on a closed stream now logs a SEVERE record with a stack trace, although its Javadoc says it has no effect.
- **F8 minor** `BlobInputStream.java:400-403`: The new `skip` error groups the digits of the OID and offsets (`16,384`) and writes the position as `(currently @1)`.
- **F9 minor** `BlobInputStream.java:425-427`: `Failed to initialize BlobInputStream position` does not name the large object and is not translated like the neighboring errors.
- **F10 minor** `Fastpath.java:55-63`: The `getServerVersionNum` Javadoc gives only `90300` for 9.3, so a caller cannot tell how minor releases and versions 10+ are encoded.
- **F11 minor** `BlobInputStream.java:418-431`: Every `BlobInputStream` now makes an extra `lo_tell64` round trip on first use, even when it is only read.
- **F12 minor** `BlobInputStream.java:388-390`: No test fails if a skip inside the current buffer goes back to the server.
- **F13 minor** `BlobInputStream.java:380-384`: No test covers the overflow guard in `skip()`; removing `targetPosition < 0` leaves the tests green.
- **F14 minor** `BlobInputStream.java:420-427`: No test covers a failure to initialize the stream position, in `read` or in `mark()`.
- **F15 minor** `BlobInputStream.java:394-398`: No test successfully skips or positions past 2 GiB, so the `lo_lseek64` and `lo_tell64` paths are unchecked there.
- **F16 nit** `BlobInputStream.java:412-415`: No test calls `skip()` or `read()` on a closed stream.
- **F17 nit** `BlobInputStream.java:296-297`: The comment in `mark` says the next read or reset surfaces the error and the mark stays unset, which does not hold after a recovery.
- **F18 nit** `BlobTest.java:652-654`: The `createMediumLargeObject` Javadoc uses `i` for the byte index, while in the body `i` is the block index.
- **F19 nit** `Fastpath.java:58-59`: The Javadoc says the server version is "negotiated at connection startup", but the server reports it and nothing is negotiated.
- **F20 nit** `LargeObject.java:355-357`: `supports64BitOffsets()` hard-codes `90300` instead of using `ServerVersion.v9_3`.
- **F21 nit** `BlobInputStream.java:393-398`: `skip()` repeats the `seek`/`seek64` choice that `reset()` already makes.
- **F22 nit** `BlobInputStream.java:388`: A `skip(n)` that ends exactly at the end of the buffer makes an unnecessary seek round trip.

## Needed to complete the review

- The text of issues #3144 and #3149 was not available, so whether the change fixes what they report was judged from the commit messages only.

## A judgment call for you

F6 was first raised as `major` and the verification pass lowered it to `minor`, because the commit message, Javadoc and a test show the new count is deliberate. `CONTRIBUTING.md` counts behavior that used to work and no longer does as a bug, so you could reasonably rate it higher.

Nothing was published, and the checkout is unchanged. The review's clones, worktrees and containers are removed. The ledger has the evidence, suggested fixes and acceptance checks for each finding. I could not run a full schema validation of `review.json` (no `jsonschema` installed); a check of field names and the ledger script both passed.

Files are in `/var/tmp/eval-247/tmp/tmp.Hi5pXVWjyo/cache/adversarial-code-review/local-repo-070636d8/round-1-070636d8/`:
- `review.json`
- `ledger.md`
