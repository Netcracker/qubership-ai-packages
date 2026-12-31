# Review: fix: skip sub-query FROM when resolving the updatable table

Result: REQUEST_CHANGES (6 major, 9 minor, 1 nit)
Revision: 3a699d57d957ca0c2b86e619d001a8763a130027...88ea54facd0e7e800ce9761eb5767f4963349d54
Not checked: The added tests were not run against the code before this change, because the permission system denied that run; whether each of them fails without the fix is judged from the code alone.

The result line counts only defects this change causes. The list below also has three older ones that are worth fixing here.

The sub-query case in the commit message is handled, but the change breaks some queries that were updatable before. It also makes at least one query, over a CTE (`WITH` clause), write silently to the wrong table. The full test run at the head had no failures (9745 tests, 77 skipped), but it executes only 66 of the 108 changed lines the coverage tool counts.

## Main problems

1. **The table to update is guessed from a `from` word in the query text** (major): the driver should take it from where the result columns come from. Findings F1, F3, F4, F5, F6.
2. **The new scanner's lexical rules differ from the server's** (major): `PgResultSet` has its own lexer instead of one tokenizer shared with `Parser`. Findings F2, F7, F8, F16, F23, F25.
3. **The added tests reach only a small part of the scanner** (minor): they use one level of parentheses, with no comments, dollar quotes or CTEs. Findings F9–F15.

## Findings

- **F1 major** `PgResultSet.java:2096`: The table is guessed from the query text, so a query over a CTE that shadows a table name now makes `updateRow()` write, without an error, to a table the row was not read from.
- **F2 major** `PgResultSet.java:2085`: The scanner ignores backslash escapes, so a query with `E'it\'s'` before `FROM` now fails with "ResultSet is not updateable".
- **F3 major** `PgResultSet.java:2098`: A `SELECT` wrapped in parentheses is no longer updatable.
- **F4 major** `PgResultSet.java:2098`: A query that selects from a CTE is no longer updatable, and the commit message does not say so.
- **F5 major, pre-existing** `PgResultSet.java:2098`: The `FROM` in `IS DISTINCT FROM` is taken as the FROM clause, so `updateRow()` can silently write to another table.
- **F8 major, pre-existing** `PgResultSet.java:2109`: The table name is read up to the first whitespace, so `from public . updateable` writes to a table named `public`, and `only (t)`, `t*` or `t/* c */` fail.
- **F16 major** `PgResultSet.java:2245`: Some non-ASCII characters are not treated as part of an identifier, so `x€from` is seen as `FROM` and a `$°$` quote is not recognized.
- **F23 major** `PgResultSet.java:2079`: The change adds a second SQL lexer whose rules differ from the server's, so literals, comments, identifiers and table references end in the wrong places.
- **F6 minor** `PgResultSet.java:2098`: A column label, as in `name as from`, is now taken as the FROM clause, so `updateRow()` fails.
- **F7 minor** `PgResultSet.java:2201`: A `--` comment ended by a lone carriage return swallows the rest of the query.
- **F9 minor** `PgResultSet.java:2090`: No test has parentheses inside a sub-query before its `FROM`, so breaking the depth count leaves every test green.
- **F10 minor** `PgResultSet.java:2097`: No test covers the claimed case of a `FROM` inside a CTE body.
- **F11 minor** `PgResultSet.java:2081`: No test executes the comment skipping.
- **F12 minor** `PgResultSet.java:2087`: No test executes the dollar-quote handling.
- **F13 minor** `PgResultSet.java:2133`: No test covers a quoted table name that contains a space.
- **F14 minor** `PgResultSet.java:2106`: No test covers a query whose only `FROM` is inside a sub-query.
- **F15 minor** `PgResultSet.java:2249`: No test covers `from` joined to a name by `_` or `$`, or a newline or tab around `FROM`.
- **F25 minor, pre-existing** `PgResultSet.java:2242`: Form feed and vertical tab are not treated as whitespace, so a table name next to one is read with it and `updateRow()` fails.
- **F18 nit** `UpdateableResultTest.java:167`: The first new test repeats inline what `assertUpdateableName` does; call the helper.

## Older than this change

None of these has a follow-up issue.

- **F19 major, pre-existing** `PgResultSet.java:2070`: With `preferQueryMode=simple` or `extendedForPrepared`, the second result of a multi-statement query takes the first statement's table, so `updateRow()` silently writes to the wrong one.
- **F20 major, pre-existing** `PgResultSet.java:2056`: An unquoted name such as `Ünit` is lower-cased to `ünit` for the key lookup, so `updateRow()` can change several rows.
- **F21 major, pre-existing** `Parser.java:557`: A block comment is treated as closed at `/*/`, so valid statements are rejected or get extra parameters.
- **F22 major, pre-existing** `Parser.java:1164`: Valid `{call}` escapes with comments, dollar quotes or `E''` strings can fail as malformed.
- **F24 minor, pre-existing** `Parser.java:431`: An `E''` literal continued on the next line loses its escape rules and can be rejected.
- **F26 minor, pre-existing** `Parser.java:1428`: A `}` inside a literal or comment ends an `{oj}` or `{escape}` escape.
- **F17 nit, pre-existing** `PgResultSet.java:2071`: `singleTable` is always true where it is read.
- **F27 nit, pre-existing** `Parser.java:937`: Identifier characters follow Java's rules, not the server's.
- **F28 nit, pre-existing** `Parser.java:892`: `Parser.isSpace` omits vertical tab.
- **F29 nit, pre-existing** `Parser.java:1463`: `{fn}` escape parsing does not skip comments.

This is a local review, so there is no tracker to file follow-up issues in.

## Suggested direction

F1's fix is the one to weigh first: take the table from the table OID in the result's row description, not from the SQL text. That also resolves F4, F5, F19 and F20. `ONLY` would still have to be read from the text, and a `UNION` would be rejected as not updatable.

## How far the findings were checked

The reviewers reproduced the main behaviour failures against a live PostgreSQL server, though not every input listed was run. The first verification pass was denied its probe and checked by reading the code. The final merge pass ran the main claims from the follow-up search for related sites.

Files are in `/var/tmp/eval-247/tmp/tmp.Rgfr2Pi2mM/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/`:
- `review.json`
- `ledger.md`: each finding with its evidence, proposed fix and acceptance check
