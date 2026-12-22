When `LargeObject.close()` throws, `BlobInputStream.close()` never clears `this.lo`:

```java
if (lo != null) {
  loId = lo.getLongOID();
  lo.close();          // throws
}
this.lo = null;        // never reached
```

The stream stays open: `read()` still returns bytes. A second `close()`, which `Closeable` requires to be a no-op, tries to release the descriptor again and throws again. A `try`-with-resources block whose body has already had a failed `close()` gets that second exception on exit.

`close()` now marks the stream closed before it releases the descriptor. If the release fails, the first `close()` still throws the `IOException` `Can not close large object {0}` with the `SQLException` as its cause. After that, `read()` throws an `IOException` and a second `close()` does nothing, so the release is attempted only once. A closed stream also no longer holds its buffer of up to 512 KiB until the stream itself is collected.

`closeReportsAFailedRelease` also passes without the fix: it pins the exception wrapping, which was already correct.

**Scope.** This change covers the read side only. [PR #4364](https://github.com/pgjdbc/pgjdbc/pull/4364), still open, fixes the same defect in `BlobOutputStream`.
