**Breaking changes.** Code checked for nullness may need changes when upgrading:

- Handle nullable results from `SimpleVector.get`, `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`.
- Use nullable value types for maps returned by `Table.row2Map`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere`, and a nullable element type for the collection returned by `Query.selectWhereEquals`.
- Pass a predicate that accepts null to `Query.selectStarWhere`.

`SimpleVector.get(int)` returns null for an unset position or an index past the stored values, but its `@NullUnmarked` return gives NullAway no nullness information to check at call sites.

The return is now explicitly nullable, and that nullness carries through the dependent lookup and query APIs. `Table.addRow` and `removeRow` also accept maps with nullable values. Where table operations require a column heading, they check it for null; every column counted by `getNumberOfColumns()` has a heading.

**Not changed.** Runtime behavior remains unchanged.

The tests cover null results for a missing vector slot, child, successor, and table cell; inspected uses in `core` compile with javac and ECJ, although `core` does not run NullAway.
