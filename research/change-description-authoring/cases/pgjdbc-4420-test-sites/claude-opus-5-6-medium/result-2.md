On `master`, no test turns escape processing off: `git grep setEscapeProcessing` over the tests finds nothing. A `Statement` that ignores `setEscapeProcessing(false)` and translates JDBC escapes anyway passes the whole suite.

This change only touches tests. They pin the existing behavior: with escape processing off, a `Statement` sends `{d '1900-01-01'}` to the server as written, and the server rejects it with SQLState `42601`. `execute`, `executeUpdate` with generated keys, and `addBatch` each have a case because each passes the flag to the parser in its own way. With `preferQueryMode=extendedCacheEverything`, a `Statement` with escape processing off must also not reuse the translated query that another `Statement` cached for the same SQL.

The new tests pass against the current driver. Each one fails when the flag is mishandled at a site it guards:

| Site | Guarded by |
| --- | --- |
| `CachedQueryCreateAction.create` | all "off" cases and the cache test if it always escapes, all default cases if it never does |
| `executeCachedSql` | "off" `execute` and generated keys |
| `addBatch` | "off" `addBatch` |
| `createQueryKey`, for `QueryWithReturningColumnsKey` | "off" generated keys |
| `BaseQueryKey.equals` and `hashCode` | the cache test |
| `setEscapeProcessing` | the test that turns escape processing back on |

The default cases replace the `{d}` insert in `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`. The batch half loses no coverage by leaving the `reWriteBatchedInserts` and binary-mode parameters of `BatchExecuteTest`: `transformQueriesAndParameters` does nothing in [`PgStatement`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java), and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are deliberately not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
