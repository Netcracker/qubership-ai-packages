# Review: BlobInputStream seeks in `skip()`, resets relative to the `LargeObject` position, and exposes the server version

Result: REQUEST_CHANGES (5 major, 12 minor, 4 nit)
Revision: `40b6b0718410c09ef6316d9c66dfa490d9126d8e...070636d8653a912265d9d403d959eb659cfecc45`
Not checked: No PostgreSQL server was available, so no `BlobTest` method ran. The server's rejection of an oversized seek, the aborted transaction that follows, whether a large object's position survives `ROLLBACK TO SAVEPOINT`, and behavior on a real server older than 9.3 are unconfirmed. The runs behind the findings used stand-ins for the server.
Not checked: The text of issues #3144 and #3149 could not be read, so whether the change does all they ask is unknown.

## Main problems

1. `skip()` does not bound its target on every side (major). The target is `position + n`, cut only at a stream limit that is itself unchecked. Nothing also bounds it by the current position and the object's end. Findings F1, F2, F3, F21.

## Findings

- **F1 major** `BlobInputStream.java:430`: a large stream limit on an already-positioned `LargeObject` overflows, so the stream reads as empty, and `skip()` rewinds the object and returns a huge count.
- **F2 major** `BlobInputStream.java:380`: `skip(Long.MAX_VALUE)` used to run to the end of the stream; it now throws `IOException` and aborts the transaction.
- **F3 major** `BlobInputStream.java:380`: `skip()` past the end counts bytes that do not exist, so `skipNBytes()` no longer throws `EOFException` on a short object.
- **F4 major** `BlobInputStream.java:391`: a failed seek in `skip()` or `reset()` drops the read buffer, so later reads silently jump over the buffered bytes.
- **F5 major** `BlobInputStream.java:429`: no test combines a stream limit with an already-seeked `LargeObject`, so the new relative limit is unverified.
- **F6 minor** `CHANGELOG.md`: no entry for the mark/reset fix, the new `skip()` behavior, or the public `Fastpath#getServerVersionNum`.
- **F7 minor** `BlobInputStream.java:298`: `mark()` on a closed stream now logs a `SEVERE` record with a stack trace, although its Javadoc says it has no effect.
- **F8 minor** `BlobInputStream.java:418`: every stream now makes an extra `lo_tell` round trip before its first read, even if mark, reset and skip are never used.
- **F9 minor** `BlobInputStream.java:425`: the error for a failed initial position read names no large object and is not translated.
- **F10 minor** `BlobInputStream.java:401`: the new skip error writes the position as `(currently @16)`, a notation users do not know.
- **F11 minor** `BlobInputStream.java:359`: the `skip()` Javadoc does not say that a stream with a limit stops there and returns less than `n`.
- **F12 minor** `BlobTest.java:652`: the `createMediumLargeObject` Javadoc says byte `i` of every block equals the block index, but every byte of block `i` equals `i`.
- **F13 minor** `BlobInputStream.java:381`: the overflow guard in `skip()` has no test.
- **F14 minor** `BlobInputStream.java:423`: no test covers a failure to read the initial position.
- **F15 minor** `BlobInputStream.java:394`: no test performs a successful skip beyond 2 GiB.
- **F16 minor** `BlobTest.java:659`: most uses of `createMediumLargeObject()` leave an orphaned 96 KiB large object in the test database.
- **F21 minor** `BlobInputStream.java:383`: with a negative limit other than -1, `skip()` moves backwards and returns a negative count, or throws.
- **F17 nit** `LargeObject.java:356`: compares with a literal `90300` instead of `ServerVersion.v9_3`.
- **F18 nit** `BlobInputStream.java:388`: skipping exactly the bytes left in the buffer makes a needless seek.
- **F19 nit** `BlobInputStream.java:393`: `skip()` and `reset()` repeat the same seek-or-`seek64` dispatch.
- **F20 nit** `BlobTest.java:425`: the SQLState check in `skipPastMax` drops the exception message from the failure report.

Outside the findings: while looking for related code, one reviewer noticed that `PGStream.skip`, which this change does not touch, might loop forever if the stream it wraps keeps returning 0 at end of stream. This comes from reading the code only and was not verified.

Nothing was published, and the checkout is unchanged. The temporary worktrees are removed.

Files (the ledger has the evidence, proposed fixes and retest conditions):
- `/var/tmp/eval-247/tmp/tmp.6PPbJo6g1W/cache/adversarial-code-review/local-repo-070636d8/round-1-070636d8/ledger.md`
- `/var/tmp/eval-247/tmp/tmp.6PPbJo6g1W/cache/adversarial-code-review/local-repo-070636d8/round-1-070636d8/review.json`
