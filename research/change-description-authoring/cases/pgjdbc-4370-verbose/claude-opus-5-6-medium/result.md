On a connection that has started replication, discarding the rest of a message can fail even though `socketTimeout` is 0, the default:

```text
java.net.SocketTimeoutException: Read timed out
```

[`V3ReplicationProtocol.configureSocketTimeout`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/core/v3/replication/V3ReplicationProtocol.java#L121-L142) sets the socket timeout to the status interval (10 seconds by default) and leaves it on the connection. Reads wait out a timeout that the caller did not request, but `VisibleBufferedInputStream.skip` calls the wrapped stream's `skip` once its buffer is empty, and that timeout reaches the caller. The discard also depends on how a stream from a custom `socketFactory` implements `skip`, which may skip nothing while data is still coming.

`VisibleBufferedInputStream.skip` now discards through its own buffer, so it handles timeouts as reads do and returns less than `n` only at end of stream. `PGStream.skip` therefore no longer needs the retry loop from #4358, and it throws `EOFException` on a short count. Catching the timeout around the wrapped `skip` would not work: `InputStream.skip` does not report how many bytes it discarded before the exception. For the same reason, a discard that a requested timeout interrupts part-way still cannot be resumed.

A count of zero or less now discards nothing and returns 0. The #4358 loop never passed a negative count, but the single call that replaces it can. Previously, `skip(-2)` after a one-byte read moved the read position below the start of the buffer, and the next read threw `ArrayIndexOutOfBoundsException`.

Discarding 256 MiB over a loopback socket took 75 ms, against 149 ms with the old `skip`.

`PGStreamSkipTest` loses `skipDoesNotFallBackToReadingByteByByte`, so no test now limits how many reads a long discard makes. It also drops the source streams that skip fully or one byte per call, because the wrapped `skip` is no longer called. In `VisibleBufferedInputStreamSkipTest`, the cases for buffering, end of stream, and a requested timeout also pass with the old `skip`.

**Scope.** This change depends on neither #4359 nor #4360. All three add a `CHANGELOG.md` bullet directly above the unreleased #4358 entry. This branch also rewrites that entry, which described the removed loop and wrongly said that the driver mistook a stream that skips nothing for one that has ended; the driver looped forever. #4359 adds the same guard for `n <= 0` and also creates `VisibleBufferedInputStreamSkipTest.java`, so whichever merges second has to combine the two test classes.
