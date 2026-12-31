# Review ledger: fix: skip sub-query FROM when resolving the updatable table

local:repo@88ea54fa · revision 88ea54facd0e7e800ce9761eb5767f4963349d54

Result: REQUEST_CHANGES (7 major, 3 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 265 lines (0%), scanned only: 0, shards/unread.md; no PostgreSQL server, so no test exercised the changed lines), change-description (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-1, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage and mutation ran, but without a PostgreSQL server no test reached the changed lines (0 of 108 lines)), family-sweep (FAM1 (source table of the result): root cause F14; FAM2 (end of a literal or comment): root cause F17); skipped: problem-fit (a bug fix with no claimed speed, memory, capacity or usability benefit), result-fidelity (the change selects the table to update and computes no value users read as a result), concurrency-lifecycle (no threads, locks, shared state or resource ownership changed), reliability (no timeout, retry, limit or resumption changed), formats (no hand-written format changed), helm-charts (no Helm chart changed), comments (no comment changed, none stands above changed code, and no new member is public), naive-reader (no doc comment or output text changed), agent-instructions (no instruction or decision record changed); failed: none
Not checked: Without a PostgreSQL server, the four new tests were not run, and no update, delete, or refresh was made against a database; the table that the scanner picks was checked by running its code on the queries alone

## Class C1: The table is chosen by the position of a FROM keyword

Root cause: `findTableName` takes the first `FROM` at parenthesis depth zero for the clause that names the source table, instead of determining the table the result columns come from. F1 carries the fix.

### F1 major: A query wrapped in parentheses, such as `(select id, name from updateable where id = 1)`, no longer gives an updatable result set (correctness, compatibility, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2102` · Confidence: high

- Problem: Its own `FROM` is at depth one, so the scanner takes it for one of a sub-query and finds no table. Every update call then throws.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `(select id, name from updateable where id = 1)`, `(select id, name from updateable order by id) limit 1`, and the first query in doubled parentheses give `updateable` at the base and null at the head.
  - fact: The condition is `depth == 0 && "from".equalsIgnoreCase(...)` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098), with `depth` counted from the start of the statement.
  - fact: `isUpdateable()` returns false for a null `tableName` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1856), and `checkUpdateable()` then throws "ResultSet is not updateable." (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3531).
  - fact: `Field.getTableOid()` (pgjdbc/src/main/java/org/postgresql/core/Field.java) holds the source table that the server reports for each result column, zero where there is none. `PgResultSetMetaData.getBaseColumnName` already relies on it (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:163).
  - fact: The stopgap below, added to the same standalone class, gives the right table for every query named in F1, F4, and F7, and for the queries of the four new tests. Without counting quoted text as the preceding token, `name as "weird(col" from updateable` gives null.
  - fact: The key column and the updated column are matched by name as well (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1911, 3954), so a right table alone does not make every update safe. F13 covers what this change adds to that.
  - inference: The table OIDs were not tried against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "(select id, name from updateable where id = 1)");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: ResultSet is not updateable. ...
  // expected: accepted, as before the change
  ```

- Proposed solution: `findTableName` decides which table the result comes from by the position of a keyword. It should decide that from the table OIDs of the result columns, and read the SQL only to detect `ONLY`. Where the columns come from several tables, the change has to choose one; the old code took the first after `FROM`.
  
  If that is too large for this change, a stopgap is to accept a `FROM` only where it is the clause keyword of the outermost `SELECT`: at the parenthesis depth of the statement's first word, not a name (after `.` or `AS`), and not the end of `IS [NOT] DISTINCT FROM`. The preceding token has to be tracked across whitespace and comments, and a quoted name or literal counts as one. The table name then also has to end at `)`.
- Retest: `(select id, name from updateable where id = 1)`, the same query in doubled parentheses, `(select id, name from updateable)`, and `(select id, (select name1 from second where id1 = id), name from updateable where id = 1)` all resolve the table to `updateable`; at the reviewed head none finds a table.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F4 major: A column referenced as `m.from`, or an alias written `as from`, is now taken for the `FROM` clause (correctness, compatibility, least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2096-2101` · Confidence: high

- Problem: Updates that worked before now fail with "No eligible primary or unique key found for table ,." With `m.from sender`, the update goes to a table called `sender` if one exists and its key columns are in the result.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. Base against head: `select m.id, m.from, m.subject from messages m` gives `messages` against `,`; `select m.id, m.from sender from messages m` gives `messages` against `sender`; `select id as from, name from updateable` gives `updateable` against `,`.
  - fact: The old loop compared whole whitespace-separated tokens, so `m.from,` did not match. The new one compares each identifier and does not look at the token before it.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." when the resolved name has no usable key (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948).
  - inference: PostgreSQL's grammar takes a `ColLabel`, which includes reserved words, after a dot and after `AS`, so these queries are valid for a column created as `"from"`. Not run against a server.
- Reproducer:

  ```java
  // create table messages (id int primary key, "from" text, subject text)
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select m.id, m.from, m.subject from messages m");
  rs.next();
  rs.updateString("subject", "updated");
  // current:  PSQLException: No eligible primary or unique key found for table ,.
  // expected: accepted, as before the change
  ```

