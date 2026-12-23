````markdown
`VisibleBufferedInputStream` reads throw `SocketTimeoutException` only for a timeout requested through `PGStream.setNetworkTimeout` (`socketTimeout`, `Connection.setNetworkTimeout`), and wait out any other. `skip` does not follow that rule: with an empty buffer it calls the wrapped stream's `skip`, which on a JDK socket stream reads and lets the timeout through.

Replication connections hit this: [`V3ReplicationProtocol.configureSocketTimeout`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/core/v3/replication/V3ReplicationProtocol.java#L121-L142) sets the socket timeout to the status interval (10 seconds by default) and leaves it there. With `socketTimeout=0`, the default, discarding the rest of a message throws `java.net.SocketTimeoutException: Read timed out` if no byte of it arrives within that interval. A `socketFactory` stream whose `skip` skips nothing while data is still coming is a second problem, which #4358 worked around with a loop in `PGStream.skip`.

`VisibleBufferedInputStream.skip` now consumes the buffer and refills it through `read()`, so it handles timeouts as reads do, and it never calls the wrapped `skip` or grows the buffer. It returns less than `n` only at end of stream, so `PGStream.skip` replaces the loop with one call and throws `EOFException` on a short count. A count of zero or less now returns 0. Before, a negative count was returned as the number discarded and could move the read position back: `skip(-2)` after reading one byte made the next read throw `ArrayIndexOutOfBoundsException`.

Catching the timeout around the wrapped `skip` would not work, because `InputStream.skip` does not report how many bytes it discarded before throwing. A discard through the buffer that throws part-way is not restartable either. It is faster, though: 256 MiB over loopback took 75 ms, against 149 ms with the old `skip`, since from Java 13 the JDK socket stream skips by reading 2048 bytes at a time and the buffer holds 8192.

The unreleased #4358 changelog entry is rewritten: it described the loop and said the driver used to mistake a stream that skips nothing for an ended one, but the earlier code looped forever on it. The entry now names the two hangs #4358 fixed and the `EOFException`.

`PGStreamSkipTest` drops the streams that skip fully or one byte per call, since the wrapped `skip` is no longer called. It also drops `skipDoesNotFallBackToReadingByteByByte`, so no test now limits how many reads a long discard makes.

**Scope.** Neither #4359 nor #4360 is a dependency. All three add a `CHANGELOG.md` bullet directly above the #4358 entry. #4359 also adds the same `n <= 0` guard and creates `VisibleBufferedInputStreamSkipTest.java`, so whichever merges second has to combine the two test classes; this branch already has its `-2` case. #4360 does not change `skip`.
````
