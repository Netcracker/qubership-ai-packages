````markdown
Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag ([PR #4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), but comments in `PGXAConnection` and `XADataSourceTest` still describe the old behavior. For example, `State.ACTIVE` says "autoCommit is false on a connection returned by getConnection", and nothing sets it to false. Two other comments contradict the code for unrelated reasons: who may finish a prepared transaction (the owner or a member of the owning role) and the size of the receive buffer (64000 bytes, not 64 KB).

This PR corrects those comments, tidies the wording of others, and renames two tests and their assertion messages, which refer to the removed save-and-restore. In the class javadoc, a general rule about how statements are executed replaces the list of XA SQL statements, which would go stale when one is added.

Nothing changes at run time. Both files parse identically before and after the first commit with comments discarded. Across both commits, the only non-comment changes are two test method names and three message literals in `XADataSourceTest`.

**Scope.** There is no changelog entry, since users see no difference. I left the dead `Arrays.toString(recovered)` statement in `xaMethods_doNotChangeAutoCommit`, because removing it is a code change and nothing in the build needs it (Error Prone is disabled for `compileTestJava`). The `conn` field javadoc in `PGXAConnection` still lists three SQL commands; the list is incomplete but not wrong. I can drop the `State.ACTIVE` and `getConnection()` comment changes if you want a narrower PR; I included them because they contradict the updated class javadoc.
````