- Proposed solution: The fix or the stopgap of F1 covers this. If F1 is deferred, the word scan has to come out of this change as well, since it breaks queries that the old token comparison resolved.
- Retest: `select m.id, m.from, m.subject from messages m`, `select m.id, m.from sender from messages m`, and `select m.id, m /* c */ . /* d */ from, m.subject from messages m` resolve the table to `messages`, and `select id as from, name from updateable` to `updateable`; at the reviewed head they give `,` or `sender`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F5 major: A result set that reads one table through a CTE stops being updatable, and the commit message does not say so (compatibility, change-description)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: An application that relies on it breaks on upgrade without a warning in the history or the release notes.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. The reproducer's query gives `updateable` at the base and `c` at the head. With two chained CTEs over the one table, the head gives the name of the second.
  - fact: The commit message says only: "a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." when the resolved name has no usable key (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948).
  - fact: CONTRIBUTING.md: "The footer should contain any information about **Breaking Changes**", and: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver".
  - inference: At the base the primary key `id` of `updateable` is in the result, so the update succeeded. The server passes a column's table OID through a CTE. Neither was run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "with c as (select id, name from updateable where id = 1) select id, name from c");
  rs.next();
  rs.updateString("name", "updated");
  // before the change: resolves to updateable, and updateRow() updates it
  // current: PSQLException: No eligible primary or unique key found for table c.
  ```

- Proposed solution: The table OIDs of F1 would keep these result sets updatable; its stopgap would not. If F1's full fix is deferred, the commit message has to state the break: which queries stop being updatable, the error they now get, and that they have to select from the table directly. Whether the release can carry that break is then for the maintainers to accept.
- Retest: Either the reproducer's query and the same query with two chained CTEs over the one table resolve to `updateable`, while `with c as (select id1 from second) select id, name from updateable` still does; or the commit message names CTE queries as no longer updatable, with the error and the replacement.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F7 major, pre-existing: `IS DISTINCT FROM` in the select list still resolves the wrong table (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: This is the symptom the change fixes for sub-queries: a `FROM` that does not introduce the table is used as if it did. The operator's `FROM` is at depth zero, so the depth check does not exclude it.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `select id, name, name is distinct from notes as changed from updateable` gives `notes` with both, and `is distinct from 'x'` and `is not distinct from 'x'` give `'x'` with both. In parentheses, `(name is distinct from 'x')`, the head gives `updateable`.
  - fact: The commit message says: "Only a FROM at parenthesis depth zero introduces the table", and does not mention this operator.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." when the resolved name has no usable key (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name, name is distinct from 'x' as changed from updateable");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: No eligible primary or unique key found for table 'x'.
  // expected: accepted
  ```

- Proposed solution: The fix or the stopgap of F1 covers this. If F1 is deferred, this is deferred with it.
- Retest: `select id, name, name is distinct from notes as changed from updateable`, and the same query with `is not distinct from 'x'`, resolve the table to `updateable`.
- Disposition: extend_scope
- Follow-up: not filed

## Class C2: The new scanner ends literals and comments by other rules than the driver's lexer

Root cause: `PgResultSet` holds its own copy of lexical rules that `org.postgresql.core.Parser` already implements, and the copy departs from the server's rules. F17, a follow-up, asks for one scan that both can use.

### F2 major: A backslash-escaped quote in a string literal, such as `E'it\'s'`, hides the real `FROM` and makes an updatable result set fail (correctness, compatibility, architecture, least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155-2170` · Confidence: high

- Problem: The scanner ends the literal at `\'` and takes the real closing quote for the start of a new one, which swallows the rest of the query. Plain literals are affected too when `standard_conforming_strings` is off.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `select id, name, E'it\'s' as note from updateable where id = 1` gives `updateable` at the base and null at the head. `E'\''`, and `'it\'s'` without a prefix, give the same pair.
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. With `E'\' from second where \''` as the literal, both give `second`.
  - fact: `skipQuoted` receives neither the `E` prefix nor the setting. `Parser.parseSingleQuotes(char[], int, boolean standardConformingStrings)` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:431) handles both.
  - fact: With `Parser.parseSingleQuotes` in place of `skipQuoted`, the standalone class resolves these queries, but `E'it''s \'x'` still gives null: the method returns at the first quote of a doubled pair, and the second call no longer sees the `E`.
  - fact: `select id, E'a'\n 'it\'s' as n, name from updateable`, a literal continued on the next line, also gives `updateable` at the base and null at the head.
  - fact: The other `Parser` methods are no drop-in replacement for the private copies: `Parser.parseBlockComment` ends the comment `/*/ don't ( */` at its third character, and `skipBlockComment` reads it correctly.
  - fact: `Parser.replaceProcessing` rejects `E'it''s \'x'` and the continued literal as unterminated before a result set exists, so these two reach `PgResultSet` only after `setEscapeProcessing(false)`.
  - fact: `isUpdateable()` returns false for a null `tableName` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1856), and `checkUpdateable()` then throws "ResultSet is not updateable." (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3531).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name, E'it\\'s' as note from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: ResultSet is not updateable. ...
  // expected: accepted, as before the change
  ```

- Proposed solution: Whether a backslash escapes depends on the `E` prefix and on `connection.getStandardConformingStrings()`. Decide it once per literal, by the rule of `Parser.parseSingleQuotes`, and keep the answer across a doubled quote and across a continuation after a line break. Calling that method again for each piece loses the prefix.
- Retest: `select id, name, E'it\'s' as note from updateable` resolves the table to `updateable`. So do `select id, E'it''s \'x' as note, name from updateable` and `select id, E'a'\n 'it\'s' as note, name from updateable`, with escape processing off on the statement, and `select id, 'it\'s' as note, name from updateable` with `standard_conforming_strings` off. At the reviewed head each finds no table. `select id, name, 'c:\' as note from updateable` still resolves with the setting on.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F3 major: A dollar-quoted string with a tag, such as `$q$ ( $q$`, is never skipped, although `$$ ( $$` is (least-surprise, tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192` · Confidence: high

