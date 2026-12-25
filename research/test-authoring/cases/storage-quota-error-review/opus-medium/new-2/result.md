**1. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the exception (visible from the diff)**

Suppose the quota check breaks and `put` fails in the upload instead. The report then says only `expected: <QUOTA_EXCEEDED> but was: <UNAVAILABLE>`. `assertThrows` has caught the exception, so its message and the `IOException` behind it are never printed, and whoever reads the CI log cannot see what failed or why.

Please put the exception and its cause in the assertion message:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```

The cause has to be named because `e.toString()` leaves it out. Please don't assert on the message text, since the README defines only the reason.

**2. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways (visible from the diff; the expected kind is a question about the specification)**

The README promises one `Problem` per bad entry. That can only go wrong for an entry that has an empty path and is also over the quota, and the manifest has no such entry. If `else if` became a plain `if`, that entry would be reported twice and this test would still pass.

Please add a test beside this one:

```java
@Test
void anEntryWithNoPathAndOverTheQuotaIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(new Found(0, Problem.Kind.EMPTY_PATH)),
        problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
}
```

The README does not say which kind wins. The code picks `EMPTY_PATH`. If that is intended, please add it to the README. If the choice is meant to stay open, compare only the entry numbers: `assertEquals(List.of(0), problems.stream().map(Problem::entry).toList())`.

I have no changes to ask for in `aFileOfTheQuotaSizeIsStored` or `aFilePutAfterCloseIsRefused`.
