```java
/**
 * Returns the indexed photos located in the bounding rectangle of {@code region}.
 * These are only candidates: some may lie outside {@code region} itself.
 */
private List<Photo> findMatches(Shape region) {
    return index.inside(region.getBounds2D());
}

/** Returns whether any label of {@code photo} equals {@code label}, ignoring case. */
private boolean hasLabel(Photo photo, String label) {
    return photo.labels().stream().anyMatch(label::equalsIgnoreCase);
}
```