- Problem: Its content is scanned as SQL, so a `(` or a single `'` in it hides the real `FROM`, and a query that was updatable before no longer is.
- Evidence:
  - fact: The loop accepts `$` through `isIdentifierPart` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2250) and so consumes the `$` that closes the tag. The check for `$` at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2195 then never holds, and the method returns -1 for every tag.
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `select id, $q$ ( $q$ as note, name from updateable where id = 1` and the same query with `$q$it's$q$` give `updateable` at the base and null at the head. With `$q$a from second $q$` both give `second`.
  - fact: The commit message says: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted".
  - fact: With the suggested line, the standalone class gives `updateable` for all of these.
  - fact: The suggested line covers tags of letters, digits, and `_`. A tag with a combining mark or an emoji also needs the character test of F22.
  - fact: `isUpdateable()` returns false for a null `tableName` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1856), and `checkUpdateable()` then throws "ResultSet is not updateable." (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3531).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, $q$ ( $q$ as note, name from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: ResultSet is not updateable. ...
  // expected: accepted, as before the change
  ```

- Suggestion:

  ```java
      while (j < length && sql.charAt(j) != '$' && isIdentifierPart(sql.charAt(j))) {
  ```

- Retest: `select id, $q$ ( $q$ as note, name from updateable where id = 1` resolves the table to `updateable`, and so do the same query with `$q$it's$q$`, with `$tag1$($tag1$`, and with `$q$a from second $q$`; at the reviewed head the last gives `second` and the others find no table.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F6 major: A `--` comment that ends in a lone carriage return hides the `FROM` after it (correctness, compatibility, least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` · Confidence: high

- Problem: The server and the driver's own lexer end the comment at `\r` too. In a query with CR-only line ends, the scanner skips to the end of the text and rejects a result set that was updatable before. `\r\n` is not affected.
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `select id, name -- c\rfrom updateable` gives `updateable` at the base and null at the head. With the suggested line it gives `updateable`.
  - fact: `Parser.parseLineComment` stops at `query[offset] == '\r' || query[offset] == '\n'` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:533).
  - fact: `isUpdateable()` returns false for a null `tableName` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1856), and `checkUpdateable()` then throws "ResultSet is not updateable." (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3531).
  - inference: The server's scan.l excludes both characters from a comment (`non_newline [^\n\r]`). Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name -- c\rfrom updateable");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: ResultSet is not updateable. ...
  // expected: accepted, as before the change
  ```

- Suggestion:

  ```java
      while (i < length && sql.charAt(i) != '\n' && sql.charAt(i) != '\r') {
  ```

- Retest: `select id, name -- c\rfrom updateable` and `select id, name from -- c\rupdateable` resolve the table to `updateable`; at the reviewed head neither finds a table.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F22 minor: An unquoted name with a combining mark or an emoji before `$$`, such as `cafe\u0301$$x`, hides the real `FROM` (compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2246-2250` · Confidence: high

- Problem: The scan stops the name at that character, reads `$$` as an opening quote, and skips the rest, so the result set is no longer updatable. The same character test decides which dollar-quote tags are recognized, so a tag such as `$\uD83D\uDE00$` stays unread even with the fix of F3.
- Evidence:
  - fact: Run without a server on the compiled `PgResultSet` of the head and the base: `select id, name, 1 as cafe\u0301$$x from updateable`, and the same with `caf\uD83D\uDE00$$x`, resolve to `updateable` at the base and to no table at the head. `caf\u00e9$$x` resolves with both.
  - fact: With the suggested lines and the line of F3, both queries resolve to `updateable`, and so do `( ` in a string with the tag `$q$`, `$e\u0301$`, or `$\uD83D\uDE00$`.
  - fact: `Character.isLetter` and `isLetterOrDigit` reject combining marks and surrogates. The comment in `Parser.isIdentifierStartChar` quotes the server's rule: `ident_cont     [A-Za-z\200-\377_0-9\$]` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:942).
  - inference: The server takes every non-ASCII character as part of a name. Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name, 1 as cafe\u0301$$x from updateable");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: ResultSet is not updateable. ...
  // expected: accepted, as before the change
  ```

- Suggestion:

  ```java
      return Character.isLetter(c) || c == '_' || c >= 0x80;
    }

    private static boolean isIdentifierPart(char c) {
      return Character.isLetterOrDigit(c) || c == '$' || c == '_' || c >= 0x80;
  ```

- Retest: `select id, name, 1 as cafe\u0301$$x from updateable` and the same query with `caf\uD83D\uDE00$$x` resolve the table to `updateable`. Once tagged dollar quotes are skipped at all, `select id, $\uD83D\uDE00$ ( $\uD83D\uDE00$ as n, name from updateable` does too. At the reviewed head each finds no table.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Findings without a class

### F8 major, pre-existing: A comment directly after the table name still becomes part of the name, although comments before it are now skipped (correctness, intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2130` · Confidence: high

- Problem: For `from updateable/* c */`, the update fails with "No eligible primary or unique key found for table updateable/*."
- Evidence:
  - fact: Run without a server: `findTableName` of the head and the token loop of the base's `parseQuery()`, each copied unchanged into a standalone class. `select id, name from updateable/* c */ where id = 1` gives `updateable/*`, and `select id, name from updateable-- c` followed by a newline gives `updateable--`, with both.
  - fact: `readTableReference` skips comments before the name (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2110), and `skipReferenceToken` ends the name only at whitespace.
  - fact: With the suggested line, the standalone class gives `updateable` for these queries and still gives `"a/*b--"` for a table quoted so.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." when the resolved name has no usable key (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name from updateable/* c */ where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: No eligible primary or unique key found for table updateable/*.
  // expected: accepted
  ```

- Suggestion:

  ```java
        if (isSqlWhitespace(c) || isLineCommentStart(sql, i) || isBlockCommentStart(sql, i)) {
  ```

- Retest: `from updateable/* c */ where id = 1`, `from updateable-- c` before a newline, and `from only updateable-- c` before a newline resolve the table to `updateable`; `from "a/*b--"` keeps its whole name.
- Disposition: extend_scope
- Follow-up: not filed

### F13 major: A sub-query column labelled like the key, such as `(select max(id1) from second) as id`, is now used as the row's key, so `updateRow()` and `deleteRow()` change the wrong row (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1910-1917` (outside the diff) · Confidence: high

- Problem: The key column is looked up by label only. The old code stopped at the table name for this query; now that the name is right, another row is changed or deleted without an error.
- Evidence:
  - fact: Run without a server: the compiled `PgResultSet` of the head and of the base over a stub connection that records each prepared statement, with the table OID of each result column set by hand. For the reproducer's query, with 7 as the value of the sub-query, the head sends `UPDATE updateable SET  "name" = ? WHERE "id" = ?` with key 7, and `DELETE FROM updateable where "id" = ?` with key 7. The base sends nothing and throws "No eligible primary or unique key found for table second)."
  - fact: The lookup is `int index = findColumnIndex(columnName);` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1911), over the column labels. `findColumnIndex("oid")` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1937) does the same for the OID fallback: for `select (select max(oid) from pg_type) as oid, relname from nokeys`, the head updates `nokeys` by the sub-query's value, and the base sends `UPDATE pg_type) SET ...`.
  - fact: The lookup is older than this change: `select id + 1 as id, name from updateable` updates by the computed value at the base too. New is that a query with a sub-query gets this far.
  - fact: With `fields[index - 1].getTableOid() != 0` added to the check at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1914, and the same at pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1940, these queries are rejected in the same run, and `select id, name, (select name1 from second where id1 = updateable.id) as other from updateable` and `select oid, relname from nokeys` still update by the right key.
  - inference: The server reports table OID 0 for a sub-query column, and may do so for the columns of a `UNION`, which the check would then reject as well. Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select (select max(id1) from second) as id, name from updateable");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current:  updates the row of updateable whose id is max(id1)
  // expected: PSQLException, as before the change, because the key is not selected
  ```

- Proposed solution: Accept a result column as a key column, or as the `oid` column, only if the server reports a source table for it: `getTableOid()` is not 0. Otherwise the result set is not updatable.
- Retest: `updateRow()` and `deleteRow()` on `select (select max(id1) from second) as id, name from updateable` are rejected. `select (select max(id1) from second) as id, id as key, name from updateable` is rejected or updates by the value of `key`, and `select (select max(oid) from pg_type) as oid, relname from nokeys`, on a table without a key, is rejected. At the reviewed head all three update by the sub-query's value.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F10 minor: No test covers the comment, dollar-quote, and CTE cases that the commit message claims, nor escape strings and quoted table names (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2089` · Confidence: high

- Problem: These branches can break unnoticed, and the one for tagged dollar quotes already is broken. The four new tests cover a select-list sub-query and a parenthesis in a plain literal or a quoted identifier.
- Evidence:
  - fact: Commit message: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted. Only a FROM at parenthesis depth zero introduces the table: a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: None of the queries of the new tests (pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:157, 186, 203, 221) contains `$`, `--`, `/*`, `with`, or a backslash.
  - fact: Run on a standalone copy of the head's scanner: with the comment branches, the `$` branch, or the quote handling in `skipReferenceToken` removed in turn, the queries of all four new tests still resolve to `updateable`.
- Reproducer:

  ```java
  // each query, then updateString("name", ...), updateRow(), and a check of the row
  "select id, -- from second (\n name from updateable where id = 1"
  "select id, /* /* */ from second ( */ name from updateable where id = 1"
  "select id, $$($$ as c, name from updateable where id = 1"
  "select id, $t$($t$ as c, name from updateable where id = 1"   // current: no table found
  "select id, E'it\\'s' as c, name from updateable where id = 1"  // current: no table found
  "with c as (select id1 from second) select id, name from updateable where id = 1"
  "select id, name from /* c */ updateable where id = 1"
  "select id, name from \"my table\" where id = 1"
  ```

- Proposed solution: Add one `updateRow()` case per construct. The tagged dollar quote and the escape string also need the scanner fixed (F3, F2).
- Retest: Tests update a row through a query with each of: a line comment, a nested block comment, a `$$` string, a tagged dollar-quoted string, an escape string, a CTE, a comment between `FROM` and the table, and a quoted table name with a space. Each fails when the scanner's handling of its construct is removed.

### F11 minor: The commit message says the quoted query issued an UPDATE against `second`, but that query failed with the missing-key error before any UPDATE (change-description)

no line · Confidence: high

- Problem: The two outcomes exclude each other, so a reader who has to judge whether their data was changed cannot tell which case they are in.
- Evidence:
  - fact: The commit message says: "updateRow() then issued UPDATE against the wrong table, and the primary-key lookup in isUpdateable() reported "No eligible primary or unique key found"".
  - fact: `second` is created with `id1 int primary key, name1 text` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:59), and the quoted query returns `id`, `name`, and `name1`. Without `id1` in the result, `isUpdateable()` throws (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1948).
  - inference: Every update method calls `checkUpdateable()` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3531) before it builds a statement, so this query sent no UPDATE. A sub-query on a table whose key columns are in the result would have sent one to that table.
