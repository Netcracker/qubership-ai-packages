Since 42.7.13 ([PR #4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag, but comments and test names in the XA code still describe the old behavior. For example, `State.ACTIVE`'s javadoc says "autoCommit is false on a connection returned by getConnection", and nothing sets it to false any more.

The first commit corrects the comments that contradict the code and tidies the wording of others. The second renames the two `restoreOfAutoCommit*` tests to `*_leavesAutoCommitUnchanged` and rewrites their three assertion messages.

Nothing changes at run time, so there is no changelog entry. With comments discarded, both files parse identically before and after the first commit. Across both commits, the only non-comment changes are the two method names and three message literals.

**Scope.** Two leftovers stay as they are:

- The `Arrays.toString(recovered)` statement in `xaMethods_doNotChangeAutoCommit` is dead, and nothing in the build needs it (Error Prone is disabled for `compileTestJava`). I removed only the comment's claim that it silences a warning, because deleting the statement is a code change.
- The `conn` field javadoc in [`PGXAConnection`](https://github.com/pgjdbc/pgjdbc/blob/e650e24ead2a3a43aed862cb7b59ceba1a7cceec/pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java) still lists three SQL commands. The list is incomplete but does not contradict the class javadoc.
