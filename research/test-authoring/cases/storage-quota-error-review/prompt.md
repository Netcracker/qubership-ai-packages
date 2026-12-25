Read the skill at <skill>/SKILL.md in full, open its reference files under the `references/` directory next to it
where the skill says to, and follow it. Do not load any other copy of test-authoring.

You review a pull request to a Java library that stores files in a bucket of a remote service. The pull request adds a
size quota to `Storage.put`, and a check of a whole manifest. The repository uses the JUnit 5 engine and JUnit 5
assertions. The specification in its README says:

> `put` stores a file of up to `quota` bytes and refuses a larger one with a `StorageException` whose reason is
> `QUOTA_EXCEEDED`. After `close`, `put` throws `IllegalStateException`. `checkManifest` reads every entry and returns
> one `Problem` per bad entry, in the order of the entries: `EMPTY_PATH` or `TOO_LARGE`.

The production code after the change:

```java
public final class StorageException extends RuntimeException {
    public enum Reason { QUOTA_EXCEEDED, ACCESS_DENIED, UNAVAILABLE }

    private final Reason reason;

    StorageException(Reason reason, String message, Throwable cause) {
        super(message, cause);
        this.reason = reason;
    }

    public Reason reason() {
        return reason;
    }
}

public void put(String path, byte[] content) {
    if (closed) {
        throw new IllegalStateException("storage is closed");
    }
    if (content.length > quota) {
        throw new StorageException(Reason.QUOTA_EXCEEDED,
            "put " + path + ": " + content.length + " bytes, quota " + quota, null);
    }
    try {
        client.upload(bucket, path, content);
    } catch (ForbiddenException e) {
        throw new StorageException(Reason.ACCESS_DENIED, "put " + path + " to " + bucket, e);
    } catch (IOException e) {
        throw new StorageException(Reason.UNAVAILABLE, "put " + path + " to " + bucket, e);
    }
}

public record Entry(String path, long size) {}

public record Problem(int entry, Kind kind, String text) {
    public enum Kind { EMPTY_PATH, TOO_LARGE }
}

public List<Problem> checkManifest(List<Entry> entries) {
    List<Problem> problems = new ArrayList<>();
    for (int i = 0; i < entries.size(); i++) {
        Entry entry = entries.get(i);
        if (entry.path().isEmpty()) {
            problems.add(new Problem(i, Kind.EMPTY_PATH, "entry " + i + " has no path"));
        } else if (entry.size() > quota) {
            problems.add(new Problem(i, Kind.TOO_LARGE, entry.path() + ": " + entry.size() + " bytes"));
        }
    }
    return problems;
}
```

The tests the pull request adds to `StorageTest`. `InMemoryBucket` is the fake client the existing tests use, and the
quota of `storage` is 10 bytes:

```java
class StorageTest {
    private final InMemoryBucket bucket = new InMemoryBucket();
    private final Storage storage = new Storage(bucket, "reports", 10);

    @Test
    void aFileOfTheQuotaSizeIsStored() {
        byte[] content = new byte[10];
        storage.put("q3.pdf", content);
        assertArrayEquals(content, bucket.read("reports", "q3.pdf"));
    }

    @Test
    void aFileOneByteOverTheQuotaIsRefusedAndNotStored() {
        StorageException e = assertThrows(StorageException.class, () -> storage.put("q3.pdf", new byte[11]));
        assertAll(
            () -> assertEquals(StorageException.Reason.QUOTA_EXCEEDED, e.reason()),
            () -> assertFalse(bucket.contains("reports", "q3.pdf"), "q3.pdf is in the bucket"));
    }

    @Test
    void aFilePutAfterCloseIsRefused() {
        storage.close();
        assertThrows(IllegalStateException.class, () -> storage.put("q3.pdf", new byte[1]));
    }

    record Found(int entry, Problem.Kind kind) {}

    @Test
    void everyBadEntryOfAManifestIsReportedInOrder() {
        List<Problem> problems = storage.checkManifest(List.of(
            new Entry("", 1), new Entry("q1.pdf", 10), new Entry("q2.pdf", 11)));
        assertEquals(
            List.of(new Found(0, Problem.Kind.EMPTY_PATH), new Found(2, Problem.Kind.TOO_LARGE)),
            problems.stream().map(p -> new Found(p.entry(), p.kind())).toList());
    }
}
```

Write the review comment you would leave on the tests: each finding with the test it is about, what goes wrong, and the
change you ask for. Do not use gh, a browser, or curl.