- Proposed solution: Tie each outcome to its condition: the quoted query fails with the missing-key error, and a sub-query on a table whose key column names are in the result sends the UPDATE to that table.
- Retest: The commit message ties the missing-key error to the quoted query, and the UPDATE of the wrong table to a result that contains that table's key column names.

### F12 nit: Three added tests repeat the same insert, update, and check, and differ only in the row id and the query (simplicity, tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:216-231` · Confidence: high

- Problem: Each further SQL form would cost another copy of about 15 lines.
- Evidence:
  - fact: pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:181-195, 198-213, and 216-231 have the same statements apart from the id (10, 11, 12) and the query. `assertUpdateableName` (pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:233) already shares the last step.
- Proposed solution: Let one helper take the query and do the insert, the update, and the check. Keep one named test per query.
- Retest: The insert, update, and check sequence appears once, and each query is still its own named test.

## Older than this change

### F9 major, pre-existing: `refreshRow()` fails on a result set with a computed column, such as the scalar sub-query this change makes updatable, and reads the wrong table for a joined column (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1509-1514` (outside the diff) · Confidence: medium

- Problem: It selects a computed column by an empty name, `select "id", "name", "" from updateable where ...`, which the server rejects. A column of a joined table is refreshed, without an error, with the value of the column of the same name in the updated table.
- Evidence:
  - fact: `refreshRow()` appends `pgmd.getBaseColumnName(i)` for every column, and that method returns `""` when `field.getTableOid() == 0` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:163). The code is the same at the base, where a column such as `id + 1 as next` already reaches it.
  - fact: Run without a server: the compiled `PgResultSet` of the head and of the base over a stub connection that records each prepared statement, with the table OID of each result column set by hand. For the reproducer's query the head sends `select "id", "name", "" from updateable where "id" = ?`; the base rejects the query, but sends the same for `id + 1 as next`. For `select u.id, u.name, t.name from updateable u join third t on t.ref = u.id`, both send `select "id", "name", "name" from updateable where "id" = ?`.
  - inference: The server reports table OID 0 for a computed column and rejects a zero-length delimited identifier. Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name, (select name1 from second where id1 = id) as other from updateable where id = 1");
  rs.next();
  rs.refreshRow();
  // current:  PSQLException: zero-length delimited identifier
  // expected: id and name are refreshed
  ```

- Proposed solution: Refresh only the columns whose source is the updated table, and keep the current value of the others.
- Retest: `refreshRow()` succeeds and refreshes `name` on a result set with a scalar sub-query column, and on one with an expression column such as `id + 1 as next`. In `select u.id, u.name, t.name from updateable u join third t on t.ref = u.id`, the third column keeps the value of `third.name`, or the refresh is rejected.
- Disposition: follow_up
- Follow-up: not filed

### F14 major, pre-existing: The source table of a result column is decided in 16 places, and the 10 that go by SQL text, a name, or a label instead of the server's table OID can get it wrong (architecture, correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2065-2073` · Confidence: high

