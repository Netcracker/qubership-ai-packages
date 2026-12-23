**Breaking changes.** Only code that runs a nullness checker is affected. It must handle the nullable results below, and use nullable value or element types for the returned maps and collections.
- `SimpleVector.get(int)` returns `@Nullable T`: null for a position that was never set or an index past the stored values.
- `BasicTree.getChild(int)` returns a nullable child: null when the child is unset.
- `OrderedMultiGraph.getSuccessor(T, int)`, including the `BasicOrderedMultiGraph` implementation, returns `@Nullable T`: null when no successor is assigned at that position.
- `Table.getElement(int, int)` and `Table.getColumnHeading(int)` return nullable values: null for a missing cell or heading.
- `Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with `@Nullable T` values.
- `Query.selectWhereEquals` returns `Collection<@Nullable T>`.
- `Query.selectStarWhere` takes a `Predicate<@Nullable T>`, so the predicate must accept null for a missing cell.

`SimpleVector.get(int)` returns null for an unset position, but its signature does not declare that. The method is `@NullUnmarked`, so its return value carries no nullness information and NullAway accepts an unchecked dereference:

```java
vector.get(i).toString();   // NullPointerException if i was never set; NullAway reports nothing
```

The APIs that return what `get` returns hide the same null from their callers.

Declaring the result `@Nullable` lets NullAway check those dereferences. The annotation continues through the tree, graph, table, and query APIs because annotating `get` alone would leave their callers unwarned. Inside `Table`, operations that need a column heading use `requireNonNull` instead of handling null, since every column that `getNumberOfColumns()` counts has a heading.

**User-visible changes.**
`Table.addRow` and `Table.removeRow` accept maps with nullable values, so a row returned by `row2Map` or a query can be passed back under a nullness checker.

**Not changed.**
The runtime behavior of every method is the same.

The new tests pin null results that predate this change, so they do not exercise the annotations. `core` does not run NullAway, so its uses of these APIs were inspected by hand; they compile with javac and ECJ.
