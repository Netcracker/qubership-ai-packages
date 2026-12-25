**Review of the new tests in `StorageTest`**

The quota boundary (10 stored, 11 refused and not stored) is well covered, and the manifest test checks order and ignores the unspecified `text`. I'd ask for the changes below. These come from reading the code and tests; I haven't run anything.

**1. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways** (please fix)

Changing `else if` to `if` in `checkManifest` leaves this test green. An entry with an empty path and a size of 11 would then produce two `Problem`s, although the README promises one per bad entry. Please add such an entry to the same manifest:

```java
List<Problem> problems = storage.checkManifest(List.of(
    new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11), new Entry("", 11)));
assertEquals(
    List.of(new Found(0, Problem.Kind.EMPTY_PATH), new Found(2, Problem.Kind.TOO_LARGE),
        new Found(3, Problem.Kind.EMPTY_PATH)),
    problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
```

The README doesn't say which kind wins here. `EMPTY_PATH` is what the code does today; if that's intended, please say so in the README too.

**2. `aFilePutAfterCloseIsRefused`: it doesn't check that nothing was stored** (please fix)

If the `closed` check moved below `client.upload`, `put` would still throw `IllegalStateException`, and this test would pass with the file in the bucket. Please check the bucket as the over-quota test does, and rename the test to `aFilePutAfterCloseIsRefusedAndNotStored`:

```java
storage.close();
assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[1]));
assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket");
```

**3. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the error** (minor)

If the reason is wrong, the report shows the two enum values but not the exception's message or cause. Please add them:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```

**4. No test puts an empty file** (minor)

"Up to `quota` bytes" includes 0, the lower boundary. Please add a test that puts `new byte[0]` and reads it back.

**Question: are the `ACCESS_DENIED` and `UNAVAILABLE` mappings new in this PR?**

None of the added tests reaches either `catch` block. If this PR adds or changes them and no existing test covers them, please add one test for each, asserting the `reason()` and that the cause is the client's exception.
