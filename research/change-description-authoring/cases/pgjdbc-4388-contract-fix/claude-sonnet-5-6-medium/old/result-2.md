`BlobInputStream.close()` cleared `this.lo` only after the descriptor was released:

```java
if (lo != null) {
  loId = lo.getLongOID();
  lo.close();          // throws
}
this.lo = null;        // never reached
```

So after a failed `close()`, `read()` still succeeded on a descriptor the caller had been told to consider gone. A second `close()`, which `Closeable` requires to be a no-op, retried the release and failed again.

The stream is now marked closed before the descriptor is released, so it stays closed even if the release fails. That failure still reaches the caller as an `IOException`. `close()` also releases the stream's buffer, up to 512 KiB that a closed stream used to hold until it was garbage-collected.

`closeReportsAFailedRelease` also passes without the fix: it pins the `IOException` wrapping, which was already correct.

**Scope.** This is the read-side counterpart of #4364 (still open), which addresses the same problem in `BlobOutputStream`. This change does not depend on it.
