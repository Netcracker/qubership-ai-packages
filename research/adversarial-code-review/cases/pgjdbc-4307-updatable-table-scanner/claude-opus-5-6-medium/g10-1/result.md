# Review: fix: skip sub-query FROM when resolving the updatable table

Result: REQUEST_CHANGES (7 major, 6 minor, 1 nit)
Revision: `3a699d57d957ca0c2b86e619d001a8763a130027...88ea54facd0e7e800ce9761eb5767f4963349d54`

Not checked:
- **Nothing ran against a PostgreSQL server.** The four new tests did not run. What `updateRow()`, `updateString()` and `refreshRow()` do on the queries below comes from reading the code.
- **Only some queries were run through both the old and new table lookup.** The rest, including those in F15–F17 and F20, were read from the code. Three further probes of the lookup were denied permission and were not retried.

The fix handles the sub-query in its own example. However, several kinds of query that were updatable before no longer are, and in some cases an update can now reach the wrong row or table (F5, F15).

## Main problems

1. **The table is chosen from the query text instead of the result's columns** (major): neither the text nor a column label shows which table a result column comes from. F1 carries the fix: use the table OIDs of the result's fields. Findings F1, F4, F5, F7, F15.
2. **A second SQL lexer that differs from `Parser`** (major): `PgResultSet` gets its own rules for where literals, dollar quotes and comments end. F2 carries the fix: one shared method in `Parser`. Findings F2, F3, F9.

## Findings

`PgResultSet.java` is in `pgjdbc/src/main/java/org/postgresql/jdbc/`, and `UpdateableResultTest.java` is in `pgjdbc/src/test/java/org/postgresql/test/jdbc2/`.

- **F1 major** `PgResultSet.java:2098`: A query wrapped in parentheses is no longer updatable, because only a `FROM` at parenthesis depth zero counts.
- **F2 major** `PgResultSet.java:2155`: The scanner ends a string at a backslash-escaped quote, so a query with `E'it\'s'` before `FROM` is no longer updatable.
- **F3 major** `PgResultSet.java:2192`: Dollar quotes with a tag are never recognized, so a parenthesis or quote inside `$t$ ... $t$` hides the real `FROM`.
- **F4 major, medium confidence** `PgResultSet.java:2098`: A column named `from`, as in `t.from` or `name as from,`, is now taken for the keyword.
- **F5 major, medium confidence** `PgResultSet.java:2098`: Result sets that read their table through a CTE stop being updatable, or update a real table that has the CTE's name. The commit message does not say so.
- **F6 major** `PgResultSet.java:2081`: No test covers a parenthesis in a comment or dollar-quoted string, or a `FROM` in a CTE body, although the commit message claims all three.
- **F7 major, pre-existing** `PgResultSet.java:2098`: `IS DISTINCT FROM` in the select list is still taken as the `FROM` clause, so the table resolves to the compared operand.
- **F15 major, medium confidence** `PgResultSet.java:1910`: Any result column labeled like the key is accepted as the key, so an update can hit another row. `select (select max(id1) from second) as id, name from updateable` used to throw, and this change makes it updatable.
- **F8 minor** `PgResultSet.java:2125`: The change also alters the resolved table for a `FROM` inside a string literal, a quoted name with a space, and a comment after `FROM`. Neither a test nor the commit message covers them.
- **F9 minor** `PgResultSet.java:2201`: A line comment that ends with a lone carriage return hides the `FROM` after it.
- **F10 minor, pre-existing** `PgResultSet.java:2125`: `from updateable/* c */`, `from only (updateable)` and `from public . updateable` give a wrong table name.
- **F11 minor** (commit message): It says `updateRow()` issued an UPDATE against `second` for its example query. With the test tables, that query fails earlier, in `updateString()`.
- **F12 minor** `PgResultSet.java:2075`: `findTableName` has no comment saying which `FROM` it accepts, or that it also sets `onlyTable`.
- **F13 minor** `UpdateableResultTest.java:180`: The three parenthesis tests repeat one body and could be one parameterized test.
- **F14 nit** `UpdateableResultTest.java:167`: The sub-query test writes out a check that the new helper `assertUpdateableName` already makes.

## Older than this change

No follow-up issue is filed for any of these. The review target is a local clone, so there is no tracker to file in. `Parser.java` and `CachedQueryCreateAction.java` are in `pgjdbc/src/main/java/org/postgresql/core/`.

- **F16 major, medium confidence, pre-existing** `PgResultSet.java:3946`: Updating a joined table's column writes to the resolved table instead.
- **F17 major, medium confidence, pre-existing** `CachedQueryCreateAction.java:56`: With `preferQueryMode` `simple` or `extendedForPrepared`, every result set of a multi-statement query resolves the first statement's table.
- **F18 major, pre-existing** `Parser.java:431`: A valid literal such as `E'a''b\'c'` is rejected as unterminated.
- **F19 major, pre-existing** `Parser.java:1164`: A quote in a comment, or a `;` or `}` in a dollar-quoted string, makes a valid `{call ...}` malformed.
- **F20 minor, medium confidence, pre-existing** `PgResultSet.java:1879`: A changed `search_path` can send the first update to another schema's table.
- **F21 minor, pre-existing** `Parser.java:554`: `/*/` is taken for a complete comment, so the rest of the comment is read as SQL.
- **F22 minor, pre-existing** `Parser.java:492`: Dollar-quote tags that PostgreSQL accepts, such as `$→$`, are rejected.
- **F23 minor, pre-existing** `Parser.java:1253`: The out parameter can be inserted at a parenthesis inside a comment.
- **F24 minor, pre-existing** `Parser.java:1428`: `{escape '}'}` and similar clauses end at a `}` inside a literal.
- **F25 minor, pre-existing** `Parser.java:1463`: A parenthesis or `}` in a comment inside `{fn ...}` corrupts the generated SQL.

## Needed to complete the review

- **A run against a PostgreSQL server:** it would show what callers actually see on these queries, which could change severities.
- **The text of issue #3463:** if it also covers `IS DISTINCT FROM`, this change has to fix F7.

The ledger has the evidence, proposed fix and acceptance check for each finding. The checkout is unchanged, and the review's temporary worktrees are removed.

- `/var/tmp/eval-247/tmp/tmp.dCOO4KDFbI/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/review.json`
- `/var/tmp/eval-247/tmp/tmp.dCOO4KDFbI/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/ledger.md`
