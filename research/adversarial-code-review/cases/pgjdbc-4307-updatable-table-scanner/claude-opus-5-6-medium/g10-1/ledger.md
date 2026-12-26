# Review ledger: fix: skip sub-query FROM when resolving the updatable table

/var/tmp/eval-247/tmp/tmp.dCOO4KDFbI/repo · revision 88ea54facd0e7e800ce9761eb5767f4963349d54

Result: REQUEST_CHANGES (7 major, 5 minor, 1 nit)
Axes run: correctness (single, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), compatibility (single, profile medium), tests (single, profile medium; not read: 0 of 265 lines (0%), scanned only: 0, shards/unread.md; the measurement reports show no line executed, because the tests need a PostgreSQL server), change-description (group-1, profile medium), comments (group-1, profile medium), change-reach (group-1, profile medium), architecture (group-1, profile medium), docs-pages (group-1, profile medium), intent-scope (group-2, profile medium), vocabulary (group-2, profile medium), telemetry (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), security (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), least-surprise (group-2, profile medium), performance (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), simplicity (group-2, profile medium; not read: 0 of 175 lines (0%), scanned only: 0, shards/unread.md), measurements (coverage and mutation both ran, but without a PostgreSQL server 0 of 108 changed lines executed and none of 193 mutants was reached), family-sweep (FAM1 (table the result set updates), root cause in F1; FAM2 (end of a literal or comment), root cause in F2); skipped: naive-reader (no doc comment and no output text added or changed), problem-fit (a bug fix; the description claims no speed, memory, capacity, or usability benefit), result-fidelity (the change resolves a table name for updates; it computes no value users read as a result), concurrency-lifecycle (no thread, lock, shared state, or resource ownership touched), reliability (no timeout, retry, limit, or replaced recovery mechanism touched), formats (no hand-written format touched), helm-charts (no chart touched), agent-instructions (no instructions file or decision record touched); failed: none
Not checked: The changed code never ran against a PostgreSQL server, so the four new tests did not run, and what updateRow(), updateString(), and refreshRow() do on the queries in the findings was read from the code, not observed; The table lookup itself was run side by side with the old code only on part of the queries in the findings; the rest, including those in F15 to F17 and F20, were read from the code

## Class C1: The table is chosen from the query text instead of the result's columns

Root cause: The table, and the key column in it, are chosen from the query text and from column labels, although neither shows which table the result columns come from. F1 carries the fix: take the table from the table OIDs of the result's fields.

### F1 major: A query wrapped in parentheses is no longer updatable, because findTableName takes only a FROM at parenthesis depth zero for the FROM clause (architecture,compatibility,correctness,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: PostgreSQL accepts `(select ...)` as a statement, alone or followed by `order by` or `limit`. The main FROM is then at depth one or more, no table is found, and every update, insert, or delete through the result set throws. The other places that decide the table or its columns work from the query text or a column label too, so accepting more FROMs would still leave updates that reach a wrong table or row.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `(select id, name from updateable where id = 1)`, the same query followed by ` order by id` or ` limit 1`, and the same query in two pairs of parentheses, the base returns `updateable` and the head returns null.
  - fact: `isUpdateable()` returns false when `tableName == null` (PgResultSet.java:1856-1858), and `checkUpdateable()` (PgResultSet.java:3531-3535) then throws "ResultSet is not updateable. ...".
  - fact: The commit message says that a FROM in a select-list sub-query or a CTE body is ignored. It does not mention a parenthesized query.
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". gradle.properties:17 is at 42.7.14, a patch release.
  - fact: The driver already receives the source table of each result column: `Field.getTableOid()` (Field.java:139). `PgResultSetMetaData.getBaseSchemaName` and `getBaseTableName` resolve it to names, and `updateValue` (PgResultSet.java:3936) already reads the column name from the same metadata.
  - inference: PostgreSQL reports table OID 0 for a column that is an expression, such as a scalar sub-query, so the OIDs would leave out the table of the sub-query. No server was available to confirm this.
  - inference: A join such as `select u.id, u.name, s.name1 from updateable u join second s on s.id1 = u.id` resolves to `updateable` at the base and at the head, so it is updatable today although its columns come from two tables.
  - inference: By reading, the scan also takes the wrong FROM at the base and at the head for `update updateable set name = s.name1 from second s where s.id1 = updateable.id returning id, name` (`second`) and `select id, name from (select id, name from updateable) t` (`(select`). For `select id, name from updateable union all select id, name from hasdate` it returns `updateable`, so an update on a row of `hasdate` changes the row of `updateable` with that id.
  - fact: `isUpdateable()` matches the key columns by label (PgResultSet.java:1911), `updateValue()` and `refreshRow()` compare no table at all (PgResultSet.java:3954, 1513), and nothing keeps a table OID beside `tableName`.
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "(select id, name from updateable where id = 1)");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException "ResultSet is not updateable. ..."
  // expected: the row is updated, as before this change
  ```

- Proposed solution: The scan decides which table the result set updates by the depth of a FROM. Compute it instead once, in `parseQuery()`, from the table OIDs of `fields`, and keep the OID with the table's schema and name, both quoted. Three conditions apply. Where the OIDs name several tables, choose the one the text scan finds, or joins that are updatable today stop working. Where they are all zero, as for a UNION, there is no table to update. The OIDs do not show `ONLY`, so take it only from a FROM that names the same table.
  
  If that is larger than this change should be, a stopgap in the scan is to enter parentheses that enclose the whole query, to end the table name before a closing parenthesis (`(select id, name from updateable)` would otherwise give `updateable)`), and to skip a FROM that completes IS [NOT] DISTINCT FROM or follows AS or a dot. The stopgap still leaves out a query whose main FROM names a CTE.
  
  These places take part in the decision. This change needs the first and the key columns; the others can use the kept OID in a follow-up.
  - PgResultSet.java:2075 `findTableName`: which FROM; wrong
  - PgResultSet.java:1911 `isUpdateable`: the key columns; wrong
  - PgResultSet.java:2109 `readTableReference` and 2125 `skipReferenceToken`: the name and ONLY; wrong
  - PgResultSet.java:1881 `isUpdateable`: looks the name up again at the first update; wrong after a search_path change
  - PgResultSet.java:3954 `updateValue`: the written column; wrong
  - PgResultSet.java:1513 `refreshRow`: the columns read back; wrong
  - CachedQueryCreateAction.java:56: which statements the scanned text holds; wrong in two query modes
  - PgResultSet.java:2030 `quotelessTableName` and PgDatabaseMetaData.java:2535 `getPrimaryUniqueKeys`: right for the name they receive
  - PgResultSet.java:1126 `deleteRow`, 1170 `insertRow`, 1515 `refreshRow`, 1589 `updateRow`: append the resolved name; right
- Retest: `(select id, name from updateable where id = 1) limit 1` and `((select id, name from updateable where id = 1))` give result sets that update `updateable`. `select id, name, (select name1 from second where id1 = id) from updateable where id = 1` still does too, and a join `from updateable u join second s on ...` that selects `u.id` stays updatable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F4 major: A column named `from`, written after a dot or AS as in `t.from` or `name as from,`, is now taken for the FROM keyword (architecture,compatibility,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: medium

- Problem: PostgreSQL accepts a reserved word after a dot or after AS. The old loop compared whole whitespace-separated tokens, so `t.from` and `from,` did not match. The new scan takes whatever follows, such as the comma, as the table name, and the update fails.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `select t.from, t.id from updateable t` and `select id, name as from, name from updateable`, the base returns `updateable` and the head returns `,`.
  - inference: By reading, no comma is needed: for `select t.id, t.from from updateable t` the head returns the next word, `from`, and the base returns `updateable`.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." (PgResultSet.java:1947-1949) when the resolved name has no key and the query selects no oid.
  - inference: Both queries are valid PostgreSQL: its grammar takes any key word (ColLabel) as an attribute name after a dot and as a label after AS. No server was available to run them.
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". gradle.properties:17 is at 42.7.14, a patch release.
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select id, name as from, name from updateable");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException "No eligible primary or unique key found for table ,."
  // expected: the row is updated, as before this change
  ```

