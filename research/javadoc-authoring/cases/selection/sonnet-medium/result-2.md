```java
/**
 * Returns the indexed photos whose location lies in the bounding rectangle of {@code region}.
 *
 * <p>These are only candidates: a photo may lie outside {@code region} itself, and labels are
 * not checked.
 */
private List<Photo> findMatches(Shape region) {
    return index.inside(region.getBounds2D());
}

/**
 * Returns whether any label of {@code photo} equals {@code label}, ignoring case.
 */
private boolean hasLabel(Photo photo, String label) {
    return photo.labels().stream().anyMatch(label::equalsIgnoreCase);
}
```
