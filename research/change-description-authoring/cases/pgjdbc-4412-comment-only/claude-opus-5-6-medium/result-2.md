Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag ([PR #4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), but comments in `PGXAConnection` and `XADataSourceTest` still describe the old behavior. Some state the opposite of what the code does:

- The `State.ACTIVE` javadoc says "autoCommit is false on a connection returned by getConnection", and the comment in `getConnection()` says the same of an XA transaction in progress. Nothing sets the flag to false any more.
- A test javadoc quotes `2nd phase commit must be issued using an idle connection` as a live precondition of the commit that follows `recover()`. PR #4114 removed that message.

Two other comments contradict the code beside them. The one in `recover()` says that the user must own a prepared transaction, where the query filters on `pg_has_role(current_user, owner, 'member')`. A batch test gives the receive-buffer limit as 64 KB, where `MAX_BUFFERED_RECV_BYTES` is 64000.

The first commit corrects these comments and rewords others in the two files. The second renames `restoreOfAutoCommit` to `onePhaseBranch_leavesAutoCommitUnchanged` and `restoreOfAutoCommitEndThenJoin` to `endThenJoinBranch_leavesAutoCommitUnchanged`, and rewrites their assertion messages, because the old text describes a restore that no longer happens.

Nothing changes at run time. I parsed both files with comments discarded, before and after: the first commit leaves them identical, and the second changes only the two method names and three message literals in `XADataSourceTest`.

**Scope.** The dead statement `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` stays, because removing it is a code change. The javadoc of the `conn` field in [`PGXAConnection`](https://github.com/pgjdbc/pgjdbc/blob/e650e24ead2a3a43aed862cb7b59ceba1a7cceec/pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java) also stays: it lists only three of the SQL commands the field is used for, but it does not contradict the code.
