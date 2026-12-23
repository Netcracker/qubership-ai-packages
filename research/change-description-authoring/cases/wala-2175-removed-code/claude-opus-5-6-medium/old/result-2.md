**Breaking changes.**
This affects only callers that run a nullness checker such as NullAway. They must handle the nullable results and use nullable value or element types.
`SimpleVector.get(int)` returns `@Nullable T`: null for a position that was never set or an index past the stored values.
`BasicTree.getChild(int)` returns a nullable child, and `OrderedMultiGraph.getSuccessor(T, int)` and its `BasicOrderedMultiGraph` implementation return a nullable successor.
`Table.getElement(int, int)` and `Table.getColumnHeading(int)` return a nullable cell and a nullable heading.
`Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with nullable values, and `Query.selectWhereEquals` returns a collection with nullable elements.
`Query.selectStarWhere` takes a `Predicate<@Nullable T>`, so the predicate must accept null for a missing cell.

`SimpleVector.get` returned null for an unset position, but its signature did not declare it, and NullAway accepted an unguarded dereference:

```java
SimpleVector<String> v = new SimpleVector<>();
v.get(0).length();   // NullPointerException, not reported by NullAway
```

The method was annotated `@NullUnmarked`, which leaves its return value without any specified nullness. NullAway therefore checked no caller's dereference of the result.

The nullable type is carried into the `BasicTree`, `OrderedMultiGraph`, `Table`, and `Query` methods because they return what `get` returns. Annotating `get` alone would leave their signatures hiding the same null.

**User-visible changes.**
`Table.addRow` and `Table.removeRow` accept maps with nullable values, so a row returned by `row2Map` or a query can be passed to them.

**Not changed.**
The runtime behavior of every method is the same. The `requireNonNull` calls on column headings in `Table` add no new failure, because every column that `getNumberOfColumns()` counts has a heading.

`core` runs no NullAway, so its build does not check these results for null; its uses were inspected by hand, and they compile with javac and ECJ. The new tests pin null results that the methods already returned.
