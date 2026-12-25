The tests look good overall. The quota is tested on both sides of the boundary, the refusal test also checks that nothing was stored, and errors are compared by type and reason rather than by message text. I have one change to request and one question. Both come from reading the diff; I have not run the suite.

**1. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways (please add a test)**

The README promises one `Problem` per bad entry. Each bad entry in this test breaks only one rule: entry 0 has an empty path and a size within the quota, and entry 2 has a path and is too large. If someone changes the `else if` in `checkManifest` to a plain `if`, an entry with no path and 11 bytes is reported twice, and this test still passes.

Please add a test beside it:

```java
@Test
void anEntryWithNoPathThatIsAlsoTooLargeIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(0), problems.stream().map(Problem::entry).toList());
}
```

It compares only the entry index because the README does not say which kind wins. The code reports `EMPTY_PATH`. If callers may rely on that, say so in the README and assert the kind here too, with `Found` as in the existing test.

**2. `put` when the upload fails: is the exception translation new in this pull request? (question)**

None of the added tests reaches the two `catch` blocks in `put`. If `ForbiddenException` → `ACCESS_DENIED` and `IOException` → `UNAVAILABLE` were there before and existing tests cover them, there is nothing to do.

If this pull request adds or changes them, please add one test for each, with a client whose `upload` throws that exception, and assert `e.reason()`. Otherwise, swapping the two reasons would go unnoticed.
