**Breaking changes.** Code checked for nullness may need changes to handle nullable lookup results and use nullable map value or collection element types. Predicates passed to `Query.selectStarWhere` must accept null for missing cells.

- `SimpleVector.get(int)`, `BasicTree.getChild(int)`, and `OrderedMultiGraph.getSuccessor(T, int)` declare nullable results for unset positions.
- `Table.getElement(int, int)` and `getColumnHeading(int)` declare nullable results for missing cells and headings.
- `Table.row2Map`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with nullable values; `Query.selectWhereEquals` returns a collection with nullable elements.

`SimpleVector.get(int)` returned null for unset positions and indices past the stored values, but its `@NullUnmarked` annotation left the return nullness unspecified. NullAway therefore did not check caller dereferences of that result.

The change declares the result `@Nullable` and carries that nullness through dependent tree, graph, table, and query APIs. `Table.addRow` and `removeRow` also accept maps with nullable values. Table operations that require a column heading use `requireNonNull`, relying on the invariant that each counted column has a heading.

**Not changed.** Runtime behavior remains unchanged, including lookup and query results.

The new tests cover null results for a missing vector slot, child, successor, and table cell through their respective APIs. The inspected `core` uses compile with javac and ECJ; `core` does not run NullAway. The tests cover existing behavior and therefore also pass without this annotation change.
