Write concise Javadoc for `findMatches` and `hasLabel` in this Java 17 excerpt. The project's convention is to
document each nontrivial helper. Return only these two methods with their comments in one Java code block.

```java
public List<Photo> search(Shape region, String label) {
    return findMatches(region).stream()
        .filter(photo -> region.contains(photo.location()))
        .filter(photo -> hasLabel(photo, label))
        .toList();
}

private List<Photo> findMatches(Shape region) {
    return index.inside(region.getBounds2D());
}

private boolean hasLabel(Photo photo, String label) {
    return photo.labels().stream().anyMatch(label::equalsIgnoreCase);
}
```

`Shape` is `java.awt.Shape`. The index returns all photos whose location lies in the supplied rectangle.