- Proposed solution: F1 covers this, by the table OIDs and by its stopgap. If F1 is deferred, take the word for the keyword only where whitespace stands on both sides of it, as the old loop did, so that these queries resolve as before this change.
- Retest: `select t.from, t.id from updateable t`, `select t.id, t.from from updateable t`, and `select id, name as from, name from updateable` all resolve to `updateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F5 major: Result sets that read their table through a CTE stop being updatable, or update another table that has the CTE's name, and the commit message does not say so (change-description,compatibility)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: medium

- Problem: For the first query below, the old loop found the table inside the CTE and updated it. The driver now looks for a key on `u` and throws. Where a real table has the CTE's name and the same column names, as in the second query, the update silently goes to that table. Neither a reviewer nor a release-note author learns this from the message.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `with u as (select id, name from updateable where id < 10) select id, name from u`, the base returns `updateable` and the head returns `u`.
  - inference: By reading, for `with hasdate as (select id, name from updateable where id < 10) select id, name from hasdate` the base resolves `updateable` and the head `hasdate`. That is also a real table of the tests, with the primary key `id` and a column `name` (UpdateableResultTest.java:54), so `isUpdateable()` accepts it and `updateRow()` builds `UPDATE hasdate SET  "name" = ? WHERE "id" = ?`.
  - fact: The commit message says only: "a FROM nested in a select-list sub-query (or a CTE body) is ignored". It names no query that stops working.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." (PgResultSet.java:1947-1949) when the resolved name has no key and the query selects no oid.
  - inference: A CTE name has no key in the catalog, so the lookup for `u` finds none unless a table of that name exists.
  - inference: PostgreSQL would report the OID of `updateable` for a column passed through a CTE unchanged. The update at the base and the table OIDs of F1 both depend on that. No server was available to confirm it.
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". gradle.properties:17 is at 42.7.14, a patch release.
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "with u as (select id, name from updateable where id < 10) select id, name from u");
  rs.next();
  rs.updateString("name", "updated");
  // current: PSQLException "No eligible primary or unique key found for table u."
  // before:  the row was updated

  rs = st.executeQuery("with hasdate as (select id, name from updateable where id < 10) "
      + "select id, name from hasdate");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current: UPDATE hasdate SET "name" = ? WHERE "id" = ?
  // before:  UPDATE updateable SET "name" = ? WHERE "id" = ?
  ```

