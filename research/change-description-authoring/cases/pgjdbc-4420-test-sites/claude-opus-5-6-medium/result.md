No test turns escape processing off: `git grep setEscapeProcessing` over the tests on `master` finds nothing. A `Statement` that ignores `setEscapeProcessing(false)` and translates JDBC escapes anyway passes the whole suite.

The new tests pin the existing behavior: with escape processing off, `{d '1900-01-01'}` reaches the server as written, and the server rejects it with SQLState `42601`. They run `execute`, `executeUpdate` with generated keys, and `addBatch`, because each passes the flag to the parser in its own way. They also check that `setEscapeProcessing(true)` turns translation back on. With `preferQueryMode=extendedCacheEverything`, a `Statement` with escape processing off must not reuse the translated query that another `Statement` cached for the same SQL.

The driver code is unchanged, so I broke it one place at a time to check that the tests can fail:

| Production code broken | Failing tests |
| --- | --- |
| `executeCachedSql` passes `true` instead of the flag | "off" `execute` and generated keys |
| `addBatch` passes `true` instead of the flag | "off" `addBatch` |
| `createQueryKey` passes `true` to `QueryWithReturningColumnsKey` | "off" generated keys |
| `BaseQueryKey.equals` and `hashCode` ignore `escapeProcessing` | the cache test |
| `setEscapeProcessing` ignores its argument | the turn-back-on test |
| `CachedQueryCreateAction.create` never escapes | all three default cases |

The default cases replace the `{d}` insert in `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`. That half no longer runs with the `reWriteBatchedInserts` and binary-mode parameters, which had no effect on it: [`PgStatement.transformQueriesAndParameters`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java) does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered with escape processing off: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
