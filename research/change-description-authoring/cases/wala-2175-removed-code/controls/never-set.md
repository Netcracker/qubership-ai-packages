`SimpleVector.get` returns null for a position that was never set, but `@NullUnmarked` leaves its return nullness unspecified, so NullAway checks no caller's dereference of it.

Declare the nullable return and carry it into `BasicTree.getChild`, `OrderedMultiGraph.getSuccessor`, `Table.getElement`, and `Table.getColumnHeading`. Runtime behavior is unchanged.
