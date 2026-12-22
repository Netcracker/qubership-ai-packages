No test turns escape processing off (`git grep setEscapeProcessing` over the tests finds nothing). A `Statement` that ignores `setEscapeProcessing(false)` and translates JDBC escapes anyway therefore passes the whole suite.

The new tests in `StatementTest` check that with escape processing off, escape syntax reaches the server as written and fails with SQLState 42601, including when another `Statement` has cached the translated query for the same SQL. They also check translation by default and after escape processing is turned back on. I broke the production code one mutation at a time and confirmed that each new test can fail.

I removed the `{d}` insert from `StatementTest.escapeProcessing` and the `Statement.addBatch` half of `BatchExecuteTest.testBatchEscapeProcessing`, because the new default cases cover the same paths. Running the batch half under `BatchExecuteTest`'s `reWriteBatchedInserts` and binary-mode parameters added no coverage: `PgStatement.transformQueriesAndParameters` does nothing, and a statement without parameters has nothing to send in binary.

**Scope.** `PreparedStatement` and `CallableStatement` are not covered: their cache keys always escape, and JDBC says `setEscapeProcessing` has no effect on a prepared statement.
