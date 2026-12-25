**Review of the new tests in `StorageTest`**

The quota boundary (10 stored, 11 refused and absent from the bucket) and the ordered manifest comparison are sound. I'm asking for the changes below. These findings come from reading the code and tests; I haven't run anything.

**1. `aFilePutAfterCloseIsRefused`: it passes even if the file is uploaded**

If the `closed` check moved below `client.upload`, `put` would still throw `IllegalStateException`, but only after storing the file. The test would stay green.

It also tries only a file within the quota. The README says `put` throws `IllegalStateException` after `close`, so that holds for an oversized file too. If the quota check moved above the `closed` check, an oversized file would get `QUOTA_EXCEEDED`, and no test would notice.

Please cover both sizes and check the bucket:

```java
@ParameterizedTest
@ValueSource(ints = {1, 11})
void aFilePutAfterCloseIsRefusedAndNotStored(int size) {
    storage.close();
    assertAll(
        () -> assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[size])),
        () -> assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket"));
}
```

Keep the 1-byte row: with 11 bytes alone, the quota check would hide an upload that happens before the `closed` check.

**2. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways**

The README promises one `Problem` per bad entry. If `else if` became `if`, an entry with an empty path and an oversized file would get two problems, and the test would still pass.

Please add `new Entry("", 11)` to the manifest and `new Found(3, Problem.Kind.EMPTY_PATH)` to the expected list.

The README doesn't say which kind wins for such an entry. Is `EMPTY_PATH` taking precedence intended? If so, please say it in the README. If it's incidental, add an assertion message saying that the test pins the current choice and the README doesn't require it.

**3. `ACCESS_DENIED` and `UNAVAILABLE`: no new test reaches them**

If this PR introduces or changes the translation of `ForbiddenException` and `IOException`, please add one test for each, using a fake client whose `upload` throws. Each should assert:
- the `reason()`;
- that the original exception is the cause (`assertSame`);
- that nothing was stored, if the fake can tell.

As it stands, swapping the two reasons or dropping the cause would leave these new tests green. If the translation predates this PR and existing tests already cover it, nothing is needed here.
