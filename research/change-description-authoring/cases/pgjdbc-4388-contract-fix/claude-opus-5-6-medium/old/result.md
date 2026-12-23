When releasing the large object descriptor failed, `BlobInputStream.close()` threw before it cleared `this.lo`, so the stream stayed open:

```java
lo.close();       // throws
this.lo = null;   // never reached
```

A `read()` after the failed `close()` still returned data. A second `close()`, which `Closeable` requires to be a no-op, retried the release and threw again. A `try`-with-resources that closed the stream after its own failure got that second exception on the way out.

Now the stream is closed even when the release fails: `read()` throws an `IOException`, and a second `close()` does nothing. The first `close()` still reports the failure as `IOException: Can not close large object <oid>`, with the `SQLException` as its cause. A closed stream also no longer holds its buffer of up to 512 KiB until it is garbage-collected.

`closeReportsAFailedRelease` passes without the fix too: it pins the exception wrapping, which was already correct.

**Scope.** This change covers only the read side. [PR #4364](https://github.com/pgjdbc/pgjdbc/pull/4364), still open, fixes the same defect in `BlobOutputStream`.
