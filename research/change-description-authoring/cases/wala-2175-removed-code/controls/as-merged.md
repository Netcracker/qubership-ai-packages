**Breaking for nullness-checked code.** Callers must handle nullable results from `SimpleVector.get`, `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`. Table row maps and query results expose nullable values or elements, and predicates passed to `Query.selectStarWhere` must accept null. `Table.addRow` and `removeRow` accept maps with nullable values.

`SimpleVector.get` returns null for unset positions but left its return nullness unspecified behind `@NullUnmarked`. Remove that opt-out and declare the nullable return and cast explicitly, propagating the contract through dependent APIs. Check populated-column invariants where table operations require headings. The release notes document the impact on callers.

The tests check existing behavior for missing slots, children, successors, and table cells. 

Assisted-by: Codex (gpt-6)
