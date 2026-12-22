**Breaking changes.** Code checked for nullness must handle nullable results from `SimpleVector.get`, `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`.

Callers of `Table.row2Map`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` must use nullable map value types; callers of `Query.selectWhereEquals` must use a nullable element type. Predicates passed to `Query.selectStarWhere` must accept null.

`SimpleVector.get(int)` returns null for an unset position or an index past the stored values. Its `@NullUnmarked` annotation leaves the return value without nullness information, so NullAway does not check callers' dereferences.

The change declares that result nullable and carries the annotation through the dependent tree, graph, table, and query APIs. `Table.addRow` and `removeRow` also accept maps with nullable values. Table operations that require a column heading check it with `requireNonNull`; every column counted by `getNumberOfColumns()` has a heading.

**Not changed.** Runtime behavior remains unchanged, including null results for missing slots, children, successors, and table cells.

The new tests pin those existing null results, so they also pass without the annotation change. Uses in `core` compile with javac and ECJ; `core` does not run NullAway.
