When releasing the large object descriptor fails, `BlobInputStream.close()` throws but leaves the stream open:

```java
in.close();   // throws IOException: LargeObject.close() failed
in.read();    // still returns data
in.close();   // tries the release again and throws again
```

`close()` now marks the stream closed before it releases the descriptor. The first `close()` still throws the `IOException` that wraps the failure. After that, `read()` throws an `IOException` for a closed stream, and a second `close()` does nothing, as `Closeable` requires. The driver therefore attempts the release only once.

`close()` also drops the stream's buffer, so a closed stream that is still referenced no longer holds up to 512 KiB.

`closeReportsAFailedRelease` passes without this change: it pins the existing wrapping of the failure in an `IOException`.

**Scope.** This change covers `BlobInputStream` only. [PR #4364](https://github.com/pgjdbc/pgjdbc/pull/4364), still open, fixes the same defect in `BlobOutputStream`.
