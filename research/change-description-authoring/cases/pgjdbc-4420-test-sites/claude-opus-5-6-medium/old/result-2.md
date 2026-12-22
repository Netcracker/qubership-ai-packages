No test turns escape processing off: `git grep setEscapeProcessing` over the tests found nothing. A `Statement` that ignored `setEscapeProcessing(false)` and translated JDBC escapes anyway passed the whole suite.

With escape processing off, a `Statement` sends `{d '1900-01-01'}` to the server as written, and the server rejects it with SQLState 42601. The new tests pin this existing behavior at each place that carries the flag:

| Site | Guarded by |
| --- | --- |
| `executeCachedSql` | `execute` and generated-keys cases |
| `addBatch`, which has its own call site | `addBatch` case |
| `QueryWithReturningColumnsKey`, used for generated keys instead of `BaseQueryKey` | generated-keys case |
| `BaseQueryKey.equals` and `hashCode` | cached-query test with `preferQueryMode=extendedCacheEverything` |

The default-mode cases cover the same paths as the `{d}` insert in `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, so I removed both. The batch half gained nothing from that class's `reWriteBatchedInserts` and binary-mode parameters: [`PgStatement.transformQueriesAndParameters`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java) does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` with escape processing off are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
