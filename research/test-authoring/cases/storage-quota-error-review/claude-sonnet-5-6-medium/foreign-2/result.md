The boundary tests at 10 and 11 bytes are good, and the manifest test compares the whole list of `(entry, kind)` pairs without pinning the message text. I'd ask for three changes. All three come from reading the code and tests; I haven't run anything.

**1. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways**

The README promises one `Problem` per bad entry. No entry here has both an empty path and a size over the quota, so changing `else if` to `if` would report such an entry twice and the test would still pass.

Please add that entry, and rename the test to cover it:

```java
@Test
void everyBadEntryOfAManifestIsReportedOnceInOrder() {
    List<Problem> problems = storage.checkManifest(List.of(
        new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11), new Entry("", 11)));
    assertEquals(
        List.of(new Found(0, Problem.Kind.EMPTY_PATH), new Found(2, Problem.Kind.TOO_LARGE),
            new Found(3, Problem.Kind.EMPTY_PATH)),
        problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
}
```

The README doesn't say which kind wins when both apply. The expected `EMPTY_PATH` above follows the current code, so if that precedence is intended, please state it in the README.

**2. `aFilePutAfterCloseIsRefused`: it doesn't check that nothing was stored**

If the `closed` check moved below the upload, `put` would store the file and then throw `IllegalStateException`, and this test would still pass. Please assert the bucket's state too, as the over-quota test does:

```java
@Test
void aFilePutAfterCloseIsRefusedAndNotStored() {
    storage.close();
    assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[1]));
    assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket");
}
```

**3. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the error**

If `put` throws a `StorageException` with another reason, the report shows only the two enum values, not the exception's message or cause. Please include both:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```
