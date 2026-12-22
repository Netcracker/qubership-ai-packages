When releasing the large object descriptor failed, `BlobInputStream.close()` threw but left the stream open:

```java
in.close();  // throws IOException: the descriptor release failed
in.read();   // still returned data from the large object
in.close();  // retried the release and threw again
```

`Closeable` requires the second `close()` to be a no-op. A `try`-with-resources block that closed the stream again after a failed `close()` got the second exception on the way out.

The stream now stays closed even when the release fails: `read()` throws an `IOException`, and a second `close()` does nothing. The first `close()` still reports the failure as `IOException: Can not close large object <oid>`, with the `SQLException` as its cause. `closeReportsAFailedRelease` pins that wrapping and passes without the fix too. A closed stream also no longer holds its buffer of up to 512 KiB until the stream is garbage-collected.

**Scope.** `BlobOutputStream` has the same defect. [PR #4364](https://github.com/pgjdbc/pgjdbc/pull/4364) fixes it there, and this change leaves that class alone.
