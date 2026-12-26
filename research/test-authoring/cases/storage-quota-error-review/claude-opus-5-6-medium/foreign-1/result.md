**1. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the error (please fix)**

`assertThrows` accepts any `StorageException`, and the next assertion compares only `e.reason()`. If the quota check breaks and the upload fails for another reason, the report says only `expected: <QUOTA_EXCEEDED> but was: <UNAVAILABLE>`. The exception's message and its cause, which say which operation failed and why, are lost. This is visible from the diff.

Please put the exception and its cause in the assertion message:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```

Please keep comparing `reason()`, not the message text, and keep the check that the file isn't in the bucket.

**2. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways (non-blocking)**

The README promises one `Problem` per bad entry, but each bad entry in this test has only one fault. If the `else if` in `checkManifest` became a plain `if`, an entry with an empty path and a size over the quota would be reported twice, and this test would still pass. I found this by reading the code, not by running a mutation tool.

Please add a test for that entry:

```java
@Test
void anEntryWithNoPathAndTooLargeASizeIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(0), problems.stream().map(Problem::entry).toList(), () -> "problems: " + problems);
}
```

It doesn't assert the kind, because the README doesn't say which one wins. If `EMPTY_PATH` is meant to take precedence, please say so in the README and assert it here.
