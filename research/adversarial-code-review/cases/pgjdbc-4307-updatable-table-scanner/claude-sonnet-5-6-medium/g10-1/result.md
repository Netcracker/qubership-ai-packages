# Review: fix: skip sub-query FROM when resolving the updatable table

Result: REQUEST_CHANGES (9 major, 4 minor, 2 nit)
Revision: 3a699d57d957ca0c2b86e619d001a8763a130027...88ea54facd0e7e800ce9761eb5767f4963349d54
Not checked:
- `updateRow()`, the primary-key lookup and the added tests in `UpdateableResultTest` were not run, because there was no PostgreSQL server. Table-name resolution was checked by running the scanning code on its own.
- Which example queries PostgreSQL accepts, and how it splits them into tokens, rests on the reviewers' knowledge. Neither a server nor the PostgreSQL documentation was available.
- The text of issue #3463 was not available, so whether the change closes it was judged from the commit message alone.

The change skips a sub-query's `FROM` as intended, but several queries that could be updated before now resolve to no table or the wrong one (F1, F3, F4, F5, F6).

The result line counts only defects attributed to this change. Three more findings (F7, F8, F19) predate it but are small enough to fix here. F17 and F18 are counted as this change's, but **their main examples already resolved the same way before it**. Only the variants that start with a parenthesis or a `WITH` clause are new.

## Main problems

1. **`PgResultSet` has its own SQL lexer that departs from the backend's rules (major).** The table scan and name reader don't take token boundaries from one place in `core/Parser`. Reusing `Parser` as it stands would not be enough, because it has some of the same gaps. F16 carries the fix. Findings F1, F2, F6, F8, F12, F16, F19.
2. **Parenthesis depth and spelling alone decide which `FROM` names the table (major).** The statement's structure is ignored: its kind, set operators, joins, `WITH` clause and `SELECT` list. Findings F3, F4, F5, F7, F17, F18.

## Findings

- **F1 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155`: Backslash escapes are ignored, so `\'` in an `E''` literal (or in any literal with `standard_conforming_strings=off`) hides the real `FROM`.
- **F2 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192`: Tagged dollar quotes such as `$q$...$q$` are never recognized, because the closing `$` of the tag is consumed as an identifier character.
- **F3 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: A `SELECT` wrapped in parentheses is no longer updatable.
- **F4 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: A query over a CTE now resolves to the CTE's name. It stops being updatable, or writes to a real table that the CTE shadows.
- **F5 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: A column written as `m.from` is taken as the `FROM` clause.
- **F6 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201`: A `--` comment ended by a bare carriage return swallows the rest of the query, including `FROM`.
- **F7 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: The `FROM` in `IS [NOT] DISTINCT FROM`, or the label in `AS from`, is taken as the table's `FROM`.
- **F8 major, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125`: The table name is cut only at whitespace, so `updateable/* c */`, `public . updateable`, `updateable*` and `ONLY (updateable)` resolve wrongly.
- **F16 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081`: The new scan adds a second SQL lexer that disagrees with the backend; take token boundaries from one place in `core/Parser`.
- **F17 major** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: A set-operation or join query is treated as backed by one table, so `updateRow()` can change a row that did not supply the data.
- **F18 major, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2097`: In `UPDATE ... FROM ... RETURNING` and `INSERT ... SELECT ... RETURNING`, the source table is taken as the updatable table.
- **F9 minor, medium confidence** (commit message): Its example could not have issued an `UPDATE` against `second`, because the old code fails earlier, in the primary-key lookup.
- **F10 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081`: No test covers skipping comments, dollar quotes, a `from` inside a literal, or a CTE body, although the commit message claims all of these are handled.
- **F11 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109`: No test or commit message covers the new handling of comments before the table name, or of quoted names with spaces.
- **F12 minor** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245`: The identifier test is narrower than PostgreSQL's, so the tail of an identifier can be read as `FROM`.
- **F19 minor, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2242`: Form feed and vertical tab are not treated as whitespace, so they become part of the table name.
- **F13 nit, medium confidence** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075`: `findTableName` has no doc comment about the depth-zero rule or that it sets `onlyTable`.
- **F14 nit** `pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:181`: The three parenthesis tests repeat one body, and the sub-query test doesn't use the new `assertUpdateableName` helper.

## Older than this change

- **F15 nit, pre-existing** `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071`: `singleTable` is only ever set to `true`, so the branch that checks it is unreachable. Follow-up issue: not filed.

This is a local review, so there is no tracker to file F15 in.

## Notes on the run

- A search for related sites also reproduced defects in `Parser` code that this change neither edits nor calls from the new scan. They are left out of the findings and may be worth separate issues:
  - `/*/` is read as a complete comment.
  - `E''` escape handling is lost after `''` or a continued line.
  - Java identifier rules can hide a `?`.
  - The `{call}` scanner ignores comments and quoting.
  - A `}` inside a literal can end an `{oj}` or `{escape}` block.
- Coverage measurement ran, but without a server no test reached any of the 108 changed executable lines.
- The permission system denied a command for two of the reviewers. Each then ran its check another way, inside the review directory.
- Nothing was published and the checkout is unchanged. The review's temporary worktrees are removed.

Files are in `/var/tmp/eval-247/tmp/tmp.xHcU4LFkl0/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/`:
- Full details, with reproducers, proposed fixes and acceptance tests: `/var/tmp/eval-247/tmp/tmp.xHcU4LFkl0/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/ledger.md`
- Machine-readable result: `/var/tmp/eval-247/tmp/tmp.xHcU4LFkl0/cache/adversarial-code-review/local-repo-88ea54fa/round-1-88ea54fa/review.json`
