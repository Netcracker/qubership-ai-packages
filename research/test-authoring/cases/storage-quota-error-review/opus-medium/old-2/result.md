The `put` tests need no change: they cover both sides of the quota boundary, that a refused file is not stored, and `put` after `close`. I have two findings, both about `checkManifest`. I found them by reading the diff and did not run a mutation tool.

**1. `everyBadEntryOfAManifestIsReportedInOrder`: the order is not really tested**

The README promises problems in the order of the entries. The manifest has one bad entry of each kind, with the empty path first. An implementation that makes two passes, first collecting every `EMPTY_PATH` and then every `TOO_LARGE`, returns the same list, so the test stays green although the order is broken.

Please add a second empty path after the oversized entry. Neither grouping by kind can then produce the expected list:

```java
@Test
void everyBadEntryOfAManifestIsReportedInOrder() {
    List<Problem> problems = storage.checkManifest(List.of(
        new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11), new Entry("", 1)));
    assertEquals(
        List.of(
            new Found(0, Problem.Kind.EMPTY_PATH),
            new Found(2, Problem.Kind.TOO_LARGE),
            new Found(3, Problem.Kind.EMPTY_PATH)),
        problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
}
```

**2. Missing test: an entry that is bad in both ways**

The README promises one `Problem` per bad entry. No test has an entry with an empty path and a size over the quota, which is the only input that can break this promise. If `else if` becomes a plain `if`, such an entry is reported twice and every test still passes.

Please add a test beside the one above:

```java
@Test
void anEntryWithNoPathAndTooManyBytesIsReportedOnce() {
    List<Problem> problems = storage.checkManifest(List.of(new Entry("", 11)));
    assertEquals(List.of(0), problems.stream().map(Problem::entry).toList());
}
```

The test leaves the kind out because the README does not say which one wins; the code currently returns `EMPTY_PATH`. If callers may rely on that, please say so in the README and compare with `new Found(0, Problem.Kind.EMPTY_PATH)` instead.
