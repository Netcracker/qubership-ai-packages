Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag ([PR #4114](https://github.com/pgjdbc/pgjdbc/pull/4114)), but comments in `PGXAConnection` and `XADataSourceTest` still describe the old behavior. Three of them mislead a reader about what the code does:

- The `State.ACTIVE` javadoc says "autoCommit is false on a connection returned by getConnection". Nothing sets it to false any more.
- The comment in `getConnection()` describes the `autoCommit=false` branch that #4114 deleted.
- `XADataSourceTest` quotes `2nd phase commit must be issued using an idle connection` as a live precondition. #4114 removed that message, which came from `commitPrepared`, not from `recover()`.

Two more comments contradict the code for other reasons. The one in `recover()` says the user must own the prepared transaction, while the query filters on `pg_has_role(current_user, owner, 'member')`. A batch test gives the receive-buffer limit as 64 KB, while `MAX_BUFFERED_RECV_BYTES` is 64000.

The first commit corrects these five and rewords other comments in the two files. The class javadoc now explains `QUERY_SUPPRESS_BEGIN` once instead of at each call site, and it no longer lists the XA statements, because that list would go stale when one is added. The second commit renames the two `restoreOfAutoCommit*` tests to `*_leavesAutoCommitUnchanged` and rewords their assertion messages, since nothing is restored any more.

Nothing changes at run time. I parsed both files with comments discarded, before and after: `PGXAConnection` is identical, and `XADataSourceTest` differs only in the two method names and three assertion messages.

**Scope.** Two leftovers are intentional. `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` is a dead statement, but deleting it would be a code change. The javadoc of the [`PGXAConnection.conn`](https://github.com/pgjdbc/pgjdbc/blob/e650e24ead2a3a43aed862cb7b59ceba1a7cceec/pgjdbc/src/main/java/org/postgresql/xa/PGXAConnection.java) field still lists three of the SQL commands it is used for, which is incomplete but not wrong.