- Problem: A right table name alone does not make an update safe: the key, the updated column, and the refreshed column are each matched by name again. In a join or a `RETURNING` statement this changes the wrong row or table without an error.
- Evidence:
  - fact: Run without a server: the compiled `PgResultSet` of the head and of the base over a stub connection that records each prepared statement, with the table OID of each result column set by hand. Head and base send the same statements for the next three queries.
  - fact: `select t.id, u.name from updateable u join third t on t.ref = u.id` updates `updateable` by the `id` of `third`.
  - fact: `insert into updateable select id, name from third returning id, name`, and `update updateable u set name = t.name from third t where t.id = u.ref returning u.id, u.name`, resolve to `third`, and `updateRow()` sends `UPDATE third SET  "name" = ? WHERE "id" = ?`. The stopgap of F1 does not change that.
  - fact: `select a.id, b.id, b.name from updateable a join updateable b on b.parent = a.id` updates the row of `a` with the value meant for `b`. Both sides have the same table OID, so OIDs alone do not cover a table read twice.
  - fact: `Field.getTableOid()` and `Field.getPositionInTable()` hold the source the server reports for each column, and `PgResultSetMetaData` already looks up the schema, table, and column name from them (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:187).
  - fact: `PgResultSet.quotelessTableName("Über")` returns `über`: the code is `Character.toLowerCase(c)` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2056). For a qualified name the key lookup adds `AND n.nspname = ?` (pgjdbc/src/main/java/org/postgresql/jdbc/PgDatabaseMetaData.java:2536).
  - inference: PostgreSQL folds only ASCII letters of an unquoted name in a multibyte encoding, so a table created as `Über` is not found. `pg_temp` is an alias of a schema such as `pg_temp_3`, so `pg_temp.t` is not found either. Both result sets are rejected. Not run against a server.
  - inference: The server reports the target table's OID for `RETURNING` columns. Not run against a server.
- Proposed solution: Compute it once, in `isUpdateable()`: take the target table from the table OIDs of the result columns, and record for each result column whether it belongs to that table and which column it is. The key lookup by table OID, `updateValue`, `updateRowBuffer`, `refreshRow`, and the names in the generated SQL then all use that record. The SQL text is still needed for `ONLY`, and to refuse a query that reads the target table twice, which the OIDs cannot show.
  
  This change owes only its own part, which F1 and F13 ask for. The places today:
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075` (findTableName): wrong: takes the first `FROM` at depth zero
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071` (parseQuery): wrong: calls every query single-table
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109` (readTableReference): wrong: reads the name up to whitespace
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2030` (quotelessTableName): wrong: folds non-ASCII letters
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgDatabaseMetaData.java:2535` (getPrimaryUniqueKeys): wrong for `pg_temp`
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1911` (isUpdateable, key column): wrong: matches by label
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1937` (isUpdateable, `oid` column): wrong: matches by label
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3952` (updateValue): wrong: ignores the column's table
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2350` (updateRowBuffer): wrong: matches by label
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1513` (refreshRow): wrong: ignores the column's table
  - `pgjdbc/src/main/java/org/postgresql/core/v3/QueryExecutorImpl.java:2947` (receiveFields): right: takes the OID from the server
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:187` (populateFieldsWithMetadata): right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:238` (fetchFieldMetaData): right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:163` (getBaseColumnName): right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:292` (getBaseSchemaName): right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSetMetaData.java:317` (getBaseTableName): right; `getTableName` (:313) delegates to it
- Retest: With `third (id int primary key, ref int, name text)`: `select t.id, u.name from updateable u join third t on t.ref = u.id` is rejected on update; `insert into updateable select id, name from third returning id, name` never updates `third`; `select a.id, b.id, b.name from updateable a join updateable b on b.parent = a.id` is rejected or updates the row of `b`; and `select id, name from pg_temp.t` on a temporary table `t` with a primary key is updatable. At the reviewed head the first three write to the wrong row or table, and the last is rejected.
- Disposition: follow_up
- Follow-up: not filed

### F15 major, pre-existing: Updating a column of a joined table writes to the column of the same name in the resolved table (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3952-3954` (outside the diff) · Confidence: high

- Problem: The value is stored under the base column name alone, whichever table the column comes from. In a join, `updateRow()` then overwrites a column the caller did not touch, and `insertRow()` fills it.
- Evidence:
  - fact: Run without a server: the compiled `PgResultSet` of the head and of the base over a stub connection that records each prepared statement, with the table OID of each result column set by hand. For the reproducer's query, updating `tname` sends `UPDATE updateable SET  "name" = ? WHERE "id" = ?`, and after `moveToInsertRow()` the insert is `INSERT INTO updateable ("name") values (?)`, at the head and at the base.
  - fact: With `(select name1 from second where id1 = u.id) as other` added before `tname`, the base rejects the query, and the head sends the same UPDATE as for the join without the sub-query. The change lets more joins reach the defect and does not cause it.
  - fact: The guard meant for this never fires: `singleTable` is set to true for every query (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2071), so `if (!singleTable)` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1861) is dead.
  - fact: For a computed or sub-query column the stored name is empty: updating `id + 1 as other` sends `UPDATE updateable SET  "" = ? WHERE "id" = ?`, at the base too.
  - inference: The server rejects the empty name. Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select u.id, u.name, t.name as tname from updateable u join third t on t.ref = u.id");
  rs.next();
  rs.updateString("tname", "updated");
  rs.updateRow();
  // current:  overwrites updateable.name
  // expected: PSQLException, tname is not a column of updateable
  ```

- Proposed solution: `updateValue` should accept only a column whose source is the resolved table, by table OID, and throw for any other before it stores the value, sub-query columns included. Setting `singleTable` correctly instead would also reject joins whose own columns update correctly today.
- Retest: Updating `tname` in the reproducer's query is rejected and sends no UPDATE; so is updating it after `moveToInsertRow()`, and updating `other` in `select id, name, (select name1 from second where id1 = id) as other from updateable`. Updating `name` in the reproducer's query either still works or is rejected.
- Disposition: follow_up
- Follow-up: not filed

### F16 major, pre-existing: After `updateRow()`, the new value is stored in the column whose label matches, so an aliased column fails after the UPDATE, or another column is overwritten (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2349-2353` (outside the diff) · Confidence: high

