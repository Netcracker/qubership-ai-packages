# Review: BlobInputStream: seek in `skip()` and reset relative to the LargeObject position

Result: REQUEST_CHANGES (4 major, 17 minor, 7 nit)
Revision: `40b6b0718410c09ef6316d9c66dfa490d9126d8e...070636d8653a912265d9d403d959eb659cfecc45`

Not checked:
- **Large object tests:** none were run, including the new ones, because there was no PostgreSQL server. The findings about stream behavior come from running the real classes over an in-memory stand-in for the large object functions. Server errors, transaction aborts, and the `lo_tell` fallback before 9.3 were judged by reading.
- **Test strength:** checked with a few hand edits only. Automated mutation testing needs tests that can run here, and the tests that reach this code need a server.

## Main problems

1. `skip()` treats the end of the object as no boundary (major): it bounds its target only by the stream's limit, on the reading that `InputStream.skip` permits counting bytes past the end. The Javadoc and the commit message repeat that reading. Findings F1, F4, F5.

## Findings

`BlobInputStream.java` and `LargeObject.java` are in `pgjdbc/src/main/java/org/postgresql/largeobject/`, `Fastpath.java` is in `pgjdbc/src/main/java/org/postgresql/fastpath/`, and `BlobTest.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `BlobInputStream.java:380`: `skip()` ignores the end of the object. It counts bytes that do not exist, and `skip(Long.MAX_VALUE)` fails and aborts the transaction.
- **F2 major** `BlobInputStream.java:429`: A very large limit overflows when the stream starts past offset 0, so the stream is empty, for example with `Blob.getBinaryStream(2, Long.MAX_VALUE)`.
- **F3 major, medium confidence** `BlobInputStream.java:319`: A failed seek in `reset()` or `skip()` drops the read-ahead buffer, so the next read silently returns bytes from the wrong position.
- **F4 major** commit message of 070636d8: It says the `InputStream.skip` contract permits counting bytes past the end, which it does not, and does not mention the callers this breaks.
- **F5 minor** `BlobInputStream.java:357`: The `skip` Javadoc says the count reflects the requested distance, as `InputStream.skip` permits. That contract does not permit it, and a stream with a limit returns less.
- **F6 minor** `BlobInputStream.java:361`: The Javadoc of `skip` does not say what a zero or negative `n` does.
- **F7 minor** `BlobInputStream.java:308`: The `reset()` Javadoc still says that an unmarked stream moves "to the beginning", but it now returns to where the stream started in the LargeObject.
- **F8 minor** `BlobTest.java:652`: "byte i of every 1024-byte block equals the block index" describes a different fill from the one `createMediumLargeObject` writes.
- **F9 minor** `BlobInputStream.java:401`: The skip error gives the distance without a unit and marks the position with an invented `@`, where the read error says `position: {1}`.
- **F10 minor** `BlobInputStream.java:426`: The error for a failed position lookup does not name the large object, unlike the read, skip, reset, and close errors.
- **F11 minor** `BlobInputStream.java:294`: `mark()` on a closed stream now logs a SEVERE record with a stack trace, where it used to do nothing.
- **F12 minor** `BlobInputStream.java:418`: Every stream now makes an extra round trip for `lo_tell64` before its first read, even if it is only read.
- **F13 minor** `BlobInputStream.java:392`: `skip()` repeats the choice between the 32-bit and the 64-bit seek that `reset()` already has.
- **F14 minor** `CHANGELOG.md` has no entry for the `reset()` fix or for the new `skip()`.
- **F15 minor** `BlobTest.java:350`: The tests of a skip inside the read buffer pass when the skip lands on the wrong byte.
- **F16 minor** `BlobInputStream.java:296`: No test makes the lookup of the initial position fail, the case the lazy initialization and the catch in `mark()` exist for.
- **F17 minor** `BlobInputStream.java:380`: No test covers the overflow guard in `skip()`, such as `skip(Long.MAX_VALUE)` on a limited stream.
- **F18 minor** `BlobTest.java:409`: No test skips successfully to a position above `Integer.MAX_VALUE`.
- **F19 minor** `BlobTest.java:345`: No test calls `reset()` after a `skip()`.
- **F20 minor** `BlobTest.java:382`: No test checks that `skip()` transfers no data, which is the purpose of the change.
- **F21 minor** `BlobTest.java:659`: Five of the new tests leave a 96 KiB large object in the test database on every run.
- **F22 nit** `BlobTest.java:331`: `markResetWithInitialOffset` checks two independent cases, so a failure of the first hides the second.
- **F23 nit** `BlobTest.java:360`: The names `skip`, `skipBackwards`, `skipToEnd`, `skipPastEnd`, and `skipPastMax` do not say what the stream should do.
- **F24 nit** `BlobInputStream.java:423`: The comment on the `lo_tell` fallback repeats the Javadoc of `supports64BitOffsets`.
- **F25 nit** `Fastpath.java:61`: The Javadoc of `Fastpath.getServerVersionNum` omits that the result is 0 when the version cannot be parsed.
- **F26 nit** `Fastpath.java:58`: The server version is reported by the server at startup, not "negotiated".
- **F27 nit** `LargeObject.java:356`: `supports64BitOffsets` compares with the literal 90300 instead of `ServerVersion.v9_3`.
- **F28 nit** `BlobInputStream.java:416`: The lock assertion in `getLo()` also passes when another thread holds the lock.

## Needed to complete the review

- **Behavior of a real server after a rejected seek:** whether the transaction aborts, and whether the descriptor and its position survive `ROLLBACK TO SAVEPOINT`. This can change the reach of F1 and F3.
- **The text of issues #3144 and #3149:** it can show whether the change does everything they ask.

The evidence, proposed solutions, and acceptance checks are in the ledger. The checkout is unchanged, and the temporary worktrees are removed.

Files, in `/var/tmp/eval-247/tmp/tmp.wOrwwPJ76v/cache/adversarial-code-review/local-repo-070636d8/round-1-070636d8/`:
- `review.json`
- `ledger.md`
