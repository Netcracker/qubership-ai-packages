```java
/**
 * Returns the photos located within the bounding rectangle of {@code region}. The result may
 * include photos outside {@code region} itself, so the caller must still check each location
 * against the exact shape.
 */
private List<Photo> findMatches(Shape region) {
    return index.inside(region.getBounds2D());
}

/** Returns whether any of the photo's labels equals {@code label}, ignoring case. */
private boolean hasLabel(Photo photo, String label) {
    return photo.labels().stream().anyMatch(label::equalsIgnoreCase);
}
```
