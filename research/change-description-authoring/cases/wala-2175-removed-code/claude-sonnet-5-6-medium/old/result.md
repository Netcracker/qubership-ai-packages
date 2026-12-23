**Breaking changes.** These affect code that runs a nullness checker, except the last line, which affects `Table` subclasses.

- `SimpleVector.get(int)`, `BasicTree.getChild(int)`, `OrderedMultiGraph.getSuccessor(T, int)` (including `BasicOrderedMultiGraph`), `Table.getElement(int, int)`, and `Table.getColumnHeading(int)` now return `@Nullable`: callers must handle `null`.
- `Table.row2Map(int)`, `Query.selectStarWhereEquals`, and `Query.selectStarWhere` now return maps with `@Nullable` values, and `Query.selectWhereEquals` returns a collection with `@Nullable` elements: callers must use matching types.
- `Query.selectStarWhere` now takes a `Predicate<@Nullable T>`: the predicate must accept `null` for a missing cell.
- `Table.addRow` and `Table.removeRow` now take `Map<String, ? extends @Nullable T>`: a subclass that overrides either method with a `Map<String, T>` parameter no longer compiles and must adopt the new parameter type.

`SimpleVector.get(int)` returns `null` for a position that was never set, but it was `@NullUnmarked` and declared to return `T`. NullAway therefore did not check how callers dereferenced the result:

```java
SimpleVector<String> v = new SimpleVector<>();
v.get(0).length(); // NullPointerException, not reported by NullAway
```

`get` is now null-marked and returns `@Nullable T`, and the APIs that pass its result on declare that nullability too.

**Not changed.** Every method behaves the same at runtime. The new tests cover the `null` results that these APIs already returned.

**Scope.** `core` runs no NullAway. Its uses of these APIs were inspected, and they compile with javac and ECJ.
