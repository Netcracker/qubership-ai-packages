```java
/**
 * Returns the indexed photos located within the bounding rectangle of {@code region}, which may
 * include photos outside the region itself.
 */
private List<Photo> findMatches(Shape region) {
    return index.inside(region.getBounds2D());
}

/** Returns whether any label of {@code photo} equals {@code label}, ignoring case. */
private boolean hasLabel(Photo photo, String label) {
    return photo.labels().stream().anyMatch(label::equalsIgnoreCase);
}
```