- Proposed solution: With the table OIDs of F1, these queries stay updatable and reach the right table. If F1's OID lookup is deferred, the change has to stop resolving a main FROM that names a CTE, so that no table is found and nothing is updated. The commit message then states the break: such a result set is no longer updatable, its update calls throw "ResultSet is not updateable. ...", and the query has to select from the table directly.
- Retest: Updating through the second query of the reproducer never changes the table `hasdate`. In addition, either both queries, and the first one with another CTE before `u`, update `updateable`, or their update calls throw and the commit message names the queries that stop being updatable, the exception, and the replacement.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F7 major, pre-existing: `IS DISTINCT FROM` in the select list is still taken as the FROM clause, so the table resolves to the compared operand (architecture,correctness,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2098-2100` · Confidence: high

- Problem: An unparenthesized `a is distinct from b` before the real FROM gives the symptom this change fixes: the key lookup runs against `b`, and the update fails. Where `b` is also the name of a table with a matching key column, the UPDATE is built against that table.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `select id, name, name is distinct from notselected as changed from updateable where id = 1`, both return `notselected`; with `'x'` as the operand, both return `'x'`. With the comparison in parentheses, the head returns `updateable`.
  - fact: `isUpdateable()` throws "No eligible primary or unique key found for table {0}." (PgResultSet.java:1947-1949) when the resolved name has no key and the query selects no oid. `updateRow()` builds `"UPDATE " + onlyTable + tableName` (PgResultSet.java:1589).
  - fact: The commit message says "Only a FROM at parenthesis depth zero introduces the table" and does not name this case. The text of issue #3463 was not available.
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select id, name, name is distinct from notselected as changed "
          + "from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current, and before this change:
  //           PSQLException "No eligible primary or unique key found for table notselected."
  // expected: the row is updated
  ```

- Proposed solution: F1 covers this, by the table OIDs and by its stopgap. If F1 is deferred, this is deferred with it.
- Retest: `select id, name, name is distinct from notselected as changed from updateable where id = 1` resolves to `updateable`, and so does the same query with `is not distinct from`.
- Disposition: extend_scope
- Follow-up: not filed

### F15 major: isUpdateable() takes any result column labeled like the key for the key of the table, so an update can hit another row (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1910-1917` (outside the diff) · Confidence: medium

- Problem: This holds when the label belongs to a sub-query, an expression, or a joined table. This change makes the sub-query case reachable: the query below used to throw, and now updates the row of `updateable` whose id is the value the sub-query returned, not the row the cursor is on.
- Evidence:
  - fact: `isUpdateable()` finds the key with `int index = findColumnIndex(columnName);` and accepts it on `if (index > 0)`. `findColumnIndex` searches a map built from `getColumnLabel()` (PgResultSet.java:3399-3437), so neither the source table nor the source column of the field is compared.
  - fact: `updateRow()` binds `primaryKeys.get(j).getValue()`, which is `getObject(index)`, to `WHERE "id" = ?` and does not check how many rows were updated.
  - inference: For the reproducer, the loop at the base reads the token after the first `from`, `second)`, finds no key for it, and throws. The head skips the FROM inside the parentheses and resolves `updateable`, whose key `id` matches the label.
  - inference: The `oid` fallback has the same gap: `findColumnIndex("oid")` accepts any column with that label (PgResultSet.java:1937).
  - inference: A join that selects `s.id` and `u.name` from two tables that both have an `id` key takes `s.id` for the key of the first table, at the base and at the head.
  - inference: Nothing was run: this follows from reading the code, and no PostgreSQL server was available.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select (select max(id1) from second) as id, name from updateable");
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current:  UPDATE updateable SET "name" = ? WHERE "id" = <max(id1) of second>
  // before:   updateString throws "No eligible primary or unique key found ..."
  // expected: updateString throws, since the key of updateable is not selected
  ```

- Proposed solution: The lookup decides that a column is the key by its label. It should decide by the column's source: its table OID is the one F1 keeps for the updated table, and its base column name is the key column. A result set without such a column for every key column has no usable key, and the `oid` fallback needs the same check. If F1 is deferred, this change still has to reject a key column whose table OID is 0, because the change makes that case reachable; the join case can be deferred with F1.
- Retest: `select (select max(id1) from second) as id, name from updateable` is rejected on the first update call, and so is `select (select max(id1) from second) + 1 as id, name from updateable`. `select id, name from updateable` is still updatable.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Class C2: A second SQL lexer that differs from Parser

Root cause: PgResultSet gets its own rules for where literals, dollar quotes, and comments end, and these differ from the ones in org.postgresql.core.Parser and from PostgreSQL's. F2 carries the fix: one method in Parser that both use.

### F2 major: The new scanner ends a string literal at a backslash-escaped quote, so a query with `E'it\'s'` before FROM is no longer updatable (architecture,compatibility,correctness,intent-scope)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2155-2170` · Confidence: high

- Problem: The real closing quote then opens another literal, and the scan runs past the FROM. The same happens to a plain `'it\'s'` when standard_conforming_strings is off. The private scanner adds five places that decide where a literal or a comment ends to the nine in Parser, and the two disagree about the same query.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `select id, name, E'it\'s' as t from updateable where id = 1` and the same query with `E'\''`, the base returns `updateable` and the head returns null.
  - fact: `isUpdateable()` returns false when `tableName == null` (PgResultSet.java:1856-1858), and `checkUpdateable()` (PgResultSet.java:3531-3535) then throws "ResultSet is not updateable. ...".
  - fact: `Parser.parseSingleQuotes` (Parser.java:431) treats a backslash as an escape after an E prefix, or when its `standardConformingStrings` argument is false. `skipQuoted` has neither input. The connection offers the setting as `getStandardConformingStrings()` (BaseConnection.java:149).
  - fact: The commit message says "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted".
  - fact: The Javadoc of `parseSingleQuotes` says that for a doubled quote it "returns the offset of first ' character after the initial one", and that the caller must call it again for the second part.
  - fact: That second call no longer sees the E prefix. Run at the head with standard_conforming_strings on: `Parser.replaceProcessing` rejects `select E'a''b\'c'` and `select E'a'\n'b\'c'` as unterminated, and `Parser.parseJdbcSql` finds a bind parameter in `select E'a''\'?\''`.
  - fact: Run at the head: `Parser.parseBlockComment` ends the comment `/*/ ( */` at offset 2, after `/*/`.
  - inference: `PgResultSet.skipBlockComment` reads `/*/ ( */` as one comment. Calling the Parser method unchanged would therefore hide the FROM of `select id, name /*/ ( */ from updateable`, which resolves correctly now.
  - inference: By reading, the head counts the parenthesis in `E'a''\'(\''` and returns null for a query with it before FROM, while the base returns `updateable`. `Parser.replaceProcessing` returns that query unchanged (run), so it reaches the scan with the default settings. A query with `E'a''b\'c'` reaches it only after `setEscapeProcessing(false)`.
  - fact: CONTRIBUTING.md:39: "What is not acceptable is to introduce breaking changes in the minor or patch update of the driver". gradle.properties:17 is at 42.7.14, a patch release.
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select id, name, E'it\\'s' as t from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException "ResultSet is not updateable. ..."
  // expected: the row is updated, as before this change
  ```

- Proposed solution: Give `org.postgresql.core.Parser` one method that takes the text, an offset, and standard_conforming_strings, and returns the end of the whole literal, quoted identifier, dollar-quoted string, or comment that starts there. Use it in `findTableName` with the connection's setting, and remove the private copies. A literal includes its doubled quotes and its continuation on a new line, all under the escape rule of its first quote. The method also has to tell a token that never ends from one that ends with the text, because `parseSql` rejects the first.
  
  Calling the existing `parse*` methods as they are is not enough: `parseSingleQuotes` loses the E prefix after a doubled quote, `parseBlockComment` ends `/*/ ( */` too early, and `parseDollarQuotes` rejects tags such as `$→$`.
  
  For this change, using the method in `findTableName` is enough; the places in Parser can follow separately.
  - PgResultSet.java, wrong: `skipQuoted` (2155), `dollarQuoteTagEnd` (2182), `skipLineComment` (2198)
  - PgResultSet.java, right: `skipDollarQuoted` (2172), `skipBlockComment` (2207)
  - Parser.java, wrong: `parseSingleQuotes` (431), `parseDollarQuotes` (492), `parseBlockComment` (553), `modifyJdbcCall` (1164 and 1253), `parseSql` (1428), `findOpenParenthesis` (1444), `escapeFunction` (1474)
  - Parser.java, right: `parseLineComment` (533)
- Retest: Through a `Statement` with default settings, `select id, name, E'it\'s' as t from updateable where id = 1` and the same query with `E'a''\'(\''` and with `E'a''b\'c'` give result sets that update `updateable`. With standard_conforming_strings off, so does the same query with `'it\'s'`. `select id, name /*/ ( */ from updateable where id = 1` still does.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F3 major: Dollar quotes with a tag are never recognized, so a parenthesis or a quote inside `$t$ ... $t$` hides the real FROM (compatibility,correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2192` · Confidence: high

- Problem: `isIdentifierPart` accepts `$`, so the loop runs past the `$` that closes the tag, and the body is scanned as SQL. A query with such a literal in the select list was updatable and now throws on the first update.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `select id, name, $tag$ ( $tag$ as note from updateable where id = 1` and the same query with `$tag$it's$tag$`, the base returns `updateable` and the head returns null.
  - fact: `isIdentifierPart` (PgResultSet.java:2249-2251) returns true for `c == '$'`, so the check `sql.charAt(j) == '$'` at line 2195 can never be true.
  - fact: The driver's own lexer excludes the character: `Parser.isDollarQuoteContChar` returns `c != '$' && isIdentifierContChar(c)`.
  - fact: The commit message says "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted".
  - inference: By reading, stopping the loop at `$` would still miss tags such as `$→$` and `$नि$`: `isIdentifierStart` and `isIdentifierPart` accept only letters and digits, while PostgreSQL accepts every non-ASCII character, by the rule quoted in `Parser.isIdentifierStartChar` (`ident_start    [A-Za-z\200-\377_]`).
  - inference: By reading, `select id, $a1$ copied from second $a1$ as l, name from updateable` resolves to `second` at the head.
  - fact: `isUpdateable()` returns false when `tableName == null` (PgResultSet.java:1856-1858), and `checkUpdateable()` (PgResultSet.java:3531-3535) then throws "ResultSet is not updateable. ...".
  - inference: Only the table resolution was run. Without a PostgreSQL server, the outcome of the update follows from reading isUpdateable() and checkUpdateable().
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select id, name, $tag$ ( $tag$ as note from updateable where id = 1");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException "ResultSet is not updateable. ..."
  // expected: the row is updated, as before this change
  ```

- Proposed solution: The method that F2 proposes covers this, provided that it accepts every non-ASCII character in a tag. If F2 is deferred, this is deferred with it.
- Retest: `select id, name, $tag$ ( $tag$ as note from updateable where id = 1`, the same query with `$tag$it's$tag$` and with `$→$ ( $→$`, and `select id, $a1$ copied from second $a1$ as l, name from updateable` all resolve to `updateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F9 minor: A line comment that ends with a lone carriage return hides the FROM clause after it (architecture,correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2201` · Confidence: high

- Problem: A query with `\r` line endings and a line comment before FROM was updatable and now fails with "ResultSet is not updateable. ...".
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `select id, name -- note\rfrom updateable where id = 1`, the base returns `updateable` and the head returns null.
  - fact: The driver's own lexer ends a line comment at either character: `if (query[offset] == '\r' || query[offset] == '\n')` in `Parser.parseLineComment` (Parser.java:537).
- Proposed solution: The method that F2 proposes covers this. If F2 is deferred, this is deferred with it.
- Retest: `select id, name -- note\rfrom updateable where id = 1` and `select id, name from -- note\rupdateable where id = 1` both resolve to `updateable`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Findings without a class

### F6 major: No test covers a parenthesis in a comment or a dollar-quoted string, or a FROM in a CTE body, although the commit message claims all three (tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2081-2089` · Confidence: high

- Problem: The comment and dollar-quote branches could be removed or broken, and every test of updatable result sets would still pass.
- Evidence:
  - fact: Commit message: "parentheses inside string literals, quoted identifiers, dollar-quoted strings and comments are not counted" and "a FROM nested in a select-list sub-query (or a CTE body) is ignored".
  - fact: The queries of the new tests are at UpdateableResultTest.java:158-159, 186, 204, and 222. None contains `--`, `/*`, `$`, or `with`, and neither does any other query in that file.
  - fact: The branch for tagged dollar quotes is broken at the head, and no added test shows it: `select id, name, $tag$ ( $tag$ as note from updateable where id = 1` resolves to null.
  - inference: With the comment branches (PgResultSet.java:2081-2084) removed, the `(` in `select id, name /* ( */ from updateable` would raise `depth` to 1, and `findTableName` would return null. The same holds for the dollar-quote branch (2087-2089) and for the nesting counter in `skipBlockComment` (2207-2222).
  - inference: By reading, the base resolves the CTE query below to `second)`, which has no key, so that case fails before the fix. The comment and dollar-quote cases pass at the base and guard the new scanner.
- Reproducer:

  ```java
  @ParameterizedTest
  @ValueSource(strings = {
      "with s as (select id1 from second) select id, name from updateable where id = 1",
      "select id, name -- (\n from updateable where id = 1",
      "select id, name /* ( */ from updateable where id = 1",
      "select id, name /* /* */ ( */ from updateable where id = 1",
      "select id, name, $$($$ as c from updateable where id = 1",
      "select id, name, $t$($t$ as c from updateable where id = 1"})
  void updateRowTargetsTheTableOfTheOuterFrom(String query) throws Exception {
    TestUtil.execute(con, "insert into updateable (id, name) values (1, 'original')");
    try (Statement st =
            con.createStatement(ResultSet.TYPE_SCROLL_INSENSITIVE, ResultSet.CONCUR_UPDATABLE);
        ResultSet rs = st.executeQuery(query)) {
      assertTrue(rs.next());
      rs.updateString("name", "updated");
      rs.updateRow();
    }
    assertUpdateableName(1, "updated");
  }
  // current:  no test runs any of these queries; the $t$ case fails at the head
  // expected: every case passes, and fails when its branch is removed
  ```

- Retest: Tests exist that update a row through a query with an unbalanced `(` in a line comment, in a block comment, after an inner nested comment, in a `$$` string, and in a `$tag$` string, and through a query whose CTE body reads another table. Removing the matching branch of the scanner fails the matching case, and the CTE case fails on the base code.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F8 minor: The change also alters which table is resolved for a FROM inside a string literal, a quoted table name with a space, and a comment after FROM, and neither a test nor the commit message covers them (intent-scope,tests)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125-2136` · Confidence: high

- Problem: Result sets over `"my table"` become updatable, so the driver now issues UPDATE and DELETE where it used to reject the call. A regression in any of the three would go unnoticed.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: for `from "my table"` the base returns `"my` and the head returns `"my table"`; for `from /* c */ updateable` the base returns `/*` and the head returns `updateable`.
  - inference: By reading, for `select id, name, ' from second ' as c from updateable` the base resolves `second` and the head `updateable`.
  - fact: No query in UpdateableResultTest has `from` inside a literal, a quoted table name after FROM, or a comment. The quoted text in the new tests holds only a parenthesis (lines 186, 204, 222).
- Reproducer:

  ```java
  // Update a row through each query; all three fail on the base code.
  "select id, name, ' from second ' as c from updateable where id = 1"  // updateable
  "select id, name from \"my table\" where id = 1"                      // "my table"
  "select id, name from /* c */ updateable where id = 1"                // updateable
  ```

- Proposed solution: Add a test for each input, and a sentence to the commit message that claims them. The quoted name needs a table of its own with a primary key.
- Retest: Tests update a row through a query with ` from second ` inside a string literal, through a table whose quoted name contains a space, and through `from /* c */ updateable`. All three fail on the base code. The commit message names the three cases.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F10 minor, pre-existing: A table name is read up to the next whitespace, so `from updateable/* c */`, `from only (updateable)`, and `from public . updateable` give a wrong name (correctness,least-surprise)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2125-2136` · Confidence: high

- Problem: PostgreSQL accepts all three forms. The update then fails with "No eligible primary or unique key found for table updateable/*.", or the same for `(updateable)` or `public`.
- Evidence:
  - fact: Run with a copy of the base's StringTokenizer loop and of the head's findTableName in one class: `from updateable/* c */ where id = 1` resolves to `updateable/*` and `from updateable-- c` followed by a newline to `updateable--`, both at the base and at the head. `from /* c */ updateable` resolves to `updateable` at the head.
  - fact: `skipWhitespaceAndComments` skips both comment forms before the name; `skipReferenceToken` stops only at whitespace.
  - inference: By reading, `from only (updateable)` gives `(updateable)`, `from only(updateable)` gives `only(updateable)` without ONLY, `from public . updateable` gives `public`, and `from updateable, second` gives `updateable,`. The loop at the base splits on the same whitespace and gives the same names.
  - fact: In the query modes `simple` and `extendedForPrepared`, a `Statement` keeps a trailing semicolon: run at the head, `Parser.parseJdbcSql` without statement splitting returns `select id from updateable;` whole, so the name would be `updateable;`.
  - inference: The PostgreSQL grammar has `ONLY '(' qualified_name ')'`, and whitespace may stand around the dot of a qualified name. This is from knowledge of the grammar, not looked up.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery("select id, name from only (updateable)");
  rs.next();
  rs.updateString("name", "updated");
  // current:  PSQLException "No eligible primary or unique key found for table (updateable)."
  // expected: the row is updated with UPDATE ONLY
  ```

- Proposed solution: Read a qualified name instead: quoted or unquoted parts joined by dots, with whitespace and comments allowed around each dot, ending at any other character. After ONLY, the name may stand in parentheses. This is needed with the table OIDs of F1 too, because ONLY still comes from the text.
- Retest: `select id, name from updateable/* c */ where id = 1` and `select id, name from only updateable-- c` followed by a newline and `where id = 1` both resolve to `updateable`. `from only (updateable)` and `from only(updateable)` update `updateable` with ONLY, and `from public . updateable` updates `public.updateable`.
- Disposition: extend_scope
- Follow-up: not filed

### F11 minor: The commit message says updateRow() issued an UPDATE against `second` for its example query, but with the tables of the tests that query fails earlier, in updateString() (change-description)

no line · Confidence: high

- Problem: The message presents a wrong-table UPDATE and the "No eligible primary or unique key found" exception as effects of one query, while the exception prevents the UPDATE. A reader cannot tell whether existing data may have been damaged.
- Evidence:
  - fact: The message: "updateRow() then issued UPDATE against the wrong table, and the primary-key lookup in isUpdateable() reported "No eligible primary or unique key found" for a table the query never targeted."
  - fact: The tests create `second` as `id1 int primary key, name1 text` (UpdateableResultTest.java:59), and the example returns id, name, and name1. `isUpdateable()` finds no `id1` column in the result and throws. `updateValue()` calls `checkUpdateable()` first (PgResultSet.java:3937), so no UPDATE is built.
  - inference: An UPDATE against the wrong table needs the sub-query's table to have a key whose columns are all in the result by name, such as `id` in both tables.
- Proposed solution: State the exception as the effect of the example. Mention the wrong-table UPDATE separately, with its condition: the key columns of the sub-query's table have the same names as result columns.
- Retest: The message attributes only the exception to its example, and either gives the condition under which an UPDATE reaches the wrong table or claims no such UPDATE.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F12 minor: findTableName has no comment that says which FROM it accepts or that it also sets onlyTable (comments)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:2075` · Confidence: high

- Problem: The reason for the depth check is only in the commit message, and the name hides the write to `onlyTable`, which the generated UPDATE and DELETE use. A maintainer could drop the check, or call the method twice, without seeing what breaks.
- Evidence:
  - fact: `readTableReference` assigns `onlyTable = "ONLY "` at PgResultSet.java:2119. `parseQuery`, the only caller of `findTableName`, assigns just `singleTable` and `tableName`, so the write is not visible there.
  - fact: None of the methods the change adds has a comment.
- Proposed solution: Document the method once the rule for choosing the FROM is settled: which FROM it uses and why, when it returns null, and that it sets `onlyTable`.
- Retest: A comment on the method that resolves the table states which FROM it uses and why, and any write to `onlyTable` is documented there or visible in `parseQuery`.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F13 minor: The three parenthesis tests repeat one body and differ only in the query and the row id; make them rows of one parameterized test (simplicity,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:180-195` · Confidence: high

- Problem: A reader has to compare three bodies to find the one line that matters, and each further query shape adds another copy.
- Evidence:
  - fact: `testUpdateWithParenthesisInStringLiteral` (180-195), `testUpdateWithParenthesisInFunctionAndLiteral` (197-213), and `testUpdateWithParenthesisInQuotedIdentifier` (215-231) run the same insert, `updateString`, `updateRow`, and `assertUpdateableName` calls. Only the query and the ids 10, 11, and 12 differ.
  - fact: `setUp` truncates `updateable` before each test, so the distinct ids are not needed.
  - fact: Other tests in the same package already use `@ParameterizedTest`, such as BlobTest and IntervalTest.
- Retest: The insert, update, and check sequence is written once for the parenthesis cases, all three existing queries are kept, and the report names each case separately.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

### F14 nit: testUpdateWithScalarSubqueryInSelectList writes out the check that the new helper assertUpdateableName already makes (simplicity,tests)

`pgjdbc/src/test/java/org/postgresql/test/jdbc2/UpdateableResultTest.java:167-171` · Confidence: high

- Evidence:
  - fact: Lines 167-171 run the same query and the same two assertions as `assertUpdateableName` (lines 233-239), with id 1 and the value `updated`.
- Suggestion:

  ```java
      assertUpdateableName(1, "updated");
  ```

- Retest: The test checks the name of row 1 in `updateable` through the helper and still asserts that `second` is unchanged.
- Introduced by: 88ea54facd0e7e800ce9761eb5767f4963349d54

## Older than this change

### F16 major, pre-existing: updateValue() and refreshRow() assume every result column belongs to the resolved table, so updating a joined table's column writes to the wrong table (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:3946-3955` (outside the diff) · Confidence: medium

- Problem: When both tables have a column of that name, the UPDATE silently overwrites the first table's column. For a column of a sub-query, such as `other` in the first test this change adds, the name is empty, so both `updateRow()` after `updateString("other", ...)` and `refreshRow()` send `""` as a column name.
- Evidence:
  - fact: `updateValue` stores `put(md.getBaseColumnName(columnIndex), value)`. The base table is not compared with `tableName`, and `updateRow()` and `insertRow()` write every stored name to `tableName`.
  - fact: `refreshRow()` builds its select list from `getBaseColumnName(i)` of all columns and appends `" from "`, `onlyTable`, `tableName` (PgResultSet.java:1505-1515).
  - fact: `getBaseColumnName` returns `""` when `field.getTableOid() == 0` (PgResultSetMetaData.java:165-167).
  - fact: `parseQuery` sets `singleTable = true` for every query and nothing sets it to false, so the `!singleTable` check in `isUpdateable()` never rejects a join.
  - inference: PostgreSQL rejects `""` as a zero-length delimited identifier.
  - inference: The code at the base is the same in all of these methods, so a join behaves this way there too. Queries with a sub-query column threw earlier at the base, in `checkUpdateable()`.
  - inference: Nothing was run: this follows from reading the code, and no PostgreSQL server was available.
- Reproducer:

  ```java
  ResultSet rs = st.executeQuery(
      "select u.id, u.name, p.name as pname from updateable u "
          + "join primaryunique p on p.id = u.id");
  rs.next();
  rs.updateString("pname", "updated");
  rs.updateRow();
  // current:  UPDATE updateable SET "name" = ? WHERE "id" = ?
  // expected: an exception, since pname does not belong to updateable
  ```

- Proposed solution: Decide per column whether it can be written: only when its table OID is that of the table being updated, which F1 proposes to keep. `updateValue()` should throw for any other column, and `refreshRow()` should read only the columns of that table and keep the rest of the row. Joins stay updatable for the columns of the resolved table.
- Retest: Updating `pname` in the reproducer throws and leaves `updateable.name` unchanged, while updating `name` in the same result set still works. `refreshRow()` works on `select id, name, (select name1 from second where id1 = updateable.id) as other from updateable`.
- Disposition: follow_up
- Follow-up: not filed

### F17 major, pre-existing: With preferQueryMode simple or extendedForPrepared, every result set of a multi-statement query resolves the table of the first statement (correctness)

`pgjdbc/src/main/java/org/postgresql/core/CachedQueryCreateAction.java:56` (outside the diff) · Confidence: medium

- Problem: The second result set of `select ...; select ...` run through `Statement` then looks up keys in the first statement's table. Where that table has a key column that the second result also returns, its updates go to the wrong table.
- Evidence:
  - fact: `boolean splitStatements = isParameterized || queryExecutor.getPreferQueryMode().compareTo(PreferQueryMode.EXTENDED) >= 0;`. `SIMPLE` and `EXTENDED_FOR_PREPARED` come before `EXTENDED` in the enum.
  - fact: PgStatement.java:819-820 describes the effect: "SIMPLE and EXTENDED_FOR_PREPARED produce a single SimpleQuery wrapping the raw multi-statement SQL".
  - fact: QueryExecutorImpl passes the same `currentQuery` to `handler.handleResultRows` for each CommandComplete, and `StatementResultHandler` creates each result set with it. `parseQuery()` scans the text of that query from the start.
  - fact: Run at the head: without statement splitting, `Parser.parseJdbcSql` returns the text of the reproducer as one query that holds both statements.
  - inference: Where the first statement ends in the table name directly before the semicolon, the scan returns `updateable;`, finds no key, and the update throws instead.
  - inference: The loop at the base also took the first FROM of the text, so this is older than the change.
  - inference: Nothing was run: this follows from reading the code, and no PostgreSQL server was available.
- Reproducer:

  ```java
  // connection opened with preferQueryMode=simple, statement with CONCUR_UPDATABLE
  st.execute(
      "select id, name from updateable where id > 0; "
          + "select id, name from primaryunique");
  st.getMoreResults();
  ResultSet rs = st.getResultSet();
  rs.next();
  rs.updateString("name", "updated");
  rs.updateRow();
  // current:  UPDATE updateable SET "name" = ? WHERE "id" = ?
  // expected: primaryunique is updated, or updateString throws
  ```

- Proposed solution: The scan cannot tell which statement a result set came from. The table OIDs of the result's own fields can, so take the table from them. If the text scan stays, a text that holds several statements gives no table, as the driver cannot match it to the result.
- Retest: With `preferQueryMode=simple`, an update through the second result set of the reproducer changes `primaryunique` or throws, and never changes `updateable`. The same holds for `extendedForPrepared` and for the third of three statements.
- Disposition: follow_up
- Follow-up: not filed

### F18 major, pre-existing: Parser.parseSingleQuotes forgets the E prefix after a doubled quote, so a valid literal such as `E'a''b\'c'` is rejected as unterminated (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:431-440` (outside the diff) · Confidence: high

- Problem: With standard_conforming_strings on, a statement with such a literal fails in the driver before it is sent. Where the number of quotes happens to be even, the driver reads part of the literal as SQL instead, so a `?` in it becomes a bind parameter.
- Evidence:
  - fact: The method detects an escape string only by the character before the quote (Parser.java:434-437): `offset >= 2 && (query[offset - 1] == 'e' || query[offset - 1] == 'E') && charTerminatesIdentifier(query[offset - 2])`.
  - fact: Its Javadoc says that for a doubled quote "The caller must call the method a second time for the second part of the quoted string." In that call the character before the quote is `'`, not `E`.
  - fact: Run at the head with standard_conforming_strings on: `Parser.replaceProcessing("select E'a''b\\'c'", true, true)` throws "Unterminated string literal started at position 16 ...". The second call ends at the escaped quote, and the last quote opens a literal with no end.
  - fact: Run the same way, `select E'a'\n'b\'c'` is rejected too, and `Parser.parseJdbcSql` finds one bind parameter in `select E'a''\'?\''`.
  - inference: PostgreSQL reads a literal continued on a new line as one escape string. This rule is from knowledge of its lexer, not from a source in the repository.
- Reproducer:

  ```java
  Parser.replaceProcessing("select E'a''b\\'c'", true, true);
  // current:  PSQLException "Unterminated string literal started at position ..."
  // expected: the SQL unchanged
  ```

- Proposed solution: Decide once, at the opening quote, whether backslashes escape, and return the end of the whole literal, past doubled quotes and continuations on a new line. A check for a quote directly before the offset would still miss the continuation.
- Retest: `Parser.replaceProcessing` with standard_conforming_strings on returns `select E'a''b\'c'` and `select E'a'\n'b\'c'` unchanged, and `parseJdbcSql` finds no bind parameter in `select E'a''\'?\''`.
- Disposition: follow_up
- Follow-up: not filed

### F19 major, pre-existing: Parser.modifyJdbcCall tracks only plain single quotes, so a quote in a comment, or a `;` or `}` in a dollar-quoted string, makes a valid `{call ...}` malformed (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1164-1185` (outside the diff) · Confidence: high

- Problem: prepareCall then throws "Malformed function or procedure escape syntax at offset {0}." for a call the server would accept. An `E'it\'s'` argument fails the same way with standard_conforming_strings on.
- Evidence:
  - fact: State 7 toggles `inQuotes` at every `'` and skips a backslash only when `!stdStrings` (Parser.java:1165-1170). It has no case for an E prefix, a dollar quote, or a comment.
  - fact: States 1 and 8 of the same method already skip comments through skipWhitespaceAndComments.
  - fact: Run at the head with standard_conforming_strings on: `Parser.modifyJdbcCall` throws "Malformed function or procedure escape syntax at offset ..." for `{call f(? /* it's */)}`, `{call f($$a;b$$)}`, `{call f($$a}b$$)}`, and `{call f(E'it\'s')}`. `Parser.replaceProcessing`, which runs before it, returns the first, second, and fourth unchanged.
- Reproducer:

  ```java
  Parser.modifyJdbcCall("{call f(? /* it's */)}", true, 110000, EscapeSyntaxCallMode.CALL);
  // current:  PSQLException "Malformed function or procedure escape syntax at offset ..."
  // expected: call f(? /* it's */)
  ```

- Proposed solution: In state 7, step over each literal, dollar-quoted string, and comment as a whole with the lexer methods of this class, and look for `{`, `}`, and `;` only between them.
- Retest: With standard_conforming_strings on, `modifyJdbcCall` accepts `{call f(? /* it's */)}`, `{call f($$a;b$$)}`, and `{call f(E'it\'s')}`, and keeps the argument text unchanged.
- Disposition: follow_up
- Follow-up: not filed

### F20 minor, pre-existing: An unqualified table name is resolved again at the first update, so a changed search_path can direct the update to another schema's table (correctness)

`pgjdbc/src/main/java/org/postgresql/jdbc/PgResultSet.java:1879-1885` (outside the diff) · Confidence: medium

- Problem: The query read the table that was visible when it ran. The key lookup and the UPDATE use the bare name later. If the search path has changed, or a temporary table of that name was created, they use another table with the same key.
- Evidence:
  - fact: `isUpdateable()` runs on the first update call and passes the name from the query text to `getPrimaryUniqueKeys`, which filters by `pg_catalog.pg_table_is_visible(ct.oid)` when the schema is empty (PgDatabaseMetaData.java:2535-2546).
  - fact: `updateRow()`, `deleteRow()`, `insertRow()`, and `refreshRow()` append `tableName` as the query wrote it.
  - fact: `Field.getTableOid()` holds the table the query read, and `PgResultSetMetaData.getBaseSchemaName` resolves it to a schema.
  - inference: The code at the base does the same.
  - inference: Nothing was run: this follows from reading the code, and no PostgreSQL server was available.
- Reproducer:

  ```java
  st.execute("set search_path to schema_a");
  ResultSet rs = st.executeQuery("select id, name from t");
  rs.next();
  con.createStatement().execute("set search_path to schema_b");
  rs.updateString("name", "updated");
  rs.updateRow();
  // current:  updates schema_b.t
  // expected: updates schema_a.t
  ```

- Proposed solution: Take the table, with its schema, from the table OID of the result's fields, and use that qualified name for the key lookup and for all four statements.
- Retest: In the reproducer, the update changes `schema_a.t` and not `schema_b.t`. The same holds when a temporary table `t` is created between the query and the update.
- Disposition: follow_up
- Follow-up: not filed

### F21 minor, pre-existing: Parser.parseBlockComment takes `/*/` for a complete comment, so the text of a comment such as `/*/ it's */` is read as SQL (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:554-563` (outside the diff) · Confidence: high

- Problem: A quote in such a comment makes the driver reject a valid statement, and a `?` in it becomes a bind parameter. Banner comments such as `/*////// title //////*/` start this way.
- Evidence:
  - fact: The loop starts at `offset += 2` and looks at `query[offset - 1]` (Parser.java:557-558), so its first comparison uses the `*` of the opening `/*` and takes a following `/` as the end.
  - fact: For a nested comment the same method skips that `*`: "don't parse * in /*/ twice" (Parser.java:568).
  - fact: Run at the head: `Parser.replaceProcessing` throws "Unterminated string literal started at position 15 ..." for `select 1 /*/ it's */`, and `Parser.parseJdbcSql` finds two bind parameters in `select /*/ really? */ ?` and one in `select 1 /*////// title? //////*/`.
- Reproducer:

  ```java
  Parser.replaceProcessing("select 1 /*/ it's */", true, true);
  // current:  PSQLException "Unterminated string literal started at position ..."
  // expected: the SQL unchanged
  ```

- Proposed solution: Start the scan so that the `*` of the opening `/*` cannot also close the comment, as the nested case already does.
- Retest: `Parser.replaceProcessing` returns `select 1 /*/ it's */` unchanged, `parseJdbcSql` finds one bind parameter in `select /*/ really? */ ?`, and `/**/` is still a complete comment.
- Disposition: follow_up
- Follow-up: not filed

### F22 minor, pre-existing: Parser.parseDollarQuotes rejects tags that PostgreSQL accepts, such as `$→$`, so the body of the string is read as SQL (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:492-506` (outside the diff) · Confidence: high

- Problem: A `?` in the body becomes a bind parameter, and a single quote in it makes the driver reject the statement.
- Evidence:
  - fact: Tag characters are tested with Character.isJavaIdentifierStart and isJavaIdentifierPart, one `char` at a time (isDollarQuoteStartChar and isDollarQuoteContChar).
  - fact: The driver's own comment gives the server's rule as `ident_start    [A-Za-z\200-\377_]`, which is every non-ASCII byte, and says that the dollar quote characters "must stay in sync with what the backend defines".
  - fact: Run at the head: `Parser.parseJdbcSql` finds one bind parameter in `select $→$ ? $→$` and in the same query with an emoji as the tag, and none with `$t$`. `Parser.replaceProcessing` rejects `select $→$ it's $→$` as an unterminated literal.
- Reproducer:

  ```java
  Parser.parseJdbcSql("select $→$ ? $→$", true, true, true, false, true);
  // current:  one bind parameter
  // expected: none
  ```

- Proposed solution: Accept every non-ASCII character in a tag, as the server does.
- Retest: `parseJdbcSql` finds no bind parameter in `select $→$ ? $→$` or in the same query with an emoji as the tag.
- Disposition: follow_up
- Follow-up: not filed

### F23 minor, pre-existing: Parser.modifyJdbcCall inserts the out parameter at a parenthesis inside a comment, as in `{? = call f /* (x) */ (?)}` (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1253` (outside the diff) · Confidence: high

- Problem: The inserted `?` ends up in the comment, so the call has one bind parameter too few.
- Evidence:
  - fact: The position is `s.indexOf('(') + 1`, over the raw text of the call.
  - fact: Run at the head, the call in the title gives `select * from f /* (?,x) */ (?) as result`, and `{? = call f -- (x)\n (?)}` gives `select * from f -- (?,x)\n (?) as result`.
- Reproducer:

  ```java
  Parser.modifyJdbcCall("{? = call f /* (x) */ (?)}", true, 110000, EscapeSyntaxCallMode.SELECT);
  // current:  select * from f /* (?,x) */ (?) as result
  // expected: select * from f /* (x) */ (?,?) as result
  ```

- Proposed solution: Find the first parenthesis outside comments, with the same lexer that finds the end of the call.
- Retest: The call in the title gets its out parameter in the argument list, and so does `{? = call f -- (x)\n (?)}`.
- Disposition: follow_up
- Follow-up: not filed

### F24 minor, pre-existing: Parser.parseSql ends a `{d}`, `{t}`, `{ts}`, `{oj}`, or `{escape}` clause at a `}` inside a literal, so `{escape '}'}` is rejected (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1428-1438` (outside the diff) · Confidence: high

- Problem: The rest of the literal is then read as SQL, and its closing quote opens a literal with no end.
- Evidence:
  - fact: The branch for these states copies characters until `c == '}'` and does not look at quotes or comments.
  - fact: Run at the head: `Parser.replaceProcessing` throws "Unterminated string literal started at position ..." for `{escape '}'}` and for `{oj a left outer join b on b.x = '}'}`. With `'|'` and `'y'` in place of `'}'`, both are converted.
- Reproducer:

  ```java
  Parser.replaceProcessing("{escape '}'}", true, true);
  // current:  PSQLException "Unterminated string literal started at position ..."
  // expected: ESCAPE '}'
  ```

- Proposed solution: Copy literals, dollar-quoted strings, and comments as a whole in these states too, so that only a `}` between them ends the clause.
- Retest: `{escape '}'}` becomes `ESCAPE '}'`, and `{oj a left outer join b on b.x = '}'}` becomes `a left outer join b on b.x = '}'`.
- Disposition: follow_up
- Follow-up: not filed

### F25 minor, pre-existing: The `{fn ...}` escape looks for its `(` and its closing `}` inside comments, so a comment with either character corrupts the generated SQL (correctness)

`pgjdbc/src/main/java/org/postgresql/core/Parser.java:1463-1478` (outside the diff) · Confidence: high

- Evidence:
  - fact: findOpenParenthesis stops at the first `(` of the raw text (Parser.java:1446), and the tail loop copies until `sql[i] != '}'` fails (Parser.java:1474). Neither looks for a comment or a literal.
  - fact: Run at the head: `select {fn upper('a') /* } */}` gives `select upper('a') /*  */}`, and `select {fn concat /* ( */ ('a', 'b')}` gives `select concat /*( */ ('a', 'b')})`.
- Reproducer:

  ```java
  Parser.replaceProcessing("select {fn upper('a') /* } */}", true, true);
  // current:  select upper('a') /*  */}
  // expected: select upper('a') /* } */
  ```

- Proposed solution: Skip comments and literals in both searches with the lexer methods of this class.
- Retest: `select {fn upper('a') /* } */}` gives `select upper('a')`, with or without the comment and with no `}` outside it. `select {fn concat /* ( */ ('a', 'b')}` still concatenates 'a' and 'b'.
- Disposition: follow_up
- Follow-up: not filed

## Needed to complete the review

- No PostgreSQL server was available: what callers see from updateRow() and updateString() on the affected queries was read from the code, not observed. A run on a server could change the severity of findings about those queries.
- The text of issue #3463 was not available: whether it also covers FROM inside expressions such as IS DISTINCT FROM could change what this change must fix.
