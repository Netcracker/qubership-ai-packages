````markdown
When `LargeObject.close()` throws, `BlobInputStream.close()` leaves the stream holding the large object:

```java
if (lo != null) {
  loId = lo.getLongOID();
  lo.close();          // throws
}
this.lo = null;        // never reached
```

A later `read()` still serves bytes from an object the caller has been told to consider gone. A second `close()`, which `Closeable` requires to be a no-op, retries the release and fails again.

`close()` now marks the stream closed and releases its buffer before it releases the descriptor. The first failure still reaches the caller as an `IOException`, but a later `read()` fails as on any closed stream, and a second `close()` does nothing. A closed stream also no longer holds a buffer of up to 512 KiB until it is garbage-collected.

`closeReportsAFailedRelease` passes without the fix too: it guards the existing `IOException` wrapping.

**Scope.** This is the read-side counterpart of #4364, which is open and fixes the same problem in `BlobOutputStream`.
````
