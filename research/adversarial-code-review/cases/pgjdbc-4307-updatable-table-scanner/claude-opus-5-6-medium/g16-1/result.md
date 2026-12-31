# Review: fix: skip sub-query FROM when resolving the updatable table

Result: REQUEST_CHANGES (8 major, 8 minor, 1 nit)
Revision: `3a699d57d957ca0c2b86e619d001a8763a130027...88ea54facd0e7e800ce9761eb5767f4963349d54`
Not checked:
- **Versions:** probe queries ran on PostgreSQL 17 with one JDK, and the test suite on PostgreSQL 19. Older servers and Java 8 were not run.
- **Not run:** further probe queries were not permitted, so some outcomes come from reading the code. The ledger marks them as inference. They include the silent write to another table in F5, and F20.

The scalar sub-query case from the commit message is fixed: its new test fails at the base and passes here. The full suite passes (9,745 tests, 0 failed, 90 skipped). However, several queries that were updatable before this change no longer are, and one case can now write to the wrong table.

## Main problems

1. **The scan ends literals, dollar quotes, comments and names where the server does not (major).** The change writes its own lexing rules in `PgResultSet` instead of following those in `Parser`, and they differ from the server's. F18 carries the fix. Findings F1, F4, F7, F8, F17, F18, F22, F23.
2. **A `from` at parenthesis depth zero is not always the FROM clause that names the table (major).** `parseQuery` works out the table from the query text, not from the table the server reports for the result's columns. F19 carries the fix and offers a smaller stopgap. Findings F2, F3, F5, F6, F19, F20.
3. **The new tests repeat one shape and leave most of the claimed rule unchecked (minor).** They cover parentheses inside quotes, but not the other contexts the commit message names. Findings F10–F15.

## Findings

Line numbers without a file name are in `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java`.

- **F1 major** `:2155`: The scan ends a string literal at a backslash-escaped quote. `E'it\'s'` makes a query non-updatable, and a `from` inside such a literal can choose the table that `updateRow()` writes to.
- **F2 major** `:2090`: A query wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, is no longer updatable, because its own FROM is at depth 1.
- **F3 major** `:2096`: A column or alias named `from` is now taken for the FROM keyword, so `select t.id, t.name, t.from, ... from updateable t` is no longer updatable.
- **F4 major** `:2192`: Tagged dollar quotes such as `$q$...$q$` are never recognized, so their body is scanned as SQL.
- **F5 major** `:2098`: `updateRow()` and `deleteRow()` on a query over a CTE that has the name of a real table now write silently to that table, which the query never read. With any other CTE name, the query was updatable and now throws.
- **F6 major, pre-existing** `:2098`: `IS DISTINCT FROM` in the select list is still taken for the FROM clause, so its operand becomes the table name.
- **F18 major** `:2241`: The change adds 13 rules of its own for where a token ends, beside the driver's rules in `Parser`, and 7 of the 13 differ from PostgreSQL.
- **F19 major, medium confidence** `:2071`: The table to update is still worked out from the query text. That names a wrong table or none for several kinds of valid query, while the server reports the table of each column.
- **F20 major** `:2109`: `select id, name from(select id, name from updateable where id = 1) t`, with no space after the outer `from`, was updatable and now throws "No eligible primary or unique key found".
- **F7 minor** `:2201`: A `--` comment ended by a lone carriage return swallows the rest of the query, including its FROM.
- **F8 minor, pre-existing** `:2130`: The table name ends only at whitespace, so `from updateable/* c */ where id = 1` and `from public . updateable` are not updatable.
- **F9 minor** (commit message): It says `updateRow()` issued UPDATE against the wrong table for the example query, but that query fails before any UPDATE is built.
- **F10 minor** `:2081`: No test's query has a comment or a dollar-quoted string, two of the four contexts the commit message says the scan skips.
- **F11 minor** `:2090`: No test closes an inner parenthesis before a sub-query's FROM, so counting `(` as `depth--` passes the whole suite.
- **F12 minor** `:2096`: No test covers a FROM inside a CTE body, which the commit message says is ignored.
- **F13 minor** `:2101`: No test covers a query whose only FROM is inside a sub-query, which must be refused.
- **F14 minor** `:2133`: No test has a quoted table name after FROM, so the new handling of names with a space is unchecked.
- **F15 minor** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:180`: Three new tests repeat one body and differ only in the query and the row id; make them rows of one parameterized test.
- **F17 nit, pre-existing** `:2119`: `from only (updateable)` resolves to a table named `(updateable)`, so the result set is not updatable.
- **F22 nit** `:2245`: The scan ends an identifier or dollar-quote tag at a non-ASCII character that is not a letter, where PostgreSQL continues it. The alias `x→from` is therefore taken for the FROM keyword.
- **F23 nit, pre-existing** `:2242`: The scan does not treat a form feed as whitespace, so one next to the table name becomes part of the name.

## Older than this change

These do not count towards the result.

- **F16 major, medium confidence, pre-existing** `:2071`: A `UNION ALL` of two tables passes as a single-table query, so `deleteRow()` on a row of the second table deletes the row with the same key from the first. Follow-up issue: not filed.
- **F21 major, medium confidence, pre-existing** `:2096`: For `INSERT ... SELECT ... RETURNING`, the source table's FROM is taken, so `updateRow()` and `deleteRow()` can write to the table the rows were copied from. Follow-up issue: not filed.
- **F24 nit, medium confidence, pre-existing** `:2056`: An unquoted table name with a non-ASCII capital, such as `ÉTÉ`, is lowercased differently from the server, so its key is not found. Follow-up issue: not filed.

This is a local review, so there is no tracker to file these three in.

## Needed to complete the review

- Issue #3463 could not be read, so the change was checked against the commit message only. The issue may name queries the fix has to handle.

## Left on this machine

- **Container:** `review-88ea54fa-group1` was created but never started. The call that would have removed it was refused, so I left it. To remove it, run `docker rm -v review-88ea54fa-group1`.
- **Checkout:** it is unchanged, the review's worktrees are removed, and nothing was published.

Files are in `/var/tmp/eval-247/tmp/tmp.IR1Msbitzd/cache/adversarial-code-review/local-repo-HEAD-88ea54fa/round-1-88ea54fa/`:
- `review.json`
- `ledger.md` (evidence, proposed fixes and acceptance checks for every finding)
