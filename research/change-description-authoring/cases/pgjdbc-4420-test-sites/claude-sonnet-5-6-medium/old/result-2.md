No test turned escape processing off (`git grep setEscapeProcessing` over the tests found nothing), so a `Statement` that ignored `setEscapeProcessing(false)` and translated JDBC escapes anyway passed the whole suite.

The new tests in `StatementTest` expect such a statement to send `{d '1900-01-01'}` as written and to get SQLState 42601 from the server, even when the same SQL already has a translated query in the cache. They pin existing behavior, and I checked that each one can fail by applying one mutant at a time to the production code.

I removed the `{d}` insert in `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, because the new default-setting cases cover the same paths. The batch half gained nothing from the `reWriteBatchedInserts` and binary-mode parameters of `BatchExecuteTest`: [`PgStatement.transformQueriesAndParameters`](https://github.com/pgjdbc/pgjdbc/blob/f171cd8af6fc5f341c765309af0c1ab0db6fbfb7/pgjdbc/src/main/java/org/postgresql/jdbc/PgStatement.java) does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
