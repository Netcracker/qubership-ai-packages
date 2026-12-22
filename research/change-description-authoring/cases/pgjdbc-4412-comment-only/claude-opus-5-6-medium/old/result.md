Since 42.7.13, `PGXAConnection` no longer saves and restores the caller's `autoCommit` flag (#4114), but comments in `PGXAConnection` and `XADataSourceTest` still describe the old behavior. Three of them mislead the reader:

- The `State.ACTIVE` javadoc says "autoCommit is false on a connection returned by getConnection", but nothing sets it to false any more.
- The comment in `getConnection()` describes the `autoCommit=false` branch that #4114 deleted.
- `XADataSourceTest` presents `"2nd phase commit must be issued using an idle connection"` as a live precondition of the driver. #4114 removed that message.

Two more comments contradict the code beside them. The one in `recover()` says that PostgreSQL requires the user to own a prepared transaction, where the query filters on `pg_has_role(current_user, owner, 'member')`. A batch test gives the receive-buffer limit as 64 KB, where [`MAX_BUFFERED_RECV_BYTES`](https://github.com/pgjdbc/pgjdbc/blob/e650e24ead2a3a43aed862cb7b59ceba1a7cceec/pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java) is 64000.

The first commit corrects these five comments; its other edits are wording. The class javadoc now explains `QUERY_SUPPRESS_BEGIN` once, in place of the rationale repeated at four call sites. It also drops the list of XA statements, which would go stale when a statement is added. The second commit renames two tests and rewords their assertion messages, because both described the removed save-and-restore.

Nothing changes at run time. With comments discarded, both files parse identically before and after the first commit. Across both commits, the only non-comment changes are two test method names and three assertion messages.

**Scope.** `Arrays.toString(recovered)` in `xaMethods_doNotChangeAutoCommit` is a dead statement. Its comment claimed that it silenced an unused-variable warning, but Error Prone is disabled for `compileTestJava`. This change corrects the comment and keeps the statement, since deleting it would be a code change.
