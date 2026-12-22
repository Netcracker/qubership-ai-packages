Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag (#4114), but comments in it and in `XADataSourceTest` still describe the old behavior. For example, `State.ACTIVE` says "autoCommit is false on a connection returned by getConnection", while nothing sets it to false any more.

This PR corrects the stale and inaccurate comments, with related wording cleanup, and renames the two tests named after the removed save-and-restore, along with their assertion messages.

Both files parse identically with comments discarded before and after the first commit. Across both commits, the only non-comment changes are two method names and three message literals in `XADataSourceTest`.

**Scope.** There is no changelog entry because users can observe no change. `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` is a dead statement that I left in place to avoid a code change; nothing in this build needs it, since Error Prone is disabled for `compileTestJava`. The `conn` field javadoc in [`PGXAConnection`](https://github.com/pgjdbc/pgjdbc/blob/e650e24ead2a3a43aed862cb7b59ceba1a7cceec/pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java) still lists three SQL commands. The new class javadoc supersedes that list but does not contradict it, so I left it too.
