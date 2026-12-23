`BlobInputStream.close()` clears `this.lo` only after the descriptor is released, so a `LargeObject.close()` that throws leaves the stream holding the object:

```java
if (lo != null) {
  loId = lo.getLongOID();
  lo.close();          // throws
}
this.lo = null;        // never reached
```

A later `read()` then succeeds, and a second `close()`, such as the one from `try`-with-resources, retries the release and throws again, although `Closeable` requires it to be a no-op.

The stream is now marked closed, and its buffer released, before the descriptor is. The first failure still reaches the caller as an `IOException`, but a later `read()` fails because the stream is closed, and a second `close()` does nothing. Releasing the buffer also frees up to 512 KiB that a closed stream otherwise holds until it is collected.

`closeReportsAFailedRelease` passes without the fix too: it pins the existing `IOException` wrapping.

**Scope.** This covers the read side only. [PR #4364](https://github.com/pgjdbc/pgjdbc/pull/4364), still open, addresses the same problem in `BlobOutputStream`.
