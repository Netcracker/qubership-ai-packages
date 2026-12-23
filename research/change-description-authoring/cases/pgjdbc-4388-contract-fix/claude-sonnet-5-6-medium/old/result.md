````markdown
`BlobInputStream.close()` cleared `this.lo` only after the descriptor was released, so a `LargeObject.close()` that threw left the stream holding the object:

```java
if (lo != null) {
  loId = lo.getLongOID();
  lo.close();          // throws
}
this.lo = null;        // never reached
```

After that failed `close()`, `read()` still succeeded, and a second `close()`, which `Closeable` requires to be a no-op, retried the release and threw again.

The stream is now marked closed before the descriptor is released, so a later `read()` reports a closed stream and a second `close()` does nothing. The first `close()` still throws an `IOException` that wraps the release failure. The buffer is dropped at the same point, so a closed stream no longer holds up to 512 KiB until it is collected.

`closeReportsAFailedRelease` passes without the fix too: it pins the `IOException` wrapping, which was already right.

**Scope.** `BlobOutputStream` has the same problem, and [#4364](https://github.com/pgjdbc/pgjdbc/pull/4364), still open, fixes it there.
````
