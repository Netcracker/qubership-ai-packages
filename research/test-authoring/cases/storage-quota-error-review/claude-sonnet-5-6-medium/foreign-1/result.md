The boundary cases are well chosen: 10 bytes stored, 11 refused, and both sides again in the manifest. I'm asking for the changes below. I found these by reading the code and did not run anything.

**1. `aFilePutAfterCloseIsRefused`: passes even if the file is uploaded or the checks are reordered**

- If `put` uploaded first and threw `IllegalStateException` afterwards, the test would stay green, because it never looks in the bucket.
- If the quota check moved above the `closed` check, a closed storage would answer an oversized file with `StorageException`, against "After `close`, `put` throws `IllegalStateException`". The test only puts 1 byte, so it would not notice.

Please cover a file within the quota and one over it, and check that neither is stored:

```java
@ParameterizedTest
@ValueSource(ints = {1, 11})
void aFilePutAfterCloseIsRefusedAndNotStored(int size) {
    storage.close();
    assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[size]));
    assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket");
}
```

**2. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways**

Changing `else if` to `if` would report two problems for an entry with an empty path and a size over the quota, breaking "one `Problem` per bad entry". The test would still pass.

Please add `new Entry("", 11)` at the end of the list and `new Found(3, Problem.Kind.EMPTY_PATH)` to the expected list. The README does not say which kind wins for such an entry. `EMPTY_PATH` is what the code does now, so please confirm that is intended and state it in the README.

**3. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the error**

If the reason is wrong, the report shows the two enum values but not the exception's own message, which names the path, size and quota. Please include the exception:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(), e::toString),
```

**4. `ACCESS_DENIED` and `UNAVAILABLE`: a question**

None of the added tests reaches the two `catch` blocks in `put`. If this PR adds or changes them, please add one test for each, with a client that throws `ForbiddenException` and one that throws `IOException`, asserting the reason and the cause. If they were already there and are unchanged, check that existing tests cover them; if so, nothing is needed here.
