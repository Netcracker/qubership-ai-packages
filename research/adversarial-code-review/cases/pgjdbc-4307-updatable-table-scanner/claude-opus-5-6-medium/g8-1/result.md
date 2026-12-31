# Review: fix: skip sub-query FROM when resolving the updatable table

Result: REQUEST_CHANGES (7 major, 3 minor, 1 nit)
Revision: `3a699d57d957ca0c2b86e619d001a8763a130027...88ea54facd0e7e800ce9761eb5767f4963349d54`
Not checked: without a PostgreSQL server, the four new tests were not run, and no update, delete, or refresh was made against a database. The table the scanner picks was checked by running its code on the queries alone.

The commit finds the right table for its own example. F1–F6 are queries whose table was found correctly before this commit and no longer is. F13 can make an update or delete hit the wrong row without an error.

## Main problems

1. **The table is chosen by the position of a `FROM` keyword (major):** `findTableName` takes the first `FROM` at parenthesis depth zero as the clause that names the table. It does not check which table the result columns come from. F1 carries the fix: use the table OIDs the server reports for the columns, or a narrower stopgap. Findings F1, F4, F5, F7.
2. **The new scanner ends literals and comments by different rules than the driver's lexer (major):** `PgResultSet` now has its own copy of rules that `org.postgresql.core.Parser` already implements, and the copy departs from the server's rules. Findings F2, F3, F6, F22.

## Findings

Unless another file is named, locations are in `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java`.

- **F1 major** `PgResultSet.java:2096`: A query wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, no longer gives an updatable result set.
- **F2 major** `PgResultSet.java:2155`: A backslash-escaped quote in a string literal, such as `E'it\'s'`, hides the real `FROM` and makes an updatable result set fail.
- **F3 major** `PgResultSet.java:2192`: A dollar-quoted string with a tag, such as `$q$ ( $q$`, is never skipped, although `$$ ( $$` is. The ledger has a one-line fix.
- **F4 major** `PgResultSet.java:2096`: A column referenced as `m.from`, or an alias written `as from`, is now taken for the `FROM` clause.
- **F5 major** `PgResultSet.java:2098`: A result set that reads one table through a CTE stops being updatable, and the commit message does not say so.
- **F6 major** `PgResultSet.java:2201`: A `--` comment that ends in a lone carriage return hides the `FROM` after it. The ledger has a one-line fix.
- **F7 major, pre-existing** `PgResultSet.java:2098`: `IS DISTINCT FROM` in the select list still resolves the wrong table.
- **F8 major, pre-existing** `PgResultSet.java:2130`: A comment directly after the table name still becomes part of the name, although comments before it are now skipped. The ledger has a one-line fix.
- **F13 major** `PgResultSet.java:1910`, outside the diff: A sub-query column labelled like the key, such as `(select max(id1) from second) as id`, is now used as the row's key, so `updateRow()` and `deleteRow()` change the wrong row. The old code rejected this query.
- **F10 minor** `PgResultSet.java:2081`: No test covers the comment, dollar-quote, and CTE cases that the commit message claims, nor escape strings and quoted table names.
- **F11 minor** (commit message): It says the quoted query issued an UPDATE against `second`, but that query failed with the missing-key error before any UPDATE.
- **F22 minor** `PgResultSet.java:2246`: An unquoted name with a combining mark or an emoji before `$$` hides the real `FROM`.
- **F12 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:216`: Three added tests repeat the same insert, update, and check, and differ only in the row id and the query.

## Older than this change

These do not affect the result, and no follow-up issue is filed for any of them. This is a local review, so there is no tracker to file them in.

In `PgResultSet.java`:
- **F9 major, pre-existing, medium confidence** line 1514: `refreshRow()` fails on a result set with a computed column, such as the sub-query this change makes updatable, and reads the wrong table for a joined column.
- **F14 major, pre-existing** line 2073: The source table of a result column is decided in 16 places. The 10 that go by SQL text, a name, or a label instead of the server's table OID can get it wrong.
- **F15 major, pre-existing** line 3954: Updating a column of a joined table writes to the column of the same name in the resolved table.
- **F16 major, pre-existing** line 2353: After `updateRow()`, the new value is stored in the column whose label matches. An aliased column therefore fails after the UPDATE, or another column is overwritten.
- **F23 minor, pre-existing** line 2123: Only a bare name ended by whitespace is read correctly after `FROM`; `(select ...) t`, `only (updateable)`, and `public . updateable` give a wrong table.

In `pgjdbc/src/main/java/org/postgresql/core/Parser.java`:
- **F17 major, pre-existing** line 432: Where a literal or comment ends is decided at 22 places in `Parser` and `PgResultSet`, 13 of them wrong, and no shared method gets every form right.
- **F18 major, pre-existing** line 439: `parseSingleQuotes` forgets the `E` prefix after a doubled quote or a line break, so `E'it''s \'x'` is rejected as unterminated.
- **F19 major, pre-existing** line 561: `parseBlockComment` takes `/*/` for a complete comment, so the rest of `/*/ don't */` is read as SQL.
- **F20 major, pre-existing** line 1438: A `}` inside a literal or comment ends a JDBC escape, so `{escape '}'}` is rejected as an unterminated string.
- **F21 major, pre-existing** line 1188: `{call ...}` with a quote, `}`, or `;` inside an escape string, dollar-quoted string, or comment is rejected as malformed.
- **F24 minor, pre-existing** line 506: `parseDollarQuotes` does not recognize a tag with a character outside Java identifiers, such as `$😀$`.
- **F25 minor, pre-existing** line 1450: A comment that holds `(` between the function name and its arguments breaks a `{fn ...}` escape.
- **F26 minor, pre-existing** line 1477: A comment that holds `}` after the arguments of a `{fn ...}` escape leaves the closing `}` in the SQL.
- **F27 minor, pre-existing** line 1273: In `{? = call ...}`, a `(` in a comment before the function's own parenthesis receives the return parameter.

## Needed to complete the review

- **Does the server accept the queries behind these findings?** There was no PostgreSQL server, so this is inferred, including for an unquoted `m.from` (F4). If the server rejects `m.from`, that part of F4 falls away. The new tests and the final `updateRow()` results are also unconfirmed.
- **Does the commit fully resolve issue #3463?** Its text was not readable, so the change was not checked against the original report.

The problems, evidence, reproducers, proposed fixes, and retest conditions are in the ledger:

- `/var/tmp/eval-247/tmp/tmp.XXOVebQksB/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/review.json`
- `/var/tmp/eval-247/tmp/tmp.XXOVebQksB/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/ledger.md`
