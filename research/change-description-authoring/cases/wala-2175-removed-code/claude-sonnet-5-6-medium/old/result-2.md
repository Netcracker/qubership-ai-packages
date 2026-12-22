**Breaking changes.**
Code that runs a nullness checker over calls to these APIs may now get new findings:

- `SimpleVector.get(int)`, `BasicTree.getChild(int)`, `OrderedMultiGraph.getSuccessor(T, int)` (including in `BasicOrderedMultiGraph`), `Table.getElement(int, int)`, and `Table.getColumnHeading(int)` return `@Nullable`: handle a null result.
- `Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with `@Nullable` values, and `Query.selectWhereEquals` returns a collection of `@Nullable` elements: use nullable value and element types.
- `Query.selectStarWhere` takes a `Predicate<@Nullable T>`: the predicate must accept null for a missing cell.

`SimpleVector.get(int)` returns null for a position that was never set, including any index past the stored values. It was `@NullUnmarked` with a declared return type of `T`, so NullAway checked no caller's dereference of the result.

`get` now returns `@Nullable T`, and the APIs that pass its result on declare that nullness too. Where a `Table` operation needs a column heading, it applies `requireNonNull`, because every column that `getNumberOfColumns()` counts has a heading.

**User-visible changes.**
- `Table.addRow` and `Table.removeRow` accept maps with nullable values.

**Not changed.**
The runtime behavior of every method is the same as before.

The uses in `core` were inspected separately, because `core` runs no NullAway.
