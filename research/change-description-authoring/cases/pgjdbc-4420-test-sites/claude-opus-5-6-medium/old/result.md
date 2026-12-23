No test turned escape processing off (`git grep setEscapeProcessing` over the tests found nothing), so a `Statement` that ignored `setEscapeProcessing(false)` and translated JDBC escapes anyway passed the whole suite.

The new tests pin the existing behavior: with escape processing off, a `Statement` sends `{d '1900-01-01'}` to the server as written, and the server rejects it with SQLState `42601`. The flag reaches the parser separately on each path, so each place that passes or compares it has its own guard:

| Site | Guarded by |
| --- | --- |
| `executeCachedSql` | `execute` and generated-keys cases with escape processing off |
| `createQueryKey`, for `QueryWithReturningColumnsKey` | generated-keys case with escape processing off |
| `addBatch` | `addBatch` case with escape processing off |
| `BaseQueryKey.equals` and `hashCode` | `aCachedTranslatedQueryIsNotReusedWhenEscapeProcessingIsOff` |

I removed the `{d}` insert from `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, because the new default cases cover the same paths. The batch half no longer runs with the `reWriteBatchedInserts` and binary-mode parameters of `BatchExecuteTest`, but neither affected it: [`PgStatement.transformQueriesAndParameters`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java) does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
