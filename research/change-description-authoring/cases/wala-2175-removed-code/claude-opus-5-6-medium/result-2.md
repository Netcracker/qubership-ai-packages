**Breaking changes.**
Only code that runs a nullness checker is affected. It must handle the nullable results below and use nullable value or element types for the returned maps and collections.
`SimpleVector.get(int)` is declared `@Nullable T`: it returns null for a position that was never set and for an index past the stored values.
`BasicTree.getChild(int)` is declared nullable: it returns null for an unset child.
`OrderedMultiGraph.getSuccessor(T, int)`, including the `BasicOrderedMultiGraph` implementation, is declared nullable: it may return null for an unassigned successor position.
`Table.getElement(int, int)` and `Table.getColumnHeading(int)` are declared nullable: they may return null for a missing cell and a missing heading, respectively.
`Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with nullable values.
`Query.selectWhereEquals` returns a collection with nullable elements.
`Query.selectStarWhere` takes a `Predicate<@Nullable T>`, so the predicate must accept null for a missing cell.

`SimpleVector.get(int)` returns null for an unset position, but it is annotated `@NullUnmarked` and declares its return type as `T`. The annotation leaves the nullness of the result unspecified, so NullAway does not check any caller that dereferences it. The APIs that return what `get` returns, in `BasicTree`, `OrderedMultiGraph`, `Table`, and `Query`, do not declare that null either.

Declaring the null on `SimpleVector.get` lets NullAway check its callers. The dependent APIs change in the same commit because each of them passes that null on to its own callers. `Table` uses `requireNonNull` where an operation needs a column heading, since every column that `getNumberOfColumns()` counts has one.

**User-visible changes.**
`Table.addRow` and `Table.removeRow` accept maps with nullable values, so a row returned by `row2Map` or a query can be passed to them.

**Not changed.**
Every method behaves the same at runtime, and the new tests pin null results that the APIs already returned.
`Query.selectStarWhereEquals` still throws `NullPointerException` when a row has no value in the compared column.

**Scope.** `core` does not run NullAway, so its uses of these APIs are not checked for null handling. They were inspected and compile with javac and ECJ.