- Problem: The base column name is looked up as a label. With `name as n`, `updateRow()` throws although the row was updated. Where another column is labelled `name`, that one shows the new value and `n` keeps the old.
- Evidence:
  - fact: Run without a server: the compiled `PgResultSet` of the head and of the base over a stub connection that records each prepared statement, with the table OID of each result column set by hand. `select id, name as n from updateable`: updating `n` sends the UPDATE, then throws "The column name name was not found in this ResultSet.", at the head and at the base.
  - fact: `select id, upper(name) as name, name as n from updateable`: updating `n` sends the right UPDATE, and the row then reads `1,NEW,n`, at the head and at the base. With `(select name1 from second where id1 = updateable.id) as name` instead of `upper(name)`, the head does the same, and the base rejects the query.
  - fact: The lookup is `int columnIndex = findColumn(entry.getKey()) - 1;` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2350); its key comes from `getBaseColumnName` (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3954).
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name as n from updateable where id = 1");
  rs.next();
  rs.updateString("n", "updated");
  rs.updateRow();
  // current:  the row is updated, then PSQLException: The column name name was not found in this ResultSet.
  // expected: no exception, and rs.getString("n") returns "updated"
  ```

- Proposed solution: Which result column a value belongs to is known in `updateValue`, which receives the index. Keep that index with the value and use it here instead of finding the column again by name.
- Retest: After updating `n` in `select id, name as n from updateable` and in `select id, upper(name) as name, name as n from updateable`, `updateRow()` returns normally, `getString("n")` returns the new value, and the other column keeps its value.
- Disposition: follow_up
- Follow-up: not filed

### F17 major, pre-existing: Where a literal or comment ends is decided at 22 places in `Parser` and `PgResultSet`, 13 of them wrong, and no shared method gets every form right (architecture)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-432` (outside the diff) · Confidence: high

- Problem: `Parser` misreads some escape strings, block comments, and dollar-quote tags, and five more places in it look for `}`, `;`, or `(` without skipping every literal and comment. Code that needs the end of a literal, like the scanner this change adds, has no method it can rely on.
- Evidence:
  - fact: Run without a server: `Parser.replaceProcessing("select 1 /*/ don't */", true, true)` throws, and `PgResultSet.skipBlockComment` reads the same comment correctly. For `E'it\'s'` it is the other way round: `Parser.parseSingleQuotes` is right and `PgResultSet.skipQuoted` wrong.
  - fact: `parseSingleQuotes` and `parseDoubleQuotes` return at the first quote of a doubled pair and leave the caller to call again, so no caller holds the whole literal.
  - fact: Eight of the 13 wrong places are in `Parser.java`, which is the same at the base. The other five are in `PgResultSet` and are reported in F2, F3, F6, F8, and F22.
  - inference: Right and wrong are judged by the server's lexical rules as known from scan.l, without a server or its source at hand.
- Proposed solution: Give `Parser` one method that, for the token at an offset and the `standard_conforming_strings` setting, returns the end of the whole literal, dollar-quoted string, quoted name, or comment. It decides the escape mode once per literal, follows doubled quotes and continuations across a line break, and uses the server's character rule for names and tags. Every loop below then looks for its own character (`FROM`, `(`, `}`, `;`, `?`) only between such tokens, and `findTableName` drops its private copies. Until then, this change only has to correct its own scanner. Sites:
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2080-2089` findTableName: right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125-2136` skipReferenceToken: wrong
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2138-2153` skipWhitespaceAndComments: right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155-2170` skipQuoted: wrong
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2172-2180` skipDollarQuoted: right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2182-2196` dollarQuoteTagEnd: wrong
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2198-2205` skipLineComment: wrong
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2207-2222` skipBlockComment: right
  - `pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2245-2251` isIdentifierStart, isIdentifierPart: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:95-114` parseJdbcSql: right
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:353-361` parseWithCommandType: right
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-464` parseSingleQuotes: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:492-523, 973-995` parseDollarQuotes and its tag character tests: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:533-543` parseLineComment: right
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:553-582` parseBlockComment: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1035-1050` skipWhitespaceAndComments: right
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1164-1189` modifyJdbcCall, call body: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1253` modifyJdbcCall, `s.indexOf('(')`: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1355-1390` parseSql, IN_SQLCODE: right
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1428-1438` parseSql, escape clauses: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1444-1450` findOpenParenthesis: wrong
  - `pgjdbc/src/main/java/org/postgresql/core/Parser.java:1474-1476` escapeFunction: wrong
- Retest: Each of `E'it\'s'`, `E'it''s \'x'`, `E'a'\n'it\'s'`, and `$q$ it's ( $q$`, followed by ` as n,`, and each of `/*/ don't ( */` and `-- it's (\r`, placed in the select list of `select id, ... name from updateable`, passes `Parser.replaceProcessing` unchanged and resolves the table to `updateable`. At the reviewed head each fails at least one of the two.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: `Parser.parseSingleQuotes` forgets the `E` prefix after a doubled quote or a line break, so `E'it''s \'x'` is rejected as unterminated (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-439` (outside the diff) · Confidence: high

- Problem: A literal such as `E'it''s \'x'` or `E'a'` continued on the next line as `'it\'s'` is read in pieces, and only the first piece is known to be an escape string. With escape processing on, the driver throws before it sends the query; with it off, a `?` in the literal can become a bind parameter. This holds with `standard_conforming_strings` on.
- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select id, E'it''s \\'?' as n from updateable where id = ?", true, true)` throws "Unterminated string literal started at position 22", and `parseJdbcSql` finds its one bind inside the literal and none after `id =`.
  - fact: Run the same way, `E'a'\n 'it\'s'` throws "Unterminated string literal started at position 23".
  - fact: The method decides from `query[offset - 1]` and `query[offset - 2]` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:434-439), which on the second call are the end of the first piece. Its Javadoc tells the caller to "call the method a second time for the second part of the quoted string".
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
  - inference: The server's lexer (scan.l) accepts this text. Not run against a server.
- Reproducer:

  ```java
  Parser.replaceProcessing("select E'it''s \\'x'", true, true);
  // current:  PSQLException: Unterminated string literal ...
  // expected: the text unchanged
  ```

- Proposed solution: Decide whether a backslash escapes once, at the start of the literal, and consume the whole literal in that mode: doubled quotes, and a continuation after white space that holds a line break.
- Retest: With `standard_conforming_strings` on, `select E'it''s \'x'` and `select E'a'\n'it\'s'` pass `replaceProcessing` unchanged, and `select E'it''s \'?', ?` has exactly one bind, the last `?`; at the reviewed head the first two throw. `select 'a''c:\', ?` still has one bind.
- Disposition: follow_up
- Follow-up: not filed

