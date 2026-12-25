The quota boundary is well covered (10 bytes stored, 11 refused and absent from the bucket), and the manifest test compares the whole list of entries and kinds. I found these gaps by reading the code; I haven't run the tests or any mutations.

**1. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways**

The README promises one `Problem` per bad entry. If `else if` became `if`, `new Entry("", 11)` would get two problems, and this test would stay green because no entry in it has both faults.

Please add that entry to the same manifest, with its expected result:

```java
List<Problem> problems = storage.checkManifest(List.of(
    new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11), new Entry("", 11)));
assertEquals(
    List.of(new Found(0, Problem.Kind.EMPTY_PATH), new Found(2, Problem.Kind.TOO_LARGE),
        new Found(3, Problem.Kind.EMPTY_PATH)),
    problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
```

The README doesn't say which kind wins when both apply. The code picks `EMPTY_PATH`; if that is intended, please say so in the README.

**2. `aFilePutAfterCloseIsRefused`: a file uploaded before the refusal would go unnoticed**

The test checks only the exception. If the `closed` check moved below the upload, `put` would still throw `IllegalStateException`, but the file would already be in the bucket. Please assert both, as the over-quota test does:

```java
storage.close();
assertAll(
    () -> assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[1])),
    () -> assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket"));
```

**3. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason would hide the error**

If the reason is wrong, the report shows the two enum values but not the exception's message, which has the path, size and quota or bucket. Please put the exception in the assertion message:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(), e::toString),
```

**4. `ACCESS_DENIED` and `UNAVAILABLE`: no added test covers them**

If this PR introduces these two `catch` blocks, they need tests: swapping the reasons or dropping the cause would pass all four added tests. If they are older and existing tests already cover them, please ignore this point.

If they are new, please let `InMemoryBucket` (or a sibling fake) fail an upload with a given exception. Then add one test each for `ForbiddenException` → `ACCESS_DENIED` and `IOException` → `UNAVAILABLE`, each checking the reason and the cause. For example, with a `failUploadsWith` method on the fake:

```java
@Test
void anUploadThatFailsWithAnIOExceptionIsReportedAsUnavailable() {
    IOException failure = new IOException("connection reset");
    bucket.failUploadsWith(failure);
    StorageException e = assertThrows(StorageException.class, () -> storage.put("q3.pdf", new byte[1]));
    assertAll(
        () -> assertEquals(StorageException.Reason.UNAVAILABLE, e.reason(), e::toString),
        () -> assertSame(failure, e.getCause()));
}
```
