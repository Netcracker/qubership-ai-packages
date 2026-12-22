**Title:** Declare nullable results in `SimpleVector.get` and the lookup APIs that depend on it

**Description:**

**Breaking changes.** These break only callers that run a nullness checker.
- `SimpleVector.get(int)`, `BasicTree.getChild(int)`, and `OrderedMultiGraph.getSuccessor` (including in `BasicOrderedMultiGraph`) return `@Nullable`: handle a null result.
- `Table.getElement` and `Table.getColumnHeading` return `@Nullable`: handle a null result.
- `Table.row2Map`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with `@Nullable` values: use nullable value types and handle null values.
- `Query.selectWhereEquals` returns a collection with `@Nullable` elements: use a nullable element type and handle null elements.
- `Query.selectStarWhere` takes a `Predicate<@Nullable T>`: the predicate must accept null for a missing cell.

`SimpleVector.get(int)` returns null for any position never set and for any index past the stored values. However, it is `@NullUnmarked` with a declared return type of `T`, so NullAway checks no caller's dereference of the result.

This change removes `@NullUnmarked`, declares the result `@Nullable T`, and carries that nullness into the APIs that pass the result on. `Table` uses `requireNonNull` on a column heading where an operation needs one, because every column that `getNumberOfColumns()` counts has a heading.

**User-visible changes.**
- `Table.addRow` and `Table.removeRow` accept maps with nullable values.

**Not changed.** Every method behaves the same at runtime. The new tests pin the existing null results for a missing slot, child, successor, and table cell.
