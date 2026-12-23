No test turns escape processing off (`git grep setEscapeProcessing` over the tests finds nothing). A `Statement` that ignores `setEscapeProcessing(false)` and translates JDBC escapes anyway therefore passes the whole suite.

The new tests in `StatementTest` check that with escape processing off, `execute`, `executeUpdate` with generated keys, and `addBatch` send `{d '1900-01-01'}` as written, and the server rejects it with SQLState 42601. They also check that turning escape processing back on restores translation, and that under `preferQueryMode=extendedCacheEverything` a non-escaping `Statement` does not reuse another statement's cached translated query.

I removed the `{d}` insert from `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, because the new default-setting cases cover the same paths. The `reWriteBatchedInserts` and binary-mode parameters of `BatchExecuteTest` added nothing to that half: `PgStatement.transformQueriesAndParameters` does nothing, and a statement without parameters has nothing to send in binary. The `PreparedStatement` half stays.

I broke the production code one way at a time, and each new test failed under at least one of these changes:

- `CachedQueryCreateAction.create` always or never escapes;
- `executeCachedSql` or `addBatch` passes `true` instead of the flag;
- `createQueryKey` passes `true` to `QueryWithReturningColumnsKey`;
- `BaseQueryKey.equals` and `hashCode` ignore `escapeProcessing`;
- `setEscapeProcessing` ignores its argument.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
