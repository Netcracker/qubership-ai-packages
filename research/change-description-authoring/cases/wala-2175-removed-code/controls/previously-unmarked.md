Previously `SimpleVector.get` was `@NullUnmarked`, so NullAway checked no caller's dereference of its result; it now returns `@Nullable T`.

The nullable result carries into `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`. Runtime behavior is unchanged.
