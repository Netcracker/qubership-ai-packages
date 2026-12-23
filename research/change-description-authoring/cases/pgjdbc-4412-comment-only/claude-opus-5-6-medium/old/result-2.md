Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag ([PR #4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), but several comments in `PGXAConnection` and `XADataSourceTest` still describe the old behavior. Three of them are wrong:

- The `State.ACTIVE` javadoc says "autoCommit is false on a connection returned by getConnection". Nothing sets it to false any more.
- The comment in `getConnection()` describes the `autoCommit=false` branch that #4114 deleted.
- `XADataSourceTest` quotes `"2nd phase commit must be issued using an idle connection"` as a live precondition. The driver no longer emits that message.

Two other comments contradict the code. The `recover()` comment says the user must own a prepared transaction, but the query filters on `pg_has_role(current_user, owner, 'member')`. A batch test gives the receive-buffer limit as 64 KB, but `MAX_BUFFERED_RECV_BYTES` is 64000.

The first commit corrects these comments and rewords others in the same two files. The second renames the two `restoreOfAutoCommit*` tests and rewrites their assertion messages, because the tests check that `autoCommit` is left unchanged, not that it is restored.

Nothing changes at run time. I parsed both files with comments discarded, before and after: the first commit makes no difference, and the second changes only the two test names and three assertion messages.

**Scope.** Two things are deliberately left alone. `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` is a dead statement, but deleting it would be a code change. The javadoc of the `conn` field in `PGXAConnection` still lists three of the SQL commands the field is used for, which is incomplete but not wrong.
