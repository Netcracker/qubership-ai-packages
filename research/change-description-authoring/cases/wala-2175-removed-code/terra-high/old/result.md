**Breaking changes.** Code checked for nullness may need changes when using these APIs:

- Handle nullable results from `SimpleVector.get`, `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `BasicOrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`.
- Use nullable value types for maps returned by `Table.row2Map`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere`, and a nullable element type for the collection returned by `Query.selectWhereEquals`.
- Ensure predicates passed to `Query.selectStarWhere` accept null for missing cells.

`SimpleVector.get(int)` returned null for an unset position or an index past the stored values, but its `@NullUnmarked` return left NullAway without nullness information for caller dereferences. The change declares that result nullable and propagates the annotation through dependent APIs. `Table.addRow` and `removeRow` also accept maps with nullable values.

`Table` requires non-null headings where operations need them: every column counted by `getNumberOfColumns()` has a heading.

**Not changed.** Runtime behavior, including lookup and query results, remains unchanged.

The missing-slot, child, successor, and table-cell tests check results that also hold before the change; inspected uses in `core` compile with javac and ECJ, though `core` does not run NullAway.
