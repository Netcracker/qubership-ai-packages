**Two changes requested, both from reading the diff; I have not run the suite.**

**1. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason fails without showing the exception**

`assertThrows` accepts any `StorageException`, and the next assertion compares only `e.reason()`. If `put` fails for another reason, the report says `expected: <QUOTA_EXCEEDED> but was: <UNAVAILABLE>`. It doesn't show the exception's message or the `IOException` behind it, so someone reading a red CI build can't tell what failed.

Please put the exception and its cause in the assertion message:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```

The type check, the reason check and the check that nothing was stored can all stay as they are.

**2. `everyBadEntryOfAManifestIsReportedInOrder`: no entry is bad in both ways**

The README promises one `Problem` per bad entry, but each bad entry in this test breaks only one rule. If the `else if` in `checkManifest` became a plain `if`, an entry with an empty path and a size over the quota would be reported twice, and this test would still pass.

Please add a test for that entry:

```java
@Test
void anEntryWithNoPathAndTooLargeASizeIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(0), problems.stream().map(Problem::entry).toList(), problems::toString);
}
```

It leaves the kind unasserted because the README doesn't say which one wins. The code currently reports `EMPTY_PATH`. If that precedence is intended, please add it to the README and assert the kind here too, using `Found`.