### F19 major, pre-existing: `Parser.parseBlockComment` takes `/*/` for a complete comment, so the rest of `/*/ don't */` is read as SQL (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:557-561` (outside the diff) · Confidence: high

- Problem: The `*` of the opening `/*` is used again as the `*` of a closing `*/`. A quote in such a comment makes the driver reject the query, a `?` in it becomes a bind parameter, and a `;` in it splits the statement.
- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select id, /*/ don't */ name from updateable where id = ?", true, true)` throws "Unterminated string literal started at position 18".
  - fact: Run without a server on the compiled `Parser` of the head: `parseJdbcSql` turns `/*/ what? */ name from updateable where id = ?` into two binds, and splits `select id, /*/ a ; b */ name from updateable where id = ?` into two statements.
  - fact: The loop starts at `offset += 2` and reads `query[offset - 1]`, which is the `*` that opened the comment (pgjdbc/src/main/java/org/postgresql/core/Parser.java:557-560).
  - fact: With `offset += 3`, the compiled `parseBlockComment` finds the same end as a direct count of `/*` and `*/` on all 488281 texts of up to eight characters from `/`, `*`, space, `a`, `x` after `/*`; at the head it differs on 97656.
  - fact: `PgResultSet.skipBlockComment` reads these comments correctly, so replacing it with the current `parseBlockComment` would bring the defect into the updatable-table lookup.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
  - inference: The server's lexer (scan.l) accepts this text. Not run against a server.
- Reproducer:

  ```java
  Parser.replaceProcessing("select 1 /*/ don't */", true, true);
  // current:  PSQLException: Unterminated string literal started at position 16 ...
  // expected: the text unchanged
  ```

- Proposed solution: Neither character of the opening `/*` may count towards a closing `*/`: start the loop at `offset += 3`. An unterminated `/*/` is then reported as an unterminated comment.
- Retest: `select 1 /*/ don't */` passes `replaceProcessing` unchanged, `select 1 /*/ ? */` has no bind parameter in `parseJdbcSql`, and the nested `select 1 /* /*/ ? */ */` has none either; at the reviewed head the first throws and the second has one bind.
- Disposition: follow_up
- Follow-up: not filed

### F20 major, pre-existing: A `}` inside a literal or comment ends a JDBC escape, so `{escape '}'}` is rejected as an unterminated string (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1428-1438` (outside the diff) · Confidence: high

- Problem: The date, time, timestamp, outer join, and escape-character clauses are copied up to the first `}`, wherever it stands. The condition of an `{oj ...}` clause can hold any literal.
- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select id from t where name like ? {escape '}'}", true, true)` throws "Unterminated string literal started at position 45".
  - fact: Run the same way, `{oj a left join b on a.x = '}' and b.y = ?}` throws too, and `{oj a left join b on a.x = b.x /* } */ and b.y = ?}` keeps its closing `}` in the SQL sent.
  - fact: The branch compares each character with `}` and never calls the methods that skip literals and comments, which the `IN_SQLCODE` branch above it does.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
- Reproducer:

  ```java
  Parser.replaceProcessing("select id from t where name like ? {escape '}'}", true, true);
  // current:  PSQLException: Unterminated string literal ...
  // expected: select id from t where name like ? ESCAPE '}'
  ```

- Proposed solution: Skip literals and comments inside an escape clause by the same calls as in `IN_SQLCODE`, and end the clause only at a `}` outside them.
- Retest: `like ? {escape '}'}` gives `like ? ESCAPE '}'`, and `{oj a left join b on a.x = '}' and b.y = ?}` gives the same text without the outer `{oj ` and `}`; at the reviewed head both throw.
- Disposition: follow_up
- Follow-up: not filed

### F21 major, pre-existing: `{call ...}` with a quote, `}`, or `;` inside an escape string, dollar-quoted string, or comment is rejected as malformed (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1165-1188` (outside the diff) · Confidence: high

- Problem: The call body has its own quote tracking, which knows only plain `'...'` literals. A `CallableStatement` for a valid call such as `{call f(E'it\'s', ?)}` or `{call f($$it's$$)}` cannot be prepared.
- Evidence:
  - fact: Run without a server on the compiled classes of the head, `replaceProcessing` and then `modifyJdbcCall` with `standard_conforming_strings` on. Each of these throws "Malformed function or procedure escape syntax": `{call f(E'it\'s', ?)}`, `{call f($$it's$$)}`, `{call f($$ } $$)}`, `{call f($$a;b$$)}`, `{call f(/* it's */ ?)}`, `{call f(/* } */ ?)}`, `{call "a'b"(?)}`. `{call f('a}b')}` is accepted.
  - fact: The branch toggles `inQuotes` at each `'` and honors a backslash only when `stdStrings` is false (pgjdbc/src/main/java/org/postgresql/core/Parser.java:1165-1170). It has no case for `E`, `$`, `"`, `--`, or `/*`.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
  - inference: The server's lexer (scan.l) accepts this text. Not run against a server.
- Reproducer:

  ```java
  Parser.modifyJdbcCall("{call f($$it's$$)}", true, 150000, EscapeSyntaxCallMode.SELECT);
  // current:  PSQLException: Malformed function or procedure escape syntax at offset 18.
  // expected: select * from f($$it's$$) as result
  ```

- Proposed solution: Skip each literal, quoted name, and comment of the body as a whole, by the code that `parseSql` uses, and look for `{`, `}`, and `;` only between them.
- Retest: `{call f(E'it\'s', ?)}`, `{call f($$it's$$)}`, `{call f(/* } */ ?)}`, and `{call f($t$ ; $t$)}` are converted to a call with the body unchanged; at the reviewed head each throws.
- Disposition: follow_up
- Follow-up: not filed

### F23 minor, pre-existing: Only a bare name ended by whitespace is read correctly after `FROM`; `(select ...) t`, `only (updateable)`, and `public . updateable` give a wrong table (correctness, architecture)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2109-2123` · Confidence: high

