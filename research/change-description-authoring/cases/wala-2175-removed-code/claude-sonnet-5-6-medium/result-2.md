**Title:** Declare the nullable results of `SimpleVector.get` and the APIs built on it

**Description:**

**Breaking changes.**
Code checked for nullness can now get errors where it uses these APIs. Handle the null results, and use nullable value or element types for the returned maps and collections.

- `SimpleVector.get(int)` returns `@Nullable T`.
- `BasicTree.getChild(int)` returns a nullable child.
- `OrderedMultiGraph.getSuccessor(T, int)` and its `BasicOrderedMultiGraph` implementation return `@Nullable T`.
- `Table.getElement(int, int)` and `Table.getColumnHeading(int)` return nullable values.
- `Table.row2Map(int)`, `Query.selectStarWhereEquals` and `Query.selectStarWhere` return maps with nullable values.
- `Query.selectWhereEquals` returns a collection with nullable elements.
- `Query.selectStarWhere` takes a `Predicate<@Nullable T>`, so the predicate must accept null for a missing cell.

`SimpleVector.get(int)` returns null for a position that was never set, but it is `@NullUnmarked`, so NullAway does not check how callers use the result:

```java
SimpleVector<String> v = new SimpleVector<>();
v.get(3).length();   // NullAway reports nothing; get(3) returns null
```

This change removes `@NullUnmarked` from `get` and declares the null result there and in the APIs that pass it on. `Table` now calls `requireNonNull` on a column heading where an operation needs one, because every column counted by `getNumberOfColumns()` has a heading. `Table.addRow` and `removeRow` also accept maps with nullable values.

`core` runs no NullAway, so its uses of these APIs were inspected; they compile with javac and ECJ.

**Not changed.**
The runtime behavior of every method is the same.
