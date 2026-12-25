The boundary cases (10 and 11 bytes) are right, and `aFileOfTheQuotaSizeIsStored` and `aFilePutAfterCloseIsRefused` need no change. I ask for three changes. All come from reading the diff; I have not run the suite.

**1. `aFileOneByteOverTheQuotaIsRefusedAndNotStored`: a wrong reason hides the exception**

If `put` throws a `StorageException` with another reason, the report shows only `expected: <QUOTA_EXCEEDED> but was: <UNAVAILABLE>`. The exception's message and cause, which say what failed and why, are lost. Please put them in the assertion message:

```java
() -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason(),
    () -> e + ", cause: " + e.getCause()),
```

**2. `everyBadEntryOfAManifestIsReportedInOrder`: the test does not establish the order**

The only empty path comes before the only oversized entry. An implementation that collects all `EMPTY_PATH` problems first and all `TOO_LARGE` problems second would break the README's "in the order of the entries" and still pass. Please put an empty path between two oversized entries, so that grouping by kind fails whichever kind comes first:

```java
List<Problem> problems = storage.checkManifest(List.of(
    new Entry("q1.pdf", 11), new Entry("", 1), new Entry("q2.pdf", 10), new Entry("q3.pdf", 11)));
assertEquals(
    List.of(
        new Found(0, Problem.Kind.TOO_LARGE),
        new Found(1, Problem.Kind.EMPTY_PATH),
        new Found(3, Problem.Kind.TOO_LARGE)),
    problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
```

Comparing the whole list of `Found` is a good form: a failure shows the index and kind of every problem, and the test does not depend on the wording of `text`.

**3. `checkManifest`: no test has an entry that is bad in both ways**

The README promises one `Problem` per bad entry. If `else if` became a separate `if`, an entry with an empty path and 11 bytes would be reported twice, and every test would still pass. Please add a test beside the manifest test:

```java
@Test
void anEntryWithNoPathAndOverTheQuotaIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(0), problems.stream().map(Problem::entry).toList(), () -> "problems: " + problems);
}
```

The README does not say which kind such an entry gets; the code returns `EMPTY_PATH`. If that is intended, please say so in the README and assert the kind here as well.