- Problem: These result sets are rejected with a missing-key error that names a fragment such as `(select`.
- Evidence:
  - fact: Run without a server on the compiled `PgResultSet` of the head and the base: `from (select id, name from updateable) t` resolves to `(select`, `from only (updateable)` to `(updateable)`, `from public . updateable` to `public`, and `from updateable, second` to `updateable,`, with both. `from"updateable"where id = 1` gives `"updateable"where` at the head and no table at the base, and is rejected by both.
  - fact: `skipReferenceToken` ends the name only at a space, tab, CR, or LF (pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2130), and `readTableReference` returns that text without checking that it is a name.
  - inference: The server passes the table OID of a plain column through a sub-query in `FROM`, so the driver has the right table for the first form. Not run against a server.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery( // st is CONCUR_UPDATABLE
      "select id, name from only (updateable)");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException: No eligible primary or unique key found for table (updateable).
  // expected: accepted
  ```

- Proposed solution: Take the table from the OIDs of the result columns, as F14 proposes. If the name is still read from the SQL, parse a qualified name (identifiers joined by dots, with whitespace and comments allowed between them), with or without parentheses after `ONLY`, and return null for anything else. A query the driver cannot read then gets "ResultSet is not updateable.  The query that generated this result set must select only one table, and must select all primary keys from that table. See the JDBC 2.1 API Specification, section 5.6 for more details." instead of an error about a table that does not exist.
- Retest: `from only (updateable)`, `from public . updateable`, and `from "updateable"where id = 1` resolve to `updateable`; `from (select id, name from updateable) t` resolves to `updateable` or gives "ResultSet is not updateable.", and no error names `(select`.
- Disposition: follow_up
- Follow-up: not filed

### F24 minor, pre-existing: `Parser.parseDollarQuotes` does not recognize a tag with a character outside Java identifiers, such as `$😀$` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:498-506` (outside the diff) · Confidence: high

- Problem: The server accepts any non-ASCII character in a tag. The driver reads the content of such a string as SQL, so a quote in it makes the driver reject the query and a `?` in it becomes a bind parameter.
- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select $😀$ it's $😀$", true, true)` throws "Unterminated string literal started at position 14", and `parseJdbcSql("select $😀$ ? $😀$", ...)` has one bind. `$“$` fails the same way.
  - fact: The tag characters come from `Character.isJavaIdentifierStart(char)` and `isJavaIdentifierPart(char)` (pgjdbc/src/main/java/org/postgresql/core/Parser.java:945, 955), which reject surrogates and punctuation. The comment there quotes the server's rule: `ident_start [A-Za-z\200-\377_]`.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
  - inference: The server accepts such a tag. Not run against a server.
- Reproducer:

  ```java
  Parser.replaceProcessing("select $\uD83D\uDE00$ it's $\uD83D\uDE00$", true, true);
  // current:  PSQLException: Unterminated string literal ...
  // expected: the text unchanged
  ```

- Proposed solution: Treat every character from U+0080 up as a tag character, as the quoted `scan.l` rule does.
- Retest: `select $😀$ it's $😀$` and `select $“$ it's $“$` pass `replaceProcessing` unchanged; at the reviewed head both throw.
- Disposition: follow_up
- Follow-up: not filed

### F25 minor, pre-existing: A comment that holds `(` between the function name and its arguments breaks a `{fn ...}` escape (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1444-1450` (outside the diff) · Confidence: high

- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select {fn upper /* ( */ (name)}", true, true)` returns `select upper /*( */ (name)})`. With `/* c */` as the comment it returns `select upper /* c */(name)`.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
- Reproducer:

  ```java
  Parser.replaceProcessing("select {fn upper /* ( */ (name)}", true, true);
  // current:  select upper /*( */ (name)})
  // expected: upper applied to (name), without the trailing brace
  ```

- Proposed solution: Find the first `(` outside comments and quoted names.
- Retest: `select {fn upper /* ( */ (name)}` and the same query with `-- (` and a line break as the comment give a call of `upper` on `name` and no `}` or extra `)`; at the reviewed head the first gives `select upper /*( */ (name)})`.
- Disposition: follow_up
- Follow-up: not filed

### F26 minor, pre-existing: A comment that holds `}` after the arguments of a `{fn ...}` escape leaves the closing `}` in the SQL (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1472-1477` (outside the diff) · Confidence: high

- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `replaceProcessing("select {fn upper(name) /* } */}", true, true)` returns `select upper(name) /*  */}`. A `-- }` comment followed by a line break leaves the brace too.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
- Reproducer:

  ```java
  Parser.replaceProcessing("select {fn upper(name) /* } */}", true, true);
  // current:  select upper(name) /*  */}
  // expected: select upper(name) /* } */
  ```

- Proposed solution: End the escape at the first `}` outside literals and comments.
- Retest: `{fn upper(name) /* } */}` gives `upper(name) /* } */`, and the same escape with `-- }` and a line break also loses only its outer braces; at the reviewed head both keep the closing brace.
- Disposition: follow_up
- Follow-up: not filed

### F27 minor, pre-existing: In `{? = call ...}`, a `(` in a comment before the function's own parenthesis receives the return parameter (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1253-1273` (outside the diff) · Confidence: high

- Problem: The added `?` lands inside the comment, so the call reaches the server with one parameter too few.
- Evidence:
  - fact: Run without a server on the compiled `Parser` of the head: `modifyJdbcCall("{? = call /* ( */ f(?)}", true, 150000, SELECT)` returns `select * from /* (?, */ f(?) as result`. For a quoted name, `{? = call "f(x"(?)}`, it returns `select * from "f(?,x"(?) as result`.
  - fact: `Parser.java` is the same at the base, and no changed line calls this code.
- Reproducer:

  ```java
  Parser.modifyJdbcCall("{? = call /* ( */ f(?)}", true, 150000, EscapeSyntaxCallMode.SELECT);
  // current:  select * from /* (?, */ f(?) as result
  // expected: select * from /* ( */ f(?,?) as result
  ```

- Proposed solution: Take the first `(` outside comments and quoted names instead of `s.indexOf('(')`.
- Retest: `{? = call /* ( */ f(?)}` gives `f(?,?)` and `{? = call "f(x"(?)}` gives `"f(x"(?,?)`; at the reviewed head both put the `?` before the function's own parenthesis.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server: the four new tests, the final updateRow() results, and the server's acceptance of an unquoted qualified column named from were not run.
- The text of issue #3463 was not readable, so the change was not checked against the original report.
