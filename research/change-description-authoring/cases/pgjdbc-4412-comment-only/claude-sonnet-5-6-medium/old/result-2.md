Since 42.7.13 ([#4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag, but comments in it and in `XADataSourceTest` still described the old behavior. For example, the `State.ACTIVE` javadoc said "autoCommit is false on a connection returned by getConnection", and nothing sets it to false anymore. This also fixes other claims that contradicted the code, such as `recover()` requiring the user to *own* a prepared transaction when the query filters on role membership.

The first commit corrects those comments and tidies the wording of others. The second renames the two `restoreOfAutoCommit*` tests and rewords their assertion messages, which named the same removed behavior.

No behavior changes: both files parse identically before and after the first commit with comments discarded. Across both commits, the only non-comment changes are the two test method names and three message literals.

**Scope.** `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` is a dead statement. I removed the false claim that it silenced a warning (Error Prone is disabled for `compileTestJava`) but kept the statement, since deleting it is a code change. The `conn` field javadoc in `PGXAConnection` still lists three SQL commands; the list is incomplete but not contradictory, so I left it.
