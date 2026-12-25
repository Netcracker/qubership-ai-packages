**Review of the new `StorageTest` tests**

The quota boundary (10 stored, 11 refused and absent from the bucket) is well covered. I'm asking for two changes, both for inputs where wrong code would still pass. I found them by reading the code and the README; I ran nothing.

**1. `aFilePutAfterCloseIsRefused`: add a file over the quota**

The test only puts 1 byte. If the quota check moved above the `closed` check, all the `put` tests would still pass, but an 11-byte `put` after `close` would throw `StorageException(QUOTA_EXCEEDED)`. The README requires `IllegalStateException`. The test also doesn't check that nothing was stored. Please run both sizes and check the bucket:

```java
@ParameterizedTest
@ValueSource(ints = {1, 11})
void aFilePutAfterCloseIsRefused(int size) {
    storage.close();
    assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[size]));
    assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket");
}
```

**2. `everyBadEntryOfAManifestIsReportedInOrder`: add an entry that is bad in both ways**

- **One problem per entry:** no entry has both an empty path and a size over the quota. Changing `else if` to `if` would report such an entry twice, and the test would still pass.
- **Order:** with only one problem of each kind, code that collected all `EMPTY_PATH` problems first and then all `TOO_LARGE` ones would also pass.

Appending `new Entry("", 11)` covers both:

```java
List<Problem> problems = storage.checkManifest(List.of(
    new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11), new Entry("", 11)));
assertEquals(
    List.of(new Found(0, Problem.Kind.EMPTY_PATH), new Found(2, Problem.Kind.TOO_LARGE),
        new Found(3, Problem.Kind.EMPTY_PATH)),
    problems.stream().map(p -> new Found(p.entry(), p.kind())).toList(),
    "entry 3 has no path and is too large: one Problem per entry; the code picks EMPTY_PATH, the README ranks neither");
```

The README doesn't say which kind wins for such an entry. If `EMPTY_PATH` is intended, please say so there, and the last part of the message can then go.

**Question:** is the `ForbiddenException` / `IOException` translation in `put` new in this PR? If it is, please add one test for each, asserting `ACCESS_DENIED` and `UNAVAILABLE` respectively. If it already existed and you haven't changed it, I'm not asking for anything here.
