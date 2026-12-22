**Breaking changes.** Code that calls these APIs under a nullness checker has to handle null where the old signatures declared none:
- `SimpleVector.get(int)` returns `@Nullable T`: null for a position that was never set or lies past the stored values.
- `BasicTree.getChild(int)` and `OrderedMultiGraph.getSuccessor(T, int)`, including the `BasicOrderedMultiGraph` implementation, return a nullable value: null for an unset child or successor position.
- `Table.getElement(int, int)` and `Table.getColumnHeading(int)` return a nullable value: null for a missing cell or heading.
- `Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` return maps with `@Nullable T` values, and `Query.selectWhereEquals` returns `Collection<@Nullable T>`. Callers declare the matching nullable type arguments.
- `Query.selectStarWhere` takes a `Predicate<@Nullable T>`, so the predicate must accept null for a missing cell.

Independently of nullness checking, a subclass that overrides `Table.addRow` or `Table.removeRow` with a `Map<String, T>` parameter no longer compiles. The parameter type is now `Map<String, ? extends @Nullable T>`.

`SimpleVector.get(int)` could return null, but it was `@NullUnmarked` and declared a plain `T`. NullAway therefore did not check what callers did with the result:

```java
vector.get(3).length();   // position 3 never set: NullPointerException, no NullAway report
```

The APIs that return the result of `get` declared it as non-null in the same way. Annotating `get` alone would leave their callers without a warning, so the nullable type is carried through the tree, graph, table, and query signatures.

**User-visible changes.**
- `Table.addRow` and `Table.removeRow` accept maps with nullable values, so a row returned by `row2Map` or a query can be passed back.

**Not changed.**
- Every method behaves the same at run time. The `requireNonNull` calls on column headings in `Table` do not add a failure, because every column that `getNumberOfColumns()` counts has a heading.
- `Query.selectStarWhereEquals` stays `@NullUnmarked` and still throws `NullPointerException` when a row has no value in the compared column.

The new tests also pass without this change: they pin the existing null results. NullAway does not run on `core`, so a green build does not check null handling there; its uses of these APIs were inspected and compile with javac and ECJ.
