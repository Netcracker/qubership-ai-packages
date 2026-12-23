````markdown
No test turned escape processing off (`git grep setEscapeProcessing` over the tests found nothing), so a `Statement` that ignored `setEscapeProcessing(false)` and translated JDBC escapes anyway passed the whole suite.

The new tests in `StatementTest` pin the existing behavior: with escape processing off, escape syntax such as `{d '1900-01-01'}` reaches the server as written and fails with SQLState 42601. Since they pass without any production change, I checked that each one can fail by breaking the production code, one mutation at a time.

I removed the `{d}` insert in `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, because the new default-setting cases cover the same paths. The batch half gained nothing from the `reWriteBatchedInserts` and binary-mode parameters of `BatchExecuteTest`: `PgStatement.transformQueriesAndParameters` does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
````
